#!/usr/bin/env python3
"""Bangun vo-manifest.json + tts_texts.txt + naskah-fragmen segmen 06.

Sumber teks_kanon: naskah v3.4.3 (verbatim, sudah diverifikasi kata-per-kata
terhadap manifest vo-v3.2/vo-v3.3 — lihat laporan-vo-segmen-06.md §2).
teks_tts unit BARU: dari rekam-segmen-06.log. teks_tts unit PAKAI ULANG:
dari manifest sumber (vo-v3.2 / vo-v3.3) — digit literal apa adanya.
durasi/sha256: diukur dari berkas di segmen-06/vo/ (bukan dari manifest lama).
kata: vo_manifest.hitung_kata. Skema 1.0, pola segmen-03/vo/vo-manifest.json.
"""
import hashlib, json, sys
from pathlib import Path

sys.path.insert(0, "../../../../custom-skills/produksi-vo/scripts")
import vo_manifest

BASE = Path.home() / "workspace" / "produksi-1204" / "segmen-06" / "vo"

ORDER = ["V124", "V125", "V126", "V127", "V128", "V129", "V130", "V131",
         "V132", "V133", "V134", "V135", "V136", "V137", "V137a", "V138",
         "V139", "V140", "V141", "V142", "V143", "V144", "V145", "V146",
         "V147", "V148", "V149"]

KANON = {
"V124": "When Bakhtiyar rode in, Lakshmana fled — and ruled on in the east and the south for a few more years.",
"V125": "The date is disputed. Some say 1202. Some say early 1205.",
"V126": "The coins say 1204.",
"V127": "A silver coin, struck in May 1204, celebrates the conquest.",
"V128": "A gold coin of Bakhtiyar himself is dated to the same year.",
"V129": "Nadia fell. A kingdom fell with it.",
"V130": "At the end of 1204, Moses Maimonides died in Egypt — in the city the crusade never reached.",
"V131": "His own signature survives — in a copy of the Mishneh Torah made in his lifetime.",
"V132": "In his own hand, he wrote: 'It has been corrected from my own book. I am Moses son of Rabbi Maimon, of blessed memory.'",
"V133": "He died in Fustat, in December 1204.",
"V134": "He was buried in Tiberias — on the shore of the Sea of Galilee.",
"V135": "One year — and the world had changed at Constantinople, in Normandy, on the steppe, near the Oxus, and — by the coins — in Bengal.",
"V136": "But for Baldwin and Dandolo, the victory of 1204 at Constantinople did not last a year.",
"V137": "One year and a day after the city fell, its conquerors were broken.",
"V137a": "The new empire had pushed north — toward the lands of Kaloyan, king of the Bulgarians.",
"V138": "On the fourteenth of April, 1205, at Adrianople, the Bulgarians broke the new emperor's army.",
"V139": "The Latins counted some three hundred knights. Villehardouin put the enemy at fifty-four thousand.",
"V140": "The knights were almost all killed — among them Louis of Blois, who had taken the cross at Écry.",
"V141": "Baldwin was taken prisoner — by Kaloyan himself.",
"V142": "He had been emperor for eleven months.",
"V143": "He was held in a tower at Tarnovo, the Bulgarian capital.",
"V144": "He died in captivity, about 1205. How he died is not known — one account says his skull was made into a drinking cup.",
"V145": "Dandolo was with the army — and he came back with the retreat.",
"V146": "He died in Constantinople, in 1205.",
"V147": "He was buried in the Hagia Sophia.",
"V148": "He had taken the city in his nineties — and he died in it, in his nineties.",
"V149": "The victory of 1204 had cost its makers everything.",
}

# asal pakai-ulang: V -> (folder sumber, id sumber)
REUSE = {"V124": ("vo-v3.2", "S223"), "V125": ("vo-v3.2", "S227"),
         "V126": ("vo-v3.2", "S228"), "V128": ("vo-v3.2", "S230"),
         "V129": ("vo-v3.2", "S231"), "V131": ("vo-v3.3", "S149"),
         "V132": ("vo-v3.2", "S151"), "V133": ("vo-v3.2", "S152"),
         "V134": ("vo-v3.2", "S153"), "V135": ("vo-v3.3", "N05"),
         "V137": ("vo-v3.2", "S262"), "V140": ("vo-v3.2", "S267"),
         "V142": ("vo-v3.2", "S269"), "V145": ("vo-v3.2", "S276"),
         "V146": ("vo-v3.2", "S277"), "V147": ("vo-v3.2", "S279"),
         "V148": ("vo-v3.2", "S281"), "V149": ("vo-v3.2", "S282")}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    prod = Path.home() / "workspace" / "produksi-1204"
    m32 = {u["id_baris"]: u for u in json.load(open(prod / "vo-v3.2" / "vo-manifest.json", encoding="utf-8"))["unit"]}
    m33 = {u["id_baris"]: u for u in json.load(open(prod / "vo-v3.3" / "vo-manifest.json", encoding="utf-8"))["unit"]}
    rekam = {}
    for line in open(BASE / "rekam-segmen-06.log", encoding="utf-8"):
        r = json.loads(line)
        rekam[r["id_baris"]] = r

    units = []
    for i, vid in enumerate(ORDER, 1):
        p = BASE / f"{vid}.wav"
        assert p.exists(), f"hilang {p}"
        dur, hening, fmt = vo_manifest.ukur_wav(str(p))
        assert fmt == (24000, 1, 2), f"format bukan 24kHz mono 16-bit: {vid} {fmt}"
        teks_kanon = KANON[vid]
        if vid in rekam:
            teks_tts = rekam[vid]["teks_tts"]
            assert sha256(p) == rekam[vid]["sha256"], f"sha rekam tidak cocok {vid}"
        else:
            folder, sid = REUSE[vid]
            src = (m33 if folder == "vo-v3.3" else m32)[sid]
            teks_tts = src["teks_tts"]
            assert sha256(p) == src["sha256"], f"sha salinan tidak cocok {vid}"
        kk = vo_manifest.hitung_kata(teks_kanon)
        kt = vo_manifest.hitung_kata(teks_tts)
        units.append({
            "id_unit": f"u{i:03d}", "id_baris": vid,
            "teks_kanon": teks_kanon, "teks_tts": teks_tts,
            "suara": {"penyedia": "helio", "id": "avocado_v2:MAI_03", "versi": "-"},
            "param": {"speed": 92, "pitch": None, "gaya": None},
            "take": 1, "berkas": f"{vid}.wav", "sha256": sha256(p),
            "durasi_dtk": dur, "kata_kanon": kk, "kata_tts": kt,
            "pace": round(kt / dur, 3), "laju_naskah": round(kk / dur, 3),
            "jeda_sesudah_rancang": 0.0,
            "jeda_sesudah_terukur": hening if hening is not None else 0.0,
            "kata_ts": None,
        })
        print(f"{vid}: dur {dur} kata {kk}/{kt} laju {kk/dur:.3f}", flush=True)

    tot_kk = sum(u["kata_kanon"] for u in units)
    tot_kt = sum(u["kata_tts"] for u in units)
    tot_dur = round(sum(u["durasi_dtk"] for u in units), 3)
    manifest = {
        "versi_manifest": "1.0", "bahasa": "en", "folder_vo": ".",
        "suara": {"penyedia": "helio", "id": "avocado_v2:MAI_03", "versi": "-"},
        "target_pace": {
            "nilai": 2.2,
            "asal": "keputusan Skipper 2026-12-09: +10% vs pace agregat speed 82 (2,002); speed 92 dari uji 3 baris; basis ukur G-VO butir 3 diubah 2026-12-11 (Skipper 08:27): laju_naskah, bukan pace teks_tts",
            "pita": 0.05,
            "satuan": "kata/dtk, basis teks_kanon (laju_naskah)",
        },
        "agregat": {
            "n_unit": len(units), "total_kata_kanon": tot_kk,
            "total_kata_tts": tot_kt, "total_durasi_dtk": tot_dur,
            "pace_agregat": round(tot_kt / tot_dur, 3),
            "laju_naskah_agregat": round(tot_kk / tot_dur, 3),
            "total_jeda_rancang_dtk": 0.0,
            "estimasi_durasi_film_minimum_dtk": tot_dur,
            "estimasi_wpm_film_batas_atas": round(tot_kk / tot_dur * 60, 1),
            "format_wav": [[24000, 1, 2]],
        },
        "catatan": [
            "kata_ts null: ASR per kata belum dijalankan pada set ini.",
            "jeda_sesudah_terukur = hening ekor berkas (ambang -50 dBFS, lari minimum 0,3 dtk); jeda tertulis yang disisipkan pada rakitan diukur di tahap rakitan, bukan di berkas unit.",
            "V135 PAKAI ULANG dari vo-v3.3/N05.wav (teks_kanon sama persis dengan naskah v3.4.3) — BUKAN rekam ulang seperti tertulis di peta segmen; V131 PAKAI ULANG dari vo-v3.3/S149.wav (v3.2/S149 berbeda: 'the book'). Lihat laporan-vo-segmen-06.md §2.",
        ],
        "unit": units,
    }
    with open(BASE / "vo-manifest.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)
    with open(BASE / "tts_texts.txt", "w", encoding="utf-8") as f:
        for u in units:
            f.write(u["teks_tts"] + "\n")
    lines = ["# Fragmen naskah v3.4.3 — Segmen 06, V124–V149 (tabel §10 script-forge, turunan verbatim untuk penulis manifest)",
             "",
             "| ID | Bab | Narasi / Dialog | Catatan sutradara | Niat visual | Sumber | Kata | Est. dtk |",
             "|---|---|---|---|---|---|---|---|"]
    for u in units:
        lines.append(f"| {u['id_baris']} | 2 | {u['teks_kanon']} | | | v3.4.3 | {u['kata_kanon']} | |")
    with open(BASE / "naskah-fragmen-segmen-06.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"AGREGAT: kata {tot_kk}/{tot_kt} dur {tot_dur} pace {tot_kt/tot_dur:.3f} laju {tot_kk/tot_dur:.3f}")


if __name__ == "__main__":
    main()
