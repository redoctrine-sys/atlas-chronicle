#!/usr/bin/env python3
"""buat_srt_animatic.py — buang subtitle.cues shot_plan.json (SH001–SH030)
menjadi berkas SRT standar untuk animatic 3 menit pilot 1204.

Perbaikan yang diterapkan DI SRT (bukan di plan — plan dikunci W1):
  (1) Tanda pisah naskah dipulihkan: setiap "—" di naskah S001–S030 yang dibuang
      cue plan dikembalikan sebagai " — " pada kata yang sama. Kata-kata TIDAK
      diubah (urutan kata SRT == urutan kata cue plan == urutan kata naskah,
      371 kata — ditegaskan program).
  (2) Baris yatim diperbaiki: cue 26 ("them") dan cue 28 ("ground") dibungkus
      ulang supaya tiap baris >= 2 kata.
  (3) Titik pecah butir S3 diperbaiki bila ada bungkus ulang dalam cue yang
      sama: kata kerja|objek dan preposisi|objek tidak terpecah (cue 6, 9, 18,
      20, 31, 34, 39, 40). Batas antar-cue TIDAK diubah (timing kata tetap
      milik cue plan).
Waktu cue diambil verbatim dari plan (termasuk geser +1,2 dtk sesudah SH026).

Jalankan: python3 buat_srt_animatic.py [--plan ...] [--naskah ...] [--out ...]
Keluar 0 bila SRT ditulis dan semua penegasan lolos.
"""
import argparse
import json
import re
import sys

POLA_NASKAH = re.compile(r"^- \*\*(S\d{3}|N\d{2})\*\*\s*(?:★BARU|✎EDIT)?\s*—\s*(.*)$", re.M)
BATAS_BARIS = 42  # subtitle maks 42 karakter/baris (keputusan Opus 1-4)

# cue ke-1..41 (urutan mulai_s) -> pembagian kata per baris (jumlah kata tiap baris).
# Hanya cue yang dibungkus ulang dari plan; sisanya memakai pembagian baris plan.
BUNGKUS_ULANG = {
    3:  [6, 5],    # SH003: "Eight centuries ago, the world" / "was ruled by emperors and kings —"
                    #        (baris plan 42 kar + " —" = 44 kar > batas 42)
    6:  [7, 5],    # SH005: "In the west, a king of England" / "was also duke of Normandy."
    9:  [5, 3],    # SH008: "A crusade meant for Egypt" / "took Constantinople instead."
    18: [5, 5],    # SH015: "He was ordained a priest" / "on the twenty-first of February,"
    20: [5, 4, 5],  # SH016: "On the fifteenth of August," / "his bull Post miserabile"
                    #        / "summoned Christendom to take up" (Post miserabile utuh;
                    #        kata kerja+objek "summoned Christendom" tidak terbelah)
    26: [5, 3],    # SH020: "The preacher Fulk of Neuilly" / "had called them —"
                    #        (yatim "them" hilang; "had called them" utuh)
    28: [4, 3],    # SH021: "A tournament had become" / "a recruiting ground —"
                    #        (yatim "ground" hilang; "a recruiting ground" utuh)
    31: [3, 7, 5],  # SH023: "More lords followed." / "The crusade was no longer a bull"
                    #        / "from Rome — it was men,"
    34: [7, 4],    # SH025: "But the army he helped to gather" / "sailed on without him."
    39: [7, 4],    # SH029: "The throne the crusade meant to strike" / "had just changed hands."
    40: [6, 6, 3],  # SH030: "In 1198, the Kingdom of" / "Jerusalem had made a truce"
                    #        / "with him — for five years"
}


def norm(w):
    return re.sub(r"[^\w']", '', w.lower().replace('’', "'"))


def fmt_srt(detik):
    ms = int(round(detik * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--plan', default='produksi-1204/shot_plan.json')
    ap.add_argument('--naskah', default='produksi-1204/naskah/naskah-1204-v3.3-susun-ulang.md')
    ap.add_argument('--rentang', default='SH001-SH030')
    ap.add_argument('--out', default='map-collage/out/anim_3menit.srt')
    a = ap.parse_args()

    plan = json.load(open(a.plan, encoding='utf-8'))
    x, _, y = a.rentang.upper().partition('-')
    y = y or x
    semua = [s['id'] for s in plan['shots']]
    ids = semua[semua.index(x):semua.index(y) + 1]

    # cue plan, urut mulai_s
    cues = []
    for sh in plan['shots']:
        if sh['id'] not in ids:
            continue
        for c in (sh.get('subtitle') or {}).get('cues', []):
            cues.append(dict(shot=sh['id'], mulai=c['mulai_s'], selesai=c['selesai_s'],
                             baris=list(c['teks'])))
    cues.sort(key=lambda c: c['mulai'])

    # kata naskah S001-S030 + penanda "—" (menempel pada kata sebelumnya)
    teks = open(a.naskah, encoding='utf-8').read()
    naskah_baris = [(m.group(1), m.group(2).strip()) for m in POLA_NASKAH.finditer(teks)]
    baris_ids = [b for s in plan['shots'] if s['id'] in ids for b in s.get('baris', [])]
    naskah_baris = [nb for nb in naskah_baris if nb[0] in set(baris_ids)]
    kata_naskah, dash_naskah = [], []  # (kata_norm, ada_dash_sesudah)
    for _lid, t in naskah_baris:
        for raw in t.replace('—', ' — ').split():
            if raw == '—':
                dash_naskah[-1] = True
                continue
            if norm(raw):
                kata_naskah.append(norm(raw))
                dash_naskah.append(False)

    # kata cue plan (urutan sama) — tegaskan identik dengan naskah
    kata_cue = []
    for c in cues:
        for ln in c['baris']:
            kata_cue += [norm(w) for w in ln.split() if norm(w)]
    assert kata_cue == kata_naskah, (
        f'urutan kata cue plan != naskah: {len(kata_cue)} vs {len(kata_naskah)} kata')
    n_dash = sum(dash_naskah)
    print(f'cue plan: {len(cues)} cue, {len(kata_cue)} kata; tanda pisah naskah: {n_dash}')

    # susun ulang tiap cue: kata + " —" sesudah kata bertanda, lalu bagi baris
    out_lines, k = [], 0
    for i, c in enumerate(cues, 1):
        kata = []
        for ln in c['baris']:
            kata += [w for w in ln.split() if norm(w)]
        # render tiap kata; tambah " —" bila naskah menandai dash sesudah kata ini
        tampil = []
        for w in kata:
            tampil.append(w + (' —' if dash_naskah[k] else ''))
            k += 1
        if i in BUNGKUS_ULANG:
            hitung = BUNGKUS_ULANG[i]
            assert sum(hitung) == len(tampil), f'cue {i}: bungkus ulang {hitung} != {len(tampil)} kata'
        else:
            hitung = [len([w for w in ln.split() if norm(w)]) for ln in c['baris']]
        assert sum(hitung) == len(tampil)
        baris, p = [], 0
        for n in hitung:
            baris.append(' '.join(tampil[p:p + n]))
            p += n
        for ln in baris:
            assert len([w for w in ln.split() if norm(w)]) >= 2, f'cue {i}: baris yatim "{ln}"'
            assert len(ln) <= BATAS_BARIS, f'cue {i}: baris {len(ln)} kar > {BATAS_BARIS}: "{ln}"'
        assert c['selesai'] > c['mulai'], f'cue {i}: selesai <= mulai'
        out_lines.append(f"{i}\n{fmt_srt(c['mulai'])} --> {fmt_srt(c['selesai'])}\n" + '\n'.join(baris))
    assert k == len(kata_naskah)

    with open(a.out, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n\n'.join(out_lines) + '\n')
    print(f'SRT ditulis: {a.out} ({len(cues)} cue, {fmt_srt(cues[0]["mulai"])}–{fmt_srt(cues[-1]["selesai"])})')
    print(f'cue SH026 (S026) mulai {fmt_srt(cues[34]["mulai"])} — geser +1,2 dtk dari plan diikuti verbatim')
    return 0


if __name__ == '__main__':
    sys.exit(main())
