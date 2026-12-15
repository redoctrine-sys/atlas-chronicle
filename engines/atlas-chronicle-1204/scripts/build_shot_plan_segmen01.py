"""Bangun shot-plan-segmen-01.json (pilot 1204, naskah v3.4.3) dari data.

Sumber data (bukan literal di skrip ini — teks layar hidup di data JSON):
- segmen-01/data-event-segmen-01.json (baris VO + 15 event + pin/K17)
- segmen-01/vo/vo-manifest.json (durasi WAV) + timeline-segmen-01.json
  (mulai_file per baris) + onset-terukur.json (onset silencedetect)
- produksi-1204/peta/garis-v4/indeks.json (polity ber-wash + tetangga)
- produksi-1204/naskah/naskah-1204-v3.4.3-padat.md (verifikasi baris VO)
- produksi-1204/direktori-event.md (verifikasi tanggal presisi hari)

Aturan yang diterapkan (lihat laporan plan untuk rincian + penyimpangan):
- skema plan pilot v3.3 (versi_skema 2); satu shot per baris VO (27 shot);
  total segmen 179,827 dtk; jeda antar-baris 0,637 dtk terukur (bukan faktor).
- TANPA jeda pra-VO 1,2 dtk; wash pertama Ayyubid (V015) dicatat telat.
- 11 keputusan checkpoint (rebased ke v3.4.3); koreksi tag prolog K17;
  SH010 opsi 2 (dua_beat V011); penanda kilas balik N1=A; 6a opsi A + 6b.
- v4 (keputusan Skipper 2026-12-11): teks kartu/panel ev_011 =
  "Elected January 1198; months later he called…" (chip "January 1198"
  TETAP, dari ticker); K17 dikecualikan eksplisit untuk segmen ini (tile AK
  dipertahankan); kartu ev_010 tetap klausa pertama Opus #9 (46 kar).
- Subtitle: pemecah S3 + build_cues disalin verbatim dari
  build_shot_plan_v3.3.py (blok helper di bawah, bukan ditulis ulang).

Keluaran: segmen-01/shot-plan-segmen-01.json. TIDAK menyentuh shot_plan.json
pilot, project.json, assets.json, naskah, VO/still tes, video tes. Tanpa commit.
"""

import hashlib
import json
import os
import re
import sys
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
SEG = BASE / "segmen-01"
DATA = SEG / "data-event-segmen-01.json"
NASKAH = BASE / "naskah" / "naskah-1204-v3.4.3-padat.md"
MANIFEST = SEG / "vo" / "vo-manifest.json"
TIMELINE = SEG / "vo" / "timeline-segmen-01.json"
ONSET = SEG / "vo" / "onset-terukur.json"
INDEKS = BASE / "peta" / "garis-v4" / "indeks.json"
DIREKTORI = BASE / "direktori-event.md"
OUT = SEG / "shot-plan-segmen-01.json"
LINT = Path("../../../skills/story-and-shots/scripts/rencana_cek.py")

Z1 = 0.989
Z2 = 2.2
Z3 = 3.2
TRANSIT_Z = 1.4
JEDA_ANTAR_BARIS = 0.637
S7_GESER_MAKS = 0.4
S7_MARGIN_DTK = 0.15  # ronde 1: wash harus selesai 0,15 dtk sebelum panel masuk
PANEL_MIN_S = 6.0
TOL_6B = 0.40
RENTANG_BAB = {
    "I": ["1198-01-01", "1204-03-31"],
    "II": ["1204-01-01", "1204-12-31"],
    "III": ["1205-01-01", "1210-12-31"],
    "LOMPAT-MAJU": ["1198-01-01", "1204-03-31"],
}
PROLOG_SPAN = ("LOMPAT-MAJU", "PROLOG", "PUTAR")
WILAYAH_LOKASI = {"champagne", "the steppe", "the onon river", "kerait",
                  "naiman", "normandy"}
TAG_SINGKAT = {"Écry-sur-Aisne": "ÉCRY"}
STOPWORDS = {"the", "a", "an", "and", "or", "but", "of", "to", "in", "on",
             "at", "by", "for", "with", "from", "as", "is", "was", "were",
             "are", "be", "been", "being", "has", "have", "had", "will",
             "would", "can", "could", "shall", "should", "may", "might",
             "must", "do", "does", "did", "he", "she", "it", "they", "we",
             "you", "his", "her", "their", "its", "our", "your", "this",
             "that", "these", "those", "there", "here", "when", "where",
             "why", "how", "what", "who", "whom", "whose", "which",
             "while", "after", "before", "since", "until", "than", "then",
             "so", "yet", "nor", "both", "each", "every", "all", "any",
             "no", "not", "only", "just", "even", "still", "already",
             "soon", "later", "first", "next", "also", "more", "most",
             "own", "same", "such", "too", "very", "over", "under",
             "again", "further", "once", "out", "up", "down", "off",
             "above", "below", "between", "through", "during", "against",
             "into", "upon", "about", "across", "behind", "beyond",
             "plus", "except", "per", "via"}

# === SUBTITLE HELPERS (disalin verbatim dari build_shot_plan_v3.3.py) ===
WEAK_END = {"and", "or", "but", "of", "to", "in", "on", "at", "the", "a", "an",
            "with", "from", "for", "by", "as", "is", "was", "were", "his",
            "her", "their", "its", "he", "she", "it", "that", "this"}
NAME_PATTERNS = [
    re.compile(r"\b[A-Z][a-z]+ (?:of|the|de|al-|ibn|bin) [A-Z][a-z]+\b"),
    re.compile(r"\b[A-Z][a-z]+ (?:III|II|IV|V|VI|VII|VIII|IX|X)\b"),
    re.compile(r"\b(?:Qutb Minar|Secret History|Liber Abaci|Mishneh Torah|"
               r"Tabaqat-i-Nasiri|Jami' al-Tawarikh|Hagia Sophia|Château Gaillard|"
               r"Le Goulet|Écry-sur-Aisne|Western Xia|Great Jin|Southern Song|"
               r"Song dynasty|Kaixi campaign|the Oxus|the steppe|Genghis Khan|"
               r"Michael the Eighth|Innocent the Third|Celestine the Third|"
               r"Jayavarman the Seventh)\b"),
]
# Pemecah klausa (Opus review v3.3 A4): batas klausa = koma/semikolon/titik-dua,
# em-dash, atau sebelum konjungsi/subordinator.
KLAUSA_SPLIT = re.compile(
    r"(?<=[,;:])\s+|\s+—\s+|\s+(?=(?:and|but|so|yet|while|when|after|before|since|as|though|although|because|if|then|than)\b)",
    re.I)

# ---------------------------------------------------------------- parser

def protect_names(text):
    out, spans = text, []
    for pat in NAME_PATTERNS:
        def repl(m):
            spans.append(m.group(0))
            return "\u00a0".join(m.group(0).split(" "))
        out = pat.sub(repl, out)
    return out

def _split_lines_lama(text, maxlen=42):
    """PEMECAH LAMA (pra-S3) — dipertahankan VERBATIM hanya sebagai penentu
    partisi kata per cue + timing di build_cues. Teks yang ditampilkan TIDAK
    berasal dari sini. Alasan: jumlah kata per cue dikunci SRT W4
    (buat_srt_animatic.py BUNGKUS_ULANG) dan waktu mulai/selesai tiap cue
    tidak boleh berubah (target_durasi tetap 2105,387). Pemecah ini MEMBUANG
    "—" (bug S3) — itulah yang diperbaiki split_lines di bawah."""
    t = protect_names(text)
    clauses = [c.strip() for c in KLAUSA_SPLIT.split(t)]
    clauses = [c for c in clauses if c]
    lines = []
    for cl in clauses:
        if len(cl) <= maxlen:
            if lines and len(lines[-1]) + 1 + len(cl) <= maxlen:
                lines[-1] = lines[-1] + " " + cl
            else:
                lines.append(cl)
        else:
            # klausa panjang: pecah kata-per-kata (greedy)
            for w in cl.split(" "):
                if not lines or len(lines[-1]) + 1 + len(w) > maxlen:
                    lines.append(w)
                else:
                    lines[-1] = lines[-1] + " " + w
    # pindah kata lemah di ujung baris ke baris berikut bila muat
    for i in range(len(lines) - 1):
        ws = lines[i].split(" ")
        if ws and ws[-1].strip("\u00a0").lower().strip(".,;:!?") in WEAK_END:
            nxt = ws[-1] + " " + lines[i + 1]
            if len(nxt) <= maxlen:
                lines[i] = " ".join(ws[:-1])
                lines[i + 1] = nxt
    return [l.replace("\u00a0", " ") for l in lines]

# S3 (revisi animatic 3 menit, 2026-12-09; map-timeline §4 butir 1-4):
# "Post miserabile" = nama bulla (W4: utuh). HANYA dipakai pemecah baru —
# TIDAK ditambahkan ke NAME_PATTERNS supaya _split_lines_lama (dan dengan
# itu partisi kata per cue + timing) tidak berubah.
NAME_PATTERNS_S3 = NAME_PATTERNS + [re.compile(r"\bPost miserabile\b")]
# Kata yang tidak boleh mengakhiri baris (S3): kata lemah lama (WEAK_END)
# + aux/modal + penentu/posesif + "no/not/than" — mengakhirinya membelah
# frasa (had|become, no|longer, the|twenty-first, was|no longer a bull).
AKHIR_BARIS_LEMAH_S3 = WEAK_END | {
    "had", "has", "have", "will", "would", "can", "could", "shall",
    "should", "may", "might", "must", "do", "does", "did", "be", "been",
    "being", "am", "are", "no", "not", "than",
    "my", "our", "your", "these", "those", "each", "every"}
# Baris baru sebaiknya tidak diawali penentu ("a/an/the") atau "to"
# (infinitif) bila pecahnya bukan di tanda baca — frasa ("to gather",
# "a recruiting ground") terbelah dari kata kerjanya.
AWAL_LANJUTAN = {"a", "an", "the", "to"}
# (cuplikan_teks, level) — kelompok kata yang pemecah S3-nya butuh
# pelonggaran (seharusnya kosong; dibaca build_shots jadi peringatan).
S3_LONGGAR = []
# Cuplikan baris yang cue-nya diseimbangkan ulang (cue 1 kata digabung /
# dipindah kata — hanya di luar SH001–SH030; dibaca build_shots).
S3_SEIMBANG = []


def _protect_names_s3(text):
    """protect_names + 'Post miserabile' (nama bulla, W4: utuh)."""
    out = protect_names(text)
    return NAME_PATTERNS_S3[-1].sub(
        lambda m: "\u00a0".join(m.group(0).split(" ")), out)


def _satuan_subtitle(text):
    """Tokenisasi teks jadi satuan tak-terpisah untuk pemecah S3.
    Kembalikan list dict {tampil, kata, dash}: `tampil` = teks satuan
    (nama memakai spasi biasa), `kata` = jumlah kata dalam satuan,
    `dash` = True bila kata terakhir satuan diikuti " —" di naskah
    (tanda pisah menempel pada kata sebelumnya; tampil sebagai " —")."""
    t = _protect_names_s3(text)
    satuan = []
    for raw in t.split(" "):
        if raw == "—":
            if satuan:
                satuan[-1]["dash"] = True
            continue
        if raw.endswith("—") and len(raw) > 1:
            raw, dash = raw[:-1], True
        else:
            dash = False
        if not raw:
            continue
        satuan.append({"tampil": raw.replace("\u00a0", " "),
                       "kata": raw.count("\u00a0") + 1, "dash": dash})
    return satuan


def _tampil_baris(satuan):
    """Rangkai satuan jadi satu baris tampilan (' —' menempel kata sebelumnya)."""
    return " ".join(s["tampil"] + (" —" if s["dash"] else "") for s in satuan)


def _pack_words(satuan, maxlen=42):
    """Bungkus satuan jadi baris (S3): <=maxlen kar, tiap baris >=2 kata,
    nama utuh, tanpa baris berakhir kata lemah. Partisi berbiaya terkecil
    (DP): baris pendek (ketidakseimbangan) + penalti pecah (0 sesudah .!? ;
    1 sesudah ,;:— ; 4 di tengah frasa; +3 bila baris berikut diawali
    penentu tanpa tanda baca sebelumnya) — pecah diutamakan di tanda baca,
    dan kata kerja|objek / preposisi|objek tidak terbelah bila ada
    alternatif (acuan: BUNGKUS_ULANG SRT W4). Bila tak ada partisi yang
    memenuhi batas keras, batas dilonggarkan bertahap (kata lemah di ujung,
    lalu baris 1 kata) supaya selalu ada hasil; dicatat di S3_LONGGAR."""
    n = len(satuan)
    if n == 0:
        return []
    if sum(s["kata"] for s in satuan) <= 1:
        return [_tampil_baris(satuan)]

    def _kata_bersih(teks):
        return teks.lower().strip(".,;:!?\"'”’")

    def _coba(longgar):
        INF = float("inf")
        dp = [INF] * (n + 1)
        pil = [-1] * (n + 1)
        dp[0] = 0.0
        for i in range(1, n + 1):
            for j in range(i):
                if dp[j] == INF:
                    continue
                sub = satuan[j:i]
                if sum(s["kata"] for s in sub) < 2 and longgar < 2:
                    continue
                teks = _tampil_baris(sub)
                if len(teks) > maxlen:
                    continue
                if longgar < 1 and i < n:
                    # Baris TERAKHIR kelompok tidak dicek: kata lemah di
                    # ujung kalimat/cue ("... wrote it.", "... to") sah —
                    # yang dilarang hanya membelah frasa DI TENGAH cue.
                    akhir = _kata_bersih(sub[-1]["tampil"].rsplit(" ", 1)[-1])
                    if akhir in AKHIR_BARIS_LEMAH_S3:
                        continue
                biaya = ((maxlen - len(teks)) ** 2) / 50.0
                if i < n:
                    if teks.endswith((".", "!", "?")):
                        pass  # pecah sesudah akhir kalimat: gratis
                    else:
                        if teks.endswith((",", ";", ":", "—")):
                            biaya += 1.0
                        else:
                            biaya += 4.0
                            awal = _kata_bersih(satuan[i]["tampil"].split(" ", 1)[0])
                            if awal in AWAL_LANJUTAN:
                                biaya += 3.0
                        # Tahun melanjutkan frasa tanggal ("November, 1199"):
                        # jangan pisahkan bulan dari tahunnya (bukan akhir
                        # kalimat — tahun di awal kalimat baru tidak kena).
                        awal = _kata_bersih(satuan[i]["tampil"].split(" ", 1)[0])
                        if re.fullmatch(r"\d{4}[,.]?", awal):
                            biaya += 6.0
                if dp[j] + biaya < dp[i]:
                    dp[i] = dp[j] + biaya
                    pil[i] = j
        if dp[n] == INF:
            return None
        garis, i = [], n
        while i > 0:
            j = pil[i]
            garis.append(_tampil_baris(satuan[j:i]))
            i = j
        return list(reversed(garis))

    for longgar in (0, 1, 2):
        hasil = _coba(longgar)
        if hasil is not None:
            if longgar:
                S3_LONGGAR.append((_tampil_baris(satuan)[:60], longgar))
            return hasil
    # Tak terjangkau (satu satuan > maxlen): paksa satu baris per satuan.
    return [_tampil_baris([s]) for s in satuan]


def split_lines(text, maxlen=42):
    """Pecah teks jadi baris subtitle <=42 kar (S3, revisi 2026-12-09):
    tanda pisah "—" dari naskah DIPERTAHANKAN (menempel kata sebelumnya,
    bukan dibuang dan bukan diganti koma — sama dengan SRT W4); tiap baris
    >=2 kata (kata yatim "them"/"ground" bergabung ke baris sebelumnya
    lewat bungkus ulang); nama (NAME_PATTERNS + 'Post miserabile') tidak
    pernah dipotong; pecah diutamakan di tanda baca, tanpa belahan
    kata kerja|objek atau preposisi|objek yang bisa dihindari
    (map-timeline §4 butir 1-4; acuan: BUNGKUS_ULANG SRT W4)."""
    return _pack_words(_satuan_subtitle(text), maxlen)

def build_cues(text, durasi, t_start, onset):
    """Cue subtitle per keputusan 4: <=42 kar/baris, <=2 baris/cue,
    1.0-7.0 dtk/cue, <=20 kar/dtk. Timing proporsional karakter.
    (S3, revisi 2026-12-09) Partisi kata per cue + waktu cue = persis
    builder lama (_split_lines_lama): jumlah kata per cue tidak berubah
    (SRT W4 mengunci jumlah kata per cue) dan waktu mulai/selesai tiap cue
    tidak berubah (target_durasi tetap). Yang dibungkus ulang hanya BARIS
    di dalam tiap cue (split_lines: "—" dipertahankan, tanpa baris yatim,
    tanpa belahan kata kerja|objek)."""
    lines_lama = _split_lines_lama(text)
    n_cues = max((durasi + 6.999) // 7, (len(lines_lama) + 1) // 2)
    n_cues = int(n_cues)
    # bagi baris LAMA ke cue se-merata mungkin (maks 2 baris/cue) — partisi
    # kata per cue inilah yang dipertahankan (timing + jumlah kata per cue).
    groups_lama = [[] for _ in range(n_cues)]
    for i, ln in enumerate(lines_lama):
        groups_lama[min(i * n_cues // max(len(lines_lama), 1), n_cues - 1)].append(ln)
    groups_lama = [g for g in groups_lama if g]
    # S3: cue 1 kata (baris yatim antarcue, warisan pemecah lama — mis.
    # "Louis." di akhir shot) — pindah kata terakhir cue sebelumnya ke cue
    # ini supaya tiap cue >=2 kata; bila cue sebelumnya ikut menipis,
    # gabungkan saja. Hanya terjadi di luar SH001–SH030 (partisi SRT W4
    # tak tersentuh); jumlah cue/waktu cue berubah seperlunya, tetap
    # mengikuti plan (span proporsional karakter, total durasi tetap).
    def _n_kata_group(g):
        return sum(t.count("\u00a0") + 1 for ln in g for t in ln.split(" "))
    _i = 0
    while _i < len(groups_lama):
        if _n_kata_group(groups_lama[_i]) < 2 and len(groups_lama) > 1:
            if _i == 0:
                groups_lama[1] = groups_lama[0] + groups_lama[1]
                del groups_lama[0]
                S3_SEIMBANG.append(text[:60] + " (gabung awal)")
                continue
            _prev = groups_lama[_i - 1]
            _toks = _prev[-1].split(" ")
            _pindah = _toks[-1]
            if _n_kata_group(_prev) - (_pindah.count("\u00a0") + 1) >= 2:
                _prev[-1] = " ".join(_toks[:-1])
                if not _prev[-1]:
                    _prev.pop()
                groups_lama[_i][0] = _pindah + " " + groups_lama[_i][0]
                S3_SEIMBANG.append(text[:60])
            else:
                groups_lama[_i - 1] = _prev + groups_lama[_i]
                del groups_lama[_i]
                S3_SEIMBANG.append(text[:60] + " (gabung)")
                continue
        _i += 1
    total_chars = sum(len(l) for l in lines_lama)
    spans = []
    for g in groups_lama:
        chars = sum(len(l) for l in g)
        spans.append((chars / total_chars) * durasi if total_chars else durasi)
    # Clamp tiap cue ke [1.0, 7.0] dtk (Keputusan 4) dengan redistribusi waktu
    # antar-cue; total durasi tetap. Bila tidak muat, gabungkan cue terkecil.
    def _clamp(sp):
        sp = list(sp)
        for _ in range(20):
            kecil = [i for i, v in enumerate(sp) if v < 1.0 - 1e-9]
            besar = [i for i, v in enumerate(sp) if v > 7.0 + 1e-9]
            if not kecil and not besar:
                return sp
            if kecil and len(sp) > 1:
                i = min(kecil, key=lambda k: sp[k])
                donor = max(range(len(sp)), key=lambda k: sp[k])
                if sp[donor] <= 1.0 + 1e-9:
                    # tidak ada donor: gabungkan cue terkecil ke tetangganya
                    j = i + 1 if i + 1 < len(sp) else i - 1
                    sp[j] += sp[i]
                    del sp[i]
                    return _clamp(sp) if len(sp) > 1 else sp
                ambil = min(1.0 - sp[i], sp[donor] - 1.0)
                sp[i] += ambil
                sp[donor] -= ambil
                continue
            if besar:
                i = max(besar, key=lambda k: sp[k])
                kelebihan = sp[i] - 7.0
                sp[i] = 7.0
                penerima = [k for k in range(len(sp)) if k != i and sp[k] < 7.0]
                if not penerima:
                    return sp
                for k in penerima:
                    tambah = min(kelebihan, 7.0 - sp[k])
                    sp[k] += tambah
                    kelebihan -= tambah
                    if kelebihan <= 1e-9:
                        break
                if kelebihan > 1e-9:
                    return sp
                continue
            return sp
        return sp
    spans = _clamp(spans)
    # bila cue digabung, kelompokkan ulang garisnya seperlunya
    while len(spans) < len(groups_lama):
        groups_lama = groups_lama[:-2] + [groups_lama[-2] + groups_lama[-1]] if len(groups_lama) >= 2 else groups_lama
    # S3: bungkus ulang BARIS di dalam tiap cue dengan split_lines (baru).
    # Satuan dipotong dari teks naskah menurut hitungan kata kelompok lama
    # (nama = satuan multi-kata, "—" menempel kata sebelumnya); jumlah kata
    # per cue dan waktunya TIDAK berubah — hanya pemecahan barisnya.
    satuan = _satuan_subtitle(text)
    groups_baru, idx = [], 0
    for g in groups_lama:
        n_kata = sum(t.count("\u00a0") + 1 for ln in g for t in ln.split(" "))
        ambil, hitung = [], 0
        while idx < len(satuan) and hitung < n_kata:
            ambil.append(satuan[idx])
            hitung += satuan[idx]["kata"]
            idx += 1
        assert hitung == n_kata, f"partisi cue S3 meleset: {text[:40]!r}"
        baru = split_lines(_tampil_baris(ambil))
        assert sum(1 for ln in baru for w in ln.split(" ") if w != "—") == n_kata, \
            f"bungkus ulang S3 mengubah jumlah kata: {text[:40]!r}"
        groups_baru.append(baru)
    assert idx == len(satuan), f"satuan S3 tersisa: {text[:40]!r}"
    # Jeda 2 frame (66 ms) antar cue berurutan di baris yang sama
    # (Opus review v3.3 A4; format/v6.4 subtitle.jeda_antar_cue_frame).
    cues, t = [], onset
    for gi, (g, span) in enumerate(zip(groups_baru, spans)):
        chars = sum(len(l) for l in g)
        mulai = round(t_start + t + gi * 0.066, 3)
        cues.append({"teks": g, "mulai_s": mulai,
                     "selesai_s": round(mulai + span, 3),
                     "karakter_per_detik": round(chars / span, 1) if span else 0})
        t += span
    return cues


# ---------------------------------------------------------------- muat + verifikasi

def muat_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def gram6(vo_line):
    kata = re.findall(r"[A-Za-zÀ-ÿ0-9]+", vo_line.lower())
    return {" ".join(kata[i:i + 6]) for i in range(max(len(kata) - 5, 0))}


def hitung_offset(ev, vo_line, onset_v, dur_v):
    """Offset kata kunci, algoritma v3.3 (proporsional karakter)."""
    mpre = re.match(r"^(In|On|At)\s+[^,]+,\s*", vo_line)
    prefix = mpre.end() if (mpre and re.search(
        r"(January|February|March|April|May|June|July|August|September|"
        r"October|November|December|spring|summer|autumn|fall|winter|\d{4})",
        mpre.group(0), re.I)) else 0
    positions = []
    for src in (ev["subject"], ev["tempat"]):
        for w in re.findall(r"[A-Za-zÀ-ÿ]+", src):
            if len(w) >= 4:
                m = re.search(r"\b" + re.escape(w) + r"\b", vo_line, re.I)
                if m:
                    positions.append(m.start())
    n_isi = 0
    for wm in re.finditer(r"[A-Za-zÀ-ÿ]+", vo_line[prefix:]):
        if len(wm.group(0)) >= 4 and wm.group(0).lower() not in STOPWORDS:
            positions.append(prefix + wm.start())
            n_isi += 1
            if n_isi >= 3:
                break
    key = min(positions) if positions else 0
    est = onset_v + (key / max(len(vo_line), 1)) * dur_v
    return (round(est, 1) if est > 3.0 else 0.0,
            "estimasi-proporsional" if est > 3.0 else "nol-kata-kunci-dtk")


def waktu_kata(vo_line, kata, t0, onset_v, dur_v):
    """Onset kata proporsional karakter + 0,1 (_word_t anim_keluarga, K17)."""
    if kata is None:
        return round(t0 + onset_v + 0.1, 3)
    m = re.search(re.escape(kata), vo_line, re.I)
    if not m:
        raise AssertionError("kata pemicu tak ditemukan: " + kata)
    return round(t0 + onset_v + (m.start() / len(vo_line)) * dur_v + 0.1, 3)


def hitung_kilas_balik(events, rows_by_id):
    """K3 (vonis Opus 2026-12-09): rumus sama dengan build_shot_plan_v3.3."""
    sys.path.insert(0, str(LINT.parent))
    from rencana_cek import _tanggal_interval

    def _tgl(s):
        y, m, d = (int(v) for v in s.split("-"))
        return (y, m, d)

    rentang = {b: (_tgl(a), _tgl(z)) for b, (a, z) in RENTANG_BAB.items()}
    m_seksi, p_bagian = {}, {}
    for e in events:
        e.update({"kilas_balik": False, "lompat_maju": False})
        if e.get("pendamping_dari"):
            continue
        bab = rows_by_id[e["start"]]["bab"]
        bagian = bab if bab in ("HOOK", "PROLOG", "WHAT-IF") or "." not in bab else bab.split(".")[0]
        tgl = e["rel_tanggal"]
        if not tgl:
            continue
        iv = _tanggal_interval(tgl, e["tanggal_presisi"])
        if iv is None:
            raise AssertionError("K3: tanggal tak terbaca: " + e["id"])
        if bagian in rentang and iv[0] > rentang[bagian][1]:
            e.update({"lompat_maju": True})
            continue
        if bab not in m_seksi:
            p = p_bagian.get(bagian)
            e.update({"kilas_balik": p is not None and iv[1] < p[0]})
            m_seksi[bab] = iv[0]
        else:
            e.update({"kilas_balik": iv[1] < m_seksi[bab]})
            if iv[0] > m_seksi[bab]:
                m_seksi[bab] = iv[0]
        p_bagian[bagian] = (iv[0], e["id"], tgl)


def main():
    data = muat_json(DATA)
    rows = data["baris"]
    rows_by_id = {r["id"]: r for r in rows}
    man = muat_json(MANIFEST)
    unit = {u["id_baris"]: u for u in man["unit"]}
    assert set(unit) == set(rows_by_id), "manifest VO tidak cocok dengan baris"
    for r in rows:
        vo = r["teks"]
        assert vo == unit[r["id"]]["teks_kanon"], "baris tak cocok manifest: " + r["id"]
    naskah_src = NASKAH.read_text(encoding="utf-8")
    for r in rows:
        vo = r["teks"]
        assert vo in naskah_src, "baris tak ada di naskah: " + r["id"]
    dur = {lid: u["durasi_dtk"] for lid, u in unit.items()}
    for lid, u in unit.items():
        with wave.open(str(SEG / "vo" / u["berkas"]), "rb") as w:
            d = w.getnframes() / w.getframerate()
        assert abs(d - u["durasi_dtk"]) <= 0.05, "durasi WAV beda: " + lid
    tl = muat_json(TIMELINE)
    assert tl["jeda_antar_baris_dtk"] == JEDA_ANTAR_BARIS
    assert tl["total_segmen_dtk"] == 179.827
    t_start = {lid: tl["timeline"][lid]["mulai_file"] for lid in rows_by_id}
    total = tl["total_segmen_dtk"]
    onset_d = {u["id_baris"]: u["onset_s"] for u in muat_json(ONSET)["unit"]}
    assert set(onset_d) == set(rows_by_id)
    indeks = muat_json(INDEKS)["polities"]
    neighbors = {s: v.get("neighbors", []) for s, v in indeks.items()}
    wash = {s for s, v in indeks.items() if isinstance(v, dict) and v.get("event")}
    assert wash == {"angevin-empire", "ayyubid-sultanate", "byzantine-empire",
                    "champa", "great-jin", "khwarezmid-empire", "sena-dynasty",
                    "southern-song"}
    dir_tgl = {}
    for ln in DIREKTORI.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|", ln)
        if m:
            dir_tgl.setdefault(int(m.group(1)), m.group(2))
    for e in data["events"]:
        if e["tanggal_presisi"] == "hari":
            assert re.match(r"direktori#(\d+)", e["tanggal_sumber"] or ""), e["id"]
            n = int(re.match(r"direktori#(\d+)", e["tanggal_sumber"]).group(1))
            assert re.match(r"^\s*\d{1,2}(\s*[–\-]\s*\d{1,2})?\s+\w", dir_tgl[n]), e["id"]

    # ---- event: offset, masuk, tunggu/gabung (6b), S7, tampil/tahan
    events = []
    for rec in data["events"]:
        e = dict(rec)
        e.update({"end": rec["lines"][-1], "mode": "panel",
                  "panel_mode": "fakta", "asal": "ai-ala-delacroix",
                  "label_ai": True})
        off, off_src = hitung_offset(e, rows_by_id[e["start"]]["teks"],
                                     onset_d[e["start"]], dur[e["start"]])
        e.update({"offset_s": off, "offset_sumber": off_src})
        masuk = round(t_start[e["start"]] + onset_d[e["start"]] + off - 0.20, 3)
        e.update({"masuk_s": max(masuk, 0.0), "masuk_s_aktual": max(masuk, 0.0),
                  "sinkron_keputusan": "normal", "tunggu_dtk": 0.0,
                  "s7_geser_dtk": 0.0})
        events.append(e)
    ev_by_start = {e["start"]: e for e in events}
    ev_by_line = {}
    for e in events:
        for lid in e["lines"]:
            ev_by_line[lid] = e
    hitung_kilas_balik(events, rows_by_id)
    for j, e in enumerate(events):
        if j == 0:
            continue
        prev = events[j - 1]
        batas = round(prev["masuk_s_aktual"] + PANEL_MIN_S, 3)
        if e["masuk_s"] < batas:
            prev_shot = rows_by_id[prev["start"]]
            prev_dur = t_start[rows[rows.index(prev_shot) + 1]["id"]] - t_start[prev["start"]] \
                if rows.index(prev_shot) + 1 < len(rows) else total - t_start[prev["start"]]
            prev_end = t_start[prev["start"]] + prev_dur
            if prev_dur < PANEL_MIN_S - 1e-6 and e["masuk_s"] >= prev_end - TOL_6B - 1e-6:
                continue  # pengecualian 6b: panel mengikuti durasi shot
            akhir_narasi = t_start[e["end"]] + dur[e["end"]]
            if batas > akhir_narasi:
                e.update({"masuk_s_aktual": prev["masuk_s_aktual"],
                          "sinkron_keputusan": "gabung",
                          "tunggu_dtk": round(batas - e["masuk_s"], 1)})
            else:
                e.update({"masuk_s_aktual": batas, "sinkron_keputusan": "menunggu",
                          "tunggu_dtk": round(batas - e["masuk_s"], 1)})
    wash_telat = {}
    wash_mulai = {}
    for e in events:
        if e["start"] in data["wash_pertama"] and e["start"] not in ():
            dur_w = data["wash_pertama"][e["start"]]
            # RONDE 1 (§3b): wash dimajukan secukupnya supaya selesai
            # S7_MARGIN_DTK sebelum panel masuk sesudah geser S7 maks 0,4 dtk.
            # Panel TIDAK boleh digeser >0,4 (lint s7-geser), jadi yang bergerak
            # adalah wash_mulai — bukan panel. Ramp wash di builder fungsi
            # waktu absolut (base_for), jadi mulai sebelum t_mulai shot tetap
            # bekerja: pada t_mulai shot, wash sudah hampir penuh.
            target_akhir = round(e["masuk_s_aktual"] + S7_GESER_MAKS - S7_MARGIN_DTK, 3)
            mulai = round(t_start[e["start"]]
                          - max(0.0, round(t_start[e["start"]] + dur_w - target_akhir, 3)), 3)
            wash_mulai[e["start"]] = mulai
            w_akhir = round(mulai + dur_w, 3)
            if w_akhir + S7_MARGIN_DTK > e["masuk_s_aktual"]:
                geser = min(S7_GESER_MAKS,
                            round(w_akhir + S7_MARGIN_DTK - e["masuk_s_aktual"], 3))
                e.update({"masuk_s_aktual": round(e["masuk_s_aktual"] + geser, 3),
                          "s7_geser_dtk": geser})
                sisa = round(w_akhir + S7_MARGIN_DTK - e["masuk_s_aktual"], 3)
                if sisa > 0:
                    wash_telat[e["id"]] = sisa
    for j, e in enumerate(events):
        masuk_next = events[j + 1]["masuk_s_aktual"] if j + 1 < len(events) else total
        e.update({"tampil_dtk": round(masuk_next - e["masuk_s_aktual"], 1)})
        if e["sinkron_keputusan"] == "gabung":
            e.update({"tampil_dtk": 0.0})
    for e in events:
        if e["sinkron_keputusan"] == "gabung":
            e.update({"tahan_dtk": 0.0, "fase_peta_dtk": 0.0})
        elif e["tampil_dtk"] >= 16:
            e.update({"tahan_dtk": 12.0,
                      "fase_peta_dtk": round(e["tampil_dtk"] - 12.0, 1)})
        else:
            e.update({"tahan_dtk": e["tampil_dtk"], "fase_peta_dtk": 0.0})
        e.update({"reframe": None})

    # ---- dua_beat V011 (opsi 2): panel Pisa tutup di kata pisah, kamera ke stepa
    ev010 = next(e for e in events if e["id"] == "ev_010")
    vo011 = rows_by_id["V011"]["teks"]
    m2 = re.search(r"—\s+and\b", vo011)
    and_pos = m2.start() + 2
    tutup = round(t_start["V011"] + onset_d["V011"]
                  + (and_pos / len(vo011)) * dur["V011"], 3)
    tiba = round(tutup + ev010["dua_beat"]["transit_durasi_s"], 3)
    ev010.update({"tahan_dtk": round(tutup - ev010["masuk_s_aktual"], 1)})
    # RONDE 1 (§4.4): panel dua_beat TUTUP, bukan mengecil jadi kliping —
    # fase peta sesudah tutup adalah beat kedua (stepa). Bila data membawa
    # fase_peta_override_dtk, pakai itu (0 = tanpa fase kliping): resolver
    # tag builder hanya memakai cek kotak kliping bila rantai punya fase
    # kliping, dan untuk ev_010 cek itu menggagalkan satu-satunya kandidat
    # lolos (L) atas kliping yang dalam desain ini tidak pernah ada.
    if "fase_peta_override_dtk" in ev010:
        ev010.update({"fase_peta_dtk": ev010["fase_peta_override_dtk"]})
    else:
        ev010.update({"fase_peta_dtk": round(ev010["tampil_dtk"] - ev010["tahan_dtk"], 1)})
    ev010.update({"dua_beat_hitung": {
        "panel_lokasi": "Pisa", "panel_tutup_s": tutup,
        "panel_tutup_sumber": "perkiraan-proporsional-kata",
        "kamera_pindah_s": tutup, "kamera_tujuan": "the steppe",
        "kamera_tiba_s": tiba,
        "marker_fase_2": {"lokasi": "the steppe", "tipe": "wilayah",
                          "jenis": "wilayah", "tag": "THE STEPPE",
                          "tampil_s": tiba}}})

    # ---- K17: slap tag pin prolog (proporsional kata + 0,1; ts perkiraan)
    tag_by_baris = {}
    for tg in data["k17_tag"]:
        lid = tg["baris"]
        slap = waktu_kata(rows_by_id[lid]["teks"], tg["kata"], t_start[lid],
                          onset_d[lid], dur[lid])
        tag_by_baris.setdefault(lid, []).append(
            {"pin": tg["pin"], "tampilan": tg["teks"], "slap_s": slap,
             "slap_kata": tg["kata"], "ts_sumber": "perkiraan"})

    # ---- k / border / rel tampil per baris
    seen, line_state = [], {}
    for r in rows:
        ev = ev_by_line.get(r["id"])
        parties = list(ev["polity_pihak"]) if ev else []
        for p in parties:
            if p and p not in seen:
                seen.append(p)
        k = {p: 0.45 for p in seen if p in wash}
        for p in parties:
            if p in wash:
                k[p] = 1
        if r["bab"] in PROLOG_SPAN:
            k = {}
        line_state[r["id"]] = (ev, dict(k), list(seen))
    introduced, rel_state = [], {}
    _prev_bab = None
    for r in rows:
        # RONDE 1 (§4.1): reset rel JUGA saat masuk PUTAR — PUTAR bukan
        # PROLOG (cek_rel butir (2): BAB_PROLOG = HOOK/PROLOG saja), jadi
        # entri prolog tidak boleh tampil di SH013. Sebelumnya reset hanya
        # terjadi saat keluar rentang prolog ke I.1 (SH014).
        if r["bab"] == "PUTAR":
            introduced.clear()
        if _prev_bab in PROLOG_SPAN and r["bab"] not in PROLOG_SPAN:
            introduced.clear()
        _prev_bab = r["bab"]
        if r["id"] in ev_by_start:
            e0 = ev_by_start[r["id"]]
            if not e0.get("pendamping_dari"):
                introduced.append(e0["id"])
        rel_state[r["id"]] = list(introduced[-12:])

    # ---- rakit shots
    shots, warnings = [], []
    prev_focus = None
    panel_masuk_ke = 0
    panel_x_kini = None
    riwayat_bab = {}
    zoom_kini, wilayah_kini, prev_bab_kam = Z1, None, None
    for idx, r in enumerate(rows, 1):
        lid, bab = r["id"], r["bab"]
        ev, k, seen_now = line_state[lid]
        slot = round((t_start[rows[idx]["id"]] if idx < len(rows) else total) - t_start[lid], 3)
        is_panel = lid in ev_by_start
        e = ev_by_start.get(lid)
        focus = ev["tempat"] if ev else prev_focus
        if is_panel:
            kelas, jenis_beat = "ILUSTRASI-GENERATE", e["jenis_beat"]
            rute, metode, pengeksekusi, gerak = "generate", "GEMINI-GENERATE", "kowalski-browser", "kamera"
            subj, place = e["subject"], e["tempat"]
            tick = e["ticker"]
            mid = (", " + tick) if tick else ""
            brief = ("Panel " + subj + ": " + r["teks"][:110]
                     + " — gaya Delacroix" + mid + ", " + place
                     + "; tokoh dari belakang/jauh/siluet, wajah tidak terlihat; tanpa benda anakronistik.")
            bukti = "Still panel " + subj + " ala Delacroix; " + place + " dikenali; tanpa wajah tokoh terlihat"
            benda = "crop Ken Burns " + e["gerak"]["jenis"] + " atas still " + subj
            keadaan = ("skala " + str(e["gerak"]["skala"][0]) + " → "
                       + str(e["gerak"]["skala"][1]) + ", fokus " + str(e["gerak"]["fokus"]))
            ketuk = "panel"
        else:
            kelas, jenis_beat = "PETA", "LOKASI"
            rute, metode, pengeksekusi, gerak = "buat", "PETA-V4", "skrip-renderer", "bangun"
            brief = None
            cur_subj = ev["subject"] if ev else "—"
            cur_rel = ev["rel_teks"] if ev else "—"
            bukti = "Peta v4 " + (focus or "plain") + "; panel " + cur_subj + " tetap tampil; rel menyorot " + cur_rel
            if prev_focus and focus and prev_focus != focus:
                benda = "kamera peta: " + prev_focus + " → " + focus
                keadaan = "pusat " + prev_focus + " → " + focus + "; rel tetap " + (ev["id"] if ev else "—")
            else:
                benda = "kamera peta diam di " + (focus or "plain")
                keadaan = "peta " + (focus or "plain") + "; panel " + cur_subj + " tetap tampil"
            ketuk = "peta"
        aktif = []
        if ev:
            aktif = list(ev["polity_pihak"])
        border = []
        if aktif:
            border = list(dict.fromkeys([p for a in aktif for p in [a] + neighbors.get(a, [])]))
        if ev and ev["tempat"] != "Dunia":
            _t = ev["tempat"]
            _tipe = "wilayah" if _t.lower() in WILAYAH_LOKASI else "titik"
            _jenis = "wilayah" if _tipe == "wilayah" else ev["marker_jenis"]
            marker = [{"tipe": _tipe, "jenis": _jenis, "lokasi": _t,
                       "tag": TAG_SINGKAT.get(_t, _t.upper()),
                       "keadaan": "aktif", "ukuran_px": 22, "k": 1}]
        else:
            marker = []
        past = list(reversed(riwayat_bab.get(bab, [])))
        if ev:
            past = [p for p in past if p[0] != ev["id"]]
        marker_lampau = []
        for i, (eid, tmp) in enumerate(past):
            marker_lampau.append({"ev": eid, "lokasi": tmp,
                                  "tipe": ("wilayah" if tmp.lower() in WILAYAH_LOKASI else "titik"),
                                  "tag": TAG_SINGKAT.get(tmp, tmp.upper()),
                                  "ukuran_px": 14 if i < 6 else 5,
                                  "k": 0.45 if i < 6 else 0})
        if is_panel and e["tempat"] != "Dunia":
            riwayat_bab.setdefault(bab, []).append((e["id"], e["tempat"]))
        sapuan = prev_bab_kam is not None and bab != prev_bab_kam
        transit = bool(is_panel and wilayah_kini is not None
                       and e["wilayah"] != wilayah_kini)
        if is_panel:
            if "zoom_override" in e:
                zoom_target = e["zoom_override"]
            else:
                zoom_target = 3.2 if e["marker_jenis"] in ("battle", "capital") else 2.2
        else:
            zoom_target = data.get("zoom_override_baris", {}).get(lid, zoom_kini)
        if sapuan and is_panel:
            # RONDE 1 (§4.2): zoom_dari = zoom AKTUAL shot sebelumnya, bukan
            # Z1. Fiksi Z1 membuat SH004 (target Z1, tanpa transit) ber-
            # gerak_durasi 0 sehingga builder menahan kamera di akhir SH003
            # (Z2,2 Konstantinopel). Dengan zoom_dari jujur (2,2), zoom
            # berubah 2,2 -> 0,989 dengan gerak 1,6 dtk — invarian pilot
            # (zoom berubah hanya bila gerak > 0) TETAP terjaga.
            zoom, zoom_dari = zoom_target, zoom_kini
        elif sapuan:
            zoom, zoom_dari = Z1, zoom_kini
        else:
            zoom, zoom_dari = zoom_target, zoom_kini
        if transit:
            gerak_durasi = 2.0
        elif zoom != zoom_dari:
            gerak_durasi = 1.6
        else:
            gerak_durasi = 0.0
        kamera = {"zoom": zoom, "zoom_dari": zoom_dari,
                  "mulai_s": (e["masuk_s_aktual"] if is_panel else t_start[lid]),
                  "gerak_durasi_s": gerak_durasi, "easing": "sine_in_out",
                  "drift_pct_per_dtk": 0.5,
                  "transit_z": TRANSIT_Z if transit else None,
                  "transit_durasi_s": 2.0 if transit else 0.0,
                  "sapuan_bab": sapuan,
                  "sapuan_tahan_dtk": 2.0 if sapuan else 0.0}
        if e is not None and "dua_beat_hitung" in e:
            db = e["dua_beat_hitung"]
            kamera.update({"fase": [
                {"pusat": "Pisa", "dari_s": e["masuk_s_aktual"],
                 "sampai_s": db["panel_tutup_s"], "zoom": zoom},
                {"pusat": "the steppe", "dari_s": db["panel_tutup_s"],
                 "tiba_s": db["kamera_tiba_s"], "gerak_durasi_s": 2.0,
                 "transit_z": TRANSIT_Z, "zoom": zoom}]})
        tampil = rel_state[lid]
        if is_panel and e["sinkron_keputusan"] != "gabung":
            panel_x_kini = 16 if panel_masuk_ke % 2 == 0 else 210
            cincin = True
            panel_masuk_ke += 1
        else:
            cincin = False
        transisi = {"panel_x": panel_x_kini, "cincin_denyut": cincin}
        _wash = ({"mulai_s": wash_mulai.get(lid, t_start[lid]),
                  "durasi_dtk": data["wash_pertama"][lid]}
                 if lid in data["wash_pertama"] else None)
        rel_obj = {"aktif": (ev.get("pendamping_dari") or ev["id"]) if ev else None,
                   "tampil": tampil,
                   "keluarga": ev["keluarga"] if ev else "-"}
        if bab in PROLOG_SPAN:
            rel_obj.update({"pointer_aktif": ev["rel_teks"] if ev else None})
        mt = {"event": e["id"] if e else None, "ketuk": ketuk,
              "panel": None, "ticker": ev["ticker"] if ev else None,
              "rel": rel_obj,
              "polity_aktif": aktif, "border_tampak": border, "k": k,
              "wash": _wash, "m1_m2": "sembunyi", "marker": marker,
              "marker_lampau": marker_lampau, "kamera": kamera,
              "transisi": transisi, "sfx_popup": bool(is_panel)}
        if lid in data["pin_prolog"]:
            pk = {"nyala": list(data["pin_prolog"][lid]["nyala"]),
                  "denyut": list(data["pin_prolog"][lid]["denyut"])}
            if lid in tag_by_baris:
                pk.update({"tag": tag_by_baris[lid]})
            mt.update({"pin_keluarga": pk})
        event_obj = None
        if is_panel:
            gerak_ev = dict(e["gerak"])
            gerak_ev.update({"easing": "sine_in_out", "parallax": False})
            panel_mt = {"judul": e["rel_teks"], "teks": e["kartu"],
                        "mode": e["panel_mode"], "sumber_baris": lid,
                        "aset_ref": e["aset"], "asal": e["asal"],
                        "kredit": None, "label_ai": True,
                        "gerak": gerak_ev, "reframe": None,
                        "tahan_dtk": e["tahan_dtk"],
                        "fase_peta_dtk": e["fase_peta_dtk"]}
            mt.update({"panel": panel_mt})
            panel_ev = {"aset": e["aset"], "judul": e["rel_teks"],
                        "teks": e["kartu"], "mode": e["panel_mode"],
                        "status_teks": "kartu-fakta",
                        "sumber_baris": lid, "asal": e["asal"],
                        "kredit": None, "label_ai": True,
                        "gerak": gerak_ev, "reframe": None,
                        "tampil_dtk": e["tampil_dtk"],
                        "tahan_dtk": e["tahan_dtk"],
                        "fase_peta_dtk": e["fase_peta_dtk"],
                        "digabung_ke": None,
                        "masuk_s": e["masuk_s"],
                        "masuk_s_aktual": e["masuk_s_aktual"],
                        "sinkron_keputusan": e["sinkron_keputusan"],
                        "s7_geser_dtk": e["s7_geser_dtk"],
                        "tunggu_dtk": e["tunggu_dtk"]}
            if e["id"] in wash_telat:
                panel_ev.update({"s7_wash_telat_dtk": wash_telat[e["id"]]})
            if "dua_beat_hitung" in e:
                panel_ev.update({"tutup_s": e["dua_beat_hitung"]["panel_tutup_s"],
                                 "tampil_aktual_dtk": e["tahan_dtk"]})
            event_obj = {"id": e["id"], "direktori": e["dir"],
                         "sumber_baris": lid, "baris": list(e["lines"]),
                         "ticker": e["ticker"],
                         "tanggal_presisi": e["tanggal_presisi"],
                         "tanggal_sumber": e["tanggal_sumber"],
                         "keluarga": e["keluarga"], "mode": e["mode"],
                         "polity_pihak": list(e["polity_pihak"]),
                         "offset_s": e["offset_s"],
                         "offset_sumber": e["offset_sumber"],
                         "rel": (None if e.get("pendamping_dari") else
                                 {"tanggal": e["rel_tanggal"], "teks": e["rel_teks"],
                                  "keluarga": e["keluarga"],
                                  "kilas_balik": e["kilas_balik"],
                                  "lompat_maju": e["lompat_maju"]}),
                         "pendamping_dari": e.get("pendamping_dari"),
                         "panel": panel_ev}
            if "dua_beat_hitung" in e:
                event_obj.update({"dua_beat": e["dua_beat_hitung"]})
            if e["tampil_dtk"] < 6 and e["sinkron_keputusan"] != "gabung":
                warnings.append(lid + " (" + e["id"] + "): panel tampil "
                                + str(e["tampil_dtk"]) + " dtk < 6 (6b)")
        cues = build_cues(r["teks"], dur[lid], t_start[lid], onset_d[lid])
        for c in cues:
            if c["selesai_s"] - c["mulai_s"] > 7.0 + 0.001:
                warnings.append(lid + ": cue > 7 dtk")
            if c["selesai_s"] - c["mulai_s"] < 1.0 - 0.001:
                warnings.append(lid + ": cue < 1 dtk")
            if c["karakter_per_detik"] > 20:
                warnings.append(lid + ": kar/dtk > 20")
        shots.append({
            "id": "SH%03d" % idx, "baris": [lid], "bab": bab, "teks": r["teks"],
            "jenis_beat": jenis_beat, "kelas": kelas, "rute": rute,
            "klaim_narasi": r["teks"], "bukti_visual": bukti, "durasi": slot,
            "gerak": gerak, "peran_ritme": "biasa", "metode": metode,
            "pengeksekusi": pengeksekusi,
            "label_layar": "AI generated" if kelas == "ILUSTRASI-GENERATE" else None,
            "brief": brief, "aset_ref": e["aset"] if is_panel else None,
            "benda_bergerak_utama": benda, "keadaan_awal_akhir": keadaan,
            "wav": "vo/" + lid + ".wav", "durasi_wav_dtk": dur[lid],
            "onset_s": onset_d[lid], "onset_metode": "silencedetect-terukur",
            "t_mulai_s": t_start[lid], "t_selesai_s": round(t_start[lid] + slot, 3),
            "jeda_pra_vo_dtk": 0.0, "event": event_obj, "mt": mt,
            "subtitle": {"cues": cues}, "reframe": None,
            "sinkron_catatan": None})
        prev_focus = focus or prev_focus
        zoom_kini = zoom
        if is_panel:
            wilayah_kini = e["wilayah"]
        prev_bab_kam = bab

    # ---- cek kartu (panjang + 6-gram vs jendela VO panel)
    ev_by_id = {e["id"]: e for e in events}
    for e in events:
        card = e["kartu"]
        assert len(card) <= 120, "card too long: " + e["id"]
        ukur = e["tahan_dtk"] if e["id"] == "ev_010" else e["tampil_dtk"]
        if ukur < 8:
            assert len(card) <= 70, "card >70 kar, panel <8 dtk: " + e["id"]
        w0, w1 = e["masuk_s_aktual"], e["masuk_s_aktual"] + e["tampil_dtk"]
        if "dua_beat_hitung" in e:
            w1 = e["dua_beat_hitung"]["panel_tutup_s"]
        g_card = gram6(card)
        for r in rows:
            rs, re_ = t_start[r["id"]], t_start[r["id"]] + dur[r["id"]] + JEDA_ANTAR_BARIS
            if rs < w1 and re_ > w0:
                both = g_card & gram6(r["teks"])
                assert not both, "card 6-gram overlap " + e["id"] + ": " + sorted(both)[0]
    assert [e["id"] for e in events if e["kilas_balik"]] == ["ev_013"]
    assert [e["id"] for e in events if e["lompat_maju"]] == ["ev_001"]

    # ---- panel6 (impor gerbang; pengecualian 6b dicatat, bukan gagal)
    sys.path.insert(0, str(LINT.parent))
    from rencana_cek import cek_panel_min6
    kecuali = []
    hasil6 = cek_panel_min6(shots, kecuali)
    assert not hasil6, "panel6 gagal: " + str(hasil6)

    naskah_sha = hashlib.sha256(NASKAH.read_bytes()).hexdigest()
    bicara = round(sum(dur.values()), 3)
    plan = {
        "proyek": "The World When Constantinople Fell (1198–1210)",
        "format": "map-timeline", "versi_skema": 2, "versi_rencana": "segmen-01-v4",
        "naskah": {"berkas": "produksi-1204/naskah/naskah-1204-v3.4.3-padat.md",
                   "sha256": naskah_sha,
                   "baris": [r["id"] for r in rows]},
        "perangkat": [], "target_durasi": total,
        "durasi_bicara_dtk": bicara, "faktor_jeda": None,
        "jeda_antar_baris_dtk": JEDA_ANTAR_BARIS, "fps": 30,
        "rentang_bab": RENTANG_BAB, "shots": shots,
        "tag_tanpa_vo": [], "skema_catatan": data["catatan"],
    }
    OUT.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
    print("shot-plan-segmen-01.json: " + str(len(shots)) + " shot, total "
          + str(total) + " dtk, bicara " + str(bicara) + " dtk")
    print("panel masuk: " + ", ".join(
        e["id"] + "@" + str(e["masuk_s_aktual"]) for e in events))
    print("K17 slap: " + ", ".join(
        t["pin"] + "@" + str(t["slap_s"]) for v in tag_by_baris.values() for t in v))
    print("6b pengecualian: " + str(len(kecuali)))
    for sid, kode, det in kecuali:
        print("  LOLOS-6b " + sid + ": " + det)
    print("S7 wash-telat: " + str(wash_telat))
    print("warnings: " + str(len(warnings)))
    for w in warnings:
        print("  ! " + w)
    print("S3 longgar: " + str(len(S3_LONGGAR)) + "; S3 seimbang: " + str(len(S3_SEIMBANG)))
    for t in S3_SEIMBANG:
        print("  S3: " + t)


if __name__ == "__main__":
    main()
