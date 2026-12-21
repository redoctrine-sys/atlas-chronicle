#!/usr/bin/env python3
"""Ubah shot_plan.json jadi spesifikasi visual per shot (review Opus 2026-12-15 langkah 1).
Sumber gerak: tabel shotplan per blok + visual_rencana lama. Tanpa render."""
import json, re, glob, os, shutil, collections
ROOT = os.path.expanduser('~/workspace/produksi-1204')
os.chdir(ROOT)

# --- parse tabel per blok: kode -> gabungan sel baris tabel ---
tabel = {}
for f in sorted(glob.glob('shotplan-still-per-blok-20261214/*.md')):
    for line in open(f, encoding='utf-8'):
        if not line.startswith('|'):
            continue
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if not cells:
            continue
        m = re.match(r'^(P\d+|B\d+-\d+)', cells[0])
        if not m:
            continue
        kode = m.group(1)
        isi = ' | '.join(c for c in cells[1:] if c and c not in ('—', '-'))
        tabel.setdefault(kode, []).append(isi)

def ambil(teks, pola, bawaan=None):
    """Potong fragmen sekitar kata kunci."""
    m = re.search(pola, teks, re.I)
    if not m:
        return bawaan
    a = max(teks.rfind(';', 0, m.start()), teks.rfind('|', 0, m.start())) + 1
    b = len(teks)
    for sep in (';', '|'):
        i = teks.find(sep, m.end())
        if i != -1:
            b = min(b, i)
    return teks[a:b].strip(' ,')[:220]

d = json.load(open('shot_plan.json'))
shutil.copy('shot_plan.json', 'shot_plan.json.bak-pre-pulih-spesifikasi-20261215')

STILL_ISI = {
 'B7-17': 'still-v3192-baru/still-09-useless-mouths-v2.png',
 'B8-07': 'still-v3192-baru/still-11-serangan-tembok.png',
 'B8-08': 'still-paket-a-20261214/still-P06-aleaumes-gerbang-tembok-laut.png',
 'B8-13': 'still-v3192-baru/still-12-pengungsi-choniates-v3.png',
 'B13-14': 'shotplan-still-per-blok-20261214/still-blok05/still-b5-11-delhi-aibak-qutb.png',
 'B14-10': 'still-v3192-baru/still-19-jamukha.png',
 'B14-14': 'still-v3192-baru/still-20-kurultai.png',
}
PERUBAHAN_MANUAL = {
 'P01': 'Kamera zoom-out pelan dari Eurasia ke dunia penuh borderless, tahun c.1200 muncul',
 'P02': 'Kamera pan+zoom ke Konstantinopel, wash arc Byzantium+Venice+Bulgaria+Georgia menyala bersama, panel serangan tembok masuk',
 'B7-17': 'Warga keluar gerbang Gaillard sebagai titik figuran, blok garnisun tertahan di dalam kastel, panel useless mouths masuk',
 'B8-02': 'Pin istana Konstantinopel menyala, nama Mourtzouphlos muncul saat disebut, panel Mourtzouphlos masuk',
 'B8-11': 'Panah Mourtzouphlos lari keluar kota, panah crusader masuk gerbang, tanggal 13 April muncul',
 'B13-11': 'Panel Aibak anak budak dari belakang masuk di atas peta Delhi redup',
 'B13-14': 'Panel masjid dan menara kemenangan Delhi membesar, wash Delhi tetap menyala',
 'B14-14': 'Panel kurultai crop bukit zoom pelan ke siluet penunggang, kartu fakta GENGHIS KHAN muncul',
}
berubah = still_diisi = 0
gagal = []
for x in d['baris']:
    kode = x['kode']
    sumber = ' | '.join(tabel.get(kode, []))
    lama = x.get('visual_rencana') or ''
    gabung = (sumber + ' | ' + lama).strip(' |')
    if not x.get('visual_rencana') and sumber:
        x['visual_rencana'] = sumber[:600]
    # still adegan besar kosong -> isi dari stok terverifikasi ada
    if kode in STILL_ISI and not x['still']['file']:
        assert os.path.exists(STILL_ISI[kode]), STILL_ISI[kode]
        x['still'] = {'file': STILL_ISI[kode], 'status': 'ada',
                      'catatan': 'diisi 2026-12-15 dari stok shotplan per blok (review Opus langkah 1)'}
        still_diisi += 1
    kamera = ambil(gabung, r'(pan|zoom|tahan|drift|ken burns|kamera|hold|geser|tarik|masuk dari|keluar ke)')
    rute = ambil(gabung, r'(panah|rute|garis rute|token|ikon (cog|kapal)|armada .*bergerak|bergerak ke|menuju|tiba)')
    rambatan = ambil(gabung, r'(wash|merambat|menyala|padam|beralih warna|arsir|hatch|menguat|memudar)')
    pin = ambil(gabung, r'(pin|label [A-ZÉ]|cincin denyut|berdenyut|menyala saat)')
    perisai = ambil(gabung, r'perisai')
    panel = None
    if x['still']['file']:
        panel = 'panel still masuk mengikuti kata VO, Ken Burns pelan: ' + os.path.basename(x['still']['file'])
    else:
        panel = ambil(gabung, r'(panel|kartu fakta|kolase)')
    # kalimat perubahan: fragmen visual utama dari tabel, dibersihkan
    sel = [s.strip() for s in (sumber or lama).split('|')]
    sel = [s for s in sel if len(s) > 25 and not re.fullmatch(r'[\d\sc.\-–→]+', s)
           and not s.lower().startswith(('ada:', 'stok', 'baru', 'selesai', 'dipakai', 'still', 'qc', '`still', 'panel kartu')) and '.png' not in s and '.webp' not in s]
    utama = sel[0] if sel else (sumber or lama).split('|')[0].strip()
    utama = re.sub(r'^(PETA|Panel|ADEGAN BESAR[^:]*:?|Battle|Region|Taktis|World)[ ,:]*', '', utama, flags=re.I).strip(' ,;')
    if utama: utama = utama[0].upper() + utama[1:]
    perubahan = utama[:240] if utama else ''
    gerak = [g for g in (kamera, rute, rambatan, pin, perisai, panel) if g]
    if not gerak:
        # perubahan minimum yang jujur: wash arc + pin tempat disebut + kamera tahan berdrift
        rambatan = 'wash arc subjek menyala saat disebut, padam di pergantian shot'
        pin = 'pin + label kertas sobek tempat yang disebut VO, di samping pin'
        kamera = 'tahan dengan drift pelan; zoom hanya bila pindah arc jauh'
        gerak = [kamera, rambatan, pin]
        x.setdefault('celah_spesifikasi', 'gerak diturunkan dari aturan tetap, belum ada rencana khusus di tabel blok')
    perubahan = PERUBAHAN_MANUAL.get(kode, perubahan)
    if not perubahan:
        perubahan = gerak[0]
    # GABUNG, jangan timpa wash arc/rute jalur asli yang lebih baru
    sv = dict(x.get('spesifikasi_visual') or {})
    sv.update({
        'perubahan': perubahan,
        'kamera_dari_ke': kamera,
        'rute': rute,
        'pin_aktif': pin,
        'perisai': perisai,
        'panel': panel,
        'sumber': 'tabel shotplan per blok' if sumber else 'visual_rencana lama/aturan tetap',
    })
    if 'rambatan_wash' not in sv:
        sv['rambatan_wash'] = rambatan
    x['spesifikasi_visual'] = sv
    berubah += 1
    if not perubahan or not gerak:
        gagal.append(kode)

# cermin blok[].shots[] = baris[]
by = {x['kode']: x for x in d['baris']}
for b in d.get('blok', []):
    b['shots'] = [by[s['kode']] for s in b['shots']]
d.setdefault('aturan', {})['urutan_sinkron'] = 'Sinkron VO/teks dulu, lalu level zoom/battle/wash/rute, TERAKHIR spesifikasi_visual_shot_20261215.py; skrip spesifikasi menggabung field, tidak menimpa arc/wash/rute_jalur_asli/level/battle. Verifikasi angka di berkas sesudah tiap sinkron.'
if 'spesifikasi-visual' not in str(d.get('versi_rencana','')):
    d['versi_rencana'] = str(d.get('versi_rencana', '')) + '+spesifikasi-visual-20261215'
d['gate_spesifikasi_visual'] = {
    'aturan': 'tidak ada shot peta tanpa perubahan yang bisa disebut',
    'shot_total': len(d['baris']), 'shot_berubah': berubah,
    'still_adegan_besar_diisi': max(still_diisi, (d.get('gate_spesifikasi_visual') or {}).get('still_adegan_besar_diisi',0)),
    'gagal': gagal,
}
json.dump(d, open('shot_plan.json', 'w'), ensure_ascii=False, indent=1)
print('berubah', berubah, 'still_diisi', still_diisi, 'gagal', gagal)
print('visual null kini', sum(x['visual_rencana'] is None for x in d['baris']))
print('still file kini', sum(bool(x['still']['file']) for x in d['baris']))
print('celah spesifikasi', sum('celah_spesifikasi' in x for x in d['baris']))
for k in ('kamera_dari_ke','rute','rambatan_wash','pin_aktif','perisai','panel'):
    print(k, sum(bool(x['spesifikasi_visual'][k]) for x in d['baris']))
