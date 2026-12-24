# Templat Atlas Chronicles

Salin bagian yang dibutuhkan. Stasiun S1–S8 dijelaskan di `atlas-chronicles.md`.

## 1. Kerangka — `kerangka-<slug>.md` (S1)

```
# Kerangka: The World When <peristiwa> (<tahun>–<tahun>)
Status: DRAF | DISETUJUI SKIPPER <tgl>
JENIS: FAKTA · MODE: DOKUMENTER · REGISTER: <…> · BAHASA: <EN|ID> · Narator: <suara> · tempo <kata/dtk> [asal]
Sasaran film: <mnt> pada 110–120 kata/mnt → <kata> kata (110–120 × mnt)
Kekacauan pembuka prolog: <…>
Ironi prolog per family (semua family, satu kalimat): <family> = <siapa, sedang apa, ironinya> | …
Penanda waktu, bukan pusat: <peristiwa judul>
Janji prolog → blok yang membayar: <janji> → <blok> | …
Sengaja TIDAK dijanjikan (kejutan babak akhir): <…>
Baris terakhir film (pukulan): <…>
Keputusan terbuka untuk Skipper: <…>
```

| Babak | Blok | Family (kunjungan ke-) | Siapa | Kenapa penting | Efek ke family lain | Ironi satu kalimat | Jembatan masuk | Adegan besar / hening | Vonis |
|---|---|---|---|---|---|---|---|---|---|

Cek sebelum diajukan: tiap sel terisi · maks 3 kunjungan per family (tulang babak 4, dinyatakan) · 5 hening besar · sekitar 12 adegan besar · lompatan mundur ditandai · 0 blok yang hanya "terjadi di tahun yang sama".

> Catatan "adegan besar" (2026-12-21): sekitar 12 adegan besar di sini adalah **adegan naratif naskah** (momen cerita yang ditahan), **bukan kuota fullscreen/selingan**. Jumlah dan syarat selingan fullscreen diatur aturan selingan tersendiri (antarblok + shot statis ≥12 dtk, 3–4 dtk; war beraksi cerita maks 3 dtk mulai episode 2), bukan angka 12 ini; penanda `[ADEGAN BESAR n/12]` di §3 juga penanda naratif, bukan jatah fullscreen.

## 2. Kartu — `kartu-<slug>.md` (S2)

Satu tabel per blok. Nama kolom persis; `naskah_stage.py sumber` membacanya.

| Kode | Siapa → tindakan → objek → urutan | Sumber 1 | Sumber 2 | Status | Kata aman / catatan |
|---|---|---|---|---|---|
| PA10c | Louis (luka dua kali) → menolak meninggalkan → kaisar Baldwin; sesudah pengejaran | Villehardouin, https://www.gutenberg.org/cache/epub/6032/pg6032.txt | <teks lain, URL/halaman> | LOLOS | — |

(Contoh bentuk; sumber kedua diisi dari teks yang dibuka.)

- **Kode** = kode baris naskah; boleh beberapa kode dipisah koma. Sebelum draf, pakai kode sementara.
- **Status:** `LOLOS` (dua sumber independen dibuka) · `LOLOS — SATU SUMBER` (hanya dengan rumusan berjarak) · `NONFAKTA` (jembatan, pertanyaan, pukulan tanpa klaim baru) · `CADANGAN` · `TOLAK`.
- Sumber wajib memuat URL atau halaman. "Alexios IV" saja bukan sumber.
- Skrip menolak situs turunan yang dikenalnya. Yang belum dikenal tetap tanggung jawab penulis.

## 3. Format stage — `naskah-<slug>-v<n>-stage.md` (S3)

```
# NASKAH v1 — <judul> (<tgl>)
STATUS: DRAF | SIAP KUNCI | TERKUNCI — kerangka: <berkas> · kartu: <berkas> · catatan versi: <berkas>

## PROLOG — <kekacauannya>
- **P01** — <teks VO>
- **[NAPAS]**

## BABAK I — <tahun> · <judul babak>
### Blok 1 — <family> (<tahun>)
- **A01** — <teks VO>
- **A01·2** — <lanjutan>
- **[ADEGAN BESAR 1/12 — <adegan>, <kode>]**
- **[NAPAS — hening besar, tanpa musik]**
…
- **[Layar gelap. Judul: … Tanpa baris VO sesudah ini.]**

## Lampiran A — peta blok dan hitungan
<hasil `naskah_stage.py lampiran`>
```

Babak adalah struktur naskah: judul babak tampil hanya di header rail, tidak ada kartu/tulisan babak di layar dan tidak ada penanda tirai di naskah ep2+ (penanda `[TIRAI]` hanya legacy naskah ep1 yang masih dibaca parser). Penanda penonton = selingan fullscreen pembuka blok (+ tulisan singkat/quote ep2+).

Kode: 1–4 huruf besar + angka, huruf kecil dan `·n` boleh mengikuti (`KW9a`, `PF09b·2`). Satu kode untuk satu baris, tidak dipakai ulang sesudah dibuang. Catatan di ujung baris ditulis dalam `[ ]`.

Batas baris: sasaran ≤25 kata; baris yang lebih panjang dipecah atau diberi alasan; tidak ada kalimat >30 kata. Fragmen pendek beruntun boleh sebagai irama ("Not France. …").

## 4. Brief review penuh (S5, satu kali)

```
Kamu reviewer naskah Atlas Chronicles. Read-only; jangan mengubah berkas.
Baca: <naskah>, <kerangka>, <kartu>, <keluaran cek>. Konsep terkunci: script-forge references/atlas-chronicles.md bagian C. Jangan mengusulkan konsep baru.
Hitungan, napas, panjang baris, dan lampiran sudah dicek skrip; jangan diulang.

1. Vonis satu kalimat dan temuan per aspek, tanpa skor angka (tidak ada skor tanpa rubrik yang dikunci Skipper): prolog subjek–objek–tragedi, keadaan dunia, keutuhan family, ironi, signifikansi, sambungan, ruang napas, gaya bahasa, penutup. Premis tunggal/kerapian paksa dan kata ganti tanpa antecedent adalah temuan WAJIB kejelasan.
2. WAJIB — tabel: baris | masalah | pengganti | dasar. Hanya: fakta/siapa-melakukan-apa, sebab terbalik, urutan/sambungan rusak, rujukan salah alamat, ironi meleset, napas.
   Buka sumbernya untuk baris berisiko dan sebut mana yang DIBUKA, CUPLIKAN, atau TIDAK DICEK.
   Uji tiap pengganti bersama dua baris sebelum dan sesudahnya sebelum menuliskannya.
3. SARAN — maks 10, terpisah; tidak menahan kunci.
4. Blok tipis yang tersisa, dan blok yang jangan disentuh.
5. Batas review: apa yang tidak diperiksa.
Jujur; jangan memberi angka rasa. Bahasa Indonesia.
```

## 5. Brief review diff (S6)

```
Read-only. Nilai HANYA baris bertanda BARU/UBAH/PINDAH dan sambungannya di paket ini: <keluaran paket>. Kartu baris itu: <…>. Daftar WAJIB putaran lalu: <…>.
Jawab: (1) tiap WAJIB lama: tertutup atau belum; (2) WAJIB baru, bila ada, dengan pengganti yang sudah diuji bersama tetangganya; (3) "0 WAJIB, teks siap kunci" atau "belum".
Tanpa skor angka. Jangan membuka aspek atau blok di luar paket kecuali menemukan fakta salah.
```

## 6. Catatan versi — `catatan-versi-<slug>.md`

| Versi | Tgl | Pemicu | Baris berubah (dari `cek --lama`) | WAJIB ditolak + alasan | Gerbang |
|---|---|---|---|---|---|
