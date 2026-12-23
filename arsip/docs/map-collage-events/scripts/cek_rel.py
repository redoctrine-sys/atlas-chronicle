#!/usr/bin/env python3
"""cek_rel.py — gerbang S8 (+ K3 butir 4, B3-b butir 5), review animatic 3 menit 2026-12-09
(map-collage-events §7 "Rel (rev. 2026-12-09)"; map-timeline §4 K2/K3/B3-b).

Perintah:
    python3 cek_rel.py --builder <modul_builder> --per-shot --rentang SH001-SH030

Membaca KEADAAN rel yang dipakai builder per frame sampel — baris yang benar-benar diserahkan ke
rail2.rail_fam() (dicatat oleh perekam Mesin di cek_leader.py), bukan piksel — beserta potongan
panel/kartu yang benar-benar ditempel di frame itu. Baris rel dipetakan ke event plan lewat
(event.rel.tanggal, event.rel.teks); baris yang tidak cocok dengan event mana pun = pointer
topik (mis. roll-call prolog). Strip aktif = baris terakhir (konvensi rail2.rail_fam).

Pelanggaran (GAGAL bila >= 1):
  (1) strip aktif != event panel/kartu yang sedang tampil (kartu pendamping dengan
      event.pendamping_dari dihitung sebagai event induknya; panel didahulukan dari kartu);
  (2) sesudah batas bab prolog (shot ber-bab selain HOOK/PROLOG/PUTAR — PUTAR
      = Bab 0, opsi (b) Skipper 2026-12-11): masih ada entri prolog di rel
      — pointer topik tanpa event, baris 'PROLOG', atau event yang shot pertamanya ber-bab
      PROLOG/HOOK (termasuk ev_001);
  (3) simbol node baris event != jenis marker peta event itu (mt.marker[0].jenis shot pertama
      event; tanpa marker = 'other' / titik krem);
  (4) baris event ber-`event.rel.kilas_balik: true` tanpa penanda kilas balik, ATAU teks penanda
      yang digambar menyatakan fase berbeda dari tanggal entri itu sendiri. Kontrak penanda:
      baris rel membawa elemen ke-5+ berupa string 'kilas_balik' atau dict {'kilas_balik': True};
      teks = label fase dari tanggal entri — 'PRE FALL' / 'THE FALL' / 'POST FALL' (DIPUTUSKAN
      Skipper 2026-12-10 19:10, N1 = opsi A; posisi (1158,593) slot varian D + daftar sesudah
      tanggal, 18:39). Harapan dihitung dari EVENT PLAN (event.rel.tahun_cerita bila ada, selain
      itu rail2.yr(event.rel.tanggal / ticker)) dengan batas fase rail2.FASE (pra < 1204,25 <=
      peristiwa < 1205,0 <= pasca), lalu dibandingkan dengan teks yang dicatat rail2
      (RAIL_STATE stats 'penanda_kb'). GAGAL juga bila tanggal entri tanpa tahun (penanda tidak
      bisa ditentukan; tidak ditebak). RIWAYAT: sampai 2026-12-10 butir ini menegakkan teks
      konstan 'PRE FALL' untuk semua entri (salah fakta untuk entri >= 1204,25, review global
      ronde 2 N1);
  (5) pointer topik bertanggal (B3-b butir 5): baris yang bukan event (selain kepala 'PROLOG')
      dengan kolom tanggal tidak kosong.
Sampel: sampel B1-a (alpha penuh tag, tengah, akhir) + tiap panel masuk/keluar dan tiap kartu
masuk (+0,1 dtk) yang jatuh di shot itu.
--uji-negatif: baris aktif frame pertama yang menampilkan event diganti event lain -> harus GAGAL.
Keluar 0 LOLOS, 1 GAGAL, 2 tidak bisa jalan.

Patch tirai fase (vonis Opus 2026-12-12, pilihan (b) staging dulu): shot
ber-tipe persis 'buka_fase' dilewati lewat Mesin.ikat_rentang/sampel_shot
(cek_leader.py, dicetak DILEWATI-TIRAI) — rel tertutup tirai, tidak dinilai
di sini. AturanMode mengabaikan shot tirai: tirai TIDAK memutus rangkaian
zoom dan durasinya TIDAK dihitung ke min_s (dua shot zoom pendek yang hanya
mencapai 4 dtk berkat tirai TIDAK menjadi mode out); bila mode berganti
sesudah tirai, waktu switch = awal tirai, jadi crossfade 400 ms harus
selesai SEBELUM tirai dibuka — crossfade yang masuk tirai tertangkap GAGAL
oleh nilai_v65/jendela (frame batas sebelum tirai wajib ada di sampel dan
menuntut crossfade berjalan; frame pertama sesudah tirai menuntut mode baru
tanpa crossfade berjalan). hist()/kini() mengabaikan shot tirai.
Status: DITERAPKAN ke asli 2026-12-12 (gerbang S1 uji selesai; regresi plan tanpa tirai di patch-cek-leader-staging-20261212/regresi-tanpa-tirai/); lolos uji sintetis; belum teruji render bertirai.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cek_leader as CL   # noqa: E402

BAB_PROLOG = ('HOOK', 'PROLOG', 'PUTAR')   # (b) DIPUTUSKAN Skipper 2026-12-11 (SH013 opsi b):
# shot PUTAR = montase putar Bab 0 — naskah mencatat V013 Bab 0, jadi gerbang
# memperlakukannya sebagai prolog (butir 2 tidak menuntut rel bersih di sini).
# Plan TIDAK berubah (bab PUTAR sudah di plan segmen-01 SH013); hanya gerbang.
# Plan episode TIDAK PUNYA shot ber-bab PUTAR (0/355) — pilot tak tersentuh.


class Rel:
    def __init__(self, mesin):
        self.m = mesin
        self.ev = {}            # id -> event dict (shot pertama)
        self.ev_shot = {}       # id -> shot pertama
        for sh in mesin.plan['shots']:
            e = sh.get('event')
            if e and e['id'] not in self.ev:
                self.ev[e['id']] = e
                self.ev_shot[e['id']] = sh
        self.kunci = {}
        for i, e in self.ev.items():
            if e.get('rel'):
                self.kunci.setdefault((e['rel'].get('tanggal'), e['rel'].get('teks')), i)
        self.panel_masuk = {p['ev']: p['masuk'] for p in getattr(mesin.B, 'PANELS', []) or []}
        self.card_in = dict(getattr(mesin.B, 'CARD_IN', {}) or {})

    def induk(self, ev):
        e = self.ev.get(ev) or {}
        return e.get('pendamping_dari') or ev

    def ev_baris(self, row):
        return self.kunci.get((row[0], row[1]))

    def jenis_marker(self, ev):
        mk = ((self.ev_shot[ev].get('mt') or {}).get('marker') or [])
        return mk[0].get('jenis', 'other') if mk else 'other'

    @staticmethod
    def penanda_kb(row):
        for x in row[4:]:
            if x == 'kilas_balik' or (isinstance(x, dict) and x.get('kilas_balik')):
                return True
        return False

    def tampil(self, ctx):
        """event panel / kartu / kliping yang ditempel di frame ini — yang TERBARU masuk.
        Rev. 2026-12-10 (rakit segmen-01): 'yang tampil' = fokus penonton, yaitu panel/
        kartu/kliping yang paling baru masuk (waktu masuk panel vs CARD_IN kartu vs
        masuk panel untuk kliping). Panel lama yang sedang mengecil (fakta memudar)
        tidak boleh mengalahkan kartu event baru yang baru masuk (kasus SH015 f2825:
        fakta ev_011 memudar vs kartu ev_012 baru — rel benar ev_012). Kliping
        (sisa event lama) juga kalah dari kartu yang lebih baru. Seri (waktu sama)
        dimenangkan panel, lalu kartu, lalu kliping."""
        cand = []
        for r in ctx.rek:
            if r['jenis'] != 'paste' or not r['g'] or r['a'] <= 0:
                continue
            g0 = r['g'][0]
            if g0 in ('lukisan', 'panel', 'tag_panel'):
                cand.append((self.panel_masuk.get(r['g'][2], -1), 3, r['g'][2], 'panel'))
            elif g0 == 'kartu' and r['g'][2] in self.ev:
                cand.append((self.card_in.get(r['g'][2], -1), 2, r['g'][2], 'kartu'))
            elif g0 == 'kliping':
                cand.append((self.panel_masuk.get(r['g'][2], -1), 1, r['g'][2], 'kliping'))
        if cand:
            _t, _p, ev, jenis = max(cand)
            return ev, jenis
        kartu = [r['g'][2] for r in ctx.rek if r['jenis'] == 'paste' and r['g'] and r['g'][0] == 'kartu' and r['a'] > 0]
        return None, ('kartu ' + str(kartu[-1]) if kartu else 'tanpa kartu')

    def penanda_harap(self, e):
        """Label fase dari tanggal entri event plan `e` (N1 = A). None bila tanpa tahun."""
        r2 = self.m.rail2
        ev = self.ev[e]
        rel = ev.get('rel') or {}
        if rel.get('tahun_cerita') is not None:
            y = float(rel['tahun_cerita'])
        else:
            y = r2.yr(rel.get('tanggal') or ev.get('ticker') or '')
        return None if y is None else r2.FASE_TAMPIL[r2.fase_dari_tahun(y)[0]]

    def nilai_penanda(self, stats):
        """Butir (4) teks: tiap penanda yang DIGAMBAR rail2 (stats 'penanda_kb') harus sama
        dengan label fase dari tanggal entrinya sendiri. Fase A 2026-12-11 (Tugas 3):
        penanda di SLOT digambar 'FLASHBACK · <fase>' — harapan ikut sadar-tempat."""
        out = []
        for p in (stats or {}).get('penanda_kb', []) or []:
            e = self.kunci.get((p['tanggal'], p['nama']))
            if p['teks'] is None:
                out.append(f'(4) {e or "?"} "{p["tanggal"]} · {p["nama"]}" ({p["tempat"]}): tanggal entri tanpa '
                           f'tahun — penanda kilas balik tidak bisa ditentukan')
                continue
            if e is None:
                continue                    # bukan event plan: (5) menangani pointer bertanggal
            harap = self.penanda_harap(e)
            if p['tempat'] == 'slot' and harap is not None:
                harap = 'FLASHBACK · ' + harap
            if p['teks'] != harap:
                out.append(f'(4) {e} "{p["tanggal"]} · {p["nama"]}" ({p["tempat"]}): penanda "{p["teks"]}" '
                           f'!= fase tanggal entri "{harap}"')
        return out

    def ev_sebelum(self, t):
        """Event shot terbaru (t_mulai <= t) yang punya event — 'event yang sedang
        berjalan' menurut plan, untuk shot tanpa event sendiri (lanjutan cerita event
        sebelumnya). Dipakai kelonggaran lead panel (D1)."""
        cur = None
        for s in self.m.plan['shots']:
            if s['t_mulai_s'] > t:
                break
            e = (s.get('event') or {}).get('id')
            if e:
                cur = e
        return cur

    def nilai(self, rows, tampil, bab, stats=None, t=None):
        """Daftar pelanggaran untuk satu frame.
        Rev. 2026-12-10 (rakit segmen-01): butir (1) membolehkan lag rel dalam jendela
        lead panel — panel masuk ~0,1 dtk SEBELUM t_mulai shot-nya (masuk_s =
        t_mulai - 0,1, desain onset), sementara rel beralih di batas shot. Di jendela
        [panel_masuk, t_mulai) strip aktif = event yang sedang berjalan (shot terbaru
        yang punya event, bisa shot lanjutan tanpa event sendiri) adalah keadaan yang
        dirancang, bukan rel yang salah. Epsilon 1e-6 di batas bawah menutup selisih
        pembulatan frame (t = fi/FPS vs masuk_s plan). Di luar jendela itu (1) tetap
        berlaku penuh; uji negatif (tanpa t) tidak mendapat kelonggaran ini.
        Fase B 2026-12-11 (cek_rel 5): selama shot PUTAR rel wajar menunjukkan pointer
        PROLOG (rewind) sementara panel berikutnya sudah lead-in — pengecualian lead
        juga berlaku bila ev_aktif None (pointer topik) dan bab == 'PUTAR'
        (perlakuan PUTAR yang sama seperti butir (2))."""
        out = self.nilai_penanda(stats)
        if not rows:
            return out
        aktif = rows[-1]
        ev_aktif = self.ev_baris(aktif)
        if tampil[0] is not None:
            harap = self.induk(tampil[0])
            if ev_aktif != harap:
                di_jendela_lead = False
                if t is not None and tampil[1] == 'panel':
                    t_mulai_harap = (self.ev_shot.get(harap) or {}).get('t_mulai_s')
                    masuk_harap = self.panel_masuk.get(harap)
                    if (masuk_harap is not None and t_mulai_harap is not None
                            and masuk_harap - 1e-6 <= t < t_mulai_harap
                            and ((ev_aktif is not None
                                  and self.induk(ev_aktif) == self.induk(self.ev_sebelum(t)))
                                 # Fase B 2026-12-11 (cek_rel 5, Opus review v7):
                                 # selama shot PUTAR rel wajar menunjukkan pointer
                                 # PROLOG (rewind) sementara panel berikutnya sudah
                                 # lead-in — perlakuan PUTAR yang sama seperti butir
                                 # (2); tanpa ini 2 frame lead-in ev_011 di ujung
                                 # SH013 selalu GAGAL walau rel + panel sudah benar.
                                 or (ev_aktif is None and bab == 'PUTAR'))):
                        di_jendela_lead = True
                if not di_jendela_lead:
                    out.append(f'(1) strip aktif "{aktif[0]} · {aktif[1]}" ({ev_aktif or "pointer topik"}) != '
                               f'event tampil {harap} lewat {tampil[1]}')
        pasca_prolog = bab not in BAB_PROLOG
        for row in rows:
            e = self.ev_baris(row)
            if pasca_prolog:
                if e is None:
                    out.append(f'(2) entri prolog/pointer "{row[0]} · {row[1]}" masih di rel bab {bab}')
                elif self.ev_shot[e].get('bab') in BAB_PROLOG:
                    out.append(f'(2) event prolog {e} "{row[0]} · {row[1]}" masih di rel bab {bab}')
            if e is not None:
                jm = self.jenis_marker(e)
                if row[3] != jm:
                    out.append(f'(3) node {e} "{row[1]}" bersimbol {row[3]} != marker peta {jm}')
                if (self.ev[e].get('rel') or {}).get('kilas_balik') and not self.penanda_kb(row):
                    out.append(f'(4) {e} "{row[1]}" kilas_balik tanpa penanda')
            elif row[1] != 'PROLOG' and str(row[0]).strip():
                out.append(f'(5) pointer topik "{row[1]}" bertanggal "{row[0]}"')
        return out


def sampel_tambahan(mesin, sh):
    out = []
    f0, f1 = mesin.rentang_frame(sh)
    for p in getattr(mesin.B, 'PANELS', []) or []:
        for t, why in ((p['masuk'] + 0.1, f'panel {p["ev"]} masuk'),
                       (p['masuk'] + p['tampil'] - 0.1, f'panel {p["ev"]} keluar')):
            fi = int(round(t * mesin.FPS))
            if f0 <= fi <= f1:
                out.append((fi, why))
    for ev, t in (getattr(mesin.B, 'CARD_IN', {}) or {}).items():
        fi = int(round((t + 0.1) * mesin.FPS))
        if f0 <= fi <= f1:
            out.append((fi, f'kartu {ev} masuk'))
    return out


# ---- v6.5: rel dua mode — butir (6)–(10) (map-collage-events §7 rev. 2026-12-10) ----
FAM_NAMA = {'A': 'THE CRUSADE', 'B': 'BYZANTIUM', 'C': 'LATIN KINGS', 'D': 'ISLAMIC WORLD',
            'E': 'STEPPE', 'F': 'EAST ASIA', 'G': 'IDEAS'}
TAHUN_KEPALA = {'BEFORE': '1198–1204', 'THE FALL': '1204', 'AFTER': '1205–1210'}


class AturanMode:
    """Mode rel + kini + riwayat dihitung ULANG dari plan, tidak mengimpor builder
    (hanya rail2.tahun_cerita/fase_dari_tahun sebagai fungsi murni).
    Patch tirai 2026-12-12: shot ber-tipe persis 'buka_fase' diabaikan —
    tidak memutus rangkaian zoom, durasinya tidak dihitung ke min_s
    (durasi rangkaian = rentang shot zoom pertama..terakhir dikurangi
    durasi tirai di antaranya; tanpa tirai identik dengan aturan lama),
    dan bila mode berganti sesudah tirai, switch = awal tirai pertama
    dalam blok tirai yang mendahului pergantian itu (crossfade harus
    selesai sebelum tirai dibuka). Tirai di ujung plan tidak membuat
    switch (tidak ada mode sesudahnya). hist()/kini() mengabaikan tirai."""
    def __init__(self, plan, rail2, zoom_maks=1.1, min_s=4.0):
        self.r2 = rail2
        sh = plan['shots']
        self.shots = sh
        t_end = sh[-1]['t_selesai_s']
        self.runs, cur = [], []
        cur_a = None              # awal run efektif (awal tirai pendahulu bila ada)
        cur_tirai_s = 0.0         # durasi tirai di antara shot zoom cur
        tirai_awal = None         # awal blok tirai yang sedang menunggu shot biasa berikutnya
        tirai_s = 0.0             # durasi blok tirai itu
        for s in sh + [None]:
            if s is not None and s.get('tipe') == 'buka_fase':
                if tirai_awal is None:
                    tirai_awal = s['t_mulai_s']
                tirai_s += s['t_selesai_s'] - s['t_mulai_s']
                continue
            z = None if s is None else ((s.get('mt') or {}).get('kamera') or {}).get('zoom')
            if z is not None and z <= zoom_maks:
                if not cur:
                    cur_a = tirai_awal if tirai_awal is not None else s['t_mulai_s']
                    cur_tirai_s = 0.0
                else:
                    cur_tirai_s += tirai_s   # tirai di tengah rangkaian: tidak dihitung min_s
                cur.append(s)
            else:
                if cur:
                    durasi = (cur[-1]['t_selesai_s'] - cur[0]['t_mulai_s']) - cur_tirai_s
                    if durasi >= min_s:
                        if s is None:
                            b = t_end        # tirai ekor: tidak ada switch sesudahnya
                        elif tirai_awal is not None:
                            b = tirai_awal   # mode berganti sesudah tirai: switch = awal tirai
                        else:
                            b = s['t_mulai_s']
                        self.runs.append((cur_a, b))
                    cur, cur_a, cur_tirai_s = [], None, 0.0
            tirai_awal, tirai_s = None, 0.0
        self.switch = sorted([(a, 'out') for a, _b in self.runs if a > 0] +
                             [(b, 'in') for _a, b in self.runs if b < t_end])
        self.ev = {}
        for s in sh:
            if s.get('tipe') == 'buka_fase':
                continue
            e = s.get('event')
            if e and e['id'] not in self.ev:
                rel = e.get('rel') or {}
                self.ev[e['id']] = (rail2.tahun_cerita(e), bool(rel.get('kilas_balik')), bool(rel.get('lompat_maju')))

    def mode(self, t):
        return 'out' if any(a <= t < b for a, b in self.runs) else 'in'

    def jendela(self, t):
        return next(((ts, m) for ts, m in self.switch if ts - 0.4 <= t < ts), None)

    def hist(self, t):
        seen = []
        for s in self.shots:
            if s.get('tipe') == 'buka_fase':
                continue
            if s['t_mulai_s'] > t:
                break
            a = ((s.get('mt') or {}).get('rel') or {}).get('aktif')
            if a and a not in seen:
                seen.append(a)
        return seen

    def kini(self, t, prolog_end):
        if t < prolog_end:
            return 1198.0 + 6.0 * min(t / prolog_end, 1.0)
        k = None
        # beat TERAKHIR (bukan maks): telusuri urutan shot, bukan urutan unik
        for s in self.shots:
            if s.get('tipe') == 'buka_fase':
                continue
            if s['t_mulai_s'] > t:
                break
            a = ((s.get('mt') or {}).get('rel') or {}).get('aktif')
            y, kb, lm = self.ev.get(a, (None, False, False))
            if a and not kb and not lm and y is not None and y >= 1198:
                k = y
        return k


def nilai_v65(st, t, aturan, prolog_end):
    """Pelanggaran butir (6)–(10) untuk satu frame dari RAIL_STATE builder."""
    out = []
    if not st:
        return ['(6) RAIL_STATE kosong — builder bukan v6.5']
    harap = aturan.mode(t)
    if st['mode'] != harap:
        out.append(f'(6) mode {st["mode"]} != aturan {harap} pada t={t:.3f}')
    jw = aturan.jendela(t)
    if jw:
        ts, baru = jw
        p = (t - (ts - 0.4)) / 0.4
        if st.get('mode_baru') != baru or abs(st.get('p', 1.0) - p) > 1 / 12:
            out.append(f'(9) crossfade ke {baru} (selesai {ts:.3f}): builder mode_baru={st.get("mode_baru")} p={st.get("p")}, harap p={p:.2f}')
    elif st.get('mode_baru') is not None:
        out.append(f'(9) crossfade berjalan di luar jendela 400 ms sebelum t_mulai_s (t={t:.3f})')
    rows, stats = st['rows'], st['stats'] or {}
    if rows and stats.get('slot') != tuple(rows[-1][:2]):
        out.append(f'(1/v6.5) slot {stats.get("slot")} != baris aktif {tuple(rows[-1][:2])} (mode {st["mode"]})')
    if st['mode'] == 'in':
        if stats.get('n_baris', 0) > 12:
            out.append(f'(7) {stats["n_baris"]} baris > 12')
        nama_h = FAM_NAMA.get(rows[-1][2], 'THE WORLD') if rows else 'THE WORLD'
        kini = aturan.kini(t, prolog_end)
        fase_h = aturan.r2.fase_dari_tahun(kini)[0]
        baris1_h = aturan.r2.FASE_TAMPIL[fase_h] + ' · ' + TAHUN_KEPALA[fase_h]
        if stats.get('kepala') != (baris1_h, nama_h):
            out.append(f'(7) kepala {stats.get("kepala")} != {(baris1_h, nama_h)}')
    else:
        harap_ids = {a for a in aturan.hist(t) if aturan.ev.get(a, (None,))[0] is not None}
        titik = {e for v in (stats.get('jalur') or {}).values() for e in v.get('evs', [])}
        if titik != harap_ids:
            out.append(f'(8) titik jalur ≠ riwayat rel.aktif: lebih {sorted(titik - harap_ids)[:5]}, kurang {sorted(harap_ids - titik)[:5]}')
    for nama, teks, tw, maks in stats.get('terlalu_lebar', []):
        out.append(f'(10) {nama} "{teks}" {tw} px > {maks} px')
    eb = stats.get('penanda_slot')
    if eb and eb[1] + 13 >= 623:
        out.append(f'(10) penanda kilas balik "{eb[2]}" di y={eb[1]} menyentuh pita subtitle')
    return out


def cek_piksel_penanda_kb(im, st):
    """MT-8 (review global 2026-12-10): penanda kilas balik di slot harus TAMPAK di piksel —
    bukan hanya tercatat. Cek ini hanya mengukur KEHADIRAN glif emas (tidak membaca teks); teks
    penanda (label fase dari tanggal entri, N1 = A) diperiksa butir (4) dari stats 'penanda_kb'.
    Hanya di frame diam (tanpa langkah/crossfade). Ambang: >= 30 piksel emas (jarak RGB ke
    (245,190,50) <= 60) di kotak x1158–1250, y590–612, dan 0 piksel emas di pita subtitle tepat
    di bawahnya (y623–630). Mockup 2-mode terukur 64 px pada tol 60 dengan teks 'PRE FALL'
    (teks terpendek dari tiga label; 'THE FALL'/'POST FALL' lebih lebar -> lebih banyak piksel)."""
    stats = (st or {}).get('stats') or {}
    slot = stats.get('penanda_slot')
    if not slot or slot[2] is None or st.get('mode_baru') is not None or st.get('langkah'):
        return []
    try:
        import numpy as np
    except ImportError:
        return ['(10p) numpy tidak ada — cek piksel penanda kilas balik TIDAK TERUKUR']
    a = np.asarray(im.convert('RGB')).astype(int)
    def emas(y0, y1):
        r = a[y0:y1, 1158:1250]
        return int((np.abs(r - np.array([245, 190, 50])).sum(axis=2) <= 60).sum())
    n, bawah = emas(590, 613), emas(623, 631)
    out = []
    if n < 30:
        out.append(f'(10p) penanda "{slot[2]}" tidak tampak di piksel: {n} px emas < 30 (y590–612)')
    if bawah > 0:
        out.append(f'(10p) {bawah} px emas penanda "{slot[2]}" di pita subtitle y623–630')
    return out


cek_piksel_pre_fall = cek_piksel_penanda_kb     # nama lama (MT-8), dipertahankan untuk pemanggil lama


def sampel_switch(mesin, sh, aturan):
    out = []
    f0, f1 = mesin.rentang_frame(sh)
    for ts, m in aturan.switch:
        for t, why in ((ts - 0.4, f'awal crossfade ke {m}'), (ts - 1 / mesin.FPS, f'akhir crossfade ke {m}'),
                       (ts, f't_mulai_s mode {m}')):
            fi = int(round(t * mesin.FPS))
            if f0 <= fi <= f1:
                out.append((fi, why))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    CL.argumen_umum(ap)
    ap.add_argument('--uji-negatif', action='store_true', help='ganti strip aktif dengan event lain; harus GAGAL')
    args = ap.parse_args()
    mesin, shots = CL.siapkan('CEK_REL', args)
    R = Rel(mesin)
    A = AturanMode(mesin.plan, mesin.rail2)
    CL.kop('CEK_REL (S8 + K3(4) + B3-b(5))', mesin, shots,
           ['ambang: 0 frame strip aktif != event tampil; 0 entri prolog sesudah batas bab; 0 node salah simbol; '
            '0 kilas_balik tanpa penanda; 0 pointer topik bertanggal; v6.5 (6)-(10): mode per frame = aturan K12a, '
            'kepala/daftar <=12, titik jalur = riwayat rel.aktif, crossfade selesai di t_mulai_s, teks <=116/128/136 px',
            'kontrak penanda kilas balik: elemen baris rel ke-5+ = "kilas_balik"; teks = label fase dari tanggal entri '
            '(PRE FALL / THE FALL / POST FALL, DIPUTUSKAN Skipper 2026-12-10 19:10 N1=A); slot (1158,593) + daftar sesudah tanggal (18:39)'])
    gagal, diperiksa = [], []
    contoh = None
    contoh65 = None
    contoh_kb = None
    for sh in shots:
        sampel = mesin.sampel_shot(sh, CL.frame_tambahan(args) + sampel_tambahan(mesin, sh) + sampel_switch(mesin, sh, A))
        if not sampel:
            gagal.append(f'{sh["id"]}: shot tanpa sampel')
            continue
        n_sh = 0
        for fi, why in sampel.items():
            im_f, ctx = mesin.render(fi)
            diperiksa.append(fi)
            rel = [r for r in ctx.rek if r['jenis'] == 'rel']
            tampil = R.tampil(ctx)
            if not rel:
                print(f'== {sh["id"]} f{fi}: rel TIDAK digambar builder — tidak ada keadaan rel untuk diperiksa')
                continue
            rows = rel[-1]['rows']
            st65 = getattr(mesin.B, 'RAIL_STATE', None)
            v = R.nilai(rows, tampil, sh.get('bab'), stats=(st65 or {}).get('stats'), t=fi / mesin.FPS)
            v += nilai_v65(st65, fi / mesin.FPS, A, mesin.B.PROLOG_END)
            v += cek_piksel_penanda_kb(im_f, st65)
            if contoh65 is None and st65:
                contoh65 = (dict(st65), fi)
            if contoh_kb is None and ((st65 or {}).get('stats') or {}).get('penanda_kb'):
                contoh_kb = (dict(st65['stats']), fi)
            if contoh is None and tampil[0] is not None:
                contoh = (rows, tampil, sh.get('bab'), fi)
            aktif = rows[-1] if rows else ('', '')
            print(f'== {sh["id"]} f{fi} (t={fi / mesin.FPS:.2f}; {", ".join(why)}) bab {sh.get("bab")}: '
                  f'{len(rows)} baris, aktif "{aktif[0]} · {aktif[1]}", tampil {tampil[0] or "-"} ({tampil[1]}) — '
                  f'{"LOLOS" if not v else str(len(v)) + " pelanggaran"}')
            for x in v:
                print('   GAGAL', x)
                gagal.append(f'{sh["id"]} f{fi}: {x}')
            n_sh += 1
        sys.stdout.flush()
    neg = None
    if args.uji_negatif:
        print()
        print('-- uji negatif --')
        if contoh is None:
            print('  tidak ada frame dengan event tampil')
        else:
            rows, tampil, bab, fi = contoh
            lain = next(((e['rel']['tanggal'], e['rel']['teks'], '-', 'other') for i, e in R.ev.items()
                         if e.get('rel') and i != R.induk(tampil[0])), None)
            palsu = list(rows[:-1]) + [lain]
            v = [x for x in R.nilai(palsu, tampil, bab) if x.startswith('(1)')]
            neg = bool(v)
            print(f'  f{fi}: strip aktif diganti "{lain[0]} · {lain[1]}" -> '
                  f'{"GAGAL (benar): " + v[0] if neg else "LOLOS (SALAH: gerbang tidak menangkap)"}')
            if not neg:
                gagal.append('uji negatif tidak tertangkap — gerbang rusak')
        # uji negatif mode (v6.5): balik mode in<->out pada RAIL_STATE contoh -> harus melanggar (6)
        if contoh65 is None:
            print('  tidak ada RAIL_STATE v6.5 untuk uji negatif mode')
            gagal.append('uji negatif mode tidak bisa jalan — builder bukan v6.5')
        else:
            st, fi = contoh65
            palsu = dict(st, mode='out' if st['mode'] == 'in' else 'in')
            v = [x for x in nilai_v65(palsu, fi / mesin.FPS, A, mesin.B.PROLOG_END) if x.startswith('(6)')]
            neg_mode = bool(v)
            print(f'  f{fi}: mode dibalik {st["mode"]} -> {palsu["mode"]} -> '
                  f'{"GAGAL (benar): " + v[0] if neg_mode else "LOLOS (SALAH: gerbang tidak menangkap)"}')
            if not neg_mode:
                gagal.append('uji negatif mode tidak tertangkap — gerbang rusak')
        # uji negatif penanda (N1 = A): teks penanda diganti label fase lain -> harus melanggar (4)
        if contoh_kb is None:
            print('  tidak ada frame dengan penanda kilas balik di rentang ini — uji negatif penanda dilewati')
        else:
            stats, fi = contoh_kb
            p0 = dict(stats['penanda_kb'][0])
            p0['teks'] = next(x for x in ('PRE FALL', 'THE FALL', 'POST FALL') if x != p0['teks'])
            v = R.nilai_penanda(dict(stats, penanda_kb=[p0]))
            neg_kb = bool(v)
            print(f'  f{fi}: penanda "{p0["tanggal"]}" diganti "{p0["teks"]}" -> '
                  f'{"GAGAL (benar): " + v[0] if neg_kb else "LOLOS (SALAH: gerbang tidak menangkap)"}')
            if not neg_kb:
                gagal.append('uji negatif penanda tidak tertangkap — gerbang rusak')
    print()
    print(f'diperiksa: {len(diperiksa)} frame sampel, {len(shots)} shot ({shots[0]["id"]}-{shots[-1]["id"]})')
    print(f'CEK_REL: {"GAGAL" if gagal else "LOLOS"} — {len(gagal)} pelanggaran; berlaku hanya untuk builder '
          f'{mesin.nama_builder} sha256={mesin.sha_builder[:12]}…, plan sha256={mesin.sha_plan[:12]}…, '
          f'rentang {shots[0]["id"]}-{shots[-1]["id"]}')
    CL.tulis_hasil(args.hasil, CL.ringkasan('cek_rel', mesin, shots, gagal, diperiksa, dict(uji_negatif=neg)))
    return 1 if gagal else 0


if __name__ == '__main__':
    sys.exit(main())
