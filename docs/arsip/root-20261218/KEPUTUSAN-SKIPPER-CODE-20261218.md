# Daftar keputusan yang butuh vonis Skipper (dikumpulkan Code, 2026-12-18)
Aturan kerja: hal teknis diputuskan Code dan dicatat; hanya butuh vonis dikumpulkan di sini.

## Sudah diputuskan Code (teknis, bisa dibalik)
1. Shield negara dipasang pada pin ibu kota (engine: nama shield -> kota di `data/shield-kinds.json` -> menempel di atas pin), supaya tidak menutup kepala panah. Penyebab masalah B3-01: shield saya pindah tepat ke ujung rute.
2. Shield pasukan di shot war digeser ke blok pasukan sewarna terdekat bila lebih jauh dari 12% lebar bingkai (11 shield).
3. Arah kepala panah dihitung dari tangen sepanjang ~26 px lintasan, bukan 8 titik.
4. Label polity di luar tahun berlaku (toleransi +-5 th) tidak digambar; label deny-list berstatus terverifikasi (Muse) ditegakkan engine tingkat tahun.
5. Successor 1204 dan Mongol tidak digambar (wash+label) sebelum tahun berdirinya lewat toleransi (`data/near-year-not-before.json`): Latin/Nicaean/Thessalonica/Epirus/Athens/Negroponte/Trebizond 1204 (Nicaea 1205), Mamluk 1206, Mongol 1206. Diduga penyebab wash Byzantium berlubang di B3-01 (wash Thessalonica/Epirus/Athens menimpa).
6. Teks legend shield: State shield (capital) / Army shield / State / army shield.

## Perlu vonis Skipper
A. Shield tokoh "pasukan" yang orangnya bukan komandan (mis. Innocent III paus di B8-06 karena VO ada kata kerja perang): sah atau dicabut? Deteksi saat ini per shot, bukan per tokoh.
B. 91 dari 151 shot yang kehilangan shield belum punya still pengganti (daftar: Muse). Aturan "tanpa still sebelum kontak" menahan penambahan otomatis.
C. Ibu kota negara pada `shield-kinds.json` (Venice, Konstantinopel, Troyes, Blois, Tbilisi, Nicaea, Arta, Trebizond, Delhi, Marrakesh, Zhongdu): setuju? Hungary/Khwarezm/Mongol/Khalji/suku tanpa ibu kota pasti -> shield dicabut.
D. Pemotongan bulan (Latin Empire sebelum Mei 1204, Byzantium sesudah Apr 1204) tidak bisa di engine tahun-saja: butuh `polity_override` dengan desimal tahun atau pemisahan per shot. Pilih: (1) desimal tahun di engine, (2) per-shot override data.
E. Gahadavala dihentikan labelnya setelah 1197 (Muse); wash tetap Cliopatria sampai 1201. Dibiarkan?
F. Landscape: dua lapis (`style.landscape` flag per blok default mati) disetujui? Sketsa tiga frame menunggu langkah P0 selesai.

## Pembaruan 2026-12-18 (sesudah jawaban Skipper)
- **A (Innocent III B8-06)**: diputuskan dicabut. Terpasang lewat `cabut_manual` di `shield-kinds.json`.
- **D (tahun desimal)**: diputuskan, terpasang (`shot_year_dec`, batas float di override/deny-list/near-year-not-before).
- **Fullscreen**: terpasang (`"fullscreen": true`, gate, preflight). Daftar shot fullscreen (maks 42) menunggu pilihan Muse/Skipper; preflight memberi 131 kandidat statis >= 6 dtk.
- **Aturan shield tokoh diperketat**: aksi harus di kalimat VO yang menyebut tokoh itu. Total 378: 297 dicabut, 18 negara, 63 pasukan.
- **Wash override baru** (`polity-override.json`): Rum (Antalya 1207, strip Aegea), Byzantine hilang sesudah Apr 1204, Latin dari 9 Mei 1204, Nicaea dari musim semi 1205, Great Jin hilang dari 1233.4. Batas strip Aegea Rum adalah perkiraan; perlu penilaian Skipper pada contact sheet.
- **Belum dikerjakan**: landscape (rencana di `RENCANA-LANDSCAPE-20261218.md`), Normandy merah sampai 24 Jun 1204, wash suku B2/B14, swatch legend "Realm colour" tidak cocok warna wash (B11-01).
