#!/usr/bin/env python3
"""cek_subtitle.py — gerbang S3, review animatic 3 menit 2026-12-09 (map-timeline §4 "Subtitle wajib").

Perintah:
    python3 cek_subtitle.py --srt <berkas.srt> --naskah <naskah-terkunci.md> [--plan shot_plan.json --rentang SH001-SH030]
    python3 cek_subtitle.py --dari-plan --plan shot_plan.json --rentang SH001-SH030 --naskah <naskah-terkunci.md>
    tambahkan --daftar-pecah untuk mencetak semua titik pecah tanpa tanda baca (cek mata butir 3).

Ambang (GAGAL bila salah satu dilanggar):
  (1) setiap "—" di naskah muncul sebagai "—" atau "," pada posisi yang sama di teks cue gabungan
      (posisi = di antara dua kata yang sama; kata naskah dan kata cue dijajarkan dengan
      difflib atas kata ternormalisasi; "—" yang jatuh tepat di batas cue lolos bila cue
      sebelumnya berakhir "—"/"," atau cue berikutnya diawali "—");
  (2) 0 baris subtitle < 2 kata (termasuk baris terakhir cue);
  plus: naskah yang dipakai harus naskah TERKUNCI — bila --plan diberikan, sha256 naskah harus
  sama dengan plan.naskah.sha256.
Butir (3) S3 (tidak memecah kata kerja–objek / preposisi–objek) TIDAK bisa dicek andal tanpa
pengurai kalimat: --daftar-pecah mencetak semua titik pecah (antarbaris dan antarcue) yang tidak
didahului tanda baca, untuk dicek mata. Daftar ini tidak memengaruhi kode keluar.

Dua sumber cue:
  --srt FILE   : SRT yang akan di-burn-in (sumber sah untuk LOLOS S3). Bila berkas belum ada,
                 gerbang mencetak "TIDAK BISA JALAN — SRT belum ada" dan keluar 2 (BUKAN lolos).
  --dari-plan  : cue `subtitle.cues` di shot_plan.json (sumber yang dipakai anim_3menit.sub_at()
                 untuk merender subtitle animatic). Mode ini sah untuk animatic yang merender
                 subtitle dari plan; untuk video final tetap wajib --srt.
Cakupan: dengan --plan + --rentang, hanya baris naskah milik shot rentang itu yang dicek; tanpa
rentang, seluruh naskah — "—" naskah yang kata-katanya tidak terjajar dengan cue dilaporkan
"di luar cakupan cue" (tidak menggagalkan, dicetak jumlahnya).
Keluar 0 LOLOS, 1 GAGAL, 2 tidak bisa jalan.
--uji-negatif: buang satu "—" dari cue yang memuatnya + buat satu baris yatim 1 kata; keduanya
harus tertangkap.
"""
import argparse
import difflib
import hashlib
import json
import os
import re
import sys
import time

# Format naskah yang dibaca (rev. 2026-12-10, perbaikan tes 30 dtk butir 5):
#   (a) bullet lama  : "- **S001** — teks" / "- **S001** ★BARU — teks" / "- **N01** — teks"
#   (b) bullet v3.4.x: "- **V001** [★ S105; dir#29] — teks" (ID V + sufiks huruf, anotasi berkurung)
#   (c) tabel §10 script-forge: baris "| V001 | 0 | teks | ..." di bawah kepala tabel yang punya
#       kolom "ID" dan kolom "Narasi" (mis. "| ID | Bab | Narasi / Dialog | ..."); kolom teks
#       diambil dari posisi kolom Narasi di kepala, bukan posisi tetap.
# Dulu hanya (a): naskah v3.4.3 / fragmen tabel tidak terbaca sama sekali, sehingga uji 30 dtk
# harus membuat salinan konversi V00n -> S00n.
ID_BARIS = r"(?:[SV]\d{3}[a-z]?|N\d{2})"
POLA_NASKAH = re.compile(r"^- \*\*(" + ID_BARIS + r")\*\*\s*(?:★BARU|✎EDIT)?\s*(?:\[[^\]\n]*\]\s*)?—\s*(.*)$", re.M)
POLA_ID = re.compile(r"^" + ID_BARIS + r"$")
TANDA_PECAH = '.,;:!?—–)"\'”’…'


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def baca_naskah(teks):
    """[(id_baris, teks)] dari bullet (a)/(b) dan tabel §10 (c), urut kemunculan; ID ganda: yang
    pertama dipakai."""
    out, seen = [], set()
    for m in POLA_NASKAH.finditer(teks):
        if m.group(1) not in seen:
            seen.add(m.group(1))
            out.append((m.start(), m.group(1), m.group(2).strip()))
    kol = None                       # indeks kolom (id, narasi) tabel aktif
    pos = 0
    for ln in teks.split('\n'):
        awal = pos
        pos += len(ln) + 1
        st = ln.strip()
        if not st.startswith('|'):
            kol = None
            continue
        sel = [x.strip() for x in st.strip('|').split('|')]
        low = [x.lower() for x in sel]
        if 'id' in low and any(x.startswith('narasi') for x in low):
            kol = (low.index('id'), next(i for i, x in enumerate(low) if x.startswith('narasi')))
            continue
        if kol is None or set(st.replace('|', '').strip()) <= set('-: '):
            continue
        if len(sel) > max(kol) and POLA_ID.match(sel[kol[0]]) and sel[kol[1]]:
            if sel[kol[0]] not in seen:
                seen.add(sel[kol[0]])
                out.append((awal, sel[kol[0]], sel[kol[1]]))
    out.sort(key=lambda x: x[0])
    return [(i, t) for _p, i, t in out]


def baca_srt(path):
    """[(mulai, selesai, [baris])]"""
    teks = open(path, encoding='utf-8-sig').read().replace('\r\n', '\n')
    cues = []
    for blok in re.split(r'\n\s*\n', teks.strip()):
        ls = [x for x in blok.split('\n')]
        i = 0
        if ls and ls[0].strip().isdigit():
            i = 1
        if i >= len(ls) or '-->' not in ls[i]:
            continue
        a, b = [x.strip() for x in ls[i].split('-->')]
        cues.append((a, b, [x.strip() for x in ls[i + 1:] if x.strip()]))
    return cues


def cue_dari_plan(plan, ids):
    cues = []
    for sh in plan['shots']:
        if ids is not None and sh['id'] not in ids:
            continue
        for c in (sh.get('subtitle') or {}).get('cues', []):
            cues.append((c['mulai_s'], c['selesai_s'], [x for x in c['teks'] if x is not None], sh['id']))
    cues.sort(key=lambda c: c[0])
    return [(a, b, t) for a, b, t, _ in cues]


def norm(w):
    return re.sub(r"[^\w']", '', w.lower().replace('’', "'"))


def token(teks):
    """[(kata_norm, mentah)] — '—' berdiri sendiri digabung ke kata sebelumnya."""
    out = []
    for raw in teks.replace('—', ' — ').split():
        if raw == '—':
            if out:
                out[-1] = (out[-1][0], out[-1][1] + '—')
            continue
        n = norm(raw)
        if n:
            out.append((n, raw))
        elif out:
            out[-1] = (out[-1][0], out[-1][1] + raw)
    return out


def cek(cues, naskah_baris):
    """Kembalikan (pelanggaran, info, daftar_pecah)."""
    gagal, info, pecah = [], [], []
    # (2) baris yatim
    for k, (a, b, ls) in enumerate(cues, 1):
        for j, ln in enumerate(ls, 1):
            kata = [w for w in ln.split() if norm(w)]
            if len(kata) < 2:
                gagal.append(f'(2) cue {k} [{a}] baris {j} "{ln}" hanya {len(kata)} kata (< 2)')
    # token cue dengan batas
    ct = []          # (norm, mentah, cue_k, baris_j, akhir_baris, akhir_cue)
    for k, (a, b, ls) in enumerate(cues, 1):
        for j, ln in enumerate(ls, 1):
            tk = token(ln)
            for i, (n, raw) in enumerate(tk):
                ct.append((n, raw, k, j, i == len(tk) - 1, i == len(tk) - 1 and j == len(ls)))
    # daftar pecah (butir 3, cek mata)
    for i, t in enumerate(ct[:-1]):
        if t[4] and not t[1].rstrip().endswith(tuple(TANDA_PECAH)):
            nxt = ct[i + 1]
            kiri = ' '.join(x[1] for x in ct[max(0, i - 3):i + 1])
            kanan = ' '.join(x[1] for x in ct[i + 1:i + 4])
            pecah.append(f'cue {t[2]} {"akhir cue" if t[5] else "baris " + str(t[3])}: "…{kiri}" | "{kanan}…"')
    # (1) em-dash
    nt = []          # (norm, mentah, id_baris)
    for lid, teks in naskah_baris:
        for n, raw in token(teks):
            nt.append((n, raw, lid))
    sm = difflib.SequenceMatcher(a=[x[0] for x in nt], b=[x[0] for x in ct], autojunk=False)
    peta = {}
    for blk in sm.get_matching_blocks():
        for d in range(blk.size):
            peta[blk.a + d] = blk.b + d
    n_dash = n_luar = n_ok = 0
    for i, (n, raw, lid) in enumerate(nt):
        if '—' not in raw:
            continue
        n_dash += 1
        if i not in peta or (i + 1 < len(nt) and i + 1 not in peta):
            n_luar += 1
            continue
        j = peta[i]
        c_raw = ct[j][1]
        ok = c_raw.endswith('—') or c_raw.rstrip('"”’\'').endswith((',', '—'))
        if not ok and ct[j][5] and j + 1 < len(ct) and ct[j + 1][1].startswith('—'):
            ok = True
        kiri = ' '.join(x[1] for x in nt[max(0, i - 2):i + 1])
        kanan = ' '.join(x[1] for x in nt[i + 1:i + 3])
        if ok:
            n_ok += 1
        else:
            konteks = ' '.join(x[1] for x in ct[max(0, j - 2):j + 3])
            gagal.append(f'(1) {lid}: naskah "…{kiri} {kanan}…" — cue {ct[j][2]} menulis "…{konteks}…" '
                         f'(tanda pisah dibuang tanpa pengganti{" di batas cue" if ct[j][5] else ""})')
    info.append(f'tanda pisah naskah: {n_dash}; tercakup cue: {n_dash - n_luar} (lolos {n_ok}); '
                f'di luar cakupan cue: {n_luar}')
    return gagal, info, pecah


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--srt', help='berkas .srt yang akan di-burn-in')
    ap.add_argument('--dari-plan', action='store_true', help='baca cue dari shot_plan.json subtitle.cues (mode animatic)')
    ap.add_argument('--naskah', required=True, help='naskah terkunci (.md: bullet "- **S001** — teks" / '
                    '"- **V001** [..] — teks", atau tabel §10 "| V001 | bab | teks |")')
    ap.add_argument('--plan', help='shot_plan.json (untuk --dari-plan, --rentang, dan cek naskah terkunci)')
    ap.add_argument('--rentang', help='rentang shot, mis. SH001-SH030 (butuh --plan)')
    ap.add_argument('--daftar-pecah', action='store_true', help='cetak semua titik pecah tanpa tanda baca (cek mata butir 3)')
    ap.add_argument('--hasil', help='tulis ringkasan JSON ke berkas ini')
    ap.add_argument('--uji-negatif', action='store_true', help='suntik pelanggaran buatan; harus tertangkap')
    a = ap.parse_args()

    def hasil(status, gagal, ekstra=None):
        if not a.hasil:
            return
        d = dict(gerbang='cek_subtitle', status=status, srt=a.srt, srt_sha256=sha(a.srt) if a.srt and os.path.exists(a.srt) else None,
                 naskah=a.naskah, naskah_sha256=sha(a.naskah) if os.path.exists(a.naskah) else None,
                 shot_plan=a.plan, shot_plan_sha256=sha(a.plan) if a.plan and os.path.exists(a.plan) else None,
                 rentang=a.rentang, mode='plan' if a.dari_plan else 'srt', builder=None,
                 pelanggaran=gagal, waktu=time.strftime('%Y-%m-%d %H:%M:%S'))
        d.update(ekstra or {})
        os.makedirs(os.path.dirname(os.path.abspath(a.hasil)), exist_ok=True)
        json.dump(d, open(a.hasil, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('hasil ditulis:', a.hasil)

    print('=== CEK_SUBTITLE (S3) ===')
    if not a.srt and not a.dari_plan:
        print('CEK_SUBTITLE: TIDAK BISA JALAN — sebutkan --srt <berkas> atau --dari-plan')
        return 2
    if not os.path.exists(a.naskah):
        print(f'CEK_SUBTITLE: TIDAK BISA JALAN — naskah tidak ada: {a.naskah}')
        hasil('TIDAK-BISA-JALAN', [f'naskah tidak ada: {a.naskah}'])
        return 2
    if a.srt and not os.path.exists(a.srt):
        print(f'srt            : {a.srt}')
        print(f'CEK_SUBTITLE: TIDAK BISA JALAN — SRT belum ada ({a.srt}). Ini BUKAN lolos: S3 baru bisa '
              'diuji sesudah pembentuk cue menulis berkas .srt (atau jalankan --dari-plan untuk cue animatic).')
        hasil('TIDAK-BISA-JALAN', ['SRT belum ada'])
        return 2
    plan = json.load(open(a.plan, encoding='utf-8')) if a.plan else None
    if (a.dari_plan or a.rentang) and plan is None:
        print('CEK_SUBTITLE: TIDAK BISA JALAN — --dari-plan / --rentang butuh --plan')
        return 2
    gagal = []
    ids = None
    baris_ids = None
    if a.rentang:
        x, _, y = a.rentang.upper().partition('-')
        y = y or x
        semua = [s['id'] for s in plan['shots']]
        if x not in semua or y not in semua:
            print(f'CEK_SUBTITLE: TIDAK BISA JALAN — rentang {a.rentang} tidak ada di plan')
            return 2
        ids = semua[semua.index(x):semua.index(y) + 1]
        baris_ids = [b for s in plan['shots'] if s['id'] in ids for b in s.get('baris', [])]
    print(f'naskah         : {a.naskah} sha256={sha(a.naskah)}')
    if plan is not None:
        print(f'shot_plan      : {a.plan} shot_plan_sha256={sha(a.plan)}')
        kunci = (plan.get('naskah') or {}).get('sha256')
        if kunci and kunci != sha(a.naskah):
            gagal.append(f'naskah BUKAN naskah terkunci plan: sha256 {sha(a.naskah)[:12]}… != plan.naskah.sha256 {kunci[:12]}…')
    if a.dari_plan:
        cues = cue_dari_plan(plan, ids)
        print(f'sumber cue     : shot_plan.json subtitle.cues (mode animatic; sumber anim_3menit.sub_at) — {len(cues)} cue')
    else:
        cues = baca_srt(a.srt)
        print(f'sumber cue     : {a.srt} sha256={sha(a.srt)} — {len(cues)} cue')
    print(f'rentang        : {a.rentang or "seluruh naskah"}' + (f' ({len(ids)} shot, {len(baris_ids)} baris naskah)' if ids else ''))
    teks = open(a.naskah, encoding='utf-8').read()
    naskah_baris = baca_naskah(teks)
    if baris_ids is not None:
        naskah_baris = [x for x in naskah_baris if x[0] in set(baris_ids)]
    if not naskah_baris:
        print('CEK_SUBTITLE: TIDAK BISA JALAN — tidak ada baris naskah terbaca')
        return 2
    g, info, pecah = cek(cues, naskah_baris)
    gagal += g
    for x in info:
        print('catatan        :', x)
    for x in g:
        print('  GAGAL', x)
    if a.daftar_pecah:
        print()
        print(f'-- titik pecah tanpa tanda baca ({len(pecah)}) — CEK MATA butir (3): jangan pecah kata kerja|objek, '
              'preposisi|objek --')
        for x in pecah:
            print('  ', x)
    neg = None
    if a.uji_negatif:
        print()
        print('-- uji negatif --')
        # kontrol positif: cue sintetis = baris naskah apa adanya (tanda pisah utuh) -> (1) harus lolos
        def bungkus(t, lebar=42):
            out, cur = [], ''
            for w in t.split():
                if len((cur + ' ' + w).strip()) <= lebar:
                    cur = (cur + ' ' + w).strip()
                else:
                    out.append(cur)
                    cur = w
            return out + [cur]
        sint = [(lid, lid, bungkus(t)) for lid, t in naskah_baris]
        gp, _, _ = cek(sint, naskah_baris)
        pos_ok = not any(x.startswith('(1)') for x in gp)
        # negatif: tanda pisah dibuang dari cue sintetis -> (1) harus gagal; baris yatim 1 kata -> (2)
        rusak = [(a1, b1, [ln.replace(' — ', ' ').replace('—', ' ') for ln in ls]) for a1, b1, ls in sint]
        w = rusak[0][2][-1].split()
        rusak[0] = (rusak[0][0], rusak[0][1], rusak[0][2][:-1] + [' '.join(w[:-1]), w[-1]])
        gn, _, _ = cek(rusak, naskah_baris)
        d_ok = any(x.startswith('(1)') for x in gn) or not any('—' in t for _, t in naskah_baris)
        y_ok = any(x.startswith('(2)') for x in gn)
        neg = pos_ok and d_ok and y_ok
        print(f'  kontrol positif (cue = naskah, tanda pisah utuh) -> {"lolos butir (1) (benar)" if pos_ok else "GAGAL (SALAH)"}')
        print(f'  tanda pisah dibuang -> {"tertangkap" if d_ok else "TIDAK tertangkap"}')
        print(f'  baris yatim 1 kata  -> {"tertangkap" if y_ok else "TIDAK tertangkap"}')
        if not neg:
            gagal.append('uji negatif tidak tertangkap — gerbang rusak')
    print()
    print(f'CEK_SUBTITLE: {"GAGAL" if gagal else "LOLOS"} — {len(gagal)} pelanggaran'
          + (' (mode plan: berlaku untuk subtitle animatic yang dirender dari plan, BUKAN pengganti cek SRT final)'
             if a.dari_plan else ''))
    hasil('GAGAL' if gagal else 'LOLOS', gagal, dict(uji_negatif=neg, titik_pecah=pecah))
    return 1 if gagal else 0


if __name__ == '__main__':
    sys.exit(main())
