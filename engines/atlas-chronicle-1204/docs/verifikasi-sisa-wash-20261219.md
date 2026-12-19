# Verifikasi jalur sisa-wash — 2026-12-19

Basis `muse-engine-lanjut-20261218` 5778cd9, cabang `muse-sisa-wash-20261219`.
Bukti: simulasi geometri Cliopatria + polity-override (replika `clio_dicts_for`,
titik uji di bawah), preflight blok 4/5/7/17/21 exit 0 (5 temuan warn lama),
frame bukti 960x540 shot terdampak di `~/workspace/your_files/sisa-wash-20261219/`.
Vonis mata Skipper BELUM ada.

## Wash Rum (Aegean/Antalya/Sinop)

- Strip subtract Aegea lama berhenti 1209.9: di snapshot 1215 bounds barat
  wash Rum kembali 27.6E (menyentuh Aegea). Diperpanjang `to: 1300`;
  bounds barat 1215 kini 29.4E. Titik Izmir: 1202 Byzantine, 1206-1215
  Nicaean, tidak pernah Rum.
- Antalya kosong di semua tahun sebelum perbaikan (takik geometri Cliopatria),
  termasuk sesudah direbut Rum 5 Mar 1207. Ditambah union kotak pesisir
  kecil `from: 1207.17`. Titik Antalya: 1202/1206 kosong, 1208-1215 Rum.
- Sinop sama: kosong selalu, direbut Rum Nov 1214. Union kotak kecil
  `from: 1214.85`. Titik Sinop: 1212 kosong, 1215 Rum.
- Kotak union adalah perkiraan pesisir, bukan batas persis (dicatat di `_nota`).

## Wash Jin 1233 (B21-10)

- Override hapus Jin dari 1233.4 sudah ada dan benar, tetapi B21-10 tidak
  punya `year_dec` sehingga memakai snapshot blok 1215: wash Jin utuh
  menguasai utara padahal rail "1233-1234 · The Jin fall".
- Dipasang `year_dec: 1233.6` di data-shot blok21. Simulasi 1233.6:
  Zhongdu Mongol, Kaifeng kosong (Jin terhapus override), Hangzhou Song.
  Perbandingan 1211/1215: Zhongdu+Kaifeng Jin, Hangzhou Song (benar).
- Catatan terbuka (di luar tugas jalur ini): shot epilog kilas-maju lain
  B21-09 (1230-1261) dan B21-11 (1227) juga tanpa `year_dec`.

## Warna Brittany/Anjou dan Jin/Song

- Akar: warna hash bertabrakan — Angevin Empire, Great Jin, Mongol Empire
  semua [70,100,150], sama dengan biru Prancis spec. Wash terlihat berganti
  pemilik antarshot padahal geometri tetap (Rennes/Angers = Angevin 1199-1204;
  Brittany vasal di atasnya; Anjou bukan polity terpisah, bagian Angevin).
- Warna spec tetap dipasang di `style.spec` ke-21 config blok: Angevin
  [178,34,52], Great Jin [176,110,24], Southern Song [34,110,60],
  Mongol Empire [140,32,44]. Densitas aktif/nonaktif tidak berubah.

## Kashmir pengganti Lohara

- Sudah ada wash bersumber: polity `Kashmir` Cliopatria sendiri
  (1202-1209, 1210-1215) menutup Srinagar sesudah wash Lohara dibuang.
  Titik Srinagar 1203/1215: Kashmir. Titik Pamir: kosong. Tidak ada
  geometri karangan; label default KASHMIR.

## Frame bukti

Lembar `lembar-bukti-sisa-wash-20261219.jpg` (960x540 per frame):
B4-10 Rum 1202, B7-02/B7-04/B7-06 Brittany-Anjou-Prancis,
B17-03/B17-16 Jin-Song-Mongol, B21-10 Jin jatuh 1233, B5-10 Kashmir/Delhi.

## Temuan review Code atas contact sheet (11:50 WIB) — diverifikasi dulu

- **B13-15 "TODAY"**: label dinasti abad 13 di frame masa kini. Shot diberi
  `no_auto_labels: true` (dukungan engine 1 baris); wash tetap, label polity
  abad pertengahan tidak digambar di frame today. B13-16 tidak ada di data-shot.
- **Kara-Khitans 1219-1221 (B18-16/17/19)**: benar anakronis, Qara Khitai
  hancur 1218. Override hapus wash dari 1218.8 + deny-list label
  `not_after: 1218`. Titik Balasagun: 1217 Kara-Khitans, 1219 kosong.
- **Mamluk di Ghazni 1206 (B18-02/03)**: titik Ghazni = Ghurid, bukan Mamluk;
  yang salah penempatan label. Deny-list Mamluk diberi `label_box`
  [72,20,88,32] (India utara/Delhi saja).
- **Normandy merah di B21-01/03**: geometri Angevin Cliopatria tetap menutup
  Normandia sesudah 1204 dan menimpa wash Prancis. Override subtract Angevin
  kotak utara Loire dari 1204.48. Titik Rouen/Angers 1215: France saja;
  Bordeaux tetap England.
- **Toulouse biru seperti Prancis (B16-03..06)**: geometri Toulouse benar
  terpisah, warna hashnya cokelat muda dan tertukar baca dengan densitas.
  Warna spec tetap ungu [128,84,140].
- **Trebizond kegedean (B9-02..06)**: sebagian benar — klaim Krimea
  (lat s.d. 44.78) dipotong. Pesisir selatan s.d. Sinop dipertahankan:
  Sinop baru direbut Rum dari Trebizond 1214, jadi wash pesisir panjang
  1204 historis. Warna spec biru pin [44,96,160].
- **B1-02 ungu Anatolia label RUM**: ungu = Byzantium (benar untuk Anatolia
  barat 1198, titik Izmir Byzantine; Konya/Ankara Rum). Yang perlu vonis
  mata: posisi label RUM di frame bukti, bukan wash-nya.
- **B19-19 Almohad bocor ke laut**: bounds geometri [-11.62,27.93,18.9,40.74]
  memang mencakup laut; apakah bocor terlihat tergantung clip land-mask.
  Dicek di frame bukti; belum diubah datanya sebelum terbukti terlihat.
- **B2-01 pin ZARA di peta stepa**: benar, pin sisa transisi. Dihapus dari
  data-shot blok02 (caption tetap menyebut utang Zara secara lisan).
- **Warna Inggris/Mongol/Khwarezm antarblok**: Inggris 1204 = geometri
  Angevin, 1215 = Kingdom of England — dua polity, dua warna hash. Warna
  spec disamakan: England = Angevin merah [178,34,52]; Khwarezmid spec
  [110,110,60]; Mongol sudah spec merah gelap. Label ANGEVIN/ENGLAND yang
  jatuh di wilayah tetangga diharapkan membaik sesudah subtract Angevin;
  sisanya penempatan label otomatis, vonis frame bukti.
- **Shield Innocent III B20-04 di Prancis utara**: benar salah tempat
  (1.8,50.3). Dipindah ke Roma (12.49,41.89), shield negara di ibu kota
  Papal States; kamera shot Inggris, shield mungkin di luar frame —
  itu lebih benar daripada melayang di Prancis.
- Koreksi frame bukti pertama: label KARA-KHITANS masih tampil di B18-16
  karena snapshot blok 18 terkunci 1212. Dipasang `year_dec` B18-13..19
  (1218.5-1221.5); frame ulang B18-16 bersih dari label/wash Kara-Khitans.
  B10-13 label ANGEVIN masih di atas Inggris dengan wash hijau pucat —
  penempatan label otomatis + warna lord-merge, belum terpecahkan jalur ini,
  menunggu vonis mata Skipper.
