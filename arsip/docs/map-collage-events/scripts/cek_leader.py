#!/usr/bin/env python3
"""Gerbang leader (2026-12-09, cacat Skipper f1650; rev. 2026-12-09 review animatic 3 menit B1-a):
tiap leader tag HARUS menyentuh dot (cakram pin / marker / anchor) DAN tag-nya, diukur dari PIKSEL
frame hasil render — bukan dari rumus geometri yang sama dengan penggambarnya.

Metode (per frame sampel, per tag yang tampak, alpha >= 200/255):
  1. render frame dengan SEMUA leader dimatikan                       -> base;
  2. render ulang dengan HANYA leader tag itu                          -> mask (piksel leader tampak);
  3. jejak tag = piksel alpha>=200 gambar tag pada posisi tempelnya
     (geom_paste, dikurangi piksel yang ditutup lapisan paste sesudahnya)
     — revisi Fase B 2026-12-11, T2 Opus v6: jejak selisih-warna
     (render tanpa tag vs base, selisih > 40) tidak melihat tepi chip yang
     warnanya sama dengan peta di bawahnya (FUSTAT emas di atas wash oranye);
     jejak dot tetap selisih-warna (render tanpa pin vs base);
  4. jarak terdekat mask -> jejak tag dan -> jejak dot harus <= 2 px.
  Bila tidak ada leader (tag menempel / builder tidak menggambar leader), jarak tepi-ke-tepi
  jejak tag -> jejak dot harus <= 3 px.

DUA MODE
  (a) Mode lama (prolog v5, 33/33): tanpa --per-shot, builder bawaan anim_keluarga:
        python3 cek_leader.py [--frames 1650,900] [--simpan DIR]
      Dipertahankan apa adanya (cek 7 keluarga anim_keluarga). Hasil mode ini TIDAK terikat
      shot plan (anim_keluarga tidak membaca shot_plan.json) dan tidak sah untuk rentang shot.
  (b) Mode per shot (B1-a, map-collage-events §2 butir 6):
        python3 cek_leader.py --builder anim_3menit --per-shot --rentang SH001-SH030
      Gerbang mengimpor builder yang DISEBUT (bukan anim_keluarga secara keras), memeriksa bahwa
      builder itu memang perender rentang itu (punya frame()/FPS, membaca shot plan yang sama
      isinya dengan --plan, dan memuat setiap shot rentang dengan isi identik), lalu mengambil
      sampel tiap shot: (1) frame pertama tiap tag mencapai alpha penuh, (2) frame tengah shot,
      (3) frame terakhir shot. Semua tag yang punya pin diperiksa (tag keluarga, tag lokasi,
      tag irisan, tag anchor), bukan hanya tag keluarga.
      GAGAL bila: ada tag melewati ambang, ada shot rentang tanpa sampel, atau --builder bukan
      builder perender rentang itu.

Pengecualian pudar narasi (S3 v2, mt.pudar): tag yang narasinya menyebut
nama memudar TIDAK dituntut tampil sesudah pudar; gerbang mengukurnya
bertiga — alpha tag >=200/255 sebelum mulai_s, 0,05<alpha<0,95 di tengah
pudar, alpha <0,05 sesudah mulai_s+durasi — dan mencatat
LOLOS-PENGECUALIAN-PUDAR. Tag yang tidak memudar / memudar sebelum
waktunya tetap GAGAL. Pudar TANPA field tag (wash/border/label padam,
tag lokasi tetap; S8 SH017 Latin, S9 SH007 Byzantine) tidak diukur
alpha tag-nya — dicetak DILEWATI-PUDAR-TANPA-TAG, bukan dihitung
alpha 0 palsu; tag lokasi shot itu tetap dinilai pengukuran leader
biasa (patch 2026-12-12).

Keluaran mencatat (B1-META, map-timeline §3.1): nama + sha256 builder, shot_plan_sha256, rentang
shot dan frame yang benar-benar diperiksa. --hasil FILE menulis ringkasan JSON yang sama.
Keluar 0 = LOLOS, 1 = GAGAL, 2 = tidak bisa jalan (argumen/berkas).

File ini juga memuat MESIN BERSAMA (kelas Mesin) yang dipakai cek_tag_terdekat.py,
cek_terpotong.py, cek_label_ai.py, cek_rel.py: impor builder lewat nama, cek ikatan
builder<->plan, perekam panggilan gambar (paste_env, leader, marker, anchor, label, rel, ...)
dengan nomor urut per frame, render ulang per lapis (lewati / warnai ulang elemen tertentu),
dan pemilihan frame sampel per shot.
Env render sama dengan builder (MC_WORK bawaan ~/workspace/map-collage bila tidak diset).

Patch tirai fase (vonis Opus 2026-12-12, pilihan (b) staging dulu): shot plan
ber-tipe persis 'buka_fase' adalah tirai fullscreen (rel/peta tertutup, tanpa
VO) — bukan shot yang dinilai gerbang peta/rel/label per-aset. Mesin.
jendela_tirai() menurunkan jendela frame inklusif tiap tirai dari plan;
ikat_rentang() menyaring shot tirai dari rentang SEBELUM cek builder (builder
belum tentu memuatnya) dan mencatatnya di self.tirai_dilewati; sampel_shot()
mengembalikan {} untuk shot tirai, membuang semua frame sampel (termasuk
tambahan) yang jatuh di jendela tirai, dan mewajibkan frame batas tepat
sebelum tirai (f0_tirai-1) serta frame pertama sesudah tirai (f1_tirai+1)
bila jatuh di shot biasa yang sedang disampel; main_frames_saja() melewati
frame --frames di dalam tirai. Setiap pelewatan dicetak DILEWATI-TIRAI —
dilewati bukan berarti LOLOS; tirai sendiri dinilai cek_tirai_fase.py.
Tipe selain persis 'buka_fase' (termasuk salah eja) TIDAK dilewati.
Status: DITERAPKAN ke asli 2026-12-12 (gerbang S1 uji selesai; regresi plan tanpa tirai di patch-cek-leader-staging-20261212/regresi-tanpa-tirai/); lolos uji sintetis; belum teruji render bertirai.
"""
import argparse
import hashlib
import importlib
import json
import math
import os
import sys
import time

import numpy as np
from PIL import Image

SKRIP = os.path.dirname(os.path.abspath(__file__))
WS = os.path.expanduser('~/workspace')
# MC_PLAN = jalur resmi builder plan non-pilot (anim_3menit, 2026-12-10 butir 1): gerbang memakai plan
# yang sama dengan builder bila --plan tidak diberikan.
PLAN_DEFAULT = os.environ.get('MC_PLAN') or os.environ.get('MC_SHOTPLAN', os.path.join(WS, 'produksi-1204', 'shot_plan.json'))
CARI_BUILDER = [SKRIP, os.path.join(WS, 'map-collage')]
TOL, TOL_NOLEADER, THR = 2.0, 3.0, 40
ALPHA_TAMPAK = 200 / 255.0
BUILDER_BAWAAN = 'anim_keluarga'


# =============================================================================== utilitas
def sha256_berkas(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for blk in iter(lambda: f.read(1 << 20), b''):
            h.update(blk)
    return h.hexdigest()


def arr(im):
    return np.asarray(im.convert('RGB')).astype(np.int16)


def mask_diff(a, b):
    return np.abs(a - b).max(axis=2) > THR


def dmin(mask, foot):
    from scipy.ndimage import distance_transform_edt
    if not mask.any() or not foot.any():
        return float('inf')
    dt = distance_transform_edt(~foot)
    return float(dt[mask].min())


def parse_rentang(s):
    a, _, b = s.partition('-')
    a, b = a.strip().upper(), (b or a).strip().upper()
    return a, b


class BuilderTidakSah(Exception):
    """--builder bukan builder perender rentang yang diminta (B1-a)."""


# =============================================================================== impor builder
def impor_builder(nama):
    """Impor modul builder dari nama modul (dicari di folder scripts skill ini lalu
    ~/workspace/map-collage) atau dari path .py. argv disembunyikan saat impor supaya
    builder yang membaca sys.argv di tingkat modul tidak salah baca argumen gerbang."""
    os.environ.setdefault('MC_WORK', os.path.join(WS, 'map-collage'))
    if nama.endswith('.py') or os.sep in nama:
        d, f = os.path.split(os.path.abspath(nama))
        mod = f[:-3] if f.endswith('.py') else f
        if not os.path.exists(os.path.join(d, mod + '.py')):
            raise BuilderTidakSah(f'berkas builder tidak ada: {nama}')
        dirs = [d]
    else:
        mod = nama
        dirs = [d for d in CARI_BUILDER if os.path.exists(os.path.join(d, mod + '.py'))]
        if not dirs:
            raise BuilderTidakSah(f'modul builder {nama!r} tidak ditemukan di {CARI_BUILDER}')
    for d in [SKRIP] + dirs:          # skrip skill dulu (paths/mockup/collage), lalu folder builder
        if d not in sys.path:
            sys.path.insert(0, d)
    sys.path.remove(dirs[0])
    sys.path.insert(0, dirs[0])
    argv = sys.argv[:]
    sys.argv = sys.argv[:1]
    try:
        return importlib.import_module(mod)
    finally:
        sys.argv = argv


def inisialisasi(B):
    """Jalankan inisialisasi builder yang sama dengan jalur render-nya sendiri.
    anim_3menit tidak punya build() publik: urutannya disalin dari main() builder itu
    (bila main() berubah, fungsi ini wajib ikut diubah — dicatat di laporan)."""
    urut = ('build_prolog_tiles', 'build_panel_pieces', 'build_dyn_intervals', 'build_cards',
            'build_camera_keys')
    if all(callable(getattr(B, n, None)) for n in urut):
        B.build_prolog_tiles()
        B.build_panel_pieces()
        B.build_dyn_intervals()
        B.build_cards()
        B.CAM_KEYS = B.build_camera_keys()
        return 'urutan main(): ' + ' -> '.join(urut)
    if callable(getattr(B, 'build', None)):
        B.build()
        return 'build()'
    raise BuilderTidakSah('builder tidak punya build() atau urutan inisialisasi anim_3menit')


# =============================================================================== konteks render
class _Konteks:
    def __init__(self, lewati=(), lewati_fn=None, hanya_leader=None, warna=None):
        self.rek = []
        self.kamera = []
        self.lewati = set(lewati)
        self.lewati_fn = lewati_fn
        self.hanya_leader = hanya_leader      # None = semua leader; set idx = hanya itu
        self.warna = warna or {}              # idx -> (r, g, b): elemen diwarnai ulang
        self.depth = 0


def warnai(img, rgb):
    """Salinan img dengan RGB diganti satu warna, alpha dipertahankan."""
    im = img.convert('RGBA')
    solid = Image.new('RGBA', im.size, tuple(rgb) + (255,))
    solid.putalpha(im.getchannel('A'))
    return solid


# =============================================================================== mesin bersama
class Mesin:
    """Builder + perekam panggilan gambar + render ulang per lapis + sampel per shot."""

    def __init__(self, nama_builder, plan_path=PLAN_DEFAULT, verbose=True):
        t0 = time.time()
        self.nama_builder = nama_builder
        self.B = B = impor_builder(nama_builder)
        if not callable(getattr(B, 'frame', None)) or not hasattr(B, 'FPS'):
            raise BuilderTidakSah(f'{nama_builder}: modul tidak menyediakan frame() dan FPS — bukan builder perender')
        self.path_builder = os.path.abspath(B.__file__)
        self.sha_builder = sha256_berkas(self.path_builder)
        self.FPS = B.FPS
        self.AK = getattr(B, 'AK', B)       # anim_3menit memakai fungsi gambar anim_keluarga lewat AK
        self.M, self.m3, self.m4, self.rail2 = B.M, B.m3, B.m4, B.rail2
        self.cara_init = inisialisasi(B)
        self.plan_path = os.path.abspath(plan_path)
        self.plan = json.load(open(self.plan_path, encoding='utf-8'))
        self.sha_plan = sha256_berkas(self.plan_path)
        self.ctx = None
        self.tirai_dilewati = []   # shot buka_fase yang disaring ikat_rentang (patch tirai 2026-12-12)
        self._recolor_cache = {}
        self._pasang()
        self.daftarkan()
        if verbose:
            print(f'(mesin siap {time.time() - t0:.1f} dtk)', flush=True)

    # ------------------------------------------------------------------ tirai fase
    def jendela_tirai(self):
        """[(f0, f1, id_shot)] jendela frame INKLUSIF tiap shot plan ber-tipe
        persis 'buka_fase' (patch tirai 2026-12-12). Salah eja tipe TIDAK
        dilewati — shot itu shot biasa dan tetap dinilai. f0/f1 dari
        rentang_frame (diputus ke NFRAMES builder bila ada); jendela kosong
        (f1 < f0, mis. tirai sesudah frame terakhir builder) dibuang."""
        out = []
        for s in self.plan['shots']:
            if s.get('tipe') == 'buka_fase':
                f0, f1 = self.rentang_frame(s)
                if f1 >= f0:
                    out.append((f0, f1, s['id']))
        return out

    def _tirai_pada_frame(self, fi):
        """(f0, f1, id) tirai yang memuat frame fi, atau None."""
        for f0, f1, sid in self.jendela_tirai():
            if f0 <= fi <= f1:
                return f0, f1, sid
        return None

    # ------------------------------------------------------------------ ikatan builder <-> plan
    def ikat_rentang(self, a, b):
        """Kembalikan daftar shot plan a..b; GAGAL (BuilderTidakSah) bila builder bukan perendernya.
        Patch tirai 2026-12-12: shot ber-tipe persis 'buka_fase' disaring dari
        rentang SEBELUM cek builder (builder belum tentu memuatnya), dicatat di
        self.tirai_dilewati dan dicetak DILEWATI-TIRAI per shot; yang
        dikembalikan hanya shot biasa. Rentang yang isinya hanya tirai =
        ValueError (tidak ada shot yang bisa dinilai — bukan LOLOS kosong)."""
        B = self.B
        ids = [s['id'] for s in self.plan['shots']]
        if a not in ids or b not in ids:
            raise ValueError(f'rentang {a}-{b}: id tidak ada di plan')
        i0, i1 = ids.index(a), ids.index(b)
        if i1 < i0:
            raise ValueError(f'rentang {a}-{b} terbalik')
        semua = self.plan['shots'][i0:i1 + 1]
        self.tirai_dilewati = [s for s in semua if s.get('tipe') == 'buka_fase']
        want = [s for s in semua if s.get('tipe') != 'buka_fase']
        for s in self.tirai_dilewati:
            f0, f1 = self.rentang_frame(s)
            print(f'DILEWATI-TIRAI {s["id"]} frame {f0}-{f1} (tipe=buka_fase): '
                  'tidak dinilai gerbang ini; tirai dinilai cek_tirai_fase')
        if not want:
            raise ValueError(f'rentang {a}-{b} hanya berisi shot tirai buka_fase — '
                             'tidak ada shot biasa yang bisa dinilai gerbang ini')
        shots_b = getattr(B, 'SHOTS', None)
        if shots_b is None:
            raise BuilderTidakSah(f'{self.nama_builder} tidak membaca shot plan (tidak punya SHOTS) — '
                                  'bukan builder perender rentang shot; hasil tidak sah')
        plan_b = getattr(B, 'PLAN', None)
        if plan_b is not None and plan_b != self.plan:
            # Builder belum tentu memuat shot tirai: perbedaan plan HANYA boleh
            # berupa ketiadaan shot buka_fase (isi lain harus identik).
            tanpa_tirai = dict(self.plan, shots=[s for s in self.plan['shots']
                                                 if s.get('tipe') != 'buka_fase'])
            if plan_b != tanpa_tirai:
                raise BuilderTidakSah(f'{self.nama_builder} membaca shot plan yang isinya BERBEDA dari --plan {self.plan_path}')
        byid = {s['id']: s for s in shots_b}
        hilang = [s['id'] for s in want if s['id'] not in byid]
        if hilang:
            raise BuilderTidakSah(f'{self.nama_builder} tidak merender shot {", ".join(hilang[:6])}'
                                  f'{"…" if len(hilang) > 6 else ""} ({len(hilang)} shot rentang di luar builder)')
        beda = [s['id'] for s in want if byid[s['id']] != s]
        if beda:
            raise BuilderTidakSah(f'isi shot di builder != plan: {", ".join(beda[:6])}')
        nf = getattr(B, 'NFRAMES', None)
        if nf is not None and self.rentang_frame(want[0])[0] >= nf:
            raise BuilderTidakSah(f'{self.nama_builder} hanya merender {nf} frame; shot {a} mulai sesudahnya')
        return want

    def rentang_frame(self, shot):
        """(f0, f1) frame pertama/terakhir shot (t_mulai <= t < t_selesai), dipotong ke NFRAMES builder."""
        f0 = int(math.ceil(shot['t_mulai_s'] * self.FPS - 1e-9))
        f1 = int(math.ceil(shot['t_selesai_s'] * self.FPS - 1e-9)) - 1
        nf = getattr(getattr(self, 'B', None), 'NFRAMES', None)
        if nf is not None:
            f1 = min(f1, nf - 1)
        return f0, f1

    def dipotong_builder(self, shot):
        nf = getattr(self.B, 'NFRAMES', None)
        return nf is not None and int(math.ceil(shot['t_selesai_s'] * self.FPS - 1e-9)) - 1 > nf - 1

    # ------------------------------------------------------------------ sampel frame
    def waktu_masuk_tag(self):
        """(t_in, nama tag) semua tag ber-pin builder. Adapter: TILES (anim_keluarga/anim_3menit)
        + PANELS anim_3menit (tag lokasi masuk +0,2 dtk, tag tanggal saat panel masuk)."""
        out = []
        for k, d in getattr(self.AK, 'TILES', {}).items():
            if d.get('kind') == 'pin':
                out.append((d['t_in'], f'tag keluarga {k}'))
            elif d.get('kind') == 'slice':
                out.append((d['t_in'], f'tag irisan {k[6:]}'))
        for p in getattr(self.B, 'PANELS', []) or []:
            out.append((p['masuk'] + 0.2, f'tag lokasi {p["ev"]}'))
            out.append((p['masuk'], f'tag tanggal {p["ev"]}'))
        return out

    def frame_alpha_penuh(self, t_in):
        f = int(math.ceil(t_in * self.FPS - 1e-9))
        for fi in range(f, f + 15):
            if self.AK.slap_env(fi / self.FPS, t_in)[1] >= 1.0:
                return fi
        return None

    def kamera_tenang(self, t, dt=0.5):
        """True bila kamera (hampir) tidak bergerak antara t dan t+dt. Ambang memuat drift
        builder (DRIFT 0.0008/dtk -> zoom berubah ~0.0004 dalam 0,5 dtk) tapi jauh di bawah
        perubahan gerak kamera (zoom ~0,1–0,5 dan pusat puluhan px dalam 0,5 dtk).
        Dipakai Perbaikan A (rakit segmen-01 2026-12-10): sampel gerbang tidak boleh jatuh
        di tengah gerak kamera — tag/label masih dalam perjalanan, geometri sementara
        (di balik panel / di luar frame / sel Voronoi sementara), bukan keadaan akhir."""
        cam_at = getattr(self.B, 'cam_at', None)
        if cam_at is None:
            return True
        z0, x0, y0 = cam_at(t)
        z1, x1, y1 = cam_at(t + dt)
        return abs(z1 - z0) < 0.005 and abs(x1 - x0) < 1.0 and abs(y1 - y0) < 1.0

    def frame_tenang(self, f_awal, f_akhir):
        """Frame pertama >= f_awal (<= f_akhir) dengan kamera tenang, atau None."""
        for fi in range(f_awal, f_akhir + 1):
            if self.kamera_tenang(fi / self.FPS):
                return fi
        return None

    def jendela_tag(self, nama):
        """(t0, t1) tag `nama` tampak (panel / tile), atau None bila tak diketahui.
        Dipakai Perbaikan A: sampel yang dimajukan ke kamera tenang tidak boleh jatuh
        sesudah tag itu sendiri hilang (cek yang senyap = gerbang melemah diam-diam)."""
        B = self.B
        if nama.startswith('tag lokasi ') or nama.startswith('tag tanggal '):
            ev = nama.rsplit(' ', 1)[-1]
            for p in getattr(B, 'PANELS', []) or []:
                if p.get('ev') == ev:
                    return (p['masuk'], p['masuk'] + p['tampil'])
            return None
        if nama.startswith('tag keluarga '):
            d = getattr(self.AK, 'TILES', {}).get(nama[len('tag keluarga '):])
            return (d['t_in'], d['t_out']) if d else None
        if nama.startswith('tag irisan '):
            d = getattr(self.AK, 'TILES', {}).get('slice:' + nama[len('tag irisan '):])
            return (d['t_in'], d['t_out']) if d else None
        return None

    def sampel_shot(self, shot, tambahan=()):
        """{frame: [alasan]} — (1) frame pertama tiap tag alpha penuh, (2) tengah, (3) terakhir.
        Rev. 2026-12-10 (rakit segmen-01, Perbaikan A): sampel (1) dan (2) dimajukan ke frame
        pertama dengan kamera TENANG sesudahnya (dalam shot yang sama, dan masih dalam jendela
        tag itu tampak) — sampel di tengah gerak kamera mengukur geometri sementara, bukan
        keadaan akhir yang dilihat penonton. Bila kamera tidak pernah tenang dalam shot (atau
        tenang hanya sesudah tag hilang), sampel asal dipakai.
        Patch tirai 2026-12-12: shot ber-tipe persis 'buka_fase' -> {} (dicetak
        DILEWATI-TIRAI; pemanggil lewat ikat_rentang tidak pernah menerimanya,
        pemanggil langsung tidak boleh menganggapnya LOLOS). Untuk shot biasa,
        SEMUA frame sampel yang jatuh di jendela tirai dibuang + dicetak
        DILEWATI-TIRAI — termasuk frame `tambahan` (panel/kartu/switch/--frames
        dari gerbang pemanggil). Frame batas f0_tirai-1 (terakhir sebelum tirai)
        dan f1_tirai+1 (pertama sesudah tirai) ditambahkan dengan alasan
        'batas tirai' bila jatuh di rentang shot biasa ini dan tidak jatuh di
        tirai lain (tirai berurutan)."""
        f0, f1 = self.rentang_frame(shot)
        if shot.get('tipe') == 'buka_fase':
            print(f'DILEWATI-TIRAI {shot["id"]} frame {f0}-{f1} (tipe=buka_fase): '
                  'sampel_shot mengembalikan {{}}; tirai dinilai cek_tirai_fase')
            return {}
        out = {}
        if f1 < f0:
            return out
        for t_in, nama in self.waktu_masuk_tag():
            fi = self.frame_alpha_penuh(t_in)
            if fi is not None and f0 <= fi <= f1:
                jw = self.jendela_tag(nama)
                fs = self.frame_tenang(fi, f1)
                if (fs is not None and fs != fi
                        and (jw is None or fs / self.FPS < jw[1])):
                    out.setdefault(fs, []).append(f'alpha penuh {nama} (kamera tenang)')
                else:
                    out.setdefault(fi, []).append(f'alpha penuh {nama}')
        fmid = (f0 + f1) // 2
        fs = self.frame_tenang(fmid, f1)
        if fs is not None and fs != fmid:
            out.setdefault(fs, []).append('tengah shot (kamera tenang)')
        else:
            out.setdefault(fmid, []).append('tengah shot')
        out.setdefault(f1, []).append('akhir shot')
        for fi, why in tambahan:
            if f0 <= fi <= f1:
                out.setdefault(fi, []).append(why)
        # Patch tirai 2026-12-12: buang sampel di dalam tirai (termasuk
        # tambahan), lalu wajibkan frame batas sebelum/sesudah tirai.
        for fi in sorted(out):
            tirai = self._tirai_pada_frame(fi)
            if tirai is not None:
                print(f'DILEWATI-TIRAI {shot["id"]} frame {fi} ({", ".join(out[fi])}): '
                      f'jatuh di jendela tirai {tirai[2]} frame {tirai[0]}-{tirai[1]}')
                del out[fi]
        for t0, t1, sid in self.jendela_tirai():
            for fi in (t0 - 1, t1 + 1):
                if f0 <= fi <= f1 and self._tirai_pada_frame(fi) is None:
                    if 'batas tirai' not in out.get(fi, []):
                        out.setdefault(fi, []).append('batas tirai')
        return dict(sorted(out.items()))

    # ------------------------------------------------------------------ perekam
    def _pasang(self):
        B, AK, M, m3, m4, rail2 = self.B, self.AK, self.M, self.m3, self.m4, self.rail2
        tabel = [(AK, 'paste_env', 'paste'), (AK, 'leader', 'leader'), (AK, 'draw_dyn_label', 'dyn'),
                 (M, 'memory_marker', 'marker'), (m3, 'anchor', 'anchor'), (m4, 'pin_stem', 'stem'),
                 (M, 'label_view', 'lapis_label'), (rail2, 'rail_fam', 'rel'),
                 (B, 'pulse_ring', 'denyut'), (AK, 'pulse_ring', 'denyut'),
                 (B, 'bottom', 'subtitle'), (AK, 'bottom', 'subtitle')]
        for owner, name, jenis in tabel:
            f = getattr(owner, name, None)
            if f is None or getattr(f, '_gerbang_asli', None) is not None:
                continue
            setattr(owner, name, self._bungkus(f, jenis))
        # kamera: catat instance Camera yang dibuat frame() (instance pertama = kamera peta)
        Cam = M.Camera
        if not getattr(Cam, '_gerbang', False):
            mesin = self

            class KameraTercatat(Cam):
                _gerbang = True

                def __init__(s, *a, **k):
                    super().__init__(*a, **k)
                    if mesin.ctx is not None:
                        mesin.ctx.kamera.append(s)
            M.Camera = KameraTercatat
            if hasattr(B, 'M') and B.M is M:
                pass
        # lukisan penuh / beku anim_3menit dibuat ulang tiap frame: tandai hasilnya
        for nama in ('_paint_full', '_paint_frozen'):
            f = getattr(B, nama, None)
            if f is not None and getattr(f, '_gerbang_asli', None) is None:
                def w(p, *a, _f=f, **k):
                    im = _f(p, *a, **k)
                    im._gerbang = ('lukisan', f'lukisan {p["ev"]}', p['ev'])
                    return im
                w._gerbang_asli = f
                setattr(B, nama, w)

    def _bungkus(self, orig, jenis):
        mesin = self

        def w(*a, **k):
            return mesin._panggil(jenis, orig, a, k)
        w._gerbang_asli = orig
        return w

    def _panggil(self, jenis, orig, a, k):
        ctx = self.ctx
        if ctx is None or ctx.depth > 0:
            return orig(*a, **k)
        r = dict(idx=len(ctx.rek), jenis=jenis)
        ctx.rek.append(r)
        self._isi(jenis, r, a, k, orig)
        lewat = r['idx'] in ctx.lewati or (ctx.lewati_fn is not None and ctx.lewati_fn(r))
        if jenis == 'leader' and ctx.hanya_leader is not None and r['idx'] not in ctx.hanya_leader:
            lewat = True
        if lewat:
            return None
        rgb = ctx.warna.get(r['idx'])
        ctx.depth += 1
        try:
            if rgb is not None and jenis == 'paste':
                a = list(a)
                key = (id(a[1]), tuple(rgb))
                if key not in self._recolor_cache:
                    self._recolor_cache[key] = (a[1], warnai(a[1], rgb))
                a[1] = self._recolor_cache[key][1]
                return orig(*a, **k)
            if rgb is not None and jenis == 'dyn':
                AK = self.AK
                ink, halo = AK.DYN_INK, AK.DYN_HALO
                AK.DYN_INK = AK.DYN_HALO = tuple(rgb)
                try:
                    return orig(*a, **k)
                finally:
                    AK.DYN_INK, AK.DYN_HALO = ink, halo
            res = orig(*a, **k)
            if jenis == 'lapis_label':
                r['lapis'] = res
                if rgb is not None and res is not None:
                    res = warnai(res, rgb)
            return res
        finally:
            ctx.depth -= 1

    def _isi(self, jenis, r, a, k, orig):
        if jenis == 'paste':
            c, img, x, y, s, al = a[:6]
            r.update(img=img, x=x, y=y, s=s, a=al, g=getattr(img, '_gerbang', None))
        elif jenis == 'leader':
            c, dot, rd, txy, img, s, al, seed = a[:8]
            r.update(dot=tuple(dot), r_dot=rd, tag_xy=txy, img=img, s=s, a=al, seed=seed,
                     g=getattr(img, '_gerbang', None))
        elif jenis == 'dyn':
            c, cam, spec, al = a[:4]
            r.update(cam=cam, spec=spec, a=al)
        elif jenis == 'marker':
            c, p, kind, age = a[:4]
            r.update(p=tuple(p), kind=kind, age=age)
        elif jenis == 'stem':
            r.update(p=tuple(a[1]), disc=tuple(a[2]))
        elif jenis == 'lapis_label':
            r.update(cam=a[0])
        elif jenis == 'rel':
            r.update(rows=[tuple(x) for x in a[1]], t=a[2], varian=a[3] if len(a) > 3 else k.get('variant'),
                     mode=k.get('mode', 'in'), aktif=k.get('aktif'),
                     hist_ids=[h[0] for h in (k.get('hist') or [])])
        elif jenis == 'denyut':
            r.update(p=(a[1], a[2]))
        elif jenis == 'subtitle':
            r.update(baris=(a[1], a[2]))
        elif jenis == 'anchor':
            self._isi_anchor(r, a, k, orig)

    def _isi_anchor(self, r, a, k, orig):
        """Jalankan anchor (mockup3) sekali di kanvas kosong untuk menangkap titik bintang
        (pusat marker), gambar tag tepi + posisinya, dan jejak alpha anchor."""
        m3 = self.m3
        c = a[0]
        dummy = Image.new('RGBA', c.size, (0, 0, 0, 0))
        bintang, tags, tempel = [], [], []
        mk_star0, tag0 = m3.mk_star, m3.tag

        def mk_star(cv, x, y, *aa, **kk):
            bintang.append((x, y))
            return mk_star0(cv, x, y, *aa, **kk)

        def tag(*aa, **kk):
            im = tag0(*aa, **kk)
            tags.append(im)
            return im

        def ac(im, dest=(0, 0), *aa, **kk):
            if any(im is t for t in tags):
                tempel.append((im, dest))
            return Image.Image.alpha_composite(dummy, im, dest, *aa, **kk)
        m3.mk_star, m3.tag = mk_star, tag
        dummy.alpha_composite = ac
        try:
            orig(dummy, *a[1:], **k)
        finally:
            m3.mk_star, m3.tag = mk_star0, tag0
            del dummy.alpha_composite
        r.update(bintang=bintang, tag_tepi=tempel, jejak=np.asarray(dummy.getchannel('A')) > 0)

    def render(self, fi, **kw):
        """Render frame fi lewat builder dengan perekam aktif. kw -> _Konteks."""
        self.ctx = _Konteks(**kw)
        try:
            im = self.B.frame(fi)
        finally:
            ctx, self.ctx = self.ctx, None
        return im, ctx

    # ------------------------------------------------------------------ registri gambar (adapter)
    def daftarkan(self):
        """Tandai gambar builder dengan (jenis, nama, ev): tag / pin / panel / kartu / kliping."""
        AK, B = self.AK, self.B
        place = getattr(AK, 'PIN_PLACE', {})
        for k, d in getattr(AK, 'TILES', {}).items():
            if d.get('kind') == 'pin':
                d['tag']._gerbang = ('tag', f'tag keluarga {k} ({place.get(k, k)})', None)
                d['img']._gerbang = ('pin', f'pin keluarga {k}', None)
                d['tag']._pin_ll = d['img']._pin_ll = d['place']
            elif d.get('kind') == 'slice':
                d['img']._gerbang = ('tag', f'tag irisan {k[6:]}', None)
                d['img']._pin_ll = d['place']
        for st, im in getattr(AK, 'ANCHOR', {}).items():
            im._gerbang = ('pin', f'anchor {st}', None)
        for src in (getattr(AK, 'CARDS', {}), getattr(B, 'CARDS', {})):
            for key, im in src.items():
                im._gerbang = ('kartu', f'kartu {key}', key)
        for ev, pc in (getattr(B, 'PANEL_PIECES', {}) or {}).items():
            self.daftarkan_potongan(ev, pc)

    @staticmethod
    def daftarkan_potongan(ev, pc):
        for key, jenis, nama in (('fact', 'panel', 'lembar fakta'), ('datetag', 'tag_panel', 'tag tanggal'),
                                 ('loctag', 'tag', 'tag lokasi'), ('clip', 'kliping', 'kliping'),
                                 ('parchment', 'panel', 'kartu perkamen')):
            im = pc.get(key)
            if im is not None:
                im._gerbang = (jenis, f'{nama} {ev}', ev)

    # ------------------------------------------------------------------ geometri elemen
    @staticmethod
    def kamera_peta(ctx):
        return ctx.kamera[0] if ctx.kamera else None

    @staticmethod
    def geom_paste(r, ambang=200):
        """(x0, y0, mask bool) jejak alpha>=ambang gambar paste_env persis seperti ditempel
        (skala s di sekitar pusat, posisi int) — TIDAK dipotong tepi frame."""
        img, x, y, s = r['img'], r['x'], r['y'], r['s']
        if s != 1.0:
            w, h = img.size
            im2 = img.resize((max(1, int(w * s)), max(1, int(h * s))), Image.BICUBIC)
            x, y = x + (w - im2.width) / 2, y + (h - im2.height) / 2
        else:
            im2 = img
        al = np.asarray(im2.getchannel('A')).astype(np.float32) * r.get('a', 1.0)
        return int(x), int(y), al >= ambang

    def jejak_tag_geometri(self, ctx, t, shape):
        """Jejak tag GEOMETRI (Fase B 2026-12-11, T2 review Opus v6 segmen-01 v6):
        piksel alpha>=200 gambar tag pada posisi tempelnya (geom_paste),
        dikurangi piksel yang ditutup lapisan paste SESUDAHNYA (panel/kliping/
        kartu/tag lain — urutan gambar dari ctx.rek).
        Alasan: jejak selisih-warna tidak melihat tepi chip yang warnanya sama
        dengan peta di bawahnya — kasus nyata tag FUSTAT ev_012: chip emas
        (214,152,32) di atas wash polity oranye-emas; jejak warna hanya berisi
        glif teks (tepi atas (849,378)->(839,385)), sehingga leader yang
        menyentuh tepi chip (839,379) terukur 6,08 px dari jejak. Jejak geometri
        mengukur yang dimaksud T2: leader menyentuh tepi tag (alpha>=200,
        sesuai kop gerbang 'tag diperiksa bila alpha >= 200/255'). Ambang 2 px
        TIDAK berubah — ini perbaikan pengukuran, bukan pelonggaran.
        Pengurangan lapisan sesudahnya menjaga kegagalan nyata 'tag tersembunyi':
        tag CHÂLUS ev_023 yang tertutup kliping utuh tetap berjejak KOSONG.
        Lapisan non-paste (label dinamis, rel) diasumsikan tidak menutup tag —
        resolver offset sudah memveto kotak tag yang menumpang label dinamis
        (anim_3menit._loctag_box_ok). Posisi tempel + alpha diambil dari
        rekaman panggilan gambar Mesin (observasi), bukan rumus builder —
        preseden: cabang anchor di cek_leader_frame memakai geom_paste."""
        x0, y0, mk = Mesin.geom_paste(t['r'])
        foot = np.zeros(shape, bool)
        h, w = mk.shape
        xs0, ys0 = max(0, x0), max(0, y0)
        xs1, ys1 = min(shape[1], x0 + w), min(shape[0], y0 + h)
        if xs1 > xs0 and ys1 > ys0:
            foot[ys0:ys1, xs0:xs1] = mk[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0]
        for r2 in ctx.rek:
            if r2['jenis'] != 'paste' or r2['idx'] <= t['idx'] or r2.get('a', 1.0) <= 0:
                continue
            x2, y2, mk2 = Mesin.geom_paste(r2)
            h2, w2 = mk2.shape
            a0, b0 = max(0, x2), max(0, y2)
            a1, b1 = min(shape[1], x2 + w2), min(shape[0], y2 + h2)
            if a1 > a0 and b1 > b0:
                foot[b0:b1, a0:a1] &= ~mk2[b0 - y2:b1 - y2, a0 - x2:a1 - x2]
        return foot

    @staticmethod
    def pusat_paste(r):
        img = r['img']
        return (r['x'] + img.width / 2, r['y'] + img.height / 2)

    def titik_tampil(self, ctx):
        """Titik tampil semua pin/marker/anchor yang tergambar: [(idx, nama, (x, y))]."""
        from collage import MAP_W, MAP_H
        out = []
        for r in ctx.rek:
            if r['jenis'] == 'paste' and r['g'] and r['g'][0] == 'pin' and r['a'] > 0:
                out.append((r['idx'], r['g'][1], self.pusat_paste(r)))
            elif r['jenis'] == 'marker':
                out.append((r['idx'], f'marker {r["kind"]} umur{r["age"]}', r['p']))
            elif r['jenis'] == 'anchor':
                for b in r.get('bintang', []):
                    out.append((r['idx'], 'anchor (bintang)', b))
            elif r['jenis'] == 'stem':
                out.append((r['idx'], 'titik benar pin', r['p']))
        return [(i, n, p) for i, n, p in out if 0 <= p[0] < MAP_W and 0 <= p[1] < MAP_H]

    def lokasi_event(self, ev):
        """lokasi marker[0] shot pertama event ev di plan."""
        for sh in self.plan['shots']:
            if (sh.get('event') or {}).get('id') == ev:
                mk = ((sh.get('mt') or {}).get('marker') or [{}])[0]
                return mk.get('lokasi')
        return None

    def daftar_tag(self, ctx, a_min=ALPHA_TAMPAK):
        """Tag ber-pin yang tampak di frame: [dict(idx, nama, r, pin_xy, r_dot, leader_idx, catatan)].
        Pin milik: (1) titik dot argumen leader() tag itu; (2) tag lokasi anim_3menit: titik
        layar lokasi marker event-nya (plan -> MARKER_LATLON builder); (3) tag irisan: titik
        tempatnya; (4) tag tepi anchor: bintang anchor."""
        cam = self.kamera_peta(ctx)
        leaders = {}
        for r in ctx.rek:
            if r['jenis'] == 'leader':
                leaders.setdefault(id(r['img']), r)
        out = []
        for r in ctx.rek:
            if r['jenis'] == 'paste' and r['g'] and r['g'][0] == 'tag' and r['a'] >= a_min:
                d = dict(idx=r['idx'], nama=r['g'][1], r=r, pin_xy=None, r_dot=None, leader_idx=None, catatan='')
                L = leaders.get(id(r['img']))
                if L is not None:
                    d.update(pin_xy=L['dot'], r_dot=L['r_dot'], leader_idx=L['idx'])
                elif r['g'][1].startswith('tag lokasi') and cam is not None:
                    lok = self.lokasi_event(r['g'][2])
                    ll = getattr(self.B, 'MARKER_LATLON', {}).get(lok)
                    if ll is not None:
                        d['pin_xy'] = cam.to_screen(*self.M.geo(*ll))
                        d['catatan'] = f'pin = marker lokasi {lok}'
                    else:
                        d['catatan'] = f'lokasi {lok!r} tanpa koordinat di builder'
                elif getattr(r['img'], '_pin_ll', None) is not None and cam is not None:
                    d['pin_xy'] = cam.to_screen(*self.M.geo(*r['img']._pin_ll))
                out.append(d)
            elif r['jenis'] == 'anchor':
                for im, dest in r.get('tag_tepi', []):
                    if r['idx'] in ctx.lewati:
                        continue
                    d = dict(idx=r['idx'], nama='tag tepi anchor', r=dict(img=im, x=dest[0], y=dest[1], s=1.0, a=1.0),
                             pin_xy=(r['bintang'][-1] if r.get('bintang') else None), r_dot=None,
                             leader_idx=None, catatan='tag di dalam anchor() (mockup3)', anchor=True)
                    out.append(d)
        return out

    def wilayah_event(self, ev):
        """True bila marker[0] shot pertama event ev bertipe wilayah (R6 builder:
        wilayah tanpa dot di peta — tag saja). Dipakai Perbaikan B (rakit segmen-01
        2026-12-10): gerbang tidak boleh menuntut jejak dot yang memang tidak digambar."""
        for sh in self.plan['shots']:
            if (sh.get('event') or {}).get('id') == ev:
                mk = ((sh.get('mt') or {}).get('marker') or [{}])[0]
                return mk.get('tipe') == 'wilayah' or mk.get('jenis') == 'wilayah'
        return False

    def elemen_di_titik(self, ctx, xy, tol=4.0):
        """(jarak, idx terdekat, nama, {semua idx berimpit}) elemen pin/marker/anchor yang titik tampilnya
        <= tol px dari xy, atau None. Satu lokasi beberapa event = beberapa marker bertumpuk di titik
        yang sama (marker dipakai ulang): SEMUANYA dianggap pin milik tag — melewati satu saja tidak
        mengubah piksel (perbaikan 2026-12-09: sebelumnya menghasilkan 'jejak pin KOSONG' palsu)."""
        best, semua = None, set()
        for idx, nama, p in self.titik_tampil(ctx):
            d = math.hypot(p[0] - xy[0], p[1] - xy[1])
            if d <= tol:
                semua.add(idx)
                if best is None or d < best[0]:
                    best = (d, idx, nama)
        return None if best is None else best + (semua,)


# =============================================================================== keluaran bersama
def kop(nama_gerbang, mesin, shots, catatan=()):
    f0 = mesin.rentang_frame(shots[0])[0]
    f1 = mesin.rentang_frame(shots[-1])[1]
    print(f'=== {nama_gerbang} ===')
    print(f'builder        : {mesin.nama_builder} ({mesin.path_builder}) sha256={mesin.sha_builder}')
    print(f'inisialisasi   : {mesin.cara_init}')
    print(f'shot_plan      : {mesin.plan_path}')
    print(f'shot_plan_sha256: {mesin.sha_plan}')
    print(f'rentang        : {shots[0]["id"]}-{shots[-1]["id"]} ({len(shots)} shot), frame {f0}-{f1} @ {mesin.FPS} fps')
    for s in getattr(mesin, 'tirai_dilewati', []) or []:
        tf0, tf1 = mesin.rentang_frame(s)
        print(f'DILEWATI-TIRAI : {s["id"]} frame {tf0}-{tf1} (tipe=buka_fase) tidak termasuk rentang dinilai')
    for sh in shots:
        if mesin.dipotong_builder(sh):
            print(f'catatan        : {sh["id"]} berakhir {sh["t_selesai_s"]:.3f} dtk, builder berhenti di frame '
                  f'{mesin.B.NFRAMES - 1} — sampel {sh["id"]} dipotong ke frame terakhir builder')
    for c in catatan:
        print(f'catatan        : {c}')
    sys.stdout.flush()


def tulis_hasil(path, data):
    if not path:
        return
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(f'hasil ditulis: {path}')


def ringkasan(nama_gerbang, mesin, shots, gagal, diperiksa, ekstra=None):
    d = dict(gerbang=nama_gerbang, status='GAGAL' if gagal else 'LOLOS',
             builder=mesin.nama_builder, builder_path=mesin.path_builder, builder_sha256=mesin.sha_builder,
             shot_plan=mesin.plan_path, shot_plan_sha256=mesin.sha_plan,
             rentang=[shots[0]['id'], shots[-1]['id']], shot_diperiksa=[s['id'] for s in shots],
             frame_diperiksa=diperiksa, pelanggaran=gagal, waktu=time.strftime('%Y-%m-%d %H:%M:%S'))
    if ekstra:
        d.update(ekstra)
    return d


def argumen_umum(ap, rentang_wajib=True):
    ap.add_argument('--builder', default=None,
                    help='modul builder perender rentang (mis. anim_3menit untuk animatic, anim_keluarga untuk prolog v5); '
                         'nama modul (dicari di folder scripts skill + ~/workspace/map-collage) atau path .py')
    ap.add_argument('--per-shot', action='store_true', help='ambil sampel per shot di seluruh rentang (wajib untuk LOLOS rentang)')
    ap.add_argument('--rentang', default=None, help='rentang shot, mis. SH001-SH030')
    ap.add_argument('--plan', default=PLAN_DEFAULT, help=f'shot_plan.json (bawaan {PLAN_DEFAULT})')
    ap.add_argument('--hasil', default=None, help='tulis ringkasan JSON (gerbang, status, rentang, builder, hash) ke berkas ini')
    ap.add_argument('--frames', default=None, help='frame tambahan, koma-dipisah (mis. 1650,1800)')


def siapkan(nama_gerbang, args):
    """Validasi argumen umum + bangun Mesin + ikat rentang. Kembalikan (mesin, shots) atau keluar."""
    if not args.builder:
        print(f'{nama_gerbang}: GAGAL — --builder wajib (builder yang benar-benar merender rentang itu; B1-a).')
        sys.exit(1)
    if not args.per_shot or not args.rentang:
        print(f'{nama_gerbang}: GAGAL — gerbang ini hanya sah dengan --per-shot --rentang <rentang> (B1-META).')
        sys.exit(1)
    a, b = parse_rentang(args.rentang)
    try:
        mesin = Mesin(args.builder, args.plan)
        shots = mesin.ikat_rentang(a, b)
    except BuilderTidakSah as e:
        print(f'=== {nama_gerbang} ===')
        print(f'builder: {args.builder}; rentang: {a}-{b}; plan: {args.plan}')
        print(f'{nama_gerbang}: GAGAL — --builder bukan builder perender rentang itu: {e}')
        tulis_hasil(args.hasil, dict(gerbang=nama_gerbang, status='GAGAL', builder=args.builder,
                                     rentang=[a, b], pelanggaran=[f'builder tidak sah: {e}']))
        sys.exit(1)
    except (OSError, ValueError) as e:
        print(f'{nama_gerbang}: tidak bisa jalan — {e}')
        sys.exit(2)
    return mesin, shots


def frame_tambahan(args):
    if not args.frames:
        return []
    return [(int(x), 'diminta --frames') for x in args.frames.split(',') if x.strip()]


# =============================================================================== cek leader per shot
def cek_leader_frame(mesin, fi, simpan=None):
    """Baris [(nama, jenis, piksel, d_tag, d_dot, ok, catatan)] untuk semua tag ber-pin di fi."""
    full, ctx = mesin.render(fi)
    semua_leader = {r['idx'] for r in ctx.rek if r['jenis'] == 'leader'}
    base_im, _ = mesin.render(fi, lewati=semua_leader)
    base = arr(base_im)
    rows = []
    for t in mesin.daftar_tag(ctx):
        nama = t['nama']
        if t['pin_xy'] is None:
            rows.append((nama, 'PIN TAK DIKETAHUI', 0, float('inf'), float('inf'), False, t['catatan']))
            continue
        el = mesin.elemen_di_titik(ctx, t['pin_xy'])
        virtual_dot = False
        r_virtual = 1
        if el is None:
            # Perbaikan B (rakit segmen-01 2026-12-10): marker wilayah TIDAK digambar
            # dot-nya (R6 builder) — gerbang tidak boleh menuntut jejak dot yang memang
            # tidak ada. Pakai cakram virtual di titik marker (r = r_dot leader, min 1 px)
            # sebagai "dot": leader tetap harus menyentuh tag (<=2 px) dan mencapai titik
            # marker (<=2 px). Bukan wilayah -> tetap PIN TAK TAMPAK.
            ev = (t['r'].get('g') or [None, None, None])[2] if t['nama'].startswith('tag lokasi') else None
            if ev is not None and mesin.wilayah_event(ev):
                virtual_dot = True
                r_virtual = max(int(round(t['r_dot'] or 1)), 1)
                idx_dot, nama_dot, idx_dot_semua = None, 'pin wilayah (cakram virtual, R6: tanpa dot)', set()
            else:
                rows.append((nama, 'PIN TAK TAMPAK', 0, float('inf'), float('inf'), False,
                             f'tidak ada pin/marker/anchor tergambar di titik pin ({t["pin_xy"][0]:.0f},{t["pin_xy"][1]:.0f}) '
                             f'{t["catatan"]}'))
                continue
        else:
            _, idx_dot, nama_dot, idx_dot_semua = el
            if len(idx_dot_semua) > 1:
                nama_dot += f' (+{len(idx_dot_semua) - 1} berimpit)'
        if t.get('anchor'):
            # tag tepi anchor tergambar di dalam anchor(): jejak tag = jejak geometri tag
            x0, y0, mk = Mesin.geom_paste(t['r'])
            foot_tag = np.zeros(base.shape[:2], bool)
            h, w = mk.shape
            xs0, ys0 = max(0, x0), max(0, y0)
            xs1, ys1 = min(base.shape[1], x0 + w), min(base.shape[0], y0 + h)
            if xs1 > xs0 and ys1 > ys0:
                foot_tag[ys0:ys1, xs0:xs1] = mk[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0]
            foot_dot = mask_diff(arr(mesin.render(fi, lewati=semua_leader | idx_dot_semua)[0]), base) & ~foot_tag
        else:
            foot_tag = mesin.jejak_tag_geometri(ctx, t, base.shape[:2])
            if virtual_dot:
                yy, xx = np.ogrid[:base.shape[0], :base.shape[1]]
                foot_dot = (xx - t['pin_xy'][0]) ** 2 + (yy - t['pin_xy'][1]) ** 2 <= r_virtual ** 2
            else:
                foot_dot = mask_diff(arr(mesin.render(fi, lewati=semua_leader | idx_dot_semua)[0]), base)
        m = np.zeros(base.shape[:2], bool)
        if t['leader_idx'] is not None:
            m = mask_diff(arr(mesin.render(fi, hanya_leader={t['leader_idx']})[0]), base)
        cat = f'pin: {nama_dot}' + (f'; {t["catatan"]}' if t['catatan'] else '')
        if virtual_dot:
            cat += f'; pin wilayah: cakram virtual r={r_virtual}px (R6)'
        if not foot_dot.any():
            cat += '; jejak pin KOSONG (pin tertutup lapisan lain / di luar layar)'
        if not foot_tag.any():
            cat += '; jejak tag KOSONG (tag tertutup / di luar layar)'
        if m.sum() == 0:
            gap = dmin(foot_tag, foot_dot)
            rows.append((nama, 'TANPA LEADER', 0, gap, gap, gap <= TOL_NOLEADER, cat))
        else:
            d_tag, d_dot = dmin(m, foot_tag), dmin(m, foot_dot)
            rows.append((nama, 'leader', int(m.sum()), d_tag, d_dot, d_tag <= TOL and d_dot <= TOL, cat))
        if simpan:
            ov = np.asarray(full.convert('RGB')).copy()
            ov[m] = (255, 0, 255)
            ov[foot_dot & ~m] = (0, 200, 255)
            Image.fromarray(ov).save(os.path.join(simpan, f'leader_f{fi:04d}_{len(rows):02d}_mask.png'))
    return rows


def main_per_shot(args):
    mesin, shots = siapkan('CEK_LEADER', args)
    kop('CEK_LEADER (B1-a, per shot)', mesin, shots,
        [f'ambang: leader->tag dan leader->dot <= {TOL} px; tanpa leader: tepi-ke-tepi <= {TOL_NOLEADER} px; '
         'tag diperiksa bila alpha >= 200/255'])
    simpan = args.simpan
    if simpan:
        os.makedirs(simpan, exist_ok=True)
    gagal, diperiksa, total, tanpa_sampel = [], [], 0, []
    # Pengecualian pudar narasi terukur (mt.pudar): alpha tag sebelum /
    # tengah / sesudah pudar dari rekaman paste Mesin (bukan rumus builder).
    for sh in shots:
        for d in ((sh.get('mt') or {}).get('pudar') or []):
            tag = d.get('tag')
            if not tag:
                # Pudar wash/border/label tanpa field tag (S8 SH017 Latin,
                # S9 SH007 Byzantine): tag lokasi TETAP tampil, jadi tidak
                # ada pengukuran alpha tag yang sah — mengukur 'tag None'
                # menghasilkan alpha 0 palsu sebelum/tengah pudar.
                # Pengukuran tag dilewati + dicetak; tag lokasi shot ini
                # tetap dinilai pengukuran leader biasa di bawah, dan
                # pudar BER-tag tetap diukur bertiga seperti sebelumnya.
                print(f"  DILEWATI-PUDAR-TANPA-TAG {sh['id']} slug {d.get('slug')} "
                      f"mulai={d['mulai_s']:.3f} durasi={d['durasi_dtk']:.1f}: "
                      'pudar tanpa field tag, pengukuran tag dilewati')
                continue
            titik = [('sebelum', d['mulai_s'] - 0.1, lambda a: a >= ALPHA_TAMPAK),
                     ('tengah', d['mulai_s'] + d['durasi_dtk'] / 2,
                      lambda a: 0.05 < a < 0.95),
                     ('sesudah', d['mulai_s'] + d['durasi_dtk'] + 0.1,
                      lambda a: a < 0.05)]
            hasil = []
            for nama_t, tt, syarat in titik:
                fi = max(0, min(int(round(tt * mesin.FPS)), mesin.B.NFRAMES - 1))
                _im, ctx = mesin.render(fi)
                alpha = 0.0
                for r in ctx.rek:
                    if (r['jenis'] == 'paste' and r.get('g')
                            and r['g'][0] == 'tag'
                            and r['g'][1].startswith('tag lokasi')):
                        # tag lokasi panel aktif; cocokkan lewat gambar loctag
                        # panel yang tag-nya sama dengan instruksi pudar
                        ev = r['g'][2]
                        panel = next((q for q in mesin.B.PANELS
                                      if q['ev'] == ev), None)
                        if panel is not None and panel.get('tag') == tag:
                            alpha = max(alpha, r.get('a', 0.0))
                ok = syarat(alpha)
                hasil.append(f'{nama_t} f{fi} alpha={alpha:.2f} '
                             f'{"LOLOS" if ok else "GAGAL"}')
                if not ok:
                    gagal.append(f"{sh['id']} pudar {tag} {nama_t} f{fi}: "
                                 f'alpha={alpha:.2f} melanggar syarat pudar narasi')
            print(f"  LOLOS-PENGECUALIAN-PUDAR {sh['id']} tag {tag} "
                  f"mulai={d['mulai_s']:.3f} durasi={d['durasi_dtk']:.1f}: "
                  + '; '.join(hasil))
    for sh in shots:
        sampel = mesin.sampel_shot(sh, frame_tambahan(args))
        if not sampel:
            tanpa_sampel.append(sh['id'])
            gagal.append(f'{sh["id"]}: shot tanpa sampel')
            continue
        for fi, why in sampel.items():
            rows = cek_leader_frame(mesin, fi, simpan)
            diperiksa.append(fi)
            print(f'== {sh["id"]} frame {fi} (t={fi / mesin.FPS:.2f}; {", ".join(why)}) — {len(rows)} tag')
            for nama, kind, n, dt_, dd_, ok, cat in rows:
                total += 1
                print(f'  {nama:34s} {kind:17s} piksel={n:4d} jarak->tag={dt_:6.2f}px jarak->dot={dd_:6.2f}px '
                      f'{"LOLOS" if ok else "GAGAL"}  [{cat}]')
                if not ok:
                    gagal.append(f'{sh["id"]} f{fi} {nama}: {kind} jarak->tag={dt_:.2f} jarak->dot={dd_:.2f} '
                                 f'(ambang {TOL}/{TOL_NOLEADER} px) [{cat}]')
            sys.stdout.flush()
    print()
    print(f'diperiksa: {len(diperiksa)} frame sampel, {total} pengukuran tag, {len(shots)} shot '
          f'({shots[0]["id"]}-{shots[-1]["id"]}), shot tanpa sampel: {len(tanpa_sampel)}')
    print(f'CEK_LEADER: {"GAGAL" if gagal else "LOLOS"} — {total - sum(1 for g in gagal if " f" in g)}/{total} '
          f'pengukuran lolos; berlaku hanya untuk builder {mesin.nama_builder} sha256={mesin.sha_builder[:12]}…, '
          f'plan sha256={mesin.sha_plan[:12]}…, rentang {shots[0]["id"]}-{shots[-1]["id"]}')
    tulis_hasil(args.hasil, ringkasan('cek_leader', mesin, shots, gagal, diperiksa))
    return 1 if gagal else 0


def main_frames_saja(args):
    """--builder selain anim_keluarga tanpa --per-shot: frame yang diminta saja (bukan LOLOS rentang).
    Patch tirai 2026-12-12: frame --frames yang jatuh di jendela tirai
    (Mesin sudah memuat plan, jadi jendela_tirai() tersedia) dilewati +
    dicetak DILEWATI-TIRAI; bila semua frame yang diminta tirai, hasilnya
    GAGAL (tidak ada yang diperiksa), bukan LOLOS 0/0."""
    mesin = Mesin(args.builder, args.plan)
    frames = [int(x) for x in (args.frames or '1650').split(',')]
    print(f'=== CEK_LEADER (frame tertentu, BUKAN LOLOS rentang) ===')
    print(f'builder: {mesin.nama_builder} sha256={mesin.sha_builder}; shot_plan_sha256={mesin.sha_plan}')
    tf = tn = 0
    dilewati_tirai = 0
    frame_diperiksa = 0
    for fi in frames:
        tirai = mesin._tirai_pada_frame(fi)
        if tirai is not None:
            dilewati_tirai += 1
            print(f'DILEWATI-TIRAI frame {fi}: jatuh di jendela tirai {tirai[2]} '
                  f'frame {tirai[0]}-{tirai[1]}; tirai dinilai cek_tirai_fase')
            continue
        frame_diperiksa += 1
        rows = cek_leader_frame(mesin, fi, args.simpan)
        print(f'== frame {fi} (t={fi / mesin.FPS:.2f}) ==')
        for nama, kind, n, dt_, dd_, ok, cat in rows:
            tn += 1
            tf += not ok
            print(f'  {nama:34s} {kind:17s} piksel={n:4d} jarak->tag={dt_:6.2f}px jarak->dot={dd_:6.2f}px '
                  f'{"LOLOS" if ok else "GAGAL"}  [{cat}]')
    if dilewati_tirai and frame_diperiksa == 0:
        print(f'LEADER: GAGAL — semua {dilewati_tirai} frame yang diminta jatuh di tirai; '
              'tidak ada frame biasa yang diperiksa (tirai dinilai cek_tirai_fase)')
        return 1
    print(f'LEADER: {"GAGAL" if tf else "LOLOS"} — {tn - tf}/{tn} tag menyentuh dot dan tag '
          '(frame tertentu saja; LOLOS rentang butuh --per-shot --rentang)')
    return 1 if tf else 0


# =============================================================================== mode lama (prolog v5)
def main_lama(args):
    """Cek lama 7 keluarga anim_keluarga (prolog v5, 33/33) — kode asli dipertahankan."""
    os.environ.setdefault('MC_WORK', os.path.join(WS, 'map-collage'))
    A = impor_builder(args.builder or BUILDER_BAWAAN)
    if not hasattr(A, 'TILES') or not hasattr(A, 'ANCHOR_IN'):
        print('mode lama hanya untuk anim_keluarga (TILES/ANCHOR_IN); pakai --per-shot --rentang untuk builder lain')
        return 2
    seed_of = {f: 11 + 'ABCDEFG'.index(f) for f in 'ABCDEFG'}

    def render(fi, only_seed=None, off_leader=False, skip_img=None):
        orig_leader, orig_paste = A.leader, A.paste_env

        def lead(c, dot, r, tag_xy, img, s, a, seed):
            if off_leader or (only_seed is not None and seed != only_seed):
                return None
            return orig_leader(c, dot, r, tag_xy, img, s, a, seed)

        def paste(c, img, x, y, s, a):
            if skip_img is not None and img is skip_img:
                return
            return orig_paste(c, img, x, y, s, a)
        A.leader, A.paste_env = lead, paste
        try:
            return A.frame(fi)
        finally:
            A.leader, A.paste_env = orig_leader, orig_paste

    def cek_frame(fi, simpan=None):
        t = fi / A.FPS
        full = render(fi)
        base = arr(render(fi, off_leader=True))
        rows, fails = [], 0
        if simpan:
            full.save(os.path.join(simpan, f'leader_f{fi:04d}_penuh.png'))
        for fam in 'ABCDEFG':
            d = A.TILES[fam]
            t_in = A.ANCHOR_IN if fam == 'B' else d['t_in']
            if t < t_in + 0.5 or (fam != 'B' and d.get('t_out') is not None and t >= d['t_out']):
                continue
            dot_img = A.ANCHOR['intact'] if fam == 'B' else d['img']
            foot_tag = mask_diff(arr(render(fi, off_leader=True, skip_img=d['tag'])), base)
            foot_dot = mask_diff(arr(render(fi, off_leader=True, skip_img=dot_img)), base)
            m = mask_diff(arr(render(fi, only_seed=seed_of[fam])), base)
            d_tag, d_dot = dmin(m, foot_tag), dmin(m, foot_dot)
            if m.sum() == 0:
                gap = dmin(foot_tag, foot_dot)
                ok = gap <= TOL_NOLEADER
                rows.append((fam, 'TANPA LEADER', 0, gap, gap, ok))
            else:
                ok = d_tag <= TOL and d_dot <= TOL
                rows.append((fam, 'leader', int(m.sum()), d_tag, d_dot, ok))
            fails += (not ok)
            if simpan:
                ov = np.asarray(full.convert('RGB')).copy()
                ov[m] = (255, 0, 255)
                Image.fromarray(ov).save(os.path.join(simpan, f'leader_f{fi:04d}_{fam}_mask.png'))
        print(f'== frame {fi} (t={t:.2f}) ==')
        for fam, kind, n, dt_, dd_, ok in rows:
            print(f'  {fam}: {kind:12s} piksel={n:4d}  jarak->tag={dt_:5.2f}px  jarak->dot={dd_:5.2f}px  '
                  f'{"LOLOS" if ok else "GAGAL"}')
        return fails, len(rows)

    A.build()
    print(f'builder: {A.__name__} ({os.path.abspath(A.__file__)}) sha256={sha256_berkas(os.path.abspath(A.__file__))}; '
          'mode lama: TIDAK terikat shot plan (builder prolog tidak membaca shot_plan.json) — '
          'hasil tidak sah sebagai LOLOS rentang shot (B1-a/B1-META)')
    frames = [int(x) for x in (args.frames or '1650').split(',')]
    simpan = args.simpan
    if simpan:
        os.makedirs(simpan, exist_ok=True)
    tf = tn = 0
    for fi in frames:
        f, n = cek_frame(fi, simpan)
        tf += f
        tn += n
    print(f'LEADER: {"GAGAL" if tf else "LOLOS"} — {tn - tf}/{tn} keluarga menyentuh dot dan tag')
    return 1 if tf else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    argumen_umum(ap)
    ap.add_argument('--simpan', default=None, help='folder untuk menyimpan gambar mask leader (diagnostik)')
    args = ap.parse_args()
    if args.per_shot or args.rentang:
        if not args.builder:
            args.builder = BUILDER_BAWAAN     # akan GAGAL di ikat_rentang: anim_keluarga tidak membaca plan
        return main_per_shot(args)
    if args.builder and args.builder not in (BUILDER_BAWAAN, BUILDER_BAWAAN + '.py'):
        return main_frames_saja(args)
    return main_lama(args)


if __name__ == '__main__':
    sys.exit(main())
