#!/usr/bin/env python3
"""Haluskan level zoom shot_plan.json menurut saran Opus 2026-12-15.

Aturan otomatis (perintah Skipper via parent, saran Opus):
1. Run taktis 1 baris -> region (detail ditampilkan arsir/label di region).
2. Battle tanpa kontak eksplisit -> taktis: B17-06 Zhongxingfu (bendungan),
   B20-15 La Roche (menolak bertempur), B10-02 Gaillard kedua (kilas balik).
3. Battle tunggal diapit region di kedua sisi -> taktis dengan simbol X.
Battle animasi penuh maks 4 (L26) TIDAK diputuskan di sini: kandidat ditandai,
menunggu keputusan Skipper.
"""
import json, shutil, collections, os

ROOT = os.path.expanduser("~/workspace/produksi-1204")
PLAN = os.path.join(ROOT, "shot_plan.json")
BAK = PLAN + ".bak-pre-halus-zoom-opus-20261215"

TANPA_KONTAK = {
    "B17-06": "Zhongxingfu: bendungan Sungai Kuning jebol membanjiri kamp Mongol, tidak ada kontak pasukan",
    "B20-15": "La Roche-aux-Moines: bangsawan Poitou menolak bertempur, pertempuran batal",
    "B10-02": "Gaillard tampil kedua kalinya (sesudah B7-16); kilas balik cukup taktis, event yang sama tidak divisualkan battle dua kali",
}
# Rantai zoom dalam satu shot yang asli (awal -> akhir), dari visual_rencana/sumber.
RANTAI = {
    "B4-01": "dunia", "B5-01": "dunia", "B6-01": "dunia",
    "B7-16": "taktis", "B8-24": "region", "B16-01": "dunia",
    "B17-01": "dunia", "B19-01": "dunia",
}
# Kandidat battle animasi penuh (usulan Opus, menunggu Skipper; maks 4 dipilih).
KANDIDAT = [
    {"battle_id": "konstantinopel-1203", "kode": ["B6-04"],
     "catatan": "Usulan Opus: Konstantinopel 1203 ATAU 1204, pilih satu."},
    {"battle_id": "konstantinopel-1204", "kode": ["B8-08", "B8-09"],
     "catatan": "Usulan Opus: Konstantinopel 1203 ATAU 1204, pilih satu."},
    {"battle_id": "adrianople-1205", "kode": ["B11-07", "B11-08", "B11-09", "B11-10", "B11-11", "B11-12", "B11-13"],
     "catatan": "Usulan Opus: Adrianople (Blok 11)."},
    {"battle_id": "las-navas-1212", "kode": ["B19-06"],
     "catatan": "Usulan Opus: Las Navas; kini taktis+X 1 baris, perlu diperpanjang 2-3 baris bila dipilih animasi penuh."},
    {"battle_id": "muret-1213", "kode": ["B19-12", "B19-13", "B19-14"],
     "catatan": "Usulan Opus: Muret ATAU Bouvines, pilih satu."},
    {"battle_id": "bouvines-1214", "kode": ["B20-16", "B20-17"],
     "catatan": "Usulan Opus: Muret ATAU Bouvines, pilih satu. B20-15 turun taktis (tanpa kontak)."},
]
ALASAN_LEVEL = {
    "dunia": "Pembuka/pindah arc jauh: penonton perlu orientasi dunia dan posisi arc sebelum detail; di level lebih dekat konteks antarwilayah hilang.",
    "region": "Level bawaan arc: siapa memerintah apa, diplomasi/suksesi/rute jauh terbaca; detail antar-kota tidak dituntut baris ini.",
    "taktis": "Minimal dua tempat bernama berdekatan/gerak kampanye-kepungan yang tidak terbaca di region; semua wilayah berwarna+berlabel+arsir+panah.",
    "battle": "VO menceritakan kontak bersenjata dan hasilnya; blok pasukan bergerak langsung, X saat kontak, tanpa wash/panah, legenda 1 block = 1 company.",
}

def runs(seq):
    out, i = [], 0
    while i < len(seq):
        j = i
        while j < len(seq) and seq[j] == seq[i]:
            j += 1
        out.append((seq[i], i, j - 1))
        i = j
    return out

def main():
    if not os.path.exists(BAK):
        shutil.copy2(PLAN, BAK)
    d = json.load(open(PLAN))
    b = d["baris"]
    # Idempoten: level sebelum haluskan dibaca dari backup, bukan plan yang sudah halus.
    bak = json.load(open(BAK))
    sebelum = [x["level_zoom"] for x in bak["baris"]]

    trans_sebelum = sum(1 for a, c in zip(sebelum, sebelum[1:]) if a != c)
    seq = list(sebelum)  # selalu dari backup: idempoten, taktis hasil turun-battle tidak dihaluskan lagi
    catatan = {}

    # 1) run taktis 1 baris -> region
    for lvl, i, j in runs(seq):
        if lvl == "taktis" and i == j:
            seq[i] = "region"
            catatan[b[i]["kode"]] = "Run taktis 1 baris dihaluskan ke region (saran Opus): detail ditampilkan arsir/label di region, hindari bolak-balik level per baris."
    # 2) battle tanpa kontak -> taktis
    for i, x in enumerate(b):
        if x["kode"] in TANPA_KONTAK and seq[i] == "battle":
            seq[i] = "taktis"
            catatan[x["kode"]] = "Battle tanpa kontak turun taktis (saran Opus): " + TANPA_KONTAK[x["kode"]] + "."
    # 3) battle tunggal diapit region -> taktis + X
    simbol_x = set()
    for lvl, i, j in runs(seq):
        if lvl == "battle" and i == j and 0 < i < len(seq) - 1 and seq[i - 1] == "region" and seq[i + 1] == "region":
            seq[i] = "taktis"
            simbol_x.add(b[i]["kode"])
            catatan[b[i]["kode"]] = "Battle tunggal diapit region dihaluskan ke taktis dengan simbol X di titik kontak (saran Opus): satu baris tidak muat tiga ketuk battle, kamera tidak melompat dua level."

    # Durasi per shot dari offset global
    total = d.get("total_durasi_dtk") or 0
    dur = []
    for i, x in enumerate(b):
        nxt = b[i + 1]["offset_global_dtk"] if i + 1 < len(b) else total
        dur.append(round(max(nxt - x["offset_global_dtk"], 0), 3))

    # Run final
    run_of = {}
    for n, (lvl, i, j) in enumerate(runs(seq), 1):
        rid = f"run-{n:03d}-{lvl}"
        rdur = round(sum(dur[i:j + 1]), 3)
        for k in range(i, j + 1):
            run_of[k] = {"run_level_id": rid, "level": lvl, "kode_awal": b[i]["kode"],
                         "kode_akhir": b[j]["kode"], "jumlah_baris": j - i + 1,
                         "durasi_run_dtk": rdur}

    kandidat_kode = {k: c for c in KANDIDAT for k in c["kode"]}
    # battle_id untuk run battle tersisa + kandidat yang sudah turun taktis
    battle_id_of = {}
    for lvl, i, j in runs(seq):
        if lvl == "battle":
            bid = f"battle-{b[i]['kode'].lower()}-{b[j]['kode'].lower()}"
            for k in range(i, j + 1):
                battle_id_of[b[k]["kode"]] = bid
    for kode, c in kandidat_kode.items():
        battle_id_of.setdefault(kode, c["battle_id"])

    for i, x in enumerate(b):
        lama, baru = sebelum[i], seq[i]
        x["level_zoom"] = baru
        x["level_akhir"] = baru
        awal = RANTAI.get(x["kode"])
        # Rantai hanya berlaku bila awal != akhir final; selain itu awal = level shot ini
        # (pergantian antar-shot dicatat di transisi_zoom).
        x["level_awal"] = awal if (awal and awal != baru) else baru
        alasan = ALASAN_LEVEL[baru]
        if x["kode"] in catatan:
            alasan = catatan[x["kode"]] + " " + alasan
        elif lama != baru:
            alasan = f"Dihaluskan {lama} -> {baru}. " + alasan
        x["alasan_level"] = alasan
        x["run"] = run_of[i]
        x["run_level_id"] = run_of[i]["run_level_id"]
        x["durasi_run_dtk"] = run_of[i]["durasi_run_dtk"]
        x["simbol_x"] = x["kode"] in simbol_x
        x["kandidat_battle_animasi_penuh"] = x["kode"] in kandidat_kode
        if x["kode"] in battle_id_of:
            x["battle_id"] = battle_id_of[x["kode"]]
        else:
            x.pop("battle_id", None)
        if x["kode"] in catatan:
            x["catatan_halus_zoom"] = catatan[x["kode"]]
        # transisi_zoom dihitung ulang dari level akhir shot sebelumnya
        if i == 0:
            x["transisi_zoom"] = f"masuk {baru} (shot pembuka)"
        elif x["level_awal"] != baru:
            x["transisi_zoom"] = (f"rantai dalam shot {x['level_awal']}->{baru}: pan ke tengah event "
                                  f"(1,0-1,6 dtk) lalu zoom berjangkar (1,6-2,0 dtk, subpixel)")
        elif seq[i - 1] != baru:
            urut = ["dunia", "region", "taktis", "battle"]
            arah = "zoom masuk" if urut.index(baru) > urut.index(seq[i - 1]) else "zoom keluar"
            lewat = ""
            if abs(urut.index(baru) - urut.index(seq[i - 1])) > 1:
                antara = urut[min(urut.index(baru), urut.index(seq[i-1])) + 1:max(urut.index(baru), urut.index(seq[i-1]))]
                lewat = f"; satu gerak menerus melewati {'/'.join(antara)} lewat crossfade 0,6 dtk tanpa berhenti, BUKAN potongan lompat level"
            x["transisi_zoom"] = (f"{seq[i-1]}->{baru}: pan ke tengah event (1,0-1,6 dtk) lalu {arah} "
                                  f"berjangkar titik event (1,6-2,0 dtk, subpixel); selesai sebelum kata kunci VO{lewat}")
        else:
            x["transisi_zoom"] = f"diam di {baru} (pan halus antar titik bila perlu, tanpa zoom besar)"

    # Cermin ke blok[].shots
    by_kode = {x["kode"]: x for x in b}
    fields = ["level_zoom", "level_awal", "level_akhir", "alasan_level", "run",
              "run_level_id", "durasi_run_dtk", "simbol_x",
              "kandidat_battle_animasi_penuh", "transisi_zoom"]
    for bl in d["blok"]:
        for s in bl["shots"]:
            src = by_kode[s["kode"]]
            for f in fields:
                s[f] = src[f]
            if "battle_id" in src:
                s["battle_id"] = src["battle_id"]
            else:
                s.pop("battle_id", None)
            if "catatan_halus_zoom" in src:
                s["catatan_halus_zoom"] = src["catatan_halus_zoom"]

    d["battle_kandidat_animasi_penuh"] = {
        "status": "MENUNGGU KEPUTUSAN SKIPPER (L26: maks 4 battle animasi penuh per episode)",
        "aturan": "Jangan putuskan sendiri. Kandidat ditandai per shot (kandidat_battle_animasi_penuh). Sisanya taktis dengan X.",
        "kandidat": KANDIDAT,
    }
    d.setdefault("aturan", {})["zoom_laju"] = (
        "Pergantian level zoom rata-rata 1,0-1,5/menit per blok dan seluruh episode; "
        "maks 2 per jendela 60 dtk; jarak antar-pergantian min 20 dtk. "
        "Lama bertahan min: dunia 6 dtk, taktis 10 dtk/2 baris, battle 4-6 dtk per tiga ketuk "
        "(battle kunci 15-30 dtk). Run taktis 1 baris -> region; battle tunggal diapit region -> taktis+X; "
        "battle tanpa kontak -> taktis. Saran Opus 2026-12-15, skill map-timeline v0.3.40.")
    json.dump(d, open(PLAN, "w"), ensure_ascii=False, indent=1)

    # Gate
    trans = sum(1 for a, c in zip(seq, seq[1:]) if a != c)
    rantai = sum(1 for x in b if x["level_awal"] != x["level_akhir"])
    menit = total / 60
    # waktu pergantian (offset shot tujuan) + rantai di dalam shot
    t_trans = []
    kini = None
    for x in b:
        for lvl in (x["level_awal"], x["level_akhir"]):
            if kini is not None and lvl != kini:
                t_trans.append(x["offset_global_dtk"])
            kini = lvl
    t_trans.sort()
    maks60 = max((sum(1 for t in t_trans if s <= t < s + 60) for s in t_trans), default=0)
    jarak_min = min((c - a for a, c in zip(t_trans, t_trans[1:])), default=None)
    run_final = runs(seq)
    pendek = [(lvl, b[i]["kode"], b[j]["kode"], round(sum(dur[i:j+1]), 1))
              for lvl, i, j in run_final
              if (lvl == "dunia" and sum(dur[i:j+1]) < 6) or (lvl == "taktis" and sum(dur[i:j+1]) < 10 and j - i + 1 < 2)]
    aba = []
    for (l1, i1, j1), (l2, i2, j2), (l3, i3, j3) in zip(run_final, run_final[1:], run_final[2:]):
        if l1 == l3 and sum(dur[i2:j2 + 1]) < 15:
            aba.append((b[i2]["kode"], b[j2]["kode"], l2, round(sum(dur[i2:j2+1]), 1)))
    lompat = [(b[i]["kode"], seq[i - 1], seq[i]) for i in range(1, len(b))
              if abs(["dunia", "region", "taktis", "battle"].index(seq[i]) - ["dunia", "region", "taktis", "battle"].index(seq[i - 1])) > 1]
    battle_runs = [(b[i]["kode"], b[j]["kode"]) for lvl, i, j in run_final if lvl == "battle"]
    print(json.dumps({
        "shot": len(b), "durasi_menit": round(menit, 2),
        "level_sebelum": dict(collections.Counter(sebelum)),
        "level_sesudah": dict(collections.Counter(seq)),
        "transisi_antar_shot_sebelum": trans_sebelum,
        "transisi_antar_shot_sesudah": trans,
        "rantai_dalam_shot": rantai,
        "total_pergantian_sesudah": len(t_trans),
        "laju_per_menit_antar_shot": round(trans / menit, 2),
        "laju_per_menit_total": round(len(t_trans) / menit, 2),
        "maks_per_60dtk": maks60,
        "jarak_min_antar_pergantian_dtk": round(jarak_min, 1) if jarak_min is not None else None,
        "dihaluskan": sorted(catatan.keys()),
        "simbol_x": sorted(simbol_x),
        "run_battle_tersisa": battle_runs,
        "run_pendek_di_bawah_minimum": pendek,
        "pola_ABA_di_bawah_15dtk": aba,
        "lompatan_lebih_satu_level": lompat,
    }, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
