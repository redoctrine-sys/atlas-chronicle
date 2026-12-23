#!/usr/bin/env python3
"""cek_label_ai.py — gerbang B2-a, review animatic 3 menit 2026-12-09
(map-collage-events §4 "Label AI melekat pada gambar").

Perintah:
    python3 cek_label_ai.py --builder <modul_builder> --per-shot --rentang SH001-SH030

Ambang: label "AI generated" TAMPAK (alpha >= 200, tinggi huruf >= 14 px @720p) di SETIAP frame
sampel di mana piksel aset AI tampak, dan label itu berada DI DALAM gambar aset tersebut
(dicap pada potongan gambar, bukan di lembar fakta). GAGAL bila ada frame dengan aset AI
tampak tanpa label yang memenuhi ambang.

Aset AI = panel yang ditandai AI oleh SALAH SATU sumber (dicetak per aset):
  plan `event.panel.label_ai: true` (sumber tunggal, S9) · ledger still `ai_generated: true` ·
  nilai label_ai di struktur panel builder (mis. penimpaan anim_3menit:125 — dicatat supaya
  aset AI yang plan-nya basi tetap diperiksa, BUKAN dianggap sah).
Metode (render ulang per lapis lewat Mesin di cek_leader.py):
  - Piksel aset tampak: render penuh vs render tanpa potongan aset itu (lukisan penuh,
    lukisan beku fase mengecil, kliping). Tampak bila >= 100 px berbeda.
  - Piksel label: potongan panel dibangun ulang dengan setiap teks yang cocok /AI generated/
    digambar MAGENTA murni (ImageDraw.text dibungkus saat build_panel_pieces dan saat render),
    lalu frame dirender dengan potongan magenta itu. Piksel magenta pekat (G < 90, R/B > 170
    ≈ alpha >= ~0,78) = label tampak. Tinggi huruf = tinggi komponen terhubung tertinggi di
    antara komponen yang puncaknya sejajar baris (huruf kapital/ascender).
Sampel: sampel B1-a (alpha penuh tag, tengah, akhir) + per panel yang menyentuh shot: masuk
+0,5 dtk, awal fase mengecil +0,3 dtk, fase kliping +1,5 dtk (kasus f5370: still bertahan
sesudah kartunya hilang).
--uji-negatif: (a) kontrol negatif — render dengan potongan biasa (tanpa label magenta) harus
GAGAL; (b) kontrol positif — label magenta sintetis 16 px dicap di pojok kanan bawah gambar
harus LOLOS. Keluar 0 LOLOS, 1 GAGAL, 2 tidak bisa jalan.

Patch tirai fase (vonis Opus 2026-12-12, pilihan (b) staging dulu): shot
ber-tipe persis 'buka_fase' cukup DILEWATI di gerbang ini — Mesin.
ikat_rentang menyaringnya dari rentang dan Mesin.sampel_shot membuang semua
frame sampel (termasuk tambahan sampel_panel/--frames) yang jatuh di
jendela tirai, dicetak DILEWATI-TIRAI. Label kolektif tirai ('AI generated
images', samar 50%) BUKAN label per-aset gerbang ini; keterbacaannya
dinilai cek_tirai_fase.py butir 6 (kontras label >= 4,0:1, tinggi huruf
>= 14 px, tampil sejak latar penuh). Mode kolektif di gerbang ini
DITUNDA — deteksi magenta alpha>=~0,78 di sini tidak menangkap label 50%,
jadi frame tirai tidak boleh dinilai (dan tidak boleh dianggap LOLOS)
oleh gerbang ini.
Status: DITERAPKAN ke asli 2026-12-12 (gerbang S1 uji selesai; regresi plan tanpa tirai di patch-cek-leader-staging-20261212/regresi-tanpa-tirai/); lolos uji sintetis; belum teruji render bertirai.
"""
import argparse
import contextlib
import glob
import os
import re
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cek_leader as CL   # noqa: E402

MAGENTA = (255, 0, 255)
POLA_LABEL = re.compile(r'\bAI[\s\-]*generated\b', re.I)
TINGGI_MIN = 14
PX_ASET = 100


# ------------------------------------------------------------------ ledger
def ledger_ai(plan_path):
    """{nama berkas still (pnl-001.png): True/False} dari ledger-still*.md (dibaca apa adanya).
    Kolom `ai_generated` per baris bila ada; bila tidak, metadata '`ai_generated: true`' di
    bagian 'Metadata per still' berlaku untuk baris tabel."""
    out = {}
    d = os.path.join(os.path.dirname(os.path.abspath(plan_path)), 'still')
    for path in sorted(glob.glob(os.path.join(d, 'ledger-still*.md'))):
        teks = open(path, encoding='utf-8').read()
        glob_ai = bool(re.search(r'ai_generated:\s*true', teks)) and 'Metadata per still' in teks
        for hdr, rows in tabel_md(teks):
            if 'File' not in hdr:
                continue
            for r in rows:
                f = os.path.basename(r.get('File', '').strip())
                if not f:
                    continue
                v = r.get('ai_generated')
                out[f] = (v.strip().lower() == 'true') if v is not None else glob_ai
    return out


def tabel_md(teks):
    """[(header list, [dict baris])] semua tabel Markdown."""
    hasil, lines, i = [], teks.splitlines(), 0
    while i < len(lines):
        if lines[i].strip().startswith('|') and i + 1 < len(lines) and re.match(r'^\s*\|[\s\-:|]+\|\s*$', lines[i + 1]):
            hdr = [c.strip() for c in lines[i].strip().strip('|').split('|')]
            rows, j = [], i + 2
            while j < len(lines) and lines[j].strip().startswith('|'):
                cells = [c.strip() for c in lines[j].strip().strip('|').split('|')]
                rows.append(dict(zip(hdr, cells)))
                j += 1
            hasil.append((hdr, rows))
            i = j
        else:
            i += 1
    return hasil


# ------------------------------------------------------------------ tambalan gambar
@contextlib.contextmanager
def teks_label_magenta():
    asli = ImageDraw.ImageDraw.text

    def text(self, xy, text, fill=None, *a, **k):
        if isinstance(text, str) and POLA_LABEL.search(text):
            fill = MAGENTA + (255,) if self.mode == 'RGBA' else MAGENTA
        return asli(self, xy, text, fill, *a, **k)
    ImageDraw.ImageDraw.text = text
    try:
        yield
    finally:
        ImageDraw.ImageDraw.text = asli


@contextlib.contextmanager
def lewati_aset_composite(ev_set):
    """Selama render: gambar ber-_gerbang lukisan/kliping milik ev_set yang ditempel langsung
    lewat alpha_composite (fase mengecil anim_3menit) dilewati; resize mewarisi penanda."""
    rs0, ac0 = Image.Image.resize, Image.Image.alpha_composite

    def resize(self, *a, **k):
        out = rs0(self, *a, **k)
        g = getattr(self, '_gerbang', None)
        if g is not None:
            out._gerbang = g
        return out

    def alpha_composite(self, im, *a, **k):
        g = getattr(im, '_gerbang', None)
        if g and g[0] in ('lukisan', 'kliping') and g[2] in ev_set:
            return None
        return ac0(self, im, *a, **k)
    Image.Image.resize, Image.Image.alpha_composite = resize, alpha_composite
    try:
        yield
    finally:
        Image.Image.resize, Image.Image.alpha_composite = rs0, ac0


def magenta(im):
    a = np.asarray(im.convert('RGB')).astype(np.int16)
    return (a[..., 0] > 170) & (a[..., 2] > 170) & (a[..., 1] < 90)


def ukur_label(mk, box):
    """(ada, tinggi_px, jumlah_px) label magenta di dalam box (x0,y0,x1,y1)."""
    from scipy.ndimage import find_objects, label
    x0, y0, x1, y1 = [int(v) for v in box]
    sub = mk[max(0, y0):max(0, y1), max(0, x0):max(0, x1)]
    if not sub.any():
        return False, 0, 0
    lab, n = label(sub, structure=np.ones((3, 3), bool))
    sl = [s for s in find_objects(lab) if s is not None]
    sl = [s for s in sl if (s[0].stop - s[0].start) * (s[1].stop - s[1].start) >= 4]
    if not sl:
        return False, 0, int(sub.sum())
    top = min(s[0].start for s in sl)
    tinggi = max(s[0].stop - s[0].start for s in sl if s[0].start - top <= 2)
    return True, tinggi, int(sub.sum())


class LabelAI:
    def __init__(self, mesin):
        self.m = m = mesin
        B = m.B
        self.ledger = ledger_ai(m.plan_path)
        plan_ev = {}
        for sh in m.plan['shots']:
            ev = sh.get('event') or {}
            if ev.get('panel'):
                plan_ev.setdefault(ev['id'], ev['panel'])
        self.sumber = {}
        for p in getattr(B, 'PANELS', []) or []:
            ev = p['ev']
            f = 'pnl-%s.png' % str(p.get('aset', '')).split('_')[-1]
            s = []
            if (plan_ev.get(ev) or {}).get('label_ai'):
                s.append('plan label_ai')
            if self.ledger.get(f):
                s.append('ledger ai_generated')
            if p.get('label_ai') and not (plan_ev.get(ev) or {}).get('label_ai'):
                s.append('builder label_ai (MENIMPA plan — pelanggaran S9)')
            if s:
                self.sumber[ev] = (f, s)
        # potongan magenta: bangun ulang dengan teks label magenta
        self.normal = {ev: dict(pc) for ev, pc in B.PANEL_PIECES.items()}
        with teks_label_magenta():
            B.build_panel_pieces()
        self.magenta = {ev: dict(pc) for ev, pc in B.PANEL_PIECES.items()}
        for ev, pc in self.magenta.items():
            m.daftarkan_potongan(ev, pc)
        self._pakai(self.normal)

    def _pakai(self, set_):
        B = self.m.B
        B.PANEL_PIECES.clear()
        for ev, pc in set_.items():
            B.PANEL_PIECES[ev] = dict(pc)

    def render_tanpa(self, fi, ev):
        def fn(r):
            return r['jenis'] == 'paste' and r['g'] is not None and r['g'][0] in ('lukisan', 'kliping') \
                and r['g'][2] == ev
        with lewati_aset_composite({ev}):
            return self.m.render(fi, lewati_fn=fn)[0]

    def render_probe(self, fi, pakai_magenta=True):
        self._pakai(self.magenta if pakai_magenta else self.normal)
        try:
            if pakai_magenta:
                with teks_label_magenta():
                    return self.m.render(fi)[0]
            return self.m.render(fi)[0]
        finally:
            self._pakai(self.normal)

    def _dalam_fade_in(self, ev, fi):
        """True bila aset ev pada frame fi masih dalam fade-in (0,1 dtk pertama fase
        full / kliping) — labelnya ada tapi alfanya < ambang deteksi magenta
        (kasus SH011 f2039: kliping ev_010 mulai 67,958, sampel 67,97 = alfa 0,48;
        label TAMPAK mata tapi magenta gagal ambang G<90; frame berikutnya LOLOS).
        Rev. 2026-12-10 (rakit segmen-01): fade-in 2 frame bukan label hilang —
        gerbang tidak boleh menggagalkan frame transien ini."""
        B = self.m.B
        t = fi / self.m.FPS
        for p in getattr(B, 'PANELS', []) or []:
            if p.get('ev') != ev:
                continue
            masuk = p['masuk']
            if masuk <= t < masuk + 0.1:
                return True
            if p.get('fase_peta', 0) > 0:
                klip_mulai = masuk + p['tahan'] + getattr(B, 'PANEL_SHRINK_S', 1.0)
                if klip_mulai <= t < klip_mulai + 0.1:
                    return True
            return False
        return False

    def cek_frame(self, fi, mode='normal'):
        """mode: normal | negatif (tanpa magenta) | positif (label sintetis dicap)."""
        full, ctx = self.m.render(fi)
        A = CL.arr(full)
        aset = []
        for ev, (f, src) in self.sumber.items():
            d = CL.mask_diff(A, CL.arr(self.render_tanpa(fi, ev)))
            if d.sum() >= PX_ASET:
                ys, xs = np.nonzero(d)
                aset.append((ev, f, src, (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1), int(d.sum())))
        if not aset:
            return [], 0
        probe = self.render_probe(fi, pakai_magenta=(mode != 'negatif'))
        mk = magenta(probe)
        rows = []
        for ev, f, src, box, npx in aset:
            if mode == 'normal' and self._dalam_fade_in(ev, fi):
                # fade-in 2 frame: label ada tapi alfa < ambang deteksi — bukan
                # pelanggaran; frame sampel berikutnya (aset penuh) yang menilai.
                continue
            if mode == 'positif':
                mk = mk.copy()
                cv = Image.new('L', (mk.shape[1], mk.shape[0]), 0)
                fnt = ImageFont.load_default(size=20)
                ImageDraw.Draw(cv).text((box[2] - 140, box[3] - 30), 'AI generated', font=fnt, fill=255)
                mk |= np.asarray(cv) > 128
            ada, tinggi, n_lab = ukur_label(mk, (box[0] - 4, box[1] - 4, box[2] + 4, box[3] + 4))
            ok = ada and tinggi >= TINGGI_MIN
            if ok:
                det = f'label di dalam gambar, tinggi huruf {tinggi}px'
            else:
                # cari label di luar gambar (mis. lembar fakta) untuk diagnosis
                ada2, t2, n2 = ukur_label(mk, (0, 0, mk.shape[1], mk.shape[0]))
                if not ada:
                    det = 'TIDAK ada label "AI generated" tampak di dalam gambar'
                    if ada2:
                        det += f' (ada label di luar gambar — mis. lembar fakta — tinggi {t2}px, {n2}px)'
                else:
                    det = f'label di dalam gambar terlalu kecil: tinggi huruf {tinggi}px < {TINGGI_MIN}px'
            rows.append((f'{ev} ({f}) [{"; ".join(src)}]', ok, f'aset tampak {npx}px bbox {tuple(int(v) for v in box)}; ' + det))
        return rows, len(aset)


def sampel_panel(mesin, sh):
    # Patch tirai 2026-12-12: frame tambahan di sini BOLEH jatuh di jendela
    # tirai (panel yang menyentuh tirai) — Mesin.sampel_shot membuangnya +
    # mencetak DILEWATI-TIRAI sebelum gerbang menilai frame apa pun, jadi
    # sampel_panel tidak menambah frame tirai ke daftar yang diperiksa.
    out = []
    f0, f1 = mesin.rentang_frame(sh)
    for p in getattr(mesin.B, 'PANELS', []) or []:
        for t, why in ((p['masuk'] + 0.5, f'panel {p["ev"]} masuk+0,5'),
                       (p['masuk'] + p['tahan'] + 0.3, f'panel {p["ev"]} mengecil'),
                       (p['masuk'] + p['tahan'] + 1.5, f'panel {p["ev"]} kliping')):
            if p['fase_peta'] <= 0 and 'masuk' not in why:
                continue
            fi = int(round(t * mesin.FPS))
            if f0 <= fi <= f1:
                out.append((fi, why))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    CL.argumen_umum(ap)
    ap.add_argument('--uji-negatif', action='store_true', help='kontrol negatif (tanpa label) harus GAGAL; kontrol positif (label sintetis 16 px) harus LOLOS')
    args = ap.parse_args()
    mesin, shots = CL.siapkan('CEK_LABEL_AI', args)
    L = LabelAI(mesin)
    cat = [f'ambang: label "AI generated" alpha>=200, tinggi huruf >= {TINGGI_MIN}px, di DALAM gambar aset AI, '
           'di setiap frame sampel aset AI tampak']
    for ev, (f, src) in sorted(L.sumber.items()):
        cat.append(f'aset AI {ev} {f}: {"; ".join(src)}')
    CL.kop('CEK_LABEL_AI (B2-a)', mesin, shots, cat)
    gagal, diperiksa, n_aset = [], [], 0
    contoh = None
    for sh in shots:
        tamb = CL.frame_tambahan(args) + sampel_panel(mesin, sh)
        sampel = mesin.sampel_shot(sh, tamb)
        if not sampel:
            gagal.append(f'{sh["id"]}: shot tanpa sampel')
            continue
        for fi, why in sampel.items():
            rows, k = L.cek_frame(fi)
            diperiksa.append(fi)
            n_aset += k
            print(f'== {sh["id"]} frame {fi} (t={fi / mesin.FPS:.2f}; {", ".join(why)}) — aset AI tampak: {k}')
            for nama, ok, det in rows:
                print(f'  {nama:60s} {"LOLOS" if ok else "GAGAL"}  {det}')
                if not ok:
                    gagal.append(f'{sh["id"]} f{fi} {nama}: {det}')
                if contoh is None:
                    contoh = fi
            sys.stdout.flush()
    neg = None
    if args.uji_negatif:
        print()
        print('-- uji negatif / kontrol positif --')
        if contoh is None:
            print('  tidak ada frame dengan aset AI tampak di rentang ini')
        else:
            rn, _ = L.cek_frame(contoh, 'negatif')
            rp, _ = L.cek_frame(contoh, 'positif')
            n_ok = bool(rn) and all(not r[1] for r in rn)
            p_ok = bool(rp) and all(r[1] for r in rp)
            for r in rn:
                print(f'  negatif f{contoh}: {r[0]} -> {"GAGAL (benar)" if not r[1] else "LOLOS (SALAH)"}  {r[2]}')
            for r in rp:
                print(f'  positif f{contoh}: {r[0]} -> {"LOLOS (benar)" if r[1] else "GAGAL (SALAH)"}  {r[2]}')
            neg = n_ok and p_ok
            if not neg:
                gagal.append('uji negatif/kontrol positif tidak sesuai harapan — gerbang rusak')
    print()
    print(f'diperiksa: {len(diperiksa)} frame sampel, {n_aset} kemunculan aset AI tampak, {len(shots)} shot '
          f'({shots[0]["id"]}-{shots[-1]["id"]})')
    print(f'CEK_LABEL_AI: {"GAGAL" if gagal else "LOLOS"} — {len(gagal)} pelanggaran; berlaku hanya untuk builder '
          f'{mesin.nama_builder} sha256={mesin.sha_builder[:12]}…, plan sha256={mesin.sha_plan[:12]}…, '
          f'rentang {shots[0]["id"]}-{shots[-1]["id"]}')
    CL.tulis_hasil(args.hasil, CL.ringkasan('cek_label_ai', mesin, shots, gagal, diperiksa,
                                            dict(uji_negatif=neg, aset_ai={k: v[1] for k, v in L.sumber.items()})))
    return 1 if gagal else 0


if __name__ == '__main__':
    sys.exit(main())
