"""Animatic 3 menit pertama pilot map-timeline (0-180 dtk, SH001-SH030).

Perintah Skipper 2026-12-09 18:43: "Buat 3 menit dulu" — dikerjakan dari sini
(Kowalski), BUKAN sesi Claude. Panel BUKAN placeholder: 13 still AI ala
Delacroix sudah di-generate + QC (produksi-1204/still/pnl-001..013); SH016
ev_003 = still AI adegan proklamasi (keputusan Skipper 19:34: Paus sebagai
subjek adegan, BUKAN replika manuskrip — larangan artefak hanya melarang
pemalsuan dokumen/benda itu sendiri).

Sumber kebenaran: shot_plan.json (355 shot, lint LOLOS — JANGAN diubah).
Tampilan event = mode kolase (map-collage-events K1b): panel kolase =
lukisan 360x302 miring -1,6 derajat di (24,150) + lembar fakta 250x300
miring +1,2 derajat di (384,164) + tag tanggal di (424,174) + garis titik
tinta dari tepi lembar fakta ke lokasi (spesifikasi.md). Panel CK 830x467
TIDAK dipakai lagi (L14). Waktu panel (masuk/tahan/fase_peta) + gerak
Ken Burns (push_in/pull_out/pan_*) diambil dari event.panel di plan.

Keputusan adapter (dicatat, bukan aturan terkunci):
- D1 Kamera panel: selama panel penuh, kamera digeser supaya marker aktif
  tampil di layar (800,311) — di kanan panel (panel berakhir x=634), bukan
  di tengah (560,311) yang tertutup lembar fakta. K1a: panel "ditempel di sisi
  yang tidak menutupi lokasi". Di akhir tahan (bila fase_peta > 0), kamera
  pan 1,0 dtk kembali ke tengah marker bersamaan lukisan mengecil ke kliping.
- D2 Ken Burns skala plan = [min, maks]: push_in min->maks, pull_out
  maks->min, pan_* min->maks sambil geser fokus +/-0,05. Gerak jalan selama
  tahan_dtk (bukan tampil_dtk); kliping statis.
- D3 Wash: hanya mt.k plan yang dirender (SH026-SH030 Ayyubid k=1). Wash
  lampau 0,45 (map-timeline S4) TIDAK dirender di animatic — plan menulis
  k={} untuk SH013-SH025; pertanyaan untuk engine (B6).
- D4 Drift 0,08 %/dtk (v5), reset per shot — BUKAN 0,5 %/dtk plan (itu
  menggeser tampilan dunia keluar layar dalam 67 dtk prolog).
- D5 Anchor K11: prolog = tile anchor AK (utuh, sejak S004); SH013+ =
  mockup3.anchor (pin di layar / panah tepi + jarak bila di luar layar).
- D6 SH016: still AI pnl-003 (adegan proklamasi, keputusan Skipper 19:34),
  BUKAN replika artefak. S9: kelas/label AI dibaca dari plan (ev_003 =
  ai-ala-delacroix, label_ai True) — builder TIDAK menimpa plan.

Jangan commit/push. Jangan sentuh backup speed-82. Jangan ubah plan.
Usage (dari ~/workspace/map-collage):
  MC_WORK=~/workspace/map-collage python3 anim_3menit.py [--frames 150,1800]

JALUR RESMI PLAN NON-PILOT (perbaikan tes 30 dtk 2026-12-10 butir 1; map-collage-events
§9). Tanpa env di bawah, builder = animatic pilot persis seperti dulu (shot_plan.json,
SH001-SH030, prolog roll-call). Dengan MC_PLAN, builder merender plan lain apa adanya —
tanpa adapter yang menimpa global modul:
  MC_PLAN       path shot plan (skema 2, format map-timeline)            [wajib untuk non-pilot]
  MC_RENTANG    'A-B' id shot pertama-terakhir yang dirender (bawaan: semua shot plan)
  MC_T_END      ujung render dtk (bawaan: plan.target_durasi, lalu t_selesai_s shot terakhir)
  MC_STILL_DIR  folder still pnl-<aset>.png (bawaan: produksi-1204/still)
  MC_OUT        folder keluaran (paths.py); MC_NAMA awalan berkas keluaran (bawaan anim_3menit)
  MC_LABEL_DINAMIS_DETAIL  manifest label dinamis rentang itu (anim_keluarga)
Prolog roll-call (PIN/denyut keluarga, kartu prolog, anchor mulai S004) hanya aktif bila
plan memuat baris prolog AK.PIN_T + SH013; plan non-pilot yang memuat mt.pin_keluarga
memakai jadwal pin DARI PLAN (nyala/denyut/tag slap_s, akhir prolog = t_mulai SH013,
anchor = onset shot PROLOG pertama — K11; ronde 1 segmen-01, §5.2). Selain itu
PROLOG_END = 0 dan anchor tampil sejak frame 0 (K11). Rel prolog plan ber-pin tetap
memakai baris mt.rel.tampil plan (bukan baris roll-call — lihat rail_rows_at).
Gerbang: --builder anim_3menit --plan <MC_PLAN> dengan env yang sama.

Kamera awal antar-segmen (kamera_awal, 2026-12-12; vonis Opus plan v3.6
S2/S3, laporan segmen-02 §Sisa 1): keadaan akhir segmen sebelumnya = keadaan
awal segmen berikut, builder TIDAK selalu mulai dari zoom dunia.
- Eksplisit (diutamakan): plan tingkat atas "kamera_awal": {"zoom": z,
  "cx": cx, "cy": cy} (atau [z, cx, cy]; cx/cy px base 4K, persis cam_at
  frame terakhir segmen sebelumnya) — boleh juga di mt.kamera shot pertama.
  Dipakai apa adanya sebagai keys[0]/cur (tanpa jepit: kontinuitas persis).
- Implisit: plan non-pilot tanpa kamera_awal yang shot pertamanya
  gerak_durasi_s = 0 dan zoom > 1,1 (zoom_dari, bila ada, = zoom) mulai di
  zoom shot itu; pusat = _offset_centre marker panel bila panel shot itu
  sudah masuk di awal shot (marker di (800,311)), selain itu _shot_centre,
  lalu _jepit_tepi. Ini pernyataan kontinuitas yang sudah ada di plan
  (S2 Venesia Z2, S3 Rouen Z2, S6 Adrianople Z2, S7 Onon Z3).
- Selain itu (pilot, shot pertama bergerak/kaki masuk, zoom dunia):
  bawaan lama persis (WORLD_Z, 1920, 1080) — regresi pilot/S1/S4/S9 identik.
Penjaga: zoom kamera_awal harus cocok <= 0,01 dengan zoom_dari shot pertama
(bila ada; bila tidak ada dan gerak 0: zoom shot itu), zoom dalam
(0, ZOOM_MAX], pusat di dalam base — selain itu GAGAL keras, builder tidak
menebak kamera.

Tag marker sekunder (2026-12-12, S5 SH022 Tiberias): shot non-pilot yang
marker-nya ber-tag nama wajib VO (mt.nama_wajib jenis 'tag') tanpa rantai
panel berteks sama yang menyentuh shot itu menggambar tag marker-nya
sendiri (leader + slap t_mulai+0,2 sampai t_selesai) di samping panel
lokasi lain yang tetap tampil; offset di-resolve sesudah tag panel beku
dengan kotak tag panel aktif + kliping sebagai rintangan. Tanpa posisi
lolos yang tampak, tag tidak digambar (TERTUNDA-RINTANGAN) dan gerbang
nama VO tetap GAGAL — deklarasi plan tidak pernah meloloskan nama.
"""
import json, math, os, re, subprocess, sys, wave, zlib
from array import array

os.environ.setdefault('MC_WORK', '../../../external/map-collage')
sys.path.insert(0, '../../../../../skills/map-collage-events/scripts')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # builder BEKU final S1: modul lokal menang atas skill (paralel patch)
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import paths
import mockup as M
import mockup3 as m3
import mockup4 as m4
import rail2
import anim_keluarga as AK
from collage import *

FPS = 30
T_END = 180.0
NFRAMES = int(round(T_END * FPS))
DRIFT = 0.0                        # aturan zoom baru (vonis Opus 2026-12-12):
                                   # drift reset tiap shot = loncat balik 3-5 px
WORLD_Z = MAP_H / (M.BASE.height * MAP_W / M.BASE.width)
HOME = '../../../../..'
PROJ = os.path.join(HOME, 'produksi-1204')
PLAN_PATH = os.environ.get('MC_PLAN') or os.path.join(PROJ, 'shot_plan.json')
PILOT = not os.environ.get('MC_PLAN')
PLAN = json.load(open(PLAN_PATH, encoding='utf-8'))
ALL_SHOTS = PLAN['shots']          # v6.5: rel (mode, riwayat titik, kini) selalu dari plan PENUH;
                                   # SHOTS[:30] hanya untuk panel/kartu animatic 0–180 dtk (T19)


def _pilih_rentang(shots, rentang):
    if not rentang:
        return list(shots)
    a, _, b = rentang.upper().partition('-')
    ids = [x['id'] for x in shots]
    return list(shots[ids.index(a.strip()):ids.index((b or a).strip()) + 1])


if PILOT:
    SHOTS = PLAN['shots'][:30]
else:
    SHOTS = _pilih_rentang(PLAN['shots'], os.environ.get('MC_RENTANG', ''))
SHOT_BY_ID = {s['id']: s for s in SHOTS}
if os.environ.get('MC_T_END'):
    T_END = float(os.environ['MC_T_END'])
elif not PILOT:
    T_END = float(SHOTS[-1]['t_selesai_s'] if os.environ.get('MC_RENTANG')
                  else (PLAN.get('target_durasi') or SHOTS[-1]['t_selesai_s']))
NFRAMES = int(round(T_END * FPS))
# prolog roll-call (K13a) hanya bila plan memuat baris prolog pilot (AK.PIN_T) dan SH013
_BARIS_PLAN = {b for s in SHOTS for b in s.get('baris', [])}
PROLOG_ROLLCALL = 'SH013' in SHOT_BY_ID and all(lid in _BARIS_PLAN for lid, _w in AK.PIN_T.values())
PROLOG_END = SHOT_BY_ID['SH013']['t_mulai_s'] if PROLOG_ROLLCALL else 0.0   # pilot 67.816 — SH001-SH012
STILL_DIR = os.environ.get('MC_STILL_DIR') or os.path.join(PROJ, 'still')
NAMA_OUT = os.environ.get('MC_NAMA', 'anim_3menit')
_SEG = 'anim3menit' if PILOT else NAMA_OUT     # nama segmen pilot tetap seperti dulu
PLAIN_BASE_PATH = os.path.join(PROJ, 'peta', 'peta-dunia-1204-plain-v4.png')
GARIS_DIR = os.path.join(PROJ, 'peta', 'garis-v4')
GARIS_IDX = json.load(open(os.path.join(GARIS_DIR, 'indeks.json'), encoding='utf-8'))
MASK_DIR = os.path.join(PROJ, 'peta')
BORDER_COL = (110, 92, 72)         # BORDER render script v4
# Warna wash L12 (map-timeline §3) untuk SEMUA polity ber-mask v4 — dulu hanya Ayyubid (cukup
# untuk SH001-SH030); plan lain (uji 30 dtk: Bizantium) butuh warnanya tanpa adapter.
EVENT_COL = {'ayyubid-sultanate': (214, 152, 32), 'byzantine-empire': (122, 52, 132),
             'angevin-empire': (46, 92, 168), 'khwarezmid-empire': (22, 128, 118),
             'sena-dynasty': (204, 62, 108), 'great-jin': (206, 72, 38),
             'champa': (226, 186, 24), 'southern-song': (34, 110, 60),
             # keluarga E umber (aturan wash Skipper 2026-12-12: wilayah disebut
             # -> wash mengikuti; mask snapshot 1206 kanonik, 1241/1258 fast-forward)
             'mongol-empire': (150, 98, 58),
             # paket A (audit transisi/wash 2026-12-12, vonis Opus, Skipper setuju
             # 14:48): mask peta/buat-mask-paket-a.py, metadata mask-paket-a-metadata.json
             'kingdom-of-france': (186, 36, 58), 'latin-empire': (158, 30, 38),
             'nicaean-empire': (84, 72, 180), 'empire-of-trebizond': (32, 150, 140),
             'despotate-of-epirus': (222, 128, 32), 'khmer-empire': (204, 102, 30),
             'ghurid-dynasty': (70, 80, 170), 'second-bulgarian-empire': (44, 128, 72),
             'western-xia': (92, 118, 146)}
# Mask/border per-snapshot (mt.wash_snapshot {slug: tahun}): berkas
# mask-<slug>-<tahun>-v4.png + garis-v4/<slug>-<tahun>.png. Posisi border
# snapshot tidak ada di garis-v4/indeks.json (indeks = snapshot baku saja,
# assert plan builder wash==WASH_EPISODE) — bbox_1x dari
# segmen-04/mask-mongol-metadata.json.
SNAPSHOT_BORDER_XY = {('mongol-empire', 1241): (2042, 344),
                      ('mongol-empire', 1258): (2079, 344),
                      # paket A 2026-12-12: bbox_1x mask-paket-a-metadata.json
                      ('kingdom-of-france', 1206): (1872, 464),
                      ('angevin-empire', 1206): (1808, 412),
                      ('ghurid-dynasty', 1206): (2455, 638),
                      ('second-bulgarian-empire', 1206): (2064, 523)}


def _mask_path(slug, snapshot=None):
    if snapshot:
        return os.path.join(MASK_DIR, 'mask-%s-%s-v4.png' % (slug, snapshot))
    mkey = MASK_KEY.get(slug, slug)
    return os.path.join(MASK_DIR, 'mask-%s-v4.png' % mkey)
# mask render script memakai kunci pendek (ayyubid), plan memakai slug penuh
MASK_KEY = {'ayyubid-sultanate': 'ayyubid', 'byzantine-empire': 'byzantine',
            'angevin-empire': 'angevin', 'khwarezmid-empire': 'khwarezmid',
            'sena-dynasty': 'sena', 'great-jin': 'great-jin', 'champa': 'champa',
            'southern-song': 'song'}

# --- lokasi marker (lat, lon) — dari data proyek; ECRY = centroid County of
# Champagne dari Cliopatria (manifest label_dinamis, lon 4.355 lat 48.65).
# Aproksimasi animatic: titik persis Ecry-sur-Aisne tidak ada di data proyek.
# Venice / Pisa / Normandy (2026-12-10, rakit segmen-01): koordinat kanonik dari
# m4.PROLOG (pin keluarga A/G/C) — sebelumnya tidak ada di tabel ini, sehingga
# marker + tag + pusat kamera shot bermarker Venice/Pisa/Normandy hilang diam-diam
# (marker_xy None; kamera jatuh ke pusat dunia (1920,1080); jarak anchor 5.414 km
# dari (0,0)). Tanpa ini SH006/SH009/SH011/SH026/SH027 salah kamera.
# Zara / Châlus / London / Le Goulet / Paris / Mirebeau (2026-12-11, rakit
# segmen-02, review Opus v1 T1): BUG YANG SAMA terulang — 6 lokasi segmen 2 tidak
# ada di tabel, kamera jatuh ke (0,0) di SH006–SH013 + SH019–SH026 (~62% durasi
# menayangkan Afrika; tag jarak "5.400 KM" = jarak dari Null Island). Koordinat
# terverifikasi: Zara/Châlus/London/Paris/Mirebeau via geocode; Le Goulet =
# pulau di Seine dekat Vernon, 49.0934°N 1.4874°E (Wikipedia "Treaty of Le
# Goulet") — BUKAN Le Goulet di Seine-et-Marne (48.49, 2.77) yang dikembalikan
# geocoder sebagai hasil pertama.
MARKER_LATLON = {'Rome': (41.90, 12.50), 'the steppe': (48.8, 109.5),
                 'Écry-sur-Aisne': (48.65, 4.355), 'Champagne': (48.65, 4.355),
                 'Fustat': (30.03, 31.23),
                 'Venice': (45.44, 12.33), 'Pisa': (43.72, 10.40),
                 'Normandy': (49.44, 1.10),
                 'Zara': (44.12, 15.23), 'Châlus': (45.66, 0.98),
                 'London': (51.51, -0.13), 'Le Goulet': (49.09, 1.49),
                 'Paris': (48.86, 2.34), 'Mirebeau': (46.79, 0.18)}
CONST_LL = (41.01, 28.98)          # Konstantinopel (anchor)
MARKER_LATLON['Constantinople'] = CONST_LL     # marker di Konstantinopel = titik anchor (plan penuh)
# plan boleh membawa koordinat lokasinya sendiri: {"lokasi_latlon": {"Nama": [lat, lon]}}
MARKER_LATLON.update({k: tuple(v) for k, v in (PLAN.get('lokasi_latlon') or {}).items()})

# --- geometri panel kolase (spesifikasi.md) ---
PAINT_XY, PAINT_WH, PAINT_ANG = (24, 150), (360, 302), -1.6
FACT_XY, FACT_WH, FACT_ANG = (384, 164), (250, 300), 1.2
DATETAG_XY = (424, 174)
CLIP_SCALE = 0.42                  # lukisan mengecil -> kliping
CLIP_OFF = (-110, 90)              # kliping dari marker (kiri bawah) — BAWAHAN
# (Fase A 2026-12-11, review Opus v5 segmen-01 T1): CLIP_OFF DULU konstanta global
# -160 (perbaikan segmen-02 T3, 2026-12-11 03:53 UTC) — menggeser kliping SEMUA
# panel, termasuk "New Sultan" segmen-01 SH016–SH024 (thumbnail + leader bergeser
# beberapa px vs v4; sapuan t=120: 24.444 px). Kini PER-PANEL: hanya panel yang
# klipingnya menutup tag lokasi aktif yang digeser. Satu-satunya kasus yang
# terbukti butuh -160 adalah ev_021 (tag "CONSTANTINOPLE" tertutup 703 px jadi
# "STANTINOPLE", SH017 f3188 segmen-02; tepi kanan kliping marker_x-55 bersih
# dari tag yang mulai di marker_x-30, celah 25 px). Panel lain kembali ke -110
# (geometri v4 segmen-01). JANGAN ubah CLIP_OFF global untuk satu kasus lagi —
# tambah entri di CLIP_OFF_PER_PANEL. Turun tidak dipilih: menambah jangkauan
# vertikal kliping ke arah band subtitle; kiri menjaga geometri vertikal.
CLIP_OFF_PER_PANEL = {'ev_021': (-160, 90), 'ev_023': (-210, 90)}
# Resolver offset kliping generik per panel (2026-12-12, penahan S6/S7:
# kliping ev_054/ev_055 menutupi tag ADRIANOPLE, ev_067 menutupi TOULOUSE;
# membalik panel_x plan tidak mengubah apa pun karena kliping berjangkar
# marker, bukan panel). HANYA dicoba bila resolver tag gagal total untuk
# kunci itu (tag disembunyikan) ATAU kliping panel se-kunci menutupi tag
# yang terpilih pada fase kliping aktual — panel yang sudah lolos tidak
# pernah digeser (regresi geometri lama). Kandidat diurutkan dari geseran
# terkecil dari bawahan (barat, lalu selatan, lalu kombinasi); kandidat
# diterima hanya bila (a) semua panel se-kunci dapat offset tag, (b) tidak
# ada kliping se-kunci menutupi tagnya, dan (c) _klip_kandidat_aman: kotak
# kliping tetap di dalam area peta dan tidak menutupi marker/label/pin/tag
# lain yang tidak ditutupi offset lama. Lihat _resolve_loctag.
_CLIP_CANDS = [(-160, 90), (-110, 140), (-210, 90), (-160, 140),
               (-110, 170), (-260, 90)]
_CLIP_OFF_RESOLVED = {}   # ev -> (dx, dy) hasil resolver generik di atas
_CLIP_TRIED = set()       # kunci (lokasi, tag) yang sudah dicoba/dinilai


def _clip_off(ev):
    """Offset kliping panel ev dari markernya: hasil resolver generik bila
    ada, per-panel CLIP_OFF_PER_PANEL, selain itu CLIP_OFF (-110, 90)."""
    if ev in _CLIP_OFF_RESOLVED:
        return _CLIP_OFF_RESOLVED[ev]
    return CLIP_OFF_PER_PANEL.get(ev, CLIP_OFF)
PANEL_MARKER_XY = (800, 311)       # marker di layar selama panel penuh (D1) — DIKUNCI Skipper 2026-12-10 14:44 (nilai v6.4 dan angka 4-up di pengukuran-v2.md USANG)
PANEL_SHRINK_S = 1.0               # durasi mengecil panel -> kliping
CARD_PAN_S = 1.0                   # durasi pan kamera masuk/keluar panel
# 6a opsi A (DIPUTUSKAN Skipper 2026-12-10 20:58, "Setuju saran opus"): shot dunia (zoom
# plan <= 1,1) yang memuat panel memakai zoom 1,1 (tetap mode rel zoom out, K12a) dan
# kamera dijepit ke tepi base, sehingga target (marker panel, atau anchor bila marker
# null) sedekat mungkin ke (800,311): Konstantinopel -> x ~ 703. Pengecualian yang
# disetujui atas Z1 = 0,989 dan marker (800,311) yang terkunci — bukan perubahan diam-diam.
Z1_PANEL_ZOOM = 1.1
PANEL_BEBAS_PX = 60                # jarak bebas titik (marker/anchor) dari kotak panel
# Pengecualian 6a bernomor — DISETUJUI Skipper 2026-12-11 17:46 (Fase B, Opus review
# v7 Temuan 3; format seperti pengecualian 6b). Pelanggaran pengukuran atas kondisi
# yang mata nilai baik-baik saja — BUKAN pelonggaran ambang: ambang 60 px TETAP,
# PANEL_BOX TIDAK dikembalikan ke 640. Pengecualian hanya berlaku untuk titik
# terburuk yang tercatat (ev + nama + t ±0,3 dtk); bila anchor mendekat di frame
# lain (zoom/pan berubah), pengecualian TIDAK berlaku dan gerbang GAGAL lagi.
PENGECUALIAN_6A = [
    # 6a-1: ev_004 "Emperors and Kings", anchor Konstantinopel CONST_LL (41,01, 28,98)
    # di (703,195) t=22,75 zoom 1,101; jarak 32,8 px ke PANEL_BOX sejati (670)
    # (≈37 px ke tepi kertas terlihat 665). Titik terburuk terverifikasi
    # (sapuan tiap 0,25 dtk t=22,75–29,75: minimum 32,8 px di t=22,75; t=23,0 sama
    # 32,8 px, lalu menjauh). Tanda: "dinilai mata, cincin dan label utuh".
    dict(nomor='6a-1', ev='ev_004', nama='anchor', t=22.75, jarak_px=32.8,
         alasan='dinilai mata, cincin dan label utuh'),
]

# --- info event + panel (dari plan) ---
# K2 (pendamping): event.rel boleh null — tanggal dari ticker induk, judul dari
# panel.judul, keluarga dari ev['keluarga']. S9: plan sumber kebenaran tunggal —
# label_ai/asal/kredit dibaca dari plan, TIDAK pernah ditimpa builder.
# B2-b: marker.tag wajib di plan (teks tag lokasi); bila belum ada -> GAGAL keras.
# S7/Keputusan 4: panel masuk memakai masuk_s_aktual (sesudah aturan tunggu 6 dtk
# + geser wash), bukan masuk_s mentah.
EV_INFO = {}                       # ev_id -> {date, judul, fam, kind, year, marker_ll}
PANELS = []                        # satu per ketuk panel
for sh in SHOTS:
    ev = sh.get('event') or {}
    if not ev:
        continue
    p = ev.get('panel') or {}
    mt = sh.get('mt') or {}
    mk = (mt.get('marker') or [{}])[0]
    kind = mk.get('jenis', 'other')
    loc = mk.get('lokasi')
    rel = ev.get('rel') or {}
    if rel:
        date, judul, fam = rel.get('tanggal', ''), rel.get('teks', ''), rel.get('keluarga', '-')
    else:
        date, judul = ev.get('ticker') or '', p.get('judul', '')
        fam = ev.get('keluarga', '-')
    ticker = ev.get('ticker') or date or ''
    EV_INFO[ev['id']] = dict(date=date, judul=judul, fam=fam, kind=kind,
                             year=rail2.yr(ticker), marker_ll=MARKER_LATLON.get(loc),
                             ticker=ticker, kilas_balik=bool(rel.get('kilas_balik', False)),
                             pendamping_dari=ev.get('pendamping_dari'))
    if p:
        tag_txt = mk.get('tag')
        # Pointer tanpa lokasi (marker.lokasi null: pointer topik / wilayah tanpa titik, uji 30 dtk
        # V004): tidak ada marker -> tidak ada tag lokasi; tag tidak wajib (B2-b hanya untuk marker).
        if not tag_txt and loc is not None:
            raise RuntimeError(
                'BLOKIR B2-b: marker shot %s (event %s, lokasi %r) tanpa field "tag" di plan — '
                'W1 harus menambahkan marker.tag; builder tidak menebak nama tempat'
                % (sh['id'], ev['id'], loc))
        PANELS.append(dict(shot=sh['id'], ev=ev['id'],
                           masuk=p.get('masuk_s_aktual') or p['masuk_s'],
                           tahan=p['tahan_dtk'], tampil=p['tampil_dtk'],
                           fase_peta=p['fase_peta_dtk'], gerak=p['gerak'],
                           aset=p['aset'], judul=p['judul'], teks=p['teks'],
                           label_ai=p.get('label_ai', False),
                           asal=p.get('asal'), kredit=p.get('kredit'),
                           fam=fam, ticker=ticker,
                           marker_ll=MARKER_LATLON.get(loc), kind=kind,
                           tag=tag_txt, marker=dict(mk)))
PANEL_BY_EV = {p['ev']: p for p in PANELS}
# v10 (Opus review asli S1 v9 Temuan 2, 2026-12-12): masuk panel BERIKUT (urut
# waktu) per ev — untuk penahanan panel di celah pembulatan (panel_state).
_PANEL_NEXT_MASUK = {}
_sorted_panels = sorted(PANELS, key=lambda q: q['masuk'])
for _i, _p in enumerate(_sorted_panels):
    if _i + 1 < len(_sorted_panels):
        _PANEL_NEXT_MASUK[_p['ev']] = _sorted_panels[_i + 1]['masuk']


def cek_marker_latlon():
    """GAGAL keras (T1 segmen-02, review Opus v1, 2026-12-11): lokasi marker plan yang
    tidak ada di MARKER_LATLON membuat marker_ll None -> kamera jatuh DIAM-DIAM ke
    pusat dunia (1920,1080) = (0,0) dan tag lokasi disembunyikan (TERTUNDA-RINTANGAN).
    Segmen 2 v1: 6 lokasi (Zara/Châlus/London/Le Goulet/Paris/Mirebeau) hilang, ~62%
    durasi menayangkan Afrika. Periksa SEMUA lokasi marker dalam rentang render
    (SHOTS sudah difilter MC_RENTANG / PILOT 30 shot pertama): mt.marker,
    kamera.fase[].pusat, event.dua_beat.marker_fase_2. Dipanggil di awal main(),
    sebelum frame apa pun dirender — builder TIDAK memakai fallback (0,0)."""
    hilang = {}
    for sh in SHOTS:
        mt = sh.get('mt') or {}
        for m in mt.get('marker') or []:
            loc = m.get('lokasi')
            if loc and loc not in MARKER_LATLON:
                hilang.setdefault(loc, set()).add(sh['id'])
        km = mt.get('kamera') or {}
        for fa in km.get('fase') or []:
            if fa.get('pusat') and fa['pusat'] not in MARKER_LATLON:
                hilang.setdefault('fase2:' + fa['pusat'], set()).add(sh['id'])
        db = ((sh.get('event') or {}).get('dua_beat') or {}).get('marker_fase_2') or {}
        if db.get('lokasi') and db['lokasi'] not in MARKER_LATLON:
            hilang.setdefault('dua_beat:' + db['lokasi'], set()).add(sh['id'])
    if hilang:
        raise RuntimeError(
            'BLOKIR MARKER_LATLON (T1 segmen-02): lokasi marker tanpa koordinat: %s — '
            'tambahkan ke MARKER_LATLON di anim_3menit.py (atau plan lokasi_latlon); '
            'builder tidak memakai fallback (0,0)'
            % '; '.join('%s (%s)' % (k, ','.join(sorted(v)))
                         for k, v in sorted(hilang.items())))


def _hitung_tag_run(panels):
    """Rantai tag lokasi (perbaikan tes 30 dtk 2026-12-10 butir 2; map-collage-events §3 B1-c
    + map-timeline §4 kartu pendamping). Panel pendamping (event.pendamping_dari = induk, K2=B)
    yang menyambung langsung panel induknya/sesama pendamping di lokasi + teks tag yang SAMA
    meneruskan tag + marker induk: SATU tag (gambar, offset beku, slap) untuk seluruh rantai,
    tanpa slap ulang, tanpa denyut ulang. Dulu tiap panel menempel tag sendiri -> dua tag
    CONSTANTINOPLE bertumpuk saat ganti panel (cek_leader GAGAL f256 uji 30 dtk Opus).
    Kembalikan {ev: run}; run = dict(akar, anggota, t_in, t_out)."""
    runs, prev, prev_key = {}, None, None
    for p in sorted(panels, key=lambda q: q['masuk']):
        induk = EV_INFO.get(p['ev'], {}).get('pendamping_dari')
        key = ((p.get('marker') or {}).get('lokasi'), p.get('tag'))
        run = None
        if (prev is not None and induk and key == prev_key and key[0] is not None
                and induk in runs[prev['ev']]['anggota']
                and p['masuk'] <= prev['masuk'] + prev['tampil'] + 0.05):
            run = runs[prev['ev']]
        if run is None:
            run = dict(akar=p['ev'], anggota=[], t_in=p['masuk'] + 0.2)
        run['anggota'].append(p['ev'])
        run['t_out'] = p['masuk'] + p['tampil']
        runs[p['ev']] = run
        prev, prev_key = p, key
    return runs


TAG_RUN = _hitung_tag_run(PANELS)


def _hitung_tag_sekunder():
    """Tag marker SEKUNDER (2026-12-12, kasus S5 SH022 Tiberias): shot yang
    marker-nya ber-tag nama wajib VO (mt.nama_wajib jenis 'tag' cocok dengan
    marker.tag/lokasi) tetapi TIDAK ada rantai panel berteks sama yang
    menyentuh shot itu — panel yang tetap tampil adalah panel lokasi lain
    (ev_053 FUSTAT), sehingga tag panel berjangkar di marker shot ini
    bertuliskan nama yang salah untuk titik itu dan nama wajib tidak pernah
    tergambar (cek_nama_vo_tampak GAGAL terbukti render). Builder menggambar
    tag marker itu sendiri selama shot-nya (slap t_mulai+0,2, tahan sampai
    t_selesai, leader sendiri), di samping tag/kliping panel yang tetap
    tampil. Generik berbasis plan: tanpa nama_wajib tag yang cocok, atau
    bila rantai panel berteks sama menyentuh shot (termasuk tag panel yang
    tersembunyi TERTUNDA-RINTANGAN — itu penahan panelnya, bukan sekunder),
    tidak ada tag sekunder. Pilot dikecualikan (frame pilot beku, sama
    seperti trial offset kliping). Offset di-resolve _resolve_tag_sekunder
    sesudah offset tag panel beku, dengan kotak tag panel aktif + kliping
    sebagai rintangan tambahan; resolver panel TIDAK mengenal tag sekunder
    sehingga offset panel yang sudah lolos tidak berubah."""
    out = []
    if PILOT:
        return out
    for sh in SHOTS:
        mt = sh.get('mt') or {}
        wajib = [w for w in (mt.get('nama_wajib') or [])
                 if w.get('jenis') == 'tag']
        if not wajib:
            continue
        for mk in mt.get('marker') or []:
            loc, tag_txt = mk.get('lokasi'), mk.get('tag')
            if not loc or not tag_txt or loc not in MARKER_LATLON:
                continue
            target = {str(tag_txt).strip().upper(), str(loc).strip().upper()}
            if not any({str(w.get(k)).strip().upper()
                        for k in ('tag', 'nama') if w.get(k)} & target
                       for w in wajib):
                continue
            panel_sama = False
            for p in PANELS:
                if str(p.get('tag') or '').strip().upper() not in target:
                    continue
                run = TAG_RUN.get(p['ev'], {})
                if (run.get('t_in', p['masuk'] + 0.2) < sh['t_selesai_s']
                        and run.get('t_out', p['masuk'] + p['tampil'])
                        > sh['t_mulai_s']):
                    panel_sama = True
                    break
            if panel_sama:
                continue
            fam = (mt.get('rel') or {}).get('keluarga')
            if not fam:
                aktif = [p for p in PANELS
                         if p['masuk'] < sh['t_selesai_s']
                         and p['masuk'] + p['tampil'] > sh['t_mulai_s']]
                fam = aktif[0]['fam'] if aktif else '-'
            out.append(dict(shot=sh['id'], lokasi=loc, tag=tag_txt,
                            marker=dict(mk), marker_ll=MARKER_LATLON[loc],
                            fam=fam, t_in=sh['t_mulai_s'] + 0.2,
                            t_out=sh['t_selesai_s'],
                            img=None, off=None, off_selesai=False))
    return out


TAG_SEKUNDER = _hitung_tag_sekunder()

# --- subtitle cues global (dari plan, waktu absolut) ---
CUES = []
for sh in SHOTS:
    for c in (sh.get('subtitle') or {}).get('cues', []):
        CUES.append((c['mulai_s'], c['selesai_s'], c['teks']))
CUES.sort()


def sub_at(t):
    """Semua baris cue (s.d. 3 baris). PENYIMPANGAN S3: skill menetapkan maks
    2 baris/cue, tetapi plan kini memuat 19 cue 3-baris (2 di rentang animatic:
    SH016 cue 20, SH023 cue 31) karena pembagian kata warisan pemecah lama.
    Renderer menampilkan ketiganya di dalam box 97 px (bukan memotong baris
    ke-3); perbaikan plan yang benar (pecah cue jadi dua cue) butuh estimasi
    titik waktu tengah kalimat — TIDAK dilakukan di sini, diputuskan di
    checkpoint. Cue dibaca dari plan apa adanya (S3: tanpa pemotongan em-dash)."""
    for t0, t1, grp in CUES:
        if t0 <= t < t1:
            return tuple((grp + ['', '', ''])[:3])
    return ('', '', '')


# --- geo terbalik (Robinson, K14): piksel base -> (lat, lon), untuk jarak anchor
_RX = M._RX
_RY = M._RY


def geo_inv(px, py):
    xn = (px - 1920.0) * 2.0 / M._PROJ_SCALE
    yn = (1080.0 - py) * 2.0 / M._PROJ_SCALE
    ry = abs(yn) / 1.3523
    ry = min(max(ry, 0.0), 1.0)
    i = 0
    while i < 17 and _RY[i + 1] < ry:
        i += 1
    f = (ry - _RY[i]) / max(1e-9, _RY[i + 1] - _RY[i])
    alat = i * 5 + f * 5
    lat = alat if yn >= 0 else -alat
    rx, _ = M.rob(lat)
    lon = math.degrees(xn / (0.8487 * rx)) if rx > 1e-6 else 0.0
    return lat, lon

# ------------------------------------------------------------------ peta dasar per shot
# 4 jenis dasar (cache per kombinasi border/wash aktual shot itu):
#   plain | plain+border | plain+wash Ayyubid+border. Tanpa fade 0,5 dtk
#   (animatic: wash/border muncul seketika di potong shot) dan tanpa tekstur
#   cat air render script (flat wash) — dicatat di laporan.
_PLAIN = None
_BASE_CACHE = {}


def _plain():
    global _PLAIN
    if _PLAIN is None:
        _PLAIN = Image.open(PLAIN_BASE_PATH).convert('RGB')
        assert _PLAIN.size == (3840, 2160), _PLAIN.size
    return _PLAIN


def _pudar_narasi(shot, t):
    """Instruksi mt.pudar shot ini dengan faktor alpha pada t (S3 v2):
    1 sebelum mulai_s, turun easing sinus ke 0 selama durasi_dtk, 0
    sesudahnya. Narasi menyebut nama memudar (V072 Champa) -> tag lokasi,
    label baked/dinamis, wash, dan border polity itu memudar bersama;
    marker titik lokasi tetap. [] bila shot tanpa instruksi."""
    out = []
    for d in ((shot.get('mt') or {}).get('pudar') or []):
        mulai, dur = d['mulai_s'], d['durasi_dtk']
        if t is None or t < mulai:
            f = 1.0
        elif t >= mulai + dur:
            f = 0.0
        else:
            f = 0.5 + 0.5 * math.cos(math.pi * (t - mulai) / dur)
        out.append(dict(d, faktor=f))
    return out


def _faktor_pudar_tag(shot, t, tag):
    for d in _pudar_narasi(shot, t):
        if d.get('tag') == tag:
            return d['faktor']
    return 1.0


def _border_layer(base, slugs, active_slug, faktor_slug=None, snapshot_map=None):
    """Border polity: aktif penuh, tetangga x0,6 (BORDER 110,92,72).
    faktor_slug: {slug: faktor pudar narasi} mengalikan alpha border.
    snapshot_map: {slug: tahun} memakai border snapshot slug-tahun.png."""
    out = base.convert('RGBA')
    for slug in slugs:
        snap = (snapshot_map or {}).get(slug)
        if snap and (slug, snap) in SNAPSHOT_BORDER_XY:
            x0, y0 = SNAPSHOT_BORDER_XY[(slug, snap)]
            path = os.path.join(GARIS_DIR, '%s-%s.png' % (slug, snap))
        else:
            info = GARIS_IDX['polities'].get(slug)
            if info is None:
                print('  WARN border slug tidak ada di indeks:', slug, flush=True)
                continue
            x0, y0 = info['x0'], info['y0']
            path = os.path.join(GARIS_DIR, slug + '.png')
        mask = Image.open(path).convert('L')
        alpha = 255 if slug == active_slug else 153
        if faktor_slug and slug in faktor_slug:
            alpha = int(round(alpha * faktor_slug[slug]))
        ov = Image.new('RGBA', mask.size, BORDER_COL + (255,))
        ov.putalpha(mask.point(lambda v: v * alpha // 255))
        out.alpha_composite(ov, (x0, y0))
    return out.convert('RGB')


def _wash_layer(base, slug, k, snapshot=None):
    """F0 = plain + (event - plain) * k * mask (rumus render script v4).
    snapshot: tahun mask per-snapshot (fast-forward), None = mask baku."""
    import numpy as np
    mask = Image.open(_mask_path(slug, snapshot)).convert('L')
    m = np.asarray(mask, dtype=np.float32) / 255.0 * k
    p = np.asarray(base, dtype=np.float32)
    ev = np.array(EVENT_COL[slug], dtype=np.float32)
    out = p + (ev - p) * m[..., None]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGB')


def base_for(shot, t=None):
    """S7: bila mt.wash ada {"mulai_s", "durasi_dtk"}, k naik 0->1 easing sinus
    selama jendela itu (di luar jendela pakai k plan); bila tidak ada, k plan
    seketika seperti dulu. k dikuantum 0,02 untuk cache (cache dibatasi 48)."""
    mt = shot.get('mt') or {}
    slugs = tuple(mt.get('border_tampak') or [])
    aktif = (mt.get('polity_aktif') or [None])[0]
    wash_plan = dict((mt.get('k') or {}).items())
    wash = wash_plan
    w = mt.get('wash') or {}
    # mt.wash boleh list sapuan (final S1 SH013 wash barat->timur V013):
    # tiap entri {mulai_s, durasi_dtk, slug, dari_k?} menyapu slug-nya
    # dari_k (bawaan 0) -> k plan; slug tanpa entri tetap konstan.
    # Bentuk dict lama = satu entri, perilaku persis sama.
    _sweeps = w if isinstance(w, list) else [w]
    _sweeps = [s for s in _sweeps if isinstance(s, dict)
               and s.get('mulai_s') is not None and s.get('durasi_dtk')]
    if _sweeps:
        wash = {}
        for slug, k in wash_plan.items():
            entri = next((s for s in _sweeps
                          if s.get('slug') in (None, slug)), None)
            if entri is None:
                kk = k
            else:
                mulai, dur = entri['mulai_s'], entri['durasi_dtk']
                dari_k = float(entri.get('dari_k') or 0.0)
                if t is None or t < mulai:
                    kk = dari_k
                elif t >= mulai + dur:
                    kk = k
                else:
                    kk = dari_k + (k - dari_k) * (
                        0.5 - 0.5 * math.cos(math.pi * (t - mulai) / dur))
            wash[slug] = round(kk / 0.02) * 0.02
    # Pudar narasi (mt.pudar): wash + border slug itu ikut faktor;
    # k dikuantum 0,02 seperti wash masuk supaya cache terbatas.
    faktor_slug = {}
    for d in _pudar_narasi(shot, t):
        f = round(d['faktor'] / 0.02) * 0.02
        faktor_slug[d['slug']] = f
        if d['slug'] in wash:
            wash[d['slug']] = round(wash[d['slug']] * f / 0.02) * 0.02
    snap = {s: int(y) for s, y in (mt.get('wash_snapshot') or {}).items()}
    key = (slugs, aktif, tuple(sorted((s, k) for s, k in wash.items() if k > 0)),
           tuple(sorted(faktor_slug.items())), tuple(sorted(snap.items())))
    if key in _BASE_CACHE:
        return _BASE_CACHE[key]
    base = _plain()
    for slug, k in wash.items():
        if k > 0:
            base = _wash_layer(base, slug, k, snap.get(slug))
    if slugs:
        base = _border_layer(base, slugs, aktif, faktor_slug, snap)
    if len(_BASE_CACHE) >= 48:      # buang entri tertua (FIFO); aman: dihitung ulang bila perlu
        _BASE_CACHE.pop(next(iter(_BASE_CACHE)))
    _BASE_CACHE[key] = base
    return base


# ------------------------------------------------------------------ potongan panel
def _fact_sheet(p):
    """Lembar fakta 250x300 (statis per event): judul + tanggal + teks + kredit.
    Kredit HANYA dari plan (panel.kredit); null -> kosong, jangan karang teks."""
    w, h = FACT_WH
    img = Image.new('RGBA', (w, h), (246, 239, 222, 204))
    d = ImageDraw.Draw(img)
    y = 16
    tf = font('serif', 25, 700)
    for ln in _wrap(d, p['judul'], tf, w - 32):
        d.text((16, y), ln, font=tf, fill=INK)
        y += 30
    y += 8
    if p['ticker']:                 # pointer tanpa tanggal: baris tanggal tidak digambar (butir 4)
        d.text((16, y), p['ticker'].upper(), font=font('sans_m', 13), fill=TERRA)
        y += 26
    df = font('serif', 16, 400)
    for ln in _wrap(d, p['teks'], df, w - 32):
        d.text((16, y), ln, font=df, fill=INK)
        y += 21
    credit = p.get('kredit') or ''
    if credit:
        # Kredit dibungkus 2-3 baris dari bawah kartu (Opus S4 v1 penahan 2:
        # kredit Delacroix ~100 kar terpotong tepi kartu 250 px tanpa wrap).
        cf = font('sans', 11)
        lines = _wrap(d, credit, cf, w - 32)
        for i, ln in enumerate(lines):
            d.text((16, h - 16 - 14 * (len(lines) - i)), ln, font=cf,
                   fill=(120, 100, 80))
    return paper_piece(img, 31 + zlib.crc32(p['ev'].encode()) % 50, edge=5, angle=FACT_ANG)


def _wrap(d, text, f, width):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def _date_tag(p):
    """Tag tanggal panel. Pointer topik tanpa tanggal (map-timeline §4 butir tanggal (5); uji
    30 dtk V004): None — tidak ada kotak terakota kosong (perbaikan 2026-12-10 butir 4)."""
    if not p['ticker']:
        return None
    return tag(p['ticker'].upper(), 41 + zlib.crc32(p['ev'].encode()) % 50, 11, bg=TERRA)


def _loc_tag(p):
    """Tag lokasi (nama tempat marker) — teks dari plan marker.tag (B2-b),
    warna keluarga event. GAGAL keras bila teks tag tidak ada di plan."""
    name = p.get('tag')
    if (p.get('marker') or {}).get('lokasi') is None:
        return None                 # pointer tanpa lokasi: tidak ada marker, tidak ada tag lokasi
    if not name:
        raise RuntimeError('BLOKIR B2-b: panel %s tanpa teks tag lokasi (marker.tag) di plan'
                           % p['ev'])
    return tag(name, 61 + zlib.crc32(p['ev'].encode()) % 50, 13, bg=rail2.fcol(p['fam']))


def _kb_crop(still, gerak, prog):
    """Crop Ken Burns still -> 360x302 (D2). prog 0..1 sine in-out selama tahan."""
    lo, hi = gerak['skala']
    jenis = gerak['jenis']
    e = 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, prog)))
    if jenis == 'push_in':
        s = lo + (hi - lo) * e
        fx, fy = 0.5, 0.5
    elif jenis == 'pull_out':
        s = hi - (hi - lo) * e
        fx, fy = 0.5, 0.5
    elif jenis == 'pan_kiri':
        s = lo + (hi - lo) * e
        fx, fy = 0.5 - 0.05 * e, 0.5
    elif jenis == 'pan_kanan':
        s = lo + (hi - lo) * e
        fx, fy = 0.5 + 0.05 * e, 0.5
    elif jenis == 'pan_atas':
        s = lo + (hi - lo) * e
        fx, fy = 0.5, 0.5 - 0.05 * e
    else:  # pan_bawah
        s = lo + (hi - lo) * e
        fx, fy = 0.5, 0.5 + 0.05 * e
    W0, H0 = still.size
    ar = PAINT_WH[0] / PAINT_WH[1]
    cw, ch = H0 * ar / s, H0 / s
    cx, cy = fx * W0, fy * H0
    x0 = min(max(cx - cw / 2, 0.0), W0 - cw)
    y0 = min(max(cy - ch / 2, 0.0), H0 - ch)
    return still.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize(PAINT_WH, Image.LANCZOS)


LABEL_AI_SIZE = 22          # font label "AI generated" — isi HITAM (52,40,28), border PUTIH (252,246,232), stroke 1 px. Terukur gerbang cek_label_ai SH001-SH030: tinggi huruf 14-15 px, 0 pelanggaran (LOLOS). Riwayat: Skipper 2026-12-10 putuskan 18; 18 GAGAL (89 pelanggaran, 12-13 px) dan 20 GAGAL (88, 12-13 px) — dinaikkan ke 22 atas perintah Skipper "naikkan" 2026-12-10; 22 = ukuran terkecil yang lolos.
LABEL_AI_INSET = 27         # jarak label dari sudut potongan (19 pad kertas + ~8)
_LABEL_AI_FONT = font('sans', LABEL_AI_SIZE)   # cache: dipakai tiap frame fase mengecil
ASAL_VALID = {'delacroix-asli', 'ai-ala-delacroix', 'kartu-teks', 'artefak-data'}


def _cap_label_ai(piece, p):
    """B2-a: cap 'AI generated' ke DALAM potongan gambar (pojok KIRI bawah —
    pojok kanan tertutup lembar fakta saat skala Ken Burns > 1),
    ukuran konstan layar, mengikuti posisi/rotasi/alpha potongan (label digambar
    di atas potongan itu sendiri, jadi ikut saat potongan diputar/diskala).
    Hanya untuk panel AI. GAGAL keras bila panel AI tanpa label.
    TIDAK dipakai untuk _paint_frozen (fase mengecil): label di sana digambar
    sebagai overlay ukuran konstan di frame() supaya tidak ikut mengecil."""
    if not p.get('label_ai'):
        return False
    f = font('sans', LABEL_AI_SIZE)
    tile = Image.new('RGBA', (piece.width, piece.height), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    tw = int(d.textlength('AI generated', font=f))
    th = LABEL_AI_SIZE + 2
    x = LABEL_AI_INSET
    y = piece.height - LABEL_AI_INSET - th
    assert x + tw <= piece.width and y >= 0, ('label AI tidak muat di potongan %s (%dx%d, teks %dpx)'
                               % (p['ev'], piece.width, piece.height, tw))
    d.text((x, y), 'AI generated', font=f, fill=(52, 40, 28),
           stroke_width=1, stroke_fill=(252, 246, 232))
    assert tile.getchannel('A').getbbox() is not None, 'label AI gagal digambar: %s' % p['ev']
    piece.alpha_composite(tile)
    return True


def _tape_clip(p, still):
    """Kliping 0,42x + selotip (dipakai fase peta)."""
    g = p['gerak']
    img = _kb_crop(still, g, 1.0).resize(
        (int(PAINT_WH[0] * CLIP_SCALE), int(PAINT_WH[1] * CLIP_SCALE)), Image.LANCZOS)
    piece = paper_piece(img, 31 + zlib.crc32(p['ev'].encode()) % 50, edge=5, angle=PAINT_ANG)
    d = ImageDraw.Draw(piece)
    tw, th = 60, 18
    tape = Image.new('RGBA', (tw, th), (242, 234, 210, 191))
    tape = tape.rotate(-4, Image.BICUBIC, expand=True)
    piece.alpha_composite(tape, ((piece.width - tape.width) // 2, 2))
    _cap_label_ai(piece, p)
    return piece


PANEL_PIECES = {}   # ev -> {fact, datetag, loctag, clip, still}
STILLS = {}


def build_panel_pieces():
    for p in PANELS:
        # B2: kelas panel wajib valid; kelas AI wajib berlabel (bila tidak cocok,
        # plan/ledger bertentangan — GAGAL keras, bukan diam-diam tanpa label).
        if p.get('asal') not in ASAL_VALID:
            raise RuntimeError('BLOKIR B2: panel %s tanpa kelas valid (asal=%r) — plan harus '
                               'menulis asal %s'
                               % (p['ev'], p.get('asal'), '|'.join(ASAL_VALID)))
        if bool(p.get('label_ai')) != (p.get('asal') == 'ai-ala-delacroix'):
            raise RuntimeError('BLOKIR B2: panel %s label_ai=%s bertentangan dengan asal=%s'
                               % (p['ev'], p.get('label_ai'), p.get('asal')))
        fn = 'pnl-%s.png' % p['aset'].split('_')[-1]
        still = Image.open(os.path.join(STILL_DIR, fn)).convert('RGB')   # hilang -> FileNotFoundError
        STILLS[p['ev']] = still
        PANEL_PIECES[p['ev']] = dict(
            fact=_fact_sheet(p), datetag=_date_tag(p), loctag=_loc_tag(p),
            clip=_tape_clip(p, still), still=still)
    # Tag marker sekunder (lihat _hitung_tag_sekunder): gambar tag sama
    # seperti loctag panel (tag() + warna keluarga shot), ditandai _gerbang
    # berisi teks tag-nya supaya gerbang membedakan dari tag panel.
    for e in TAG_SEKUNDER:
        e['img'] = tag(e['tag'],
                       61 + zlib.crc32((e['shot'] + e['tag']).encode()) % 50,
                       13, bg=rail2.fcol(e['fam']))
        e['img']._gerbang = ('tag', 'tag sekunder %s %s' % (e['tag'], e['shot']),
                             None)


# ------------------------------------------------------------------ label dinamis per shot
_WASH_MASK_CACHE = {}
def _wash_mask(slug, snapshot=None):
    """Mask isi (fill) polity slug, 3840x2160 bool; None bila tak ada file mask.
    Cache 1x. Dipakai _dyn_specs_union (v10): label tidak boleh di atas wash
    polity lain. snapshot: mask per-snapshot fast-forward."""
    key = (slug, snapshot)
    if key not in _WASH_MASK_CACHE:
        import numpy as _np
        p = _mask_path(slug, snapshot)
        if os.path.exists(p):
            _WASH_MASK_CACHE[key] = _np.asarray(Image.open(p).convert('L')) > 0
        else:
            _WASH_MASK_CACHE[key] = None
    return _WASH_MASK_CACHE[key]


def _box_kena_wash(box, slugs):
    """True bila kotak (base) menyentuh piksel wash salah satu slug.
    Entri slugs: slug atau (slug, snapshot)."""
    if not slugs:
        return False
    x0, y0 = max(0, int(box[0])), max(0, int(box[1]))
    x1, y1 = min(3840, int(box[2]) + 1), min(2160, int(box[3]) + 1)
    if x1 <= x0 or y1 <= y0:
        return False
    for s in slugs:
        m = _wash_mask(*s) if isinstance(s, tuple) else _wash_mask(s)
        if m is not None and m[y0:y1, x0:x1].any():
            return True
    return False


def _dyn_specs_union():
    """Spec label dinamis untuk SEMUA polity SH013-SH030, ditempatkan BERSAMA
    dalam satu pass (bukan per shot): tiap polity memakai satu spec konsisten
    di semua shot-nya. Per-shot terpisah membuat dua label yang anchor-nya
    berdekatan (France/Champagne) ditempatkan tanpa saling cek -> menumpuk.
    v10 (Opus review asli S1 v9 Temuan 1, 2026-12-12): penempatan label
    ber-leader TIDAK BOLEH jatuh di atas wash polity lain (mask isi dari
    shot-shot label itu, di luar slug label sendiri); bila tak ada penempatan
    bebas, label DISEMBUNYIKAN (lebih aman daripada salah tunjuk). Entri
    manifest boleh menyatakan arah_utama [dx, dy] (mis. ke laut) — arah itu
    dicoba dulu di semua mult sebelum urutan baku."""
    if not AK._DYN_OK:
        return {}
    first = {}
    for sh in SHOTS:
        for e in AK.DYN_MANIFEST['entri']:
            if e['shot'] == sh['id'] and e.get('tampil', True):
                first.setdefault(e['polity'], e)
    # wash polity lain per polity (dari mt.k shot-shot label itu, k>0)
    wash_lain = {}
    for pol, e0 in first.items():
        own = e0.get('slug')
        ws = set()
        for sh in SHOTS:
            if any(e['shot'] == sh['id'] and e['polity'] == pol
                   and e.get('tampil', True) for e in AK.DYN_MANIFEST['entri']):
                mt_sh = sh.get('mt') or {}
                snap_sh = mt_sh.get('wash_snapshot') or {}
                for s, k in (mt_sh.get('k') or {}).items():
                    if k > 0 and s != own:
                        ws.add((s, int(snap_sh[s])) if s in snap_sh else s)
        wash_lain[pol] = ws
    out, placed = {}, []
    for e in sorted(first.values(), key=lambda k: (k['x'], k['y'])):
        label = e['label']
        x, y = e['x'], e['y']
        lx, ly = x, y
        if e.get('spec_x') is not None:
            # Override tercatat di plan/manifest (S3 v2): posisi gambar
            # eksplisit + leader ke jangkar centroid. Dipakai bila posisi
            # centroid sejajar marker sehingga leader lembar fakta
            # horizontal memotong inti label (Khmer/KoJ) atau label baked
            # sembunyi padahal VO menyebutnya (Khwarezmid). Tanpa
            # pencarian wash: posisi adalah keputusan tercatat beralasan,
            # bukan hasil resolver; gerbang label dinamis tetap mengukur
            # keterlihatannya per frame.
            lx, ly = e['spec_x'], e['spec_y']
        elif e.get('leader_line'):
            ok = None
            _dirs = [[tuple(e['arah_utama'])]] if e.get('arah_utama') else []
            _dirs.append(AK.DYN_DIRS)
            for _dl in _dirs:
                for mult in (2, 3, 4, 5, 6):
                    for dx, dy in _dl:
                        n_ = math.hypot(dx, dy)
                        cx = x + dx / n_ * mult * AK.DYN_FONT_PX * 1.5
                        cy = y + dy / n_ * mult * AK.DYN_FONT_PX
                        nb = AK._dyn_box(cx, cy, label)
                        if not any(AK._dyn_overlap(nb, bb) for bb in AK.BAKED_BOXES) \
                                and not any(AK._dyn_overlap(nb, pb) for pb in placed) \
                                and not _box_kena_wash(nb, wash_lain[e['polity']]):
                            ok = (cx, cy)
                            break
                    if ok:
                        break
                if ok:
                    break
            if ok:
                lx, ly = ok
            else:
                print('  WARN label dinamis %s: tidak ada penempatan bebas wash '
                      '(disembunyikan, v10)' % e['polity'], flush=True)
                continue
        placed.append(AK._dyn_box(lx, ly, label))
        out[e['polity']] = dict(label=label, x=lx, y=ly, x_ref=x, y_ref=y,
                                leader_line=bool(e.get('leader_line')),
                                slug=e.get('slug'))
    return out


DYN_SPECS = {}       # polity -> spec (satu, konsisten di semua shot)
DYN_INTERVALS = []   # (polity, spec, t_in, t_out) — label tampil selama shot-shot berurutan
def build_dyn_intervals():
    global DYN_SPECS
    DYN_SPECS = _dyn_specs_union()
    by_polity = {}
    for sh in SHOTS:
        for e in AK.DYN_MANIFEST['entri']:
            if e['shot'] == sh['id'] and e.get('tampil', True):
                by_polity.setdefault(e['polity'], []).append(
                    (sh['t_mulai_s'], sh['t_selesai_s']))
    for pol, lst in by_polity.items():
        if pol not in DYN_SPECS:
            # v10: label disembunyikan (tak ada penempatan bebas wash) — jangan
            # buat intervalnya; gerbang label dinamis tidak menuntutnya.
            print('  WARN label dinamis %s: tanpa spec (disembunyikan, v10)' % pol,
                  flush=True)
            continue
        lst.sort()
        t0, t1 = lst[0]
        for s0, s1 in lst[1:]:
            if s0 <= t1 + 0.01:
                t1 = max(t1, s1)
            else:
                DYN_INTERVALS.append((pol, DYN_SPECS[pol], t0, min(t1, T_END)))
                t0, t1 = s0, s1
        DYN_INTERVALS.append((pol, DYN_SPECS[pol], t0, min(t1, T_END)))
    # Fase B 2026-12-11 (b): interval label prolog (Venice/Pisa) tidak boleh
    # mulai SEBELUM pin keluarganya masuk — frame() baru menggambar label
    # prolog itu dari PIN_IN_PLAN (fade bersama pin), sementara interval yang
    # mulai di awal shot membuat gerbang (b) menuntut label tampil di
    # [t0, PIN_IN_PLAN) padahal label itu belum digambar (kasus nyata: Venice
    # SH009 f1669 t=55,63, interval mulai 54,13 padahal pin A masuk 55,803;
    # Pisa SH011 f1958 t=65,27, interval mulai 63,77 padahal pin G masuk
    # 66,309). Interval yang seluruhnya sebelum pin masuk dibuang (label itu
    # memang tidak digambar di sana; gerbang (b) memeriksanya lewat jalur
    # prolog dari PIN_IN_PLAN).
    _PROLOG_FAM = {'Republic of Venice': 'A', 'Republic of Pisa': 'G'}
    _clamped = []
    for _pol, _spec, _t0, _t1 in DYN_INTERVALS:
        _fam = _PROLOG_FAM.get(_pol)
        if _fam is not None and _fam in PIN_IN_PLAN:
            _pin_in = PIN_IN_PLAN[_fam]
            if _t1 <= _pin_in:
                continue
            if _t0 < _pin_in:
                _t0 = _pin_in
        _clamped.append((_pol, _spec, _t0, min(_t1, T_END)))
    DYN_INTERVALS[:] = _clamped


# ------------------------------------------------------------------ kamera (keyframe)
def _cam_scale(zoom):
    return zoom * MAP_W / 3840.0


def _offset_centre(marker_ll, zoom):
    """Pusat kamera supaya marker tampil di (800,311) selama panel penuh (D1; Skipper
    2026-12-10 14:44). Batas tepi dunia (mockup v2 suplemen §S3): tepi kanan base tidak
    boleh masuk layar -> x_marker = max(800, RAIL_X − (3840 − x_node_base)·s)."""
    mx, my = M.geo(*marker_ll)
    s = _cam_scale(zoom)
    tx = max(PANEL_MARKER_XY[0], RAIL_X - (M.BASE.width - mx) * s)
    return (mx - (tx - MAP_W / 2) / s,
            my - (PANEL_MARKER_XY[1] - MAP_H / 2) / s)


def _jepit_tepi(cx, cy, zoom):
    """Jepit pusat kamera supaya pandangan tidak keluar base (6a opsi A)."""
    s = _cam_scale(zoom)
    hw, hh = MAP_W / 2 / s, MAP_H / 2 / s
    cx = min(max(cx, hw), M.BASE.width - hw) if hw * 2 <= M.BASE.width else M.BASE.width / 2
    cy = min(max(cy, hh), M.BASE.height - hh) if hh * 2 <= M.BASE.height else M.BASE.height / 2
    return cx, cy


def _pusat_dunia_berpanel(target_ll):
    """6a opsi A: pusat kamera zoom 1,1 untuk shot dunia ber-panel. Target = marker panel
    (bila ada) atau anchor; dibidik ke (800,311) lalu dijepit ke tepi base."""
    cx, cy = _offset_centre(target_ll, Z1_PANEL_ZOOM)
    return _jepit_tepi(cx, cy, Z1_PANEL_ZOOM)


def _shot_centre(shot):
    mt = shot.get('mt') or {}
    mk = (mt.get('marker') or [None])[0]
    if mk and mk.get('lokasi') in MARKER_LATLON:
        return M.geo(*MARKER_LATLON[mk['lokasi']])
    return (1920.0, 1080.0)


def _shot_panel(shot):
    ev = (shot.get('event') or {}).get('id')
    return PANEL_BY_EV.get(ev)


def _fase2_dari(sh):
    """(dari_s, tiba_s) transit fase 2 shot dua_beat (mt.kamera.fase, §5.1), atau
    None bila shot bukan dua fase / fase 2 mulai sebelum gerak fase 1 selesai
    (transit fase 2 menimpa ekor fase 1 — plan seperti itu belum didukung)."""
    km = (sh.get('mt') or {}).get('kamera') or {}
    fase = km.get('fase') or []
    if len(fase) < 2:
        return None
    f2 = fase[1]
    dari = f2.get('dari_s')
    tiba = f2.get('tiba_s') or (dari + f2.get('gerak_durasi_s', 2.0) if dari is not None else None)
    if dari is None or tiba is None or tiba <= dari:
        return None
    leg2_awal = km['mulai_s']
    if km.get('transit_z'):
        leg2_awal += km.get('transit_durasi_s', 0) + km.get('sapuan_tahan_dtk', 0)
    if dari <= leg2_awal:
        return None
    return dari, tiba


def _fase2_target(sh):
    """(dari_s, tiba_s, zoom, centre, transit_z) transit fase 2 (§5.1): dari pusat
    offset fase 1 ke pusat offset fase 2 — marker fase 2 di (800,311) seperti D1.
    None bila pusat fase 2 tak dikenal (bukan di MARKER_LATLON maupun dua_beat)."""
    f2d = _fase2_dari(sh)
    if f2d is None:
        return None
    dari, tiba = f2d
    km = (sh.get('mt') or {}).get('kamera') or {}
    f2 = (km.get('fase') or [])[1]
    ll = MARKER_LATLON.get(f2.get('pusat')) if f2.get('pusat') else None
    if ll is None:
        db = ((sh.get('event') or {}).get('dua_beat') or {}).get('marker_fase_2') or {}
        ll = MARKER_LATLON.get(db.get('lokasi'))
    if ll is None:
        return None
    zoom2 = f2.get('zoom') or km.get('zoom')
    return (dari, tiba, zoom2, _offset_centre(ll, zoom2),
            f2.get('transit_z') or km.get('transit_z') or zoom2)


def _kamera_awal():
    """(zoom, cx, cy, sumber) kamera frame pertama; lihat docstring modul
    (kamera_awal 2026-12-12). sumber = 'plan' (eksplisit), 'implisit'
    (shot pertama non-pilot gerak 0 zoom > 1,1), atau 'dunia' (bawaan lama
    persis). GAGAL keras bila kamera_awal eksplisit tidak sah / zoom-nya
    berselisih > 0,01 dari zoom awal yang dinyatakan plan shot pertama."""
    sh = SHOTS[0] if SHOTS else {}
    km = (sh.get('mt') or {}).get('kamera') or {}
    mentah = PLAN.get('kamera_awal')
    if mentah is not None and sh and PLAN.get('shots') \
            and sh.get('id') != PLAN['shots'][0].get('id'):
        # kamera_awal tingkat plan adalah keadaan awal PLAN, bukan awal
        # rentang parsial (MC_RENTANG): menerapkannya ke shot pertama
        # rentang bisa meloloskan pusat salah diam-diam bila zoom kebetulan
        # sama (review Opus 2026-12-12 penahan B). Abaikan + peringatan;
        # kamera_awal di mt.kamera shot itu sendiri tetap dihormati.
        print('  KAMERA-AWAL-DIABAIKAN: kamera_awal plan untuk shot pertama '
              'plan %s, rentang mulai %s — pakai kamera_awal mt.kamera shot '
              'itu bila memang dimaksudkan' % (PLAN['shots'][0].get('id'),
                                               sh.get('id')), flush=True)
        mentah = None
    if mentah is None:
        mentah = km.get('kamera_awal')
    if mentah is not None:
        try:
            if isinstance(mentah, dict):
                zoom, cx, cy = (float(mentah['zoom']), float(mentah['cx']),
                                float(mentah['cy']))
            else:
                zoom, cx, cy = (float(v) for v in mentah)
        except (KeyError, TypeError, ValueError) as e:
            raise RuntimeError(
                'BLOKIR kamera_awal: bentuk tidak sah %r — pakai '
                '{"zoom": z, "cx": cx, "cy": cy} atau [z, cx, cy] '
                '(cx/cy px base 4K dari cam_at frame terakhir segmen '
                'sebelumnya)' % (mentah,)) from e
        if not (math.isfinite(zoom) and math.isfinite(cx) and math.isfinite(cy)
                and 0 < zoom <= ZOOM_MAX
                and 0 <= cx <= M.BASE.width and 0 <= cy <= M.BASE.height):
            raise RuntimeError(
                'BLOKIR kamera_awal: (zoom=%r, cx=%r, cy=%r) di luar rentang '
                'sah (0 < zoom <= %.2f, pusat di dalam base %dx%d)'
                % (zoom, cx, cy, ZOOM_MAX, M.BASE.width, M.BASE.height))
        # Penjaga zoom nyata vs plan: zoom_dari = zoom awal kaki masuk;
        # tanpa zoom_dari, shot gerak 0 menyatakan zoom awalnya sendiri.
        zoom_plan = km.get('zoom_dari')
        if zoom_plan is None and not km.get('gerak_durasi_s', 0):
            zoom_plan = km.get('zoom')
        if zoom_plan is not None and abs(zoom - float(zoom_plan)) > 0.01:
            raise RuntimeError(
                'BLOKIR kamera_awal: zoom %.4f berselisih > 0,01 dari zoom '
                'awal plan shot pertama %s (%.4f) — kamera_awal harus '
                'keadaan akhir segmen sebelumnya yang sama dengan yang '
                'dinyatakan plan ini' % (zoom, sh.get('id'), float(zoom_plan)))
        return zoom, cx, cy, 'plan'
    if not PILOT and sh and not km.get('gerak_durasi_s', 0):
        zoom = km.get('zoom')
        zoom_dari = km.get('zoom_dari')
        if zoom is not None and float(zoom) > 1.1 and (
                zoom_dari is None or abs(float(zoom_dari) - float(zoom)) <= 0.01):
            zoom = float(zoom)
            p = _shot_panel(sh)
            if p and p['marker_ll'] and p['masuk'] <= sh['t_mulai_s'] + 0.5:
                # Panel sudah penuh di awal shot: marker di (800,311) D1,
                # sama seperti sesudah pan panel_in (lulus S2: pin Venesia
                # ±(800,311) pada cam_at(10) zoom 2,2).
                centre = _offset_centre(p['marker_ll'], zoom)
            else:
                centre = _shot_centre(sh)
            cx, cy = _jepit_tepi(centre[0], centre[1], zoom)
            return zoom, cx, cy, 'implisit'
    # Penjaga jalur dunia (review Opus 2026-12-12 penahan C): plan yang
    # menyatakan zoom_dari jauh dari zoom dunia tetapi tidak menyatakan
    # kamera_awal (S8: 2,2; S9: 1,0) mulai di dunia diam-diam — kontinuitas
    # antar-segmen putus dan render final tidak sah sampai plan diisi
    # kamera_awal dari cam_at frame terakhir segmen sebelumnya.
    zoom_dari = km.get('zoom_dari')
    if zoom_dari is not None and abs(float(zoom_dari) - WORLD_Z) > 0.01:
        print('  KAMERA-AWAL-BELUM-DINYATAKAN: shot pertama %s zoom_dari '
              '%.4f tetapi kamera mulai zoom dunia %.4f — isi kamera_awal '
              'plan dari cam_at frame terakhir segmen sebelumnya; render '
              'final TIDAK sah sebelum itu' % (sh.get('id'),
                                               float(zoom_dari), WORLD_Z),
              flush=True)
    return WORLD_Z, 1920.0, 1080.0, 'dunia'


def build_camera_keys():
    """Keyframe (t, zoom, cx, cy): gerak plan + pan panel (D1)."""
    _z0, _cx0, _cy0, _sumber0 = _kamera_awal()
    if _sumber0 != 'dunia':
        print('  KAMERA-AWAL (%s): zoom %.4f pusat (%.1f, %.1f)'
              % (_sumber0, _z0, _cx0, _cy0), flush=True)
    keys = [(0.0, _z0, _cx0, _cy0)]
    cur = (_z0, _cx0, _cy0)   # target kamera saat ini

    def cam_at_partial(t):
        # nilai kamera pada t dari keyframe yang sudah dibangun
        if t <= keys[0][0]:
            return keys[0][1:]
        for i in range(len(keys) - 1):
            t0, z0, x0, y0 = keys[i]
            t1, z1, x1, y1 = keys[i + 1]
            if t0 <= t < t1:
                if t1 == t0:
                    return (z1, x1, y1)
                p = AK.ease_io((t - t0) / (t1 - t0))
                return (z0 + (z1 - z0) * p, x0 + (x1 - x0) * p, y0 + (y1 - y0) * p)
        return keys[-1][1:]

    def move_to(t0, dur, zoom, cx, cy):
        nonlocal cur
        if dur <= 0:
            if keys[-1][0] < t0:
                keys.append((t0, zoom, cx, cy))
            else:
                keys[-1] = (t0, zoom, cx, cy)
        else:
            sv = cam_at_partial(t0)
            if keys[-1][0] < t0:
                keys.append((t0,) + sv)
            keys.append((t0 + dur, zoom, cx, cy))
        cur = (zoom, cx, cy)

    # instruksi diurutkan per waktu: (t, kind, data)
    ins = []
    for sh in SHOTS:
        km = (sh.get('mt') or {}).get('kamera') or {}
        if km.get('gerak_durasi_s', 0) > 0:
            ins.append((km['mulai_s'], 'shotmove', sh))
        if _fase2_dari(sh) is not None:     # §5.1: transit fase 2 sesudah panel tutup
            ins.append((_fase2_dari(sh)[0], 'fase2', sh))
    for p in PANELS:
        ins.append((p['masuk'], 'panel_in', p))
        if p['fase_peta'] > 0:
            ins.append((p['masuk'] + p['tahan'], 'panel_out', p))
    ins.sort(key=lambda x: x[0])
    for t0, kind, obj in ins:
        if t0 >= T_END:
            continue
        if kind == 'shotmove':
            sh = obj
            km = sh['mt']['kamera']
            zoom = km['zoom']
            centre = _shot_centre(sh)
            p = _shot_panel(sh)
            # S7: pusat offset (marker di (800,311) selama panel) dipakai bila panel
            # masuk di dalam jendela gerak kamera shot itu [mulai_s, akhir gerak] —
            # bukan hanya bila |masuk - mulai_s| < 0,5. Tanpa ini (SH026: masuk
            # 155,198 vs mulai 154,102) kamera berakhir di pusat sejati dan marker
            # tertinggal di balik lembar fakta sesudah transit.
            if p and p['marker_ll']:
                akhir_gerak = km['mulai_s'] + km.get('transit_durasi_s', 0) \
                    + km.get('sapuan_tahan_dtk', 0) + km.get('gerak_durasi_s', 0)
                if km['mulai_s'] - 0.5 <= p['masuk'] <= akhir_gerak + 0.5:
                    centre = _offset_centre(p['marker_ll'], zoom)
            # 6a opsi A: shot dunia (zoom <= 1,1) yang panelnya masuk di jendela gerak
            if p and zoom <= MODE_ZOOM_MAKS + 1e-6:
                akhir_gerak = km['mulai_s'] + km.get('transit_durasi_s', 0) \
                    + km.get('sapuan_tahan_dtk', 0) + km.get('gerak_durasi_s', 0)
                if km['mulai_s'] - 0.5 <= p['masuk'] <= akhir_gerak + 0.5:
                    zoom = Z1_PANEL_ZOOM
                    centre = _pusat_dunia_berpanel(p['marker_ll'] or CONST_LL)
            # S3 v2: target shotmove juga dijepit ke base di zoom-nya
            # (marker tepi tanpa panel_out tidak boleh meninggalkan strip
            # hitam); pusat dunia/transit tidak berubah oleh jepitan ini.
            centre = _jepit_tepi(centre[0], centre[1], zoom)
            # §5.1: shot dua fase — gerak fase 1 DIPOTONG di dari_s fase 2 (panel
            # tutup); kamera tiba di pusat offset fase 1 tepat saat transit fase 2
            # mulai, bukan di akhir gerak penuh plan (SH011: 66,914, bukan 67,658).
            f2d = _fase2_dari(sh)
            dari = f2d[0] if f2d else None
            if km.get('transit_z'):
                tz, td, th = km['transit_z'], km['transit_durasi_s'], km['sapuan_tahan_dtk']
                move_to(t0, td, tz, 1920.0, 1080.0)
                if dari is not None:
                    move_to(t0 + td + th, dari - (t0 + td + th), zoom, centre[0], centre[1])
                else:
                    move_to(t0 + td + th, km['gerak_durasi_s'], zoom, centre[0], centre[1])
            else:
                if dari is not None:
                    move_to(t0, dari - t0, zoom, centre[0], centre[1])
                else:
                    move_to(t0, km['gerak_durasi_s'], zoom, centre[0], centre[1])
        elif kind == 'fase2':
            # §5.1: transit fase 2 — tarik ke dunia (transit_z) lalu dorong ke pusat
            # fase 2, masing-masing setengah gerak_durasi_s fase 2, tiba di tiba_s.
            # (Pola yang sama dengan shotmove bertansit_z; di sini totalnya HARUS
            # gerak_durasi_s fase 2, bukan transit + gerak, supaya tiba_s terpenuhi.)
            sh = obj
            tgt = _fase2_target(sh)
            if tgt is not None:
                dari, tiba, zoom2, centre2, tz2 = tgt
                f2 = (sh['mt']['kamera'].get('fase') or [])[1]
                if f2.get('transit_z') is None and 'transit_z' in f2:
                    # aturan zoom baru: pan lurus zoom tetap, tanpa
                    # singgah pusat dunia (transit_z null eksplisit di plan)
                    move_to(dari, tiba - dari, zoom2, centre2[0], centre2[1])
                else:
                    setengah = (tiba - dari) / 2.0
                    move_to(dari, setengah, tz2, 1920.0, 1080.0)
                    move_to(dari + setengah, setengah, zoom2,
                            centre2[0], centre2[1])
        elif kind == 'panel_in':
            p = obj
            if cur[0] <= MODE_ZOOM_MAKS + 1e-6:      # 6a opsi A: panel di tampilan dunia
                tgt = _pusat_dunia_berpanel(p['marker_ll'] or CONST_LL)
                if abs(cur[0] - Z1_PANEL_ZOOM) > 1e-6 or \
                        math.hypot(tgt[0] - cur[1], tgt[1] - cur[2]) > 1.0:
                    move_to(t0, CARD_PAN_S, Z1_PANEL_ZOOM, tgt[0], tgt[1])
                continue
            if not p['marker_ll']:
                continue
            tgt = _offset_centre(p['marker_ll'], cur[0])
            if math.hypot(tgt[0] - cur[1], tgt[1] - cur[2]) > 1.0:
                move_to(t0, CARD_PAN_S, cur[0], tgt[0], tgt[1])
        elif kind == 'panel_out':
            p = obj
            if not p['marker_ll']:
                continue
            tgt = M.geo(*p['marker_ll'])
            # S3 v2 (Opus review v1 penahan 3): jepit tepi di SEMUA zoom,
            # bukan hanya tampilan dunia. Panel mengecil memusatkan kamera
            # ke marker; marker timur (Champa x base 3020, zoom 2,2)
            # membuat pandangan keluar base -> strip hitam 30-33 px di
            # kanan peta sampai akhir segmen. Marker bergeser ~33 px ke
            # kanan di layar, strip hilang.
            tgt = _jepit_tepi(tgt[0], tgt[1], cur[0])
            if math.hypot(tgt[0] - cur[1], tgt[1] - cur[2]) > 1.0:
                move_to(t0, PANEL_SHRINK_S, cur[0], tgt[0], tgt[1])
    if not PILOT:
        keys = _jepit_teks_bawaan(keys)
    return keys


# --- margin aman kamera untuk teks bawaan raster (opsi (ii) Opus T4; 2026-12-11) ---
# Label samudra "ATLANTIC" ter-bake di peta dasar (produksi-1204/peta/
# peta-dunia-1204-plain-v4.png; piksel sama di map-collage/img/base4k.png),
# huruf ber-spasi x 1424-1656, y 816-839, tepat di bawah garis putus-putus
# Tropik Cancer. Bila tepi kiri crop kamera jatuh DI DALAM kata itu, huruf
# terakhir "C" tampil sendirian di tepi frame (segmen-01: SH007/SH008/SH011
# tepi 1647 — "C" tinggal ~6 px; SH016-SH024 tepi 1625 — "C" utuh tanpa kata).
# Geser label di raster DITOLAK (terbukti tak ada penempatan aman: ke barat
# menabrak tepi kiri shot panel Kairo 1368; ke timur menabrak daratan Afrika
# x>=1834 pada y yang sama; celah antar-huruf 12-15 px terlalu sempit untuk
# drift kamera). Hapus huruf DITOLAK (kata utuh + benar di tampilan dunia Z1).
# Perbaikan: geser keyframe kamera ke timur secukupnya supaya kata itu utuh
# keluar dari frame (tepi kiri = x1 kata + margin). Hanya keyframe yang tepi
# kirinya jatuh di dalam kotak kata DAN rentang-y frame mencakup kata itu;
# keyframe transit (tengah dunia) tidak tersentuh. NON-PILOT saja — pilot
# punya 5 keyframe yang sama-sama memotong kata itu (le 1435,9/1624,8/1647,0)
# dan frame pilot TIDAK BOLEH berubah; segmen/30s dicek regresi probe.
# Drift zoom (D4, +0,56% maks) hanya menggeser tepi ke timur — margin aman.
# Kompas: TIDAK ada potongan menetap di v3 (mawar utuh di SH004/SH012/SH013,
# tak tampak di shot lain saat kamera diam) — hanya sapuan transit; tanpa aturan.
BAKED_ATLANTIC = (1424, 816, 1656, 839)   # (x0, y0, x1, y1) px base 4K
BAKED_MARGIN_PX = 4


def _jepit_teks_bawaan(keys):
    """Geser keyframe kamera (non-pilot) supaya tepi kiri/kanan crop tidak
    memotong label bawaan raster BAKED_ATLANTIC. Kembalikan kunci baru."""
    out = []
    for (t, z, cx, cy) in keys:
        s = z * MAP_W / M.BASE.width
        le, re_ = cx - MAP_W / 2 / s, cx + MAP_W / 2 / s
        tp, bt = cy - MAP_H / 2 / s, cy + MAP_H / 2 / s
        x0, y0, x1, y1 = BAKED_ATLANTIC
        if tp < y1 and bt > y0:      # frame mencakup baris label itu
            if x0 < le < x1:        # tepi kiri memotong kata -> geser timur
                cx = cx + (x1 + BAKED_MARGIN_PX - le)
                print('  JEPIT-TEKS: t=%.3f tepi kiri %.1f -> %.1f (cx %.1f)' % (t, le, x1 + BAKED_MARGIN_PX, cx), flush=True)
            elif x0 < re_ < x1:     # tepi kanan memotong kata -> geser barat
                cx = cx - (re_ - (x0 - BAKED_MARGIN_PX))
                print('  JEPIT-TEKS: t=%.3f tepi kanan %.1f -> %.1f (cx %.1f)' % (t, re_, x0 - BAKED_MARGIN_PX, cx), flush=True)
        out.append((t, z, cx, cy))
    return out


CAM_KEYS = None


def cam_at(t):
    keys = CAM_KEYS
    if t <= keys[0][0]:
        return keys[0][1:]
    for i in range(len(keys) - 1):
        t0, z0, x0, y0 = keys[i]
        t1, z1, x1, y1 = keys[i + 1]
        if t0 <= t < t1:
            if t1 == t0:
                return (z1, x1, y1)
            p = AK.ease_io((t - t0) / (t1 - t0))
            return (z0 + (z1 - z0) * p, x0 + (x1 - x0) * p, y0 + (y1 - y0) * p)
    return keys[-1][1:]


def shot_at(t):
    for sh in SHOTS:
        if sh['t_mulai_s'] <= t < sh['t_selesai_s']:
            return sh
    return SHOTS[-1]

# ------------------------------------------------------------------ kartu + rail
CARDS = {}          # ev -> card image ; 'prolog' -> kartu prolog v5
CARD_IN = {}        # ev -> t_in kartu (shot pertama event + onset)


def build_cards():
    # non-pilot tanpa prolog roll-call: tidak ada kartu prolog (kartu kosong 1x1)
    CARDS['prolog'] = AK.CARDS['prolog'] if PROLOG_ROLLCALL else Image.new('RGBA', (1, 1), (0, 0, 0, 0))
    seen = {}
    for sh in SHOTS:
        ev = (sh.get('event') or {}).get('id')
        if ev and ev not in seen:
            seen[ev] = sh['t_mulai_s'] + sh['onset_s']
            info = EV_INFO[ev]
            CARDS[ev] = m3.card_with_family(info['ticker'], [info['judul']],
                                            info['fam'], 43 + len(seen))
    CARD_IN.update(seen)


def card_at(t):
    """(gambar kartu, t_in, t_out) yang tampil pada t — prolog lalu per event.
    Fase B 2026-12-11 (cek_rel 5, Opus review v7): kartu DIKOSONGKAN selama shot
    PUTAR (rewind, mis. SH013 "go back six years") — kartu basi event terakhir
    (ev_010 "New Numbers") tidak boleh menggantung sementara rel menunjukkan
    pointer PROLOG dan narasi sudah kembali ke 1198 (aturan: kartu basi
    dikosongkan di shot montase-putar/rewind). Kartu prolog = gambar 1x1 kosong,
    jadi tidak ada yang ditempel dan kotak kartu keluar dari _kotak_penutup
    (syarat lebar > 1 px). Shot montase biasa (mis. SH012 PROLOG) tidak
    tersentuh — kartunya konsisten dengan rel (tanpa pelanggaran)."""
    sh = shot_at(t)
    if (sh.get('bab') or '') == 'PUTAR':
        return 'prolog', sh['t_mulai_s'], sh['t_selesai_s']
    cur, t_in = 'prolog', 0.2
    for ev, tin in sorted(CARD_IN.items(), key=lambda kv: kv[1]):
        if tin <= t:
            cur, t_in = ev, tin
        else:
            break
    nxt = [tin for tin in sorted(CARD_IN.values()) if tin > t_in]
    t_out = min(nxt) if nxt else T_END
    return cur, t_in, t_out


# --- jadwal prolog dari timeline plan (bukan timeline v5) ---
def _plan_word_t(line_id, word):
    sh = next(s for s in SHOTS if line_id in s['baris'])
    if word is None:
        return sh['t_mulai_s'] + sh['onset_s']
    txt = AK.TEXT[line_id]
    return sh['t_mulai_s'] + sh['onset_s'] + (txt.index(word) / len(txt)) * sh['durasi_wav_dtk']


def _pin_dari_plan():
    """Jadwal pin keluarga dari mt.pin_keluarga plan non-pilot (ronde 1 segmen-01,
    map-collage-events §5.2): t_in pin = slap_s tag-nya bila ada (K17: perkiraan),
    bila tidak t_mulai shot pertama pin itu nyala; denyut = t_mulai + onset shot
    yang mendenyutkannya; akhir prolog pin = t_mulai SH013; anchor = onset shot
    PROLOG pertama (K11: pilot = onset S004 — anchor TIDAK sejak frame 0, supaya
    tidak tampil selama hook LOMPAT-MAJU seperti pilot). Pin E disembunyikan sejak
    panel masuk shot pertama SESUDAH shot E nyala yang marker aktifnya steppe
    (pilot: SH010, panel masuk 49,05 — persis konstanta lama; segmen: tak ada shot
    begitu, E tampil sampai akhir prolog). None bila plan tak ber-pin / tanpa SH013."""
    pin_in, pulses = {}, {}
    for sh in SHOTS:
        pk = (sh.get('mt') or {}).get('pin_keluarga') or {}
        for fam in pk.get('nyala') or []:
            pin_in.setdefault(fam, sh['t_mulai_s'])
        for fam in pk.get('denyut') or []:
            pulses.setdefault((fam, sh['id']), sh['t_mulai_s'] + sh.get('onset_s', 0.0))
    for sh in SHOTS:                # slap_s tag mengalahkan t_mulai shot nyala pertama
        pk = (sh.get('mt') or {}).get('pin_keluarga') or {}
        for tg in pk.get('tag') or []:
            if tg.get('pin') in pin_in and tg.get('slap_s') is not None:
                pin_in[tg['pin']] = float(tg['slap_s'])
    if not pin_in or 'SH013' not in SHOT_BY_ID:
        return None
    prolog = [s for s in SHOTS if s.get('bab') == 'PROLOG']
    if prolog:
        pertama = min(prolog, key=lambda s: s['t_mulai_s'])
        anchor = pertama['t_mulai_s'] + pertama.get('onset_s', 0.0)
    else:
        anchor = 0.0
    e_shot = next((s for s in SHOTS
                   if 'E' in (((s.get('mt') or {}).get('pin_keluarga') or {}).get('nyala') or [])),
                  None)
    e_hide = None
    if e_shot is not None:
        for s in SHOTS:
            if s['t_mulai_s'] <= e_shot['t_mulai_s']:
                continue
            mk = ((s.get('mt') or {}).get('marker') or [{}])[0]
            if mk.get('lokasi') == 'the steppe':
                p = (s.get('event') or {}).get('panel') or {}
                e_hide = p.get('masuk_s_aktual') or p.get('masuk_s') or s['t_mulai_s']
                break
    return dict(pin_in=pin_in,
                pulses=[(fam, t) for (fam, _sid), t in sorted(pulses.items(), key=lambda kv: kv[1])],
                prolog_end=SHOT_BY_ID['SH013']['t_mulai_s'], anchor_in=anchor,
                e_hide_t=e_hide)


_PIN_PLAN = None if PROLOG_ROLLCALL else _pin_dari_plan()
if PROLOG_ROLLCALL:
    PIN_IN_PLAN = {fam: _plan_word_t(lid, w) for fam, (lid, w) in AK.PIN_T.items()}
    PULSES_PLAN = [(fam, _plan_word_t(lid, w)) for fam, lid, w in AK.PULSE_T]
    PULSES_PLAN += [(fam, _plan_word_t('S012', None)) for fam in 'ABCDEFG']
    ANCHOR_IN_PLAN = _plan_word_t('S004', None)
    E_PIN_HIDE_T = 49.05           # panel masuk SH010 (marker steppe aktif pertama sesudah S006)
elif _PIN_PLAN is not None:        # plan non-pilot ber-pin (§5.2): jadwal dari plan
    PIN_IN_PLAN = _PIN_PLAN['pin_in']
    PULSES_PLAN = _PIN_PLAN['pulses']
    PROLOG_END = _PIN_PLAN['prolog_end']
    ANCHOR_IN_PLAN = _PIN_PLAN['anchor_in']
    E_PIN_HIDE_T = _PIN_PLAN['e_hide_t']
else:                               # non-pilot tanpa pin: tanpa roll-call; anchor K11 sejak frame 0
    PIN_IN_PLAN, PULSES_PLAN, ANCHOR_IN_PLAN = {}, [], 0.0
    E_PIN_HIDE_T = None


# ------------------------------------------------------------------ rel v6.5 (plan PENUH)
MODE_ZOOM_MAKS = 1.1               # Z1
MODE_RANGKAIAN_MIN_S = 4.0         # DIPUTUSKAN Skipper 2026-12-10 15:15
XFADE_S = 0.4                      # crossfade isi rel, SELESAI tepat di t_mulai_s mode baru

EV_FULL = {}                       # ev_id -> {date, judul, fam, kind, year, kb, lm}
for _s in ALL_SHOTS:
    _ev = _s.get('event') or {}
    if not _ev or _ev['id'] in EV_FULL:
        continue
    _rel = _ev.get('rel') or {}
    _mk = ((_s.get('mt') or {}).get('marker') or [{}])[0]
    EV_FULL[_ev['id']] = dict(
        date=_rel.get('tanggal') or _ev.get('ticker') or '',
        judul=_rel.get('teks') or (_ev.get('panel') or {}).get('judul') or '',
        fam=_rel.get('keluarga') or _ev.get('keluarga') or '-',
        kind=_mk.get('jenis', 'other'),
        year=rail2.tahun_cerita(_ev),
        kb=bool(_rel.get('kilas_balik', False)),
        lm=bool(_rel.get('lompat_maju', False)))


def _hitung_mode_runs(shots):
    """Rangkaian Z1 berturut-turut. Durasi diukur t_selesai_s terakhir − t_mulai_s
    pertama (sama dengan ukur mockup §9 (vi): 24 pergantian, SH112 3,907 < 4,0).
    Batas akhir = t_mulai_s shot PERTAMA mode baru (kunci v6.5, review T13)."""
    runs, cur = [], []
    for s in shots:
        z = ((s.get('mt') or {}).get('kamera') or {}).get('zoom')
        if z is not None and z <= MODE_ZOOM_MAKS:
            cur.append(s)
        elif cur:
            runs.append(cur); cur = []
    if cur:
        runs.append(cur)
    nxt = {a['id']: b['t_mulai_s'] for a, b in zip(shots, shots[1:])}
    out = []
    for r in runs:
        t0 = r[0]['t_mulai_s']
        if r[-1]['t_selesai_s'] - t0 >= MODE_RANGKAIAN_MIN_S:
            out.append((t0, nxt.get(r[-1]['id'], r[-1]['t_selesai_s']), r[0]['id'], r[-1]['id']))
    return out


MODE_OUT_RUNS = _hitung_mode_runs(ALL_SHOTS)
_T_EP = ALL_SHOTS[-1]['t_selesai_s']
MODE_SWITCHES = sorted([(a, 'out', s0) for a, _b, s0, _s1 in MODE_OUT_RUNS if a > 0] +
                       [(b, 'in', s1) for _a, b, _s0, s1 in MODE_OUT_RUNS if b < _T_EP])


def rail_mode_at(t):
    return 'out' if any(a <= t < b for a, b, _s0, _s1 in MODE_OUT_RUNS) else 'in'


def _switch_dalam_jendela(t):
    for ts, baru, _sid in MODE_SWITCHES:
        if ts - XFADE_S <= t < ts:
            return ts, baru
    return None


def kini_at(t):
    """Tahun kini cerita (map-timeline §4): beat aktif TERAKHIR bukan kilas_balik, bukan
    lompat_maju, tahun ≥ 1198 — 'beat terakhir', bukan 'maks-sejauh-ini' (Skipper 15:53)."""
    kini = None
    for s in ALL_SHOTS:
        if s['t_mulai_s'] > t:
            break
        e = EV_FULL.get(((s.get('mt') or {}).get('rel') or {}).get('aktif'))
        if e and not e['kb'] and not e['lm'] and e['year'] is not None and e['year'] >= 1198:
            kini = e['year']
    return kini


def hist_at(t):
    """Riwayat mt.rel.aktif ≤ t (unik, urutan tampil pertama) — sumber titik jalur."""
    seen, out = set(), []
    for s in ALL_SHOTS:
        if s['t_mulai_s'] > t:
            break
        a = ((s.get('mt') or {}).get('rel') or {}).get('aktif')
        if a and a not in seen and a in EV_FULL:
            seen.add(a)
            e = EV_FULL[a]
            out.append((a, e['date'], e['judul'], e['fam'], e['kind'], e['kb'], e['year']))
    return out


def shot_at_full(t):
    for s in ALL_SHOTS:
        if s['t_mulai_s'] <= t < s['t_selesai_s']:
            return s
    return ALL_SHOTS[-1]


def rows_for_full(t):
    sh = shot_at_full(t)
    rel = (sh.get('mt') or {}).get('rel') or {}
    rows = []
    for eid in rel.get('tampil', []):
        e = EV_FULL.get(eid)
        if e:
            rows.append((e['date'], e['judul'], e['fam'], e['kind']) + (('kilas_balik',) if e['kb'] else ()))
    if not rows:
        rows = [('1198–1210', 'PROLOGUE', '-', 'other')]
    aktif = rel.get('aktif')
    e = EV_FULL.get(aktif)
    if e and len(rows) > 1:
        for i, r in enumerate(rows):
            if (r[0], r[1]) == (e['date'], e['judul']):
                rows.append(rows.pop(i))          # S8: aktif SELALU slot bawah
                break
    return rows, kini_at(t), hist_at(t), aktif


def rail_rows_at(t):
    """(rows, kini, hist, aktif). Prolog = roll-call (AK.PIN_T) + kini sapuan 1198→1204
    (warisan v5). SH013+ = mt.rel.tampil dari plan PENUH (bukan SHOTS[:30]; T19).
    Plan non-pilot ber-pin (§5.2, ronde 1): baris + riwayat tetap dari plan
    (mt.rel.tampil) — prolog segmen memuat event, jadi baris roll-call akan
    mematahkan cek_rel (1) (pilot sendiri GAGAL (1) 17x di SH009–SH012, terukur
    2026-12-11) dan (8) di rentang mode-out SH004/SH012 (roll-call mengembalikan
    hist=[] sementara harap_ids={ev_001}); hanya kini yang memakai sapuan prolog,
    supaya kepala rel + gerbang (7) sepakat. Bila Skipper menghendaki rel prolog
    segmen menampilkan roll-call seperti pilot, itu keputusan desain + gerbang —
    bukan perubahan diam-diam di sini."""
    if t < PROLOG_END:
        if PROLOG_ROLLCALL:
            rows = [('1198–1210', 'PROLOGUE', '-', 'other')]
            for fam in sorted(AK.PIN_LINE, key=lambda f: PIN_IN_PLAN[f]):
                if PIN_IN_PLAN[fam] <= t:
                    rows.append(('', AK.PIN_PLACE[fam].upper(), fam, 'other'))
            return rows, 1198.0 + 6.0 * min(t / PROLOG_END, 1.0), [], None
        rows, _k, hist, aktif = rows_for_full(t)
        return rows, 1198.0 + 6.0 * min(t / PROLOG_END, 1.0), hist, aktif
    return rows_for_full(t)


RAIL_STATE = {}                    # dibaca cek_rel butir (6)–(10) sesudah render frame

# ---- gerak rel (E6-i; v6.5 rel.langkah/entri_baru/event_rapat) ----
LANGKAH_PX = 44
LANGKAH_S = 0.4                    # 12 frame, ease-out cubic, lalu diam
RAPAT_S = 0.5                      # event rapat: n x 44 px dalam 500 ms
FADE_IN_FRAME = 3                  # entri baru fade-in mulai frame ke-3 sesudah langkah
# Cue langkah = t_mulai_s shot (saat rel.tampil plan berganti) atau saat pin roll-call prolog
# masuk. (Spesifikasi E6-i menyebut t_mulai_s + onset_s; dipakai t_mulai_s supaya slot aktif
# tetap = event panel/kartu yang tampil sejak panel masuk onset −0,2 dtk — cek_rel butir (1) —
# dan langkah tidak pernah jatuh di jendela crossfade [t−0,4, t).)
_CUES = sorted(set([s['t_mulai_s'] for s in ALL_SHOTS] + [v for v in PIN_IN_PLAN.values()]))


def _ease_out_cubic(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def rail_anim_at(t):
    """Keadaan gerak rel pada t: dict anim untuk rail2.rail_fam, atau None bila diam."""
    import bisect
    i = bisect.bisect_right(_CUES, t) - 1
    if i < 0:
        return None
    tc = _CUES[i]
    if t - tc >= RAPAT_S or tc <= 0:
        return None
    lama, baru = rail_rows_at(tc - 1e-4), rail_rows_at(tc)
    r0, r1 = lama[0], baru[0]
    if [tuple(r[:2]) for r in r0] == [tuple(r[:2]) for r in r1]:
        return None
    k0 = {tuple(r[:2]) for r in r0}
    n = sum(1 for r in r1 if tuple(r[:2]) not in k0)
    dur = LANGKAH_S if n <= 1 else RAPAT_S
    if t - tc >= dur:
        return None
    p = (t - tc) / dur
    geser = LANGKAH_PX * min(n, 12) * (1 - _ease_out_cubic(p))
    slot_ganti = tuple(r0[-1][:2]) != tuple(r1[-1][:2])
    f = (t - tc) * FPS
    a_lama = max(0.0, 1 - f / FADE_IN_FRAME) if slot_ganti else 0.0
    a_baru = min(1.0, max(0.0, (f - FADE_IN_FRAME) / (dur * FPS - FADE_IN_FRAME))) if slot_ganti else 1.0
    return dict(cue=tc, n=n, p=p, geser_y=geser, slot_lama=r0[-1] if slot_ganti else None,
                a_lama=a_lama, a_baru=a_baru, kepala_lama=(r0[-1][2], lama[1]),
                p_kepala=min(1.0, (t - tc) / LANGKAH_S))


def rail_layer(c, t):
    """Rel v6.5 + crossfade mode 400 ms yang SELESAI tepat di t_mulai_s shot pertama
    mode baru. Isi rel (rows/kini/hist) dibekukan di jendela; hanya kolom rel diblend.
    Gerak langkah 44 px/400 ms + slot fade + crossfade kepala (E6-i) hanya di luar jendela."""
    rows, kini, hist, aktif = rail_rows_at(t)
    kw = dict(hist=hist, aktif=aktif, pins=PIN_IN_PLAN, t_waktu=t)
    mode = rail_mode_at(t)
    sw = _switch_dalam_jendela(t)
    anim = None if sw else rail_anim_at(t)
    a = c.copy()
    st = rail2.rail_fam(a, rows, kini, 'v6.5', mode=mode, anim=anim, **kw)
    RAIL_STATE.clear()
    RAIL_STATE.update(t=t, mode=mode, mode_baru=None, p=1.0, rows=rows, kini=kini,
                      hist_ids=[h[0] for h in hist], stats=st,
                      langkah=None if not anim else dict(cue=anim['cue'], n=anim['n'], p=round(anim['p'], 3)))
    if sw:
        ts, baru = sw
        p = (t - (ts - XFADE_S)) / XFADE_S
        b = c.copy()
        st_b = rail2.rail_fam(b, rows, kini, 'v6.5', mode=baru, **kw)
        box = (RAIL_X, 0, W, MAP_H)
        a.paste(Image.blend(a.crop(box), b.crop(box), p), box[:2])
        RAIL_STATE.update(mode_baru=baru, p=p, stats_baru=st_b)
    return a


def build_prolog_tiles():
    """Pakai TILES v5, tapi t_in/t_out dari timeline plan (pilot: PIN_T; plan
    non-pilot ber-pin: mt.pin_keluarga, §5.2)."""
    AK.build()
    if PROLOG_ROLLCALL:
        for fam, d in AK.TILES.items():
            if d.get('kind') == 'pin':
                d['t_in'] = PIN_IN_PLAN[fam]
                d['t_out'] = PROLOG_END
        return
    if PIN_IN_PLAN:                 # plan ber-pin: jadwal dari plan
        for fam, d in AK.TILES.items():
            if d.get('kind') == 'pin' and fam in PIN_IN_PLAN:
                d['t_in'] = PIN_IN_PLAN[fam]
                d['t_out'] = PROLOG_END
        # Fase B 2026-12-11 (b): tag keluarga A dipindah ke BAWAH pin
        # (tag_off y -116 -> +24, x tetap -110). Layout cam0 menaruhnya di atas
        # pin, tetapi di kamera zoom prolog (SH009-SH012) tag itu menumpang
        # kotak label dinamis 'Venice' (tumpang s.d. 43 px) sehingga S1
        # menyembunyikan label itu; label berada di sisi berlawanan dari pin
        # (di atas), jadi di bawah pin tag tidak pernah menumpanginya
        # (terverifikasi probe: tanpa tumpang di semua sampel prolog 2-detikan,
        # dan tag tidak lagi terpotong tepi atas di t=61,8). Hanya jalur
        # non-pilot; pilot (PROLOG_ROLLCALL) tidak berubah.
        # REVISI v9 2026-12-11 (Fase B): +24 MENIMBULKAN dua regresi di v8 —
        # (1) tag menumpang loctag ev_008 (tumpang tinta 268 px, SH009 f1740,
        # cek_terpotong GAGAL); (2) tag tersembunyi di SH010-SH011 (6 pengukuran
        # cek_leader hilang, 87 vs 93 di v7). Sapuan tag_off 0,5 dtk sepanjang
        # masa hidup tag (44 sampel, kriteria: inti label + loctag + sembunyi +
        # Voronoi + pin) MEMBUKTIKAN tidak ada satu offset statis yang lolos
        # semua: celah antara label Venice (utara) dan pin hanya ~43 px
        # sedangkan tag 44 px (dy -72 menumpang label, dy -70 menumpang pin
        # 1-2 px); dy=-40 membersihkan loctag (cek_terpotong 2, sisa wart)
        # tetapi tag menutup pin sendiri sehingga leader tak terukur
        # (cek_leader 84/91 GAGAL); dy>=+32 gagal Voronoi/sembunyi. Karena itu
        # tag A TETAP di +24 dan tabrakan loctag diperbaiki DI RESOLVER:
        # _rects_konteks kini memasukkan kotak tag pin keluarga yang tampil
        # sebagai rintangan offset tag lokasi (lihat _rects_konteks).
        if 'A' in AK.TILES and AK.TILES['A'].get('kind') == 'pin':
            _ox_a, _oy_a = AK.TILES['A']['tag_off']
            AK.TILES['A']['tag_off'] = (_ox_a, 24.0)
        return
    # non-pilot tanpa pin: CAM0_S + aset AK saja; tile roll-call tidak dipakai


# ------------------------------------------------------------------ panel state
def panel_state(p, t):
    """Fase panel pada t: None | dict(phase, ...).
    v10 (Opus review asli S1 v9 Temuan 2, 2026-12-12): panel DITAHAN sampai panel
    berikut masuk bila celahnya kecil (<=0,1 dtk) — celah itu artefak pembulatan
    tahan_dtk ke 0,1 dtk di builder plan, bukan beat peta yang disengaja. Celah
    disengaja (>0,1 dtk, beat peta) TIDAK dijembatani. Panel yang ditahan
    tampil beku (phase 'full', alpha penuh, prog 1,0) sampai panel berikut masuk.
    """
    masuk, tahan_end = p['masuk'], p['masuk'] + p['tahan']
    tampil_end = p['masuk'] + p['tampil']
    _hold = False
    _nm = _PANEL_NEXT_MASUK.get(p['ev'])
    if _nm is not None and 0 < _nm - tampil_end <= 0.1:
        tampil_end = _nm
        _hold = True
    if t < masuk or t >= tampil_end:
        return None
    pieces = PANEL_PIECES[p['ev']]
    if t < tahan_end:
        return dict(phase='full', alpha=AK.piece_env(t, masuk,
                     tampil_end if p['fase_peta'] == 0 else None),
                    prog=(t - masuk) / max(p['tahan'], 0.01))
    if p['fase_peta'] > 0 and t < tahan_end + PANEL_SHRINK_S:
        return dict(phase='shrink', prog=(t - tahan_end) / PANEL_SHRINK_S)
    if p['fase_peta'] > 0:
        return dict(phase='clip',
                    alpha=AK.piece_env(t, tahan_end + PANEL_SHRINK_S, tampil_end))
    # Penahanan v10 (hanya bila _hold): fase_peta==0, t di [tahan_end,
    # tampil_end) — panel beku sampai panel berikut masuk.
    if _hold:
        return dict(phase='full', alpha=AK.piece_env(t, masuk, None), prog=1.0)
    return None


def _paint_full(p, prog):
    """Lukisan 360x302 + tepi sobek pada prog Ken Burns."""
    pieces = PANEL_PIECES[p['ev']]
    crop = _kb_crop(pieces['still'], p['gerak'], prog)
    piece = paper_piece(crop, 31 + zlib.crc32(p['ev'].encode()) % 50, edge=5, angle=PAINT_ANG)
    _cap_label_ai(piece, p)
    return piece


def _paint_frozen(p):
    """Lukisan pada akhir tahan (untuk transisi mengecil). TANPA label AI yang
    dicap ke potongan — label fase mengecil digambar sebagai overlay ukuran
    konstan di frame() (B2-a: label tidak ikut mengecil bersama kliping)."""
    pieces = PANEL_PIECES[p['ev']]
    crop = _kb_crop(pieces['still'], p['gerak'], 1.0)
    piece = paper_piece(crop, 31 + zlib.crc32(p['ev'].encode()) % 50, edge=5, angle=PAINT_ANG)
    return piece


# ------------------------------------------------------------------ tag BEKU (B1-c)
# Kotak layar tetap: panel kolase penuh + kartu kiri atas (rintangan tag).
# PANEL_BOX = kotak BURAM panel (lukisan + lembar fakta), diukur dari piece
# (Fase B 2026-12-11, T3 review Opus v6 segmen-01 v6): kotak lama
# (24,150,640,470) mengecil 28x26 px dari kenyataan — lembar fakta ditempel di
# FACT_XY=(384,164) sebagai paper_piece 304x352 (vis_bbox x+14..+282,
# y+13..+331) sehingga tepi buramnya mencapai x=666, y=495 (maks semua panel
# S1+S2: kanan 668, bawah 496); lukisan mencapai x=419, y=490. Resolver yang
# memakai kotak lama mengira tag THE STEPPE L(-24,-46) bersih dari panel
# (16 px), padahal lembar fakta menutup 90 px jejaknya di frame (cek_terpotong
# SH007 f1388/f1463). Kotak baru = maks terukur + 2 px (670,498). L.block
# anchor di frame() masih memakai literal lama — sengaja tidak diubah di sini
# (penempatan anchor tidak pernah ditandai gerbang; ubah terpisah bila perlu).
PANEL_BOX = (24, 150, 670, 498)
CARD_BOX = (14, 10, 450, 160)
_LOCTAG_OFF = {}        # (lokasi, tag) -> (dx, dy) offset layar beku dari marker
_LOCTAG_HIDDEN = set()  # (lokasi, tag) tanpa posisi lolos -> TERTUNDA-RINTANGAN
_LOCTAG_OFF_PANEL = {}  # (lokasi, tag, ev) -> offset beku PER PANEL; hanya bila
                        # tidak ada offset beku tunggal yang lolos di semua panel
                        # berkunci sama (Fase B 2026-12-11 v9: Venice)
_LOCTAG_HIDDEN_PANEL = set()  # (lokasi, tag, ev) tanpa posisi lolos per-panel
# kandidat offset sudut kiri-atas tag dari marker: (sisi, dx, dy)
#   R = kanan marker, L = kiri marker (dx - lebar tag), A = tengah (dx - lebar/2)
_LOCTAG_CANDS = [('R', 24, -46), ('R', 24, 8), ('L', -24, -46), ('L', -8, -46), ('L', -24, 8),
                  ('R', 24, -70), ('L', -24, -70), ('R', 24, 30), ('L', -24, 30),
                  ('A', 0, -70), ('A', 0, 24), ('R', 48, -46), ('L', -48, -46),
                  # 8 kandidat jauh (2026-12-11, rakit segmen-02 v2, temuan render v2
                  # parsial): klaster padat membuat 12 kandidat lama gagal SEMUA —
                  # Paris (Le Goulet 7 px, London/Châlus 36 px dari marker) dan Zara
                  # (Venice 21 px + anchor Konstantinopel 87 px) — tag disembunyikan
                  # (TERTUNDA-RINTANGAN 'tanpa posisi lolos'), padahal ruang kosong ada
                  # lebih jauh dari marker. Kandidat baru hanya dicoba sesudah 12 lama
                  # gagal, jadi tag lain tidak berubah. Terverifikasi debug_loctag:
                  # Zara LOLOS di R dy=-90 (juga A dy=54); Paris LOLOS di R dy=-90.
                  # ('L', -8, -46) (Fase B 2026-12-11, T3 Opus v6): nudge kanan untuk
                  # tag yang L(-24,-46)-nya menabrak tepi kanan panel yang baru
                  # dikoreksi (PANEL_BOX 670) — kasus nyata THE STEPPE ev_007:
                  # vis x0 656 -> 672, bersih 6 px dari tepi buram lembar fakta
                  # (666); tanpa kandidat ini semua 20 kandidat gagal (tag
                  # disembunyikan). Hanya dicoba sesudah L(-24,-46) gagal.
                  ('R', 24, -90), ('L', -24, -90),
                  ('A', 0, -90), ('A', 0, 54),
                  ('R', 24, 54), ('L', -24, 54),
                  ('R', 48, -70), ('L', -48, -70)]
# Kandidat jauh lapis kedua (S3 v2, BUGIA ev_030): HANYA dicoba bila 20
# kandidat di atas semua gagal, jadi offset tag yang sudah lolos tidak
# pernah berubah oleh daftar ini. BUGIA dikepung panel (barat), label
# Almohad (selatan marker), label baked Angevin (utara), dan pin Pisa
# (Voronoi timur laut); ruang kosong nyata ada di tenggara jauh
# R(48,30)/R(48,54) yang tidak ada di daftar lama.
_LOCTAG_CANDS_JAUH = [('R', 24, -6), ('L', -24, -6), ('R', 24, -14),
                      ('L', -24, -14), ('R', 24, -22),
                      ('L', -24, -22), ('R', 48, -22),
                      ('R', 48, 30), ('R', 48, 54), ('R', 72, -46),
                      ('R', 72, 8), ('R', 72, 30), ('L', -48, 30),
                      ('L', -48, 54), ('R', 24, 78), ('L', -24, 78),
                      ('A', 0, 78)]


def _rect_overlap(a, b, pad=0):
    return not (a[2] + pad <= b[0] or b[2] + pad <= a[0] or a[3] + pad <= b[1] or b[3] + pad <= a[1])


def _seg_hit_box(p0, p1, box):
    """True bila segmen p0->p1 menyentuh kotak box (Liang-Barsky)."""
    x0, y0 = p0; x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, x0 - box[0]), (dx, box[2] - x0), (-dy, y0 - box[1]), (dy, box[3] - y0)):
        if p == 0:
            if q < 0:
                return False
        else:
            r = q / p
            if p < 0:
                if r > t1:
                    return False
                t0 = max(t0, r)
            else:
                if r < t0:
                    return False
                t1 = min(t1, r)
    return t0 <= t1


def _seg_chord(p0, p1, box):
    """Panjang segmen p0->p1 DI DALAM kotak box (Liang-Barsky); 0 bila tak menyentuh.
    Dipakai uji lintasan-inti label dinamis (Opus review v7 Temuan 4 butir 1)."""
    x0, y0 = p0; x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, x0 - box[0]), (dx, box[2] - x0), (-dy, y0 - box[1]), (dy, box[3] - y0)):
        if p == 0:
            if q < 0:
                return 0.0
        else:
            r = q / p
            if p < 0:
                if r > t1:
                    return 0.0
                t0 = max(t0, r)
            else:
                if r < t0:
                    return 0.0
                t1 = min(t1, r)
    if t0 > t1:
        return 0.0
    return (t1 - t0) * math.hypot(dx, dy)


def _tag_vis_box(img, tx, ty, s=1.0):
    """Kotak TAMPAK tag (alpha>=200) di layar bila ditempel di (tx,ty) skala s."""
    x0, y0, x1, y1 = AK.vis_bbox(img)
    cx_, cy_ = img.width / 2, img.height / 2
    return (tx + cx_ + (x0 - cx_) * s, ty + cy_ + (y0 - cy_) * s,
            tx + cx_ + (x1 - cx_) * s, ty + cy_ + (y1 - cy_) * s)


def _pins_di_layar(cam, shot, t, kecuali_loc):
    """[(x, y, r)] pin/marker/anchor lain di layar pada kamera cam."""
    out = []
    mt = shot.get('mt') or {}
    for lm in mt.get('marker_lampau') or []:
        ll = MARKER_LATLON.get(lm['lokasi'])
        if ll and lm['lokasi'] != kecuali_loc:
            x, y = cam.to_screen(*M.geo(*ll))
            out.append((x, y, 11))
    for mk in mt.get('marker') or []:
        ll = MARKER_LATLON.get(mk.get('lokasi'))
        if ll and mk.get('lokasi') != kecuali_loc:
            x, y = cam.to_screen(*M.geo(*ll))
            out.append((x, y, 11))
    ax, ay = cam.to_screen(*M.geo(*CONST_LL))
    out.append((ax, ay, 17))
    if t < PROLOG_END:
        for fam, d in AK.TILES.items():
            if d.get('kind') == 'pin' and t >= d.get('t_in', 0):
                x, y = cam.to_screen(*M.geo(*d['place']))
                out.append((x, y, 10))
    return out


def _rects_dyn(cam, t):
    """Kotak layar label dinamis AKTIF pada t (prolog DYN_PROLOG / DYN_INTERVALS).
    Dipakai _rects_rintangan dan _rects_konteks (leader hanya vs label dinamis)."""
    out = []
    if t < PROLOG_END:
        for _fam, _nama in (('A', 'Republic of Venice'), ('G', 'Republic of Pisa')):
            if _nama in AK.DYN_PROLOG and t >= PIN_IN_PLAN[_fam]:
                out.append(AK.dyn_screen_rect(cam, AK.DYN_PROLOG[_nama]))
    else:
        for _pol, _spec, _t0, _t1 in DYN_INTERVALS:
            if _t0 <= t < _t1:
                out.append(AK.dyn_screen_rect(cam, _spec))
    return out


def _rects_rintangan(cam, t, panel=True):
    """Kotak rintangan layar pada kamera cam: rel, subtitle, panel, kartu,
    label dinamis aktif, label base yang tampak."""
    rects = [(MAP_W, 0, W, H), (0, MAP_H, W, H)]
    if panel:
        rects.append(PANEL_BOX)
    rects.append(CARD_BOX)
    rects.extend(_rects_dyn(cam, t))
    for (bx0, by0, bx1, by1) in AK.BAKED_BOXES:
        sx0, sy0 = cam.to_screen(bx0, by0)
        sx1, sy1 = cam.to_screen(bx1, by1)
        if sx1 <= 0 or sy1 <= 0 or sx0 >= MAP_W or sy0 >= MAP_H:
            continue
        rects.append((sx0, sy0, sx1, sy1))
    return rects


def _rect_contains(a, b):
    """True bila kotak b sepenuhnya di dalam kotak a (tepi dihitung masuk)."""
    return a[0] <= b[0] and a[1] <= b[1] and a[2] >= b[2] and a[3] >= b[3]


def _rects_konteks(cam, t, shot, lokasi_pin=None):
    """(rects, rects_leader, occluders) untuk resolver offset tag lokasi.
    rects = semua rintangan kotak: rel/subtitle/kartu/label dinamis/label baked
    + kotak panel SADAR-FASE dan TERLIHAT per potongan (Fase B v9: dulu
    `_rects_rintangan` selalu memasukkan PANEL_BOX penuh, padahal saat panel
    fase 'clip' kotak penuh (24,150,640,470) KOSONG dan rintangan sebenarnya
    adalah kotak kliping kecil di marker+CLIP_OFF; dan saat 'full'/'shrink'
    PANEL_BOX nominal mengklaim celah antar potongan + tepi buram — tag yang
    tintanya tidak menyentuh kertas ikut diveto (kasus CHÂLUS R(24,30)).
    Kini 'full'/'shrink' memakai kotak TERLIHAT per potongan
    (`_panel_vis_boxes`: lukisan + lembar fakta + datetag); 'clip' memakai
    kotak kliping; tanpa panel aktif: tanpa rintangan panel.
    rects_leader = yang tidak boleh DILINTASI leader: kotak panel (sadar-fase),
    kartu, dan label DINAMIS aktif — BUKAN label baked. Alasan (Fase A,
    diukur di SH019): pin Châlus berada DI DALAM kotak label baked 'Angevin
    Empire' pada zoom 2,2 (kotak layar (719,296)-(860,322) memuat pin
    (801,311)), sehingga leader dari pin mana pun pasti melintasinya; memveto
    itu membuat tag tak tertempatkan (0/20 kandidat CHÂLUS di semua sampel).
    Label baked yang dilintasi leader disembunyikan S1 seperti di v1–v3
    (perilaku lama — Angevin tersembunyi di SH019 v2 DAN v3 — bukan regresi);
    yang dijaga resolver adalah label dinamis (kasus nyata T1: leader CHÂLUS
    v3 melintasi 'France' (540,65)-(601,87) -> label hilang SH019–SH020,
    padahal v2 tampak). Kotak TAG tetap tidak boleh menutup kotak label baked
    (cek _loctag_box_ok atas rects)."""
    rects = _rects_rintangan(cam, t)
    panel_vis = []
    if PANEL_BOX in rects:
        rects = [r for r in rects if r != PANEL_BOX]
        mk = ((shot.get('mt') or {}).get('marker') or [{}])[0].get('lokasi')
        for q in PANELS:
            st = panel_state(q, t)
            if st is None:
                continue
            if st['phase'] in ('full', 'shrink'):
                # Kotak TERLIHAT per potongan (bukan nominal PANEL_BOX) — untuk
                # rects, rects_leader, DAN occluders (lihat bawah). PANEL_BOX
                # nominal mengklaim daerah yang sebenarnya peta kosong (celah
                # antar potongan + tepi buram), sehingga tag yang tintanya
                # tidak menyentuh kertas apa pun ikut diveto — kasus nyata S2
                # CHÂLUS ev_023: R(24,30) tintanya 11 px di atas kertas
                # terlihat (bawah 164,9 vs atas kertas 176) tetapi kotaknya
                # menumpang PANEL_BOX nominal, sehingga tidak ada kandidat
                # yang lolos. Doktrin yang sama dengan perbaikan (b) Opus v7
                # (kotak penempatan vs kotak sembunyi): kotak nominal hanya
                # untuk PENEMPATAN konservatif di tempat lain (_pin_tampak),
                # bukan untuk menilai tumpang tinta di resolver.
                panel_vis += _panel_vis_boxes(q, t, cam, mk)
            elif st['phase'] == 'clip' and mk in MARKER_LATLON:
                clip = PANEL_PIECES[q['ev']]['clip']
                if clip is None:
                    continue
                x, y = cam.to_screen(*M.geo(*MARKER_LATLON[mk]))
                _co = _clip_off(q['ev'])
                x, y = x + _co[0], y + _co[1]
                panel_vis.append((x - clip.width / 2, y - clip.height / 2,
                                  x + clip.width / 2, y + clip.height / 2))
    rects = rects + panel_vis
    rects_leader = panel_vis + [CARD_BOX] + _rects_dyn(cam, t)
    # Occluder = yang digambar SESUDAH tag (panel/kliping/kartu): tag yang
    # kotaknya sepenuhnya di dalam occluder tidak tampak sama sekali di frame
    # itu (lihat _loctag_coba) — bukan cacat. Occluder panel = kotak TERLIHAT
    # per potongan (lukisan + lembar fakta + datetag), BUKAN PANEL_BOX nominal:
    # kotak nominal mengklaim daerah yang sebenarnya peta kosong, sehingga
    # carve-out salah menganggap tag "tidak tampak" padahal sebagian tintanya
    # menonjol di luar kertas — kasus nyata S2 CHÂLUS ev_023 SH019 f3563:
    # kotak tampak tag (599,6,163,9)-(663,6,188,9) sepenuhnya di dalam
    # PANEL_BOX (24,150,670,498) sehingga resolver meloloskan R(24,54), padahal
    # tepi atas kertas terlihat hanya y≥176 — 470 px tinta tertutup, 817 px
    # menonjol (cek_terpotong GAGAL).
    occluders = panel_vis + [CARD_BOX]
    # Fase B 2026-12-11 (v9): kotak tag pin keluarga yang TAMPIL adalah rintangan
    # bagi offset tag lokasi — resolver sebelumnya tidak mengenal tag keluarga,
    # sehingga tag keluarga A (Venice) yang dipindah ke bawah pin (tag_off y +24,
    # Temuan 4 Opus v7) menumpang loctag ev_008 di SH009 f1740 (268 px tinta
    # tertutup, cek_terpotong GAGAL di v8). Syarat tampil SAMA dengan frame()
    # (pin tampak, kotak tag tampak, alpha > 0,5); kotak masuk rects (kotak tag
    # lokasi tidak boleh menutupnya) dan rects_leader (leader tag lokasi tidak
    # boleh melintasinya — tag keluarga digambar sesudah leader). Hanya jalur
    # non-pilot (tag_off dipakai mentah sebagai offset layar); kotak dihitung
    # dengan s nyata piece_env. Tag keluarga TIDAK masuk occluders: loctag yang
    # tertutup utuh olehnya tetap cacat (cek_terpotong mengukurnya), bukan
    # "tidak tampak = bukan cacat" seperti panel/kartu.
    # HANYA tag keluarga yang berjangkar di PIN YANG SAMA dengan loctag
    # (place == MARKER_LATLON[lokasi_pin]): tumpang itu STRUKTURAL — kedua tag
    # berjangkar pin yang sama dengan offset beku, jadi tumpangnya konstan di
    # semua frame (kasus ev_008/A-Venice). Tag keluarga di pin LAIN hanya
    # menumpang SEMENTARA selama sapuan kamera transit (kotaknya 186x44 dan
    # menyapu peta; di SH010/SH011 hampir semua konteks transit) — tanpa batas
    # ini TIDAK ADA kandidat yang lolos untuk Fustat (p0 ev_009, 6 lolos jadi 0)
    # dan Pisa (p0 ev_010, 1 lolos jadi 0); tumpang transit tidak dinilai mata
    # maupun gerbang (cek_terpotong/cek_leader hanya menyampel frame tenang),
    # jadi penyaringannya diserahkan ke gerbang, bukan resolver. Bila
    # lokasi_pin None (pemanggil lama), blok ini dilewati.
    if t < PROLOG_END and not PROLOG_ROLLCALL and lokasi_pin is not None:
        for _fam, _d in AK.TILES.items():
            if _d.get('kind') != 'pin':
                continue
            _ll_f = CONST_LL if _fam == 'B' else _d['place']
            if _ll_f != MARKER_LATLON.get(lokasi_pin):
                continue
            if t < _d['t_in'] or t >= _d['t_out']:
                continue
            if E_PIN_HIDE_T is not None and _fam == 'E' and t >= E_PIN_HIDE_T:
                continue
            _s_f, _a_f = AK.piece_env(t, _d['t_in'], _d['t_out'])
            if _a_f <= 0.5:
                continue
            _px_f, _py_f = cam.to_screen(*M.geo(*_ll_f))
            _tx_f, _ty_f = _px_f + _d['tag_off'][0], _py_f + _d['tag_off'][1]
            if not _pin_tampak((_px_f, _py_f), panel_vis):
                continue
            if not _tag_box_tampak(_d['tag'], _tx_f, _ty_f, _s_f, panel_vis):
                continue
            _box_f = _tag_vis_box(_d['tag'], _tx_f, _ty_f, _s_f)
            rects.append(_box_f)
            rects_leader.append(_box_f)
    return rects, rects_leader, occluders


def _loctag_box_ok(box, rects, pins, margin=16):
    """Kotak tag lolos: di dalam area peta + aman `margin` px, tidak menutup
    rintangan/pin. Margin default 16 px; di sampel TRANSIT resolver memakai
    margin=0 (lihat _loctag_coba butir (8)): kedekatan tepi layar hanya soal
    keterbacaan, dan saat kamera bergerak cepat posisi tag sementara — yang
    tetap diveto di transit adalah kotak yang BENAR-BENAR terpotong layar
    (box[1]<0 dsb.) dan tabrakan dengan label/pin (efek S1 per-frame).
    Kasus nyata (Fase A, ev_025 LE GOULET): R(24,-90) gagal margin 16 px di
    sampel transit t=144,16/144,66 (pin y=79/84, glyph tag y≈1) padahal lolos
    di semua sampel tenang; tanpa relaksasi ini tidak ada kandidat Le Goulet
    (R(24,-70) gagal di t=143,16 karena glyph-nya 1,2 px di atas kotak label
    France — near-miss pad=2 yang tetap diveto)."""
    if box[0] < margin or box[1] < margin or box[2] > MAP_W or box[3] > MAP_H:
        return False
    for r in rects:
        if _rect_overlap(box, r, pad=2):
            globals()['_LOCTAG_RECT_GAGAL'] = ('rect', tuple(round(v) for v in r))
            return False
    for (px, py, pr) in pins:
        if _rect_overlap(box, (px - pr - 2, py - pr - 2, px + pr + 2, py + pr + 2)):
            globals()['_LOCTAG_RECT_GAGAL'] = ('pin', (round(px), round(py), pr))
            return False
    return True


def _pusat_tag_terdekat(box, mxy, pins):
    """True bila pusat kotak tag lebih dekat ke marker sendiri (mxy) daripada
    ke pin/marker lain mana pun di layar (cek_tag_terdekat: Voronoi). Pin di
    luar layar tidak dihitung. Dipakai resolver offset beku supaya tag tidak
    jatuh di sel pin tetangga (ÉCRY condong ke Konstantinopel).
    MARGIN 5 px (Fase A 2026-12-11, temuan debug ev_016): pin lain harus LEBIH
    DEKAT SELISIH > 5 px baru memveto — selisih <= 5 px adalah seri yang
    diputuskan leader (tag loctag SELALU ber-leader di frame; filosofi yang
    sama dengan gerbang cek_tag_terdekat Tugas 5: margin pusat < 5 px =
    peringatan, bukan GAGAL). Tanpa margin, sampel transit pandangan dunia
    memveto offset yang benar: t=0,7 tag VENICE R(24,-46) 67,0 px dari pin
    sendiri vs 62,6 px dari anchor Konstantinopel (selisih 4,4 px) — di frame
    v3 tag itu tampil benar dengan leader ke pin Venice, dan gerbang
    cek_tag_terdekat (yang hanya mengukur di kamera tenang) LOLOS 0."""
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    d_sendiri = math.hypot(cx - mxy[0], cy - mxy[1])
    for (px, py, pr) in pins:
        if not (0 <= px < MAP_W and 0 <= py < MAP_H):
            continue
        if math.hypot(cx - px, cy - py) < d_sendiri - 5.0:
            return False
    return True


def _loctag_skor(box, mxy):
    """Skor preferensi kandidat offset lolos (lebih kecil = lebih baik; T3 review Opus v3
    segmen-02, Fase A 2026-12-11): penalti penempatan di atas pin (+12) dan di
    kiri/barat pin (+12) — utamakan tag di bawah/kanan-bawah pin. HANYA penalti
    arah; jarak pusat-ke-pin TIDAK masuk skor (perbaikan 2026-12-11: jarak sebagai
    skor menggeser offset v3 yang terbukti — VENICE (24,-46) 67 px kalah dari
    A(0,-70) 57 px padahal keduanya di atas pin dan v3 sudah benar; kedekatan
    bukan kualitas). Seri skor diputuskan urutan _LOCTAG_CANDS (dekat dulu, kanan
    dulu — urutan lama yang sudah terbukti). Bukan veto: kandidat yang lolos semua
    konteks tetap lolos; skor hanya memilih di antara yang lolos. Penempatan "di
    atas daratan negara pin sendiri" TIDAK bisa dihitung resolver (tidak ada
    poligon polity negara pin di builder — mask hanya untuk 8 polity ber-event);
    preferensi bawah/kanan adalah perwujudan yang bisa dihitung dari saran itu.
    Acuan offset: tepi kiri-atas tag, bukan pusat (jawaban 1 Opus v3 — log lama
    "(-121,-70) (L dx=-24 dy=-70)" membingungkan; selisih pusat tag terhadap pin
    di kasus itu (-78,-44))."""
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    d = 0.0
    if cy < mxy[1]:
        d += 12.0
    if cx < mxy[0]:
        d += 12.0
    return d


def _leader_lewat(a, b, r, occluders):
    """True bila segmen leader a->b melintas rect r — dengan SATU pengecualian
    (Fase A, ev_013/025/026): bila r adalah LABEL (bukan occluder) yang SUDAH
    memuat titik awal a (pin), lintasan tidak dihitung. Alasannya sama dengan
    pengecualian label baked dari rects_leader (lihat _loctag_coba butir (1)):
    teks label itu sudah terganggu oleh pin sendiri — pin Écry/Le Goulet/Paris
    berada DI DALAM kotak label dinamis 'Kingdom of France' di kamera tenang,
    sehingga leader ke arah mana pun pasti melintasinya dan tanpa pengecualian
    ini TIDAK ADA offset yang lolos (0/20 di semua sampel tenang). Occluder
    (panel/kartu/kliping) TIDAK dikecualikan: leader yang bersembunyi di balik
    panel adalah cacat nyata. Konsekuensi yang dicatat sebagai wart: S1 tetap
    menyembunyikan label France selama shot-shot itu (perilaku sama seperti
    v3/v5 — terverifikasi visual di frame S1 v5 t=158,57: 'Kingdom of France'
    tidak tampak sementara 'Champagne' tampak); perbaikan sebenarnya adalah
    memindah anchor label France, di luar cakupan Fase A. Cek kotak (box_ok)
    TIDAK dikecualikan: kotak tag yang menutup label tetap diveto."""
    if not _seg_hit_box(a, b, r):
        return False
    if r not in occluders and _rect_contains(r, (a[0], a[1], a[0], a[1])):
        return False
    return True


def _loctag_coba_kandidat(img, konteks, rects_k, pins_k, ada_klip, rects_k_leader=None, kandidats=None):
    """Coba kandidat offset tag; kembalikan offset lolos TERBAIK (skor terendah) atau None.
    konteks = [(mxy, rects, pins, rects_leader, tenang, occluders), ...] — kandidat
    harus lolos di SEMUA kamera konteks. rects_k/pins_k = geometri kamera kliping
    (bila ada); rects_k_leader = yang tidak boleh dilintasi leader di kamera kliping
    (bila None: rects_k, perilaku lama).
    Fase A 2026-12-11 (review Opus v3 segmen-02 T1/T3 + jawaban 2): (1) bbox label
    dinamis AKTIF beserta jalur leader adalah RINTANGAN — leader tag tidak boleh
    melintasi kotak label dinamis mana pun di rects_leader (dulu hanya panel/kartu);
    tag mengalah kepada label polity, bukan sebaliknya (kasus nyata: leader CHÂLUS
    v3 melintasi kotak label "France" -> S1 menyembunyikan label itu utuh di
    SH019-SH020 v3). Label BAKED sengaja TIDAK masuk rects_leader (lihat
    _rects_konteks): pin sering berada di dalam kotak label baked, sehingga
    leader mana pun pasti melintasinya. (2) Konteks kini seluruh masa hidup tag
    (lihat _konteks_masa_hidup), bukan dua kamera. (3) Di antara kandidat lolos,
    pilih skor _loctag_skor terendah; seri skor diputuskan urutan _LOCTAG_CANDS
    (dulu lolos pertama).
    (4) Voronoi/centroid HANYA di sampel tenang (Fase A, temuan debug ev_016):
    pada sampel transit pandangan dunia semua pin berdekatan — tag VENICE
    R(24,-46) yang benar di t=0,7 berjarak 76,8 px dari pin sendiri vs 53,8 px
    dari anchor Konstantinopel, padahal di frame v3 tag itu tampil benar dengan
    leader ke pin Venice; gerbang cek_tag_terdekat pun hanya mengukur Voronoi
    di frame tenang. Di sampel transit yang dicek hanya kotak (box_ok) +
    leader — cacat v2 CHÂLUS tetap tertangkap karena sampel plateau-awalnya
    (t=118,77/119,01) TENANG dan gagal box_ok + Voronoi di sana.
    (5) Tag yang kotaknya SEPENUHNYA di dalam occluder (panel/kliping/kartu —
    digambar sesudah tag) tidak diveto keras pada konteks itu: tag tidak tampak
    sama sekali di frame itu, jadi bukan cacat tumpang sebagian. Kasus
    nyata: tag CHÂLUS offset v3 (-121,-70) di SH021 (pin (560,312)) kotaknya di
    dalam PANEL_BOX saat panel SH021 penuh — di frame v3 tag itu memang tidak
    tampak selama panel penuh, lalu tampak lagi sesudah panel mengecil ke
    kliping (t=132,40). Yang tetap diveto: tumpang SEBAGIAN dengan occluder
    (tag mengintip dari balik panel = glitch) dan tumpang apa pun dengan label
    (label digambar SEBELUM tag, jadi tag menutupnya). PERBAIKAN CHAMPA
    2026-12-12: pengecualian itu BUKAN gratis bila tag hilang sampai akhir
    masa hidupnya. Kandidat yang tertutup penuh pada konteks tenang berfase
    kliping AKTUAL dan tidak tampak lagi pada konteks tenang sesudahnya kena
    penalti skor besar, sehingga kandidat yang tetap tampak selama fase peta
    selalu menang atas preferensi arah; kandidat yang hilang sampai akhir
    hanya dipilih bila tidak ada kandidat tampak yang lolos. Tertutup
    sementara lalu tampak lagi tidak dipenalti (Venice S2 tertutup kliping
    ev_016 lalu tampak lagi ev_017; memindahkannya ke utara justru menutup
    label Hungary di shot Zara dan menggagalkan gerbang label dinamis +
    leader S2). Tertutup panel penuh juga tidak dipenalti. Geometri kliping
    hipotetis _klip_geometri tidak dipenalti: ia dapat menyatakan tag
    tertutup padahal frame aktualnya tampak. Tanpa penalti ini L(-24,54)
    CHAMPA (skor arah 12) mengalahkan A(0,-70) yang lolos semua konteks dan
    tampak (skor arah 24), lalu tag hilang utuh di balik kliping selama fase
    peta SH022–SH024 sampai akhir segmen (cek_leader 43/48).
    (6) Di sampel TRANSIT, panel/kartu/kliping tidak membatasi tag (lihat
    _konteks_satu): geometri tag-panel berubah tiap frame saat kamera bergerak
    dan straddle-nya sementara — offset v3 sendiri menabrak tepi panel di
    t=122,01 tanpa pernah ditandai. Label tetap dijaga di transit (S1
    per-frame); Voronoi hanya di sampel tenang (butir (4)).
    (7) Pengecualian pin-di-dalam-label pada cek leader (lihat _leader_lewat):
    bila pin berada DI DALAM kotak label dinamis, lintasan leader ke kotak itu
    tidak dihitung — teks label sudah terganggu pin sendiri, dan tanpa ini
    TIDAK ADA offset untuk Écry/Le Goulet/Paris (pin ketiganya di dalam kotak
    'Kingdom of France'). Cek kotak tetap berlaku; wart yang dicatat: S1
    menyembunyikan France selama shot-shot itu (sama seperti v3/v5).
    (8) Di sampel TRANSIT, margin tepi layar _loctag_box_ok = 0 (bukan 16 px):
    kedekatan tepi hanya soal keterbacaan saat kamera tenang; saat kamera
    bergerak cepat posisi tag sementara. Yang tetap diveto di transit: kotak
    yang benar-benar terpotong layar dan tabrakan dengan label/pin. Kasus
    nyata: R(24,-90) LE GOULET gagal margin 16 px di transit t=144,16/144,66
    (glyph y≈1) padahal lolos di semua sampel tenang; R(24,-70) gagal di
    t=143,16 karena glyph-nya 1,2 px di atas kotak France (near-miss pad=2,
    tetap diveto) — tanpa relaksasi ini Le Goulet tidak punya offset."""
    w, h = img.width, img.height
    terbaik = None          # (skor, tx, ty, idx_urut)
    # Konteks tepat di t_out adalah batas masa hidup, bukan frame yang
    # dilihat penonton; ia tidak boleh dihitung sebagai "tag tampak lagi"
    # (CHAMPA: panel sudah tidak aktif tepat di t_out=183,108, padahal frame
    # terakhir 183,100 masih tertutup kliping).
    _t_akhir_konteks = max((c[7] for c in konteks), default=0.0)
    for _idx, (sisi, dx, dy) in enumerate(kandidats or _LOCTAG_CANDS):
        tx2 = ty2 = None
        skor = None
        klip_tertutup_t = []
        tenang_tampak_t = []
        ok = True
        _alasan = None
        for (mxy, rects, pins, rects_leader, tenang, occluders, fase_klip, t_ctx) in konteks:
            tx = mxy[0] + (dx if sisi == 'R' else dx - w if sisi == 'L' else dx - w / 2)
            ty = mxy[1] + dy
            box = _tag_vis_box(img, tx, ty, 1.0)
            # (5) Sepenuhnya di dalam occluder = tidak tampak pada konteks
            # ini. Panel penuh boleh menutup tag sementara. Penalti
            # keterlihatan dihitung sesudah semua konteks: hanya tertutup
            # kliping aktual yang tidak diikuti konteks tenang tampak lagi
            # (tag hilang sampai akhir masa hidup) yang dipenalti.
            if any(_rect_contains(oc, box) for oc in occluders):
                if fase_klip:
                    klip_tertutup_t.append(t_ctx)
                if tx2 is None:
                    tx2, ty2 = tx, ty
                    skor = _loctag_skor(box, mxy)
                continue
            if tenang and t_ctx < _t_akhir_konteks - 1.0 / FPS:
                tenang_tampak_t.append(t_ctx)
            if not _loctag_box_ok(box, rects, pins, margin=0 if not tenang else 16):
                ok = False
                _alasan = ('kotak t=%.2f tenang=%s box=%s penabrak=%s'
                           % (t_ctx, tenang, tuple(round(v) for v in box),
                              globals().get('_LOCTAG_RECT_GAGAL')))
                break
            if tenang and not _pusat_tag_terdekat(box, mxy, pins):
                ok = False
                _alasan = 'voronoi t=%.2f box=%s pins=%s' % (
                    t_ctx, tuple(round(v) for v in box),
                    [(round(a), round(b)) for a, b, _r in pins])
                break
            # leader (marker -> tepi kotak tag) tidak boleh melintas panel/kartu/
            # label dinamis aktif (rects_leader) — bukan label baked (lihat atas).
            nx = min(max(mxy[0], box[0] + 1), box[2] - 1)
            ny = min(max(mxy[1], box[1] + 1), box[3] - 1)
            if any(_leader_lewat(mxy, (nx, ny), r, occluders) for r in rects_leader):
                ok = False
                _alasan = 'leader t=%.2f box=%s' % (t_ctx, tuple(round(v) for v in box))
                break
            if tx2 is None:
                tx2, ty2 = tx, ty
                skor = _loctag_skor(box, mxy)
        if not ok:
            if os.environ.get('MC_DEBUG_LOCTAG'):
                print('  LOCTAG-GAGAL %s(%s,%s): %s' % (sisi, dx, dy, _alasan),
                      flush=True)
            continue
        if ada_klip:
            txk = MAP_W / 2 + (dx if sisi == 'R' else dx - w if sisi == 'L' else dx - w / 2)
            tyk = MAP_H / 2 + dy
            boxk = _tag_vis_box(img, txk, tyk, 1.0)
            # Carve-out butir (5) berlaku juga di kamera kliping hipotetis
            # sebagai pengecualian veto, BUKAN penalti: geometri ini menaruh
            # marker di tengah layar dan dapat menyatakan tag tertutup padahal
            # frame aktualnya tampak. Penalti keterlihatan hanya dari
            # konteks fase kliping aktual di atas, dan hanya bila tag tidak
            # tampak lagi sesudahnya. Kotak tag yang
            # SEPENUHNYA di dalam kotak kliping (elemen terakhir rects_k
            # — lihat _resolve_loctag) karena itu melewati cek
            # kotak+Voronoi+leader fase kliping hipotetis. Kasus lama (Fase A,
            # ev_023 CHÂLUS): L(-24,8) dan L(-24,54) kotaknya utuh di dalam
            # clip box (348,312)-(552,490); tanpa carve-out veto ini TIDAK ADA
            # kandidat yang lolos semua sampel (plateau awal menuntut tag ke
            # barat, kliping menuntut tag menjauhi kotak kliping). Biaya yang
            # dicatat saat itu: tag CHÂLUS dengan offset ini hanya tampak
            # selama fase penuh SH019 (~117-129,5) dan tersembunyi di balik
            # thumbnail selama fase kliping SH020-SH021 — diterima karena
            # alternatifnya (offset v3) menyembunyikan label France (T1) dan
            # menaruh tag di atas Irlandia (T3). Kasus CHAMPA 2026-12-12
            # membuktikan carve-out tanpa penalti aktual salah memilih:
            # A(0,-70) tampak dan lolos, tetapi kalah skor arah dari
            # L(-24,54) yang tertutup kliping aktual SH022–SH024 sampai
            # akhir masa hidup tag.
            if rects_k and _rect_contains(rects_k[-1], boxk):
                pass
            else:
                if not _loctag_box_ok(boxk, rects_k, pins_k):
                    if os.environ.get('MC_DEBUG_LOCTAG'):
                        print('  LOCTAG-GAGAL %s(%s,%s): kotak-kliping box=%s'
                              % (sisi, dx, dy, tuple(round(v) for v in boxk)), flush=True)
                    continue
                if not _pusat_tag_terdekat(boxk, (MAP_W / 2, MAP_H / 2), pins_k):
                    if os.environ.get('MC_DEBUG_LOCTAG'):
                        print('  LOCTAG-GAGAL %s(%s,%s): voronoi-kliping box=%s pins=%s'
                              % (sisi, dx, dy, tuple(round(v) for v in boxk),
                                 [(round(a), round(b)) for a, b, _r in pins_k]), flush=True)
                    continue
                # leader fase kliping (pusat layar -> tepi kotak tag) juga tidak boleh
                # melintas rintangan leader kamera kliping (pengecualian
                # pin-di-dalam-label _leader_lewat berlaku; occluder di sini
                # = kotak kliping (elemen terakhir rects_k) + CARD_BOX).
                _cxk, _cyk = MAP_W / 2, MAP_H / 2
                nxk = min(max(_cxk, boxk[0] + 1), boxk[2] - 1)
                nyk = min(max(_cyk, boxk[1] + 1), boxk[3] - 1)
                _occl_k = ([rects_k[-1], CARD_BOX] if rects_k else [CARD_BOX])
                if any(_leader_lewat((_cxk, _cyk), (nxk, nyk), r, _occl_k)
                       for r in (rects_k_leader if rects_k_leader is not None else rects_k)):
                    if os.environ.get('MC_DEBUG_LOCTAG'):
                        print('  LOCTAG-GAGAL %s(%s,%s): leader-kliping box=%s'
                              % (sisi, dx, dy, tuple(round(v) for v in boxk)), flush=True)
                    continue
        # Keterlihatan sampai akhir masa hidup mengalahkan preferensi arah:
        # konteks tenang berfase kliping aktual yang tertutup penuh dan tidak
        # diikuti konteks tenang tampak lagi bernilai jauh di atas selisih
        # skor arah maksimum (24). Tertutup sementara lalu tampak lagi tidak
        # dipenalti. Fallback lama tetap tersedia bila semua kandidat hilang
        # sampai akhir; di antara fallback dipilih yang paling sedikit
        # konteks kliping akhirnya tertutup, lalu skor arah/urutan kandidat.
        _tampak_terakhir = max(tenang_tampak_t, default=float('-inf'))
        sembunyi_klip = sum(1 for _t in klip_tertutup_t
                            if _t > _tampak_terakhir)
        skor += 100.0 * sembunyi_klip
        if terbaik is None or (skor, _idx) < (terbaik[0], terbaik[3]):
            terbaik = (skor, tx2, ty2, _idx, sembunyi_klip)
    if terbaik is None:
        return None
    return ((terbaik[1] - konteks[0][0][0], terbaik[2] - konteks[0][0][1]),
            terbaik[4])


def _loctag_coba(img, konteks, rects_k, pins_k, ada_klip, rects_k_leader=None):
    """Kandidat baku dulu; kandidat jauh HANYA bila baku semua gagal ATAU
    kandidat baku terbaik hilang tertutup kliping sampai akhir masa hidup
    (S3 v2 BUGIA: satu-satunya baku yang lolos veto, L(-24,8), tertutup
    kliping SH008-SH011 sementara leader-nya tetap tergambar — cek_leader
    GAGAL 7). Offset baku yang lolos DAN tampak tidak berubah."""
    hasil = _loctag_coba_kandidat(img, konteks, rects_k, pins_k, ada_klip,
                                  rects_k_leader)
    if hasil is not None and hasil[1] == 0:
        return hasil[0]
    jauh = _loctag_coba_kandidat(img, konteks, rects_k, pins_k, ada_klip,
                                 rects_k_leader, kandidats=_LOCTAG_CANDS_JAUH)
    if jauh is not None and jauh[1] == 0:
        print('  LOCTAG-KANDIDAT-JAUH: offset %s (kandidat baku %s)'
              % (jauh[0], 'semua gagal' if hasil is None
                 else 'terbaik hilang tertutup kliping'), flush=True)
        return jauh[0]
    return hasil[0] if hasil is not None else (jauh[0] if jauh else None)


def _kamera_tenang(t):
    """True bila kamera (hampir) tidak bergerak antara t dan t+0,5 dtk — definisi
    'tenang' yang sama dengan gerbang cek_leader.kamera_tenang (|dz|<0,005 dan
    |dx|,|dy|<1,0 px dalam 0,5 dtk)."""
    _z0, _x0, _y0 = cam_at(t)
    _z1, _x1, _y1 = cam_at(t + 0.5)
    return abs(_z1 - _z0) < 0.005 and abs(_x1 - _x0) < 1.0 and abs(_y1 - _y0) < 1.0


def _konteks_satu(p0, t):
    """Satu konteks (mxy, rects, pins, rects_leader, tenang, occluders,
    fase_klip, t) tag p0 pada t (shot dari shot_at(t)). rects/rects_leader/
    occluders dari _rects_konteks (panel sadar-fase; leader hanya vs
    panel/kartu/label dinamis). tenang = kamera (hampir) diam antara t dan
    t+0,5 dtk — hanya di sampel tenang Voronoi diuji (lihat _loctag_coba
    butir (4)). fase_klip = konteks tenang saat ada panel yang benar-benar
    berfase kliping; t dipakai untuk membedakan tertutup kliping sementara
    (tampak lagi sesudahnya) dari hilang sampai akhir masa hidup
    (perbaikan CHAMPA 2026-12-12)."""
    sh = shot_at(t)
    z, cx, cy = cam_at(t)
    z = z * (1 + DRIFT * (t - sh['t_mulai_s']))
    cam = M.Camera(base_for(sh, t), cx, cy, min(z, ZOOM_MAX))
    rects, rects_leader, occluders = _rects_konteks(cam, t, sh, lokasi_pin=(p0.get('marker') or {}).get('lokasi'))
    tenang = _kamera_tenang(t)
    if not tenang:
        # Sampel transit: panel/kartu/kliping TIDAK membatasi tag (kotak maupun
        # leader). Alasan (Fase A, temuan debug ev_023): saat kamera bergerak
        # cepat, geometri tag-panel berubah tiap frame dan mata tidak sempat
        # menilai straddle — offset v3 (-121,-70) sendiri menabrak tepi panel
        # di t=122,01 (kotak (482,139)-(579,198) menumpang PANEL_BOX; leader
        # menyentuh kotaknya) dan tidak pernah ditandai Opus maupun gerbang
        # (gerbang hanya menyampel frame tenang). Tanpa ini tidak ada kandidat
        # CHÂLUS yang lolos semua sampel (plateau awal tenang menuntut tag ke
        # barat, sampel transit 122,01 menuntut tag ke timur). Yang TETAP
        # berlaku di transit: kotak vs label (S1 menyembunyikan label per
        # frame — efeknya menetap lewat fade), leader vs label dinamis, dan
        # Voronoi TIDAK (butir (4)). Keterbatasan yang diketahui: straddle
        # panel saat pan LAMBAT (tetap "transit" menurut definisi tenang)
        # tidak ditangkap resolver — sama seperti gerbang (hanya menyampel
        # frame tenang); backstop-nya gerbang Fase B atas render v4.
        _occ = set(occluders) | {PANEL_BOX, CARD_BOX}
        # ^ PANEL_BOX nominal ikut dilepas: occluders kini berisi kotak
        # TERLIHAT per potongan (Fase B v9, carve-out butir 5), bukan
        # PANEL_BOX — tanpa ini kotak nominal tetap membatasi tag di transit
        # dan tidak ada kandidat CHÂLUS yang lolos (kasus butir 6 terulang:
        # L(-24,8) gagal di ctx transit karena menumpang PANEL_BOX).
        rects = [r for r in rects if r not in _occ]
        rects_leader = [r for r in rects_leader if r not in _occ]
    fase_klip = tenang and any(
        (panel_state(q, t) or {}).get('phase') == 'clip' for q in PANELS)
    return (cam.to_screen(*M.geo(*p0['marker_ll'])),
            rects, _pins_di_layar(cam, sh, t, p0['marker']['lokasi']), rects_leader,
            tenang, occluders, fase_klip, t)


def _konteks_masa_hidup(p0, t_tenang, t_awal):
    """Konteks validasi offset sepanjang masa hidup tag (Fase A 2026-12-11, aturan
    review Opus v3 segmen-02 jawaban 2 — menggantikan validasi dua kamera v3):
    "semua plateau tenang + sampel tiap 0,5 dtk di transit, sepanjang masa hidup
    tag, dengan label dinamis sebagai rintangan". Masa hidup = [t_in, t_out]
    rantai TAG_RUN (tag lintas shot ikut: CHÂLUS hidup SH019→SH021, jadi plateau
    SH020/SH021 ikut divalidasi — celah (a) Opus). Per plateau tenang diambil
    SATU sampel (sampel pertama plateau; di dalam plateau kamera hanya bergerak
    oleh drift) — celah (b): fase transit disampel tiap 0,5 dtk, bukan dilewati.
    Celah (c): tabrakan dengan label dinamis dihitung sebagai kegagalan lewat
    rects (label aktif) + leader-vs-label-dinamis di _loctag_coba (leader hanya
    vs panel/kartu/label dinamis — bukan label baked, lihat _rects_konteks). Celah (d): shot yang
    kameranya tidak pernah tenang TIDAK dilewati — semua sampel transitnya masuk
    sebagai konteks (tidak ada jalur "lewati shot tanpa plateau").
    PERBAIKAN (Fase A, sesudah debug ev_016): sampel SAPUAN hanya masuk bila tag
    MEMANG TAMPIL pada sampel itu — pin tampil (_pin_tampak: di dalam area peta,
    tidak di balik panel/kartu) DAN alpha tag > 0,5 (piece_env atas [t_in, t_out]
    rantai). Tanpa filter ini 8/8 kunci segmen-02 gagal semua: pada t_in mentah
    kamera masih di posisi shot sebelumnya / awal transit dan pin berada di dalam
    kotak panel — tag disembunyikan B1-c di sana, jadi sampel itu tidak boleh
    memberi kendala (pelajaran v3 yang sama: validasi di t_in mentah menggagalkan
    5/8 tag). t_tenang + t_awal TIDAK difilter (sampel tervalidasi v3).
    Urutan keluaran: [t_tenang, t_awal] dulu (kompatibel jalur fallback yang
    memakai _konteks[1:]), lalu sapuan masa hidup (deduplikasi ±0,01 dtk)."""
    run = TAG_RUN.get(p0['ev'], {})
    t_in = run.get('t_in', p0['masuk'] + 0.2)
    t_out = run.get('t_out', p0['masuk'] + p0['tampil'])
    out, _liat = [], []

    def _tampil(t):
        """True bila tag tampil pada t: pin tampil + alpha tag > 0,5."""
        sh = shot_at(t)
        z, cx, cy = cam_at(t)
        z = z * (1 + DRIFT * (t - sh['t_mulai_s']))
        cam = M.Camera(base_for(sh, t), cx, cy, min(z, ZOOM_MAX))
        mxy = cam.to_screen(*M.geo(*p0['marker_ll']))
        panel_box = None
        for q in PANELS:
            st = panel_state(q, t)
            if st and st['phase'] in ('full', 'shrink'):
                panel_box = PANEL_BOX
                break
        if not _pin_tampak(mxy, panel_box):
            return False
        _s, a = AK.piece_env(t, t_in, t_out)
        return a > 0.5

    def _tambah(t, wajib=False):
        if any(abs(t - s) < 0.01 for s in _liat):
            return
        if not wajib and not _tampil(t):
            return
        _liat.append(t)
        out.append(_konteks_satu(p0, t))

    if t_tenang is not None:
        _tambah(t_tenang, wajib=True)
    if t_awal is not None:
        _tambah(t_awal, wajib=True)
    t = t_in
    _tenang_sebelum = False
    while t <= t_out + 1e-9:
        _tenang = _kamera_tenang(t)
        if _tenang:
            if not _tenang_sebelum:
                _tambah(t)          # sampel pertama plateau ini (bila tag tampil)
            _tenang_sebelum = True
        else:
            _tambah(t)              # transit: tiap sampel 0,5 dtk (bila tag tampil)
            _tenang_sebelum = False
        t += 0.5
    if t_out > t_in:
        _tambah(t_out)
    return out


def _t_awal_sesudah(t_in, t_tenang):
    """Kamera tenang PERTAMA sesudah t_in (tidak sesudah t_tenang); None bila
    tidak ada. Definisi 'tenang' = sama dengan gerbang (cek_leader.kamera_tenang:
    |dz|<0,005 dan |dx|,|dy|<1,0 px dalam 0,5 dtk). Dipakai _resolve_loctag
    untuk p0 dan untuk tiap panel lain berkunci sama."""
    _fi = math.ceil(t_in * FPS - 1e-9)
    while _fi / FPS <= t_tenang:
        _t = _fi / FPS
        _z0, _x0, _y0 = cam_at(_t)
        _z1, _x1, _y1 = cam_at(_t + 0.5)
        if abs(_z1 - _z0) < 0.005 and abs(_x1 - _x0) < 1.0 and abs(_y1 - _y0) < 1.0:
            return _t
        _fi += 1
    return None


def _klip_geometri(p, shot, t_tenang):
    """Geometri kamera kliping untuk tag lokasi p: (rects_k, pins_k,
    rects_k_leader, ada_klip). Cek ini hanya berlaku bila rantai tag ini
    benar-benar punya fase kliping (salah satu panel rantai fase_peta > 0) —
    2026-12-10, rakit segmen-01: bila tidak ada kliping, tag hanya tampil di
    fase penuh, dan cek terhadap kotak kliping yang tidak pernah digambar
    memveto tag yang sebenarnya lolos (kasus: CONSTANTINOPLE rantai
    ev_001/002/003/005 + VENICE ev_008/014/015, semua fase_peta 0;
    satu-satunya kandidat lolos kamera-1 (A, dy=24) gugur di kotak kliping).
    Bila ada_klip False, ketiganya None."""
    _anggota = TAG_RUN.get(p['ev'], {}).get('anggota', [p['ev']])
    _ada_klip = any((PANEL_BY_EV.get(_ev) or {}).get('fase_peta', 0) > 0 for _ev in _anggota)
    if not _ada_klip:
        return None, None, None, False
    km = (shot.get('mt') or {}).get('kamera') or {}
    camk = M.Camera(base_for(shot, t_tenang), *(M.geo(*p['marker_ll'])), min(km.get('zoom', 2.2), ZOOM_MAX))
    clip = PANEL_PIECES[p['ev']]['clip']
    # kotak kliping fase peta: marker di tengah layar (528,311) + _clip_off panel ini
    _co = _clip_off(p['ev'])
    clip_box = (MAP_W / 2 + _co[0] - clip.width / 2,
                MAP_H / 2 + _co[1] - clip.height / 2,
                MAP_W / 2 + _co[0] + clip.width / 2,
                MAP_H / 2 + _co[1] + clip.height / 2)
    rects_k = _rects_rintangan(camk, t_tenang, panel=False) + [clip_box]
    pins_k = _pins_di_layar(camk, shot, t_tenang, p['marker']['lokasi'])
    # Leader di kamera kliping hanya vs kliping/kartu/label dinamis (Fase A;
    # lihat _rects_konteks — bukan label baked).
    rects_k_leader = [clip_box, CARD_BOX] + _rects_dyn(camk, t_tenang)
    return rects_k, pins_k, rects_k_leader, True


def _off_tag_panel(key, q):
    """Offset tag panel q yang sudah ter-resolve (per-panel atau beku
    tunggal); None bila belum/gagal."""
    if (key, q['ev']) in _LOCTAG_OFF_PANEL:
        return _LOCTAG_OFF_PANEL[(key, q['ev'])]
    return _LOCTAG_OFF.get(key)


def _sampel_klip(q):
    """Sampel waktu fase kliping aktual panel q (sesudah mengecil, sebelum
    tampil berakhir), tiap 0,5 dtk + sampel terakhir."""
    t0 = q['masuk'] + q['tahan'] + PANEL_SHRINK_S
    t1 = q['masuk'] + q['tampil']
    out = []
    t = t0
    while t < t1 - 0.05:
        out.append(t)
        t += 0.5
    if t1 - t0 > 0.1:
        out.append(t1 - 0.05)
    return out


def _xy_marker_shot(t):
    """(shot, xy marker shot di layar) pada t — jangkar tag + kliping di
    frame() adalah marker SHOT, bukan marker panel."""
    sh = shot_at(t)
    loc = ((sh.get('mt') or {}).get('marker') or [{}])[0].get('lokasi')
    if loc not in MARKER_LATLON:
        return sh, None
    z, cx, cy = cam_at(t)
    cam = _CamRingan(cx, cy, z * (1 + DRIFT * (t - sh['t_mulai_s'])))
    return sh, cam.to_screen(*M.geo(*MARKER_LATLON[loc]))


def _kotak_klip(q, xy, off=None):
    clip = PANEL_PIECES[q['ev']]['clip']
    co = _clip_off(q['ev']) if off is None else off
    return (xy[0] + co[0] - clip.width / 2, xy[1] + co[1] - clip.height / 2,
            xy[0] + co[0] + clip.width / 2, xy[1] + co[1] + clip.height / 2)


def _klip_menutupi_tag(key, grup):
    """True bila kliping panel se-kunci menutupi (tumpang > 0) kotak tampak
    tagnya sendiri pada sampel fase kliping aktual — kriteria yang sama
    dengan gerbang kliping (tumpang kliping∩tag <= 0 px)."""
    for q in grup:
        if q['fase_peta'] <= 0 or PANEL_PIECES[q['ev']]['clip'] is None:
            continue
        off = _off_tag_panel(key, q)
        img = PANEL_PIECES[q['ev']].get('loctag')
        if off is None or img is None:
            continue
        for t in _sampel_klip(q):
            _sh, xy = _xy_marker_shot(t)
            if xy is None:
                continue
            box = _tag_vis_box(img, xy[0] + off[0], xy[1] + off[1], 1.0)
            if _rect_overlap(box, _kotak_klip(q, xy)):
                return True
    return False


def _klip_kandidat_aman(grup_klip, cand):
    """Kandidat offset kliping aman untuk semua panel grup_klip: pada sampel
    fase kliping aktual kotak kliping kandidat (a) utuh di dalam area peta,
    (b) tidak menutupi titik marker shot, dan (c) tidak menutupi label
    dinamis/baked, kartu, pin lain, atau tag panel lain yang sudah
    ter-resolve — kecuali yang sudah ditutupi offset kliping lama (geseran
    tidak boleh memperkenalkan penutupan baru)."""
    for q in grup_klip:
        lama = _clip_off(q['ev'])
        for t in _sampel_klip(q):
            sh, xy = _xy_marker_shot(t)
            if xy is None:
                continue
            box_c = _kotak_klip(q, xy, cand)
            box_0 = _kotak_klip(q, xy, lama)
            if box_c[0] < 0 or box_c[1] < 0 or box_c[2] > MAP_W or box_c[3] > MAP_H:
                return False
            if (box_c[0] <= xy[0] < box_c[2] and box_c[1] <= xy[1] < box_c[3]
                    and not (box_0[0] <= xy[0] < box_0[2]
                             and box_0[1] <= xy[1] < box_0[3])):
                return False
            z, cx, cy = cam_at(t)
            cam = _CamRingan(cx, cy, z * (1 + DRIFT * (t - sh['t_mulai_s'])))
            rects = _rects_dyn(cam, t) + [CARD_BOX]
            for (bx0, by0, bx1, by1) in AK.BAKED_BOXES:
                sx0, sy0 = cam.to_screen(bx0, by0)
                sx1, sy1 = cam.to_screen(bx1, by1)
                if sx1 > 0 and sy1 > 0 and sx0 < MAP_W and sy0 < MAP_H:
                    rects.append((sx0, sy0, sx1, sy1))
            for r in rects:
                if _rect_overlap(box_c, r) and not _rect_overlap(box_0, r):
                    return False
            loc = ((sh.get('mt') or {}).get('marker') or [{}])[0].get('lokasi')
            for (px, py, _pr) in _pins_di_layar(cam, sh, t, loc):
                if (box_c[0] <= px < box_c[2] and box_c[1] <= py < box_c[3]
                        and not (box_0[0] <= px < box_0[2]
                                 and box_0[1] <= py < box_0[3])):
                    return False
            for r in PANELS:
                if r['ev'] == q['ev'] or not (r['masuk'] <= t < r['masuk'] + r['tampil']):
                    continue
                key_r = ((r.get('marker') or {}).get('lokasi'), r.get('tag'))
                off_r = _off_tag_panel(key_r, r)
                img_r = PANEL_PIECES[r['ev']].get('loctag')
                if off_r is None or img_r is None:
                    continue
                box_r = _tag_vis_box(img_r, xy[0] + off_r[0], xy[1] + off_r[1], 1.0)
                if _rect_overlap(box_c, box_r) and not _rect_overlap(box_0, box_r):
                    return False
    return True


def _resolve_loctag_inti(p, img, shot):
    """Hitung offset BEKU tag lokasi p SEKALI (kunci (lokasi, tag)); None bila
    tidak ada kandidat lolos -> tag disembunyikan (TERTUNDA-RINTANGAN).
    Kamera acuan: SEMUA plateau tenang + sampel transit 0,5 dtk sepanjang masa
    hidup tag (Fase A 2026-12-11; dulu dua kamera v3) + kamera fase kliping
    (marker di tengah layar); semua posisi harus lolos.
    Fallback (2026-12-10, rakit segmen-01): bila evaluasi utama gagal dan shot
    masih bergerak pada t_tenang (transit + panel pendek), coba lagi pada kamera
    tenang — akhir gerak shot, marker sudah di (800,311). Hanya berjalan bila
    evaluasi utama gagal, jadi tag yang sudah lolos tidak berubah."""
    key = (p['marker']['lokasi'], p['tag'])
    # Fase B 2026-12-11 (v9): jalur per-panel didahulukan — bila kunci ini sudah
    # terbelah (tidak ada offset beku tunggal), offset panel ini yang berlaku.
    if (key, p['ev']) in _LOCTAG_OFF_PANEL:
        return _LOCTAG_OFF_PANEL[(key, p['ev'])]
    if (key, p['ev']) in _LOCTAG_HIDDEN_PANEL:
        return None
    if key in _LOCTAG_OFF:
        return _LOCTAG_OFF[key]
    if key in _LOCTAG_HIDDEN:
        return None
    # Determinisme (R4): offset beku kunci ini selalu dihitung dari panel PERTAMA (menurut masuk)
    # berkunci sama, bukan dari panel mana pun yang kebetulan dirender pertama oleh proses/chunk
    # itu (dulu chunk paralel bisa membekukan offset berbeda untuk tag yang sama).
    # p_minta = panel yang meminta (sebelum pengalihan ke p0) — dipakai jalur
    # belah-per-panel di akhir fungsi.
    p_minta = p
    p0 = min((q for q in PANELS if ((q.get('marker') or {}).get('lokasi'), q.get('tag')) == key
              and PANEL_PIECES.get(q['ev'], {}).get('loctag') is not None), key=lambda q: q['masuk'], default=p)
    if p0 is not p:
        p, img, shot = p0, PANEL_PIECES[p0['ev']]['loctag'], SHOT_BY_ID[p0['shot']]
    t_tenang = p['masuk'] + max(p['tahan'], 0.1) / 2
    z2, cx2, cy2 = cam_at(t_tenang)
    z2 = z2 * (1 + DRIFT * (t_tenang - shot['t_mulai_s']))
    cam2 = M.Camera(base_for(shot, t_tenang), cx2, cy2, min(z2, ZOOM_MAX))
    mxy = cam2.to_screen(*M.geo(*p['marker_ll'])) if p.get('marker_ll') else None
    if mxy is None:
        _LOCTAG_HIDDEN.add(key)
        print('  TERTUNDA-RINTANGAN: tag lokasi %s tanpa koordinat marker' % (key,), flush=True)
        return None
    # kamera kliping: pusat di marker, zoom shot panel (lihat _klip_geometri).
    rects_k, pins_k, rects_k_leader, _ada_klip = _klip_geometri(p, shot, t_tenang)
    rects2 = _rects_rintangan(cam2, t_tenang)
    pins2 = _pins_di_layar(cam2, shot, t_tenang, p['marker']['lokasi'])
    # Kamera tenang pertama (2026-12-11, v3): tag tampil sejak t_in rantai
    # (masuk + 0,2; alpha penuh ~0,06 dtk kemudian) selagi kamera masih transit —
    # kandidat harus lolos JUGA di kamera tenang PERTAMA sesudah tag tampil, bukan
    # hanya di kamera tenang tengah-tahan. Tanpa ini offset yang lolos di t_tenang
    # bisa menutup anchor di plateau awal shot (kasus nyata: tag CHÂLUS ev_023 —
    # lolos di t_tenang 122,81 (zoom 2,21), menutup anchor di plateau 118,77–120,17
    # (zoom 1,40); cek_tag_terdekat GAGAL 2). Definisi 'tenang' = sama dengan gerbang
    # (cek_leader.kamera_tenang: |dz|<0,005 dan |dx|,|dy|<1,0 px dalam 0,5 dtk).
    # Validasi di t_in mentah SALAH (v3 percobaan pertama): saat itu kamera masih
    # di posisi shot sebelumnya / awal transit sehingga 5 dari 8 tag segmen 2 gagal
    # semua — gerbang sendiri memajukan sampel ke kamera tenang pertama (Perbaikan
    # A, 2026-12-10), jadi builder memakai kamera yang sama.
    _t_in = TAG_RUN.get(p0['ev'], {}).get('t_in', p['masuk'] + 0.2)
    _t_awal = _t_awal_sesudah(_t_in, t_tenang)
    if _t_awal is not None and _t_awal < t_tenang - 1e-6:
        pass    # _t_awal dipakai sebagai konteks kedua di _konteks_masa_hidup (di bawah)
    # Fase A 2026-12-11: konteks = seluruh masa hidup tag (plateau + transit),
    # bukan hanya dua kamera (v3). _konteks[0] = t_tenang, _konteks[1] = t_awal
    # (bila ada) — urutan ini dipertahankan supaya jalur fallback (_konteks[1:])
    # tetap berarti "semua konteks kecuali t_tenang".
    _konteks = _konteks_masa_hidup(p0, t_tenang,
                                   _t_awal if (_t_awal is not None and _t_awal < t_tenang - 1e-6) else None)
    # Fase B 2026-12-11 (v9): offset beku dipakai SEMUA panel berkunci sama
    # (Venice: ev_008 SH009 + ev_014 SH026 + ev_015 SH027), jadi kandidat harus
    # lolos di masa hidup SETIAP panel itu, bukan hanya p0 — R(48,-46) lolos di
    # SH009 tapi leader-nya melintasi inti label 'Venice' di SH026 ((b) 3
    # pelanggaran baru f4964/f4994/f5024 di probe v9). Panel lain dihitung dengan
    # t_tenang/t_awal-nya sendiri; konteksnya ditambahkan sesudah konteks p0
    # (urutan [0]=t_tenang p0, [1]=t_awal p0 dipertahankan untuk fallback).
    # Cek kamera-kliping tetap berbasis p0 (rantai TAG_RUN p0); kunci yang
    # panel lainnya punya fase kliping sendiri tidak ada di S1/S2 saat ini.
    for _q in sorted((q for q in PANELS if ((q.get('marker') or {}).get('lokasi'), q.get('tag')) == key
                      and PANEL_PIECES.get(q['ev'], {}).get('loctag') is not None
                      and q['ev'] != p0['ev']), key=lambda q: q['masuk']):
        _tt_q = _q['masuk'] + max(_q['tahan'], 0.1) / 2
        _tin_q = TAG_RUN.get(_q['ev'], {}).get('t_in', _q['masuk'] + 0.2)
        _taw_q = _t_awal_sesudah(_tin_q, _tt_q)
        _konteks += _konteks_masa_hidup(_q, _tt_q,
                                        _taw_q if (_taw_q is not None and _taw_q < _tt_q - 1e-6) else None)
    off = _loctag_coba(img, _konteks, rects_k, pins_k, _ada_klip, rects_k_leader)
    if off is not None:
        _LOCTAG_OFF[key] = off
        return off
    # Fallback kamera tenang: t_tenang jatuh di tengah gerak kamera untuk shot
    # transit + panel pendek (SH009 tahan 4,6 dtk vs gerak 4,0 dtk; SH011 tahan
    # 3,3 dtk < gerak 4,0 dtk) sehingga marker masih dalam perjalanan dan semua
    # kandidat gagal di geometri sementara (label base berkerumun di sekitar
    # marker yang belum menetap; pin anchor lebih dekat dari marker sendiri).
    # Offset beku dinilai pada kamera tempat marker sudah menetap di (800,311).
    km2 = (shot.get('mt') or {}).get('kamera') or {}
    t_settle = km2.get('mulai_s', shot['t_mulai_s']) + km2.get('transit_durasi_s', 0) \
        + km2.get('sapuan_tahan_dtk', 0) + km2.get('gerak_durasi_s', 0)
    # §5.1 (ronde 1): shot dua fase — kamera fase 1 menetap di dari_s (panel tutup),
    # bukan di akhir gerak penuh plan; t_settle plan (SH011: 67,658) jatuh di tengah
    # transit fase 2 dan tidak ada keyframe di sana, sehingga fallback tidak pernah
    # berjalan (PISA kehilangan posisi lolosnya). dari_s = keyframe tiba fase 1.
    _f2d = _fase2_dari(shot)
    if _f2d is not None:
        t_settle = _f2d[0]
    if t_settle > t_tenang:
        for (_t, _z, _cx, _cy) in CAM_KEYS:
            if abs(_t - t_settle) < 1e-6:
                zs = _z * (1 + DRIFT * (t_settle - shot['t_mulai_s']))
                cams = M.Camera(base_for(shot, t_tenang), _cx, _cy, min(zs, ZOOM_MAX))
                mxys = cams.to_screen(*M.geo(*p['marker_ll']))
                rects_s, rects_s_leader, rects_s_occl = _rects_konteks(cams, t_settle, shot, lokasi_pin=(p.get('marker') or {}).get('lokasi'))
                pins_s = _pins_di_layar(cams, shot, t_settle, p['marker']['lokasi'])
                # Fallback juga wajib lolos di kamera awal (v3, sama seperti jalur utama).
                # Kamera settle tenang menurut konstruksi (marker sudah menetap).
                _fase_klip_s = any(
                    (panel_state(q, t_settle) or {}).get('phase') == 'clip'
                    for q in PANELS)
                _konteks_s = [(mxys, rects_s, pins_s, rects_s_leader, True,
                               rects_s_occl, _fase_klip_s, t_settle)] + _konteks[1:]
                off = _loctag_coba(img, _konteks_s, rects_k, pins_k, _ada_klip, rects_k_leader)
                if off is not None:
                    _LOCTAG_OFF[key] = off
                    print('  LOCTAG-FALLBACK: tag lokasi %s lolos di kamera tenang (t=%.3f, off=%s)'
                          % (key, t_settle, off), flush=True)
                    return off
                break
    # Fase B 2026-12-11 (v9): BELAH PER PANEL — tidak ada offset beku tunggal
    # yang lolos di semua panel berkunci sama (Venice: SH009 menuntut R(48,-46)
    # timur-laut karena tag keluarga A, SH026 menuntut A(0,24)/L(-24,54)
    # selatan karena label 'Venice'; himpunan layak disjoin — dibuktikan sweep
    # 65 kandidat). Offset dihitung per panel dari konteks panel itu sendiri,
    # beku per (kunci, ev) — tetap deterministik (tidak tergantung urutan
    # chunk/proses). Kunci TIDAK dimasukkan ke _LOCTAG_HIDDEN: panel lain bisa
    # jadi lolos; yang gagal per-panel dicatat di _LOCTAG_HIDDEN_PANEL.
    # WARIS: panel yang per-panel-nya gagal MEWARISI offset panel pertama
    # berkunci sama yang lolos (bukan disembunyikan) — kasus S2 Zara ev_019:
    # semua 21 kandidat gagal di konteksnya sendiri (pin dikepung label dinamis;
    # R(24,-70) gagal ~1 px pada kotak tile label 'Hungary' di t_tenang),
    # padahal offset itu TAMPIL di v4 dan gerbang v4 lolos (terpotong 0, leader
    # terukur) — veto resolver di sini konservatisme kotak tile, bukan cacat
    # tinta. Menyembunyikan tag adalah regresi yang lebih buruk daripada
    # memakai offset bersama; bila warisan itu cacat, gerbang yang menangkapnya.
    _semua = sorted((q for q in PANELS if ((q.get('marker') or {}).get('lokasi'), q.get('tag')) == key
                     and PANEL_PIECES.get(q['ev'], {}).get('loctag') is not None), key=lambda q: q['masuk'])
    _waris = None
    _waris_dari = None
    for _q in _semua:
        _img_q = PANEL_PIECES[_q['ev']]['loctag']
        _shot_q = SHOT_BY_ID[_q['shot']]
        _tt_q = _q['masuk'] + max(_q['tahan'], 0.1) / 2
        _tin_q = TAG_RUN.get(_q['ev'], {}).get('t_in', _q['masuk'] + 0.2)
        _taw_q = _t_awal_sesudah(_tin_q, _tt_q)
        _ctx_q = _konteks_masa_hidup(_q, _tt_q,
                                     _taw_q if (_taw_q is not None and _taw_q < _tt_q - 1e-6) else None)
        _rk_q, _pk_q, _rkl_q, _klip_q = _klip_geometri(_q, _shot_q, _tt_q)
        _off_q = _loctag_coba(_img_q, _ctx_q, _rk_q, _pk_q, _klip_q, _rkl_q)
        if _off_q is not None:
            _LOCTAG_OFF_PANEL[(key, _q['ev'])] = _off_q
            if _waris is None:
                _waris = _off_q
                _waris_dari = _q['ev']
            print('  LOCTAG-PER-PANEL: tag lokasi %s panel %s offset %s (beku tunggal gagal)'
                  % (key, _q['ev'], _off_q), flush=True)
    for _q in _semua:
        if (key, _q['ev']) not in _LOCTAG_OFF_PANEL:
            if _waris is not None:
                _LOCTAG_OFF_PANEL[(key, _q['ev'])] = _waris
                # Format WAJIB (Opus review v9 Temuan 2 syarat i): "WARIS evX
                # dari evY, alasan: semua N kandidat gagal" — supaya kasus
                # waris dapat diverifikasi dari log render saja.
                print('  LOCTAG-PER-PANEL-WARIS: tag lokasi %s panel %s WARIS dari %s '
                      'offset %s, alasan: semua %d kandidat gagal (per-panel)'
                      % (key, _q['ev'], _waris_dari, _waris, len(_LOCTAG_CANDS)), flush=True)
            else:
                _LOCTAG_HIDDEN_PANEL.add((key, _q['ev']))
                print('  TERTUNDA-RINTANGAN: tag lokasi %s panel %s tanpa posisi lolos (per-panel)'
                      % (key, _q['ev']), flush=True)
    if (key, p_minta['ev']) in _LOCTAG_OFF_PANEL:
        return _LOCTAG_OFF_PANEL[(key, p_minta['ev'])]
    return None


def _resolve_loctag(p, img, shot):
    """Offset tag lokasi p; _resolve_loctag_inti + resolver offset kliping
    generik per panel (2026-12-12, lihat _CLIP_CANDS). Trial kliping HANYA
    bila hasil inti buruk untuk kunci ini — ada panel se-kunci tanpa offset
    tag, atau kliping se-kunci menutupi tag terpilih — dan hanya non-pilot
    (frame pilot beku). Kandidat kliping diterapkan sama ke semua panel
    se-kunci yang berfase kliping (posisi kliping tidak melompat antar
    panel lokasi yang sama), lalu tag di-resolve ulang dari nol; kandidat
    diterima hanya bila semua panel se-kunci dapat offset DAN kliping tidak
    lagi menutupi tag DAN _klip_kandidat_aman. Bila tidak ada kandidat yang
    diterima, cache + offset kliping lama dipulihkan persis (perilaku lama,
    termasuk tag yang tetap disembunyikan — mis. SAINT-GILLES ev_065:
    kegagalannya label/leader di sekeliling marker, bukan kliping)."""
    key = ((p.get('marker') or {}).get('lokasi'), p.get('tag'))
    if PILOT or key in _CLIP_TRIED or CAM_KEYS is None:
        return _resolve_loctag_inti(p, img, shot)
    grup = sorted((q for q in PANELS
                   if ((q.get('marker') or {}).get('lokasi'), q.get('tag')) == key
                   and PANEL_PIECES.get(q['ev'], {}).get('loctag') is not None),
                  key=lambda q: q['masuk'])
    grup_klip = [q for q in grup if q['fase_peta'] > 0
                 and PANEL_PIECES[q['ev']]['clip'] is not None]
    if not grup_klip:
        _CLIP_TRIED.add(key)
        return _resolve_loctag_inti(p, img, shot)
    # Log inti ditahan dulu: TERTUNDA-RINTANGAN sementara tidak boleh
    # terbaca sebagai hasil akhir bila trial kliping kemudian meloloskan
    # tag. Log dicetak apa adanya bila tidak ada trial / trial gagal.
    _log_inti = ''
    if os.environ.get('MC_DEBUG_LOCTAG'):
        off = _resolve_loctag_inti(p, img, shot)
    else:
        import contextlib, io
        _buf = io.StringIO()
        with contextlib.redirect_stdout(_buf):
            off = _resolve_loctag_inti(p, img, shot)
        _log_inti = _buf.getvalue()
    buruk = (any(_off_tag_panel(key, q) is None for q in grup)
             or _klip_menutupi_tag(key, grup))
    _CLIP_TRIED.add(key)
    if not buruk:
        sys.stdout.write(_log_inti)
        return off
    # Snapshot cache kunci ini untuk dipulihkan bila semua kandidat gagal.
    snap_off = _LOCTAG_OFF.get(key)
    snap_hidden = key in _LOCTAG_HIDDEN
    snap_panel = {q['ev']: _LOCTAG_OFF_PANEL.get((key, q['ev'])) for q in grup}
    snap_hidden_panel = {q['ev'] for q in grup
                         if (key, q['ev']) in _LOCTAG_HIDDEN_PANEL}
    snap_klip = {q['ev']: _CLIP_OFF_RESOLVED.get(q['ev']) for q in grup_klip}
    # Kandidat yang hanya lolos lewat WARIS (offset warisan panel lain =
    # semua kandidat panel itu sendiri gagal) bukan sukses penuh (review
    # Opus 2026-12-12 penahan A): utamakan kandidat tanpa WARIS; kandidat
    # WARIS pertama disimpan sebagai cadangan dan lognya tetap dicetak
    # (format WARIS wajib) bila akhirnya dipakai.
    cadangan_waris = None
    for cand in _CLIP_CANDS:
        if all(cand == _clip_off(q['ev']) for q in grup_klip):
            continue
        if not _klip_kandidat_aman(grup_klip, cand):
            continue
        _LOCTAG_OFF.pop(key, None)
        _LOCTAG_HIDDEN.discard(key)
        for q in grup:
            _LOCTAG_OFF_PANEL.pop((key, q['ev']), None)
            _LOCTAG_HIDDEN_PANEL.discard((key, q['ev']))
        for q in grup_klip:
            _CLIP_OFF_RESOLVED[q['ev']] = cand
        _log_trial = ''
        if os.environ.get('MC_DEBUG_LOCTAG'):
            _resolve_loctag_inti(p, img, shot)
        else:
            # Log trial ditahan; log kandidat yang DITERIMA dicetak apa
            # adanya di bawah (termasuk baris WARIS berformat wajib),
            # log kandidat gagal tidak terbaca sebagai hasil akhir.
            import contextlib, io
            _buf = io.StringIO()
            with contextlib.redirect_stdout(_buf):
                _resolve_loctag_inti(p, img, shot)
            _log_trial = _buf.getvalue()
        if (all(_off_tag_panel(key, q) is not None for q in grup)
                and not _klip_menutupi_tag(key, grup)):
            if 'WARIS' in _log_trial and cadangan_waris is None:
                cadangan_waris = (cand, _log_trial,
                                  _LOCTAG_OFF.get(key), key in _LOCTAG_HIDDEN,
                                  {q['ev']: _LOCTAG_OFF_PANEL.get((key, q['ev']))
                                   for q in grup},
                                  {q['ev'] for q in grup
                                   if (key, q['ev']) in _LOCTAG_HIDDEN_PANEL})
                continue
            if 'WARIS' in _log_trial:
                continue    # cadangan WARIS pertama sudah ada; cari tanpa WARIS
            sys.stdout.write(_log_trial)
            print('  KLIP-OFFSET-PER-PANEL: tag lokasi %s panel %s offset '
                  'kliping %s (tag %s; bawahan %s menutupi/menggagalkan tag)'
                  % (key, ','.join(q['ev'] for q in grup_klip), cand,
                     _off_tag_panel(key, p), CLIP_OFF), flush=True)
            return _off_tag_panel(key, p)
    if cadangan_waris is not None:
        cand, _log_trial, _off_w, _hid_w, _panel_w, _hidpanel_w = cadangan_waris
        _LOCTAG_OFF.pop(key, None)
        if _off_w is not None:
            _LOCTAG_OFF[key] = _off_w
        _LOCTAG_HIDDEN.discard(key)
        if _hid_w:
            _LOCTAG_HIDDEN.add(key)
        for q in grup:
            _LOCTAG_OFF_PANEL.pop((key, q['ev']), None)
            if _panel_w[q['ev']] is not None:
                _LOCTAG_OFF_PANEL[(key, q['ev'])] = _panel_w[q['ev']]
            _LOCTAG_HIDDEN_PANEL.discard((key, q['ev']))
            if q['ev'] in _hidpanel_w:
                _LOCTAG_HIDDEN_PANEL.add((key, q['ev']))
        for q in grup_klip:
            _CLIP_OFF_RESOLVED[q['ev']] = cand
        sys.stdout.write(_log_trial)
        print('  KLIP-OFFSET-PER-PANEL-WARIS: tag lokasi %s panel %s offset '
              'kliping %s (tag %s) — diterima dengan WARIS, tidak ada '
              'kandidat tanpa WARIS' % (key, ','.join(q['ev'] for q in grup_klip),
                                        cand, _off_tag_panel(key, p)), flush=True)
        return _off_tag_panel(key, p)
    # Semua kandidat gagal: pulihkan persis keadaan sebelum trial.
    _LOCTAG_OFF.pop(key, None)
    if snap_off is not None:
        _LOCTAG_OFF[key] = snap_off
    _LOCTAG_HIDDEN.discard(key)
    if snap_hidden:
        _LOCTAG_HIDDEN.add(key)
    for q in grup:
        _LOCTAG_OFF_PANEL.pop((key, q['ev']), None)
        if snap_panel[q['ev']] is not None:
            _LOCTAG_OFF_PANEL[(key, q['ev'])] = snap_panel[q['ev']]
        _LOCTAG_HIDDEN_PANEL.discard((key, q['ev']))
        if q['ev'] in snap_hidden_panel:
            _LOCTAG_HIDDEN_PANEL.add((key, q['ev']))
    for q in grup_klip:
        _CLIP_OFF_RESOLVED.pop(q['ev'], None)
        if snap_klip[q['ev']] is not None:
            _CLIP_OFF_RESOLVED[q['ev']] = snap_klip[q['ev']]
    sys.stdout.write(_log_inti)
    print('  KLIP-OFFSET-GAGAL: tag lokasi %s panel %s — tidak ada kandidat '
          'offset kliping yang meloloskan tag tanpa penutupan baru; '
          'offset lama dipertahankan' % (key, ','.join(q['ev'] for q in grup_klip)),
          flush=True)
    return off


def _resolve_tag_sekunder(e):
    """Offset beku tag sekunder e (sekali, di-cache di entri); None bila
    tidak ada kandidat lolos -> tag tidak digambar dan nama wajibnya tetap
    GAGAL di gerbang (bukan diloloskan dari deklarasi plan). Konteks =
    sampel 0,5 dtk sepanjang shot-nya lewat _konteks_satu yang sama dengan
    tag panel (label baked/dinamis, panel sadar-fase/kliping, kartu, rel,
    subtitle, pin lain, Voronoi sampel tenang, leader vs panel/kartu/label
    dinamis), DITAMBAH kotak tag panel aktif (berjangkar marker shot, sama
    seperti frame()) dan tag sekunder lain yang sudah ter-resolve sebagai
    rintangan kotak + leader — tag sekunder mengalah kepada tag panel yang
    sudah beku, bukan sebaliknya. Kandidat yang hilang tertutup kliping
    sampai akhir shot (sembunyi_klip > 0) atau tertutup penuh occluder di
    mayoritas konteks ditolak: nama wajib harus benar-benar tampak."""
    if e['off_selesai']:
        return e['off']
    e['off_selesai'] = True
    if e['img'] is None:
        return None
    # Offset tag panel dibekukan dulu (urutan deterministik, tidak
    # tergantung frame pertama yang kebetulan meminta tag sekunder).
    for _p in PANELS:
        _img = (PANEL_PIECES.get(_p['ev']) or {}).get('loctag')
        if _img is not None:
            _resolve_loctag(_p, _img, SHOT_BY_ID[_p['shot']])
    shot = SHOT_BY_ID[e['shot']]
    pseudo = dict(marker=dict(e['marker']), marker_ll=e['marker_ll'],
                  ev=e['shot'], tag=e['tag'])
    ts, t = [], shot['t_mulai_s'] + 0.5
    while t < shot['t_selesai_s'] - 0.05:
        ts.append(t)
        t += 0.5
    ts.append((shot['t_mulai_s'] + shot['t_selesai_s']) / 2)
    konteks = []
    for t in sorted(set(round(x, 3) for x in ts)):
        mxy, rects, pins, rects_leader, tenang, occluders, fase_klip, _t = \
            _konteks_satu(pseudo, t)
        tambahan = []
        _sh, xy_shot = _xy_marker_shot(t)
        active = [p for p in PANELS if panel_state(p, t) is not None]
        if xy_shot is not None:
            for p in active:
                st = panel_state(p, t)
                if st is None or st['phase'] not in ('full', 'clip'):
                    continue
                tr = _tag_rantai(p, t, active)
                if tr is None:
                    continue
                akar, img_p, env_in, env_out = tr
                if not (env_in <= t < env_out):
                    continue
                off_p = _resolve_loctag(akar, img_p, SHOT_BY_ID[akar['shot']])
                if off_p is not None:
                    tambahan.append(_tag_vis_box(
                        img_p, xy_shot[0] + off_p[0], xy_shot[1] + off_p[1], 1.0))
        for lain in TAG_SEKUNDER:
            if lain is e or not lain['off_selesai'] or lain['off'] is None:
                continue
            if lain['t_in'] <= t < lain['t_out']:
                tambahan.append(_tag_vis_box(
                    lain['img'], mxy[0] + lain['off'][0],
                    mxy[1] + lain['off'][1], 1.0))
        konteks.append((mxy, rects + tambahan, pins,
                        rects_leader + tambahan, tenang, occluders,
                        fase_klip, t))
    hasil = _loctag_coba_kandidat(e['img'], konteks, None, None, False)
    if hasil is None or hasil[1] > 0:
        jauh = _loctag_coba_kandidat(e['img'], konteks, None, None, False,
                                     kandidats=_LOCTAG_CANDS_JAUH)
        if jauh is not None and jauh[1] == 0:
            hasil = jauh
            print('  TAG-SEKUNDER-KANDIDAT-JAUH: tag sekunder %s %s offset %s'
                  % (e['tag'], e['shot'], hasil[0]), flush=True)
    if hasil is None or hasil[1] > 0:
        print('  TERTUNDA-RINTANGAN: tag sekunder %s %s tanpa posisi lolos '
              'yang tampak sampai akhir shot' % (e['tag'], e['shot']),
              flush=True)
        return None
    off = hasil[0]
    tertutup = 0
    for (mxy, _r, _p, _rl, _tenang, occluders, _fk, _t) in konteks:
        box = _tag_vis_box(e['img'], mxy[0] + off[0], mxy[1] + off[1], 1.0)
        if any(_rect_contains(oc, box) for oc in occluders):
            tertutup += 1
    if tertutup * 2 > len(konteks):
        print('  TERTUNDA-RINTANGAN: tag sekunder %s %s tertutup penuh '
              'occluder di %d/%d konteks' % (e['tag'], e['shot'], tertutup,
                                             len(konteks)), flush=True)
        return None
    e['off'] = off
    print('  TAG-SEKUNDER: %s %s offset %s (marker %s, panel aktif tetap)'
          % (e['tag'], e['shot'], off, e['lokasi']), flush=True)
    return off


def _tag_sekunder_aktif(shot, t):
    """[(entri, img, off, alpha)] tag sekunder shot ini yang tampil pada t
    (envelope slap t_in..t_out + pudar narasi seperti tag panel)."""
    out = []
    for e in TAG_SEKUNDER:
        if e['shot'] != shot['id'] or not (e['t_in'] <= t < e['t_out']):
            continue
        off = _resolve_tag_sekunder(e)
        if off is None or e['img'] is None:
            continue
        _s, a = AK.piece_env(t, e['t_in'], e['t_out'])
        a *= _faktor_pudar_tag(shot, t, e['tag'])
        if a > 0:
            out.append((e, e['img'], off, a))
    return out


def _kotak_list(panel_box):
    """Normalisasi argumen kotak panel: None -> [], satu kotak (x0,y0,x1,y1) -> [kotak],
    daftar kotak -> daftar itu. Dipakai _pin_tampak/_tag_box_tampak supaya pemanggil
    boleh memberi PANEL_BOX nominal (penempatan konservatif, mis. resolver) atau
    daftar kotak TERLIHAT per potongan (sembunyi akurat, frame())."""
    if not panel_box:
        return []
    if isinstance(panel_box[0], (int, float)):
        return [panel_box]
    return list(panel_box)


def _pin_tampak(xy, panel_box):
    """Pin tampil? False bila pin di luar area peta atau di balik panel/kartu.
    Fase B 2026-12-11 (b) butir 2: panel diuji terhadap kotak TERLIHAT per
    potongan (bila pemanggil memberi daftar), bukan PANEL_BOX nominal — pin di
    celah antar potongan tidak lagi dianggap di balik panel."""
    if xy is None:
        return False
    x, y = xy
    if not (0 <= x < MAP_W and 0 <= y < MAP_H):
        return False
    for b in _kotak_list(panel_box):
        if b[0] <= x < b[2] and b[1] <= y < b[3]:
            return False
    if CARD_BOX[0] <= x < CARD_BOX[2] and CARD_BOX[1] <= y < CARD_BOX[3]:
        return False
    return True


# Ambang sembunyi tag (Fase B 2026-12-11, Temuan 5 Opus review v7): tag
# disembunyikan utuh hanya bila bagian yang tertutup panel/kartu BENAR-BENAR
# berarti — tumpang > 8 px di KEDUA dimensi pada satu kotak penutup, atau
# > 10% luas tampak tag. Sliver 2 px (tag keluarga D SH010 t=60: tampak 98%
# di v6, hilang total di v7 karena PANEL_BOX nominal memberi tumpang 2 px)
# TIDAK menyembunyikan; tumpang 24 px (tag keluarga C SH006) tetap sembunyi.
TAG_TUTUP_PX = 8
TAG_TUTUP_FR = 0.10
# Ambang lintasan-inti label dinamis (Opus review v7 Temuan 4 butir 1): leader hanya
# menyembunyikan label dinamis bila melintasi kotak INTI tinta (dyn_core_rect)
# dengan lintasan > N px. N=40 dari probe visual (frame paksa-tampil + z-order baru,
# 2026-12-11): lintasan terpanjang yang masih terbaca dengan mata adalah 35,9 px
# ('Champagne' SH025 f4581; 'France' SH025 f4760 35,2 px, tiga leader); lintasan
# 44,2/51,8 px ('France' f4591/f4581) terjadi pada label yang SUDAH tertutup kotak
# panel (strip judul) — bukan kasus leader — jadi tidak menetapkan N. Lintasan
# >40 px pada label yang tidak tertutup kotak BELUM PERNAH teramati di S1/S2
# (sapuan chord 2026-12-11: maks S1 51,8 px [tertutup kotak], maks S2 35,9 px);
# bila muncul, label disembunyikan dan gerbang (b) menandainya sebagai pelanggaran
# 'tertindih leader' — alasan sah itu BELUM diterima gerbang (b) (skrip milik T5
# Opus); bila muncul, eskalasi ke Skipper, jangan ubah N diam-diam.
DYN_CORE_N_PX = 40


def _tag_box_tampak(img, tx, ty, s, panel_box):
    """Kotak tampak tag tampil utuh? False bila keluar peta / tertutup panel/kartu
    melebihi ambang (TAG_TUTUP_PX / TAG_TUTUP_FR). Fase B 2026-12-11 (b) butir 2:
    panel diuji terhadap kotak TERLIHAT per potongan (bila pemanggil memberi
    daftar), bukan PANEL_BOX nominal."""
    box = _tag_vis_box(img, tx, ty, s)
    if box[0] < 0 or box[1] < 0 or box[2] > MAP_W or box[3] > MAP_H:
        return False
    luas = max(1.0, (box[2] - box[0]) * (box[3] - box[1]))
    tertutup = 0.0
    for cb in _kotak_list(panel_box) + [CARD_BOX]:
        ox = min(box[2], cb[2]) - max(box[0], cb[0])
        oy = min(box[3], cb[3]) - max(box[1], cb[1])
        if ox > 0 and oy > 0:
            if ox > TAG_TUTUP_PX and oy > TAG_TUTUP_PX:
                return False
            tertutup += ox * oy
    if tertutup / luas > TAG_TUTUP_FR:
        return False
    return True


def _pin_tag_xy(px, py, d, sc):
    """Posisi layar kiri-atas tag pin keluarga (ronde 2 segmen-01 butir 2).
    Pilot (PROLOG_ROLLCALL): berjangkar dunia — tag_off × sc (perilaku lama,
    tag_off dihitung layout pada kamera dunia cam0).
    Plan-pin (non-pilot): OFFSET LAYAR — tag_off dipakai mentah sebagai offset
    layar dari posisi layar pin; di kamera prolog yang di-zoom (sc 1,4–2,2)
    tag tidak lagi terlempar ratusan px dari pin-nya dan tetap dekat pin.
    Dipakai frame() (cakram/leader/tempel) dan _segmen_penutup (S1 leader pin)
    supaya geometri leader dan penutup selalu sama."""
    if PROLOG_ROLLCALL:
        return px + d['tag_off'][0] * sc, py + d['tag_off'][1] * sc
    return px + d['tag_off'][0], py + d['tag_off'][1]


def _psep_pin(t, cam):
    """Offset PSEP cakram pin keluarga pada t (m4.pin_separation) — dipakai
    frame() (PSEP_NOW), _pin_tag_menyesatkan, _segmen_penutup, _kotak_penutup.
    {} bila t >= PROLOG_END (tidak ada pin)."""
    if t >= PROLOG_END:
        return {}
    act = {}
    for fam, d in AK.TILES.items():
        if d.get('kind') == 'pin' and t >= d['t_in']:
            act[fam] = cam.to_screen(*M.geo(*d['place']))
    ax0, ay0 = cam.to_screen(*M.geo(*CONST_LL))
    if t >= ANCHOR_IN_PLAN:
        act['B'] = (ax0, ay0)
    return m4.pin_separation(act, 10, cam.zoom, sorted(act, key=lambda f: PIN_IN_PLAN[f]))


def _lingkaran_kena_kotak(qx, qy, r, box):
    """True bila lingkaran (qx,qy,r) menyentuh kotak box (x0,y0,x1,y1)."""
    cx = min(max(qx, box[0]), box[2])
    cy = min(max(qy, box[1]), box[3])
    return (qx - cx) ** 2 + (qy - cy) ** 2 <= r * r


def _pin_tag_menyesatkan(tx, ty, img, s, disc_xy, t, cam, shot, psep, panel_box):
    """True bila tag pin (non-pilot) menyesatkan pada t (ronde 2 butir 2,
    perluasan B1-c): (1) pusat kotak TAMPAK tag lebih dekat ke pin/marker lain
    daripada ke pin sendiri (cek_tag_terdekat (1)); (2) kotak tag menutupi
    cakram pin/marker lain (cek_tag_terdekat (2), cakram r=12: pin 10, bintang
    capital aktif 11, marker lampau <= 7). Titik lain = cakram pin keluarga lain
    yang tampil + titik benar pin yang digeser PSEP + anchor + marker
    aktif/lampau (bukan wilayah) yang tampil — cerminan titik_tampil gerbang
    (rekaman draw, bukan piksel). Titik dalam 4 px dari pin sendiri diabaikan
    seperti gerbang. Pusat tag dari _tag_vis_box (kotak tampak, bukan kotak
    gambar penuh) supaya sama dengan pusat mask yang diukur gerbang.
    Hanya dipanggil jalur non-pilot; pilot memakai perilaku lama."""
    box = _tag_vis_box(img, tx, ty, s)
    cx, cy = (box[0] + box[2]) / 2.0, (box[1] + box[3]) / 2.0
    pts = []
    for fam2, d2 in AK.TILES.items():
        if d2.get('kind') != 'pin' or t < d2['t_in']:
            continue
        if E_PIN_HIDE_T is not None and fam2 == 'E' and t >= E_PIN_HIDE_T:
            continue
        px2, py2 = cam.to_screen(*M.geo(*d2['place']))
        o2 = psep.get(fam2)
        dx2, dy2 = (px2 + o2[0], py2 + o2[1]) if o2 else (px2, py2)
        if not _pin_tampak((dx2, dy2), panel_box):
            continue
        pts.append((dx2, dy2))
        if o2:
            pts.append((px2, py2))          # titik benar pin yang digeser PSEP
    if t >= ANCHOR_IN_PLAN:
        pts.append(cam.to_screen(*M.geo(*CONST_LL)))
    mt2 = shot.get('mt') or {}
    for mk in (mt2.get('marker') or []) + (mt2.get('marker_lampau') or []):
        loc = mk.get('lokasi')
        if loc not in MARKER_LATLON:
            continue
        kind = mk.get('jenis') or mk.get('tipe')
        if kind is None and mk.get('ev'):
            kind = EV_INFO.get(mk['ev'], {}).get('kind', 'other')
        if kind == 'wilayah':
            continue
        xy = cam.to_screen(*M.geo(*MARKER_LATLON[loc]))
        if 0 <= xy[0] < MAP_W and 0 <= xy[1] < MAP_H:
            pts.append(xy)
    d_own = math.hypot(cx - disc_xy[0], cy - disc_xy[1])
    for qx, qy in pts:
        if math.hypot(qx - disc_xy[0], qy - disc_xy[1]) <= 4.0:
            continue                       # titik berimpit dengan pin sendiri
        if math.hypot(cx - qx, cy - qy) <= d_own:
            return True                    # (1) pusat lebih dekat ke pin lain
        if _lingkaran_kena_kotak(qx, qy, 12, box):
            return True                    # (2) kotak menutupi cakram lain
    return False


def _tag_rantai(p, t, active_panels):
    """(panel akar, gambar tag, t_in, t_out) tag lokasi rantai p, atau None bila panel p tidak
    menggambar tag pada t: tanpa tag lokasi, atau ada anggota rantai yang lebih baru juga aktif
    (tag rantai digambar SEKALI per frame, oleh anggota aktif terbaru)."""
    run = TAG_RUN.get(p['ev'])
    if run is None:
        return None
    akar = PANEL_BY_EV[run['akar']]
    img = PANEL_PIECES[akar['ev']].get('loctag')
    if img is None:
        return None
    for q in active_panels:
        if q is not p and q['ev'] in run['anggota'] and q['masuk'] > p['masuk']:
            st = panel_state(q, t)
            if st and st['phase'] in ('full', 'clip'):
                return None
    return akar, img, run['t_in'], run['t_out']


def _fase2_tag(shot, t):
    """(lokasi, img_tag, off, t_in, t_out) marker fase 2 shot dua_beat yang tampil
    pada t (§5.1), atau None. Marker tampil sejak tiba_s sampai akhir shot; tag +
    offset BEKU dipakai ulang dari panel marker itu sendiri (ev_007: 'THE STEPPE')
    — marker, tag, dan offset sama, hanya shot-nya berbeda (kunci resolver sama).
    Wilayah (R6): tag saja, tanpa dot — dot-nya digambar frame() hanya untuk
    marker titik; di sini leader memakai r_dot=1 seperti tag lokasi wilayah."""
    km = (shot.get('mt') or {}).get('kamera') or {}
    fase = km.get('fase') or []
    if len(fase) < 2:
        return None
    f2 = fase[1]
    dari = f2.get('dari_s')
    tiba = f2.get('tiba_s') or (dari + f2.get('gerak_durasi_s', 2.0) if dari is not None else None)
    if tiba is None or not (tiba <= t < shot['t_selesai_s']):
        return None
    db = ((shot.get('event') or {}).get('dua_beat') or {}).get('marker_fase_2') or {}
    lokasi = db.get('lokasi') or f2.get('pusat')
    tag_txt = db.get('tag')
    if not lokasi:
        return None
    asal = next((p for p in PANELS
                 if (p.get('marker') or {}).get('lokasi') == lokasi
                 and (tag_txt is None or p.get('tag') == tag_txt)), None)
    if asal is None:
        return None
    img = PANEL_PIECES[asal['ev']].get('loctag')
    if img is None:
        return None
    off = _resolve_loctag(asal, img, SHOT_BY_ID[asal['shot']])
    if off is None:
        return None
    return lokasi, img, off, tiba, shot['t_selesai_s']


# ------------------------------------------------------------------ label: sembunyi UTUH (S1)
# Perbaikan tes 30 dtk 2026-12-10 butir 3 (map-collage-events §3 S1 + §7 "Tidak ada teks
# terpotong"). Label base (komponen lapisan label, M.label_components) dan label dinamis L16
# yang di suatu frame akan TERPOTONG — melintas tepi area peta / safe-area 16 px kiri-atas /
# rel / band subtitle, atau tertutup sebagian kotak panel penuh (+ mengecil), kliping, kartu
# kiri atas, kotak tag lokasi (rev. 2026-12-10, rakit segmen-01), kotak label dinamis lain,
# atau dilintasi segmen leader (rev. 2026-12-10, S1 leader) — disembunyikan UTUH di frame
# itu. Pudar 0,5 dtk (sama dengan padam L16) terjadi SEBELUM dan SESUDAH selang terpotong
# (pandang-depan atas kunci kamera + jadwal panel yang sudah pasti), jadi glif tidak pernah
# tampak sebagian. Label yang seluruhnya di luar area peta tidak dihitung (tidak tampak,
# bukan terpotong). Celah yang diketahui: leader keluarga prolog belum masuk penutup
# (butuh PSEP frame; tidak ada pelanggaran dari mereka di segmen-01).
LABEL_SAFE = 16
LABEL_FADE_FR = 15                 # 0,5 dtk @30 fps
_LABEL_VIS = None                  # dict(base=[[alpha per frame] per komponen], dyn={i: [...]})
LABEL_BASE_ALPHA = {}              # dibaca cek_terpotong: {indeks komponen: alpha} frame terakhir


class _CamRingan:
    def __init__(self, cx, cy, zoom):
        self.cx, self.cy = cx, cy
        self.zoom = min(zoom, ZOOM_MAX)
        self.s = self.zoom * MAP_W / M.BASE.width

    def to_screen(self, x, y):
        return ((x - self.cx) * self.s + MAP_W / 2, (y - self.cy) * self.s + MAP_H / 2)


def _cam_frame(t):
    shot = shot_at(t)
    zoom, cx, cy = cam_at(t)
    return _CamRingan(cx, cy, zoom * (1 + DRIFT * (t - shot['t_mulai_s']))), shot


_PANEL_VIS_CACHE = {}   # ev -> {'paint'/'frozen'/'fact'/'datetag': (vis_bbox, w, h)}


def _vis_box_layar(px, py, vis, w, h, s):
    """Kotak layar bagian TAMPAK (alpha>=200) potongan yang ditempel paste_env
    di (px,py) skala s (pusat tetap)."""
    vx0, vy0, vx1, vy1 = vis
    ox, oy = px + (w - w * s) / 2, py + (h - h * s) / 2
    return (ox + vx0 * s, oy + vy0 * s, ox + vx1 * s, oy + vy1 * s)


def _panel_vis_boxes(p, t, cam, mk):
    """Kotak TERLIHAT panel p pada t (Fase B 2026-12-11, perbaikan (b) butir 2,
    Opus review v7): kotak per POTONGAN dari piksel/geometri nyata — BUKAN
    PANEL_BOX nominal. 'full': lukisan + lembar fakta + datetag (skala slap s);
    'shrink': lukisan beku mengecil (interpolasi ease_io ke kliping) + lembar
    fakta/datertag yang masih memudar (fade>0); 'clip': kotak kliping.
    PANEL_BOX tetap dipakai sebagai KOTAK PENEMPATAN (resolver/_pin_tampak
    konservatif) — jangan satukan dengan kotak sembunyi ini."""
    st = panel_state(p, t)
    if st is None:
        return []
    pieces = PANEL_PIECES[p['ev']]
    ev = p['ev']
    if ev not in _PANEL_VIS_CACHE:
        _paint = _paint_full(p, 0.5)
        _frozen = _paint_frozen(p)
        _fact = pieces['fact']
        _dt = pieces.get('datetag')
        _PANEL_VIS_CACHE[ev] = {
            'paint': (AK.vis_bbox(_paint), _paint.width, _paint.height),
            'frozen': (AK.vis_bbox(_frozen), _frozen.width, _frozen.height),
            'fact': (AK.vis_bbox(_fact), _fact.width, _fact.height),
            'datetag': (AK.vis_bbox(_dt), _dt.width, _dt.height) if _dt is not None else None,
        }
    cv = _PANEL_VIS_CACHE[ev]
    out = []
    if st['phase'] == 'full':
        s, _a = st['alpha']
        v, w, h = cv['paint']
        out.append(_vis_box_layar(PAINT_XY[0], PAINT_XY[1], v, w, h, s))
        v, w, h = cv['fact']
        out.append(_vis_box_layar(FACT_XY[0], FACT_XY[1], v, w, h, s))
        if cv['datetag'] is not None:
            v, w, h = cv['datetag']
            out.append(_vis_box_layar(DATETAG_XY[0], DATETAG_XY[1], v, w, h, s))
    elif st['phase'] == 'shrink':
        e = AK.ease_io(st['prog'])
        fade = max(0.0, 1.0 - st['prog'] / 0.35)
        xy = cam.to_screen(*M.geo(*MARKER_LATLON[mk])) if mk in MARKER_LATLON else None
        # cermin frame(): tanpa marker, pusat mengecil = (0,0).
        _co = _clip_off(p['ev'])
        ccx = (PAINT_XY[0] + PAINT_WH[0] / 2) + ((xy[0] + _co[0]) - (PAINT_XY[0] + PAINT_WH[0] / 2)) * e if xy is not None else 0
        ccy = (PAINT_XY[1] + PAINT_WH[1] / 2) + ((xy[1] + _co[1]) - (PAINT_XY[1] + PAINT_WH[1] / 2)) * e if xy is not None else 0
        scale = 1.0 - (1.0 - CLIP_SCALE) * e
        v, w, h = cv['frozen']
        out.append(_vis_box_layar(ccx - w / 2, ccy - h / 2, v, w, h, scale))
        if fade > 0:
            v, w, h = cv['fact']
            out.append(_vis_box_layar(FACT_XY[0], FACT_XY[1], v, w, h, 1.0))
            if cv['datetag'] is not None:
                v, w, h = cv['datetag']
                out.append(_vis_box_layar(DATETAG_XY[0], DATETAG_XY[1], v, w, h, 1.0))
    elif st['phase'] == 'clip' and mk in MARKER_LATLON:
        clip = pieces['clip']
        x, y = cam.to_screen(*M.geo(*MARKER_LATLON[mk]))
        _co = _clip_off(p['ev'])
        x, y = x + _co[0], y + _co[1]
        out.append((x - clip.width / 2, y - clip.height / 2, x + clip.width / 2, y + clip.height / 2))
    return out


def _kotak_penutup(t, cam, shot):
    """Kotak layar yang menutup label pada t: kartu kiri atas, panel penuh/mengecil, kliping,
    dan — rev. 2026-12-10 (rakit segmen-01, S1 tag) — kotak tag lokasi yang sedang tampil
    (fase full/clip, satu per rantai). Tanpa ini label dinamis yang tertutup sebagian oleh
    tag (mis. 'Kingdom of Jerusalem' di bawah tag FUSTAT, SH016–SH024) tetap tampil
    sebagian — persis yang dilarang S1 — karena _kotak_penutup lama hanya mengenal
    panel/kartu/kliping. Kotak dihitung dari offset BEKU resolver (sama seperti frame())."""
    rects = []
    cur, t_in, _t_out = card_at(t)
    im = CARDS.get(cur)
    if im is not None and im.width > 1 and t >= t_in:
        # Fase B 2026-12-11 (b): kotak TERLIHAT kartu (bukan kotak gambar penuh
        # yang membawa bantalan transparan — label 7 px di bawah tinta kartu
        # sempat disembunyikan S1 di SH012 f2188 padahal tintanya tidak
        # menyentuh; SH011 f2055 hanya sentuh 1 px).
        _s_c, _a_c = AK.piece_env(t, t_in, _t_out if _t_out < T_END else None)
        rects.append(_vis_box_layar(14, 10, AK.vis_bbox(im), im.width, im.height, _s_c))
    mk = ((shot.get('mt') or {}).get('marker') or [{}])[0].get('lokasi')
    active_panels = [p for p in PANELS if panel_state(p, t) is not None]
    for p in active_panels:
        st = panel_state(p, t)
        if st is None:
            continue
        # Fase B 2026-12-11 (b) butir 2: kotak TERLIHAT per potongan, bukan PANEL_BOX
        # nominal (kotak nominal mengklaim celah antar potongan + panel yang sudah
        # mengecil — KoJ SH016 f3203, Champagne SH025 f4707, Venice S2 SH002/009/014/016/017).
        rects.extend(_panel_vis_boxes(p, t, cam, mk))
    # tag lokasi yang digambar frame() pada t (fase full/clip; offset beku; posisi =
    # marker shot saat ini + off) — label yang tertutup kotak ini disembunyikan UTUH (S1).
    if mk in MARKER_LATLON:
        mxy = cam.to_screen(*M.geo(*MARKER_LATLON[mk]))
        for p in active_panels:
            st = panel_state(p, t)
            if st is None or st['phase'] not in ('full', 'clip'):
                continue
            tr = _tag_rantai(p, t, active_panels)
            if tr is None:
                continue
            akar, img, env_in, env_out = tr
            if not (env_in <= t < env_out):
                continue
            off = _resolve_loctag(akar, img, SHOT_BY_ID[akar['shot']])
            if off is None:
                continue
            rects.append(_tag_vis_box(img, mxy[0] + off[0], mxy[1] + off[1], 1.0))
    # tag marker sekunder: kotak tag yang digambar frame() pada t — label
    # yang tertutup kotak ini disembunyikan UTUH (S1), sama seperti tag panel.
    for _e, _img_s, _off_s, _a_s in _tag_sekunder_aktif(shot, t):
        if _a_s > 0.5:
            _m_s = cam.to_screen(*M.geo(*_e['marker_ll']))
            rects.append(_tag_vis_box(_img_s, _m_s[0] + _off_s[0],
                                      _m_s[1] + _off_s[1], 1.0))
    # tag marker fase 2 (§5.1): kotak tag yang digambar frame() pada t (offset beku
    # panel asal marker itu) — label yang tertutup kotak ini disembunyikan UTUH (S1).
    _f2 = _fase2_tag(shot, t)
    if _f2 is not None:
        _lok2, _img2, _off2, _tin2, _tout2 = _f2
        _s2, _a2 = AK.piece_env(t, _tin2, _tout2)
        if _a2 > 0.5 and _lok2 in MARKER_LATLON:
            _m2 = cam.to_screen(*M.geo(*MARKER_LATLON[_lok2]))
            rects.append(_tag_vis_box(_img2, _m2[0] + _off2[0], _m2[1] + _off2[1], 1.0))
    # kotak tag pin keluarga yang TAMPIL (ronde 2 butir 2/3, HANYA jalur plan-pin):
    # label base yang tertutup kotak tag pin disembunyikan UTUH (S1), seperti tag
    # lokasi. Syarat tampil SAMA dengan frame() (pin tampak, kotak tag tampak,
    # tidak menyesatkan — _pin_tag_menyesatkan). Pilot dilewati agar _label_vis
    # pilot tidak berubah; tag pin yang disembunyikan tidak menutupi label.
    if t < PROLOG_END and not PROLOG_ROLLCALL:
        _sc4 = cam.s / AK.CAM0_S
        _psep4 = _psep_pin(t, cam)
        # Fase B 2026-12-11 (b) butir 2: kotak TERLIHAT per potongan (fase full/shrink).
        _pb4 = []
        for _p in active_panels:
            _st4 = panel_state(_p, t)
            if _st4 is not None and _st4['phase'] in ('full', 'shrink'):
                _pb4.extend(_panel_vis_boxes(_p, t, cam, mk))
        for _fam4, _d4 in AK.TILES.items():
            if _d4.get('kind') != 'pin':
                continue
            if t < _d4['t_in']:
                continue
            if E_PIN_HIDE_T is not None and _fam4 == 'E' and t >= E_PIN_HIDE_T:
                continue
            _s4, _a4 = AK.piece_env(t, _d4['t_in'], _d4['t_out'])
            if _a4 <= 0.5:
                continue
            _px4, _py4 = cam.to_screen(*M.geo(*_d4['place']))
            if _fam4 == 'B':
                _dx4, _dy4 = cam.to_screen(*M.geo(*CONST_LL))
            else:
                _o4 = _psep4.get(_fam4)
                _dx4, _dy4 = (_px4 + _o4[0], _py4 + _o4[1]) if _o4 else (_px4, _py4)
            if not _pin_tampak((_dx4, _dy4), _pb4):
                continue
            _tx4, _ty4 = _pin_tag_xy(_px4, _py4, _d4, _sc4)
            if not _tag_box_tampak(_d4['tag'], _tx4, _ty4, _s4, _pb4):
                continue
            if _pin_tag_menyesatkan(_tx4, _ty4, _d4['tag'], _s4, (_dx4, _dy4), t, cam, shot, _psep4, _pb4):
                continue
            rects.append(_tag_vis_box(_d4['tag'], _tx4, _ty4, _s4))
    return rects


def _segmen_penutup(t, cam, shot):
    """Segmen leader yang digambar pada t: (e, n) per leader — e di tepi cakram pin,
    n di tepi kotak tujuan (panel/kliping/tag). Cerminan geometri leader frame()
    (AK.leader_geom) supaya S1 tahu label mana yang dilintasi garis putus-putus.
    Rev. 2026-12-10 (rakit segmen-01, S1 leader): leader ÉCRY melintasi label
    dinamis 'France' (11–12 px) dan label base (14–23 px) — garis 2 px itu tetap
    'menutup sebagian' menurut cek_terpotong (ambang 3 px). Rev. ronde 2
    segmen-01: leader tag pin keluarga prolog (jalur plan-pin saja) termasuk —
    bloknya di ATAS return dini shot tanpa marker (SH012) supaya label base
    yang dilintasi leader pin ikut disembunyikan UTUH; pilot dilewati
    (PROLOG_ROLLCALL) sehingga _label_vis pilot tidak berubah."""
    segs = []
    mk = ((shot.get('mt') or {}).get('marker') or [{}])[0].get('lokasi')
    active_panels = [p for p in PANELS if panel_state(p, t) is not None]
    # leader tag keluarga prolog (ronde 2 segmen-01 butir 3): cerminan leader pin
    # yang digambar frame() — HANYA jalur plan-pin (non-pilot); pilot
    # (PROLOG_ROLLCALL) blok ini dilewati sehingga _label_vis pilot tidak
    # berubah. Label base yang dilintasi leader pin disembunyikan UTUH (S1),
    # konsisten dengan leader tag lokasi. Geometri memakai _pin_tag_xy yang sama
    # dengan frame() (offset layar pasca-butir 2) dan posisi cakram PSEP yang
    # sama; syarat tampak/alpha sama dengan blok leader frame().
    if t < PROLOG_END and not PROLOG_ROLLCALL:
        _sc3 = cam.s / AK.CAM0_S
        _psep3 = _psep_pin(t, cam)
        # Fase B 2026-12-11 (b) butir 2: kotak TERLIHAT per potongan (fase full/shrink).
        _pb3 = []
        for _p in active_panels:
            _st3 = panel_state(_p, t)
            if _st3 is not None and _st3['phase'] in ('full', 'shrink'):
                _pb3.extend(_panel_vis_boxes(_p, t, cam, mk))
        for _fam3, _d3 in AK.TILES.items():
            if _d3.get('kind') != 'pin' or _fam3 == 'B':
                continue
            if t < _d3['t_in']:
                continue
            if E_PIN_HIDE_T is not None and _fam3 == 'E' and t >= E_PIN_HIDE_T:
                continue
            _s3, _a3 = AK.piece_env(t, _d3['t_in'], _d3['t_out'])
            if _a3 <= 0.5:
                continue
            _px3, _py3 = cam.to_screen(*M.geo(*_d3['place']))
            _o3 = _psep3.get(_fam3)
            _dx3, _dy3 = (_px3 + _o3[0], _py3 + _o3[1]) if _o3 else (_px3, _py3)
            if not _pin_tampak((_dx3, _dy3), _pb3):
                continue
            _tx3, _ty3 = _pin_tag_xy(_px3, _py3, _d3, _sc3)
            if not _tag_box_tampak(_d3['tag'], _tx3, _ty3, _s3, _pb3):
                continue
            if _pin_tag_menyesatkan(_tx3, _ty3, _d3['tag'], _s3, (_dx3, _dy3), t, cam, shot, _psep3, _pb3):
                continue
            _g3 = AK.leader_geom((_dx3, _dy3), AK.PIN_R + 3, (_tx3, _ty3), _d3['tag'], _s3)
            if _g3 is not None:
                segs.append((_g3[1], _g3[0]))
        _bd3 = AK.TILES['B']
        if t >= _bd3['t_in']:
            _s3, _a3 = AK.piece_env(t, _bd3['t_in'], _bd3['t_out'])
            if _a3 > 0.5:
                _ax3b, _ay3b = cam.to_screen(*M.geo(*CONST_LL))
                _tx3, _ty3 = _pin_tag_xy(_ax3b, _ay3b, _bd3, _sc3)
                if _pin_tampak((_ax3b, _ay3b), _pb3) and _tag_box_tampak(_bd3['tag'], _tx3, _ty3, _s3, _pb3) \
                        and not _pin_tag_menyesatkan(_tx3, _ty3, _bd3['tag'], _s3, (_ax3b, _ay3b), t, cam, shot, _psep3, _pb3):
                    _g3 = AK.leader_geom((_ax3b, _ay3b), 17, (_tx3, _ty3), _bd3['tag'], _s3)
                    if _g3 is not None:
                        segs.append((_g3[1], _g3[0]))
    # leader tag marker sekunder: cerminan leader yang digambar frame().
    for _e, _img_s, _off_s, _a_s in _tag_sekunder_aktif(shot, t):
        if _a_s <= 0.5:
            continue
        _xy_s = cam.to_screen(*M.geo(*_e['marker_ll']))
        _kind_s = _e['marker'].get('jenis') or _e['marker'].get('tipe')
        _r_s = 1 if _kind_s == 'wilayah' else {
            'capital': 12, 'city': 9, 'battle': 11}.get(_kind_s, 8)
        g = AK.leader_geom(_xy_s, _r_s,
                           (_xy_s[0] + _off_s[0], _xy_s[1] + _off_s[1]),
                           _img_s, 1.0)
        if g is not None:
            segs.append((g[1], g[0]))
    if mk not in MARKER_LATLON:
        return segs
    xy = cam.to_screen(*M.geo(*MARKER_LATLON[mk]))
    for p in active_panels:
        st = panel_state(p, t)
        if st is None:
            continue
        pieces = PANEL_PIECES[p['ev']]
        if st['phase'] == 'full':
            a = st['alpha'][1] if isinstance(st['alpha'], tuple) else 1.0
            if a > 0.5:
                g = AK.leader_geom(xy, 11, FACT_XY, pieces['fact'], 1.0)
                if g is not None:
                    segs.append((g[1], g[0]))
        elif st['phase'] in ('shrink', 'clip'):
            clip = pieces['clip']
            if clip is None:
                continue
            _co = _clip_off(p['ev'])
            ccx, ccy = xy[0] + _co[0], xy[1] + _co[1]
            g = AK.leader_geom(xy, 11, (int(ccx - clip.width / 2), int(ccy - clip.height / 2)), clip, 1.0)
            if g is not None:
                segs.append((g[1], g[0]))
        if st['phase'] not in ('full', 'clip'):
            continue
        tr = _tag_rantai(p, t, active_panels)
        if tr is None:
            continue
        akar, img, env_in, env_out = tr
        off = _resolve_loctag(akar, img, SHOT_BY_ID[akar['shot']])
        if off is None:
            continue
        _s, a = AK.piece_env(t, env_in, env_out)
        a *= _faktor_pudar_tag(shot, t, akar.get('tag'))
        if a <= 0.5:
            continue
        r_dot = 1 if p.get('kind') == 'wilayah' else {'capital': 12, 'city': 9, 'battle': 11}.get(p.get('kind'), 8)
        g = AK.leader_geom(xy, r_dot, (xy[0] + off[0], xy[1] + off[1]), img, 1.0)
        if g is not None:
            segs.append((g[1], g[0]))
    # leader marker fase 2 (§5.1): cerminan leader yang digambar frame() — tag
    # THE STEPPE sesudah panel dua_beat tutup (wilayah: r_dot=1).
    _f2 = _fase2_tag(shot, t)
    if _f2 is not None:
        _lok2, _img2, _off2, _tin2, _tout2 = _f2
        if _lok2 in MARKER_LATLON:
            _xy2 = cam.to_screen(*M.geo(*MARKER_LATLON[_lok2]))
            _s2, _a2 = AK.piece_env(t, _tin2, _tout2)
            if _a2 > 0.5:
                g = AK.leader_geom(_xy2, 1, (_xy2[0] + _off2[0], _xy2[1] + _off2[1]), _img2, 1.0)
                if g is not None:
                    segs.append((g[1], g[0]))
    # leader_line label dinamis (garis tipis 1 px dari kotak teks ke titik jangkar
    # polity; rev. 2026-12-10): leader 'France' melintasi label base 'Angevin
    # Empire' (15 px, SH025). Syarat alpha piece_env > 0,5 seperti draw_dyn_label
    # (alpha S1 vd diabaikan — segmen dari label yang S1-sembunyikan ikut masuk,
    # konservatif, efek kecil).
    if t < PROLOG_END:
        for _fam, _nama in (('A', 'Republic of Venice'), ('G', 'Republic of Pisa')):
            if _nama in AK.DYN_PROLOG and t >= PIN_IN_PLAN[_fam]:
                _s, _a = AK.piece_env(t, PIN_IN_PLAN[_fam], PROLOG_END)
                if _a > 0.5:
                    _g = AK.dyn_leader_seg(cam, AK.DYN_PROLOG[_nama])
                    if _g is not None:
                        segs.append(_g)
    else:
        for _i, (_pol, _spec, _t0, _t1) in enumerate(DYN_INTERVALS):
            if _t0 <= t < _t1:
                _s, _a = AK.piece_env(t, _t0, _t1)
                if _a > 0.5:
                    _g = AK.dyn_leader_seg(cam, _spec)
                    if _g is not None:
                        segs.append(_g)
    return segs


def _terpotong(rect, penutup, segs=(), pad_kotak=2):
    """True bila label berkotak layar rect akan tampak SEBAGIAN — tertutup kotak
    penutup (panel/kartu/kliping/tag/label dinamis) ATAU dilintasi segmen leader
    (rev. 2026-12-10, S1 leader; leader 2 px, pad 2 px seperti kotak).
    Rev. Fase B 2026-12-11 (perbaikan (b), Opus review v7 butir 1): label DINAMIS
    dipanggil dengan segs=() dan pad_kotak=0 — leader TIDAK diuji di sini, melainkan
    di _label_vis lewat uji lintasan-inti (kotak inti tinta dyn_core_rect, ambang
    DYN_CORE_N_PX=40 px; bukti visual probe frame paksa-tampil: 'France' f4760 +
    'Champagne' f4617 tetap terbaca walau 3 leader melintasinya, pin Écry di dalam
    kotak label) — dan celah 1 px bersih bukan tumpang (kasus Hungary S2: tag ev_019
    menyentuh sudut label dengan celah 1 px, pad 2 menganggapnya tumpang dan
    menyembunyikan label 37 dtk). Label base tidak berubah (segs penuh,
    pad_kotak=2) — leader 'France' melintasi label base 'Angevin Empire'
    tetap menyembunyikannya (15 px, SH025)."""
    x0, y0, x1, y1 = rect
    if x1 <= 0 or y1 <= 0 or x0 >= MAP_W or y0 >= MAP_H:
        return False                                   # seluruhnya di luar area peta: tidak tampak
    if x0 < LABEL_SAFE or y0 < LABEL_SAFE or x1 > MAP_W or y1 > MAP_H:
        return True
    if any(_rect_overlap(rect, r, pad=pad_kotak) for r in penutup):
        return True
    if segs:
        kotak = (x0 - 2, y0 - 2, x1 + 2, y1 + 2)
        for (p0, p1) in segs:
            if _seg_hit_box(p0, p1, kotak):
                return True
    return False


def _pudar(viol):
    """alpha per frame: 0 di frame terpotong, naik linear ke 1 dalam LABEL_FADE_FR frame dari
    frame terpotong terdekat (ke depan dan ke belakang)."""
    n = len(viol)
    jarak = [10 ** 6] * n
    last = None
    for i in range(n):
        if viol[i]:
            last = i
        if last is not None:
            jarak[i] = i - last
    last = None
    for i in range(n - 1, -1, -1):
        if viol[i]:
            last = i
        if last is not None:
            jarak[i] = min(jarak[i], last - i)
    return [min(1.0, d / LABEL_FADE_FR) for d in jarak]


def _label_vis():
    global _LABEL_VIS
    if _LABEL_VIS is not None:
        return _LABEL_VIS
    # Pre-resolusi offset tag lokasi (S1 tag, 2026-12-10): _kotak_penutup butuh kotak
    # tag yang tampil; offset beku dihitung sekali di sini (di-cache _resolve_loctag)
    # supaya pesan TERTUNDA-RINTANGAN tercetak sekali di depan, bukan tersebar di frame.
    for _p in PANELS:
        _img = (PANEL_PIECES.get(_p['ev']) or {}).get('loctag')
        if _img is not None:
            _resolve_loctag(_p, _img, SHOT_BY_ID[_p['shot']])
    for _e in TAG_SEKUNDER:
        _resolve_tag_sekunder(_e)
    K = M.label_components()
    vb = [[False] * NFRAMES for _ in K['glif']]
    vd = {i: [False] * NFRAMES for i in range(len(DYN_INTERVALS))}
    vdp = {nama: [False] * NFRAMES for nama in ('Republic of Venice', 'Republic of Pisa')}
    for fi in range(NFRAMES):
        t = fi / FPS
        cam, shot = _cam_frame(t)
        pen = _kotak_penutup(t, cam, shot)
        segs = _segmen_penutup(t, cam, shot)
        # kotak label dinamis yang aktif pada t — dipakai sebagai penutup untuk label
        # base (label dinamis menutupi label base di bawahnya, mis. 'Khwarezmid Empire'
        # di atas label base, 7 px) dan untuk label dinamis LAIN (rev. 2026-12-10).
        # dyn_rects: [(indeks interval, kotak layar)] agar label tidak diuji terhadap
        # dirinya sendiri.
        dyn_rects = []
        if t < PROLOG_END:
            for _fam, _nama in (('A', 'Republic of Venice'), ('G', 'Republic of Pisa')):
                if _nama in AK.DYN_PROLOG and t >= PIN_IN_PLAN[_fam]:
                    dyn_rects.append((-1, AK.dyn_screen_rect(cam, AK.DYN_PROLOG[_nama])))
        else:
            for _i, (_pol, _spec, _t0, _t1) in enumerate(DYN_INTERVALS):
                if _t0 <= t < _t1:
                    dyn_rects.append((_i, AK.dyn_screen_rect(cam, _spec)))
        for k, (gx0, gy0, gx1, gy1) in enumerate(K['glif']):
            a0, b0 = cam.to_screen(gx0, gy0)
            a1, b1 = cam.to_screen(gx1, gy1)
            vb[k][fi] = _terpotong((a0, b0, a1, b1), pen + [r for _, r in dyn_rects], segs)
        if t >= PROLOG_END:
            for i, (_pol, spec, t0, t1) in enumerate(DYN_INTERVALS):
                if t0 <= t < t1:
                    # Fase B 2026-12-11 (b): kotak pad 0 untuk uji kotak label
                    # dinamis — kotak pad 2 (bawaan dyn_screen_rect) membuat
                    # sentuh 1 px dengan kartu/panel sudah dihitung tumpang
                    # (SH011 f2055). Uji tepi gerbang (b) juga memakai pad 0.
                    rect_i = AK.dyn_screen_rect(cam, spec, pad=0)
                    lain = [AK.dyn_screen_rect(cam, _spec2, pad=0)
                            for j, (_pol2, _spec2, _t02, _t12) in enumerate(DYN_INTERVALS)
                            if j != i and _t02 <= t < _t12]
                    # Fase B 2026-12-11 (b) Opus v7 butir 1: leader menyembunyikan
                    # label dinamis HANYA bila melintasi kotak INTI tinta
                    # (dyn_core_rect) dengan lintasan > DYN_CORE_N_PX (40 px, dari
                    # probe visual); garis yang hanya menyentuh tepi kotak
                    # estimasi / halo tidak menyembunyikan. Leader SENDIRI label
                    # itu dikecualikan (garisnya bagian dari label; chord-inti 0
                    # di semua kasus terukur). Kotak pad 0 (celah 1 px bersih —
                    # kasus Hungary S2: tag ev_019 menyentuh sudut label, celah
                    # 1 px, pad 2 menganggapnya tumpang dan menyembunyikan label
                    # 37 dtk).
                    core_i = AK.dyn_core_rect(cam, spec)
                    own_i = AK.dyn_leader_seg(cam, spec)
                    lintasi = any(_seg_chord(p0, p1, core_i) > DYN_CORE_N_PX
                                  for (p0, p1) in segs if (p0, p1) != own_i)
                    vd[i][fi] = _terpotong(rect_i, pen + lain, (), pad_kotak=0) or lintasi
        else:
            # ronde 2 butir 3: label dinamis prolog (Venice/Pisa) ikut S1 seperti
            # label dinamis pasca-prolog — sembunyi utuh bila tertutup kotak tag
            # (termasuk kotak tag pin, _kotak_penutup) atau dilintasi leader
            # (termasuk leader pin, _segmen_penutup). Tanpa ini label 'Venice'
            # tertutup 61–63 px oleh kotak tag A di SH011 dan gerbang menandainya.
            for _fam, _nama in (('A', 'Republic of Venice'), ('G', 'Republic of Pisa')):
                if _nama in AK.DYN_PROLOG and t >= PIN_IN_PLAN[_fam]:
                    rect_p = AK.dyn_screen_rect(cam, AK.DYN_PROLOG[_nama], pad=0)
                    lain_p = [AK.dyn_screen_rect(cam, AK.DYN_PROLOG[_n2], pad=0)
                              for _f2, _n2 in (('A', 'Republic of Venice'), ('G', 'Republic of Pisa'))
                              if _n2 != _nama and _n2 in AK.DYN_PROLOG and t >= PIN_IN_PLAN[_f2]]
                    # Fase B 2026-12-11 (b) Opus v7 butir 1: sama seperti interval —
                    # leader hanya menyembunyikan bila melintasi inti > DYN_CORE_N_PX.
                    core_p = AK.dyn_core_rect(cam, AK.DYN_PROLOG[_nama])
                    own_p = AK.dyn_leader_seg(cam, AK.DYN_PROLOG[_nama])
                    lintasp = any(_seg_chord(p0, p1, core_p) > DYN_CORE_N_PX
                                  for (p0, p1) in segs if (p0, p1) != own_p)
                    vdp[_nama][fi] = _terpotong(rect_p, pen + lain_p, (), pad_kotak=0) or lintasp
    _LABEL_VIS = dict(base=[_pudar(v) for v in vb], dyn={i: _pudar(v) for i, v in vd.items()},
                      dyn_prolog={nama: _pudar(v) for nama, v in vdp.items()})
    n_b = sum(1 for v in vb if any(v))
    n_d = sum(1 for v in vd.values() if any(v))
    n_p = sum(1 for v in vdp.values() if any(v))
    print('  label sembunyi-utuh (S1): %d/%d komponen base, %d/%d label dinamis pernah disembunyikan'
          % (n_b, len(vb), n_d, len(vd)), flush=True)
    if n_p:
        print('  label dinamis prolog pernah disembunyikan (S1): %d/2' % n_p, flush=True)
    return _LABEL_VIS


def _lapis_label_tersaring(lab, cam, fi, shot=None, t=None):
    """Kalikan alpha komponen label base dengan alpha sembunyi-utuh frame fi (di tempat)."""
    LABEL_BASE_ALPHA.clear()
    if lab is None:
        return lab
    K = M.label_components()
    vis = _label_vis()['base']
    # Pudar narasi label baked: komponen yang kotak glifnya berimpit
    # terbesar dengan kotak_label_baked instruksi ikut faktor pudar.
    _pudar_komp = {}
    if shot is not None:
        for d in _pudar_narasi(shot, t):
            kb = d.get('kotak_label_baked')
            if not kb:
                continue
            best, best_ov = None, 0
            for kk, (gx0, gy0, gx1, gy1) in enumerate(K['glif']):
                ov = max(0, min(gx1, kb[2]) - max(gx0, kb[0])) * \
                    max(0, min(gy1, kb[3]) - max(gy0, kb[1]))
                if ov > best_ov:
                    best, best_ov = kk, ov
            if best is not None:
                _pudar_komp[best] = d['faktor']
    for k, (x0, y0, x1, y1) in enumerate(K['boxes']):
        a = vis[k][fi] if fi < len(vis[k]) else 1.0
        if k in _pudar_komp:
            a = min(a, _pudar_komp[k])
        LABEL_BASE_ALPHA[k] = a
        if a >= 1.0:
            continue
        sx0, sy0 = cam.to_screen(x0, y0)
        sx1, sy1 = cam.to_screen(x1, y1)
        if sx1 <= 0 or sy1 <= 0 or sx0 >= MAP_W or sy0 >= MAP_H:
            continue
        ix0, iy0 = int(math.floor(sx0)) - 2, int(math.floor(sy0)) - 2
        ix1, iy1 = int(math.ceil(sx1)) + 2, int(math.ceil(sy1)) + 2
        w, h = ix1 - ix0, iy1 - iy0
        if w <= 0 or h <= 0:
            continue
        import numpy as np
        sub = (K['lab'][y0:y1, x0:x1] == k + 1).astype(np.uint8) * 255
        mk = Image.fromarray(sub, 'L').resize((max(1, int(round(sx1 - sx0))), max(1, int(round(sy1 - sy0)))),
                                               Image.BILINEAR)
        kan = Image.new('L', (w, h), 0)
        kan.paste(mk, (int(round(sx0)) - ix0, int(round(sy0)) - iy0))
        kan = kan.filter(ImageFilter.MaxFilter(5)).point(lambda v: 255 if v > 0 else 0)
        # alpha baru = alpha * (1 - mask * (1 - a))
        fak = kan.point(lambda v, _a=a: int(round(255 * (1.0 - (v / 255.0) * (1.0 - _a)))))
        bx0, by0 = max(0, ix0), max(0, iy0)
        bx1, by1 = min(MAP_W, ix1), min(MAP_H, iy1)
        if bx1 <= bx0 or by1 <= by0:
            continue
        fak = fak.crop((bx0 - ix0, by0 - iy0, bx1 - ix0, by1 - iy0))
        reg = lab.crop((bx0, by0, bx1, by1))
        al = ImageChops.multiply(reg.getchannel('A'), fak)
        reg.putalpha(al)
        lab.paste(reg, (bx0, by0))
    return lab


def cek_marker_di_balik_panel():
    """Butir 6a — DIPUTUSKAN Skipper 2026-12-10 20:58: opsi A (lihat Z1_PANEL_ZOOM).
    Untuk tiap panel, frame tenang panel penuh (masuk + 0,4 .. masuk + tahan, tiap 0,25 dtk)
    diperiksa: anchor + marker panel harus terlihat utuh di area peta dan >= 60 px bebas
    dari kotak panel bila kamera di tampilan dunia (zoom <= 1,1, aturan 6a opsi A).
    - 'GAGAL (6a)': tampilan dunia, titik < 60 px dari panel / di luar area peta.
      Gerbang: 0 baris untuk rentang final.
    - 'ANCHOR-DI-BALIK-PANEL (bukan 6a)': zoom > 1,1 (mis. pilot SH010 ev_001 di steppe,
      Z2). Di luar cakupan 6a; dicatat, tata letak tidak diubah (perbaikan SH010 di plan)."""
    out, n_dunia = [], 0
    for p in PANELS:
        t_b = p['masuk'] + max(p['tahan'], 0.5)
        # frame tenang = sesudah gerak kamera terakhir yang selesai di dalam masa tahan
        t_a = p['masuk'] + 0.4
        for k0, k1 in zip(CAM_KEYS, CAM_KEYS[1:]):
            if k0[1:] != k1[1:] and t_a < k1[0] <= t_b:
                t_a = k1[0]
        t_mid = p['masuk'] + max(p['tahan'], 0.1) / 2
        dunia_p = _cam_frame(min(max(t_a, t_mid), T_END - 0.01))[0].zoom \
            <= Z1_PANEL_ZOOM * (1 + DRIFT * 30) + 1e-6
        n_dunia += dunia_p
        # dunia: semua frame tenang tiap 0,25 dtk; selain dunia: frame tengah tahan (seperti dulu)
        ts = [t_a + 0.25 * i for i in range(int((t_b - t_a) / 0.25) + 1)] if dunia_p else [t_mid]
        laporan = {}
        for t in ts:
            if t >= T_END:
                break
            cam, _shot = _cam_frame(t)
            dunia = dunia_p
            titik = [('anchor', CONST_LL)] if t >= ANCHOR_IN_PLAN else []
            if p.get('marker_ll'):
                titik.append(('marker ' + str((p.get('marker') or {}).get('lokasi')), p['marker_ll']))
            for nama, ll in titik:
                x, y = cam.to_screen(*M.geo(*ll))
                m = PANEL_BEBAS_PX if dunia else 12
                di_panel = (PANEL_BOX[0] - m <= x < PANEL_BOX[2] + m
                            and PANEL_BOX[1] - m <= y < PANEL_BOX[3] + m)
                di_luar = not (16 <= x <= MAP_W - 16 and 16 <= y <= MAP_H - 16)
                if di_panel or di_luar:
                    laporan.setdefault((nama, dunia), (x, y, t, cam.zoom))
        for (nama, dunia), (x, y, t, z) in laporan.items():
            # Pengecualian 6a bernomor (DISETUJUI Skipper 2026-12-11 17:46): titik
            # terburuk yang tercatat dibebaskan TERTULIS, bukan dengan melonggarkan
            # ambang — cocokkan ev + nama + t ±0,3 dtk (satu langkah sampel).
            beb = next((e for e in PENGECUALIAN_6A
                        if e['ev'] == p['ev'] and e['nama'] == nama and abs(t - e['t']) <= 0.3), None)
            if beb is not None and dunia:
                print('  LOLOS-PENGECUALIAN [%s]: %s %s di (%d,%d) t=%.2f, jarak %.1f px '
                      '(ambang %d px) — %s (Skipper 2026-12-11 17:46)'
                      % (beb['nomor'], p['ev'], nama, x, y, t, beb['jarak_px'],
                         PANEL_BEBAS_PX, beb['alasan']), flush=True)
                continue
            out.append((p['ev'], nama, round(x), round(y), round(t, 2), dunia))
            if dunia:
                print('  GAGAL (6a): %s %s di (%d,%d) < %d px dari panel / di luar peta pada t=%.2f, '
                      'zoom %.3f' % (p['ev'], nama, x, y, PANEL_BEBAS_PX, t, z), flush=True)
            else:
                print('  ANCHOR-DI-BALIK-PANEL (bukan 6a, zoom %.2f): %s %s di (%d,%d) pada t=%.2f'
                      % (z, p['ev'], nama, x, y, t), flush=True)
    print('  6a opsi A: %d panel di tampilan dunia, %d GAGAL (6a)'
          % (n_dunia, sum(1 for o in out if o[5])), flush=True)
    return out


# ------------------------------------------------------------------ frame
def frame(fi):
    t = fi / FPS
    shot = shot_at(t)
    zoom, cx, cy = cam_at(t)
    zoom = zoom * (1 + DRIFT * (t - shot['t_mulai_s']))   # D4
    cam = M.Camera(base_for(shot, t), cx, cy, min(zoom, ZOOM_MAX))
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    c.paste(cam.render(), (0, 0))
    sc = cam.s / AK.CAM0_S
    mt = shot.get('mt') or {}
    active_panels = [p for p in PANELS if panel_state(p, t) is not None]

    # ---- marker aktif + lampau + denyut (skala layar konstan: ukuran plan) ----
    def marker_xy(loc):
        return cam.to_screen(*M.geo(*MARKER_LATLON[loc])) if loc in MARKER_LATLON else None
    for lm in mt.get('marker_lampau') or []:
        xy = marker_xy(lm['lokasi'])
        if xy is None or not (0 <= xy[0] < MAP_W and 0 <= xy[1] < MAP_H):
            continue
        kind = EV_INFO.get(lm['ev'], {}).get('kind', 'other')
        if kind == 'wilayah':      # R6: wilayah tanpa dot di peta (tag saja)
            continue
        M.memory_marker(c, xy, kind, 1 if lm['ukuran_px'] >= 14 else 6)
    for mk in mt.get('marker') or []:
        xy = marker_xy(mk['lokasi'])
        if xy is None:
            continue
        if mk.get('tipe') == 'wilayah' or mk.get('jenis') == 'wilayah':
            continue               # R6: wilayah tanpa dot di peta (tag saja)
        M.memory_marker(c, xy, mk['jenis'], 0)
    # denyut marker baru: masuk panel, atau shot PETA dengan lokasi baru
    pulse_t = None
    p0 = _shot_panel(shot)
    # cincin denyut SEKALI per event: panel pendamping (rantai tag induk) tidak berdenyut ulang
    if p0 and p0['masuk'] <= t < p0['masuk'] + 0.8 and TAG_RUN.get(p0['ev'], {}).get('akar', p0['ev']) == p0['ev']:
        pulse_t = p0['masuk']
    if pulse_t is not None and mt.get('marker'):
        xy = marker_xy(mt['marker'][0]['lokasi'])
        if xy:
            pulse_ring(c, xy[0], xy[1], 10 + 26 * AK.ease_out3((t - pulse_t) / 0.8),
                       0.7 * (1 - (t - pulse_t) / 0.8))

    # Fase B 2026-12-11 (b) butir 2 + Temuan 5: kotak TERLIHAT per potongan
    # (fase full/shrink) untuk uji sembunyi tag/pin; PANEL_BOX nominal tetap
    # dipakai sebagai kotak penempatan (resolver, anchor).
    _panel_box_now = []
    for _p in active_panels:
        _stn = panel_state(_p, t)
        if _stn is not None and _stn['phase'] in ('full', 'shrink'):
            _panel_box_now.extend(_panel_vis_boxes(
                _p, t, cam, ((shot.get('mt') or {}).get('marker') or [{}])[0].get('lokasi')))

    # PSEP (pemisah pin keluarga) dihitung sekali di sini, dipakai ulang di bawah
    # (pin §1084, tag §1181, dan leader §baru sebelum panel).
    PSEP_NOW = _psep_pin(t, cam)

    # ---- anchor Konstantinopel (K11) — mockup3.anchor untuk semua t:
    # pin di layar, atau panah tepi + jarak bila di luar layar (anchor AK
    # hanya menempel tile di posisi proyeksi, jadi hilang saat off-screen).
    if t >= ANCHOR_IN_PLAN:
        L = Layout(cam)
        L.center_geo = geo_inv(cam.cx, cam.cy)
        L.block(14, 10, 430, 130)          # kartu kiri atas
        L.block(24, 150, 640, 470)         # panel kolase
        L.block(RAIL_X - 16, 0, W, H)      # rel kanan + safe-area 16 px (v6.5: x>=1104)
        L.block(0, 623, 1280, 720)         # band subtitle
        m3.anchor(c, L, cam, 'intact', label_on=False)
        if ANCHOR_IN_PLAN <= t < ANCHOR_IN_PLAN + 0.8:
            ax, ay = cam.to_screen(*M.geo(*CONST_LL))
            if 0 <= ax < MAP_W and 0 <= ay < MAP_H:
                pulse_ring(c, ax, ay, 10 + 26 * AK.ease_out3((t - ANCHOR_IN_PLAN) / 0.8),
                           0.7 * (1 - (t - ANCHOR_IN_PLAN) / 0.8))

    # ---- pin keluarga prolog (E diganti marker steppe sejak SH010) ----
    # B1-c: pin+tag yang pin-nya di luar layar / di balik panel disembunyikan utuh.
    if t < PROLOG_END:
        PSEP = PSEP_NOW

        def disc_xy(fam, px, py):
            o = PSEP.get(fam)
            return (px + o[0], py + o[1]) if o else (px, py)
        for fam, d in AK.TILES.items():
            if d.get('kind') != 'pin' or fam == 'B':
                continue
            if t < d['t_in']:
                continue
            if E_PIN_HIDE_T is not None and fam == 'E' and t >= E_PIN_HIDE_T:  # marker steppe mengambil alih
                continue
            s, a = AK.piece_env(t, d['t_in'], d['t_out'])
            px, py = cam.to_screen(*M.geo(*d['place']))
            dx_, dy_ = disc_xy(fam, px, py)
            if not _pin_tampak((dx_, dy_), _panel_box_now):
                continue
            # §5.2 (ronde 1, HANYA jalur plan-pin): cakram pin digambar bila pin-nya
            # tampak — tag yang tak tertempatkan (offset dunia × sc di kamera
            # zoom) TIDAK ikut menyembunyikan cakramnya. B1-c menyembunyikan pin
            # yang DI LUAR LAYAR / DI BALIK PANEL, bukan yang tag-nya tak muat;
            # tag + leader tetap memakai _tag_box_tampak di bloknya sendiri.
            # Jalur pilot (PROLOG_ROLLCALL) PERTAHANKAN perilaku lama — cakram
            # ikut tersembunyi bila tag tak muat — agar regresi pilot 100% identik.
            if PROLOG_ROLLCALL:
                tx, ty = _pin_tag_xy(px, py, d, sc)
                if not _tag_box_tampak(d['tag'], tx, ty, s, _panel_box_now):
                    continue
            if fam in PSEP and a > 0.5:
                m4.pin_stem(c, (px, py), (dx_, dy_))
            AK.paste_env(c, d['img'], dx_ - 20, dy_ - 20, s, a)
            if d['t_in'] <= t < d['t_in'] + 0.8:
                pulse_ring(c, dx_, dy_, 10 + 26 * AK.ease_out3((t - d['t_in']) / 0.8),
                           0.7 * (1 - (t - d['t_in']) / 0.8))
        for fam, tp in PULSES_PLAN:
            if tp <= t < tp + 0.8:
                px, py = cam.to_screen(*M.geo(*AK.PIN_POS[fam]))
                dx_, dy_ = disc_xy(fam, px, py)
                pulse_ring(c, dx_, dy_, 10 + 26 * AK.ease_out3((t - tp) / 0.8),
                           0.7 * (1 - (t - tp) / 0.8))

    # ---- label baked (lapis label, di atas pin, di bawah tag) ----
    # Label DINAMIS digambar terpisah SESUDAH semua leader (lihat bawah, sebelum
    # tag/panel) — Opus review v7 Temuan 4 butir 1: label dinamis DI ATAS leader +
    # halo, supaya garis putus-putus 2 px tidak menimpa teks; leader tetap DI ATAS
    # pin & label baked (ujung leader tidak boleh tertutup pin/label — cek_leader).
    _lab = _lapis_label_tersaring(M.label_view(cam), cam, fi, shot, t)
    if _lab is not None:
        c.alpha_composite(_lab, (0, 0))

    # ---- S2: SEMUA leader digambar di sini — SETELAH pin/anchor/label baked,
    # SEBELUM label dinamis (baru, Opus v7 butir 1) dan panel/tag/kartu. Urutan
    # lapis: leader harus DI ATAS pin & label peta (kalau tidak, pin/label
    # menutupi ujung leader dan cek_leader mengukur celah 4–9 px) tetapi DI BAWAH
    # panel/kartu/tag (S2) dan DI BAWAH label dinamis (label dinamis punya halo
    # dan menutup garis di bawah glifnya; ujung leader — dot & tepi tag — tidak
    # berada di bawah label dinamis, jadi cek_leader tidak terpengaruh). Dulu
    # leader digambar sebelum pin/label, sehingga label dinamis ("Ayyubid
    # Sultanate") menutupi ujung leader D dan anchor menutupi ujung leader B.
    # Leader panel/kliping -> marker:
    for p in active_panels:
        st = panel_state(p, t)
        pieces = PANEL_PIECES[p['ev']]
        xy = marker_xy(((shot.get('mt') or {}).get('marker') or [{}])[0].get('lokasi', ''))
        if xy is None:
            continue
        if st['phase'] == 'full':
            AK.leader(c, xy, 11, FACT_XY, pieces['fact'], 1.0,
                      st['alpha'][1] if isinstance(st['alpha'], tuple) else 1.0, 71)
        elif st['phase'] in ('shrink', 'clip'):
            clip = pieces['clip']
            if clip is None:
                continue
            _co = _clip_off(p['ev'])
            ccx, ccy = xy[0] + _co[0], xy[1] + _co[1]
            AK.leader(c, xy, 11, (int(ccx - clip.width / 2), int(ccy - clip.height / 2)),
                      clip, 1.0, 1.0, 72)
    # leader tag keluarga prolog (tag-nya ditempel belakangan, di bawah panel)
    if t < PROLOG_END:
        for fam, d in AK.TILES.items():
            if d.get('kind') != 'pin' or fam == 'B':
                continue
            if t < d['t_in']:
                continue
            if E_PIN_HIDE_T is not None and fam == 'E' and t >= E_PIN_HIDE_T:
                continue
            s, a = AK.piece_env(t, d['t_in'], d['t_out'])
            if a <= 0.5:
                continue
            px, py = cam.to_screen(*M.geo(*d['place']))
            _o = PSEP_NOW.get(fam)
            dx_, dy_ = (px + _o[0], py + _o[1]) if _o else (px, py)
            tx, ty = _pin_tag_xy(px, py, d, sc)
            if not _pin_tampak((dx_, dy_), _panel_box_now):
                continue
            if not _tag_box_tampak(d['tag'], tx, ty, s, _panel_box_now):
                continue
            if not PROLOG_ROLLCALL and _pin_tag_menyesatkan(tx, ty, d['tag'], s, (dx_, dy_), t, cam, shot, PSEP_NOW, _panel_box_now):
                continue                       # ronde 2 butir 2: tag menyesatkan disembunyikan utuh
            # r_dot = jari-jari TETAP pin di layar (PIN_R+3 = 10; pin TIDAK ikut
            # zoom kamera) — dulu (PIN_R+3)*sc membuat leader meleset sejauh sc.
            # s = skala tempel tag (piece_env), BUKAN sc — dulu sc menggelembungkan
            # bbox tag di leader_geom sampai leader dianggap tak perlu (F, f1873).
            AK.leader(c, (dx_, dy_), AK.PIN_R + 3, (tx, ty), d['tag'], s, a,
                      11 + 'ABCDEFG'.index(fam))
        bd = AK.TILES['B']
        if t >= bd['t_in']:
            s, a = AK.piece_env(t, bd['t_in'], bd['t_out'])
            if a > 0.5:
                ax, ay = cam.to_screen(*M.geo(*CONST_LL))
                tx, ty = _pin_tag_xy(ax, ay, bd, sc)
                if _pin_tampak((ax, ay), _panel_box_now) and _tag_box_tampak(bd['tag'], tx, ty, s, _panel_box_now) \
                        and (PROLOG_ROLLCALL or not _pin_tag_menyesatkan(tx, ty, bd['tag'], s, (ax, ay), t, cam, shot, PSEP_NOW, _panel_box_now)):
                    # r_dot = jari-jari TETAP anchor di layar (13+4 = 17); s = skala tempel tag.
                    AK.leader(c, (ax, ay), 17, (tx, ty), bd['tag'], s, a, 12)
    # leader tag lokasi (offset BEKU; tag ditempel belakangan). Satu tag per RANTAI (TAG_RUN):
    # panel pendamping memakai tag + offset + slap panel akar (butir 2, 2026-12-10).
    for p in active_panels:
        st = panel_state(p, t)
        if st['phase'] not in ('full', 'clip'):
            continue
        tr = _tag_rantai(p, t, active_panels)
        if tr is None:
            continue
        akar, img, env_in, env_out = tr
        xy = marker_xy(((shot.get('mt') or {}).get('marker') or [{}])[0].get('lokasi', ''))
        if xy is None:
            continue
        off = _resolve_loctag(akar, img, SHOT_BY_ID[akar['shot']])
        if off is None:
            continue
        s, a = AK.piece_env(t, env_in, env_out)
        a *= _faktor_pudar_tag(shot, t, akar.get('tag'))
        if a <= 0.5:
            continue
        r_dot = 1 if p.get('kind') == 'wilayah' else {'capital': 12, 'city': 9, 'battle': 11}.get(p.get('kind'), 8)
        AK.leader(c, xy, r_dot, (xy[0] + off[0], xy[1] + off[1]), img, 1.0, a, 73)
    # leader tag marker sekunder (tag-nya ditempel belakangan, sesudah panel).
    for _e, _img_s, _off_s, _a_s in _tag_sekunder_aktif(shot, t):
        if _a_s <= 0.5:
            continue
        _xy_s = marker_xy(_e['lokasi'])
        if _xy_s is None:
            continue
        _kind_s = _e['marker'].get('jenis') or _e['marker'].get('tipe')
        _r_s = 1 if _kind_s == 'wilayah' else {
            'capital': 12, 'city': 9, 'battle': 11}.get(_kind_s, 8)
        AK.leader(c, _xy_s, _r_s, (_xy_s[0] + _off_s[0], _xy_s[1] + _off_s[1]),
                  _img_s, 1.0, _a_s, 75)
    # marker fase 2 (§5.1) — dihitung sekali, dipakai leader (S2, di sini) + tempel
    # tag (di bawah, sesudah loop panel). Wilayah: leader dari titik marker (r_dot=1).
    _f2 = _fase2_tag(shot, t)
    if _f2 is not None:
        _lok2, _img2, _off2, _tin2, _tout2 = _f2
        _xy2 = marker_xy(_lok2)
        if _xy2 is not None:
            _s2, _a2 = AK.piece_env(t, _tin2, _tout2)
            if _a2 > 0.5:
                AK.leader(c, _xy2, 1, (_xy2[0] + _off2[0], _xy2[1] + _off2[1]), _img2, 1.0, _a2, 74)

    # ---- label dinamis (Opus review v7 Temuan 4 butir 1): DI ATAS leader,
    # DI BAWAH tag/panel/kartu. Label punya halo (draw_dyn_label: tinta + stroke
    # krem 1 px), jadi leader yang melintas di bawah teks hanya tampak di celah
    # antar-glif — teks tetap terbaca. Panel/tag/kartu tetap menutup label bila
    # menumpang (aturan sembunyi _label_vis tidak berubah untuk kotak). Kode
    # dipindah utuh dari blok label baked di atas (hanya urutan gambar berubah).
    if t < PROLOG_END:
        for _fam, _nama in (('A', 'Republic of Venice'), ('G', 'Republic of Pisa')):
            if _nama in AK.DYN_PROLOG and t >= PIN_IN_PLAN[_fam]:
                _s, _a = AK.piece_env(t, PIN_IN_PLAN[_fam], PROLOG_END)
                if not PROLOG_ROLLCALL:
                    # ronde 2 butir 3: label dinamis prolog ikut S1 (sembunyi utuh
                    # bila tertutup/dilintasi, _label_vis['dyn_prolog']) seperti
                    # label dinamis pasca-prolog; pilot dilewati (frame tidak berubah).
                    _vdp = _label_vis().get('dyn_prolog', {}).get(_nama)
                    if _vdp is not None:
                        _a *= _vdp[fi] if fi < len(_vdp) else 1.0
                AK.draw_dyn_label(c, cam, AK.DYN_PROLOG[_nama], _a)
    else:
        _vd = _label_vis()['dyn']
        for _i, (_pol, _spec, _t0, _t1) in enumerate(DYN_INTERVALS):
            if _t0 <= t < _t1:
                _s, _a = AK.piece_env(t, _t0, _t1)
                _a *= _vd[_i][fi] if fi < NFRAMES else 1.0    # sembunyi utuh S1 (butir 3)
                for _d in _pudar_narasi(shot, t):
                    if _d.get('slug') and _d['slug'] == _spec.get('slug'):
                        _a *= _d['faktor']
                AK.draw_dyn_label(c, cam, _spec, _a)

    # ---- tag lokasi + panel/kliping ----
    for p in active_panels:
        st = panel_state(p, t)
        pieces = PANEL_PIECES[p['ev']]
        xy = marker_xy(((shot.get('mt') or {}).get('marker') or [{}])[0].get('lokasi', ''))
        # tag lokasi (slap +0,2 dtk, tahan sampai tampil berakhir; offset BEKU B1-c);
        # satu tag per rantai pendamping (butir 2): slap hanya di panel akar
        tr = _tag_rantai(p, t, active_panels) if st['phase'] in ('full', 'clip') else None
        if xy is not None and tr is not None:
            akar, img, env_in, env_out = tr
            off = _resolve_loctag(akar, img, SHOT_BY_ID[akar['shot']])
            if off is not None:
                s, a = AK.piece_env(t, env_in, env_out)
                a *= _faktor_pudar_tag(shot, t, akar.get('tag'))
                if a > 0:
                    AK.paste_env(c, img, xy[0] + off[0], xy[1] + off[1], s, a)
        if st['phase'] == 'full':
            s, a = st['alpha']
            AK.paste_env(c, _paint_full(p, st['prog']), PAINT_XY[0], PAINT_XY[1], s, a)
            AK.paste_env(c, pieces['fact'], FACT_XY[0], FACT_XY[1], s, a)
            if pieces['datetag'] is not None:
                AK.paste_env(c, pieces['datetag'], DATETAG_XY[0], DATETAG_XY[1], s, a)
        elif st['phase'] == 'shrink':
            e = AK.ease_io(st['prog'])
            fade = max(0.0, 1.0 - st['prog'] / 0.35)
            if fade > 0:
                AK.paste_env(c, pieces['fact'], FACT_XY[0], FACT_XY[1], 1.0, fade)
                if pieces['datetag'] is not None:
                    AK.paste_env(c, pieces['datetag'], DATETAG_XY[0], DATETAG_XY[1], 1.0, fade)
            frozen = _paint_frozen(p)
            scale = 1.0 - (1.0 - CLIP_SCALE) * e
            _co = _clip_off(p['ev'])
            ccx = (PAINT_XY[0] + PAINT_WH[0] / 2) + ((xy[0] + _co[0]) - (PAINT_XY[0] + PAINT_WH[0] / 2)) * e if xy else 0
            ccy = (PAINT_XY[1] + PAINT_WH[1] / 2) + ((xy[1] + _co[1]) - (PAINT_XY[1] + PAINT_WH[1] / 2)) * e if xy else 0
            w2, h2 = int(frozen.width * scale), int(frozen.height * scale)
            if w2 > 0 and h2 > 0:
                small = frozen.resize((w2, h2), Image.BICUBIC)
                # Fase B 2026-12-11 (b): rekam lukisan mengecil sebagai paste
                # 'lukisan' supaya gerbang (b)/(a) melihatnya sebagai panel
                # (dulu alpha_composite mentah — tak terekam — label KoJ yang
                # tertutup lukisan mengecil dinilai 'tanpa alasan sah' di
                # SH016 f3203). Render piksel identik (paste_env s=1, a=1).
                small._gerbang = ('lukisan', f'lukisan {p["ev"]}', p['ev'])
                AK.paste_env(c, small, int(ccx - w2 / 2), int(ccy - h2 / 2), 1.0, 1.0)
                # B2-a: label AI ukuran KONSTAN layar selama mengecil (tidak ikut
                # skala potongan); posisi = pojok kiri bawah potongan yang mengecil,
                # inset layar 27 px — sama dengan label yang dicap di kliping.
                if p.get('label_ai') and xy is not None:
                    ImageDraw.Draw(c).text(
                        (int(ccx - w2 / 2) + LABEL_AI_INSET,
                         int(ccy + h2 / 2) - LABEL_AI_INSET - (LABEL_AI_SIZE + 2)),
                        'AI generated', font=_LABEL_AI_FONT, fill=(52, 40, 28),
                        stroke_width=1, stroke_fill=(252, 246, 232))
        elif st['phase'] == 'clip':
            clip = pieces['clip']
            if clip is not None and xy is not None:
                s, a = st['alpha']
                _co = _clip_off(p['ev'])
                AK.paste_env(c, clip, xy[0] + _co[0] - clip.width / 2,
                             xy[1] + _co[1] - clip.height / 2, s, a)

    # tag marker sekunder: tempel tag-nya (leader sudah digambar di S2).
    for _e, _img_s, _off_s, _a_s in _tag_sekunder_aktif(shot, t):
        _xy_s = marker_xy(_e['lokasi'])
        if _xy_s is not None:
            _s_s, _a2_s = AK.piece_env(t, _e['t_in'], _e['t_out'])
            AK.paste_env(c, _img_s, _xy_s[0] + _off_s[0], _xy_s[1] + _off_s[1],
                         _s_s, _a_s)

    # tag marker fase 2 (§5.1): tempel tag-nya (leader sudah digambar di S2).
    if _f2 is not None:
        _lok2, _img2, _off2, _tin2, _tout2 = _f2
        _xy2 = marker_xy(_lok2)
        if _xy2 is not None:
            _s2, _a2 = AK.piece_env(t, _tin2, _tout2)
            AK.paste_env(c, _img2, _xy2[0] + _off2[0], _xy2[1] + _off2[1], _s2, _a2)

    # ---- tag keluarga prolog + tag B (bersama anchor) ----
    # S2: leader SUDAH digambar di atas (di bawah panel); di sini hanya tempel tag.
    # B1-c: tag yang pin-nya di luar layar / di balik panel disembunyikan utuh.
    if t < PROLOG_END:
        for fam, d in AK.TILES.items():
            if d.get('kind') != 'pin' or fam == 'B':
                continue
            if t < d['t_in']:
                continue
            if E_PIN_HIDE_T is not None and fam == 'E' and t >= E_PIN_HIDE_T:
                continue
            s, a = AK.piece_env(t, d['t_in'], d['t_out'])
            px, py = cam.to_screen(*M.geo(*d['place']))
            _o = PSEP_NOW.get(fam)
            dx_, dy_ = (px + _o[0], py + _o[1]) if _o else (px, py)
            if not _pin_tampak((dx_, dy_), _panel_box_now):
                continue
            tx, ty = _pin_tag_xy(px, py, d, sc)
            if not _tag_box_tampak(d['tag'], tx, ty, s, _panel_box_now):
                continue
            if not PROLOG_ROLLCALL and _pin_tag_menyesatkan(tx, ty, d['tag'], s, (dx_, dy_), t, cam, shot, PSEP_NOW, _panel_box_now):
                continue                       # ronde 2 butir 2: tag menyesatkan disembunyikan utuh
            AK.paste_env(c, d['tag'], tx, ty, s, a)
        bd = AK.TILES['B']
        if t >= bd['t_in']:
            s, a = AK.piece_env(t, bd['t_in'], bd['t_out'])
            ax, ay = cam.to_screen(*M.geo(*CONST_LL))
            if _pin_tampak((ax, ay), _panel_box_now):
                tx, ty = _pin_tag_xy(ax, ay, bd, sc)
                if _tag_box_tampak(bd['tag'], tx, ty, s, _panel_box_now) \
                        and (PROLOG_ROLLCALL or not _pin_tag_menyesatkan(tx, ty, bd['tag'], s, (ax, ay), t, cam, shot, PSEP_NOW, _panel_box_now)):
                    AK.paste_env(c, bd['tag'], tx, ty, s, a)

    # ---- kartu kiri atas ----
    cur, t_in, t_out = card_at(t)
    s, a = AK.piece_env(t, t_in, t_out if t_out < T_END else None)
    AK.paste_env(c, CARDS[cur], 14, 10, s, a)

    # ---- rel v6.5 dua mode + subtitle ----
    c = rail_layer(c, t)
    bottom(c, *sub_at(t))
    return c.convert('RGB')

# ------------------------------------------------------------------ render + audio
OUT_DIR = paths.out()


def render_chunk(args):
    i0, i1, out, tag = args
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo',
                          '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', 'pipe:0', '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
                          '-crf', '18', '-preset', 'veryfast', out],
                         stdin=subprocess.PIPE)
    for fi in range(i0, i1):
        p.stdin.write(frame(fi).tobytes())
    p.stdin.close()
    p.wait()
    print('chunk done', tag, flush=True)


def render_all():
    os.makedirs(paths.out('seg'), exist_ok=True)
    args, n = [], NFRAMES
    for k in range(4):
        i0, i1 = (n * k) // 4, (n * (k + 1)) // 4
        args.append((i0, i1, paths.out('seg', f'{_SEG}_{k}.mp4'), k))
    with Pool(4) as pool:
        pool.map(render_chunk, args)
    lst = paths.out('seg', f'{_SEG}-list.txt')
    open(lst, 'w').write(''.join(
        f"file '{os.path.abspath(paths.out('seg', f'{_SEG}_{k}.mp4'))}'\n" for k in range(4)))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0',
                    '-i', lst, '-c', 'copy', paths.out(f'{NAMA_OUT}_silent.mp4' if not PILOT else 'anim_3menit_speed92_silent.mp4')],
                   check=True)
    print('silent video done', flush=True)


def build_audio():
    """VO speed-92: tiap WAV diletak di t_mulai_s + jeda_pra_vo_dtk shot-nya (S7:
    0 kecuali SH026 = 1,2); sunyi di antaranya; potong tepat 180,00 dtk.
    -> out/anim_3menit_vo.wav (48 kHz mono 16-bit)."""
    sr = 48000
    master = array('f', [0.0]) * int(T_END * sr)
    plan_dir = os.path.dirname(os.path.abspath(PLAN_PATH))
    for sh in SHOTS:
        # 2026-12-10, rakit segmen-01: jalur WAV relatif plan diselesaikan
        # terhadap direktori plan itu sendiri dulu, baru PROJ. Plan segmen
        # (segmen-01/shot-plan-segmen-01.json) menulis 'vo/V001.wav' yang
        # hidup di segmen-01/vo/ — sebelumnya selalu dicari di PROJ/vo/
        # (direktori pilot) sehingga ffmpeg gagal 254 dan mux tidak jalan.
        # Perilaku pilot (plan di PROJ) dan 30 dtk (jalur 'vo/uji-30s-…'
        # yang hanya ada di PROJ) tidak berubah karena fallback.
        wav_path = sh['wav']
        if not os.path.isabs(wav_path):
            cand = os.path.join(plan_dir, wav_path)
            wav_path = cand if os.path.exists(cand) else os.path.join(PROJ, wav_path)
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', wav_path,
                              '-ar', str(sr), '-ac', '1', '-f', 'f32le', '-'],
                             capture_output=True, check=True).stdout
        samples = array('f')
        samples.frombytes(raw)
        off = int(round((sh['t_mulai_s'] + sh.get('jeda_pra_vo_dtk', 0.0)) * sr))
        for i, v in enumerate(samples):
            if off + i < len(master):
                master[off + i] += v
    wav_out = paths.out(f'{NAMA_OUT}_vo.wav')
    w = wave.open(wav_out, 'wb')
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(sr)
    ints = array('h', [max(-32767, min(32767, int(v * 32767))) for v in master])
    w.writeframes(ints.tobytes())
    w.close()
    print('audio done', wav_out, flush=True)
    return wav_out


def mux(wav_path):
    silent = paths.out(f'{NAMA_OUT}_silent.mp4' if not PILOT else 'anim_3menit_speed92_silent.mp4')
    final = paths.out(f'{NAMA_OUT}.mp4' if not PILOT else 'anim_3menit_speed92.mp4')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', silent, '-i', wav_path,
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', final],
                   check=True)
    print('mux done', final, flush=True)
    return final


def loudness(path):
    r = subprocess.run(['ffmpeg', '-v', 'info', '-i', path,
                        '-af', 'loudnorm=I=-16:TP=-1.0:LRA=11:print_format=json',
                        '-f', 'null', '-'], capture_output=True, text=True)
    m = re.search(r'\{[^}]*"input_i"[^}]*\}', r.stderr)
    if m:
        return json.loads(m.group(0))
    return {}


def qc_frames(frames):
    for fi in frames:
        frame(fi).save(paths.out(f'qc_3menit_f{fi:04d}.png' if PILOT else f'qc_{NAMA_OUT}_f{fi:04d}.png'))
        print('qc frame', fi, 't=%.2f' % (fi / FPS), flush=True)


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--frames', default='',
                    help='koma-dipisah nomor frame untuk QC saja (tanpa render)')
    ap.add_argument('--no-audio', action='store_true')
    args = ap.parse_args()
    cek_marker_latlon()        # BLOKIR T1: lokasi marker tanpa koordinat -> GAGAL keras
    print('init: prolog tiles...', flush=True)
    build_prolog_tiles()
    print('init: panel pieces...', flush=True)
    build_panel_pieces()
    print('init: dynamic labels...', flush=True)
    build_dyn_intervals()
    print('init: cards...', flush=True)
    build_cards()
    global CAM_KEYS
    CAM_KEYS = build_camera_keys()
    cek_marker_di_balik_panel()
    print('camera keys:', len(CAM_KEYS), 'bases:', len(_BASE_CACHE) or 'lazy',
          'panels:', len(PANELS), 'dyn intervals:', len(DYN_INTERVALS), flush=True)
    if args.frames:
        frames = [int(x) for x in args.frames.split(',') if x.strip()]
        qc_frames(frames)
        return
    render_all()
    if not args.no_audio:
        wav_path = build_audio()
        final = mux(wav_path)
        print('loudness:', loudness(final), flush=True)
    print('SELESAI', flush=True)


if __name__ == '__main__':
    main()
