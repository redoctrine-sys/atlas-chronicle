#!/usr/bin/env python3
"""Perbarui shot_plan.json mengikuti aturan peta terbaru Skipper 2026-12-14
malam (skill map-timeline v0.3.14 L33 + vonis sesudahnya: X tanpa border
putih/blok dekat X 02:07, logo kapal cog 02:03, HRE bila sempit 02:08,
kepala panah menyambung garis 02:12).

- 4 tingkat zoom per event: dunia / region / zoom-state-taktis / perang
  (±60-100 km, hanya baris kontak pertempuran/kepungan).
- Regional/jarak jauh: panah berwarna v17 (inti 5->8, kepala 34x28
  MENYAMBUNG mulus dengan garis, outline tipis), satu perisai kepala
  opsi C datar per komandan, tanpa garis penunjuk, tanpa blok volume,
  objek kapal tidak melaju cepat (logo cog diam di ujung/pelabuhan).
- Perang: tanpa panah, blok kotak volume bergerak langsung, logo tempur
  X merah polos TANPA border/halo putih muncul saat kontak, blok kontak
  menempel dekat X.
- Semua wilayah frame terwarnai+terlabel, latar redup 0,16 vs event
  bold 0,38, arsir status (vasal/sengketa), palet tunggal palet_peta.py,
  simbol cakram geometrik, terrain hillshade saja tanpa glyph pohon/
  gunung, label Holy Roman Empire -> HRE bila ruang sempit.
TIDAK mengubah teks, offset, VO, jeda (hash timing diverifikasi).
"""
import json, hashlib, collections, os, shutil, copy

BASE = os.path.expanduser('~/workspace/produksi-1204')
PLAN = os.path.join(BASE, 'shot_plan.json')
BAK = PLAN + '.bak-pre-aturan-20261214-0213'

# Baris kontak -> kanvas perang (±80 km). Pendekatan/konteks/akibat tetap
# taktis/region; hanya baris saat blok bertemu/menyentuh sasaran yang
# turun ke zoom perang (gate gg: tidak memaksa zoom terdekat).
PERANG = {
 'V078': 'R1-GAILLARD-PERANG',   # kepungan Gaillard mulai, blok menutup
 'V106': 'R1-GAILLARD-PERANG',   # Gaillard jatuh
 'V091': 'R7-KONSTANTINOPEL-PERANG',  # armada menyerang, dipukul mundur
 'V093': 'R7-KONSTANTINOPEL-PERANG',  # kapal menempel tembok laut
 'V094': 'R7-KONSTANTINOPEL-PERANG',  # tembok diambil
 'T3':   'R4-BASIANI-PERANG',
 'I2':   'R5-TARAIN-PERANG',     # Tarain 1191
 'I2·2': 'R5-TARAIN-PERANG',     # Tarain 1192
 'V138': 'R7-ADRIANOPLE-PERANG', # Adrianople 1205
 'V206': 'R2-BEZIERS-PERANG',    # Béziers diambil
 'V200': 'R6-ZHONGXINGFU-PERANG',# kepungan ibu kota Xia
 'A2':   'R2-LASNAVAS-PERANG',
 'A4':   'R2-MURET-PERANG',
 'F4·3': 'R1-BOUVINES-PERANG',
}
KANVAS_PERANG = {
 'R1-GAILLARD-PERANG': ('Château Gaillard perang', 'ada contoh (frame 80km v11, klip tanpa panah)'),
 'R7-KONSTANTINOPEL-PERANG': ('Tembok laut Konstantinopel perang', 'perlu-render (inset perang baru)'),
 'R4-BASIANI-PERANG': ('Basiani perang', 'perlu-render (inset perang baru)'),
 'R5-TARAIN-PERANG': ('Tarain perang', 'perlu-render (inset perang baru)'),
 'R7-ADRIANOPLE-PERANG': ('Adrianople perang', 'perlu-render (inset perang baru)'),
 'R2-BEZIERS-PERANG': ('Béziers perang', 'perlu-render (inset perang baru)'),
 'R6-ZHONGXINGFU-PERANG': ('Zhongxingfu perang', 'perlu-render (inset perang baru)'),
 'R2-LASNAVAS-PERANG': ('Las Navas perang', 'perlu-render (inset perang baru)'),
 'R2-MURET-PERANG': ('Muret perang', 'perlu-render (inset perang baru)'),
 'R1-BOUVINES-PERANG': ('Bouvines perang', 'perlu-render (inset perang baru)'),
}

PANAH_V17 = ('panah v17: inti pita taper 5→8px @1280, kepala 34×28px '
  'MENYAMBUNG mulus satu bentuk dengan garis (tanpa celah/putus, vonis '
  'Skipper 02:12), outline tipis halo inti+3,2 tinta inti+1,6, kurva '
  'Catmull-Rom sentripetal resample busur 2px + normal gaussian + '
  'supersample 3x, belok <6°/sampel, kepala di interpolasi persis '
  'searah tangen; panah tidak bertumpuk')
KEPALA_C = ('perisai heraldik datar opsi C (heater-shield sisi melengkung, '
  'isi warna pihak datar tanpa gradasi/bayangan/bevel, bukan 3D, bukan '
  'ortogonal) + pelat nama perkamen menempel, TANPA garis penunjuk')
WILAYAH = {
 'semua_terwarnai_terlabel': True,
 'opacity_latar': 0.16, 'opacity_event': 0.38,
 'arsir_status': ('inti solid bold; vasal wash redup + arsir diagonal '
   'warna pihak (mis. Champagne/Flanders vasal Prancis, bukan biru '
   'solid); sengketa arsir dua warna pihak (mis. Brittany); netral '
   'redup berarsir; tidak ada wilayah anonim/pucat tanpa nama'),
 'label': ('semua wilayah dalam frame terlabel (latar kecil pudar, event '
   'bold); Holy Roman Empire ditulis HRE bila ruang sempit'),
 'palet': 'palet tunggal peta/regional/palet_peta.py + grade_wash() di semua renderer',
 'font': 'Alegreya/Alegreya Sans acuan peta dunia v4, teks tinta halo krem',
}
TERRAIN = {
 'dunia': 'relief SR_50M/ETOPO 2022 alpha rendah di bawah wash; mask darat NE 10m; tanpa glyph, tanpa border provinsi',
 'region': ('hillshade DEM open source (Copernicus GLO-30, cadangan NASADEM/SRTM; '
   'Seine terrarium/GLO-30) termasking ∩ darat NE 10m di bawah wash palet '
   'tunggal; sungai besar NE 10m spline bersumber; TANPA glyph pohon/gunung; '
   'hutan/rawa modern tidak diklaim 1204'),
 'zoom-state-taktis': ('hillshade DEM rapat termasking darat+kondisi elevasi, satu bahasa '
   'terrain; sungai detail NE rivers spline; TANPA glyph pohon/gunung di atas relief'),
 'perang': ('hillshade DEM rapat termasking darat (frame ±80km dirender sendiri, '
   'bukan perbesar kanvas region); sungai/tembok terbaca; TANPA glyph pohon/gunung'),
}
BORDER = {
 'dunia': 'border polity Cliopatria tahun event saja; provinsi tidak tampil',
 'region': ('border polity Cliopatria tahun event garis bersama dihaluskan sekali + '
   'border provinsi sub-polity tinta tipis; SEMUA wilayah terwarnai/terlabel '
   '(latar redup, event bold, arsir vasal/sengketa); status tiap wilayah '
   'bersumber di tabel gate L28 sebelum render; batas modern dilarang'),
 'zoom-state-taktis': ('border provinsi/kadipaten Cliopatria tahun event tinta tipis di bawah '
   'border pihak; semua wilayah frame terwarnai/terlabel latar redup event '
   'bold; yang tidak pasti arsir status (L28)'),
 'perang': ('border wilayah/provinsi Cliopatria tahun event tinta tipis; semua area '
   'frame terwarnai/terlabel (utara/selatan bernama), latar redup event bold, '
   'arsir vasal/sengketa'),
}
GATE = [
 'L28 warna bersumber+monoton antar-frame+gate laut (termasuk tebal garis)',
 'L29 simbol tempat disebut ≤0,3dtk/tabrak semua elemen/ikon ≥40 pin ≥24',
 'L31 satu bentuk satu arti/kontras tepi ≥3:1',
 'L33(gg) zoom per kebutuhan detail, tidak memaksa terdekat',
 'L33(hh) regional tanpa blok volume (satu perisai per komandan); perang blok sebanding+legenda skala',
 'L33(ii) regional/jarak jauh panah smooth; label tokoh tanpa garis penunjuk; kapal tidak melaju cepat',
 'L33(jj) tidak ada wilayah anonim; latar redup vs event bold',
 'L33(kk) tanpa glyph pohon/gunung di frame berelief',
 'L33(ll) font/border/colouring acuan peta dunia; (pp) palet tunggal palet_peta.py',
 'L33(mm) simbol set cakram geometrik (+logo kapal cog); (nn) kepala perisai C datar nama menempel',
 'L33(oo) panah v17 inti ≤8 kepala 34×28 outline tipis belok <6°; kepala menyambung garis tanpa celah',
 'L33(qq) zoom perang tanpa panah, blok bergerak langsung, X hanya saat kontak',
 'X perang merah polos tanpa border/halo putih; blok kontak menempel dekat X (±18px pusat)',
 'label Holy Roman Empire = HRE bila ruang sempit',
]
CAKRAM = {'kastel.png': 'cakram geometrik kastel (dua menara+tembok bergerigi+gerbang)',
          'kota.png': 'cakram geometrik kota/menara',
          'pelabuhan.png': 'cakram geometrik pelabuhan jangkar',
          'kapal.png': 'logo kapal cog layar persegi abad 12–13 cakram perkamen (min 32px, ideal 44px)',
          'utusan.png': 'cakram geometrik utusan'}

def timing_hash(rows):
    sig = json.dumps([(r['kode'], r['teks'], r['offset_dtk'], r['vo'],
                       r['jeda_sesudah_dtk'], r['rincian_jeda']) for r in rows],
                     ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(sig.encode()).hexdigest()

def main():
    if not os.path.exists(BAK):
        shutil.copyfile(PLAN, BAK)
    d = json.load(open(PLAN))
    rows = d['baris']
    assert len(rows) == 251, len(rows)
    hash_sebelum = timing_hash(rows)

    # registry kanvas perang
    reg = d.setdefault('kanvas_registry_peta_baru', {})
    for cid, (nama, status) in KANVAS_PERANG.items():
        reg[cid] = dict(nama=nama, frame_km={'lebar': 80, 'tinggi': 39},
            kanvas_km={'lebar': 112, 'tinggi': 63}, status=status,
            sumber='Cliopatria sub-polity tahun event + NE 10m + DEM GLO-30 hillshade termasking darat')
    # nama inset taktis lama tetap; status tidak diklaim ada
    for cid in reg:
        if cid.endswith(('-ZARA','-BASIANI','-TARAIN','-BEZIERS','-ZHONGXINGFU','-LASNAVAS','-MURET','-BOUVINES')):
            reg[cid]['nama'] = reg[cid]['nama'].replace(' taktis', ' zoom-state/taktis')

    hitung = collections.Counter(); kanvas_hitung = collections.Counter()
    legenda_baris = []
    for r in rows:
        kode = r['kode']; mt = r['mt']; pb = mt['peta_baru']
        lama = pb['tingkat_zoom']
        if kode in PERANG:
            tingkat = 'perang'; kanvas_id = PERANG[kode]
            pb['alasan_detail'] = (pb['alasan_detail'] +
              ' | baris kontak: turun zoom perang ±80km, blok volume bergerak '
              'langsung tanpa panah, X saat kontak')
        else:
            tingkat = lama; kanvas_id = pb['kanvas']['id']
        pb['tingkat_zoom'] = tingkat
        pb['kanvas'] = dict(id=kanvas_id, **copy.deepcopy(reg[kanvas_id]))
        pb['terrain'] = TERRAIN[tingkat]
        pb['border_provinsi'] = BORDER[tingkat]
        pb['wilayah'] = copy.deepcopy(WILAYAH)
        pb['gate'] = list(GATE)
        pb['transisi_kamera'] = pb['transisi_kamera'].replace(
            'detail terrain+ikon fade-in', 'detail terrain+simbol cakram/perisai fade-in')
        if tingkat == 'perang':
            pb['transisi_kamera'] = ('zoom-in menerus region/taktis→perang ±80km di dalam '
              'jeda/offset existing sebelum kontak; panah pendekatan berhenti di '
              'zoom sebelumnya, blok mengambil alih gerak; zoom-out sesudah kontak')

        # ---- simbol ----
        simbol_baru = []
        for s in pb.get('simbol') or []:
            s = dict(s); peran = s.get('peran')
            ikon = (s.pop('ikon_png', None) or '').split('/')[-1]
            if peran == 'celah-gunung':
                continue  # glyph gunung dicabut; hillshade menunjukkan celah
            if peran == 'tempat-aktif':
                s['simbol_cakram_geometrik'] = CAKRAM.get(ikon, 'cakram geometrik kota/menara')
                if s.get('ibu_kota_bintang_emas_kode'):
                    s['simbol_cakram_geometrik'] += ' + bintang emas ibu kota'
            elif peran == 'pasukan-darat':
                if tingkat == 'perang':
                    s['peran'] = 'blok-volume-perang'
                    s['bentuk'] = ('blok kotak-kotak kecil warna pihak melambangkan volume '
                      '(1 blok = 1 kompi, kekuatan relatif, legenda menyebut skala), '
                      'bergerak langsung ease in-out tanpa panah, garis depan menghadap '
                      'lawan/kota, blok kontak menempel dekat X; ' + KEPALA_C +
                      ' di kepala formasi')
                else:
                    s['peran'] = 'perisai-kepala-posisi-grup'
                    s['bentuk'] = ('regional/taktis: SATU simbol posisi unit/grup per '
                      'komandan (bukan banyak blok), ukuran dikecilkan menyesuaikan '
                      'skala regional (±36×46px [T]); ' + KEPALA_C +
                      '; gerak jarak jauh = ' + PANAH_V17)
            elif peran == 'formasi-kepungan':
                if tingkat == 'perang':
                    s['peran'] = 'blok-volume-kepungan-perang'
                    s['bentuk'] = ('blok kotak volume warna pihak mengepung menghadap '
                      'kastel/kota, bergerak langsung tanpa panah, blok terdepan '
                      'menempel dekat X saat kontak; ' + KEPALA_C + ' di kepala formasi')
                else:
                    s['peran'] = 'kepungan-taktis'
                    s['bentuk'] = ('cincin kepungan tipis menghadap kastel/kota + satu '
                      + KEPALA_C + ' posisi grup pengepung; blok volume hanya di '
                      'zoom perang; kota menyerah tanpa kepungan/X')
            elif peran == 'armada/token-bergerak':
                if tingkat == 'perang':
                    s['peran'] = 'kapal-cog-perang'
                    s['bentuk'] = ('logo kapal cog layar persegi bergerak dekat/lambat '
                      'menempel tembok/sasaran tanpa panah; X merah polos tanpa '
                      'border putih saat kontak')
                else:
                    s['peran'] = 'panah-armada-logo-cog'
                    s['bentuk'] = ('jarak jauh: ' + PANAH_V17 + ' saja yang tumbuh; '
                      'objek kapal TIDAK melaju cepat — logo kapal cog diam di '
                      'pelabuhan asal/ujung panah atau hilang (min 32px, ideal 44px)')
            elif peran == 'token-darat-bergerak':
                s['bentuk'] = ('regional: ' + PANAH_V17 + ' / garis berwarna yang '
                  'tumbuh; objek kecil (pengungsi/utusan/tawanan) lambat di ujung, '
                  'tidak melaju cepat jarak jauh' +
                  ('; di frame perang blok tawanan bergerak langsung, panah hanya '
                   'sesudah zoom-out region' if tingkat == 'perang' else ''))
            elif peran == 'tanda-pertempuran':
                s['bentuk'] = ('logo tempur ✕ merah polos TANPA border/halo putih, '
                  'muncul hanya saat blok bertemu/menyentuh sasaran (tidak '
                  'sebelumnya, bukan penanda arah), blok kontak menempel dekat X '
                  '(±18px dari pusat); kota menyerah/kepungan tanpa kontak tanpa X')
            elif peran == 'utusan':
                s['simbol_cakram_geometrik'] = CAKRAM['utusan.png']
                s['bentuk'] = ('cakram utusan di titik berangkat/tiba; garis putus-putus '
                  'spline bukan terakota armada; nama tanpa garis penunjuk')
            elif peran == 'pin-denyut-tujuan':
                s['bentuk'] = 'tanpa garis/panah (<180px di frame ini): pin berdenyut + cincin; panah v17 hanya bila frame region membuat jalur ≥180px'
            simbol_baru.append(s)
        pb['simbol'] = simbol_baru

        # ---- garis smooth ----
        for g in pb.get('garis_smooth') or []:
            if g.get('jenis') == 'sungai-Seine':
                continue
            if 'spline' in g:
                g['spline'] = g['spline'].replace('overlay 2x LANCZOS antialias',
                    'overlay supersample 3x LANCZOS antialias')
                g['panah_v17'] = PANAH_V17
                if tingkat == 'perang':
                    g['hanya_sebelum_zoom_perang'] = True
                    g['catatan_perang'] = ('panah pendekatan hanya di zoom region/taktis '
                      'sebelum zoom-in; di frame perang tanpa panah, blok bergerak langsung')

        # ---- gerak ringkas per baris ----
        ada_rute = bool(mt.get('rute'))
        if tingkat == 'perang':
            gerak = 'perang: blok volume bergerak langsung tanpa panah; X polos tanpa border saat kontak, blok dekat X'
        elif ada_rute:
            gerak = 'regional/jarak jauh: ' + PANAH_V17 + '; satu perisai C per komandan, tanpa blok volume, kapal cog tidak melaju'
        else:
            gerak = 'tanpa perpindahan: simbol cakram/perisai C diam, kamera pan/push mengikuti subjek'
        pb['aturan_20261214'] = {
            'tingkat_zoom': tingkat,
            'gerak': gerak,
            'kepala': KEPALA_C,
            'simbol': 'set cakram geometrik (kastel/kota/bintang emas ibu kota/jangkar/cog/✕ polos)',
            'wilayah': 'semua terwarnai+terlabel, latar 0,16 redup vs event 0,38 bold, arsir vasal/sengketa',
            'palet': 'palet tunggal palet_peta.py + grade_wash()',
            'label_empire': 'HRE bila ruang sempit',
        }

        # ---- legenda: nama jenis mengikuti aturan baru ----
        leg = pb.get('legenda')
        if leg:
            peta_leg = {'armada/token-bergerak': 'panah-armada-logo-cog',
                        'pasukan-darat': 'perisai-kepala-posisi-grup',
                        'formasi-kepungan': 'kepungan-taktis',
                        'token-darat-bergerak': 'panah-perpindahan'}
            baris_leg = [peta_leg.get(x, x) for x in leg.get('baris', [])
                         if x != 'celah-gunung']
            if baris_leg:
                leg['baris'] = baris_leg
                legenda_baris.append((kode, baris_leg))
            else:
                pb['legenda'] = None  # celah-gunung: glyph dicabut

        hitung[tingkat] += 1; kanvas_hitung[kanvas_id] += 1

    hash_sesudah = timing_hash(rows)
    assert hash_sebelum == hash_sesudah, 'timing berubah!'

    d['versi_rencana'] = d['versi_rencana'] + '+aturan-20261214-0213'
    d['aturan']['panah'] = ('regional/jarak jauh panah v17 kepala menyambung (inti 5→8, '
      'kepala 34×28, outline tipis) ≥180px atau pin denyut; zoom perang TANPA '
      'panah (blok bergerak, X polos tanpa border saat kontak); rute laut waypoint + gate darat 0')
    d['aturan']['simbol'] = ('cakram geometrik + logo kapal cog; kepala perisai C datar '
      'nama menempel tanpa garis penunjuk; regional satu perisai per komandan, '
      'blok volume hanya perang')
    d['aturan']['wilayah'] = ('semua wilayah frame terwarnai+terlabel, latar 0,16 vs '
      'event 0,38, arsir vasal/sengketa, palet tunggal palet_peta.py, HRE bila sempit')
    d['revisi_aturan_20261214'] = {
        'tanggal': '2026-12-14 02:13 WIB',
        'perintah': 'Skipper: shot plan juga (paralel, reviewer terakhir besok pagi)',
        'sumber_aturan': 'skill map-timeline v0.3.14 L33 + vonis 02:03 cog/perang, 02:07 X tanpa border, 02:08 HRE, 02:12 kepala panah menyambung',
        'hierarki_zoom': 'dunia → region → zoom-state/taktis → perang ±60–100km, dipilih per event',
        'perang_baris': sorted(PERANG),
        'timing_vo_naskah_berubah': False,
        'hash_teks_offset_vo_jeda': hash_sesudah,
        'cadangan': os.path.basename(BAK),
    }
    per_blok = {}
    for r in rows:
        k = f"{r['blok_nomor']}. {r['blok']}"
        per_blok.setdefault(k, collections.Counter())[r['mt']['peta_baru']['tingkat_zoom']] += 1
    d['validasi_aturan_20261214'] = {
        'baris': len(rows),
        'tingkat_zoom': dict(hitung),
        'kanvas': dict(kanvas_hitung),
        'legenda_tampil': len(legenda_baris),
        'legenda': legenda_baris,
        'per_blok': {k: dict(v) for k, v in per_blok.items()},
        'semua_baris_bertanda': all('aturan_20261214' in r['mt']['peta_baru'] for r in rows),
        'hash_teks_offset_vo_jeda': hash_sesudah,
        'timing_berubah': False,
    }
    # validasi lama peta_baru disinkronkan tingkat/kanvasnya
    if 'validasi_peta_baru' in d:
        d['validasi_peta_baru']['tingkat_zoom'] = dict(hitung)
        d['validasi_peta_baru']['kanvas'] = dict(kanvas_hitung)
        d['validasi_peta_baru']['legenda_tampil'] = len(legenda_baris)
    if 'revisi_peta_baru' in d:
        d['revisi_peta_baru']['hierarki_zoom'] = ('dunia → region → zoom-state/taktis → '
          'perang ±60–100km; dipilih per event (diperbarui revisi_aturan_20261214)')
        d['revisi_peta_baru']['ikon'] = ('set cakram geometrik + logo kapal cog + perisai '
          'kepala C datar (menggantikan ikon ukiran; lihat revisi_aturan_20261214)')

    tmp = PLAN + '.tmp-aturan'
    with open(tmp, 'w') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    os.replace(tmp, PLAN)
    print('baris', len(rows), 'zoom', dict(hitung))
    print('kanvas perang', {k: kanvas_hitung[k] for k in KANVAS_PERANG})
    print('legenda', legenda_baris)
    print('hash timing', hash_sesudah, 'berubah', hash_sebelum != hash_sesudah)

if __name__ == '__main__':
    main()
