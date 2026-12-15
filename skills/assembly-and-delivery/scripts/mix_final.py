#!/usr/bin/env python3
"""Final audio mix — mandiri, S-3 Tahap 0 (map-timeline / World When).

Desain: jawaban konsultasi Opus S-3 Tahap 0
(``produksi-1204/tirai-fase/laporan-diskusi-opus-s3-tahap-0.md`` §1),
spesifikasi N4 di ``assembly-and-delivery/SKILL.md`` (bulat "Final audio mix"),
dan aturan BGM/SFX ``pencipta-bgm-sfx/SKILL.md`` §12.

Urutan (Opus §1a; diperbaiki 2026-12-12 sesudah uji S1+S2):
  1. VO -> stereo (mono diduplikasi; stereo dipertahankan apa adanya,
     kanal R TIDAK dibuang), ukur I/TP stereo.
  2. Gain VO episode dibekukan dari ``vo_ref_lufs``:
     ``gain_episode = -16 - vo_ref_lufs`` — sama untuk semua segmen, bukan
     gain loudnorm per segmen. Plafon VO ``C = -1,5 - gain_episode - 0,3``;
     limiter di stem VO (``alimiter`` level=false, latency=1, via 192 kHz).
  3. Jumlahkan stem di numpy (float32, stereo, 48 kHz); stem pra-master
     disimpan SEBELUM percobaan master, jadi tetap ada saat GAGAL.
  4. Ukur mix pra-master (loudnorm lintasan ukur). Kelebihan puncak =
     ``input_tp + gain_episode - (-1,5)`` (gain yang dibutuhkan, BUKAN
     ``target_offset`` loudnorm). Bila berlebih: retry membatasi stem SFX
     lebih dulu, lalu mix pra-master (alimiter), maks 3 retry. Master =
     gain episode beku; tidak ada normalisasi loudness per segmen.
  5. Mux ``-c:v copy -c:a aac -b:a 320k``, pad audio sampai durasi video
     (JANGAN ``-shortest``).
  6. Ukur mp4 akhir dengan ``ebur128=peak=true``. Lolos: I = -16 ±0,5 LUFS,
     TP <= -1,0. JANGAN pakai ``output_i`` loudnorm sebagai hasil ukur.

Status / exit code (Opus §1b):
  0 = FINAL, 3 = ANIMATIC dengan meter lolos, 1 = GAGAL, 2 = tidak bisa jalan.
  ``--wajib-final`` mengubah 3 menjadi 1. VO tidak ada -> tolak jalan (exit 2).
  Nama berkas keluaran memuat ``_ANIMATIC`` bila bukan final; alasan ditulis
  di manifest JSON keluaran.

Aturan lain (Opus §1b-§1d):
  - Stem pra-master (vo, bgm, sfx, room; float32, tanpa gain master) disimpan.
  - BGM + room dihitung di koordinat EPISODE lalu dipotong jendela segmen.
  - ``vo_ref_lufs`` satu nilai untuk seluruh episode (bekukan via
    ``--vo-ref-lufs``; bila tidak diberi, dipakai I stereo VO segmen ini dan
    dicatat di manifest sebagai ``segment_measured`` — BUKAN nilai episode).
  - Offset segmen dari jumlah frame video / 30 (bukan target_durasi).
  - Placeholder SFX dikenali dari sha256 berkas (bukan nama).
  - GERBANG ASET: FINAL hanya bila SEMUA aset BGM + SFX berlisensi
    terverifikasi di ledger JSON-nya (sumber, url, lisensi,
    sha256 cocok dengan berkas; atribusi dicatat bila lisensinya menuntut) dan bukan placeholder (field
    ``placeholder: true``, status placeholder, hash kit sintetis, atau
    penanda placeholder pada nama/catatan/lisensi). Aset tanpa ledger
    lengkap = ANIMATIC, bukan FINAL. Room tone sintetis tetap diterima
    (Opus §1b; uji dengar wajib).
  - Spesifikasi gain cue SFX: -18..-14 dB adalah batas aman tercatat
    (kit sintetis berpuncak -3 dBFS; -6 dB terbukti menggagalkan retry
    lama). Cue di luar rentang dicatat sebagai peringatan di manifest;
    retry limiter SFX/mix tetap melindungi puncak.
  - Variasi per cue SFX: ``gain_db`` dan ``pitch_semitones`` (-2..+2,
    rubberband, durasi dipertahankan) per cue, supaya aset yang sama
    berulang (slap panel, tick rel) tidak terdengar identik.
  - Lint BGM: 7 trek unik, 10 penempatan, ``lu_di_bawah_vo`` 18-22,
    tidak ada field ducking.

TANPA menyentuh builder map-collage/anim_3menit.py. Alat ini mandiri:
membaca ``<_vo.wav`` + video + JSON penempatan, menulis mp4 + manifest.
"""

import argparse
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile

import numpy as np
from scipy.io import wavfile

SR = 48000
FPS_DEFAULT = 30
TARGET_I = -16.0
TARGET_TP = -1.5
TARGET_LRA = 20.0
GATE_I_TOL = 0.5
GATE_TP_MAX = -1.0
MAX_LIMITER_RETRIES = 3
SFX_GAIN_AMAN_MIN_DB = -18.0
SFX_GAIN_AMAN_MAX_DB = -14.0
SFX_PITCH_MAX_SEMITONES = 2.0

EXIT_FINAL = 0
EXIT_GAGAL = 1
EXIT_TIDAK_BISA = 2
EXIT_ANIMATIC = 3

# sha256 kit SFX sintetis (map-collage-events/scripts/sfx/make_sfx.py).
# Dikenali dari HASH berkas, bukan nama — daftar ini hanya registry hash yang
# diketahui; hash lain dari --placeholder-dir / --placeholder-sha256-file
# ditambahkan saat jalan. room.wav TIDAK termasuk (room tone sintetis
# diterima Opus §1b, uji dengar tetap wajib).
PLACEHOLDER_SHA256_KNOWN = {
    # slap, slap2, slap3
    "c972aaeb2187c724119f5ef4d51f475119934402f6d89b0c098161d4d3f3e115",
    "8091af9703d57fb3673c8805a5896b3f79faa73f0a726403f5385a703617b5de",
    "42e7be5586b1d46e2d2f8fb8ce53439c9bb2e2528e24301f46e1e66229ca1099",
    # type, type2, type3
    "ab06edbc607c4aa4521e9403cc51fc260440cacb2e96b3285a648228e42adef4",
    "5ee334a5bba94b98188dd49ea2c3ebbcf2350805dd4526d137a2fe33b043bc20",
    "14abcc636899295cc00a9a82aa34a23e42e1cbb7ebc7622858550fec6ebd36c7",
    # marker, whoosh, tick, peel
    "c715f67937843e083b0fda6bda13b769c05c8f0ac0b8d4b55a95a3ffd748ee1b",
    "a81d869880317250a310f739b9ef37e0020661a44d36ebbf56552fbbab196499",
    "1aae4cde190f65a731fb0aece3eeed95468488b996fe5c0f16a8a1e55e90082c",
    "14e1d307929989befedb85a33cfba198b238eccbbea8b49495324dbd4a26e8c3",
}

DEFAULT_ROOM = os.path.expanduser("~/workspace/map-collage/sfx/room.wav")


# ---------------------------------------------------------------- utilitas

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def run(cmd, check=True):
    """Jalankan perintah; kembalikan CompletedProcess (stdout+stderr teks)."""
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       text=True)
    if check and p.returncode != 0:
        raise RuntimeError(
            "perintah gagal (exit %d): %s\nstderr: %s"
            % (p.returncode, " ".join(cmd), p.stderr[-2000:]))
    return p


def ffmpeg_has_filter(name):
    p = subprocess.run(["ffmpeg", "-hide_banner", "-h", "filter=" + name],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       text=True)
    return p.returncode == 0 and ("Filter %s" % name) in p.stdout


def parse_loudnorm_json(stderr):
    """Ambil blok JSON loudnorm dari stderr ffmpeg."""
    m = re.search(r"\{[^}]*\"input_i\"[^}]*\}", stderr, re.S)
    if not m:
        raise RuntimeError("tidak ada JSON loudnorm di output ffmpeg:\n"
                           + stderr[-2000:])
    return json.loads(m.group(0))


def probe_channels(path):
    """Jumlah kanal audio berkas (ffprobe; fallback bentuk wav)."""
    p = run(["ffprobe", "-v", "error", "-select_streams", "a:0",
             "-show_entries", "stream=channels", "-of", "json", path],
            check=False)
    if p.returncode == 0:
        try:
            return int(json.loads(p.stdout)["streams"][0]["channels"])
        except Exception:
            pass
    _, x = probe_wav(path)
    return 1 if x.ndim == 1 else x.shape[1]


def stereo_pan_filter(path):
    """Filter pan ke stereo yang TIDAK membuang kanal kanan.

    Mono diduplikasi ke L/R; stereo dipertahankan apa adanya (c0->c0,
    c1->c1); >2 kanal mengambil dua kanal pertama. (Perbaikan 2026-12-12:
    pan lama ``c0=c0|c1=c0`` membuang R trek BGM stereo sungguhan.)
    """
    ch = probe_channels(path)
    if ch <= 1:
        return "pan=stereo|c0=c0|c1=c0"
    return "pan=stereo|c0=c0|c1=c1"


def measure_loudnorm(path, stereo=True):
    """Ukur I/TP/LRA/thresh via filter loudnorm (print_format=json).

    Hanya untuk PENGUKURAN input / lintasan 1 — bukan hasil ukur akhir
    (hasil akhir wajib ebur128 pada mp4, Opus §1a butir 8).
    """
    af = "loudnorm=I=-16:TP=-1.5:LRA=20:print_format=json"
    if stereo:
        af = stereo_pan_filter(path) + "," + af
    p = run(["ffmpeg", "-hide_banner", "-nostdin", "-i", path,
             "-af", af, "-f", "null", "-"], check=False)
    if p.returncode != 0:
        raise RuntimeError("gagal ukur loudnorm %s:\n%s"
                           % (path, p.stderr[-2000:]))
    d = parse_loudnorm_json(p.stderr)
    return {"input_i": float(d["input_i"]), "input_tp": float(d["input_tp"]),
            "input_lra": float(d["input_lra"]),
            "input_thresh": float(d["input_thresh"]),
            "target_offset": float(d.get("target_offset", 0.0)),
            "normalization_type": d.get("normalization_type")}


def measure_ebur128(path):
    """Ukur berkas akhir dengan ebur128=peak=true. Kembalikan (I, TP)."""
    p = run(["ffmpeg", "-hide_banner", "-nostdin", "-i", path,
             "-af", "ebur128=peak=true", "-f", "null", "-"], check=False)
    if p.returncode != 0:
        raise RuntimeError("gagal ukur ebur128 %s:\n%s"
                           % (path, p.stderr[-2000:]))
    m_i = re.search(r"^\s*I:\s+(-?[\d.]+)\s+LUFS", p.stderr, re.M)
    m_tp = re.search(r"^\s*Peak:\s+(-?[\d.]+)\s+dBFS", p.stderr, re.M)
    if not m_i or not m_tp:
        raise RuntimeError("tidak ada ringkasan ebur128 di output:\n"
                           + p.stderr[-2000:])
    return float(m_i.group(1)), float(m_tp.group(1))


def probe_video(path):
    """Kembalikan (nb_frames, fps, durasi_dtk). durasi dari frame/fps."""
    p = run(["ffprobe", "-v", "error", "-select_streams", "v:0",
             "-show_entries", "stream=nb_frames,r_frame_rate",
             "-show_entries", "format=duration",
             "-of", "json", path])
    d = json.loads(p.stdout)
    st = d["streams"][0]
    fps_num, fps_den = (int(x) for x in st["r_frame_rate"].split("/"))
    fps = fps_num / fps_den
    n = int(st["nb_frames"]) if st.get("nb_frames") not in (None, "N/A") else None
    dur_fmt = float(d["format"]["duration"])
    dur = (n / fps) if n else dur_fmt
    return {"nb_frames": n, "fps": fps, "durasi_dtk": dur,
            "durasi_format_dtk": dur_fmt}


def probe_wav(path):
    sr, x = wavfile.read(path)
    if sr != SR:
        raise RuntimeError("%s: sample rate %d, wajib %d" % (path, sr, SR))
    return sr, x


def to_stereo_float32(x):
    """int16/mono/stereo/float -> float32 stereo (N, 2), rentang [-1, 1]."""
    if x.dtype == np.int16:
        x = x.astype(np.float32) / 32768.0
    elif x.dtype == np.int32:
        x = x.astype(np.float32) / 2147483648.0
    elif x.dtype != np.float32:
        x = x.astype(np.float32)
    if x.ndim == 1:
        x = np.repeat(x[:, None], 2, axis=1)
    elif x.shape[1] == 1:
        x = np.repeat(x, 2, axis=1)
    elif x.shape[1] > 2:
        x = x[:, :2]
    return np.ascontiguousarray(x, dtype=np.float32)


def db_to_lin(db):
    return 10.0 ** (db / 20.0)


def contains_ducking(obj, path="$"):
    """True bila ada field bernama ducking di struktur JSON mana pun."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k.lower() == "ducking":
                return path + "." + k
            hit = contains_ducking(v, path + "." + k)
            if hit:
                return hit
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            hit = contains_ducking(v, "%s[%d]" % (path, i))
            if hit:
                return hit
    return None


def apply_limiter_array(x, ceiling_db, tmpdir, tag):
    """alimiter pada array stereo float32; panjang & timing dipertahankan.

    Rantai sama dengan limiter VO (192 kHz, level=false, latency=1);
    hanya ekor yang dipotong/dipad, tidak pernah menggeser timing.
    """
    src = os.path.join(tmpdir, "limit_src_%s.wav" % tag)
    out = os.path.join(tmpdir, "limit_out_%s.wav" % tag)
    write_float32_wav(src, x)
    af = ("aresample=192000,"
          "alimiter=limit=%r:attack=5:release=50:level=false:latency=1,"
          "aresample=48000" % min(1.0, db_to_lin(ceiling_db)))
    run(["ffmpeg", "-hide_banner", "-nostdin", "-y", "-i", src,
         "-af", af, "-c:a", "pcm_f32le", out])
    _, y = probe_wav(out)
    y = to_stereo_float32(y)
    if len(y) > len(x):
        y = y[:len(x)]
    elif len(y) < len(x):
        y = np.concatenate(
            [y, np.zeros((len(x) - len(y), 2), dtype=np.float32)], axis=0)
    return y


def pitch_shift_array(x, semitones, tmpdir, tag):
    """Geser pitch per cue (rubberband); durasi & onset dipertahankan."""
    if not semitones:
        return x
    src = os.path.join(tmpdir, "pitch_src_%s.wav" % tag)
    out = os.path.join(tmpdir, "pitch_out_%s.wav" % tag)
    write_float32_wav(src, x)
    ratio = 2.0 ** (float(semitones) / 12.0)
    run(["ffmpeg", "-hide_banner", "-nostdin", "-y", "-i", src,
         "-af", "rubberband=pitch=%r" % ratio,
         "-c:a", "pcm_f32le", out])
    _, y = probe_wav(out)
    y = to_stereo_float32(y)
    if len(y) > len(x):
        y = y[:len(x)]
    elif len(y) < len(x):
        y = np.concatenate(
            [y, np.zeros((len(x) - len(y), 2), dtype=np.float32)], axis=0)
    return y


# ---------------------------------------------------------------- gerbang aset

_FIELD_ALIAS = {
    "sumber": ("sumber", "source"),
    "url": ("url", "url_lisensi", "license_url", "url_sumber",
            "url_katalog", "url_halaman", "url_unduh", "url_berkas"),
    "lisensi": ("lisensi", "license"),
    "atribusi": ("atribusi", "attribution"),
    "sha256": ("sha256",),
}
_PENANDA_PLACEHOLDER = ("placeholder", "bukan-lisensi", "bukan lisensi",
                        "belum terverifikasi", "belum-terverifikasi",
                        "unverified", "sintetis-bukan", "dummy")


def _ambil_field(d, nama):
    for k in _FIELD_ALIAS[nama]:
        v = d.get(k)
        if v is not None and str(v).strip() != "":
            return str(v).strip()
    return None


def audit_aset(jenis, ident, d, placeholder_hashes, doc_placeholder=False):
    """Audit satu aset BGM/SFX untuk gerbang FINAL. Kembalikan dict hasil.

    FINAL menuntut ledger lisensi lengkap (sumber, url, lisensi,
    sha256 cocok) dan bukan placeholder dalam bentuk apa pun. Gagal tutup:
    field hilang = tidak lolos, bukan dianggap berlisensi.
    """
    masalah = []
    berkas = d.get("berkas")
    if doc_placeholder or d.get("placeholder") is True or \
            str(d.get("status", "")).lower() == "placeholder":
        masalah.append("ditandai placeholder")
    teks = " ".join(str(d.get(k, "")) for k in
                    ("berkas", "catatan", "status", "lisensi", "license",
                     "sumber", "source")).lower()
    if any(t in teks for t in _PENANDA_PLACEHOLDER):
        masalah.append("penanda placeholder pada nama/catatan/lisensi")
    sha = None
    if not berkas or not os.path.exists(berkas):
        masalah.append("berkas tidak ada: %s" % berkas)
    else:
        sha = sha256_file(berkas)
        if sha in placeholder_hashes:
            masalah.append("sha256 cocok kit/daftar placeholder sintetis")
    ledger = {}
    # Atribusi dicatat bila ada, tetapi tidak diwajibkan: lisensi tanpa
    # atribusi (mis. Mixkit Free License) sah tanpa field itu. Bukti
    # verifikasi minimum = sumber + url + lisensi + sha256 cocok.
    for nama in ("sumber", "url", "lisensi", "atribusi", "sha256"):
        ledger[nama] = _ambil_field(d, nama)
        if ledger[nama] is None and nama != "atribusi":
            masalah.append("ledger lisensi tanpa field %s" % nama)
    if ledger["sha256"] and sha and ledger["sha256"].lower() != sha:
        masalah.append("sha256 ledger tidak cocok dengan berkas")
    return {"jenis": jenis, "id": ident, "berkas": berkas, "sha256": sha,
            "ledger": ledger, "lolos": not masalah, "masalah": masalah}


def audit_bgm(doc, placeholder_hashes):
    return [audit_aset("BGM", t.get("id"), t, placeholder_hashes,
                       doc_placeholder=doc.get("placeholder") is True)
            for t in doc.get("trek", [])]


def audit_sfx(doc, placeholder_hashes):
    return [audit_aset("SFX", nama, d, placeholder_hashes,
                       doc_placeholder=doc.get("placeholder") is True)
            for nama, d in doc.get("aset", {}).items()]


# ---------------------------------------------------------------- stem VO

def build_vo_stem_limited(vo_path, limit_lin, tmpdir, tag):
    """VO -> stereo -> alimiter (stem VO saja) -> wav float32 stereo 48 kHz.

    Rantai Opus §1a butir 3:
    aresample=192000, alimiter limit/attack=5/release=50/level=false/
    latency=1, aresample=48000. latency=1 mencegah VO mundur 5 ms;
    panjang keluaran dicek terhadap masukan dan hanya ekor yang
    dipotong/dipad (tidak pernah menggeser timing).
    """
    out = os.path.join(tmpdir, "vo_limited_%s.wav" % tag)
    af = (stereo_pan_filter(vo_path) + ",aresample=192000,"
          "alimiter=limit=%r:attack=5:release=50:level=false:latency=1,"
          "aresample=48000" % limit_lin)
    run(["ffmpeg", "-hide_banner", "-nostdin", "-y", "-i", vo_path,
         "-af", af, "-c:a", "pcm_f32le", out])
    _, x_in = probe_wav(vo_path)
    n_in = len(x_in)
    _, x = probe_wav(out)
    x = to_stereo_float32(x)
    if len(x) > n_in:
        x = x[:n_in]  # potong ekor saja
    elif len(x) < n_in:
        pad = np.zeros((n_in - len(x), 2), dtype=np.float32)
        x = np.concatenate([x, pad], axis=0)
    return x, (len(x) - n_in if False else 0)  # panjang kini == n_in


# ---------------------------------------------------------------- BGM

def load_vo_manifest(path):
    """Peta baris -> (t_mulai_s, durasi_s). Terima beberapa bentuk JSON."""
    d = json.load(open(path))
    out = {}
    if isinstance(d, dict) and "baris" in d and isinstance(d["baris"], list):
        items = d["baris"]
    elif isinstance(d, dict):
        items = [{"baris": k, **(v if isinstance(v, dict) else {})}
                 for k, v in d.items()]
    elif isinstance(d, list):
        items = d
    else:
        raise RuntimeError("bentuk vo-manifest tidak dikenal: %s" % path)
    for it in items:
        baris = it.get("baris") or it.get("id")
        t0 = it.get("t_mulai_s", it.get("mulai_s", it.get("t_s")))
        dur = it.get("durasi_s", it.get("dur_s"))
        if baris is None or t0 is None:
            continue
        out[str(baris)] = (float(t0), float(dur) if dur is not None else 0.0)
    return out


def resolve_anchor(anchor, vo_map):
    """{'baris','tepi','offset_s'} -> detik episode. 't_s' langsung didukung."""
    if "t_s" in anchor:
        return float(anchor["t_s"])
    baris = str(anchor["baris"])
    if baris not in vo_map:
        raise RuntimeError("jangkar baris %s tidak ada di vo-manifest" % baris)
    t0, dur = vo_map[baris]
    base = t0 if anchor.get("tepi", "awal") == "awal" else t0 + dur
    return base + float(anchor.get("offset_s", 0.0))


def lint_bgm(doc):
    """Lint Opus §1c + pencipta-bgm-sfx §12. Kembalikan daftar pelanggaran.

    7 trek unik / 10 penempatan dilint bila dokumen menyatakan cakupan
    episode (punya field 'episode'); berkas parsial per segmen hanya dilint
    lu_di_bawah_vo, keunikan id trek, dan larangan ducking.
    """
    pel = []
    hit = contains_ducking(doc)
    if hit:
        pel.append("field ducking ditemukan di %s (dilarang: tanpa ducking)"
                   % hit)
    trek = doc.get("trek", [])
    ids = [t.get("id") for t in trek]
    if len(ids) != len(set(ids)):
        pel.append("id trek tidak unik: %s" % ids)
    for p in doc.get("penempatan", []):
        lu = p.get("lu_di_bawah_vo")
        if lu is None:
            pel.append("penempatan %s tanpa lu_di_bawah_vo" % p.get("id"))
        elif not (18 <= float(lu) <= 22):
            pel.append("penempatan %s lu_di_bawah_vo=%s di luar 18-22"
                       % (p.get("id"), lu))
        if "trek" not in p or p["trek"] not in ids:
            pel.append("penempatan %s merujuk trek tak dikenal: %s"
                       % (p.get("id"), p.get("trek")))
    if "episode" in doc:
        if len(ids) != 7:
            pel.append("trek unik=%d, wajib 7 per episode" % len(ids))
        if len(doc.get("penempatan", [])) != 10:
            pel.append("penempatan=%d, wajib 10 per episode"
                       % len(doc.get("penempatan", [])))
    return pel


def build_bgm_stem_episode(doc, vo_map, vo_ref_lufs, ep_n, tmpdir):
    """Bangun stem BGM di koordinat episode (float32 stereo, ep_n sampel).

    Tiap penempatan: ukur loudness trek (stereo), gain agar I jendela =
    vo_ref_lufs - lu_di_bawah_vo, fade masuk/keluar, loop bila perlu,
    potong jendela penempatan. Tanpa ducking.
    """
    stem = np.zeros((ep_n, 2), dtype=np.float32)
    trek_by_id = {t["id"]: t for t in doc.get("trek", [])}
    info = []
    for p in doc.get("penempatan", []):
        t_start = resolve_anchor(p["mulai"], vo_map)
        t_end = resolve_anchor(p["selesai"], vo_map)
        if t_end <= t_start:
            raise RuntimeError("penempatan %s: selesai <= mulai" % p.get("id"))
        tr = trek_by_id[p["trek"]]
        berkas = tr["berkas"]
        if not os.path.exists(berkas):
            raise RuntimeError("berkas trek BGM tidak ada: %s" % berkas)
        meas = measure_loudnorm(berkas, stereo=True)
        target_i = vo_ref_lufs - float(p["lu_di_bawah_vo"])
        gain_db = target_i - meas["input_i"]
        dur = t_end - t_start
        tmp = os.path.join(tmpdir, "bgm_%s.wav" % p["id"])
        fade_in = float(p.get("fade_masuk_s", 0.0))
        fade_out = float(p.get("fade_keluar_s", 0.0))
        af_parts = [stereo_pan_filter(berkas),
                    "aresample=48000",
                    "volume=%.4fdB" % gain_db]
        if fade_in > 0:
            af_parts.append("afade=t=in:st=0:d=%r" % fade_in)
        if fade_out > 0:
            af_parts.append("afade=t=out:st=%r:d=%r" % (dur - fade_out,
                                                        fade_out))
        cmd = ["ffmpeg", "-hide_banner", "-nostdin", "-y"]
        if p.get("loop"):
            cmd += ["-stream_loop", "-1"]
        cmd += ["-i", berkas, "-t", repr(dur), "-af", ",".join(af_parts),
                "-c:a", "pcm_f32le", tmp]
        run(cmd)
        _, x = probe_wav(tmp)
        x = to_stereo_float32(x)
        a = int(round(t_start * SR))
        if a >= ep_n:
            continue
        x = x[:max(0, ep_n - a)]
        stem[a:a + len(x)] += x
        info.append({"id": p["id"], "trek": p["trek"],
                     "mulai_s_episode": t_start, "selesai_s_episode": t_end,
                     "trek_input_i_lufs": meas["input_i"],
                     "target_i_lufs": target_i, "gain_db": gain_db,
                     "kanal_sumber": probe_channels(berkas)})
    return stem, info


# ---------------------------------------------------------------- SFX

def build_sfx_stem_episode(doc, offset_s, ep_n, placeholder_hashes, tmpdir):
    """Bangun stem SFX di koordinat episode. Kembalikan (stem, info, alasan).

    Cue memakai frame (integer) per Opus §1c; pasangan aset sama < 3 frame
    yang belum digabung = GAGAL (builder yang menggabung; alat mix hanya
    memeriksa). Placeholder dikenali dari sha256 berkas aset.
    """
    stem = np.zeros((ep_n, 2), dtype=np.float32)
    aset = doc.get("aset", {})
    cues = doc.get("cues", [])
    fps = float(doc.get("fps", FPS_DEFAULT))
    # Cek pasangan belum digabung.
    by_aset = {}
    for c in cues:
        by_aset.setdefault(c.get("aset"), []).append(c)
    for nama, lst in by_aset.items():
        frames = sorted(int(c["frame"]) for c in lst)
        for a, b in zip(frames, frames[1:]):
            if b - a < 3:
                raise RuntimeError(
                    "cue SFX aset %s frame %d dan %d berjarak < 3 frame "
                    "belum digabung (builder wajib menggabung)" % (nama, a, b))
    info = []
    ada_placeholder = False
    peringatan_gain = []
    cache = {}
    for c in sorted(cues, key=lambda c: int(c["frame"])):
        a_def = aset.get(c["aset"])
        if a_def is None:
            raise RuntimeError("cue %s merujuk aset tak dikenal: %s"
                               % (c.get("id"), c.get("aset")))
        berkas = a_def["berkas"]
        if not os.path.exists(berkas):
            raise RuntimeError("berkas SFX tidak ada: %s" % berkas)
        h = sha256_file(berkas)
        if "sha256" in a_def and a_def["sha256"] != h:
            raise RuntimeError("sha256 aset SFX %s tidak cocok dengan "
                               "sfx_cues.json" % c["aset"])
        is_ph = h in placeholder_hashes
        ada_placeholder = ada_placeholder or is_ph
        pitch = float(c.get("pitch_semitones", 0.0))
        if abs(pitch) > SFX_PITCH_MAX_SEMITONES:
            raise RuntimeError(
                "cue %s pitch_semitones=%s di luar batas variasi kecil "
                "-%s..+%s" % (c.get("id"), pitch, SFX_PITCH_MAX_SEMITONES,
                              SFX_PITCH_MAX_SEMITONES))
        kunci = (berkas, pitch)
        if kunci not in cache:
            _, x0 = probe_wav(berkas)
            x0 = to_stereo_float32(x0)
            if pitch:
                x0 = pitch_shift_array(
                    x0, pitch, tmpdir,
                    "%s_%s" % (c["aset"], str(pitch).replace("-", "m")
                               .replace(".", "p")))
            cache[kunci] = x0
        x = cache[kunci]
        gain_db = float(c.get("gain_db", 0.0))
        dalam_batas = SFX_GAIN_AMAN_MIN_DB <= gain_db <= SFX_GAIN_AMAN_MAX_DB
        if not dalam_batas:
            peringatan_gain.append(
                "cue %s gain_db=%s di luar spesifikasi batas aman "
                "%s..%s dB" % (c.get("id"), gain_db,
                               SFX_GAIN_AMAN_MIN_DB, SFX_GAIN_AMAN_MAX_DB))
        g = db_to_lin(gain_db)
        t = offset_s + int(c["frame"]) / fps
        a = int(round(t * SR))
        if a >= ep_n:
            continue
        x = (x * g)[:max(0, ep_n - a)]
        stem[a:a + len(x)] += x
        info.append({"id": c.get("id"), "frame": int(c["frame"]),
                     "t_s_episode": t, "aset": c.get("aset"),
                     "sha256": h, "placeholder": is_ph,
                     "gain_db": gain_db,
                     "gain_dalam_batas_aman": dalam_batas,
                     "pitch_semitones": pitch})
    return stem, info, ada_placeholder, peringatan_gain


# ---------------------------------------------------------------- room tone

def build_room_stem_episode(room_path, vo_ref_lufs, lu_below, ep_n, tmpdir):
    """Room tone di koordinat episode: loop, gain agar I = vo_ref - lu_below.

    Level usulan Opus §1b: 38 LU di bawah VO (parameter --room-lu-below-vo).
    """
    meas = measure_loudnorm(room_path, stereo=True)
    target_i = vo_ref_lufs - float(lu_below)
    gain_db = target_i - meas["input_i"]
    tmp = os.path.join(tmpdir, "room.wav")
    run(["ffmpeg", "-hide_banner", "-nostdin", "-y",
         "-stream_loop", "-1", "-i", room_path,
         "-t", repr(ep_n / SR),
         "-af", stereo_pan_filter(room_path)
         + ",aresample=48000,volume=%.4fdB" % gain_db,
         "-c:a", "pcm_f32le", tmp])
    _, x = probe_wav(tmp)
    x = to_stereo_float32(x)[:ep_n]
    if len(x) < ep_n:
        pad = np.zeros((ep_n - len(x), 2), dtype=np.float32)
        x = np.concatenate([x, pad], axis=0)
    return x, {"berkas": room_path, "input_i_lufs": meas["input_i"],
               "target_i_lufs": target_i, "gain_db": gain_db}


# ---------------------------------------------------------------- loudnorm 2 lintasan


def write_float32_wav(path, x):
    wavfile.write(path, SR, np.ascontiguousarray(x, dtype=np.float32))


# ---------------------------------------------------------------- utama

def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Mix final mandiri S-3 Tahap 0 (map-timeline, -16 LUFS).")
    ap.add_argument("--vo", required=True, help="VO wav builder (<_vo.wav, 48 kHz mono)")
    ap.add_argument("--video", help="video mp4 segmen (untuk mux + durasi)")
    ap.add_argument("--out", required=True, help="mp4 keluaran (atau .wav bila tanpa --video)")
    ap.add_argument("--bgm", help="JSON penempatan BGM (skema bgm-penempatan/1)")
    ap.add_argument("--sfx", dest="sfx", help="sfx_cues.json (skema sfx-cues/1)")
    ap.add_argument("--vo-manifest", help="JSON baris->waktu VO (untuk jangkar BGM)")
    ap.add_argument("--room", default=None,
                    help="room tone wav (default: ~/workspace/map-collage/sfx/room.wav)")
    ap.add_argument("--no-room", action="store_true", help="tanpa room tone")
    ap.add_argument("--room-lu-below-vo", type=float, default=38.0,
                    help="room tone LU di bawah VO (usulan Opus: 38)")
    ap.add_argument("--vo-ref-lufs", type=float, default=None,
                    help="vo_ref_lufs episode yang dibekukan (satu nilai/episode)")
    ap.add_argument("--segment-offset-frames", type=int, default=0,
                    help="offset segmen dalam frame episode (fps 30)")
    ap.add_argument("--segment-offset-s", type=float, default=None,
                    help="offset segmen dalam detik (mengalahkan --segment-offset-frames)")
    ap.add_argument("--fps", type=float, default=FPS_DEFAULT)
    ap.add_argument("--episode-duration-s", type=float, default=None,
                    help="durasi episode (bila tidak diberi: offset + durasi segmen)")
    ap.add_argument("--stems-dir", help="direktori stem pra-master (default: <out>_stems)")
    ap.add_argument("--tmpdir", help="direktori kerja sementara (default: di dalam --stems-dir, "
                    "supaya tidak mengisi /tmp yang tmpfs)")
    ap.add_argument("--manifest", help="manifest JSON (default: <out>.manifest.json)")
    ap.add_argument("--wajib-final", action="store_true",
                    help="ANIMATIC (exit 3) diubah menjadi GAGAL (exit 1)")
    ap.add_argument("--placeholder-dir",
                    default=os.path.expanduser("~/workspace/map-collage/sfx"),
                    help="direktori kit SFX sintetis (hash-nya = placeholder)")
    ap.add_argument("--placeholder-sha256-file",
                    help="berkas daftar sha256 placeholder tambahan (satu per baris)")
    ap.add_argument("--target-i", type=float, default=TARGET_I)
    ap.add_argument("--target-tp", type=float, default=TARGET_TP)
    args = ap.parse_args(argv)

    manifest = {"alat": "mix_final.py (S-3 Tahap 0)",
                "status": None, "alasan": [], "exit_code": None}
    out_path = args.out
    final_out = out_path  # bisa berubah bila _ANIMATIC disisipkan

    def finish(code, status, alasan_extra=None):
        if alasan_extra:
            manifest["alasan"].extend(alasan_extra)
        manifest["status"] = status
        manifest["exit_code"] = code
        manifest["out"] = final_out
        mpath = args.manifest or (final_out + ".manifest.json")
        os.makedirs(os.path.dirname(os.path.abspath(mpath)), exist_ok=True)
        with open(mpath, "w") as f:
            json.dump(manifest, f, indent=2, ensure_ascii=False)
        print("status=%s exit=%d manifest=%s" % (status, code, mpath))
        for a in manifest["alasan"]:
            print("alasan: " + a)
        return code

    # -- prasyarat ------------------------------------------------------
    if not os.path.exists(args.vo):
        manifest["alasan"].append("VO tidak ada: %s" % args.vo)
        return finish(EXIT_TIDAK_BISA, "TIDAK_BISA_JALAN")
    if not ffmpeg_has_filter("alimiter"):
        manifest["alasan"].append(
            "filter alimiter TIDAK didukung ffmpeg ini "
            "(ffmpeg -h filter=alimiter gagal)")
        return finish(EXIT_TIDAK_BISA, "TIDAK_BISA_JALAN")

    try:
        video = probe_video(args.video) if args.video else None
    except Exception as e:
        manifest["alasan"].append("video tidak bisa dibaca: %s" % e)
        return finish(EXIT_TIDAK_BISA, "TIDAK_BISA_JALAN")

    if video is not None:
        seg_dur = video["durasi_dtk"]
        fps = video["fps"]
    else:
        _, x0 = probe_wav(args.vo)
        seg_dur = len(x0) / SR
        fps = args.fps
    if args.segment_offset_s is not None:
        offset_s = args.segment_offset_s
    else:
        offset_s = args.segment_offset_frames / fps
    ep_dur = args.episode_duration_s or (offset_s + seg_dur)
    ep_n = int(round(ep_dur * SR))
    seg_n = int(round(seg_dur * SR))
    manifest.update({
        "vo": os.path.abspath(args.vo), "vo_sha256": sha256_file(args.vo),
        "video": os.path.abspath(args.video) if args.video else None,
        "video_nb_frames": video["nb_frames"] if video else None,
        "video_fps": fps, "segmen_durasi_dtk": seg_dur,
        "segmen_offset_dtk": offset_s,
        "segmen_offset_frames": offset_s * fps,
        "episode_durasi_dtk": ep_dur})

    # Placeholder SFX: dikenali dari sha256 berkas.
    placeholder_hashes = set(PLACEHOLDER_SHA256_KNOWN)
    if args.placeholder_dir and os.path.isdir(args.placeholder_dir):
        for nm in os.listdir(args.placeholder_dir):
            if nm.lower().endswith(".wav") and nm != "room.wav":
                try:
                    placeholder_hashes.add(
                        sha256_file(os.path.join(args.placeholder_dir, nm)))
                except OSError:
                    pass
    if args.placeholder_sha256_file:
        with open(args.placeholder_sha256_file) as f:
            for line in f:
                line = line.strip()
                if line:
                    placeholder_hashes.add(line)
    manifest["placeholder_sha256_jumlah"] = len(placeholder_hashes)

    tmpdir = None
    stems_dir = args.stems_dir or (out_path + "_stems")
    os.makedirs(stems_dir, exist_ok=True)
    # Temp di dalam stems-dir (atau --tmpdir): /tmp mesin ini tmpfs 512 MB,
    # sementara satu stem float32 stereo ~70 MB — temp di /tmp pasti penuh.
    tmpdir = tempfile.mkdtemp(prefix="mix_final_tmp_",
                              dir=args.tmpdir or stems_dir)
    try:
        # -- ukur VO (mono + stereo) ------------------------------------
        vo_mono = measure_loudnorm(args.vo, stereo=False)
        vo_stereo = measure_loudnorm(args.vo, stereo=True)
        manifest["vo_mono"] = vo_mono
        manifest["vo_stereo"] = vo_stereo
        i_st = vo_stereo["input_i"]
        vo_ref = (args.vo_ref_lufs if args.vo_ref_lufs is not None else i_st)
        manifest["vo_ref_lufs"] = vo_ref
        manifest["vo_ref_lufs_sumber"] = (
            "dibekukan (--vo-ref-lufs)" if args.vo_ref_lufs is not None
            else "segment_measured (BUKAN nilai episode — bekukan satu nilai "
                 "untuk seluruh episode sebelum FINAL)")
        print("VO mono I=%.2f TP=%.2f | stereo I=%.2f TP=%.2f"
              % (vo_mono["input_i"], vo_mono["input_tp"],
                 i_st, vo_stereo["input_tp"]))

        # -- BGM: lint + bangun (koordinat episode) ----------------------
        bgm_stem_ep = np.zeros((ep_n, 2), dtype=np.float32)
        bgm_info, bgm_alasan = [], []
        if args.bgm:
            try:
                doc = json.load(open(args.bgm))
            except Exception as e:
                manifest["alasan"].append("BGM JSON tidak bisa dibaca: %s" % e)
                return finish(EXIT_TIDAK_BISA, "TIDAK_BISA_JALAN")
            pel = lint_bgm(doc)
            if pel:
                manifest["alasan"].extend("lint BGM: " + p for p in pel)
                return finish(EXIT_GAGAL, "GAGAL")
            if not args.vo_manifest:
                manifest["alasan"].append(
                    "BGM memakai jangkar baris tetapi --vo-manifest tidak diberi")
                return finish(EXIT_TIDAK_BISA, "TIDAK_BISA_JALAN")
            vo_map = load_vo_manifest(args.vo_manifest)
            try:
                bgm_stem_ep, bgm_info = build_bgm_stem_episode(
                    doc, vo_map, vo_ref, ep_n, tmpdir)
            except Exception as e:
                manifest["alasan"].append("BGM gagal dibangun: %s" % e)
                return finish(EXIT_TIDAK_BISA, "TIDAK_BISA_JALAN")
            audit = audit_bgm(doc, placeholder_hashes)
            manifest["bgm"] = {"berkas": os.path.abspath(args.bgm),
                               "penempatan": bgm_info,
                               "gerbang_aset": audit}
            for a in audit:
                if not a["lolos"]:
                    bgm_alasan.append(
                        "gerbang aset BGM %s tidak lolos lisensi: %s"
                        % (a["id"], "; ".join(a["masalah"])))
        else:
            bgm_alasan.append("BGM tidak ada (tanpa bed)")

        # -- SFX: bangun (koordinat episode) -----------------------------
        sfx_stem_ep = np.zeros((ep_n, 2), dtype=np.float32)
        sfx_info, sfx_alasan = [], []
        sfx_placeholder = False
        if args.sfx:
            try:
                sdoc = json.load(open(args.sfx))
            except Exception as e:
                manifest["alasan"].append("sfx_cues.json tidak bisa dibaca: %s" % e)
                return finish(EXIT_TIDAK_BISA, "TIDAK_BISA_JALAN")
            if not sdoc.get("cues"):
                sfx_alasan.append("sfx_cues.json ada tetapi cues kosong")
            else:
                try:
                    (sfx_stem_ep, sfx_info, sfx_placeholder,
                     peringatan_gain) = build_sfx_stem_episode(
                            sdoc, offset_s, ep_n, placeholder_hashes, tmpdir)
                except RuntimeError as e:
                    manifest["alasan"].append("SFX GAGAL: %s" % e)
                    return finish(EXIT_GAGAL, "GAGAL")
                audit = audit_sfx(sdoc, placeholder_hashes)
                manifest["sfx"] = {
                    "berkas": os.path.abspath(args.sfx),
                    "cues": sfx_info,
                    "gerbang_aset": audit,
                    "spesifikasi_gain_cue_db": {
                        "min": SFX_GAIN_AMAN_MIN_DB,
                        "max": SFX_GAIN_AMAN_MAX_DB,
                        "catatan": "batas aman tercatat; cue di luar "
                                   "rentang = peringatan manifest"},
                    "peringatan_gain": peringatan_gain}
                for w in peringatan_gain:
                    print("peringatan: " + w)
                for a in audit:
                    if not a["lolos"]:
                        sfx_alasan.append(
                            "gerbang aset SFX %s tidak lolos lisensi: %s"
                            % (a["id"], "; ".join(a["masalah"])))
        else:
            sfx_alasan.append("sfx_cues.json tidak ada")

        # -- room tone (koordinat episode) --------------------------------
        room_stem_ep = np.zeros((ep_n, 2), dtype=np.float32)
        room_info, room_alasan = None, []
        room_path = None if args.no_room else (
            args.room or DEFAULT_ROOM)
        if room_path and os.path.exists(room_path):
            room_stem_ep, room_info = build_room_stem_episode(
                room_path, vo_ref, args.room_lu_below_vo, ep_n, tmpdir)
            manifest["room"] = room_info
        elif room_path:
            room_alasan.append("room tone tidak ditemukan: %s" % room_path)
        else:
            room_alasan.append("room tone dimatikan (--no-room)")

        # -- potong jendela segmen ----------------------------------------
        a0 = int(round(offset_s * SR))
        sl = slice(a0, a0 + seg_n)
        stems = {
            "vo": None,  # diisi per percobaan limiter (di bawah)
            "bgm": bgm_stem_ep[sl].copy(),
            "sfx": sfx_stem_ep[sl].copy(),
            "room": room_stem_ep[sl].copy(),
        }
        for k in ("bgm", "sfx", "room"):
            if len(stems[k]) < seg_n:
                stems[k] = np.concatenate(
                    [stems[k], np.zeros((seg_n - len(stems[k]), 2),
                                        dtype=np.float32)], axis=0)

        # -- gain VO episode beku + limiter retry SFX/mix ------------------
        # Gain master TIDAK lagi loudnorm per segmen: satu gain episode dari
        # vo_ref untuk semua segmen, jadi beda gain antar-segmen hilang dan
        # plafon VO sama di tiap segmen.
        gain_episode_db = TARGET_I - vo_ref
        c_db = TARGET_TP - gain_episode_db - 0.3
        limit_lin = min(1.0, db_to_lin(c_db))
        manifest["gain_vo_episode_db"] = gain_episode_db
        manifest["master_gain_db"] = gain_episode_db
        manifest["C_dBTP_final"] = c_db
        manifest["limit_lin_final"] = limit_lin
        print("gain episode beku=%.2f dB (vo_ref=%.2f) C=%.2f dBTP"
              % (gain_episode_db, vo_ref, c_db))

        def simpan_stem(nama, x):
            os.makedirs(stems_dir, exist_ok=True)
            write_float32_wav(os.path.join(stems_dir, "%s.wav" % nama), x)
            manifest.setdefault("stems", {})[nama] = os.path.join(
                os.path.abspath(stems_dir), "%s.wav" % nama)
            manifest["stems_dir"] = os.path.abspath(stems_dir)

        # Stem disimpan SEBELUM percobaan master: tetap ada saat GAGAL.
        for k in ("bgm", "sfx", "room"):
            simpan_stem(k, stems[k])
        vo_stem, _ = build_vo_stem_limited(args.vo, limit_lin, tmpdir, "vo")
        vo_stem = vo_stem[:seg_n]
        if len(vo_stem) < seg_n:
            vo_stem = np.concatenate(
                [vo_stem, np.zeros((seg_n - len(vo_stem), 2),
                                   dtype=np.float32)], axis=0)
        stems["vo"] = vo_stem
        simpan_stem("vo", vo_stem)

        attempts = []
        meas1 = None
        master_wav = None
        sfx_kerja = stems["sfx"]
        sfx_sudah_dibatasi = False
        mix_ceiling_db = None
        mix = None
        for attempt in range(MAX_LIMITER_RETRIES + 1):
            mix = (vo_stem + stems["bgm"] + sfx_kerja
                   + stems["room"]).astype(np.float32)
            if mix_ceiling_db is not None:
                mix = apply_limiter_array(mix, mix_ceiling_db, tmpdir,
                                          "mix_a%d" % attempt)
            simpan_stem("sfx", sfx_kerja)
            simpan_stem("mix_premaster", mix)
            mix_wav = os.path.join(tmpdir, "mix_a%d.wav" % attempt)
            write_float32_wav(mix_wav, mix)
            # Mix sudah stereo; ukur apa adanya tanpa pan ulang.
            meas1 = measure_loudnorm(mix_wav, stereo=False)
            prediksi_i = meas1["input_i"] + gain_episode_db
            prediksi_tp = meas1["input_tp"] + gain_episode_db
            kelebihan = prediksi_tp - TARGET_TP
            rec = {"percobaan": attempt, "C_dBTP": c_db,
                   "limit_lin": limit_lin,
                   "gain_episode_db": gain_episode_db,
                   "lintasan_ukur": meas1,
                   "prediksi_I_lufs": prediksi_i,
                   "prediksi_TP_dbtp": prediksi_tp,
                   "kelebihan_db": kelebihan,
                   "sfx_dibatasi": sfx_sudah_dibatasi,
                   "mix_ceiling_dBTP": mix_ceiling_db}
            attempts.append(rec)
            print("percobaan %d: prediksi I=%.2f TP=%.2f kelebihan=%.2f"
                  % (attempt, prediksi_i, prediksi_tp, kelebihan))
            if kelebihan <= 0:
                break
            if attempt == MAX_LIMITER_RETRIES:
                break
            # Retry membatasi SFX lebih dulu (transien cue adalah penyebab
            # koinsidensi puncak), lalu mix pra-master. Plafon VO tidak
            # diturunkan: ia beku per episode.
            puncak_sfx = float(np.max(np.abs(sfx_kerja))) \
                if sfx_kerja.size else 0.0
            if not sfx_sudah_dibatasi and puncak_sfx > 1e-9:
                plafon_sfx_db = 20.0 * math.log10(puncak_sfx) \
                    - (kelebihan + 0.2)
                rec["retry"] = ("batasi stem SFX ke %.2f dBFS"
                                % plafon_sfx_db)
                sfx_kerja = apply_limiter_array(
                    sfx_kerja, plafon_sfx_db, tmpdir, "sfx_a%d" % attempt)
                sfx_sudah_dibatasi = True
            else:
                if mix_ceiling_db is None:
                    mix_ceiling_db = TARGET_TP - gain_episode_db - 0.2
                else:
                    mix_ceiling_db -= kelebihan + 0.2
                rec["retry"] = ("batasi mix pra-master ke %.2f dBFS"
                                % mix_ceiling_db)
        manifest["limiter_percobaan"] = attempts
        manifest["lintasan_ukur_final"] = meas1
        manifest["prediksi_I_lufs"] = attempts[-1]["prediksi_I_lufs"]
        manifest["prediksi_TP_dbtp"] = attempts[-1]["prediksi_TP_dbtp"]
        if attempts[-1]["kelebihan_db"] > 0:
            manifest["alasan"].append(
                "puncak mix tetap berlebih %.2f dB di atas target TP %.1f "
                "setelah %d percobaan (retry SFX/mix); stems tersimpan di %s"
                % (attempts[-1]["kelebihan_db"], TARGET_TP,
                   MAX_LIMITER_RETRIES + 1, os.path.abspath(stems_dir)))
            return finish(EXIT_GAGAL, "GAGAL")
        stems["sfx"] = sfx_kerja
        master = (mix * db_to_lin(gain_episode_db)).astype(np.float32)
        master_wav = os.path.join(tmpdir, "master.wav")
        write_float32_wav(master_wav, master)

        # -- mux / tulis keluaran -----------------------------------------
        if video is not None:
            if "_ANIMATIC" in os.path.basename(out_path):
                final_out = out_path
            else:
                # Nama final ditentukan sesudah status diketahui; tulis dulu
                # ke nama sementara, lalu ganti nama di akhir.
                final_out = out_path
            run(["ffmpeg", "-hide_banner", "-nostdin", "-y",
                 "-i", args.video, "-i", master_wav,
                 "-map", "0:v:0", "-map", "1:a:0",
                 "-af:a", "apad=whole_dur=%r" % seg_dur,
                 "-c:v", "copy", "-c:a", "aac", "-b:a", "320k",
                 final_out])
        else:
            run(["ffmpeg", "-hide_banner", "-nostdin", "-y",
                 "-i", master_wav, "-c:a", "aac", "-b:a", "320k", final_out])

        # -- ukur berkas akhir (ebur128) — SATU-SATUNYA hasil ukur --------
        if final_out.lower().endswith(".mp4"):
            i_akhir, tp_akhir = measure_ebur128(final_out)
        else:
            i_akhir, tp_akhir = measure_ebur128(final_out)
        manifest["akhir_I_lufs"] = i_akhir
        manifest["akhir_TP_dbtp"] = tp_akhir
        p = run(["ffprobe", "-v", "error", "-show_entries",
                 "format=duration", "-of", "json", final_out])
        dur_out = float(json.loads(p.stdout)["format"]["duration"])
        manifest["out_durasi_dtk"] = dur_out
        manifest["video_durasi_dtk"] = seg_dur
        manifest["selisih_durasi_dtk"] = dur_out - seg_dur
        print("akhir: I=%.2f LUFS TP=%.2f dBTP dur_out=%.3f video=%.3f"
              % (i_akhir, tp_akhir, dur_out, seg_dur))
    except (RuntimeError, OSError) as e:
        manifest["alasan"].append(str(e))
        return finish(EXIT_TIDAK_BISA, "TIDAK_BISA_JALAN")
    finally:
        if tmpdir:
            shutil.rmtree(tmpdir, ignore_errors=True)

    # -- gerbang + status --------------------------------------------------
    meter_lolos = (abs(i_akhir - TARGET_I) <= GATE_I_TOL
                   and tp_akhir <= GATE_TP_MAX)
    alasan = []
    alasan.extend(bgm_alasan)
    alasan.extend(sfx_alasan)
    alasan.extend(room_alasan)
    if args.vo_ref_lufs is None:
        alasan.append("vo_ref_lufs belum dibekukan untuk episode "
                      "(pakai nilai segmen ini)")
    if not meter_lolos:
        manifest["alasan"].append(
            "meter akhir GAGAL: I=%.2f (target -16 ±0,5), TP=%.2f "
            "(wajib <= -1,0)" % (i_akhir, tp_akhir))
        return finish(EXIT_GAGAL, "GAGAL")
    if alasan:
        # ANIMATIC: sisipkan _ANIMATIC bila belum ada di nama.
        base, ext = os.path.splitext(final_out)
        if "_ANIMATIC" not in os.path.basename(final_out):
            baru = base + "_ANIMATIC" + ext
            os.rename(final_out, baru)
            final_out = baru
            # manifest ikut nama baru
            mpath_lama = args.manifest or (out_path + ".manifest.json")
            mpath_baru = args.manifest or (final_out + ".manifest.json")
            if os.path.exists(mpath_lama) and mpath_lama != mpath_baru:
                pass  # manifest ditulis finish() ke path baru
        if args.wajib_final:
            return finish(EXIT_GAGAL, "GAGAL",
                         alasan_extra=["--wajib-final: ANIMATIC -> GAGAL"]
                         + alasan)
        return finish(EXIT_ANIMATIC, "ANIMATIC", alasan_extra=alasan)
    return finish(EXIT_FINAL, "FINAL")


if __name__ == "__main__":
    sys.exit(main())
