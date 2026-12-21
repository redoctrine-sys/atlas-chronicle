#!/usr/bin/env python3
"""cek_terpotong.py — gerbang S1-b (+ butir garis S2), review animatic 3 menit 2026-12-09
(map-collage-events §7 "Tidak ada teks terpotong"; §2 butir 3 "garis di bawah panel").

Perintah:
    python3 cek_terpotong.py --builder <modul_builder> --per-shot --rentang SH001-SH030

Metode render-ulang-per-lapis (kelas Mesin di cek_leader.py), di setiap frame sampel
(sampel sama dengan B1-a: frame pertama tiap tag alpha penuh, tengah shot, akhir shot):

  A. GLIF. Untuk tiap elemen teks yang tampak (alpha >= 200/255):
       - tag (tag keluarga, tag lokasi, tag tanggal, tag irisan) yang ditempel paste_env,
       - label dinamis L16 (draw_dyn_label),
       - label base terbakar (lapisan label; tiap label = satu komponen tersambung alpha
         lapisan peta-dunia-1204-label-v4.png),
     jejaknya BILA DIGAMBAR SENDIRIAN (geometri tempel persis builder, tidak dipotong apa pun)
     dibandingkan dengan jejaknya di frame: elemen digambar ulang dengan warna magenta
     (alpha asli dipertahankan) dan semua lapisan lain tetap; piksel jejak-sendirian yang
     tidak tampak magenta = tertutup. Kategori potong: di luar frame, safe-area 16 px
     (tepi kiri/atas area peta), rel (x >= RAIL_X; v6.5: 1120, v6.4: 1056), band subtitle (y >= 623), tertutup
     lapisan lain (kartu, panel, kliping, tag lain, rel, dst.).
     Ambang: 0 glif terpotong (toleransi anti-alias: <= 3 px jejak tererosi 1 px).
  B. GARIS. Piksel garis TAMPAK (leader tag, garis titik panel -> lokasi, tangkai pin) =
     selisih render penuh vs render tanpa garis. Kotak terlarang = jejak alpha >= 200 lukisan,
     lembar fakta (termasuk label "AI generated" di dalamnya), tag tanggal panel, kliping,
     kartu kiri atas. Ambang: 0 piksel garis di dalam kotak terlarang. Pengecualian: garis
     titik panel -> lokasi (leader yang gambarnya lembar fakta/kliping) boleh berawal di tepi
     panel (pita 3 px dari batas kotak).

Label/tag yang tertutup UTUH (>= 97 % jejak di balik lapisan lain, tanpa kategori potong lain)
dilaporkan "tersembunyi utuh" dan tidak menggagalkan — tidak ada glif terpotong yang tampak.
Label/tag yang TIDAK digambar sama sekali (mis. label L16 berstatus TERTUNDA-RINTANGAN,
keputusan Skipper 2026-12-09 20:49) tidak diperiksa di sini — tersembunyi utuh bukan terpotong;
statusnya digerbang cek_label_polity.
Keterbatasan: fase "mengecil" panel anim_3menit (lukisan ditempel langsung lewat
alpha_composite, ±1 dtk) tidak masuk kotak terlarang garis.
GAGAL bila >= 1 pelanggaran. Keluar 0 LOLOS, 1 GAGAL, 2 tidak bisa jalan.
--uji-negatif: menyuntik garis tinta melintang di dalam lembar fakta + menggeser satu tag
setengah keluar tepi kiri pada frame sampel pertama yang punya panel, dan memastikan
keduanya tertangkap GAGAL.
"""
import argparse
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cek_leader as CL   # noqa: E402

MAGENTA = (255, 0, 255)
TOL_GLIF = 3
SAFE = 16
PITA_PANEL = 3


def magenta_tampak(im):
    a = np.asarray(im.convert('RGB')).astype(np.int16)
    return (a[..., 0] > 170) & (a[..., 2] > 170) & (a[..., 1] < 90)


def kategori(xs, ys, vis, W, H, map_w, map_h, kecuali_tutup=None):
    """Hitung piksel jejak-sendirian per kategori potong."""
    out = {'_total': int(xs.size)}
    luar = (xs < 0) | (xs >= W) | (ys < 0) | (ys >= H)
    out['luar frame'] = int(luar.sum())
    dalam = ~luar
    rel = dalam & (xs >= map_w) & (ys < map_h)
    band = dalam & (ys >= map_h)
    safe = dalam & ~rel & ~band & ((xs < SAFE) | (ys < SAFE))
    out['rel'] = int(rel.sum())
    out['band subtitle'] = int(band.sum())
    out['safe-area 16px'] = int(safe.sum())
    sisa = dalam & ~rel & ~band
    if vis is not None:
        xi, yi = xs[sisa], ys[sisa]
        tutup = ~vis[yi, xi]
        if kecuali_tutup is not None:
            tutup &= ~kecuali_tutup[yi, xi]
        out['tertutup'] = int(tutup.sum())
    return out


def erosi(mk):
    from scipy.ndimage import binary_erosion
    return binary_erosion(mk, iterations=1)


class Terpotong:
    def __init__(self, mesin):
        self.m = mesin
        from collage import W, H, MAP_W, MAP_H
        self.W, self.H, self.MW, self.MH = W, H, MAP_W, MAP_H
        self._komp = None

    # ---------------- label base: komponen tersambung lapisan label (sekali)
    def komponen_label(self):
        if self._komp is None and callable(getattr(self.m.M, 'label_components', None)):
            # SATU sumber dengan builder (sembunyi utuh S1, 2026-12-10 butir 3): indeks komponen
            # sama dengan kunci B.LABEL_BASE_ALPHA.
            K = self.m.M.label_components()
            self._al = K['alpha']
            self._komp = list(K['boxes'])
        if self._komp is None:
            from scipy.ndimage import binary_dilation, find_objects, label
            L = self.m.M.LABEL_LAYER
            if L is None:
                self._komp = []
                return self._komp
            al = np.asarray(L.getchannel('A'))
            mk = al > 64
            dil = binary_dilation(mk, structure=np.ones((7, 21), bool))
            lab, n = label(dil)
            self._al = al
            self._komp = [(sl[1].start, sl[0].start, sl[1].stop, sl[0].stop) for sl in find_objects(lab) if sl]
        return self._komp

    def jejak_label_base(self, cam, box, lapis=None):
        """(xs, ys) jejak layar alpha>=128 label base dalam box (px base) — tidak dipotong.
        Rev. 2026-12-10 (rakit segmen-01): bila `lapis` (lapisan label hasil render
        builder sendiri, M.label_view — transform BICUBIC seluruh lapisan) tersedia,
        jejak diambil DARI LAPISAN ITU (piksel persis seperti dirender builder), bukan
        dari resize BILINEAR crop komponen. Resize crop menyimpang ~1 px di tepi glif
        dari transform builder (kasus: label base 'Khwarezmid Empire' 7 px di y=237 —
        piksel tepi bawah glif yang di render builder tidak ada, di trace crop ada;
        warna piksel = warna peta, bukan tertutup lapisan lain). Tanpa lapis, jatuh
        ke metode crop-resize lama."""
        if lapis is not None:
            x0, y0, x1, y1 = box
            sx0, sy0 = cam.to_screen(x0, y0)
            sx1, sy1 = cam.to_screen(x1, y1)
            ax0, ay0 = max(0, int(round(sx0))), max(0, int(round(sy0)))
            ax1, ay1 = min(lapis.width, int(round(sx1))), min(lapis.height, int(round(sy1)))
            if ax1 <= ax0 or ay1 <= ay0:
                return np.array([], dtype=int), np.array([], dtype=int)
            al = np.asarray(lapis.crop((ax0, ay0, ax1, ay1)).getchannel('A'))
            ys, xs = np.nonzero(erosi(al >= 160))   # erosi 1 px: tepi anti-alias bukan glif
            return xs + ax0, ys + ay0
        x0, y0, x1, y1 = box
        crop = self._al[y0:y1, x0:x1]
        sx0, sy0 = cam.to_screen(x0, y0)
        w, h = max(1, int(round((x1 - x0) * cam.s))), max(1, int(round((y1 - y0) * cam.s)))
        im = Image.fromarray(crop).resize((w, h), Image.BILINEAR)
        ys, xs = np.nonzero(erosi(np.asarray(im) >= 160))   # erosi 1 px: tepi anti-alias bukan glif
        return xs + int(round(sx0)), ys + int(round(sy0))

    # ---------------- label dinamis: gambar sendirian di kanvas lebar
    def jejak_dyn(self, r):
        P = 600
        cam = r['cam']

        class Cam:
            s = cam.s

            @staticmethod
            def to_screen(x, y):
                a, b = cam.to_screen(x, y)
                return a + P, b + P
        spec = dict(r['spec'])
        spec['leader_line'] = False
        cv = Image.new('RGBA', (self.W + 2 * P, self.H + 2 * P), (0, 0, 0, 0))
        self.m.AK.draw_dyn_label._gerbang_asli(cv, Cam, spec, r['a'])
        ys, xs = np.nonzero(np.asarray(cv.getchannel('A')) >= 128)
        return xs - P, ys - P

    # ---------------- satu frame
    def cek_frame(self, fi, negatif=False):
        m = self.m
        full, ctx = m.render(fi)
        rows = []
        palsu_garis = palsu_tag = None
        if negatif:
            palsu_garis, palsu_tag = self._siapkan_negatif(ctx)
        # ---- A. glif
        elemen = []
        for r in ctx.rek:
            if r['jenis'] == 'paste' and r['g'] and r['g'][0] in ('tag', 'tag_panel') and r['a'] >= CL.ALPHA_TAMPAK:
                elemen.append(('tag', r))
            elif r['jenis'] == 'dyn' and r['a'] >= CL.ALPHA_TAMPAK and r['spec']:
                elemen.append(('dyn', r))
            elif r['jenis'] == 'lapis_label' and r.get('lapis') is not None:
                elemen.append(('base', r))
        for jenis, r in elemen:
            if jenis == 'tag':
                rr = dict(r)
                if palsu_tag is not None and r['idx'] == palsu_tag['idx']:
                    rr['x'] = palsu_tag['x']
                x0, y0, mk = CL.Mesin.geom_paste(rr)
                mk = erosi(mk)
                ys, xs = np.nonzero(mk)
                xs, ys = xs + x0, ys + y0
                if palsu_tag is not None and r['idx'] == palsu_tag['idx']:
                    vis = magenta_tampak(self._render_tag_geser(fi, r, rr))
                else:
                    vis = magenta_tampak(m.render(fi, warna={r['idx']: MAGENTA})[0])
                k = kategori(xs, ys, vis, self.W, self.H, self.MW, self.MH)
                nama = r['g'][1]
                if palsu_tag is not None and r['idx'] == palsu_tag['idx']:
                    nama += ' [UJI NEGATIF: digeser keluar]'
                rows.append(self._baris(nama, k))
            elif jenis == 'dyn':
                xs, ys = self.jejak_dyn(r)
                if xs.size == 0:
                    continue
                vis = magenta_tampak(m.render(fi, warna={r['idx']: MAGENTA})[0])
                mk_e = np.zeros((self.H + 1200, self.W + 1200), bool)
                mk_e[ys + 600, xs + 600] = True
                ys, xs = np.nonzero(erosi(mk_e))
                k = kategori(xs - 600, ys - 600, vis, self.W, self.H, self.MW, self.MH)
                rows.append(self._baris(f'label dinamis "{r["spec"]["label"]}"', k))
            else:
                cam = r['cam']
                vis = None
                # alpha sembunyi-utuh per komponen yang DIPAKAI builder di frame ini (S1, butir 3):
                # komponen yang digambar < 200/255 tidak diperiksa — sama dengan label dinamis/tag.
                alpha_b = dict(getattr(m.B, 'LABEL_BASE_ALPHA', {}) or {})
                for ki, box in enumerate(self.komponen_label()):
                    if alpha_b.get(ki, 1.0) < CL.ALPHA_TAMPAK:
                        continue
                    sx0, sy0 = cam.to_screen(box[0], box[1])
                    sx1, sy1 = cam.to_screen(box[2], box[3])
                    if sx1 <= 0 or sy1 <= 0 or sx0 >= self.MW or sy0 >= self.MH:
                        continue          # seluruhnya di luar area peta: tidak tampak, bukan terpotong
                    xs, ys = self.jejak_label_base(cam, box, lapis=r.get('lapis'))
                    if xs.size == 0:
                        continue
                    # rev. 2026-12-10 (butir 3): kotak komponen TERDILATASI (7x21) bisa menyentuh area
                    # peta padahal semua piksel glif di luarnya (kasus uji 30 dtk f647: label di bawah rel,
                    # rel=940/940 px). Tidak ada glif tampak = tidak tampak, bukan terpotong.
                    if not ((xs >= 0) & (ys >= 0) & (xs < self.MW) & (ys < self.MH)).any():
                        continue
                    if vis is None:
                        vis = magenta_tampak(m.render(fi, warna={r['idx']: MAGENTA})[0])
                    # piksel label di luar area peta (dipotong Camera.render) = terpotong tepi peta
                    luar_peta = (xs < 0) | (ys < 0) | (xs >= self.MW) | (ys >= self.MH)
                    k = kategori(xs, ys, vis, self.W, self.H, self.MW, self.MH)
                    k['luar area peta'] = int((luar_peta & (xs >= 0) & (ys >= 0) & (xs < self.W) & (ys < self.H)).sum())
                    nama = f'label base @({(sx0 + sx1) / 2:.0f},{(sy0 + sy1) / 2:.0f}) {sx1 - sx0:.0f}px'
                    rows.append(self._baris(nama, k))
        # ---- B. garis
        idx_garis = [x['idx'] for x in ctx.rek if x['jenis'] in ('leader', 'stem')]
        idx_panel_leader = [x['idx'] for x in ctx.rek if x['jenis'] == 'leader' and x['g']
                            and x['g'][0] in ('panel', 'kliping')]
        terlarang = np.zeros((self.H, self.W), bool)
        nama_kotak = []
        for x in ctx.rek:
            if x['jenis'] == 'paste' and x['g'] and x['g'][0] in ('lukisan', 'panel', 'kliping', 'kartu', 'tag_panel') \
                    and x['a'] > 0:
                x0, y0, mk = CL.Mesin.geom_paste(x)
                h, w = mk.shape
                a0, b0 = max(0, x0), max(0, y0)
                a1, b1 = min(self.W, x0 + w), min(self.H, y0 + h)
                if a1 > a0 and b1 > b0:
                    terlarang[b0:b1, a0:a1] |= mk[b0 - y0:b1 - y0, a0 - x0:a1 - x0]
                    nama_kotak.append(x['g'][1])
        if terlarang.any():
            base_full = CL.arr(full)
            if palsu_garis is not None:
                full2 = full.copy()
                ImageDraw.Draw(full2).line(palsu_garis, fill=(36, 30, 26), width=2)
                base_full = CL.arr(full2)
            garis_lain = CL.mask_diff(base_full, CL.arr(m.render(
                fi, lewati=set(idx_garis) - set(idx_panel_leader))[0]))
            if palsu_garis is not None:
                garis_lain |= CL.mask_diff(base_full, CL.arr(full))
            garis_panel = np.zeros_like(garis_lain)
            if idx_panel_leader:
                garis_panel = CL.mask_diff(CL.arr(full), CL.arr(m.render(fi, lewati=set(idx_panel_leader))[0]))
            from scipy.ndimage import binary_erosion
            inti = binary_erosion(terlarang, iterations=PITA_PANEL)
            n_lain = int((garis_lain & terlarang).sum())
            n_panel = int((garis_panel & inti).sum())
            ok = n_lain == 0 and n_panel == 0
            rows.append((f'garis di kotak terlarang ({len(nama_kotak)} kotak)', ok,
                         f'garis leader/tangkai={n_lain}px; garis titik panel->lokasi di luar pita tepi {PITA_PANEL}px={n_panel}px'
                         + ('' if ok else ' — GARIS DI ATAS PANEL/KARTU')))
        return rows, ctx

    @staticmethod
    def _baris(nama, k):
        total = k.pop('_total', 0)
        bad = {a: b for a, b in k.items() if b > 0}
        # tersembunyi UTUH di balik lapisan lain (mis. label base di bawah panel penuh) = tidak ada
        # glif terpotong yang tampak; hanya penutupan SEBAGIAN yang memotong glif (rev. 2026-12-09)
        if total and set(bad) == {'tertutup'} and bad['tertutup'] >= 0.97 * total:
            return (nama, True, f'tersembunyi utuh ({bad["tertutup"]}/{total}px tertutup) — bukan terpotong')
        ok = sum(bad.values()) <= TOL_GLIF
        det = ', '.join(f'{a}={b}px' for a, b in bad.items()) or 'utuh'
        if total:
            det += f' (dari {total}px jejak)'
        return (nama, ok, det + ('' if ok else ' — TERPOTONG'))

    # ---------------- uji negatif
    def _siapkan_negatif(self, ctx):
        fact = next((x for x in ctx.rek if x['jenis'] == 'paste' and x['g'] and x['g'][0] == 'panel'), None)
        tagr = next((x for x in ctx.rek if x['jenis'] == 'paste' and x['g'] and x['g'][0] == 'tag'
                     and x['a'] >= CL.ALPHA_TAMPAK), None)
        garis = None
        if fact is not None:
            x, y = fact['x'], fact['y']
            garis = [(x + 30, y + 60), (x + 200, y + 220)]
        tag = None
        if tagr is not None:
            tag = dict(idx=tagr['idx'], x=-tagr['img'].width / 2)
        return garis, tag

    def _render_tag_geser(self, fi, r, rr):
        """Render dengan tag r ditempel ulang (magenta) di posisi rr — untuk uji negatif."""
        m = self.m
        im, _ = m.render(fi, lewati={r['idx']})
        c = im.convert('RGBA')
        m.AK.paste_env._gerbang_asli(c, CL.warnai(r['img'], MAGENTA), rr['x'], rr['y'], rr['s'], rr['a'])
        return c


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    CL.argumen_umum(ap)
    ap.add_argument('--uji-negatif', action='store_true',
                    help='suntik garis di atas lembar fakta + tag setengah keluar frame; keduanya harus GAGAL')
    args = ap.parse_args()
    mesin, shots = CL.siapkan('CEK_TERPOTONG', args)
    CL.kop('CEK_TERPOTONG (S1-b + garis S2)', mesin, shots,
           [f'ambang: 0 glif terpotong (toleransi anti-alias <= {TOL_GLIF} px), 0 piksel garis di kotak terlarang; '
            'label/tag yang tidak digambar (TERTUNDA-RINTANGAN) tidak diperiksa'])
    T = Terpotong(mesin)
    gagal, diperiksa, n = [], [], 0
    for sh in shots:
        sampel = mesin.sampel_shot(sh, CL.frame_tambahan(args))
        if not sampel:
            gagal.append(f'{sh["id"]}: shot tanpa sampel')
            continue
        for fi, why in sampel.items():
            rows, _ = T.cek_frame(fi)
            diperiksa.append(fi)
            bad = [r for r in rows if not r[1]]
            print(f'== {sh["id"]} frame {fi} (t={fi / mesin.FPS:.2f}; {", ".join(why)}) — {len(rows)} elemen, '
                  f'{len(bad)} gagal')
            for nama, ok, det in rows:
                n += 1
                if not ok or os.environ.get('MC_VERBOSE'):
                    print(f'  {nama:44s} {"LOLOS" if ok else "GAGAL"}  {det}')
                if not ok:
                    gagal.append(f'{sh["id"]} f{fi} {nama}: {det}')
            sys.stdout.flush()
    neg = None
    if args.uji_negatif:
        print()
        print('-- uji negatif --')
        for sh in shots:
            for fi in mesin.sampel_shot(sh):
                _, ctx = mesin.render(fi)
                if not any(x['jenis'] == 'paste' and x['g'] and x['g'][0] == 'panel' for x in ctx.rek):
                    continue
                # rev. 2026-12-10: frame uji wajib juga punya tag TAMPAK — tanpa itu uji "tag digeser"
                # tidak jalan dan gerbang salah melapor "rusak" (v6.5: frame panel pertama SH009 f1474 = 0 tag)
                if not any(x['jenis'] == 'paste' and x['g'] and x['g'][0] == 'tag'
                           and x['a'] >= CL.ALPHA_TAMPAK for x in ctx.rek):
                    continue
                rows, _ = T.cek_frame(fi, negatif=True)
                gr = [r for r in rows if r[0].startswith('garis')]
                tg = [r for r in rows if 'UJI NEGATIF' in r[0]]
                neg = bool(gr) and not gr[0][1] and bool(tg) and not tg[0][1]
                print(f'  {sh["id"]} f{fi}: garis palsu -> {gr[0][2] if gr else "-"}')
                print(f'  {sh["id"]} f{fi}: tag digeser keluar -> {tg[0][0] + ": " + tg[0][2] if tg else "-"}')
                print(f'  uji negatif: {"GAGAL (benar)" if neg else "TIDAK tertangkap (gerbang rusak)"}')
                break
            if neg is not None:
                break
        if neg is None:
            print('  tidak ada frame sampel dengan panel untuk uji negatif')
        elif not neg:
            gagal.append('uji negatif tidak tertangkap — gerbang rusak')
    print()
    print(f'diperiksa: {len(diperiksa)} frame sampel, {n} elemen (tag/label/garis), {len(shots)} shot '
          f'({shots[0]["id"]}-{shots[-1]["id"]})')
    print(f'CEK_TERPOTONG: {"GAGAL" if gagal else "LOLOS"} — {len(gagal)} pelanggaran; berlaku hanya untuk builder '
          f'{mesin.nama_builder} sha256={mesin.sha_builder[:12]}…, plan sha256={mesin.sha_plan[:12]}…, '
          f'rentang {shots[0]["id"]}-{shots[-1]["id"]}')
    CL.tulis_hasil(args.hasil, CL.ringkasan('cek_terpotong', mesin, shots, gagal, diperiksa, dict(uji_negatif=neg)))
    return 1 if gagal else 0


if __name__ == '__main__':
    sys.exit(main())
