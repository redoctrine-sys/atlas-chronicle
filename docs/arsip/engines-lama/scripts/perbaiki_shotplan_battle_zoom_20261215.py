#!/usr/bin/env python3
"""Keputusan Skipper 2026-12-15: battle tanpa kuota + haluskan gate zoom manual.

1. Tidak ada aturan maksimal battle animasi penuh (maks 4/L26 dicabut).
   Battle penuh ditentukan per kebutuhan + durasi naskah tentang perangnya:
   kontak bersumber yang diceritakan VO dalam tiga ketuk
   (mendekat -> kontak -> pecah/hasil) dan durasi cukup = battle penuh;
   selain itu taktis + X (atau taktis kepungan/region bila tanpa kontak).
2. Render ditahan; shot plan diperbaiki dulu. Penghalusan manual beralasan
   menyelesaikan gate tersisa laporan-halus-zoom-opus-20261215.md:
   Blok 1 padat, laju Blok 1/8/12, pola A-B-A, B7-13 taktis pendek,
   plus jendela 60 dtk dan jarak antar-pergantian yang ikut terpengaruh.
Naskah terkunci tidak diubah. Idempoten: level awal dibaca dari backup.
"""
import json, shutil, collections, os

ROOT = os.path.expanduser("~/workspace/produksi-1204")
PLAN = os.path.join(ROOT, "shot_plan.json")
BAK = PLAN + ".bak-pre-battle-zoom-manual-20261215"

# --- Penghalusan manual: kode -> (level baru, alasan) ---
MANUAL = {
    # Blok 1 padat: satu kampanye Venesia-Zara di taktis, jangan bolak-balik.
    "B1-11": ("taktis", "Boniface dari Montferrat dipilih + Venesia membangun kapal: dua tempat Italia utara berdekatan, tetap taktis kampanye Venesia-Zara; menghapus pola taktis-region-taktis."),
    "B1-14": ("taktis", "Tawaran Venesia soal Zara adalah rute Venesia-Zara di Adriatik; tetap taktis yang sama, menghapus pola taktis-region-taktis dan kepadatan Blok 1."),
    # Blok 2: dunia pembuka diperpanjang satu baris agar jarak pergantian >=20 dtk.
    "B2-02": ("dunia", "Suku-suku stepa tanpa negara: wash arc stepa di dunia, label suku/khan; dunia pembuka Blok 2 jadi 25,0 dtk, jarak ke pergantian berikut >=20 dtk."),
    # Blok 6: Konstantinopel 1203 taktis+X, bukan battle penuh (lihat BATTLE).
    "B6-04": ("taktis", "Serangan 1203: disposisi darat/laut di tembok laut, taktis+X; manuver formasi tidak diceritakan VO."),
    "B6-05": ("taktis", "Dandolo turun ke darat adalah momen panel di atas taktis tembok laut yang sama."),
    "B6-06": ("taktis", "Kota bertahan + Alexios III lari: hasil di taktis yang sama, bukan ketuk pecah formasi."),
    # Blok 7: satu kampanye Prancis 1202-1203 di taktis; B7-13 tidak lagi pendek/ABA.
    "B7-12": ("taktis", "Philip menyatakan tanah John hangus dan berangkat perang bersama Arthur: pendekatan kampanye Prancis, taktis yang sama dengan Mirebeau."),
    "B7-14": ("taktis", "Arthur lenyap, Breton bangkit, lord beralih ke Philip: tempat-tempat Prancis barat di taktis kampanye yang sama; menghapus ABA B7-13."),
    "B7-15": ("taktis", "Perintah damai Innocent + jawaban Philip: panel/kutipan di atas taktis Prancis yang sama, level tidak berganti saat panel."),
    "B7-16": ("taktis", "Kepungan Gaillard tanpa serbuan kontak yang diceritakan: taktis kepungan, bukan battle penuh."),
    "B7-17": ("taktis", "Useless mouths diusir: peristiwa kepungan di taktis yang sama."),
    "B7-18": ("taktis", "Kelompok terakhir ditolak gerbang: peristiwa kepungan di taktis yang sama."),
    "B7-19": ("taktis", "Kelaparan musim dingin di antara dua pihak: kepungan, bukan kontak formasi; taktis."),
    "B7-02": ("dunia", "John mewarisi Inggris+Normandia+Anjou: tiga wilayah arc England-France di dunia pembuka; dunia Blok 7 jadi 25,2 dtk, jarak pergantian >=20 dtk."),
    # Blok 8: battle penuh diperluas ke seluruh narasi perang; ringkasan tetap region.
    "B8-05": ("battle", "Serangan tembok pelabuhan 9 April ditolak Yunani: ketuk kontak pertama battle Konstantinopel 1204."),
    "B8-06": ("battle", "Priests membenarkan perang: panel di atas peta battle yang sama, level tidak berganti saat panel."),
    "B8-07": ("battle", "Angin utara mendorong kapal Venesia ke tembok: ketuk mendekat kedua."),
    "B8-10": ("battle", "Tujuh puluh orang masuk, tembok + Blachernae jatuh: ketuk pecah/hasil battle yang sama; menghapus ABA battle 14,8 dtk."),
    "B8-13": ("taktis", "Keluarga Choniates melarikan diri dari kota: rute keluar di taktis Konstantinopel yang sama; jarak pergantian >=20 dtk."),
    "B8-17": ("region", "Kekaisaran pecah tapi belum berakhir, Jerusalem tidak lebih dekat: ringkasan arc yang sama di region, jangan singgah dunia 14,6 dtk di tengah arc."),
    "B8-24": ("region", "Penutup Blok 8 tetap region arc Konstantinopel (Nicaea/Trebizond/Georgia wash terkait); zoom dunia singgah dihapus."),
    "B9-01": ("region", "Callback tiga negara Yunani + Tamar: wash arc Konstantinopel terkait di region, bukan singgah dunia 7,0 dtk."),
    # Blok 10: Gaillard relief+fall adalah battle penuh tersendiri.
    "B10-02": ("battle", "Pasukan darat + perahu makanan naik Seine: ketuk mendekat battle Gaillard."),
    "B10-05": ("battle", "Gaillard jatuh, jalan ke Rouen terbuka: ketuk hasil battle yang sama."),
    # Blok 12: gencatan + akibatnya satu taktis Levant-Mesir, satu pergantian saja.
    "B12-07": ("taktis", "Harga kecil bagi al-Adil: tetap taktis Levant-Mesir yang sama dengan syarat gencatan."),
    "B12-08": ("taktis", "Mesir tetap berdiri, al-Adil pemenang: penutup di taktis yang sama; Blok 12 hanya satu pergantian level."),
    # Blok 14: pembuka steppe di region, bukan singgah dunia.
    "B14-01": ("region", "Temujin di steppe timur laut sementara Ghurid kalah: region steppe + wash arc terkait, menghapus ABA dunia 9,1 dtk."),
    # Blok 15: perang Song-Jin taktis diperpanjang ke Sichuan agar jarak >=20 dtk.
    "B15-12": ("taktis", "Wu Xi di Sichuan membelot: front barat perang yang sama di taktis Song-Jin."),
    # Blok 16/17: dunia penutup/pembuka disambung; Zhongxingfu taktis diperpanjang hasil.
    "B17-01": ("dunia", "Montfort di barat vs penakluk lain di timur pada tahun yang sama: dunia; menyambung dunia penutup Blok 16, menghapus ABA."),
    "B17-07": ("taktis", "Xia menyerah + putri untuk Genghis: hasil kepungan Zhongxingfu di taktis yang sama; run taktis 26,4 dtk, bukan ABA."),
    # Blok 18: Samarkand-Kuchlug tetap taktis Asia Tengah, jangan bolak-balik.
    "B18-10": ("taktis", "Ironi Uthman di Samarkand: taktis Samarkand yang sama."),
    "B18-11": ("taktis", "Samarkand ibu kota + istana Terken Khatun: taktis Asia Tengah yang sama."),
    "B18-12": ("taktis", "Kuchlug merebut takhta Qara Khitai: wilayah terkait arc Khwarezm di taktis yang sama; menghapus bolak-balik region-taktis."),
    # Blok 19: Las Navas pendekatan celah + pecah = taktis+X satu run.
    "B19-05": ("taktis", "Almohad menahan celah gunung, penggembala menunjukkan jalan lain: pendekatan taktis Las Navas."),
    # Blok 20: La Roche + Magna Carta region (diplomasi/hukum/panel), battle hanya Bouvines.
    "B20-15": ("region", "La Roche-aux-Moines: kepungan yang pertempurannya batal, pin kastel + arsir kepungan di region Prancis."),
    "B20-19": ("region", "Runnymede + Magna Carta: adegan hukum/panel, pin Thames di region Inggris."),
    "B20-20": ("region", "Definisi Magna Carta mengikat raja: panel di atas region Inggris yang sama."),
    "B20-21": ("region", "Isi charter: panel di atas region yang sama, level tidak berganti saat panel."),
    "B20-22": ("region", "Dua puluh lima baron penegak: panel di atas region yang sama."),
}

# --- Keputusan battle per kelompok (kebutuhan + durasi naskah perang) ---
BATTLE = [
    {"battle_id": "konstantinopel-1204", "keputusan": "battle-penuh",
     "kode": ["B8-05", "B8-06", "B8-07", "B8-08", "B8-09", "B8-10"],
     "ketuk": {"mendekat": "B8-07", "kontak": "B8-05/B8-08", "pecah": "B8-10"},
     "alasan": "Kontak bersumber diceritakan berurutan (serangan tembok pelabuhan ditolak, angin mendorong kapal, gerbang Aleaumes, tembok+Blachernae jatuh) selama 47,2 dtk; tiga ketuk muat dan manuver armada/darat perlu dibaca.",
     "sumber_posisi": "Disposisi umum armada Venesia di tembok laut/Golden Horn + pasukan darat Blachernae dari narasi kronik (Villehardouin/Clari); formasi rinci wajib cek lembar fakta sebelum render, dilarang karang."},
    {"battle_id": "gaillard-1203-1204", "keputusan": "battle-penuh",
     "kode": ["B10-02", "B10-03", "B10-04", "B10-05"],
     "ketuk": {"mendekat": "B10-02", "kontak": "B10-03/B10-04", "pecah": "B10-05"},
     "alasan": "Peristiwa tersendiri dari kepungan Blok 7: bala bantuan darat+perahu Seine mendekat, dikalahkan berurutan, tentara memanjat jendela kapel, kastel jatuh; 35,6 dtk, tiga ketuk diceritakan.",
     "sumber_posisi": "Seine, jalan darat, dan kastel Gaillard; jendela kapel diatribusikan VO ke kronik Prancis; posisi blok skematis di darat wajib gate fakta frame."},
    {"battle_id": "adrianople-1205", "keputusan": "battle-penuh",
     "kode": ["B11-07", "B11-08", "B11-09", "B11-10", "B11-11", "B11-12", "B11-13"],
     "ketuk": {"mendekat": "B11-07/B11-09", "kontak": "B11-09/B11-10", "pecah": "B11-11"},
     "alasan": "Umpan Cuman, pengejaran melanggar perintah, Cuman berbalik, Louis luka menolak pergi, tentara kaisar pecah, Baldwin tertawan; 55,2 dtk, manuver umpan adalah inti cerita dan harus terlihat.",
     "sumber_posisi": "Adrianople/Thrace dan gerak umpan Cuman dari Villehardouin; jumlah/formasi rinci tidak dikarang."},
    {"battle_id": "muret-1213", "keputusan": "battle-penuh",
     "kode": ["B19-12", "B19-13", "B19-14"],
     "ketuk": {"mendekat": "B19-12", "kontak": "B19-12/B19-13", "pecah": "B19-13"},
     "alasan": "Dua tentara bertemu, Peter di depan dengan zirah ksatria lain, tentara Simon yang lebih kecil meruntuhkan tentara Peter dan Peter terbunuh; 25,2 dtk, tiga ketuk diceritakan.",
     "sumber_posisi": "Muret dekat Toulouse; posisi umum dua pihak bersumber, formasi rinci wajib cek sebelum render."},
    {"battle_id": "bouvines-1214", "keputusan": "battle-penuh",
     "kode": ["B20-16", "B20-17"],
     "ketuk": {"mendekat": "B20-16", "kontak": "B20-16", "pecah": "B20-17"},
     "alasan": "Sekutu bertemu tentara Philip, Philip ditarik dari kuda dengan kail tapi zirahnya bertahan, Philip menang, Ferrand+Renaud tertawan, Otto lari; 26,6 dtk dalam dua baris padat, kontak+hasil eksplisit.",
     "sumber_posisi": "Bouvines dekat Lille/jembatan Marque; arah hadap Prancis timur jembatan menghadap timur (aset inset), formasi rinci wajib cek."},
    {"battle_id": "konstantinopel-1203", "keputusan": "taktis-x",
     "kode": ["B6-04", "B6-05", "B6-06"],
     "ketuk": None,
     "alasan": "Kontak ada dan durasi 23,8 dtk, tetapi VO hanya memberi disposisi (Prancis darat, Venesia air), momen panel Dandolo, lalu kota bertahan+kaisar lari; tidak ada manuver formasi yang perlu dianimasikan penuh. Taktis tembok laut + X di titik kontak cukup dan terbaca.",
     "sumber_posisi": "Tembok laut/darat Konstantinopel di taktis; X saat serangan, token kapal/pasukan mengikuti jalur asli."},
    {"battle_id": "gaillard-kepungan-1203", "keputusan": "taktis-kepungan",
     "kode": ["B7-16", "B7-17", "B7-18", "B7-19"],
     "ketuk": None,
     "alasan": "Durasi panjang 35,5 dtk tetapi isinya kepungan dan kelaparan useless mouths; tidak ada serbuan kontak formasi yang diceritakan. Taktis kepungan dengan setengah lingkar menghadap kastel; X hanya saat kontak/jatuh, jadi tanpa X di sini.",
     "sumber_posisi": "Kastel Gaillard, Seine, jalan Rouen di taktis; garnisun di dalam kastel."},
    {"battle_id": "las-navas-1212", "keputusan": "taktis-x",
     "kode": ["B19-05", "B19-06"],
     "ketuk": None,
     "alasan": "Pendekatan celah diceritakan, tetapi pertempurannya sendiri hanya satu baris 'tiga raja memecah tentara Almohad' tanpa ketuk kontak/formasi; taktis pendekatan + X di Las Navas, bukan animasi formasi karangan.",
     "sumber_posisi": "Celah gunung + Las Navas de Tolosa di taktis; X saat tentara Almohad pecah."},
    {"battle_id": "mirebeau-1202", "keputusan": "taktis-x",
     "kode": ["B7-13"],
     "ketuk": None,
     "alasan": "Satu baris: Arthur mengepung Eleanor, John menyerbu masuk dan menangkapnya; hasil jelas tetapi ketuk kontak/formasi tidak diceritakan. Taktis kampanye Prancis + X di Mirebeau.",
     "sumber_posisi": "Mirebeau di taktis Prancis; X saat penangkapan."},
    {"battle_id": "zara-1202", "keputusan": "taktis-x",
     "kode": ["B1-15", "B1-16", "B1-17", "B1-18"],
     "ketuk": None,
     "alasan": "Penerimaan tawaran, Dandolo mengambil salib, Zara jatuh, salib di tembok; serbuan tidak diceritakan per ketuk. Taktis Adriatik + X saat Zara jatuh.",
     "sumber_posisi": "Rute laut Venesia-Zara jalur asli; X di Zara November 1202."},
    {"battle_id": "zhongxingfu-1209", "keputusan": "taktis-tanpa-x",
     "kode": ["B17-06", "B17-07"],
     "ketuk": None,
     "alasan": "Bendungan jebol membanjiri kamp Mongol, kota tidak jatuh lalu menyerah; tidak ada kontak pasukan. Taktis sungai/kepungan tanpa X.",
     "sumber_posisi": "Zhongxingfu + Sungai Kuning di taktis; garis sungai bersumber, bukan lurus manual."},
    {"battle_id": "la-roche-1214", "keputusan": "region-tanpa-x",
     "kode": ["B20-15"],
     "ketuk": None,
     "alasan": "John mengepung, Louis datang, bangsawan Poitou menolak bertempur, John mundur; pertempuran batal. Region + pin kastel/arsir kepungan, tanpa X.",
     "sumber_posisi": "La Roche-aux-Moines dekat Angers, pin di region Prancis."},
]
SIMBOL_X = {"B6-04", "B7-13", "B19-06", "B1-17"}
ALASAN_LEVEL = {
    "dunia": "Pembuka/pindah arc jauh: orientasi dunia dan posisi arc sebelum detail.",
    "region": "Level bawaan arc: siapa memerintah apa, diplomasi/suksesi/rute jauh/panel terbaca; detail antar-kota tidak dituntut baris ini.",
    "taktis": "Tempat bernama berdekatan/gerak kampanye-kepungan yang tidak terbaca di region; semua wilayah berwarna+berlabel+arsir+panah jalur asli.",
    "battle": "Battle penuh per kebutuhan+durasi naskah perang: kontak bersumber tiga ketuk diceritakan VO; blok volume bergerak langsung, X saat kontak, tanpa wash/panah, legenda 1 block = 1 company.",
}
RANTAI_AWAL = {"B4-01": "dunia", "B5-01": "dunia", "B6-01": "dunia",
               "B16-01": "dunia", "B19-01": "dunia"}

def runs(seq):
    out, i = [], 0
    while i < len(seq):
        j = i
        while j < len(seq) and seq[j] == seq[i]:
            j += 1
        out.append((seq[i], i, j - 1))
        i = j
    return out

def blokof(kode):
    return "PROLOG" if kode.startswith("P") else "Blok " + kode[1:].split("-")[0]

def main():
    if not os.path.exists(BAK):
        shutil.copy2(PLAN, BAK)
    bak = json.load(open(BAK))
    d = json.load(open(PLAN))
    b = d["baris"]
    # Idempoten: mulai dari level backup, terapkan MANUAL di atasnya.
    seq = [x["level_akhir"] for x in bak["baris"]]
    catatan = {}
    for i, x in enumerate(b):
        if x["kode"] in MANUAL:
            lvl, alasan = MANUAL[x["kode"]]
            if seq[i] != lvl:
                catatan[x["kode"]] = f"Manual {seq[i]} -> {lvl}: {alasan}"
            seq[i] = lvl
    total = d["total_durasi_dtk"]
    dur = []
    for i, x in enumerate(b):
        nxt = b[i + 1]["offset_global_dtk"] if i + 1 < len(b) else total
        dur.append(round(max(nxt - x["offset_global_dtk"], 0), 3))
    run_of = {}
    for n, (lvl, i, j) in enumerate(runs(seq), 1):
        rid = f"run-{n:03d}-{lvl}"
        rdur = round(sum(dur[i:j + 1]), 3)
        for k in range(i, j + 1):
            run_of[k] = {"run_level_id": rid, "level": lvl, "kode_awal": b[i]["kode"],
                         "kode_akhir": b[j]["kode"], "jumlah_baris": j - i + 1,
                         "durasi_run_dtk": rdur}
    battle_of = {}
    for grp in BATTLE:
        for kode in grp["kode"]:
            battle_of[kode] = grp
    urut = ["dunia", "region", "taktis", "battle"]
    for i, x in enumerate(b):
        baru = seq[i]
        x["level_zoom"] = baru
        x["level_akhir"] = baru
        awal = RANTAI_AWAL.get(x["kode"])
        x["level_awal"] = awal if (awal and awal != baru) else baru
        alasan = ALASAN_LEVEL[baru]
        if x["kode"] in catatan:
            alasan = catatan[x["kode"]] + " " + alasan
            x["catatan_halus_zoom"] = catatan[x["kode"]]
        elif "catatan_halus_zoom" in x and x["kode"] not in MANUAL:
            pass  # catatan penghalusan otomatis sebelumnya dipertahankan
        x["alasan_level"] = alasan
        x["run"] = run_of[i]
        x["run_level_id"] = run_of[i]["run_level_id"]
        x["durasi_run_dtk"] = run_of[i]["durasi_run_dtk"]
        x["simbol_x"] = x["kode"] in SIMBOL_X
        grp = battle_of.get(x["kode"])
        x.pop("kandidat_battle_animasi_penuh", None)
        if grp:
            x["battle_id"] = grp["battle_id"]
            x["keputusan_battle"] = grp["keputusan"]
            x["battle_animasi_penuh"] = grp["keputusan"] == "battle-penuh"
            x["sumber_posisi"] = grp["sumber_posisi"]
            if grp["ketuk"]:
                x["battle_ketuk"] = grp["ketuk"]
            else:
                x.pop("battle_ketuk", None)
        else:
            x.pop("battle_id", None); x.pop("keputusan_battle", None)
            x.pop("battle_animasi_penuh", None); x.pop("sumber_posisi", None)
            x.pop("battle_ketuk", None)
        if i == 0:
            x["transisi_zoom"] = f"masuk {baru} (shot pembuka)"
        elif x["level_awal"] != baru:
            x["transisi_zoom"] = (f"rantai pembuka {x['level_awal']}->{baru} satu gerak menerus: pan ke tengah event "
                                  f"(1,0-1,6 dtk) lalu zoom berjangkar (1,6-2,0 dtk, subpixel); dihitung satu pergantian")
        elif seq[i - 1] != baru:
            arah = "zoom masuk" if urut.index(baru) > urut.index(seq[i - 1]) else "zoom keluar"
            lewat = ""
            if abs(urut.index(baru) - urut.index(seq[i - 1])) > 1:
                antara = urut[min(urut.index(baru), urut.index(seq[i-1])) + 1:max(urut.index(baru), urut.index(seq[i-1]))]
                lewat = f"; satu gerak menerus melewati {'/'.join(antara)} lewat crossfade 0,6 dtk tanpa berhenti, BUKAN potongan"
            x["transisi_zoom"] = (f"{seq[i-1]}->{baru}: pan ke tengah event (1,0-1,6 dtk) lalu {arah} "
                                  f"berjangkar titik event (1,6-2,0 dtk, subpixel); selesai sebelum kata kunci VO{lewat}")
        else:
            x["transisi_zoom"] = f"diam di {baru} (pan halus antar titik bila perlu, tanpa zoom besar)"
    # Cermin blok[].shots
    by_kode = {x["kode"]: x for x in b}
    fields = ["level_zoom", "level_awal", "level_akhir", "alasan_level", "run",
              "run_level_id", "durasi_run_dtk", "simbol_x", "transisi_zoom",
              "battle_id", "keputusan_battle", "battle_animasi_penuh",
              "sumber_posisi", "battle_ketuk", "catatan_halus_zoom"]
    for bl in d["blok"]:
        for s in bl["shots"]:
            src = by_kode[s["kode"]]
            for f in fields:
                if f in src:
                    s[f] = src[f]
                else:
                    s.pop(f, None)
            s.pop("kandidat_battle_animasi_penuh", None)
    d.pop("battle_kandidat_animasi_penuh", None)
    # Durasi per kelompok battle dari offset
    dur_by_kode = {b[i]["kode"]: dur[i] for i in range(len(b))}
    keputusan = []
    for grp in BATTLE:
        keputusan.append({**grp, "durasi_naskah_perang_dtk": round(sum(dur_by_kode[k] for k in grp["kode"]), 1)})
    d["battle_keputusan_animasi_penuh"] = {
        "status": "DIPUTUSKAN per kebutuhan + durasi naskah perang (Skipper 2026-12-15); TIDAK ada kuota maksimal, maks 4/L26 dicabut",
        "aturan": "Battle penuh hanya bila kontak bersumber diceritakan VO dalam tiga ketuk (mendekat->kontak->pecah/hasil) dan durasi naskah perang cukup; selain itu taktis+X, taktis kepungan, atau region. Jumlah battle penuh mengikuti kebutuhan episode, bukan kuota.",
        "kelompok": keputusan,
    }
    d.setdefault("aturan", {})["battle_animasi_penuh"] = (
        "Tidak ada aturan maksimal (Skipper 2026-12-15, maks 4/L26 dicabut). "
        "Battle penuh per kebutuhan + durasi naskah tentang perangnya: kontak bersumber "
        "tiga ketuk diceritakan VO dan durasi cukup = battle penuh; selain itu taktis+X/"
        "taktis kepungan/region. Keputusan per kelompok di battle_keputusan_animasi_penuh.")
    d["aturan"]["zoom_laju"] = (
        "Pergantian level zoom maks 1,5/menit (batas atas, bukan kuota minimum; di bawah 1,0 boleh "
        "bila detail terbaca) per blok internal dan seluruh episode; maks 2 gerak per jendela 60 dtk; "
        "jarak antar-gerak min 20 dtk. Rantai pembuka lewat level antara tanpa berhenti dihitung satu gerak. "
        "Laju blok dihitung transisi internal blok; transisi masuk/rantai pembuka dihitung di laju episode+jendela. "
        "Lama bertahan min: dunia 6 dtk, taktis 10 dtk/2 baris, battle tiga ketuk dalam durasi naskah perang. "
        "Tidak ada pola A-B-A <15 dtk. Skill map-timeline v0.3.41.")
    json.dump(d, open(PLAN, "w"), ensure_ascii=False, indent=1)

    # --- Gate ---
    gerak = []  # satu gerak per shot yang levelnya berubah (rantai = satu)
    prev = None
    for i, x in enumerate(b):
        berubah = (prev is not None and prev != x["level_awal"]) or x["level_awal"] != x["level_akhir"]
        if berubah:
            gerak.append((x["offset_global_dtk"], x["kode"]))
        prev = x["level_akhir"]
    menit = total / 60
    maks60 = max((sum(1 for t, _ in gerak if s <= t < s + 60) for s, _ in gerak), default=0)
    jarak = [round(c[0] - a[0], 1) for a, c in zip(gerak, gerak[1:])]
    blokdur = collections.Counter(); cnt_all = collections.Counter(); cnt_int = collections.Counter()
    first_kode = {}
    for bl in d["blok"]:
        first_kode[bl["shots"][0]["kode"]] = bl["blok"]
    for i, x in enumerate(b):
        blokdur[blokof(x["kode"])] += dur[i]
    for t, kode in gerak:
        cnt_all[blokof(kode)] += 1
        if kode not in first_kode:
            cnt_int[blokof(kode)] += 1
    laju_blok = {bl: {"durasi_menit": round(blokdur[bl] / 60, 2),
                      "gerak_total": cnt_all[bl], "laju_total": round(cnt_all[bl] / (blokdur[bl] / 60), 2),
                      "gerak_internal": cnt_int[bl], "laju_internal": round(cnt_int[bl] / (blokdur[bl] / 60), 2)}
                 for bl in blokdur}
    run_final = runs(seq)
    aba = [(b[i2]["kode"], b[j2]["kode"], l2, round(sum(dur[i2:j2+1]), 1))
           for (l1, i1, j1), (l2, i2, j2), (l3, i3, j3) in zip(run_final, run_final[1:], run_final[2:])
           if l1 == l3 and sum(dur[i2:j2 + 1]) < 15]
    pendek = [(lvl, b[i]["kode"], b[j]["kode"], round(sum(dur[i:j+1]), 1))
              for lvl, i, j in run_final
              if (lvl == "dunia" and sum(dur[i:j+1]) < 6) or (lvl == "taktis" and sum(dur[i:j+1]) < 10 and j - i + 1 < 2)]
    print(json.dumps({
        "shot": len(b), "durasi_menit": round(menit, 2),
        "level": dict(collections.Counter(seq)),
        "manual_diubah": sorted(catatan.keys()),
        "gerak_total": len(gerak), "laju_episode_per_menit": round(len(gerak) / menit, 2),
        "maks_gerak_per_60dtk": maks60,
        "jarak_min_antar_gerak_dtk": min(jarak) if jarak else None,
        "jarak_di_bawah_20": [(gerak[i][1], gerak[i+1][1], jarak[i]) for i in range(len(jarak)) if jarak[i] < 20],
        "laju_blok": laju_blok,
        "pola_ABA_di_bawah_15dtk": aba,
        "run_pendek_di_bawah_minimum": pendek,
        "battle_penuh": [(g["battle_id"], g["kode"][0], g["kode"][-1],
                          round(sum(dur_by_kode[k] for k in g["kode"]), 1))
                         for g in BATTLE if g["keputusan"] == "battle-penuh"],
        "bukan_battle_penuh": [(g["battle_id"], g["keputusan"],
                                round(sum(dur_by_kode[k] for k in g["kode"]), 1))
                               for g in BATTLE if g["keputusan"] != "battle-penuh"],
    }, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
