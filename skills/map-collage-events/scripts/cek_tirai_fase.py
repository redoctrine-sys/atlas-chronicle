#!/usr/bin/env python3
"""cek_tirai_fase.py — gerbang tirai fase (S-3 Tahap 0 langkah 5, 2026-12-12).

Spesifikasi: jawaban Opus S-3 Tahap 0 (laporan-diskusi-opus-s3-tahap-0.md §4,
7 butir) + konsultasi kolase-fullscreen (laporan-konsultasi-opus-kolase-
fullscreen-fase-20261211.md §6) + format/v6.5.json blok tirai_fase
(keputusan Skipper 2026-12-11 22:21 + 2026-12-12 butir 1-10).

DUA MODE
  (a) Mode klip (sekarang — mockup mandiri):
        python3 cek_tirai_fase.py --klip <tirai-...mp4> --manifest <tirai-....json>
            [--penempatan penempatan-tirai.json] [--manifest-lain a.json b.json ...]
            [--registri registri-still-1204.json] [--srt segmen.srt] [--vo stem-vo.wav]
            [--format format/v6.5.json] [--tmpdir DIR] [--hasil FILE]
      Memeriksa klip tirai + manifestnya. Butir yang butuh plan/builder
      (cocok-rel penuh, puncak stem VO, rel tampak sebelum nama tiba)
      dilaporkan TIDAK TERUKUR, bukan LOLOS.
  (b) Mode plan (Tahap 1 — sesudah builder bisa menulis shot buka_fase):
        python3 cek_tirai_fase.py --plan <shot-plan.json> --video <segmen.mp4>
            [--manifest-dir tirai-fase/] [--srt ...] [--vo ...] [--hasil FILE]
      Mencari shot bertipe buka_fase di plan, memeriksa butir 1-3 dari
      plan/SRT/stem, lalu mengekstrak jendela 4 dtk tiap tirai dari video
      dan menjalankan pemeriksaan mode klip di atasnya. Tanpa shot
      buka_fase di plan, status = TIDAK-TERUKUR (bukan LOLOS).

Butir Opus §4 (ambang):
  1 jumlah+posisi: <=4 tirai/episode; maks 1 per fase; baris bertanggal
    terakhir sebelum tirai milik fase lama, pertama sesudahnya milik fase
    baru (batas 1204,25 / 1205,0); THE FALL tepat sebelum V091.
  2 cocok-rel: judul + tahun = kepala rel di frame pertama sesudah tirai,
    tidak mundur fase >=20 dtk; Prolog dicocokkan judul + rentang episode.
    (Mode klip: hanya judul+tahun vs kosakata rel terkunci di format.)
  3 tanpa VO/cue: 0 tumpang tindih cue/SRT; puncak stem VO di jendela
    <= -60 dBFS. (Mode klip tanpa --vo/--srt: TIDAK TERUKUR; yang bisa
    diukur: tidak ada stream subtitle di mp4 + tidak ada cue SRT bila
    --srt diberikan.)
  4 cakupan+keluar: 0,3-3,2 dtk: 0 piksel peta/rel/band; keluar: hanya nama
    fase bergerak, berakhir di kotak kepala rel; tahun, quote, label
    bergeser <=1 px; rel tampak sebelum nama tiba. Prolog: semua memudar
    di tempat. (Rel-tampak hanya mode plan.)
  5 ubin: semua ubin dari fasenya; ubin ganda hanya Prolog + fase sesuai
    tanggalnya, tidak di posisi sama (tumpang >50% ubin terkecil);
    subjek + tempat sama tidak berbagi sisi/sudut; still beat pertama
    sesudah tirai tidak di kiri atas (GAGAL) dan tidak termasuk 5 ubin
    paling terang (PERINGATAN saja — kecerahan s44/s01/s72 diterima,
    Opus Tahap 0 butir 2); aturan 30 dtk TIDAK berlaku (v4 kartu judul).
  6 keterbacaan: judul, quote >=4,5:1 dan label >=4,0:1 (pengecualian
    tirai, Opus Tahap 0 butir 2 — label 50% 4,14-4,40:1 diterima, dicatat
    sebagai peringatan bila <4,5) di t=1,0 / 2,0 / 3,1 (ambil terburuk);
    tinggi huruf label >=14 px; label tampil selama ubin tampil (label
    harus sudah tampak saat latar penuh, t=0,3 dtk).
  7 durasi: tepat 120 frame (4,0 dtk) untuk KEEMPAT tirai; lama quote utuh
    dicatat, PERINGATAN bila <2,3 dtk.

Pengukuran piksel (kalibrasi, 2026-12-12): kontras = luminansi relatif
WCAG antara piksel glif (mask krem R>120, G>110, B>95, R-B<50) dan median
latar ROI yang sama. Di frame statis: Prolog 4,35 (laporan semalam 4,32),
PRE FALL 4,33 (4,37), POST FALL 4,28 (4,48), THE FALL v5 4,36 (4,56) —
selisih <=0,2; ambang 4,5:1 tetap yang memutuskan. Label diukur di ROI
kanan-bawah (x 1000-1262, y 668-700); judul/quote di kotak dari
manifest ukuran_terukur (blok_atas/bawah, cy_judul, cy_quote).

Manifest yang sekarang (v5/v6/v1/v2) hanya memuat id + file per ubin
(Opus §4: manifest perlu xywh, subjek, tempat, tanggal_cerita, fase).
Sampai manifest dilengkapi, posisi dihitung dari urutan `belakang`:
grid 5x4 (256x180) untuk 20 ubin; Prolog 11 ubin memakai penempatan
builder bangun-tirai-3-fase.py PROLOG_PLACEMENTS (dicatat di sini).
Tanggal/subjek/tempat ubin dibaca dari REGISTRI_BAWAAN di bawah (dibangun
2026-12-12 dari plan S1-S3 + daftar-still + naskah v3.4.3; tiap entri
membawa `sumber`); --registri menimpa/melengkapi. Ubin tanpa entri =
TIDAK TERUKUR untuk sub-cek fase, bukan LOLOS.

Perubahan gerbang lama yang MENUNGGU (TIDAK diterapkan di sini — hanya
cek_leader.py boleh diedit, dan mtime-nya <24 jam, jadi butir (e) pun
TERTUNDA; lihat laporan S-3 Tahap 0 langkah 5):
  - cek_leader.Mesin: jendela_tirai() dari shot buka_fase; sampel_shot()
    membuang frame di dalamnya; cetak DILEWATI-TIRAI; sampel wajib frame
    terakhir sebelum + pertama sesudah tirai.
  - cek_rel.AturanMode: abaikan shot tirai (kalau tidak, shot tanpa zoom
    memutus rangkaian Z1); crossfade harus selesai sebelum tirai dibuka.
  - cek_label_ai mode kolektif: satu label per frame; deteksi magenta
    alpha>=0,78 TIDAK menangkap label 50% — ukur dari selisih render
    dengan/tanpa label (metode kontras di skrip ini adalah rujukannya).

Keluar 0 = LOLOS, 1 = GAGAL, 2 = tidak bisa jalan.
Hanya stdlib + numpy + PIL + scipy + ffmpeg/ffprobe. Tidak menyentuh
video/render/naskah/VO/still, file tirai (hanya BACA), skill, atau git.
"""
import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image

FPS = 30
W, H = 1280, 720
BATAS_PRE_THE = 1204.25
BATAS_THE_POST = 1205.0
KONTRAS_MIN = 4.5
KONTRAS_LABEL_MIN_TIRAI = 4.0  # pengecualian tirai (Opus Tahap 0 butir 2,
                               # disetujui Skipper 12 Des 07:49): label kolektif
                               # 50% terukur 4,14-4,40:1 DITERIMA; ambang umum
                               # judul/quote tetap 4,5:1
LABEL_TINGGI_MIN = 14
LABEL_TAMPAK_DEADLINE = 0.3     # label harus tampak saat latar penuh
QUOTE_UTUH_MIN = 2.3            # PERINGATAN bila di bawah ini
DURASI_FRAME = 120              # 4,0 dtk @ 30 fps, keempat tirai
T_UKUR = (1.0, 2.0, 3.1)

KOSAKATA_REL = {                # format/v6.5.json tirai_fase.judul.kosakata
    'PRE FALL': '1198–1204',
    'THE FALL': '1204',
    'POST FALL': '1205–1210',
}
TAHUN_PROLOG = '1198–1210'      # keputusan Skipper 2026-12-12 butir 3
JUDUL_PROLOG = ['THE WORLD WHEN', 'CONSTANTINOPLE FELL']
BEAT_PERTAMA = {                # still beat pertama sesudah tirai (Opus G4)
    'PROLOG': 's01', 'PRE FALL': 's07', 'THE FALL': 's44', 'POST FALL': 's72'}

# Penempatan Prolog 11 ubin (bangun-tirai-3-fase.py PROLOG_PLACEMENTS):
# s05 lebar ganda 640x240 baris 1; sisanya 320x240, grid 4x3.
PROLOG_PLACEMENTS = [
    ('s05', 0, 0, 640, 240), ('s11', 640, 0, 320, 240), ('s10', 960, 0, 320, 240),
    ('s03', 0, 240, 320, 240), ('s04', 320, 240, 320, 240), ('s06', 640, 240, 320, 240),
    ('s02', 960, 240, 320, 240), ('s12', 0, 480, 320, 240), ('s13', 320, 480, 320, 240),
    ('s14', 640, 480, 320, 240), ('s01', 960, 480, 320, 240),
]

# Registri bawaan ubin (tanggal_cerita, fase, subjek, tempat, sumber).
# Dibangun 2026-12-12 dari plan S1-S3 + daftar-still S1-S10 + naskah v3.4.3
# (generator: ~/workspace/s3t0-uji/gen_registri.py; berkas lengkap:
# ~/workspace/s3t0-uji/registri-still-1204.json, 92 still).
REGISTRI_BAWAAN = {
    'delacroix': {'tahun': 1204.3, 'fase': 'THE FALL', 'vo': 93, 'subjek': 'Delacroix', 'tempat': 'Constantinople', 'sumber': 'V093, 12 Apr 1204 (lukisan asli 1840)'},
    's01': {'tahun': 1204.25, 'fase': 'THE FALL', 'vo': 1, 'subjek': None, 'tempat': None, 'sumber': "plan plan-segmen-01 rel '12–13 Apr 1204' (bulan)"},
    's02': {'tahun': 1204.3, 'fase': 'THE FALL', 'vo': 2, 'subjek': None, 'tempat': None, 'sumber': 'V002 kilas-maju prolog (12 Apr 1204)'},
    's03': {'tahun': 1204.3, 'fase': 'THE FALL', 'vo': 3, 'subjek': None, 'tempat': None, 'sumber': 'V003 kilas-maju prolog (12 Apr 1204)'},
    's04': {'tahun': 1204.3, 'fase': 'THE FALL', 'vo': 4, 'subjek': None, 'tempat': None, 'sumber': 'V004 kilas-maju prolog (12 Apr 1204)'},
    's05': {'tahun': 1204.3, 'fase': 'THE FALL', 'vo': 5, 'subjek': None, 'tempat': None, 'sumber': 'V005 kilas-maju prolog (12 Apr 1204)'},
    's06': {'tahun': 1204.3, 'fase': 'THE FALL', 'vo': 11, 'subjek': None, 'tempat': None, 'sumber': 'V011 kilas-maju prolog (12 Apr 1204)'},
    's07': {'tahun': 1198.0, 'fase': 'PRE FALL', 'vo': 14, 'subjek': None, 'tempat': None, 'sumber': "plan plan-segmen-01 rel '8 Jan 1198' (bulan)"},
    's08': {'tahun': 1200.0833333333333, 'fase': 'PRE FALL', 'vo': 15, 'subjek': None, 'tempat': None, 'sumber': "plan plan-segmen-01 rel '17 Feb 1200' (bulan)"},
    's09': {'tahun': 1199.8333333333333, 'fase': 'PRE FALL', 'vo': 24, 'subjek': None, 'tempat': None, 'sumber': "plan plan-segmen-01 rel '28 Nov 1199' (bulan)"},
    's10': {'tahun': 1204.3, 'fase': 'THE FALL', 'vo': 6, 'subjek': None, 'tempat': None, 'sumber': 'V006 kilas-maju prolog (12 Apr 1204)'},
    's102': {'tahun': None, 'fase': 'POST FALL', 'vo': 182, 'subjek': None, 'tempat': None, 'sumber': 'V182 rentang POST FALL (V138+), tanggal tepat TIDAK TERUKUR'},
    's103': {'tahun': None, 'fase': 'POST FALL', 'vo': 186, 'subjek': None, 'tempat': None, 'sumber': 'V186 rentang POST FALL (V138+), tanggal tepat TIDAK TERUKUR'},
    's105': {'tahun': None, 'fase': 'POST FALL', 'vo': 189, 'subjek': None, 'tempat': None, 'sumber': 'V189 rentang POST FALL (V138+), tanggal tepat TIDAK TERUKUR'},
    's106': {'tahun': None, 'fase': 'POST FALL', 'vo': 193, 'subjek': None, 'tempat': None, 'sumber': 'V193 rentang POST FALL (V138+), tanggal tepat TIDAK TERUKUR'},
    's108': {'tahun': None, 'fase': 'POST FALL', 'vo': 195, 'subjek': None, 'tempat': None, 'sumber': 'V195 rentang POST FALL (V138+), tanggal tepat TIDAK TERUKUR'},
    's109': {'tahun': None, 'fase': 'POST FALL', 'vo': 199, 'subjek': None, 'tempat': None, 'sumber': 'V199 rentang POST FALL (V138+), tanggal tepat TIDAK TERUKUR'},
    's11': {'tahun': 1204.3, 'fase': 'THE FALL', 'vo': 7, 'subjek': None, 'tempat': None, 'sumber': 'V007 kilas-maju prolog (12 Apr 1204)'},
    's117': {'tahun': None, 'fase': 'POST FALL', 'vo': 202, 'subjek': None, 'tempat': None, 'sumber': 'V202 rentang POST FALL (V138+), tanggal tepat TIDAK TERUKUR'},
    's118': {'tahun': None, 'fase': 'POST FALL', 'vo': 205, 'subjek': None, 'tempat': None, 'sumber': 'V205 rentang POST FALL (V138+), tanggal tepat TIDAK TERUKUR'},
    's119': {'tahun': None, 'fase': 'POST FALL', 'vo': 213, 'subjek': None, 'tempat': None, 'sumber': 'V213 rentang POST FALL (V138+), tanggal tepat TIDAK TERUKUR'},
    's12': {'tahun': 1204.3, 'fase': 'THE FALL', 'vo': 9, 'subjek': None, 'tempat': None, 'sumber': 'V009 kilas-maju prolog (12 Apr 1204)'},
    's120': {'tahun': 1261.0, 'fase': 'POST FALL', 'vo': 219, 'subjek': None, 'tempat': 'Constantinople', 'sumber': 'dijepit ke POST FALL; V220 penaklukan kembali 1261'},
    's122': {'tahun': 1241.0, 'fase': 'POST FALL', 'vo': 227, 'subjek': None, 'tempat': None, 'sumber': 'dijepit ke POST FALL; V227 Legnica/Mohi 1241'},
    's123': {'tahun': 1258.0, 'fase': 'POST FALL', 'vo': 228, 'subjek': None, 'tempat': 'Baghdad', 'sumber': 'dijepit ke POST FALL; V228 Baghdad 1258'},
    's13': {'tahun': 1204.95, 'fase': 'THE FALL', 'vo': 10, 'subjek': 'Maimonides', 'tempat': 'Fustat', 'sumber': 'Maimonides wafat 13 Des 1204 di Fustat (V010 "A Scholar Dies"); tanggal rel plan S1 kosong'},
    's14': {'tahun': 1204.3, 'fase': 'THE FALL', 'vo': 11, 'subjek': None, 'tempat': None, 'sumber': 'V011 kilas-maju prolog (12 Apr 1204)'},
    's15': {'tahun': 1201.0, 'fase': 'PRE FALL', 'vo': 25, 'subjek': None, 'tempat': None, 'sumber': "plan plan-segmen-01 rel '1201' (tahun)"},
    's16': {'tahun': 1201.25, 'fase': 'PRE FALL', 'vo': 26, 'subjek': None, 'tempat': None, 'sumber': "plan plan-segmen-01 rel 'Spring 1201' (musim)"},
    's18': {'tahun': 1202.6666666666667, 'fase': 'PRE FALL', 'vo': 31, 'subjek': None, 'tempat': None, 'sumber': "plan plan-segmen-02 rel '8 Sep 1202' (bulan)"},
    's19': {'tahun': 1202.8333333333333, 'fase': 'PRE FALL', 'vo': 32, 'subjek': None, 'tempat': None, 'sumber': "plan plan-segmen-02 rel '24 Nov 1202' (bulan)"},
    's21': {'tahun': 1203.4166666666667, 'fase': 'PRE FALL', 'vo': 40, 'subjek': None, 'tempat': None, 'sumber': "plan plan-segmen-02 rel 'Jun 1203' (bulan)"},
    's22': {'tahun': 1204.0, 'fase': 'PRE FALL', 'vo': 41, 'subjek': None, 'tempat': None, 'sumber': "plan plan-segmen-02 rel 'Jan 1204' (bulan)"},
    's25': {'tahun': 1199.0, 'fase': 'PRE FALL', 'vo': 47, 'subjek': None, 'tempat': None, 'sumber': "plan plan-segmen-02 rel '1199' (tahun)"},
    's27': {'tahun': 1202.0, 'fase': 'PRE FALL', 'vo': 50, 'subjek': None, 'tempat': None, 'sumber': "plan plan-segmen-02 rel '1202' (tahun)"},
    's28': {'tahun': 1202.5833333333333, 'fase': 'PRE FALL', 'vo': 51, 'subjek': None, 'tempat': None, 'sumber': "plan plan-segmen-02 rel '1 Aug 1202' (bulan)"},
    's29': {'tahun': 1203.25, 'fase': 'PRE FALL', 'vo': 52, 'subjek': None, 'tempat': None, 'sumber': "plan plan-segmen-03 rel 'Apr 1203' (bulan)"},
    's30': {'tahun': 1202.0, 'fase': 'PRE FALL', 'vo': 53, 'subjek': 'Maimonides', 'tempat': 'Fustat', 'sumber': 'plan S3 ev_029 rel "1202" kilas_balik'},
    's31': {'tahun': 1202.0, 'fase': 'PRE FALL', 'vo': 57, 'subjek': None, 'tempat': None, 'sumber': "plan plan-segmen-03 rel '1202' (tahun)"},
    's33': {'tahun': 1165.0, 'fase': 'PRE FALL', 'vo': 63, 'subjek': None, 'tempat': 'Acre', 'sumber': 'dijepit ke PRE FALL (Opus semalam 3.7); V063 Acre 1165'},
    's34': {'tahun': 1203.1666666666667, 'fase': 'PRE FALL', 'vo': 67, 'subjek': None, 'tempat': None, 'sumber': "plan plan-segmen-03 rel 'Mar 1203' (bulan)"},
    's36': {'tahun': 1203.0, 'fase': 'PRE FALL', 'vo': 69, 'subjek': None, 'tempat': None, 'sumber': "plan plan-segmen-03 rel '1203' (tahun)"},
    's37': {'tahun': None, 'fase': 'PRE FALL', 'vo': 73, 'subjek': None, 'tempat': None, 'sumber': 'V073 rentang PRE FALL (V014-V090), tanggal tepat TIDAK TERUKUR'},
    's39': {'tahun': None, 'fase': 'PRE FALL', 'vo': 81, 'subjek': None, 'tempat': None, 'sumber': 'V081 rentang PRE FALL (V014-V090), tanggal tepat TIDAK TERUKUR'},
    's41': {'tahun': None, 'fase': 'PRE FALL', 'vo': 83, 'subjek': None, 'tempat': None, 'sumber': 'V083 rentang PRE FALL (V014-V090), tanggal tepat TIDAK TERUKUR'},
    's44': {'tahun': None, 'fase': 'THE FALL', 'vo': 91, 'subjek': None, 'tempat': None, 'sumber': 'V091 rentang THE FALL (V091-V137), tanggal tepat TIDAK TERUKUR'},
    's45': {'tahun': None, 'fase': 'THE FALL', 'vo': 92, 'subjek': None, 'tempat': None, 'sumber': 'V092 rentang THE FALL (V091-V137), tanggal tepat TIDAK TERUKUR'},
    's46': {'tahun': None, 'fase': 'THE FALL', 'vo': 94, 'subjek': None, 'tempat': None, 'sumber': 'V094 rentang THE FALL (V091-V137), tanggal tepat TIDAK TERUKUR'},
    's47': {'tahun': None, 'fase': 'THE FALL', 'vo': 95, 'subjek': None, 'tempat': None, 'sumber': 'V095 rentang THE FALL (V091-V137), tanggal tepat TIDAK TERUKUR'},
    's48': {'tahun': None, 'fase': 'THE FALL', 'vo': 97, 'subjek': None, 'tempat': None, 'sumber': 'V097 rentang THE FALL (V091-V137), tanggal tepat TIDAK TERUKUR'},
    's53': {'tahun': None, 'fase': 'THE FALL', 'vo': 99, 'subjek': None, 'tempat': None, 'sumber': 'V099 rentang THE FALL (V091-V137), tanggal tepat TIDAK TERUKUR'},
    's54': {'tahun': None, 'fase': 'THE FALL', 'vo': 101, 'subjek': None, 'tempat': None, 'sumber': 'V101 rentang THE FALL (V091-V137), tanggal tepat TIDAK TERUKUR'},
    's55': {'tahun': None, 'fase': 'THE FALL', 'vo': 106, 'subjek': None, 'tempat': None, 'sumber': 'V106 rentang THE FALL (V091-V137), tanggal tepat TIDAK TERUKUR'},
    's56': {'tahun': None, 'fase': 'THE FALL', 'vo': 111, 'subjek': None, 'tempat': None, 'sumber': 'V111 rentang THE FALL (V091-V137), tanggal tepat TIDAK TERUKUR'},
    's57': {'tahun': None, 'fase': 'THE FALL', 'vo': 115, 'subjek': None, 'tempat': None, 'sumber': 'V115 rentang THE FALL (V091-V137), tanggal tepat TIDAK TERUKUR'},
    's58': {'tahun': None, 'fase': 'THE FALL', 'vo': 119, 'subjek': None, 'tempat': None, 'sumber': 'V119 rentang THE FALL (V091-V137), tanggal tepat TIDAK TERUKUR'},
    's69': {'tahun': None, 'fase': 'THE FALL', 'vo': 124, 'subjek': None, 'tempat': None, 'sumber': 'V124 rentang THE FALL (V091-V137), tanggal tepat TIDAK TERUKUR'},
    's70': {'tahun': None, 'fase': 'THE FALL', 'vo': 130, 'subjek': None, 'tempat': None, 'sumber': 'V130 rentang THE FALL (V091-V137), tanggal tepat TIDAK TERUKUR'},
    's71': {'tahun': None, 'fase': 'THE FALL', 'vo': 136, 'subjek': None, 'tempat': None, 'sumber': 'V136 rentang THE FALL (V091-V137), tanggal tepat TIDAK TERUKUR'},
    's72': {'tahun': None, 'fase': 'POST FALL', 'vo': 138, 'subjek': None, 'tempat': None, 'sumber': 'V138 rentang POST FALL (V138+), tanggal tepat TIDAK TERUKUR'},
    's73': {'tahun': None, 'fase': 'POST FALL', 'vo': 141, 'subjek': None, 'tempat': None, 'sumber': 'V141 rentang POST FALL (V138+), tanggal tepat TIDAK TERUKUR'},
    's85': {'tahun': None, 'fase': 'POST FALL', 'vo': 150, 'subjek': None, 'tempat': None, 'sumber': 'V150 rentang POST FALL (V138+), tanggal tepat TIDAK TERUKUR'},
    's86': {'tahun': None, 'fase': 'POST FALL', 'vo': 153, 'subjek': None, 'tempat': None, 'sumber': 'V153 rentang POST FALL (V138+), tanggal tepat TIDAK TERUKUR'},
    's87': {'tahun': None, 'fase': 'POST FALL', 'vo': 156, 'subjek': None, 'tempat': None, 'sumber': 'V156 rentang POST FALL (V138+), tanggal tepat TIDAK TERUKUR'},
    's90': {'tahun': None, 'fase': 'POST FALL', 'vo': 166, 'subjek': None, 'tempat': None, 'sumber': 'V166 rentang POST FALL (V138+), tanggal tepat TIDAK TERUKUR'},
    's91': {'tahun': None, 'fase': 'POST FALL', 'vo': 174, 'subjek': None, 'tempat': None, 'sumber': 'V174 rentang POST FALL (V138+), tanggal tepat TIDAK TERUKUR'},
    's92': {'tahun': None, 'fase': 'POST FALL', 'vo': 177, 'subjek': None, 'tempat': None, 'sumber': 'V177 rentang POST FALL (V138+), tanggal tepat TIDAK TERUKUR'},
}


def sha256_berkas(path):
    import hashlib
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for blk in iter(lambda: f.read(1 << 20), b''):
            h.update(blk)
    return h.hexdigest()


# ------------------------------------------------------------------ piksel
def luminansi(a):
    a = a.astype(np.float64) / 255.0
    lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    return 0.2126 * lin[..., 0] + 0.7152 * lin[..., 1] + 0.0722 * lin[..., 2]


def rasio_kontras(l1, l2):
    return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)


def mask_glif(sub):
    """Piksel glif krem (teks) di sub-array RGB float/int: R>120, G>110, B>95, R-B<50.
    Ambang dikalibrasi pada frame statis (selisih <=0,2 vs ukur semalam)."""
    return ((sub[..., 0] > 120) & (sub[..., 1] > 110) & (sub[..., 2] > 95)
            & ((sub[..., 0] - sub[..., 2]) < 50))


def kontras_roi(frame, roi):
    """(kontras, n_glif, ink_L, bg_L) teks di roi (x0,y0,x1,y1) atau None bila
    glif <20 px. ink = rerata luminansi piksel glif; bg = median luminansi
    piksel non-glif di ROI yang sama."""
    x0, y0, x1, y1 = [int(v) for v in roi]
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(frame.shape[1], x1), min(frame.shape[0], y1)
    if x1 <= x0 or y1 <= y0:
        return None
    sub = frame[y0:y1, x0:x1]
    L = luminansi(sub)
    g = mask_glif(sub)
    if g.sum() < 20:
        return None
    ink = float(L[g].mean())
    bg = float(np.median(L[~g]))
    return rasio_kontras(ink, bg), int(g.sum()), ink, bg


def tinggi_label(frame, roi=(1000, 668, 1262, 700)):
    """Tinggi teks label kolektif (px) di ROI kanan-bawah: rentang-y piksel
    glif yang termasuk komponen >=4 px. Satu baris teks, jadi rentang-y =
    tinggi huruf (kapital + descender 'g'). Metode komponen-tertinggi
    (cek_label_ai) TIDAK dipakai di sini: kompresi mp4 memecah glif tipis
    22 px sehingga komponen tertinggi terukur 8-11 px padahal teksnya
    16 px di statis (kalibrasi 2026-12-12: statis Prolog 16 px -> mp4 8 px
    dengan metode lama; rentang-y stabil di keduanya)."""
    from scipy.ndimage import find_objects, label
    x0, y0, x1, y1 = roi
    sub = frame[y0:y1, x0:x1]
    mk = mask_glif(sub)
    if not mk.any():
        return 0, 0
    lab, n = label(mk, structure=np.ones((3, 3), bool))
    sl = [s for s in find_objects(lab) if s is not None]
    sl = [s for s in sl if (s[0].stop - s[0].start) * (s[1].stop - s[1].start) >= 4]
    if not sl:
        return 0, int(mk.sum())
    atas = min(s[0].start for s in sl)
    bawah = max(s[0].stop for s in sl)
    return bawah - atas, int(mk.sum())


def sentroid_terang(frame, roi, persen=98):
    """Sentroid piksel di atas persentil `persen` luminansi di roi, atau None."""
    x0, y0, x1, y1 = [int(v) for v in roi]
    sub = frame[max(0, y0):y1, max(0, x0):x1]
    if sub.size == 0:
        return None
    L = luminansi(sub)
    amb = np.percentile(L, persen)
    ys, xs = np.nonzero(L >= amb)
    if len(xs) < 20:
        return None
    return (float(xs.mean()) + x0, float(ys.mean()) + y0, len(xs))


def piksel_asing(frame, kecualikan=()):
    """Jumlah piksel 'asing' (terang krem, R>150) di luar ROI yang dikecualikan
    (blok teks tengah + label). Latar kolase sepia 35% maksimal ~R120, jadi
    piksel seterang ini di luar teks = peta/rel/band yang bocor."""
    from scipy.ndimage import binary_dilation  # noqa: F401  (impor seragam)
    asing = ((frame[..., 0] > 150) & (frame[..., 1] > 130) & (frame[..., 2] > 100))
    for (x0, y0, x1, y1) in kecualikan:
        x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
        asing[max(0, y0):y1, max(0, x0):x1] = False
    return int(asing.sum())


# ------------------------------------------------------------------ ffmpeg
def ffprobe_info(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries',
                        'format=duration:stream=codec_type,width,height,r_frame_rate,nb_frames',
                        '-of', 'json', path], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f'ffprobe gagal untuk {path}: {r.stderr.strip()[:300]}')
    d = json.loads(r.stdout)
    fmt = d.get('format', {})
    video = next((s for s in d.get('streams', []) if s.get('codec_type') == 'video'), {})
    audio = [s for s in d.get('streams', []) if s.get('codec_type') == 'audio']
    subtitle = [s for s in d.get('streams', []) if s.get('codec_type') == 'subtitle']
    fps = None
    if video.get('r_frame_rate'):
        a, _, b = video['r_frame_rate'].partition('/')
        fps = float(a) / float(b or 1)
    nfr = video.get('nb_frames')
    return dict(durasi=float(fmt.get('duration') or 0), fps=fps,
                n_frame=int(nfr) if nfr not in (None, 'N/A') else None,
                ukuran=(video.get('width'), video.get('height')),
                ada_audio=bool(audio), ada_subtitle=bool(subtitle))


def ekstrak_frame(video, t, keluar):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', video,
                        '-frames:v', '1', keluar], capture_output=True, text=True)
    if r.returncode != 0 or not os.path.exists(keluar):
        raise RuntimeError(f'ekstrak frame t={t} gagal: {r.stderr.strip()[:300]}')
    return np.asarray(Image.open(keluar).convert('RGB'))


def ukur_audio_puncak(berkas, t0, t1):
    """Puncak dBFS audio di jendela [t0,t1] (ffmpeg volumedetect) atau None."""
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t0:.3f}', '-to', f'{t1:.3f}',
                        '-i', berkas, '-af', 'volumedetect', '-f', 'null', '-'],
                       capture_output=True, text=True)
    m = re.search(r'max_volume:\s*(-?[\d.]+)\s*dB', r.stderr)
    return float(m.group(1)) if m else None


def parse_srt(path):
    """[(mulai_s, selesai_s, teks)] dari berkas SRT."""
    out = []
    teks = open(path, encoding='utf-8', errors='ignore').read()
    for blok in re.split(r'\n\s*\n', teks.strip()):
        m = re.search(r'(\d+):(\d+):([\d,]+)\s*-->\s*(\d+):(\d+):([\d,]+)', blok)
        if not m:
            continue
        h1, mi1, s1, h2, mi2, s2 = (int(m.group(1)), int(m.group(2)),
                                   float(m.group(3).replace(',', '.')),
                                   int(m.group(4)), int(m.group(5)),
                                   float(m.group(6).replace(',', '.')))
        out.append((h1 * 3600 + mi1 * 60 + s1, h2 * 3600 + mi2 * 60 + s2,
                    blok[m.end():].strip()))
    return out


def tmpdir_kerja(diminta=None):
    """/tmp penuh (512 MB, dipakai pekerja S-3 paralel lain) — pakai
    ~/workspace/s3t0-uji/ sebagai scratch bila /tmp tersisa <100 MB."""
    if diminta:
        os.makedirs(diminta, exist_ok=True)
        return diminta
    try:
        if shutil.disk_usage('/tmp').free > 100 * 1024 * 1024:
            return tempfile.mkdtemp(prefix='cek-tirai-')
    except OSError:
        pass
    d = os.path.expanduser('~/workspace/s3t0-uji/frames')
    os.makedirs(d, exist_ok=True)
    return tempfile.mkdtemp(prefix='cek-tirai-', dir=d)


# ------------------------------------------------------------------ manifest
class Tirai:
    """Manifest tirai yang dinormalisasi (skema v5 + skema v6/3-fase)."""

    def __init__(self, path):
        self.path = os.path.abspath(path)
        self.raw = json.load(open(self.path, encoding='utf-8'))
        d = self.raw
        self.nama = (d.get('tirai') or '').upper()
        self.versi = str(d.get('versi', '?'))
        self.durasi_s = float(d.get('durasi_s', 0) or 0)
        self.fps = int(d.get('fps', FPS) or FPS)
        self.ukuran = tuple(d.get('ukuran') or (W, H))
        j = d.get('judul') or {}
        if isinstance(j.get('baris'), list):
            self.judul_baris = [str(b) for b in j['baris']]
            self.tahun = str(j.get('tahun', ''))
        else:                                   # skema v5: baris1/baris2
            baris = []
            for k in ('baris1', 'baris2'):
                v = str(j.get(k, ''))
                # "THE FALL 108 px krem ..." -> "THE FALL"; "1204 38 px ..." -> "1204"
                v = re.sub(r'\s*\d+\s*px\b.*$', '', v).strip()
                if v:
                    baris.append(v)
            # baris2 v5 adalah tahun, bukan baris judul kedua
            m_tahun = re.fullmatch(r'(1198[–\-]1204|1204|1205[–\-]1210|1198[–\-]1210|12 APRIL 1204)',
                                   baris[-1]) if baris else None
            if m_tahun and len(baris) > 1:
                self.tahun = baris.pop()
            else:
                self.tahun = ''
                m = re.search(r'\b(1198[–\-]1204|1204|1205[–\-]1210|1198[–\-]1210|12 APRIL 1204)\b',
                              str(j.get('baris2', '')))
                if m:
                    self.tahun = m.group(1)
            self.judul_baris = baris
        q = d.get('quote') or {}
        latin = q.get('latin') or q.get('teks') or []
        self.quote_latin = [str(x) for x in (latin if isinstance(latin, list) else [latin])]
        terj = q.get('terjemahan') or []
        self.quote_terj = [str(x) for x in (terj if isinstance(terj, list) else [terj])]
        self.quote_atribusi = str(q.get('atribusi') or q.get('sumber') or '')
        self.quote_masuk_s = q.get('masuk_s')
        self.quote_masuk_dur = q.get('masuk_dur')
        self.quote_terlihat_s = q.get('terlihat_penuh_s')
        self.label_teks = str(d.get('label_kolektif') or 'AI generated images')
        self.label_opasitas = d.get('label_opasitas')
        self.belakang = [{'id': b.get('id'), 'file': b.get('file'),
                          'xywh': b.get('xywh')} for b in (d.get('belakang') or [])]
        self.ukuran_terukur = d.get('ukuran_terukur') or {}
        self.penempatan_plan = d.get('penempatan_plan') or ''
        # posisi: manifest (xywh) > grid 5x4 > penempatan Prolog builder
        if len(self.belakang) == 20:
            for i, b in enumerate(self.belakang):
                if not b['xywh']:
                    b['xywh'] = [(i % 5) * 256, (i // 5) * 180, 256, 180]
        elif self.nama == 'PROLOG' and len(self.belakang) == 11:
            pos = {sid: [x, y, w, h] for sid, x, y, w, h in PROLOG_PLACEMENTS}
            for b in self.belakang:
                b['xywh'] = b['xywh'] or pos.get(b['id'])
        for b in self.belakang:
            if b['xywh'] is None:
                b['xywh'] = None  # posisi TIDAK TERUKUR (manifest belum memuat xywh)

    def kotak_teks(self):
        """(roi_judul, roi_quote, roi_blok) dari ukuran_terukur, atau default tengah."""
        u = self.ukuran_terukur
        if not u or 'blok_atas_px' not in u:
            return (300, 180, 980, 330), (440, 330, 840, 540), (300, 180, 980, 540)
        top = float(u['blok_atas_px'])
        cy_j = u.get('cy_judul') or u.get('cy_nama') or 300
        cy_j = float(cy_j)
        cy_q = float(u.get('cy_quote', 450))
        lebar_j = float(u.get('judul_lebar_px', 450))
        if u.get('judul_tinta_h_px') is not None and u.get('tahun_tinta_h_px') is not None:
            h_judul = float(u['judul_tinta_h_px']) + 16 + float(u['tahun_tinta_h_px'])
        else:
            h_judul = 2 * (cy_j - top)
        total = float(u.get('blok_total_h_px', 300))
        h_quote = total - h_judul - 32
        roi_j = (640 - lebar_j / 2 - 10, top - 5, 640 + lebar_j / 2 + 10, top + h_judul + 10)
        roi_q = (640 - 350, cy_q - h_quote / 2 - 5, 640 + 350, cy_q + h_quote / 2 + 5)
        roi_b = (640 - max(lebar_j, 700) / 2 - 10, top - 5,
                 640 + max(lebar_j, 700) / 2 + 10, top + total + 10)
        return roi_j, roi_q, roi_b


def fase_dari_tahun(y):
    if y is None:
        return None
    if y < BATAS_PRE_THE:
        return 'PRE FALL'
    if y < BATAS_THE_POST:
        return 'THE FALL'
    return 'POST FALL'


def tumpang(a, b):
    """Fraksi tumpang tindih dua kotak xywh terhadap ubin terkecil."""
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    iw = max(0, min(ax + aw, bx + bw) - max(ax, bx))
    ih = max(0, min(ay + ah, by + bh) - max(ay, by))
    if iw <= 0 or ih <= 0:
        return 0.0
    return (iw * ih) / min(aw * ah, bw * bh)


def bersebelahan(a, b):
    """Dua ubin berbagi sisi ATAU sudut (kotak bersentuhan / tumpang)."""
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    return (max(ax, bx) <= min(ax + aw, bx + bw) + 1
            and max(ay, by) <= min(ay + ah, by + bh) + 1)


# ------------------------------------------------------------------ hasil
class Hasil:
    def __init__(self):
        self.pelanggaran = []   # (butir, kode, detail)
        self.peringatan = []
        self.tidak_terukur = []  # (butir, alasan)
        self.ukur = {}
        self.lolos_butir = set()  # butir yang sub-cek terukurnya LOLOS
        # (satu butir bisa LOLOS sekaligus mencatat sub-cek yang TIDAK
        # TERUKUR — status butir = LOLOS bila ada sub-cek terukur yang lolos,
        # bukan TIDAK TERUKUR hanya karena ada catatan tt; kalibrasi 2026-12-12:
        # butir 4 v6 tampil TIDAK TERUKUR padahal keluar G5.1 terukur LOLOS)

    def gagal(self, butir, kode, detail):
        self.pelanggaran.append((butir, kode, detail))

    def tandai_lolos(self, butir):
        """Tandai butir LOLOS pada sub-cek terukurnya (catatan tt lain tetap
        tercetak). Hanya dipanggil bila sub-cek terukur butir itu lolos.
        (Nama bukan `lolos`: kelas ini sudah punya properti `lolos`.)"""
        if not any(p[0] == butir for p in self.pelanggaran):
            self.lolos_butir.add(butir)

    def ingat(self, kode, detail):
        self.peringatan.append((kode, detail))

    def tt(self, butir, alasan):
        self.tidak_terukur.append((butir, alasan))

    @property
    def lolos(self):
        return not self.pelanggaran

    def status(self):
        if self.pelanggaran:
            return 'GAGAL'
        if self.tidak_terukur:
            return 'LOLOS-DENGAN-TIDAK-TERUKUR'
        return 'LOLOS'


# ------------------------------------------------------------------ butir 1-3
def cek_butir1(tirai, penempatan, plan_tirai, hasil):
    """Jumlah + posisi. penempatan: dict fase -> {sebelum_baris, beat_pertama,
    tanggal_sebelum, tanggal_sesudah, fase_sebelum, sumber} (boleh None).
    plan_tirai: [shot buka_fase di plan] (mode plan) atau None."""
    if plan_tirai is not None:
        n = len(plan_tirai)
        if n > 4:
            hasil.gagal(1, 'jumlah', f'{n} tirai di plan > 4')
        per_fase = {}
        for s in plan_tirai:
            per_fase[s.get('fase', '?')] = per_fase.get(s.get('fase', '?'), 0) + 1
        for f, k in sorted(per_fase.items()):
            if k > 1:
                hasil.gagal(1, 'satu-per-fase', f'fase {f}: {k} tirai di plan')
        hasil.ukur['tirai_di_plan'] = n
        # batas: event shot terakhir sebelum / pertama sesudah tiap tirai
        for s in plan_tirai:
            hasil.tt(1, f"posisi {s.get('id')}: tanggal baris sebelum/sesudah "
                        "tirai di plan belum dipetakan ke VO (plan S1-S3 belum "
                        "memuat shot buka_fase; cek manual saat integrasi)")
        return
    if penempatan is None:
        # coba baca dari manifest (v6: penempatan_plan "sebelum V091 ...")
        m = re.search(r'sebelum\s+(V\d+)', tirai.penempatan_plan or '')
        if m and tirai.nama in ('THE FALL',):
            penempatan = {'sebelum_baris': m.group(1), 'beat_pertama': m.group(1),
                          'tanggal_sebelum': 1204.16, 'tanggal_sesudah': 1204.27,
                          'fase_sebelum': 'PRE FALL',
                          'sumber': 'manifest penempatan_plan + naskah v3.4.3 '
                                    '(V082 Mar 1204; V091 9 Apr 1204)'}
        else:
            hasil.tt(1, 'tanpa --penempatan dan tanpa penempatan_plan di manifest: '
                        'jumlah (1 tirai ini) LOLOS, posisi TIDAK TERUKUR')
            hasil.ukur['tirai_di_klip'] = 1
            return
    if not isinstance(penempatan, dict):
        hasil.tt(1, 'penempatan tidak terbaca')
        return
    hasil.ukur['penempatan'] = {k: penempatan.get(k) for k in
                                ('sebelum_baris', 'beat_pertama', 'fase_sebelum')}
    fase = tirai.nama
    # THE FALL tepat sebelum V091 (keputusan Skipper 2026-12-12 butir 10)
    if fase == 'THE FALL' and penempatan.get('sebelum_baris') != 'V091':
        hasil.gagal(1, 'the-fall-bukan-v091',
                    f"THE FALL ditempatkan sebelum {penempatan.get('sebelum_baris')}, "
                    "bukan V091 (keputusan Skipper butir 10)")
    # batas fase dari tanggal baris sebelum/sesudah
    ts, td = penempatan.get('tanggal_sebelum'), penempatan.get('tanggal_sesudah')
    fs = penempatan.get('fase_sebelum')
    if fase == 'PROLOG':
        # awal episode: tidak ada 'fase lama' bertanggal — yang dicek:
        # tirai di awal (sebelum V001) dan baris sesudahnya kilas-maju 1204.
        if penempatan.get('sebelum_baris') not in ('V001', None):
            hasil.gagal(1, 'prolog-posisi',
                        f"tirai Prolog sebelum {penempatan.get('sebelum_baris')}, "
                        "bukan di awal episode (V001)")
        if td is not None and not (1204.0 <= td < 1205.0):
            hasil.gagal(1, 'prolog-tanggal',
                        f'baris pertama sesudah tirai Prolog bertanggal {td}, '
                        'bukan kilas-maju 12 Apr 1204')
    elif fase == 'PRE FALL':
        # pengecualian tercatat: batas Prolog->PRE FALL adalah kilas-maju
        # (V001-V012 bertanggal 12 Apr 1204) — yang dicek: sebelum_baris
        # V013/V014 dan baris sesudahnya PRE FALL.
        if penempatan.get('sebelum_baris') not in ('V013', 'V014'):
            hasil.gagal(1, 'pre-fall-posisi',
                        f"PRE FALL sebelum {penempatan.get('sebelum_baris')}; "
                        "tercatat V013, saran Opus V014")
        if td is not None and fase_dari_tahun(td) != 'PRE FALL':
            hasil.gagal(1, 'pre-fall-batas',
                        f"baris pertama sesudah tirai bertanggal {td} "
                        f"= {fase_dari_tahun(td)}, bukan PRE FALL")
    elif ts is not None and td is not None:
        harap_sebelum = fs or fase_dari_tahun(ts)
        harap_sesudah = fase
        if fase_dari_tahun(ts) != harap_sebelum and fs is None:
            hasil.gagal(1, 'batas-sebelum',
                        f"baris terakhir sebelum tirai bertanggal {ts} "
                        f"= {fase_dari_tahun(ts)}, bukan fase lama {harap_sebelum}")
        if fase_dari_tahun(ts) != harap_sebelum:
            hasil.gagal(1, 'batas-sebelum',
                        f"baris terakhir sebelum tirai ({penempatan.get('sebelum_baris')}) "
                        f"bertanggal {ts} = {fase_dari_tahun(ts)}, bukan {harap_sebelum}")
        if fase_dari_tahun(td) != harap_sesudah:
            hasil.gagal(1, 'batas-sesudah',
                        f"baris pertama sesudah tirai ({penempatan.get('baris_sesudah') or penempatan.get('beat_pertama')}) "
                        f"bertanggal {td} = {fase_dari_tahun(td)}, bukan {harap_sesudah}")
    else:
        hasil.tt(1, 'tanggal_sebelum/sesudah tidak ada di penempatan — batas fase TIDAK TERUKUR')
    if penempatan is not None and not any(p[0] == 1 for p in hasil.pelanggaran):
        hasil.tandai_lolos(1)


def cek_butir2(tirai, hasil, kepala_rel=None):
    """Cocok-rel: judul + tahun vs kosakata rel terkunci (mode klip);
    mode plan: kepala_rel = (judul, tahun) frame pertama sesudah tirai."""
    if tirai.nama == 'PROLOG':
        if tirai.judul_baris != JUDUL_PROLOG:
            hasil.gagal(2, 'judul-prolog',
                        f"judul Prolog {tirai.judul_baris} != {JUDUL_PROLOG}")
        if tirai.tahun != TAHUN_PROLOG:
            hasil.gagal(2, 'tahun-prolog',
                        f"tahun Prolog {tirai.tahun!r} != rentang episode terkunci "
                        f"{TAHUN_PROLOG!r} (keputusan Skipper 2026-12-12 butir 3)")
    elif tirai.nama in KOSAKATA_REL:
        if tirai.tahun != KOSAKATA_REL[tirai.nama]:
            hasil.gagal(2, 'tahun-rel',
                        f"tahun {tirai.nama} {tirai.tahun!r} != kosakata rel "
                        f"{KOSAKATA_REL[tirai.nama]!r}")
        if tirai.judul_baris != [tirai.nama]:
            hasil.gagal(2, 'judul-rel',
                        f"judul {tirai.judul_baris} != [{tirai.nama}]")
    else:
        hasil.gagal(2, 'fase-tak-dikenal', f"nama tirai {tirai.nama!r} bukan fase dikenal")
    if not any(p[0] == 2 for p in hasil.pelanggaran):
        hasil.tandai_lolos(2)
    if kepala_rel is None:
        hasil.tt(2, 'kepala rel frame pertama sesudah tirai + tidak-mundur-20-dtk '
                    'hanya bisa diukur mode plan (butuh builder/RAIL_STATE)')
    else:
        harap = (tirai.nama if tirai.nama != 'PROLOG' else 'PROLOG', tirai.tahun)
        if tuple(kepala_rel) != harap:
            hasil.gagal(2, 'kepala-rel',
                        f'kepala rel sesudah tirai {kepala_rel} != {harap}')


def cek_butir3(tirai, video_info, hasil, t_awal=0.0, srt=None, vo=None):
    """Tanpa VO/cue di jendela tirai [t_awal, t_awal+durasi]."""
    t0, t1 = t_awal, t_awal + tirai.durasi_s
    if video_info.get('ada_subtitle'):
        hasil.gagal(3, 'stream-subtitle', 'mp4 tirai memuat stream subtitle')
    if srt:
        cues = parse_srt(srt)
        tabrakan = [c for c in cues if c[0] < t1 and c[1] > t0]
        if tabrakan:
            hasil.gagal(3, 'cue-srt',
                        f"{len(tabrakan)} cue SRT tumpang tindih jendela tirai "
                        f"[{t0:.3f},{t1:.3f}]: pertama {tabrakan[0][0]:.3f}-{tabrakan[0][1]:.3f}")
        else:
            hasil.ukur['cue_srt_tumpang'] = 0
    if vo:
        puncak = ukur_audio_puncak(vo, t0, t1)
        hasil.ukur['puncak_stem_vo_dbfs'] = puncak
        if puncak is None:
            hasil.tt(3, 'puncak stem VO tidak terukur (volumedetect gagal)')
        elif puncak > -60:
            hasil.gagal(3, 'vo-di-jendela',
                        f'puncak stem VO di jendela tirai {puncak:.1f} dBFS > -60 dBFS')
    else:
        hasil.tt(3, 'puncak stem VO TIDAK TERUKUR di mode klip (butuh --vo stem VO; '
                    'VO tidak dapat dibedakan dari musik di mp4 tirai)')


# ------------------------------------------------------------------ butir 4-7
def cek_butir4(tirai, video, tmpdir, hasil, rel_tampak=None):
    """Cakupan + keluar, dari frame klip."""
    roi_j, roi_q, roi_b = tirai.kotak_teks()
    label_roi = (1000, 668, 1262, 700)
    # tahan: 0,3-3,2 dtk — 0 piksel peta/rel/band di luar teks
    for t in (0.3, 1.0, 2.0, 3.1):
        if t >= tirai.durasi_s:
            continue
        fr = ekstrak_frame(video, t, os.path.join(tmpdir, f'c4_{int(t*10)}.png'))
        n = piksel_asing(fr, kecualikan=[roi_b, label_roi])
        hasil.ukur[f'piksel_asing_t{t}'] = n
        if n > 0:
            hasil.gagal(4, 'cakupan',
                        f't={t}: {n} piksel terang di luar blok teks/label — '
                        'peta/rel/band bocor (latar kolase sepia maksimal ~R120)')
    # keluar: ukur di t_tahan = dur-0,8 (tahan penuh) vs t_keluar = dur-0,5
    # (tengah keluar, alpha ~0,57). Metode: mask glif krem (bukan sentroid
    # persentil — persentil mengambil ubin mosaik terang bila teks memudar).
    # (a) nama fase terbang: sentroid glif di pita judul (y<340) harus
    #     bergerak ke kanan-atas (dx>100, dy<-50) antara kedua waktu.
    # (b) G5.1: quote memudar di tempat — jumlah glif di pita quote
    #     (y 340-600) pada t_keluar harus >=20% jumlah di t_tahan (ambang
    #     rendah: glif tipis memudar di bawah ambang mask saat alpha ~0,57)
    #     DAN sentroidnya bergeser <=30 px; bila quote ikut terbang, pita
    #     quote kosong (glif pindah ke pita judul). Prolog: judul juga
    #     di tempat (sentroid pita judul <=10 px).
    dur = tirai.durasi_s
    if dur >= 2.5:
        t_tahan, t_keluar = dur - 0.8, dur - 0.5
        f1 = ekstrak_frame(video, t_tahan, os.path.join(tmpdir, 'c4_k32.png'))
        f2 = ekstrak_frame(video, t_keluar, os.path.join(tmpdir, 'c4_k35.png'))

        def glif_pita(fr, y0, y1):
            sub = fr[y0:y1, :, :]
            mk = mask_glif(sub)
            ys, xs = np.nonzero(mk)
            if len(xs) < 20:
                return 0, None
            return int(len(xs)), (float(xs.mean()), float(ys.mean()) + y0)

        nj1, cj1 = glif_pita(f1, 0, 340)
        nj2, cj2 = glif_pita(f2, 0, 340)
        nq1, cq1 = glif_pita(f1, 340, 600)
        nq2, cq2 = glif_pita(f2, 340, 600)
        hasil.ukur['glif_pita_judul'] = (nj1, nj2)
        hasil.ukur['glif_pita_quote'] = (nq1, nq2)
        if cj1 and cj2:
            dx, dy = cj2[0] - cj1[0], cj2[1] - cj1[1]
            hasil.ukur['judul_keluar_dx_dy'] = (round(dx, 1), round(dy, 1))
            if tirai.nama == 'PROLOG':
                if abs(dx) > 10 or abs(dy) > 10:
                    hasil.gagal(4, 'keluar-prolog',
                                f'judul Prolog bergeser ({dx:.1f},{dy:.1f}) px saat keluar -- '
                                'Prolog harus memudar di tempat (Opus H3)')
            elif not (dx > 100 and dy < -50):
                hasil.gagal(4, 'keluar-nama-tidak-terbang',
                            f'judul {tirai.nama} hanya bergeser ({dx:.1f},{dy:.1f}) px '
                            'antara tahan dan tengah-keluar -- nama fase harus terbang '
                            'ke kepala rel (1200,30)')
        if tirai.nama != 'PROLOG' and nq1 > 0:
            # ambang jumlah 20%: glif tipis memudar di bawah ambang mask
            # saat alpha keluar ~0,57 (v6: 48% tersisa padahal quote diam) --
            # sentroid adalah sinyal utama; jumlah hanya bukti quote pergi
            # (v5: 0 px tersisa karena quote ikut terbang).
            if nq2 < 0.2 * nq1:
                hasil.gagal(4, 'keluar-quote-terbang',
                            f'glif di pita quote tinggal {nq2}px dari {nq1}px saat keluar -- '
                            'G5.1: quote memudar di tempat, hanya nama fase yang terbang')
            elif cq1 and cq2:
                dx, dy = cq2[0] - cq1[0], cq2[1] - cq1[1]
                hasil.ukur['quote_keluar_dx_dy'] = (round(dx, 1), round(dy, 1))
                if abs(dx) > 30 or abs(dy) > 30:
                    hasil.gagal(4, 'keluar-quote-terbang',
                                f'quote bergeser ({dx:.1f},{dy:.1f}) px saat keluar -- '
                                'G5.1: quote memudar di tempat')
    if dur >= 2.5 and not any(p[0] == 4 for p in hasil.pelanggaran):
        hasil.tandai_lolos(4)
    if rel_tampak is None:
        hasil.tt(4, 'rel tampak sebelum nama fase tiba hanya bisa diukur mode plan '
                    '(butuh frame render terpadu sesudah tirai)')


def cek_butir5(tirai, registri, hasil, tirai_lain=()):
    """Ubin: fase, ganda antar-tirai, subjek+tempat, beat pertama, 30 dtk."""
    fase = tirai.nama
    # 5a: semua ubin dari fasenya (Prolog: still V001-V012)
    for b in tirai.belakang:
        r = registri.get(b['id'])
        if r is None:
            hasil.tt(5, f"ubin {b['id']}: tidak ada di registri — fase TIDAK TERUKUR")
            continue
        if r.get('dikecualikan'):
            hasil.gagal(5, 'ubin-dikecualikan',
                        f"ubin {b['id']} DIKECUALIKAN ({r.get('sumber')}) tapi ada di tirai")
            continue
        if fase == 'PROLOG':
            vo = r.get('vo')
            if vo is None or not (1 <= vo <= 12):
                hasil.gagal(5, 'ubin-bukan-prolog',
                            f"ubin {b['id']} (V{vo}) bukan still prolog V001-V012")
        elif r.get('fase') != fase:
            hasil.gagal(5, 'ubin-fase-salah',
                        f"ubin {b['id']} (V{r.get('vo')}) bertanggal {r.get('tahun')} "
                        f"= {r.get('fase')}, bukan {fase} ({r.get('sumber')})")
    # 5b: ubin ganda hanya Prolog + fase sesuai tanggal, tidak di posisi sama
    for lain in tirai_lain:
        if lain.nama == fase:
            continue
        pasangan_prolog = {fase, lain.nama} == {'PROLOG', fase} or 'PROLOG' in (fase, lain.nama)
        for b in tirai.belakang:
            for c in lain.belakang:
                if b['id'] != c['id'] or not b['xywh'] or not c['xywh']:
                    continue
                ov = tumpang(b['xywh'], c['xywh'])
                hasil.ukur[f'ganda_{b["id"]}_{lain.nama}'] = round(ov, 2)
                if not pasangan_prolog:
                    hasil.gagal(5, 'ubin-ganda-antar-fase',
                                f"ubin {b['id']} ada di {fase} DAN {lain.nama} "
                                "(ganda hanya Prolog + fase)")
                elif ov > 0.5:
                    hasil.gagal(5, 'ubin-ganda-posisi-sama',
                                f"ubin {b['id']} di {fase} dan {lain.nama} tumpang "
                                f"{ov:.0%} (>50% ubin terkecil) — posisi grid harus berbeda")
    # 5c: subjek + tempat sama tidak berbagi sisi/sudut
    for i, b in enumerate(tirai.belakang):
        rb = registri.get(b['id']) or {}
        if not (rb.get('subjek') and rb.get('tempat')) or not b['xywh']:
            continue
        for c in tirai.belakang[i + 1:]:
            rc = registri.get(c['id']) or {}
            if (rc.get('subjek') == rb['subjek'] and rc.get('tempat') == rb['tempat']
                    and c['xywh'] and bersebelahan(b['xywh'], c['xywh'])):
                hasil.gagal(5, 'subjek-sama-bersebelahan',
                            f"{b['id']} dan {c['id']} sama-sama {rb['subjek']} di "
                            f"{rb['tempat']} dan bersebelahan (aturan F Opus) — "
                            "pindah ke kuadran berbeda")
    # 5d: beat pertama tidak di kiri atas dan tidak termasuk 5 ubin paling terang
    beat = BEAT_PERTAMA.get(fase)
    if beat:
        idx = next((i for i, b in enumerate(tirai.belakang) if b['id'] == beat), None)
        if idx is None:
            hasil.tt(5, f'beat pertama {beat} tidak ada di ubin tirai {fase}')
        else:
            b = tirai.belakang[idx]
            hasil.ukur['beat_pertama_idx'] = idx
            if idx == 0 or (b['xywh'] and b['xywh'][0] == 0 and b['xywh'][1] == 0):
                hasil.gagal(5, 'beat-pertama-kiri-atas',
                            f'beat pertama {beat} (V{registri.get(beat, {}).get("vo")}) '
                            f'di ubin indeks {idx} = sudut kiri atas (aturan G4)')
            # 5 ubin paling terang (mean luminansi still asli)
            terang = []
            for bb in tirai.belakang:
                p = os.path.join(os.path.expanduser('~/workspace/produksi-1204'),
                                 bb['file']) if bb.get('file') else None
                if p and os.path.exists(p):
                    try:
                        im = np.asarray(Image.open(p).convert('RGB'))
                        terang.append((float(luminansi(im).mean()), bb['id']))
                    except OSError:
                        pass
            terang.sort(reverse=True)
            hasil.ukur['ubin_paling_terang_5'] = [t[1] for t in terang[:5]]
            hasil.ukur['kecerahan_top6'] = [(t[1], round(t[0], 4)) for t in terang[:6]]
            if [t[1] for t in terang[:5]] and beat in [t[1] for t in terang[:5]]:
                peringkat = [t[1] for t in terang].index(beat) + 1
                margin = ''
                if len(terang) > 5:
                    # selisih rerata luminansi peringkat-5 vs peringkat-6
                    margin = (f'; marjin vs peringkat 6: '
                              f'{terang[4][0] - terang[5][0]:.4f} '
                              f'(<0,005 = marjinal, putuskan mata)')
                hasil.ingat('beat-pertama-paling-terang',
                            f'beat pertama {beat} peringkat {peringkat} dari 5 ubin '
                            f'paling terang {[t[1] for t in terang[:5]]} (aturan G4) — '
                            f'DITERIMA sebagai peringatan (Opus Tahap 0 butir 2: '
                            f'kecerahan s44/s01/s72 diterima){margin}')
    if (any(registri.get(b['id']) is not None for b in tirai.belakang)
            and not any(p[0] == 5 for p in hasil.pelanggaran)):
        hasil.tandai_lolos(5)
    hasil.tt(5, 'aturan 30 dtk TIDAK BERLAKU untuk lapis belakang '
                '(pengecualian Opus G4; format v4 kartu judul tanpa lapis depan)')


def cek_butir6(tirai, video, tmpdir, hasil):
    """Keterbacaan di t=1,0 / 2,0 / 3,1 + tinggi label + label selama ubin tampil."""
    roi_j, roi_q, roi_b = tirai.kotak_teks()
    label_roi = (1000, 668, 1262, 700)
    terburuk = {}
    for nama, roi in (('judul', roi_j), ('quote', roi_q), ('label', label_roi)):
        nilai = []
        for t in T_UKUR:
            if t >= tirai.durasi_s:
                continue
            fr = ekstrak_frame(video, t, os.path.join(tmpdir, f'c6_{nama}_{int(t*10)}.png'))
            uk = kontras_roi(fr, roi)
            nilai.append((t, uk[0] if uk else None))
        hasil.ukur[f'kontras_{nama}'] = [(t, round(v, 2) if v else None) for t, v in nilai]
        ukur_valid = [v for _, v in nilai if v is not None]
        if not ukur_valid:
            hasil.tt(6, f'kontras {nama} TIDAK TERUKUR (tidak ada glif terdeteksi '
                        f'di t={T_UKUR})')
            continue
        terburuk[nama] = min(ukur_valid)
        ambang = KONTRAS_LABEL_MIN_TIRAI if nama == 'label' else KONTRAS_MIN
        if terburuk[nama] < ambang:
            hasil.gagal(6, f'kontras-{nama}',
                        f'kontras {nama} terburuk {terburuk[nama]:.2f}:1 < {ambang}:1 '
                        f'(t={nilai}; ambang Opus G3'
                        + ('; pengecualian tirai batas bawah 4,0:1, Opus Tahap 0 '
                           'butir 2' if nama == 'label' else '') + ')')
        elif nama == 'label' and terburuk[nama] < KONTRAS_MIN:
            hasil.ingat('kontras-label-pengecualian-tirai',
                        f'kontras label terburuk {terburuk[nama]:.2f}:1 di bawah '
                        f'ambang umum {KONTRAS_MIN}:1 tetapi di atas batas bawah '
                        f'pengecualian tirai {KONTRAS_LABEL_MIN_TIRAI}:1 — DITERIMA '
                        '(Opus Tahap 0 butir 2, label tetap 50%)')
    # tinggi huruf label di t=2,0
    fr2 = ekstrak_frame(video, 2.0, os.path.join(tmpdir, 'c6_label_tinggi.png'))
    tinggi, n = tinggi_label(fr2, label_roi)
    hasil.ukur['label_tinggi_px'] = tinggi
    if tinggi < LABEL_TINGGI_MIN:
        hasil.gagal(6, 'label-terlalu-kecil',
                    f'tinggi huruf label {tinggi}px < {LABEL_TINGGI_MIN}px di t=2,0')
    # label tampil selama ubin tampil: pindai onset label tiap 0,1 dtk.
    # Detektor piksel (mask redup R>100, >=30 px) tertinggal ~0,2 dtk dari
    # awal fade builder (ramp alpha 0,3 dtk x opasitas 50%): v5 terdeteksi
    # 1,2 dtk untuk masuk 1,0 dtk; v6 terdeteksi 0,6 dtk untuk masuk 0,4 dtk
    # (kalibrasi 2026-12-12). Onset dilaporkan = deteksi - 0,2 dtk.
    onset = None
    for i in range(0, 16):
        t = i / 10.0
        fr = ekstrak_frame(video, t, os.path.join(tmpdir, f'c6_onset_{i}.png'))
        sub = fr[668:700, 1000:1262]
        n_redup = int(((sub[..., 0] > 100) & (sub[..., 1] > 95) & (sub[..., 2] > 80)
                       & ((sub[..., 0] - sub[..., 2]) < 50)).sum())
        if n_redup >= 30:
            onset = round(max(0.0, t - 0.2), 1)
            break
    hasil.ukur['label_muncul_s'] = onset
    if onset is None:
        hasil.gagal(6, 'label-tidak-pernah-muncul',
                    'label kolektif tidak terdeteksi di 0,0-1,5 dtk')
    elif onset > LABEL_TAMPAK_DEADLINE:
        hasil.gagal(6, 'label-telat',
                    f'label baru muncul {onset:.1f} dtk, sedangkan ubin tampil '
                    f'sejak 0,0 (latar penuh {LABEL_TAMPAK_DEADLINE} dtk) — '
                    'label harus tampil selama ubin tampil')


def cek_butir7(tirai, video_info, hasil):
    """Durasi tepat 120 frame + lama quote utuh."""
    nfr = video_info.get('n_frame')
    if nfr is None and video_info.get('durasi') and video_info.get('fps'):
        nfr = int(round(video_info['durasi'] * video_info['fps']))
    hasil.ukur['n_frame'] = nfr
    hasil.ukur['durasi_s'] = video_info.get('durasi')
    if nfr != DURASI_FRAME:
        hasil.gagal(7, 'durasi',
                    f'durasi {nfr} frame ({video_info.get("durasi")} dtk) != '
                    f'{DURASI_FRAME} frame (4,0 dtk) untuk tirai {tirai.nama}')
    # lama quote utuh: hitung ulang dari manifest + cocokkan dengan catatan manifest
    if tirai.quote_masuk_s is not None and tirai.quote_masuk_dur is not None:
        hold = tirai.durasi_s - 0.8
        penuh = round(hold - (tirai.quote_masuk_s + tirai.quote_masuk_dur), 2)
        hasil.ukur['quote_terlihat_penuh_s'] = penuh
        if tirai.quote_terlihat_s is not None and abs(tirai.quote_terlihat_s - penuh) > 0.05:
            hasil.gagal(7, 'quote-terlihat-tidak-cocok',
                        f"manifest mencatat quote terlihat {tirai.quote_terlihat_s} dtk, "
                        f"hitung ulang {penuh} dtk")
        if penuh < QUOTE_UTUH_MIN:
            hasil.ingat('quote-pendek',
                        f'quote utuh terlihat {penuh} dtk < {QUOTE_UTUH_MIN} dtk '
                        '(PERINGATAN Opus G1: terjemahan 12 kata butuh ~3 dtk)')
    else:
        hasil.tt(7, 'quote masuk_s/masuk_dur tidak ada di manifest — lama quote '
                    'utuh TIDAK TERUKUR (v5 tidak mencatatnya)')


# ------------------------------------------------------------------ mode klip
def jalankan_klip(video, manifest_path, penempatan=None, manifest_lain=(),
                  registri=None, srt=None, vo=None, tmpdir=None, fmt_path=None):
    tirai = Tirai(manifest_path)
    info = ffprobe_info(video)
    if info['ukuran'] != (W, H):
        raise RuntimeError(f"ukuran klip {info['ukuran']} != (1280,720)")
    reg = dict(REGISTRI_BAWAAN)
    if registri:
        reg.update(json.load(open(registri, encoding='utf-8')))
    hasil = Hasil()
    hasil.ukur['tirai'] = tirai.nama
    hasil.ukur['versi'] = tirai.versi
    hasil.ukur['manifest'] = tirai.path
    hasil.ukur['klip'] = os.path.abspath(video)
    hasil.ukur['klip_sha256'] = sha256_berkas(video)
    hasil.ukur['manifest_sha256'] = sha256_berkas(tirai.path)
    if fmt_path:
        try:
            fmt = json.load(open(fmt_path, encoding='utf-8'))
            tf = (fmt.get('tirai_fase') or {})
            if tf.get('durasi_dtk', {}).get('prolog') != 4.0:
                hasil.ingat('format-prolog-belum-4dtk',
                            'format/v6.5.json masih memuat Prolog 3,0 dtk (Opus §0 butir 5)')
        except (OSError, ValueError) as e:
            hasil.tt(7, f'format tidak terbaca ({e})')
    tmp = tmpdir_kerja(tmpdir)
    cek_butir1(tirai, penempatan, None, hasil)
    cek_butir2(tirai, hasil)
    cek_butir3(tirai, info, hasil, srt=srt, vo=vo)
    cek_butir4(tirai, video, tmp, hasil)
    lain = [Tirai(p) for p in manifest_lain]
    cek_butir5(tirai, reg, hasil, lain)
    cek_butir6(tirai, video, tmp, hasil)
    cek_butir7(tirai, info, hasil)
    return tirai, hasil


def cetak_laporan(tirai, hasil):
    print(f'=== CEK_TIRAI_FASE ({tirai.nama} {tirai.versi}) ===')
    print(f"manifest       : {tirai.path}")
    print(f"durasi manifest: {tirai.durasi_s} dtk @ {tirai.fps} fps; "
          f"judul: {' / '.join(tirai.judul_baris)} {tirai.tahun}")
    print(f"quote          : masuk {tirai.quote_masuk_s} dtk +{tirai.quote_masuk_dur} dtk; "
          f"terlihat penuh {tirai.quote_terlihat_s} dtk (manifest)")
    print(f"ubin           : {len(tirai.belakang)} "
          f"({', '.join(b['id'] for b in tirai.belakang)})")
    for butir in range(1, 8):
        g = [p for p in hasil.pelanggaran if p[0] == butir]
        t = [p for p in hasil.tidak_terukur if p[0] == butir]
        w = [p for p in hasil.peringatan if p[0].startswith(f'quote') and butir == 7]
        status = ('GAGAL' if g else ('LOLOS' if butir in hasil.lolos_butir
                    else ('TIDAK TERUKUR' if t and not w else 'LOLOS')))
        print(f'-- butir {butir}: {status}')
        for _, kode, det in g:
            print(f'   GAGAL [{kode}] {det}')
        for _, alasan in t:
            print(f'   TIDAK TERUKUR: {alasan}')
    for kode, det in hasil.peringatan:
        print(f'   PERINGATAN [{kode}] {det}')
    print(f"ukur           : {json.dumps(hasil.ukur, ensure_ascii=False, default=str)}")
    print(f"CEK_TIRAI_FASE: {hasil.status()} — {len(hasil.pelanggaran)} pelanggaran, "
          f"{len(hasil.peringatan)} peringatan, {len(hasil.tidak_terukur)} tidak-terukur")
    return hasil


# ------------------------------------------------------------------ mode plan
def jalankan_plan(plan_path, video, manifest_dir=None, srt=None, vo=None,
                  tmpdir=None, registri=None):
    plan = json.load(open(plan_path, encoding='utf-8'))
    shots = [s for s in plan.get('shots', []) if s.get('tipe') == 'buka_fase']
    print(f'=== CEK_TIRAI_FASE (mode plan) ===')
    print(f"plan           : {plan_path} ({len(plan.get('shots', []))} shot)")
    print(f'tirai di plan  : {len(shots)}')
    if not shots:
        print('CEK_TIRAI_FASE: TIDAK-TERUKUR — plan belum memuat shot buka_fase '
              '(builder Tahap 1 belum menulisnya); butir 1 jumlah (0 <= 4) LOLOS, '
              'butir 2-7 TIDAK TERUKUR')
        return 0
    info = ffprobe_info(video)
    hasil_semua = []
    for s in shots:
        fase = (s.get('fase') or '').upper()
        man = None
        if manifest_dir:
            for p in sorted(os.listdir(manifest_dir)):
                if p.startswith('tirai-') and fase.lower().replace(' ', '-') in p and p.endswith('.json'):
                    man = os.path.join(manifest_dir, p)
        if not man:
            print(f'-- {s.get("id")} {fase}: manifest tidak ditemukan di {manifest_dir} — TIDAK TERUKUR')
            continue
        t0 = float(s.get('t_mulai_s', 0))
        tmp = tmpdir_kerja(tmpdir)
        klip = os.path.join(tmp, f"{s.get('id')}-klip.mp4")
        r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t0:.3f}',
                            '-i', video, '-t', '4.0', '-c', 'copy', klip],
                           capture_output=True, text=True)
        if r.returncode != 0 or not os.path.exists(klip):
            print(f'-- {s.get("id")}: ekstrak jendela gagal: {r.stderr.strip()[:200]}')
            continue
        tirai, hasil = jalankan_klip(klip, man, None, (), registri, srt, vo, tmp)
        # butir 1 + 3 dari plan (bukan penempatan klip)
        hasil2 = Hasil()
        cek_butir1(tirai, None, shots, hasil2)
        cek_butir3(tirai, info, hasil2, t_awal=t0, srt=srt, vo=vo)
        for p in hasil2.pelanggaran:
            hasil.pelanggaran.append(p)
        cetak_laporan(tirai, hasil)
        hasil_semua.append(hasil)
    gagal = sum(len(h.pelanggaran) for h in hasil_semua)
    print(f'CEK_TIRAI_FASE (plan): {"GAGAL" if gagal else "LOLOS"} — {gagal} pelanggaran '
          f'di {len(hasil_semua)} tirai')
    return 1 if gagal else 0


# ------------------------------------------------------------------ uji negatif
def uji_negatif():
    """Kontrol logika butir 5 tanpa video: manifest sintetis s13/s30
    bersebelahan harus GAGAL (5c); dipisah harus LOLOS (5c)."""
    import copy
    reg = dict(REGISTRI_BAWAAN)
    base = {'tirai': 'THE FALL', 'versi': 'uji', 'durasi_s': 4.0, 'fps': 30,
            'ukuran': [1280, 720], 'judul': {'baris': ['THE FALL'], 'tahun': '1204'},
            'quote': {'latin': ['x'], 'terjemahan': ['y'], 'atribusi': 'z',
                      'masuk_s': 0.4, 'masuk_dur': 0.5, 'terlihat_penuh_s': 2.3},
            'label_kolektif': 'AI generated images', 'label_opasitas': 0.5,
            'belakang': []}
    def buat(urutan):
        d = copy.deepcopy(base)
        d['belakang'] = [{'id': s, 'file': f'x/{s}.png',
                          'xywh': [(i % 5) * 256, (i // 5) * 180, 256, 180]}
                         for i, s in enumerate(urutan)]
        p = os.path.join(tempfile.gettempdir(), 'cek-tirai-uji.json')
        json.dump(d, open(p, 'w'))
        return p
    urutan = ['s44', 's45', 's01', 's02', 's03', 'delacroix', 's46', 's47', 's48', 's54',
              's53', 's55', 's56', 's57', 's58', 's69', 's13', 's30', 's70', 's71']
    t1 = Tirai(buat(urutan))
    h1 = Hasil()
    cek_butir5(t1, reg, h1)
    g1 = [p for p in h1.pelanggaran if p[1] == 'subjek-sama-bersebelahan']
    urutan2 = ['s44', 's45', 's01', 's02', 's03', 'delacroix', 's46', 's47', 's48', 's54',
               's53', 's55', 's56', 's57', 's58', 's69', 's13', 's70', 's30', 's71']
    t2 = Tirai(buat(urutan2))
    h2 = Hasil()
    cek_butir5(t2, reg, h2)
    g2 = [p for p in h2.pelanggaran if p[1] == 'subjek-sama-bersebelahan']
    ok = bool(g1) and not g2
    print(f'uji negatif s13/s30 bersebelahan -> {"GAGAL (benar)" if g1 else "LOLOS (SALAH)"}'
          f'{": " + g1[0][2] if g1 else ""}')
    print(f'uji positif s13/s30 dipisah s70 -> {"LOLOS (benar)" if not g2 else "GAGAL (SALAH)"}')
    # s30 fase salah harus tertangkap di kedua urutan
    f1 = [p for p in h1.pelanggaran if p[1] == 'ubin-fase-salah']
    print(f'uji s30 PRE FALL di THE FALL -> {"GAGAL (benar)" if f1 else "LOLOS (SALAH)"}'
          f'{": " + f1[0][2] if f1 else ""}')
    ok = ok and bool(f1)
    return 0 if ok else 1


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--klip', default=None, help='klip tirai mp4 (mode klip)')
    ap.add_argument('--manifest', default=None, help='manifest tirai JSON (mode klip)')
    ap.add_argument('--plan', default=None, help='shot_plan.json (mode plan)')
    ap.add_argument('--video', default=None, help='video segmen mp4 (mode plan)')
    ap.add_argument('--manifest-dir', default=None, help='folder manifest tirai (mode plan)')
    ap.add_argument('--manifest-lain', nargs='*', default=[],
                    help='manifest tirai lain untuk cek ubin ganda (butir 5b)')
    ap.add_argument('--penempatan', default=None,
                    help='JSON penempatan {fase: {sebelum_baris, beat_pertama, '
                         'tanggal_sebelum, tanggal_sesudah, fase_sebelum, sumber}} '
                         'atau {fase: {...}} per tirai (kunci = nama fase tirai ini)')
    ap.add_argument('--registri', default=None, help='JSON registri still (menimpa bawaan)')
    ap.add_argument('--srt', default=None, help='SRT segmen (butir 3)')
    ap.add_argument('--vo', default=None, help='stem VO wav (butir 3, puncak <= -60 dBFS)')
    ap.add_argument('--format', default=None, help='format/v6.5.json (cek Prolog 4,0 dtk)')
    ap.add_argument('--tmpdir', default=None, help='folder scratch frame (bawaan: /tmp bila muat)')
    ap.add_argument('--hasil', default=None, help='tulis ringkasan JSON ke berkas ini')
    ap.add_argument('--uji-negatif', action='store_true',
                    help='kontrol logika butir 5 tanpa video')
    args = ap.parse_args()
    if args.uji_negatif:
        return uji_negatif()
    if args.plan:
        if not args.video:
            print('mode plan butuh --video')
            return 2
        return jalankan_plan(args.plan, args.video, args.manifest_dir,
                             args.srt, args.vo, args.tmpdir, args.registri)
    if not args.klip or not args.manifest:
        print('mode klip butuh --klip + --manifest (atau mode plan: --plan + --video)')
        return 2
    penempatan = None
    if args.penempatan:
        d = json.load(open(args.penempatan, encoding='utf-8'))
        # bentuk {fase: {...}} atau {...} langsung untuk tirai ini
        if isinstance(d, dict) and 'sebelum_baris' not in d:
            t0 = Tirai(args.manifest)
            penempatan = d.get(t0.nama) or d.get(t0.nama.lower())
        else:
            penempatan = d
    try:
        tirai, hasil = jalankan_klip(args.klip, args.manifest, penempatan,
                                     args.manifest_lain, args.registri,
                                     args.srt, args.vo, args.tmpdir, args.format)
    except (OSError, ValueError, RuntimeError) as e:
        print(f'cek_tirai_fase: tidak bisa jalan — {e}')
        return 2
    cetak_laporan(tirai, hasil)
    if args.hasil:
        out = dict(gerbang='cek_tirai_fase', status=hasil.status(),
                   tirai=tirai.nama, versi=tirai.versi,
                   manifest=tirai.path, klip=os.path.abspath(args.klip),
                   pelanggaran=[list(p) for p in hasil.pelanggaran],
                   peringatan=hasil.peringatan,
                   tidak_terukur=hasil.tidak_terukur, ukur=hasil.ukur)
        os.makedirs(os.path.dirname(os.path.abspath(args.hasil)), exist_ok=True)
        json.dump(out, open(args.hasil, 'w', encoding='utf-8'), indent=1,
                  ensure_ascii=False, default=str)
        print(f'hasil ditulis: {args.hasil}')
    return 1 if hasil.pelanggaran else 0


if __name__ == '__main__':
    sys.exit(main())
