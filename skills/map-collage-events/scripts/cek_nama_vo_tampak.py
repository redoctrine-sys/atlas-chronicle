#!/usr/bin/env python3
"""Gerbang nama VO tampak di frame (S3 v2, Opus review v1 butir 7).

cek_label_polity memeriksa plan/manifest, bukan frame: label
Khwarezmid Empire ada di plan tetapi tidak pernah tampil SH019-SH020.
Gerbang ini membaca mt.nama_wajib per shot (dari nama_wajib_baris data
event: nama yang disebut VO shot itu) dan mengukur keterlihatannya di
frame tenang shot itu lewat builder:
- jenis dinamis: interval label dinamis polity itu alpha S1 >=0,5 pada
  >=60 frame (2 dtk) di dalam shot, kotak di dalam area peta;
- jenis tag: tag lokasi itu ditempel alpha >=200/255 pada >=60 frame
  (sebelum_pudar: hanya frame sebelum mt.pudar mulai_s, dan hanya pudar
  yang field tag-nya cocok — pudar wash/border tanpa field tag, mis.
  Latin S8 SH017 / Byzantine S9 SH007, tidak memotong pengukuran tag).

Patch tag marker sekunder (2026-12-12, S5 Tiberias + S8 Western Xia):
nama wajib juga dihitung tampil bila TAG LOKASI rantai panel yang aktif
di shot itu teksnya sama dengan nama wajib (tag/nama/polity huruf besar)
— Western Xia SH002: label dinamis tertutup panel ev_068, tetapi tag
WESTERN XIA rantai ev_068 tampil sepanjang shot. Bila marker shot
bertuliskan nama wajib tetapi tag panel aktif teksnya LAIN (marker
sekunder, mis. Tiberias SH022 di dalam rantai panel ev_053 FUSTAT),
gerbang TIDAK percaya deklarasi plan: ia me-render frame sampel shot
itu dan menuntut ada tempelan tag alpha>=200/255 di dekat marker yang
BUKAN gambar tag panel mana pun (atau bertanda _gerbang berisi teks
tag wajib) — bukti builder benar-benar menggambar tag sekunder itu.
Tanpa bukti itu nama dihitung 0 frame dan diagnosisnya dicetak (tag
yang tampil teksnya apa, di marker mana); deklarasi marker saja tidak
pernah meloloskan nama yang tidak tergambar.
Uji negatif: nama wajib palsu (dinamis + tag) harus terukur 0 frame
lewat jalur ukur yang sama.
"""
import argparse, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cek_leader import Mesin, kop, ringkasan, tulis_hasil, parse_rentang

MIN_FRAME = 60
ALPHA_TAG = 200 / 255.0


def _norm(s):
    return str(s).strip().upper() if s else ''


def _target_tag(w):
    """Teks tag yang membuktikan nama wajib w tampil."""
    return {_norm(w.get(k)) for k in ('tag', 'nama', 'polity')} - {''}


def _batas_pudar(mesin, sh, w, f1):
    """Frame terakhir yang dihitung; sebelum_pudar hanya dipotong pudar
    yang field tag-nya cocok dengan nama wajib (pudar tanpa tag = pudar
    wash/border/label, tag lokasi tetap — bukan pemotong)."""
    batas = f1
    if w.get('sebelum_pudar'):
        target = _target_tag(w)
        for d in ((sh.get('mt') or {}).get('pudar') or []):
            if _norm(d.get('tag')) in target:
                batas = min(batas, int(d['mulai_s'] * mesin.FPS) - 1)
    return batas


def _frame_dinamis(mesin, sh, w, vis, f0, batas):
    B = mesin.B
    out = set()
    if w.get('jenis') != 'dinamis':
        return out
    for i, (pol, spec, t0, t1) in enumerate(B.DYN_INTERVALS):
        if pol != w.get('polity'):
            continue
        for fi in range(f0, batas + 1):
            t = fi / B.FPS
            if t0 <= t < t1 and vis['dyn'][i][fi] >= 0.5:
                cam, _s = B._cam_frame(t)
                r = B.AK.dyn_screen_rect(cam, spec, pad=0)
                if r[0] >= 0 and r[1] >= 0 and r[2] <= 1120 and r[3] <= 623:
                    out.add(fi)
    return out


def _frame_tag_panel(mesin, sh, w, f0, batas):
    """Frame tag lokasi rantai panel berteks cocok nama wajib tampil.
    Semua panel cocok yang rantainya menyentuh shot dihitung (bukan hanya
    panel pertama ber-tag sama); offset harus ada (tidak
    TERTUNDA-RINTANGAN)."""
    B = mesin.B
    target = _target_tag(w)
    out, sumber = set(), []
    for panel in B.PANELS:
        if _norm(panel.get('tag')) not in target:
            continue
        run = B.TAG_RUN.get(panel['ev'], {})
        t_in = run.get('t_in', panel['masuk'] + 0.2)
        t_out = run.get('t_out', panel['masuk'] + panel['tampil'])
        if t_out <= sh['t_mulai_s'] or t_in >= sh['t_selesai_s']:
            continue
        off = B._resolve_loctag(panel, B.PANEL_PIECES[panel['ev']]['loctag'],
                                B.SHOT_BY_ID[panel['shot']])
        if off is None:
            continue
        n0 = len(out)
        for fi in range(f0, batas + 1):
            t = fi / B.FPS
            _s, al = B.AK.piece_env(t, t_in, t_out)
            al *= B._faktor_pudar_tag(sh, t, panel.get('tag'))
            if al >= ALPHA_TAG:
                out.add(fi)
        if len(out) > n0:
            sumber.append(f"tag {panel.get('tag')} rantai {panel['ev']}")
    return out, sumber


def _probe_tag_sekunder(mesin, sh, w, f0, batas):
    """(ok, diagnosis, panel_aktif) — bukti render tag marker sekunder.

    Marker shot berteks nama wajib tetapi tidak ada rantai panel berteks
    sama: render frame sampel (1/4, 1/2, 3/4 shot) dan cari tempelan tag
    alpha>=200/255 di dekat marker yang bukan gambar tag panel/keluarga
    yang dikenal (atau _gerbang-nya menyebut teks tag wajib)."""
    B = mesin.B
    target = _target_tag(w)
    marker = [m for m in ((sh.get('mt') or {}).get('marker') or [])
              if _norm(m.get('tag')) in target or _norm(m.get('lokasi')) in target]
    if not marker:
        return False, '', None
    aktif = [p for p in B.PANELS
             if p['masuk'] < sh['t_selesai_s']
             and p['masuk'] + p['tampil'] > sh['t_mulai_s']]
    rel_aktif = ((sh.get('mt') or {}).get('rel') or {}).get('aktif')
    panel_aktif = next((p for p in aktif if p['ev'] == rel_aktif),
                       aktif[0] if aktif else None)
    dikenal = set()
    for pc in (getattr(B, 'PANEL_PIECES', {}) or {}).values():
        for kunci in ('loctag', 'datetag'):
            if pc.get(kunci) is not None:
                dikenal.add(id(pc[kunci]))
    for d in getattr(mesin.AK, 'TILES', {}).values():
        if d.get('tag') is not None:
            dikenal.add(id(d['tag']))
    sampel = sorted({min(batas, max(f0, int(round(f0 + q * (batas - f0)))))
                     for q in (0.25, 0.5, 0.75)})
    terlihat = []
    for fi in sampel:
        t = fi / B.FPS
        _im, ctx = mesin.render(fi)
        cam, _shot = B._cam_frame(t)
        titik = []
        for m in marker:
            ll = getattr(B, 'MARKER_LATLON', {}).get(m.get('lokasi'))
            if ll:
                titik.append(cam.to_screen(*B.M.geo(*ll)))
        for r in ctx.rek:
            if r['jenis'] != 'paste' or not r.get('g') or r['g'][0] != 'tag':
                continue
            if r.get('a', 0) < ALPHA_TAG:
                continue
            ev = r['g'][2]
            teks = (B.PANEL_BY_EV.get(ev) or {}).get('tag') if ev else None
            terlihat.append(f"{r['g'][1]} teks={teks!r} f{fi}")
            bertanda = any(x in _norm(r['g'][1]) for x in target)
            if not bertanda and id(r['img']) in dikenal:
                continue          # tag panel/keluarga lama, bukan sekunder
            cx = r['x'] + r['img'].width / 2
            cy = r['y'] + r['img'].height / 2
            if bertanda or not titik or any(
                    math.hypot(cx - x, cy - y) <= 350 for x, y in titik):
                return True, (f"tag sekunder {marker[0].get('tag')} terbukti "
                              f"tergambar f{fi} ({r['g'][1]})"), panel_aktif
    diag = (f"marker sekunder {marker[0].get('tag')} ({marker[0].get('lokasi')}) "
            f"dideklarasikan plan tetapi tag itu tidak tergambar; tag yang "
            f"tampil di sampel: {'; '.join(sorted(set(terlihat))) or 'tidak ada'}")
    return False, diag, panel_aktif


def _frame_tag_sekunder(mesin, sh, w, f0, batas):
    """Frame tag sekunder, hanya bila probe render membuktikannya;
    hitungan frame dari envelope rantai panel aktif shot itu."""
    ok, diag, panel = _probe_tag_sekunder(mesin, sh, w, f0, batas)
    if not ok or panel is None:
        return set(), diag
    B = mesin.B
    run = B.TAG_RUN.get(panel['ev'], {})
    t_in = run.get('t_in', panel['masuk'] + 0.2)
    t_out = run.get('t_out', panel['masuk'] + panel['tampil'])
    out = set()
    for fi in range(f0, batas + 1):
        t = fi / B.FPS
        _s, al = B.AK.piece_env(t, t_in, t_out)
        if al >= ALPHA_TAG:
            out.add(fi)
    return out, diag


def ukur(mesin, sh, w, vis):
    """(jumlah frame tampil, [sumber], diagnosis) satu nama wajib."""
    f0, f1 = mesin.rentang_frame(sh)
    batas = _batas_pudar(mesin, sh, w, f1)
    frame = _frame_dinamis(mesin, sh, w, vis, f0, batas)
    sumber = [f'label dinamis {w.get("polity")}'] if frame else []
    f_tag, s_tag = _frame_tag_panel(mesin, sh, w, f0, batas)
    if f_tag:
        frame |= f_tag
        sumber += s_tag
    diag = ''
    if len(frame) < MIN_FRAME:
        f_sek, diag = _frame_tag_sekunder(mesin, sh, w, f0, batas)
        if f_sek:
            frame |= f_sek
            sumber.append(diag)
            diag = ''
    return len(frame), sumber, diag


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--builder', required=True)
    ap.add_argument('--per-shot', action='store_true')
    ap.add_argument('--rentang', required=True)
    ap.add_argument('--plan', default=os.environ.get('MC_PLAN'))
    ap.add_argument('--hasil', default=None)
    ap.add_argument('--uji-negatif', action='store_true')
    args = ap.parse_args()
    mesin = Mesin(args.builder, args.plan)
    B = mesin.B
    a, b = parse_rentang(args.rentang)
    shots = mesin.ikat_rentang(a, b)
    kop('CEK_NAMA_VO_TAMPAK', mesin, shots,
        [f'nama wajib VO tampil alpha>=0,5 minimal {MIN_FRAME} frame di shot-nya'])
    B.build_dyn_intervals() if not B.DYN_INTERVALS else None
    vis = B._label_vis()
    gagal, diperiksa = [], []
    for sh in shots:
        wajib = (sh.get('mt') or {}).get('nama_wajib') or []
        if not wajib:
            continue
        f0, f1 = mesin.rentang_frame(sh)
        diperiksa.extend([f0, f1])
        for w in wajib:
            n, sumber, diag = ukur(mesin, sh, w, vis)
            ok = n >= MIN_FRAME
            print(f"  {sh['id']} {w['nama']} ({w['jenis']}): {n} frame tampil "
                  f"{'LOLOS' if ok else 'GAGAL'}"
                  + (f" [{'; '.join(sumber)}]" if sumber else '')
                  + (f" [{diag}]" if diag else ''))
            if not ok:
                gagal.append(f"{sh['id']} nama VO {w['nama']}: hanya {n} frame "
                             f"tampil (<{MIN_FRAME})"
                             + (f"; {diag}" if diag else ''))
    if args.uji_negatif:
        palsu_shot = next((sh for sh in shots
                           if (sh.get('mt') or {}).get('nama_wajib')), None)
        hasil_palsu = []
        if palsu_shot is not None:
            for w_palsu in (
                    {'jenis': 'dinamis', 'nama': 'Polity Palsu Uji',
                     'polity': 'Polity Palsu Uji'},
                    {'jenis': 'tag', 'nama': 'Tag Palsu Uji',
                     'tag': 'TAG PALSU UJI'}):
                n, _s, _d = ukur(mesin, palsu_shot, w_palsu, vis)
                hasil_palsu.append(n)
        ok = bool(hasil_palsu) and all(n == 0 for n in hasil_palsu)
        print(f"-- uji negatif nama palsu: {hasil_palsu} frame (harap [0, 0]) "
              f"({'TERTANGKAP' if ok else 'GERBANG RUSAK'})")
        if not ok:
            gagal.append('uji negatif nama VO tidak tertangkap')
    print(f"CEK_NAMA_VO_TAMPAK: {'GAGAL' if gagal else 'LOLOS'} — "
          f"{len(gagal)} pelanggaran")
    tulis_hasil(args.hasil, ringkasan('cek_nama_vo_tampak', mesin, shots,
                                      gagal, diperiksa))
    return 1 if gagal else 0

if __name__ == '__main__':
    sys.exit(main())
