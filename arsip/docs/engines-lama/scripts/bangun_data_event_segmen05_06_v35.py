#!/usr/bin/env python3
"""Bangun data-event + vo-v35 (manifest/timeline/onset/symlink) + still-tautan
untuk segmen 5 dan 6 peta segmen v3.5, TANPA render dan tanpa menyentuh
WAV/still sumber atau manifest VO segmen lama.

S5 V098a-V135 (ev_049-ev_053), S6 V136-V170 (ev_054-ev_060).
Aturan wash Skipper 2026-12-12: wilayah disebut di narasi -> wash mengikuti
perubahan wilayah; cuma event -> titik saja. Wash hanya untuk polity yang
mask-nya ada di indeks peta v4; Latin Empire/Nicaea/Trebizond/Epirus,
Kingdom of France, dan Second Bulgarian Empire belum ber-mask wash, jadi
border + label dinamis saja (dicatat di catatan data).
Still gugur v3.5 (s54, s58, s69, s85, s86, s87, s101, s102, s119) tidak dipakai.
"""
import json
import os
import re
import subprocess
import wave
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
NASKAH = BASE / "naskah" / "naskah-1204-v3.5-padat.md"
JEDA = 0.637

GERAK = [
    {"fokus": [0.5, 0.45], "jenis": "push_in", "skala": [1.04, 1.08]},
    {"fokus": [0.45, 0.5], "jenis": "pan_kanan", "skala": [1.05, 1.09]},
    {"fokus": [0.55, 0.45], "jenis": "pull_out", "skala": [1.09, 1.04]},
    {"fokus": [0.5, 0.55], "jenis": "pan_atas", "skala": [1.04, 1.08]},
]

MONGOL_LABEL = {
    "alasan": ("Wash wilayah Mongol keluarga E umber; kata kunci wilayah "
               "stepa di narasi dan wilayah berkumpul di bawah Temujin. "
               "Label dinamis wajib karena Mongol Empire belum berlabel "
               "baked; jangkar/spec sama dengan segmen 4 (centroid poligon "
               "Cliopatria 1206)."),
    "label": "Mongol Empire", "leader_line": True,
    "lon": 108.658, "lat": 47.848,
    "polity": "Mongol Empire", "slug": "mongol-empire",
    "spec_x": 2892.2, "spec_y": 455.0, "x": 2892.2, "y": 530.9,
}


def ev(id_, dir_, aset, lines, kartu, keluarga, jenis_beat, marker_jenis,
       polity, pihak, rel_tanggal, rel_teks, presisi, sumber, tempat,
       ticker, wilayah, gerak_i):
    return {
        "aset": aset, "dir": dir_, "gerak": GERAK[gerak_i % len(GERAK)],
        "id": id_, "jenis_beat": jenis_beat, "kartu": kartu,
        "keluarga": keluarga, "lines": lines, "marker_jenis": marker_jenis,
        "pendamping_dari": None, "polity": polity, "polity_pihak": pihak,
        "rel_tanggal": rel_tanggal, "rel_teks": rel_teks,
        "start": lines[0], "subject": rel_teks,
        "tanggal_presisi": presisi, "tanggal_sumber": sumber,
        "tempat": tempat, "ticker": ticker, "wilayah": wilayah,
    }


SEG = {
    "05": {
        "bab": {**{l: "II.2" for l in ["V098a", "V099", "V099a", "V100"]},
                **{l: "II.3" for l in ["V106", "V107", "V108", "V109", "V110"]},
                **{l: "II.4" for l in ["V111", "V112", "V113", "V114"]},
                **{l: "II.5" for l in ["V115", "V116", "V117", "V118",
                                       "V118a", "V119"]},
                **{l: "II.6" for l in ["V130", "V131", "V132", "V133",
                                       "V134", "V135"]}},
        "events": [
            ev("ev_049", 31, "s53-v099-baldwin-dipilih",
               ["V098a", "V099", "V099a", "V100"],
               "9 May 1204: Baldwin of Flanders was chosen emperor; "
               "three Greek exile states also rose.",
               "B", "ADEGAN", "capital", "byzantine-empire",
               ["byzantine-empire"], "9 May 1204", "Baldwin Chosen",
               "hari", "direktori#31", "Constantinople", "May 1204",
               "balkans", 0),
            ev("ev_050", 34, "s55-v107-rouen-menyerah",
               ["V106", "V107", "V108", "V109", "V110"],
               "June 1204: Rouen surrendered, and Normandy returned "
               "to the French crown.",
               "C", "ADEGAN", "wilayah", "kingdom-of-france",
               ["kingdom-of-france", "angevin-empire"], "Jun 1204",
               "Rouen Surrenders", "bulan", "direktori#34", "Normandy",
               "Jun 1204", "normandy", 1),
            ev("ev_051", 35, "s56-v111-chakirmaut",
               ["V111", "V112", "V113", "V114"],
               "1204: Temujin destroyed the Naiman at Chakirmaut; "
               "the steppe had one master.",
               "E", "ADEGAN", "wilayah", "mongol-empire",
               ["mongol-empire"], "1204", "Naiman Destroyed",
               "tahun", "direktori#35", "the steppe", "1204",
               "steppe", 2),
            ev("ev_052", 32, "s57-v115-andkhud",
               ["V115", "V116", "V117", "V118", "V118a", "V119"],
               "1204: Khwarezm and Qara Khitai destroyed the Ghurid "
               "army; Khurasan was lost.",
               "D", "ADEGAN", "battle", "khwarezmid-empire",
               ["ghurid-dynasty", "khwarezmid-empire", "kara-khitans"],
               "1204", "Andkhud", "tahun", "direktori#32", "Andkhud",
               "1204", "khurasan", 3),
            ev("ev_053", 40, "s70-v133-maimonides-tiberias",
               ["V130", "V131", "V132", "V133", "V134", "V135"],
               "December 1204: Maimonides died at Fustat and was "
               "buried at Tiberias.",
               "G", "TOKOH", "capital", "ayyubid-sultanate",
               ["ayyubid-sultanate"], "Dec 1204", "Maimonides Dies",
               "bulan", "direktori#40", "Fustat", "Dec 1204",
               "egypt", 0),
        ],
        "wash_pertama": {"V115": 0.9},
        "label_tambahan": [dict(MONGOL_LABEL,
                                shot=["SH010", "SH011", "SH012", "SH013"])],
        "nama_wajib_baris": {
            "V108": [{"jenis": "tag", "nama": "Normandy",
                      "tag": "NORMANDY"}],
            "V111": [{"jenis": "dinamis", "nama": "Mongol Empire",
                      "polity": "Mongol Empire"}],
            "V115": [{"jenis": "tag", "nama": "Andkhud",
                      "tag": "ANDKHUD"}],
            "V133": [{"jenis": "tag", "nama": "Fustat",
                      "tag": "FUSTAT"}],
        },
        "lokasi_latlon": {"Rouen": [49.4432, 1.0993],
                          "Andkhud": [36.95, 65.12]},
        "tirai_penanda": [],
        "catatan": [
            "DRAFT 2026-12-12: rencana shot segmen 5 peta segmen v3.5, "
            "V098a-V135 (25 baris VO = 25 shot); total VO terukur "
            "186,013 dtk. Persiapan tanpa render; render menunggu giliran "
            "protokol per segmen (Skipper menonton S1-S3 dulu).",
            "5 event panel ev_049-ev_053, still AI s53, s55, s56, s57, "
            "s70 (s70 dari segmen-06). Still gugur v3.5 s54 (Trebizond) "
            "dan s58 (Nadia) tidak dipakai. V098a jembatan pertanyaan "
            "menempel ev_049; V135 ringkasan peta menempel ev_053.",
            "Wash aturan Skipper 2026-12-12 (wilayah disebut -> wash "
            "mengikuti; cuma event -> titik): Normandy disebut V108 -> "
            "marker wilayah Normandy + wash Angevin (sudah pertama di "
            "segmen sebelumnya); stepa disebut V111-V114 -> wash Mongol "
            "(sudah pertama S4) + label dinamis Mongol Empire; Khurasan "
            "disebut V117 dan wilayah berubah tangan -> wash pertama "
            "Khwarezmid di V115; Mesir disebut V130 -> wash Ayyubid "
            "(sudah pertama S1).",
            "Keterbatasan mask: Latin Empire dan negara penerus Yunani "
            "(Nicaea, Trebizond, Epirus) disebut V099-V100 tetapi belum "
            "ada mask wash di indeks peta v4; ev_049 memakai wash "
            "Byzantine yang sudah ada + titik Konstantinopel. Kingdom "
            "of France juga belum ber-mask wash; border + label dinamis "
            "saja. Jangan mengarang mask di plan.",
            "V118a lompat narasi ke 1219-1221 (Mongol menghancurkan "
            "Khwarezm) di dalam event Andkhud 1204; rel tetap 1204.",
            "VO gabungan di vo-v35/ (symlink ke segmen-05/vo, "
            "segmen-06/vo, vo-v3.5); manifest VO lama tidak ditimpa.",
        ],
        "still_sumber": {
            "s53-v099-baldwin-dipilih": "../still/s53-v099-baldwin-dipilih.png",
            "s55-v107-rouen-menyerah": "../still/s55-v107-rouen-menyerah.png",
            "s56-v111-chakirmaut": "../still/s56-v111-chakirmaut.png",
            "s57-v115-andkhud": "../still/s57-v115-andkhud.png",
            "s70-v133-maimonides-tiberias":
                "../../segmen-06/still/s70-v133-maimonides-tiberias.png",
        },
    },
    "06": {
        "bab": {**{l: "III.1" for l in ["V136", "V137", "V137a", "V138",
                                        "V139", "V140", "V141", "V142",
                                        "V143", "V144", "V145", "V146",
                                        "V147", "V148", "V149", "V149a"]},
                **{l: "III.3" for l in ["V159", "V160", "V161", "V162",
                                        "V163", "V164", "V165"]},
                **{l: "III.4" for l in ["V166", "V167", "V168", "V169",
                                        "V170"]}},
        "events": [
            ev("ev_054", 42, "s71-v137a-latin-ke-utara",
               ["V136", "V137", "V137a"],
               "1205: the Latin Empire pushed north into Kaloyan's "
               "Bulgarian lands.",
               "B", "ADEGAN", "battle", "second-bulgarian-empire",
               ["second-bulgarian-empire", "byzantine-empire"],
               "Apr 1205", "Latin Push North", "bulan", "direktori#42",
               "Adrianople", "Apr 1205", "balkans", 1),
            ev("ev_055", 42, "s72-v138-adrianopel-1205",
               ["V138", "V139", "V140"],
               "14 April 1205: Bulgarians broke the Latin army "
               "outside Adrianople.",
               "B", "ADEGAN", "battle", "second-bulgarian-empire",
               ["second-bulgarian-empire", "byzantine-empire"],
               "14 Apr 1205", "Adrianople", "hari", "direktori#42",
               "Adrianople", "14 Apr 1205", "balkans", 2),
            ev("ev_056", 42, "s73-v143-baldwin-tarnovo",
               ["V141", "V142", "V143", "V144"],
               "Baldwin, emperor for eleven months, died a prisoner "
               "at Tarnovo.",
               "B", "TOKOH", "capital", "second-bulgarian-empire",
               ["second-bulgarian-empire"], "1205", "Baldwin Captive",
               "tahun", "direktori#42", "Tarnovo", "1205",
               "balkans", 3),
            ev("ev_057", 44, "s74-v147-dandolo-hagia-sophia",
               ["V145", "V146", "V147", "V148", "V149", "V149a"],
               "1205: Dandolo died in Constantinople and was buried "
               "in Hagia Sophia.",
               "B", "TOKOH", "capital", "republic-of-venice",
               ["republic-of-venice", "byzantine-empire"], "1205",
               "Dandolo Dies", "tahun", "direktori#44",
               "Constantinople", "1205", "balkans", 0),
            ev("ev_058", None, "s88-v159-jamukha-di-hadapan-temujin",
               ["V159", "V160", "V161", "V162", "V163"],
               "1205: Jamukha refused reconciliation and was executed "
               "without spilled blood.",
               "E", "ADEGAN", "wilayah", "mongol-empire",
               ["mongol-empire"], "1205", "Jamukha Executed",
               "tahun", "naskah V159-V163", "the steppe", "1205",
               "steppe", 1),
            ev("ev_059", None, "s89-v163-secret-history-juru-tulis",
               ["V164", "V165"],
               "The Secret History, written about 1228, preserves "
               "Jamukha's story.",
               "E", "DOKUMEN", "wilayah", "mongol-empire",
               ["mongol-empire"], "c. 1228", "Secret History",
               "tahun", "naskah V164-V165", "the steppe", "c. 1228",
               "steppe", 2),
            ev("ev_060", 50, "s90-v166-kurultai-onon-1206",
               ["V166", "V167", "V168", "V169", "V170"],
               "Spring 1206: at the Onon kurultai, Temujin received "
               "the name Genghis Khan.",
               "E", "ADEGAN", "wilayah", "mongol-empire",
               ["mongol-empire"], "Spring 1206", "Kurultai 1206",
               "musim", "direktori#50", "the Onon river",
               "Spring 1206", "steppe", 3),
        ],
        "wash_pertama": {},
        "label_tambahan": [dict(MONGOL_LABEL,
                                shot=["SH%03d" % i for i in range(17, 29)])],
        "nama_wajib_baris": {
            "V138": [{"jenis": "tag", "nama": "Adrianople",
                      "tag": "ADRIANOPLE"}],
            "V143": [{"jenis": "tag", "nama": "Tarnovo",
                      "tag": "TARNOVO"}],
            "V166": [{"jenis": "dinamis", "nama": "Mongol Empire",
                      "polity": "Mongol Empire"}],
            "V167": [{"jenis": "tag", "nama": "the Onon river",
                      "tag": "THE ONON RIVER"}],
        },
        "lokasi_latlon": {"Adrianople": [41.6771, 26.5557],
                          "Tarnovo": [43.0757, 25.6172],
                          "the Onon river": [48.8, 109.5]},
        "tirai_penanda": [{
            "catatan": ("Keputusan Skipper: tirai POST FALL sebelum V138. "
                        "Penanda saja; tirai dipasang saat perakitan akhir, "
                        "jangan render ke dalam segmen."),
            "durasi_dtk": 4.0, "fase": "POST FALL",
            "sebelum_baris": "V138", "status": "belum-diintegrasikan",
        }],
        "catatan": [
            "DRAFT 2026-12-12: rencana shot segmen 6 peta segmen v3.5, "
            "V136-V170 (28 baris VO = 28 shot); total VO terukur "
            "172,909 dtk. Persiapan tanpa render; render menunggu giliran "
            "protokol per segmen.",
            "7 event panel ev_054-ev_060, still AI s71, s72, s73, s74 "
            "(segmen-06) dan s88, s89, s90 (segmen-07). Still gugur v3.5 "
            "s85, s86, s87 (Nicaea/Epirus) tidak dipakai. V149a jembatan "
            "menempel ev_057.",
            "Tirai POST FALL hanya penanda sebelum V138; tidak ada shot "
            "tirai dan tidak ada geser waktu di segmen ini.",
            "Wash aturan Skipper 2026-12-12: tanah Bulgaria disebut "
            "V137a dan stepa disebut V149a/V166; wash Mongol sudah "
            "pertama S4 dan tampil lagi ev_058-ev_060 + label dinamis. "
            "Second Bulgarian Empire dan Latin Empire belum ber-mask "
            "wash di indeks peta v4; ev_054-ev_056 memakai border + "
            "label dinamis Bulgaria dan wash Byzantine yang sudah ada "
            "untuk pihak Latin. Jangan mengarang mask di plan.",
            "ev_059 Secret History rel c. 1228 = lompat maju dari bab "
            "III (V164-V165 memang melompat ke penulisan buku).",
            "VO gabungan di vo-v35/ (symlink ke segmen-06/vo, "
            "segmen-07/vo, vo-v3.5); manifest VO lama tidak ditimpa.",
        ],
        "still_sumber": {
            "s71-v137a-latin-ke-utara": "../still/s71-v137a-latin-ke-utara.png",
            "s72-v138-adrianopel-1205": "../still/s72-v138-adrianopel-1205.png",
            "s73-v143-baldwin-tarnovo": "../still/s73-v143-baldwin-tarnovo.png",
            "s74-v147-dandolo-hagia-sophia":
                "../still/s74-v147-dandolo-hagia-sophia.png",
            "s88-v159-jamukha-di-hadapan-temujin":
                "../../segmen-07/still/s88-v159-jamukha-di-hadapan-temujin.png",
            "s89-v163-secret-history-juru-tulis":
                "../../segmen-07/still/s89-v163-secret-history-juru-tulis.png",
            "s90-v166-kurultai-onon-1206":
                "../../segmen-07/still/s90-v166-kurultai-onon-1206.png",
        },
    },
}

VO_SUMBER = ["vo-v3.5", "segmen-05/vo", "segmen-06/vo", "segmen-07/vo"]


def teks_naskah():
    out = {}
    for ln in NASKAH.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^- \*\*(V\d+[a-z]?)\*\*(?: \[[^\]]*\])?\s—\s(.+)$", ln)
        if m:
            out[m.group(1)] = m.group(2).strip()
    return out


def unit_sumber():
    unit, onset = {}, {}
    for seg in ["05", "06", "07"]:
        man = json.loads((BASE / f"segmen-{seg}" / "vo" /
                          "vo-manifest.json").read_text(encoding="utf-8"))
        for u in man["unit"]:
            unit.setdefault(u["id_baris"], u)
        ons = json.loads((BASE / f"segmen-{seg}" / "vo" /
                          "onset-terukur.json").read_text(encoding="utf-8"))
        for u in ons["unit"]:
            onset.setdefault(u["id_baris"], u["onset_s"])
    return unit, onset


def ukur_onset(path):
    r = subprocess.run(
        ["ffmpeg", "-i", str(path), "-af",
         "silencedetect=noise=-45dB:d=0.05", "-f", "null", "-"],
        capture_output=True, text=True)
    m = re.search(r"silence_end: ([\d.]+)", r.stderr)
    return round(float(m.group(1)), 3) if m else 0.0


def durasi_wav(path):
    with wave.open(str(path), "rb") as w:
        return round(w.getnframes() / w.getframerate(), 3)


def tautan(target_rel, link):
    link.parent.mkdir(parents=True, exist_ok=True)
    if link.is_symlink() or link.exists():
        link.unlink()
    os.symlink(target_rel, link)


def bangun(seg):
    cfg = SEG[seg]
    seg_dir = BASE / f"segmen-{seg}"
    teks = teks_naskah()
    unit_lama, onset_lama = unit_sumber()
    lines = list(cfg["bab"].keys())
    vo_dir = seg_dir / "vo-v35"
    vo_dir.mkdir(exist_ok=True)
    units, onsets, timeline = [], [], {}
    t = 0.0
    for lid in lines:
        src_rel = next(d for d in VO_SUMBER
                       if (BASE / d / f"{lid}.wav").exists())
        src = BASE / src_rel / f"{lid}.wav"
        tautan(os.path.relpath(src, vo_dir), vo_dir / f"{lid}.wav")
        if lid in unit_lama and src_rel != "vo-v3.5":
            u = dict(unit_lama[lid])
            onset = onset_lama[lid]
        else:
            u = {"id_baris": lid, "teks_kanon": teks[lid],
                 "durasi_dtk": durasi_wav(src)}
            onset = ukur_onset(src)
        assert u["teks_kanon"] == teks[lid], (lid, u["teks_kanon"], teks[lid])
        u["berkas"] = f"{lid}.wav"
        u["sumber_wav"] = f"{src_rel}/{lid}.wav"
        units.append(u)
        onsets.append({"id_baris": lid, "onset_s": onset})
        timeline[lid] = {"mulai_file": round(t, 3),
                         "durasi_dtk": u["durasi_dtk"]}
        t = round(t + u["durasi_dtk"] + JEDA, 3)
    total = round(t - JEDA, 3)
    (vo_dir / "vo-manifest.json").write_text(json.dumps({
        "segmen": f"segmen-{seg}", "naskah": "naskah-1204-v3.5-padat.md",
        "catatan": ("Manifest gabungan peta segmen v3.5; WAV adalah symlink "
                    "ke folder sumber, manifest lama tidak ditimpa."),
        "unit": units}, ensure_ascii=False, indent=1), encoding="utf-8")
    (vo_dir / ("timeline-segmen-%s.json" % seg)).write_text(json.dumps({
        "segmen": f"segmen-{seg}", "jeda_antar_baris_dtk": JEDA,
        "total_segmen_dtk": total, "timeline": timeline},
        ensure_ascii=False, indent=1), encoding="utf-8")
    (vo_dir / "onset-terukur.json").write_text(json.dumps({
        "metode": "silencedetect=noise=-45dB:d=0.05 (baris lama dari "
                  "onset-terukur segmen sumber; baris v3.5 diukur ulang)",
        "unit": onsets}, ensure_ascii=False, indent=1), encoding="utf-8")

    data = {
        "baris": [{"bab": cfg["bab"][lid], "id": lid, "teks": teks[lid]}
                  for lid in lines],
        "catatan": cfg["catatan"],
        "events": cfg["events"],
        "k17_tag": [],
        "label_tambahan": cfg["label_tambahan"],
        "lokasi_latlon": cfg["lokasi_latlon"],
        "nama_wajib_baris": cfg["nama_wajib_baris"],
        "naskah": "naskah-1204-v3.5-padat.md",
        "pin_prolog": {},
        "segmen": f"segmen-{seg}",
        "tirai_penanda": cfg["tirai_penanda"],
        "wash_pertama": cfg["wash_pertama"],
        "zoom_override_baris": {},
    }
    (seg_dir / f"data-event-segmen-{seg}.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True),
        encoding="utf-8")
    for aset, rel in cfg["still_sumber"].items():
        tautan(rel, seg_dir / "still-tautan" / f"pnl-{aset}.png")
    print(f"segmen-{seg}: {len(lines)} baris, total VO {total} dtk, "
          f"{len(cfg['events'])} event")
    return total


if __name__ == "__main__":
    for s in ["05", "06"]:
        bangun(s)
