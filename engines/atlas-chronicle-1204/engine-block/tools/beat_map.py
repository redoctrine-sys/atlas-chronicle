#!/usr/bin/env python3
"""beat_map.py - alat ukur/diagnosis pace & beat map per shot (pra-VO).

STATUS: ALAT UKUR/DIAGNOSIS, BUKAN gerbang baru dan BUKAN aturan Skipper.
Ambang peringatan di sini berlabel [T] (usulan alat, belum dikalibrasi dari
klip terukur dan belum divonis telinga/mata Skipper); peringatan tidak
memblokir render dan tidak mengubah kata VO terkunci. Angka yang memang
sudah terkunci di tempat lain hanya DIBACA dan disebut sumbernya:
- rate VO 2,20 kata/dtk basis laju_naskah, Helio EN speed 92
  (skill produksi-vo §12, keputusan Skipper 2026-12-09; pita +-5%);
- jeda napas selingan ep2+ 3 dtk (Skipper 2026-12-22, klip uji JN4;
  menyimpang tanpa alasan_jeda_napas = ERROR ep2+ di preflight, bukan
  di alat ini);
- subtitle maks 2 baris x 42 karakter (Subtitle A terkunci ep2+);
- kepadatan SFX map-timeline <=6/menit + <=1 per 5 dtk [T]
  (skill pencipta-bgm-sfx §12);
- cue SFX penanda kata wajib terdeklarasi dengan kata pemicunya
  (pencipta-bgm-sfx, grammar editing taste [usulan uji] 2026-12-22;
  tanpa deklarasi = bukan penanda, kena larangan transien +-0,15 dtk).

Masukan: data-shot satu blok (field vo_teks_terkunci, act, pins, shields,
panel_kata_kunci, jeda_napas_dtk, dan bila ada field cue sfx_cues/cues/
bgm/hening) + config audio episode (bgm spans, sfx.block_rules).
Keluaran: JSON per shot + ringkasan teks. Durasi adalah ESTIMASI pra-VO
dari jumlah kata / rate, BUKAN pengukuran klip/VO; onset kata kunci dan
detik cue final tetap dihitung dari onset VO terukur (vo-manifest).

Lokasi: tools/ engine 1204 karena engine-block dipakai bersama ep1/ep2
(audio_timeline.py, preflight.py di sini); data hasil tinggal di
data-shot episode masing-masing.

Jalankan:
  python3 tools/beat_map.py \
    --data-shot ../../atlas-chronicle-1258/data-shot/blok04.json \
    --audio-config ../../atlas-chronicle-1258/engine-block/configs/episode_audio_1258.json \
    --out ../../atlas-chronicle-1258/data-shot/beat-map-blok04.json
"""
import argparse
import json
import re
import sys

RATE_VO_BAWAAN = 2.20          # kata/dtk, produksi-vo §12 (speed 92)
PITA_RATE = 0.05               # +-5% (produksi-vo §12)
JEDA_NAPAS_TERKUNCI_DTK = 3.0  # Skipper 2026-12-22 (JN4)
SUBTITLE_MAKS_BARIS = 2        # Subtitle A terkunci ep2+
SUBTITLE_MAKS_KARAKTER = 42
SFX_MAKS_PER_MENIT_T = 6       # [T] pencipta-bgm-sfx §12
SFX_JARAK_MIN_DTK_T = 5.0      # [T] pencipta-bgm-sfx §12
LOOP_MAKS_T = 1.6              # [T] bawaan --max-loops audio_timeline.py

# Ambang diagnosis alat ini sendiri [T]: belum dikalibrasi, bukan aturan.
AMBANG_T = {
    "info_baru_per_menit_padat": 36.0,   # >1 info baru per ~1,7 dtk
    "info_baru_min_shot_pendek": 3,
    "shot_pendek_dtk": 4.0,
    "label_dinyatakan_padat": 5,
    "label_padat_durasi_maks_dtk": 6.0,
    "subtitle_karakter_per_dtk_padat": 20.0,
    "shot_sangat_pendek_dtk": 2.5,
}

_TAG = re.compile(r"\[[^\]]*\]")
# Tahun berdiri sendiri ("By 1257," = tahun); "200,000" bukan 200 + 000.
_TAHUN = re.compile(r"(?<!\d)(?<!\d,)(1[0-9]{3}|[0-9]{3})(?!\d)(?!,\d)")
_ANGKA = re.compile(r"\b\d[\d,]*\b")
_KATA = re.compile(r"\d[\d,]*\d|\d|[A-Za-z][A-Za-z0-9'’\-]*")


def kata_vo(teks):
    """Kata VO basis laju_naskah: tag [..] dibuang, angka = 1 kata."""
    return _KATA.findall(_TAG.sub(" ", teks or ""))


def _norm(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def _subtitle_estimasi(teks, durasi_dtk):
    """Estimasi cue subtitle maks 2x42: bungkus kata per baris 42 kar,
    cue = maks 2 baris. Bukan pemecahan subtitle produksi."""
    kata = (teks or "").split()
    baris, kini = [], ""
    for k in kata:
        calon = (kini + " " + k).strip()
        if len(calon) <= SUBTITLE_MAKS_KARAKTER or not kini:
            kini = calon
        else:
            baris.append(kini)
            kini = k
    if kini:
        baris.append(kini)
    cue = (len(baris) + SUBTITLE_MAKS_BARIS - 1) // SUBTITLE_MAKS_BARIS
    karakter = len(_TAG.sub("", teks or "").strip())
    return {
        "cue_estimasi": cue,
        "baris_estimasi": len(baris),
        "karakter": karakter,
        "karakter_per_dtk": round(karakter / durasi_dtk, 1) if durasi_dtk else None,
        "kata_terpanjang_karakter": max((len(k) for k in kata), default=0),
    }


def _cue_shot(shot):
    """Cue terdeklarasi di shot, apa adanya dari field yang dikenal.
    Bentuk cue: dict {jenis, kata_pemicu/penanda/kata_kunci, deskripsi,
    durasi_dtk} atau string. Alat ini tidak mengarang cue."""
    cue = []
    for field in ("sfx_cues", "cues", "cue_audio"):
        for c in shot.get(field) or []:
            cue.append(c if isinstance(c, dict) else {"deskripsi": str(c)})
    for c in shot.get("hening") or []:
        d = dict(c) if isinstance(c, dict) else {"deskripsi": str(c)}
        d.setdefault("jenis", "HENING")
        cue.append(d)
    if shot.get("bgm"):
        cue.append({"jenis": "bed", "deskripsi": str(shot["bgm"])})
    return cue


def _penanda_cue(cue):
    for k in ("kata_pemicu", "penanda", "kata_kunci", "anchor_kata"):
        if cue.get(k):
            return str(cue[k])
    return None


def hitung_beat_map(data_shot, audio_cfg=None, rate=RATE_VO_BAWAAN,
                    terlihat_sebelumnya=None):
    """Hitung beat map satu blok. terlihat_sebelumnya: set nama ternormalisasi
    yang sudah disebut blok sebelumnya (info baru dihitung lintas blok bila
    pemanggil meneruskannya; bawaan hanya di dalam blok ini)."""
    audio_cfg = audio_cfg or {}
    terlihat = set(terlihat_sebelumnya or ())
    tahun_terlihat = set()
    shots_out, peringatan_blok = [], []
    total_kata = total_vo = total_jeda = 0.0
    total_info_baru = total_cue = 0
    offset = 0.0

    for shot in data_shot.get("shots") or []:
        kode = shot.get("kode") or "?"
        teks = shot.get("vo_teks_terkunci") or shot.get("vo_teks") or ""
        kata = kata_vo(teks)
        n_kata = len(kata)
        durasi_vo = n_kata / rate if rate else 0.0
        jeda = shot.get("jeda_napas_dtk")
        jeda_dtk = float(jeda) if isinstance(jeda, (int, float)) else 0.0
        durasi_total = durasi_vo + jeda_dtk

        # --- info baru: entitas/tempat terdeklarasi + tahun/angka di VO ---
        entitas = list(shot.get("act") or [])
        tempat = [p.get("nama") for p in shot.get("pins") or []
                  if isinstance(p, dict) and p.get("nama")]
        shield = [s.get("nama") for s in shot.get("shields") or []
                  if isinstance(s, dict) and s.get("nama")]
        dinyatakan = entitas + tempat + shield
        info_baru = []
        for nama in dinyatakan:
            kunci = _norm(nama)
            if kunci and kunci not in terlihat:
                terlihat.add(kunci)
                info_baru.append(nama)
        tahun = []
        for t in _TAHUN.findall(_TAG.sub(" ", teks)):
            if t not in tahun_terlihat:
                tahun_terlihat.add(t)
                tahun.append(t)
                info_baru.append("tahun " + t)
        angka_baru = [a for a in _ANGKA.findall(teks)
                      if a not in tahun and "," in a]
        for a in angka_baru:
            info_baru.append("angka " + a)

        label_dinyatakan = len(dinyatakan)
        per_menit = (len(info_baru) / durasi_vo * 60) if durasi_vo else 0.0
        sub = _subtitle_estimasi(teks, durasi_vo)
        cue = _cue_shot(shot)
        kata_kunci = shot.get("panel_kata_kunci")

        peringatan = []
        if durasi_vo and per_menit >= AMBANG_T["info_baru_per_menit_padat"]:
            peringatan.append(
                "[T] padat: %d info baru dalam %.1f dtk estimasi "
                "(%.0f/menit >= ambang alat %.0f/menit)"
                % (len(info_baru), durasi_vo, per_menit,
                   AMBANG_T["info_baru_per_menit_padat"]))
        if (durasi_vo < AMBANG_T["shot_pendek_dtk"]
                and len(info_baru) >= AMBANG_T["info_baru_min_shot_pendek"]):
            peringatan.append(
                "[T] shot pendek %.1f dtk memuat %d info baru"
                % (durasi_vo, len(info_baru)))
        if (label_dinyatakan >= AMBANG_T["label_dinyatakan_padat"]
                and durasi_vo < AMBANG_T["label_padat_durasi_maks_dtk"]):
            peringatan.append(
                "[T] %d label dinyatakan (act+pin+shield) dalam %.1f dtk"
                % (label_dinyatakan, durasi_vo))
        if 0 < durasi_vo < AMBANG_T["shot_sangat_pendek_dtk"]:
            peringatan.append("[T] shot sangat pendek: %.1f dtk estimasi VO"
                              % durasi_vo)
        if sub["kata_terpanjang_karakter"] > SUBTITLE_MAKS_KARAKTER:
            peringatan.append(
                "kata %d karakter melebihi baris subtitle %d karakter"
                % (sub["kata_terpanjang_karakter"], SUBTITLE_MAKS_KARAKTER))
        if (sub["karakter_per_dtk"] or 0) > AMBANG_T["subtitle_karakter_per_dtk_padat"]:
            peringatan.append(
                "[T] subtitle padat: %.1f karakter/dtk estimasi (> %.0f)"
                % (sub["karakter_per_dtk"],
                   AMBANG_T["subtitle_karakter_per_dtk_padat"]))
        if kata_kunci and _norm(kata_kunci) not in _norm(teks):
            peringatan.append(
                "panel_kata_kunci %r tidak ditemukan di teks VO shot ini"
                % kata_kunci)
        if shot.get("panel") and shot.get("panel") != "selingan" and not kata_kunci:
            peringatan.append("panel %r tanpa panel_kata_kunci (jangkar kata "
                              "panel belum terdeklarasi)" % shot["panel"])

        # --- jeda napas: hanya bila field ada / shot selingan ---
        mode = shot.get("mode") or shot.get("level") or ""
        if jeda is not None and float(jeda) != JEDA_NAPAS_TERKUNCI_DTK \
                and not shot.get("alasan_jeda_napas"):
            peringatan.append(
                "jeda_napas_dtk=%s menyimpang dari 3 dtk terkunci tanpa "
                "alasan_jeda_napas (aturan ep2+ di preflight; alat ini "
                "hanya menandai)" % jeda)
        if mode == "selingan" and jeda is None:
            peringatan.append("shot selingan tanpa jeda_napas_dtk "
                              "(terkunci 3 dtk ep2+)")

        # --- cue: penanda kata + hening ---
        cue_out = []
        for c in cue:
            penanda = _penanda_cue(c)
            jenis = c.get("jenis") or "SFX"
            catatan = []
            if jenis.upper() != "BED" and not penanda:
                catatan.append("cue tanpa penanda kata terdeklarasi "
                               "(bukan penanda menurut grammar [usulan uji])")
            elif penanda and _norm(penanda) not in _norm(teks):
                catatan.append("kata penanda %r tidak ada di teks VO shot ini"
                               % penanda)
            if jenis.upper() == "HENING" and isinstance(
                    c.get("durasi_dtk"), (int, float)) \
                    and not 1.0 <= float(c["durasi_dtk"]) <= 2.0:
                catatan.append("[T] hening %.1f dtk di luar 1-2 dtk umum "
                               "(jeda napas 3 dtk adalah hal lain)"
                               % c["durasi_dtk"])
            cue_out.append({"jenis": jenis, "penanda_kata": penanda,
                            "deskripsi": c.get("deskripsi"),
                            "peringatan": catatan})
            peringatan.extend(catatan)

        shots_out.append({
            "kode": kode,
            "mode": mode or None,
            "offset_estimasi_dtk": round(offset, 2),
            "kata_vo": n_kata,
            "durasi_vo_estimasi_dtk": round(durasi_vo, 2),
            "durasi_vo_rentang_dtk": [
                round(n_kata / (rate * (1 + PITA_RATE)), 2),
                round(n_kata / (rate * (1 - PITA_RATE)), 2)],
            "jeda_napas_dtk": jeda,
            "durasi_shot_estimasi_dtk": round(durasi_total, 2),
            "info_baru": info_baru,
            "info_baru_per_menit": round(per_menit, 1),
            "label_dinyatakan": {
                "act": entitas, "pin": tempat, "shield": shield,
                "jumlah": label_dinyatakan,
                "per_menit": round(label_dinyatakan / durasi_vo * 60, 1)
                if durasi_vo else None},
            "panel_kata_kunci": kata_kunci,
            "subtitle": sub,
            "cue_direncanakan": cue_out,
            "peringatan": peringatan,
        })
        offset += durasi_total
        total_kata += n_kata
        total_vo += durasi_vo
        total_jeda += jeda_dtk
        total_info_baru += len(info_baru)
        total_cue += len(cue_out)

    # --- tingkat blok: audio masih kertas? cue config? loop? ---
    bgm = audio_cfg.get("bgm") or []
    sfx_cfg = audio_cfg.get("sfx") or {}
    block_rules = sfx_cfg.get("block_rules") or []
    if audio_cfg and not bgm:
        peringatan_blok.append(
            "config audio: bgm kosong - belum ada bed/span BGM terencana "
            "(audio masih kertas)")
    if audio_cfg and not block_rules and total_cue == 0:
        peringatan_blok.append(
            "config audio: sfx.block_rules kosong dan tidak ada cue "
            "terdeklarasi di data-shot - belum ada cue SFX terencana")
    for span in bgm:
        if not isinstance(span, dict):
            continue
        trek = span.get("track_durasi_dtk") or span.get("durasi_trek_dtk")
        span_dtk = span.get("durasi_dtk")
        if trek and span_dtk and float(span_dtk) / float(trek) > LOOP_MAKS_T:
            peringatan_blok.append(
                "[T] span BGM %r loop %.2fx trek (> %.1f, bawaan "
                "audio_timeline)" % (span.get("id"),
                                     float(span_dtk) / float(trek), LOOP_MAKS_T))
    if total_vo and total_cue / total_vo * 60 > SFX_MAKS_PER_MENIT_T:
        peringatan_blok.append(
            "[T] kepadatan cue %.1f/menit melebihi %d/menit "
            "(pencipta-bgm-sfx §12)" % (total_cue / total_vo * 60,
                                        SFX_MAKS_PER_MENIT_T))

    terpadat = max(shots_out, key=lambda s: s["info_baru_per_menit"],
                   default=None)
    return {
        "_status": ("Beat map DIAGNOSIS pra-VO: durasi estimasi dari kata/rate, "
                    "BUKAN pengukuran klip/VO, BUKAN gerbang, BUKAN aturan "
                    "Skipper. Ambang [T] usulan alat belum terkalibrasi."),
        "blok": data_shot.get("blok"),
        "metode": {
            "rate_vo_kata_per_dtk": rate,
            "rate_sumber": "produksi-vo §12: Helio EN speed 92, target 2,20 "
                           "kata/dtk basis laju_naskah, pita +-5%",
            "info_baru": "act/pin/shield pertama dinyatakan di blok ini + "
                         "tahun/angka pertama di teks VO (lintas blok hanya "
                         "bila pemanggil meneruskan terlihat_sebelumnya)",
            "label_dinyatakan": "jumlah act+pin+shield terdeklarasi di "
                                "data-shot (bukan label yang benar-benar "
                                "tergambar renderer)",
            "subtitle": "estimasi bungkus maks 2x42 karakter",
            "ambang_T": AMBANG_T,
        },
        "ringkasan": {
            "jumlah_shot": len(shots_out),
            "total_kata_vo": int(total_kata),
            "total_durasi_vo_estimasi_dtk": round(total_vo, 2),
            "total_jeda_napas_dtk": round(total_jeda, 2),
            "total_durasi_blok_estimasi_dtk": round(total_vo + total_jeda, 2),
            "total_info_baru": total_info_baru,
            "total_cue_direncanakan": total_cue,
            "shot_terpadat": ({"kode": terpadat["kode"],
                               "info_baru_per_menit":
                                   terpadat["info_baru_per_menit"],
                               "info_baru": terpadat["info_baru"]}
                              if terpadat else None),
            "jumlah_peringatan_shot": sum(len(s["peringatan"])
                                          for s in shots_out),
            "jumlah_peringatan_blok": len(peringatan_blok),
        },
        "peringatan_blok": peringatan_blok,
        "shots": shots_out,
        "_terlihat": sorted(terlihat),
    }


def ringkasan_teks(hasil):
    r = hasil["ringkasan"]
    baris = [
        "Beat map %s (diagnosis pra-VO, bukan gerbang/aturan)" % hasil["blok"],
        "shot %d | kata VO %d | VO estimasi %.1f dtk | jeda napas %.1f dtk "
        "| blok estimasi %.1f dtk | info baru %d | cue terencana %d"
        % (r["jumlah_shot"], r["total_kata_vo"],
           r["total_durasi_vo_estimasi_dtk"], r["total_jeda_napas_dtk"],
           r["total_durasi_blok_estimasi_dtk"], r["total_info_baru"],
           r["total_cue_direncanakan"]),
    ]
    if r["shot_terpadat"]:
        baris.append("terpadat: %s %.0f info-baru/menit %s"
                     % (r["shot_terpadat"]["kode"],
                        r["shot_terpadat"]["info_baru_per_menit"],
                        r["shot_terpadat"]["info_baru"]))
    for s in hasil["shots"]:
        baris.append(
            "%-6s %-10s %3d kata %5.1f dtk  info-baru %d (%4.0f/mnt)  "
            "label %d  cue %d%s"
            % (s["kode"], s["mode"] or "-", s["kata_vo"],
               s["durasi_shot_estimasi_dtk"], len(s["info_baru"]),
               s["info_baru_per_menit"], s["label_dinyatakan"]["jumlah"],
               len(s["cue_direncanakan"]),
               "  ! " + "; ".join(s["peringatan"]) if s["peringatan"] else ""))
    for p in hasil["peringatan_blok"]:
        baris.append("BLOK ! " + p)
    return "\n".join(baris)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data-shot", required=True)
    ap.add_argument("--audio-config")
    ap.add_argument("--out")
    ap.add_argument("--rate", type=float, default=RATE_VO_BAWAAN,
                    help="kata/dtk (bawaan 2,20 produksi-vo §12)")
    a = ap.parse_args(argv)
    with open(a.data_shot, encoding="utf-8") as f:
        data = json.load(f)
    cfg = None
    if a.audio_config:
        with open(a.audio_config, encoding="utf-8") as f:
            cfg = json.load(f)
    hasil = hitung_beat_map(data, cfg, rate=a.rate)
    hasil.pop("_terlihat", None)
    print(ringkasan_teks(hasil))
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            json.dump(hasil, f, ensure_ascii=False, indent=1)
            f.write("\n")
        print("ditulis: " + a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
