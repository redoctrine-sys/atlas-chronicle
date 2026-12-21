#!/usr/bin/env python3
"""Tata ulang shot_plan.json mengikuti peta baru (Skipper, 2026-12-14).

Menambah mt.peta_baru per baris: tingkat zoom (dunia/region/zoom-state
taktis dipilih per event tergantung detail kebutuhan), kanvas, simbol ikon
PNG ukiran, terrain/topografi sumber open source termasking, border
provinsi Cliopatria, garis smooth spline, legenda saat dibutuhkan, dan
transisi kamera. TIDAK mengubah teks naskah, offset, VO, atau jeda.
"""
import json, hashlib, collections, os, shutil

BASE = os.path.expanduser('~/workspace/produksi-1204')
PLAN = os.path.join(BASE, 'shot_plan.json')
BAK = PLAN + '.bak-pre-peta-baru-20261214'

KANVAS = {
 'DUNIA': dict(nama='Peta dunia v4', frame_km=None, kanvas_km=None,
   status='ada', sumber='Cliopatria polity tahun event + NE 10m pantai + relief SR_50M/ETOPO 2022'),
 'R1': dict(nama='Inggris–Prancis utara', frame_km={'lebar':1500,'tinggi':730},
   kanvas_km={'lebar':2100,'tinggi':1181}, status='ada (kanvas 2100km)',
   sumber='Cliopatria 1199–1215 + NE 10m + DEM GLO-30/terrarium Seine'),
 'R1-SEINE': dict(nama='Seine–Normandia taktis', frame_km={'lebar':440,'tinggi':214},
   kanvas_km={'lebar':1100,'tinggi':618}, status='ada (kanvas 1100km 2c; tajam s.d. frame ±370km)',
   sumber='Cliopatria + NE 10m + DEM terrarium/GLO-30 lembah Seine; Seine centerline NE rivers spline'),
 'R2': dict(nama='Prancis selatan–Iberia', frame_km={'lebar':1500,'tinggi':730},
   kanvas_km={'lebar':2100,'tinggi':1181}, status='perlu-render',
   sumber='Cliopatria + NE 10m + Copernicus GLO-30'),
 'R3': dict(nama='Adriatik–Aegea–Mesir', frame_km={'lebar':2800,'tinggi':1363},
   kanvas_km={'lebar':3920,'tinggi':2205}, status='perlu-render (frame armada 2100km ada sbg R3 utara uji)',
   sumber='Cliopatria + NE 10m + GLO-30/ETOPO laut'),
 'R4': dict(nama='Laut Hitam–Kaukasus', frame_km={'lebar':2200,'tinggi':1071},
   kanvas_km={'lebar':3080,'tinggi':1733}, status='perlu-render',
   sumber='Cliopatria + NE 10m + GLO-30 Kaukasus'),
 'R5': dict(nama='Khurasan–India', frame_km={'lebar':3800,'tinggi':1850},
   kanvas_km={'lebar':5320,'tinggi':2993}, status='perlu-render',
   sumber='Cliopatria + NE 10m + GLO-30 Hindu Kush/Gangga'),
 'R6': dict(nama='Stepa–China', frame_km={'lebar':4500,'tinggi':2191},
   kanvas_km={'lebar':6300,'tinggi':3544}, status='perlu-render',
   sumber='Cliopatria + NE 10m + GLO-30; Huang He alur modern dicatat, cek sejarah 1194'),
 'R7': dict(nama='Selat–Thrace taktis', frame_km={'lebar':600,'tinggi':292},
   kanvas_km={'lebar':900,'tinggi':506}, status='ada (contoh 600km)',
   sumber='Cliopatria + NE 10m + GLO-30/ETOPO selat'),
}
# Inset taktis baru: hanya event kepungan/pertempuran yang detailnya
# tidak terbaca di frame region. Status perlu-render, bukan dianggap ada.
INSET = {
 'R3-ZARA': ('Pesisir Zara taktis', 500), 'R4-BASIANI': ('Basiani–Kaukasus taktis', 500),
 'R5-TARAIN': ('Tarain–Delhi taktis', 500), 'R2-BEZIERS': ('Languedoc–Béziers taktis', 500),
 'R6-ZHONGXINGFU': ('Zhongxingfu–Xia taktis', 500), 'R2-LASNAVAS': ('Sierra Morena–Las Navas taktis', 500),
 'R2-MURET': ('Toulouse–Muret taktis', 450), 'R1-BOUVINES': ('Flanders–Bouvines taktis', 450),
}
for k,(nama,lebar) in INSET.items():
    KANVAS[k] = dict(nama=nama, frame_km={'lebar':lebar,'tinggi':round(lebar*0.487)},
        kanvas_km={'lebar':round(lebar*1.4),'tinggi':round(lebar*1.4*0.5625)},
        status='perlu-render (inset taktis baru)',
        sumber='Cliopatria sub-polity tahun event + NE 10m + Copernicus GLO-30 hillshade termasking darat')

# Baris taktis: kode -> (kanvas, jenis event, alasan detail)
TAKTIS = {}
def tak(kodes, kanvas, jenis, alasan):
    for c in kodes: TAKTIS[c] = (kanvas, jenis, alasan)
tak(['V076','V077','V078','V079','V080','V080·2','V080·3','V106'],
    'R1-SEINE','kepungan/jatuh kota','Rouen–Gaillard hanya 27px di frame 1500km; cincin+pelat+kepungan butuh frame 430–440km')
tak(['V040','V091','V092','V093','V094','V095','V096','OB2'],
    'R7','serangan tembok laut','tembok laut + armada + pengungsi tidak terbaca di R3; R7 600km')
tak(['V137a','V138','V140','V141','V144'],
    'R7','pertempuran Adrianople','tiga ketuk Adrianople + Thrace butuh skala Selat–Thrace')
tak(['PF11·2','OB1'],'R3-ZARA','jatuh kota','Zara jatuh + salib di tembok: detail kota, bukan perpindahan region')
tak(['T3'],'R4-BASIANI','pertempuran Basiani','pasukan Rum datang lalu pecah: tiga ketuk butuh inset Kaukasus')
tak(['I2','I2·2','I2·3'],'R5-TARAIN','pertempuran Tarain 1191/1192','peta sama dua kali kalah lalu menang (L26): inset Tarain–Delhi')
tak(['V206','V207','OB5'],'R2-BEZIERS','jatuh kota/massacre','Béziers diambil: detail kota; urutan menyerah sesudahnya kembali region')
tak(['V200'],'R6-ZHONGXINGFU','kepungan ibu kota Xia','kepungan berbulan-bulan + bendungan sungai: detail ibu kota')
tak(['A2'],'R2-LASNAVAS','pertempuran Las Navas','koalisi raja Kristen vs Almohad: tiga ketuk inset Sierra Morena')
tak(['A4'],'R2-MURET','pertempuran Muret','pasukan lebih kecil merout host Peter: inset Toulouse')
tak(['V107'],'R1-SEINE','kota menyerah','Rouen menyerah di kanvas Seine yang sama; tanpa formasi kepungan/tanda pertempuran')
tak(['F4·3'],'R1-BOUVINES','pertempuran Bouvines','tekanan utara–selatan gagal (L26): inset Flanders')

KASTEL = {'Château Gaillard','Zara','Béziers','Mirebeau','Otrar','Zhongxingfu'}
PELABUHAN = {'Venice','Portsmouth','Constantinople','Zara'}
IBUKOTA = {'Constantinople','Paris','Delhi','Jerusalem','Rome','Zhongdu','Kaifeng','Samarkand','Lahore'}
# nama wilayah/konsep: bukan ikon kota, cukup label+wash
WILAYAH = {'France','Normandy','England','Egypt','India','China','Song','Jin','Xia','steppe',
 'Caucasus','Georgia','Khwarezm','Bulgaria','Thrace','Anjou','Poitou','Aragon','Nicaea',
 "Richard's lands",'Latin','BYZANTIUM','ENGLAND','NORMANDY','FRANCE','ANGEVIN','ANJOU','NICAEA','LATIN'}

AKTIF_OVERRIDE = {'A2':'Las Navas de Tolosa','A4':'Muret','T3':'Basiani','I2':'Tarain',
 'I2·2':'Tarain','I2·3':'Tarain','F4·3':'Bouvines','V200':'Zhongxingfu','V206':'Béziers'}
TOKEN_LAUT = {'PF11·2','V091','V149b·2','MC4'}  # sisanya titik-bergerak = token darat/pengungsi/utusan

def ikon_untuk(nama, kode):
    if nama in KASTEL: return 'ikon-peta-ukiran/kastel.png'
    if nama in PELABUHAN and kode not in ('V093','V094'): return 'ikon-peta-ukiran/pelabuhan.png'
    return 'ikon-peta-ukiran/kota.png'

TERRAIN = {
 'dunia': 'relief SR_50M/ETOPO 2022 alpha rendah di bawah wash; mask darat NE 10m; tanpa glyph, tanpa border provinsi',
 'region': 'hillshade Copernicus GLO-30 (cadangan NASADEM/SRTM) di bawah wash pihak, mask ∩ darat NE 10m, redup di sekitar tempat aktif/pita/label; sungai besar NE 10m rivers kurva spline bersumber; hutan/rawa modern TIDAK diklaim sbg 1204',
 'taktis': 'hillshade DEM rapat (GLO-30; Seine: terrarium/GLO-30) + terrain ilustrasi detail mengikuti relief asli, mask darat + kondisi elevasi; sungai detail NE rivers/HydroRIVERS bila NE kurang; glyph gunung PNG ukiran hanya di celah/pegunungan bersumber DEM, pohon/rawa tanpa sumber 1204 tidak dipakai',
}
BORDER = {
 'dunia': 'border polity Cliopatria tahun event saja; provinsi tidak tampil',
 'region': 'border polity Cliopatria tahun event (garis bersama dihaluskan sekali) + border provinsi sub-polity tipis HANYA yang statusnya beda dari agregat atau berpindah tangan di layar; label hanya provinsi yang dibahas; daftar final + status di tabel gate L28 sebelum render',
 'taktis': 'border provinsi/kadipaten Cliopatria tahun event garis tinta tipis di bawah border pihak; yang tidak pasti putus-putus/arsir (L28); batas modern dilarang',
}
GARIS_SPLINE = ('Catmull-Rom sentripetal melewati waypoint, resample arc-length 2px, '
  'kepala interpolasi persis + tangen spline, profil trapesium (aksel 15%, desel 20%; '
  'panah pendek <2dtk ease-out cubic), overlay 2x LANCZOS antialias, satu jam easing '
  'kamera/garis/token; gate: belok antar-sampel <6°, perubahan kecepatan kepala <12%/frame')

def main():
    if not os.path.exists(BAK):
        shutil.copyfile(PLAN, BAK)
    d = json.load(open(PLAN))
    rows = d['baris']
    # bukti timing/teks tidak berubah
    sig = json.dumps([(r['kode'],r['teks'],r['offset_dtk'],r['vo'],
                       r['jeda_sesudah_dtk'],r['rincian_jeda']) for r in rows],
                     ensure_ascii=False, sort_keys=True)
    hash_timing = hashlib.sha256(sig.encode()).hexdigest()

    legenda_per_babak = {}   # babak -> set jenis simbol sudah dikenalkan
    antre_legenda = []       # (babak, [baris legenda]) menunggu baris tanpa panel
    prev = None
    for r in rows:
        mt = r['mt']; kode = r['kode']; region = mt['region']
        if kode in TAKTIS:
            kanvas_id, jenis_event, alasan = TAKTIS[kode]
            tingkat = 'zoom-state-taktis'
        elif region == 'DUNIA':
            kanvas_id, jenis_event = 'DUNIA', 'konteks dunia/janji prolog'
            tingkat = 'dunia'
            alasan = 'penonton butuh orientasi dunia, bukan detail tempat'
        elif region == 'R7':
            kanvas_id, jenis_event = 'R7', 'wilayah Selat–Thrace'
            tingkat = 'zoom-state-taktis'
            alasan = 'kanvas Selat–Thrace 600km memang skala terdekat; detail kota/selat'
        else:
            kanvas_id = region
            tingkat = 'region'
            jenis_event = 'perpindahan/wilayah berubah/konteks family'
            alasan = 'cukup terbaca di frame region; tidak turun taktis tanpa kebutuhan detail'
        kanvas = KANVAS[kanvas_id]

        # --- simbol ---
        kota = [c for c in mt['label_frame']['kota']]
        pin_nama = [p['nama'] for p in mt['pin']]
        rute = mt['rute']
        aktif_nama = AKTIF_OVERRIDE.get(kode)
        if not aktif_nama:
            for c in kota + pin_nama + [x['ke'] for x in rute]:
                if c not in WILAYAH:
                    aktif_nama = c; break
        simbol = []
        if aktif_nama:
            simbol.append(dict(peran='tempat-aktif', nama=aktif_nama,
                ikon_png=ikon_untuk(aktif_nama, kode), ukuran_px='44–64',
                cincin='krem tepi gelap, mengembang sekali saat nama disebut, pelat nama saja ≤0,3dtk dari kata VO',
                ibu_kota_bintang_emas_kode=(aktif_nama in IBUKOTA)))
        for c in kota + pin_nama:
            if c != aktif_nama and c not in WILAYAH:
                simbol.append(dict(peran='pin-pasif', nama=c, ikon_png=None,
                    ukuran_px='≥24', cincin=None))
        for x in rute:
            jenis = x['jenis']
            if jenis == 'darat-penuh':
                simbol.append(dict(peran='pasukan-darat', nama=f"{x['dari']}→{x['ke']}",
                    ikon_png=None, bentuk='pita kurva kode pangkal tipis 6–8px kepala 32–36px warna pihak tepi krem+tinta (bukan PNG jadi)'))
            elif jenis == 'titik-bergerak' and kode in TOKEN_LAUT:
                simbol.append(dict(peran='armada/token-bergerak', nama=f"{x['dari']}→{x['ke']}",
                    ikon_png='ikon-peta-ukiran/kapal.png', bentuk='maks 3 token kapal di atas garis rute; berhenti di belakang kepala/pin tujuan'))
            elif jenis == 'titik-bergerak':
                simbol.append(dict(peran='token-darat-bergerak', nama=f"{x['dari']}→{x['ke']}",
                    ikon_png=None, bentuk='titik/panji kecil bergerak di atas garis spline; bukan kapal'))
            elif 'utusan' in jenis:
                simbol.append(dict(peran='utusan', nama=f"{x['dari']}→{x['ke']}",
                    ikon_png='ikon-peta-ukiran/utusan.png', bentuk='ikon di titik berangkat/tiba saja; garis putus-putus spline bukan terakota armada'))
            elif jenis == 'pin-denyut':
                simbol.append(dict(peran='pin-denyut-tujuan', nama=x['ke'], ikon_png=None,
                    bentuk='tanpa garis/pita (<180px): pin berdenyut + cakram pendek bila ada'))
        if tingkat == 'zoom-state-taktis' and ('kepungan' in jenis_event or kode in ('V078','V200')):
            simbol.append(dict(peran='formasi-kepungan', nama=aktif_nama, ikon_png=None,
                bentuk='setengah lingkar 4–6 kelompok tombak/perisai kode semua menghadap kastel/kota; tepi luar ≤ jarak pin tetangga−20px'))
        if kode in ('X3','A3'):
            simbol.append(dict(peran='celah-gunung', nama='celah pegunungan' if kode=='X3' else 'Pyrenees',
                ikon_png='ikon-peta-ukiran/gunung.png', bentuk='hanya di celah bersumber DEM; bukan dekorasi terrain'))
        # tanda pertempuran: X merah kode, bukan bintang emas (L31)
        if tingkat == 'zoom-state-taktis' and 'pertempuran' in jenis_event:
            simbol.append(dict(peran='tanda-pertempuran', nama=aktif_nama, ikon_png=None,
                bentuk='✕ merah kode hanya pertempuran dinarasikan; kota menyerah/kepungan tanpa tanda ini'))

        # --- garis ---
        garis = []
        for x in rute:
            if x['jenis'] == 'pin-denyut':
                garis.append(dict(dari=x['dari'], ke=x['ke'], jenis=x['jenis'],
                    perlakuan='tanpa garis (<180px), pin denyut saja'))
            else:
                g = dict(dari=x['dari'], ke=x['ke'], jenis=x['jenis'], spline=GARIS_SPLINE)
                if 'laut' in x['jenis'] or x['jenis'] == 'titik-bergerak':
                    g['gate'] = 'gate laut L28 diulang pada sampel spline + setengah lebar pita/ikon: sampel darat = 0 kecuali radius pelabuhan ujung tertulis'
                garis.append(g)
        if kanvas_id == 'R1-SEINE':
            garis.append(dict(dari='Paris', ke='Rouen', jenis='sungai-Seine',
                perlakuan='Seine menyala menuju kota aktif sebelum cincin; centerline NE rivers kurva spline bersumber, bukan titik manual; maks 1 label sungai'))

        # --- legenda saat dibutuhkan ---
        babak = r['babak']
        dikenal = legenda_per_babak.setdefault('SEMUA', set())
        jenis_simbol = []
        for s in simbol:
            j = s['peran']
            if j not in dikenal and j not in ('pin-pasif','pin-denyut-tujuan'):
                jenis_simbol.append(j)
        legenda = None
        if jenis_simbol:
            antre_legenda.append(('SEMUA', jenis_simbol))
            dikenal.update(jenis_simbol)
        # tampilkan antrean legenda babak ini di baris tanpa panel/kartu
        panel_sibuk = bool(mt.get('panel') or mt.get('panel_aktif'))
        if antre_legenda and not panel_sibuk:
            antre_babak = [a for a in antre_legenda if a[0] == 'SEMUA']
            if antre_babak:
                baris_leg = []
                for _, js in antre_babak:
                    baris_leg.extend(js)
                legenda = dict(tampil=True, baris=baris_leg[:3],
                    durasi_dtk='2,5–3,5', posisi='pojok kiri bawah',
                    aturan='hanya pengenalan pertama jenis simbol ini di film, maks 3 baris, tidak bersamaan panel/kartu/tirai; warna pihak tidak masuk legenda')
                antre_legenda = [a for a in antre_legenda if a[0] != 'SEMUA']

        # --- transisi kamera ---
        if prev is None:
            transisi = 'buka dunia utuh; perubahan pertama terlihat sebelum detik ke-5'
        elif prev['kanvas'] == kanvas_id and prev['tingkat'] == tingkat:
            transisi = 'tahan kanvas; pan/push kecil mengikuti subjek/ujung garis (kamera existing tidak digeser timing-nya)'
        elif prev['tingkat'] == 'region' and tingkat == 'zoom-state-taktis':
            transisi = 'zoom-in menerus region→taktis 1,6–2,4dtk di dalam jeda/offset existing; detail terrain+ikon fade-in sesudah kamera berhenti; denyut tujuan 0,5dtk sebelum bergerak bila terpilih'
        elif prev['tingkat'] == 'zoom-state-taktis' and tingkat == 'region':
            transisi = 'zoom-out menerus taktis→region 1,6–2,4dtk; detail taktis fade-out, wash region mengambil alih'
        elif tingkat == 'dunia' or prev['tingkat'] == 'dunia':
            transisi = 'keluar/masuk lewat dunia (jauh: keluar 1,4 + tahan 1,0 + masuk 1,6dtk) sesuai kamera existing; crossfade 10 frame saat zoom inset'
        else:
            transisi = 'pindah region tetangga/jauh sesuai kamera existing (tetangga 2,4dtk; jauh lewat dunia 4,0dtk); VO tidak digeser'

        mt['peta_baru'] = dict(
            tingkat_zoom=tingkat, jenis_event=jenis_event, alasan_detail=alasan,
            kanvas=dict(id=kanvas_id, **kanvas),
            simbol=simbol, terrain=TERRAIN[tingkat if tingkat!='zoom-state-taktis' else 'taktis'],
            border_provinsi=BORDER[tingkat if tingkat!='zoom-state-taktis' else 'taktis'],
            garis_smooth=garis, legenda=legenda, transisi_kamera=transisi,
            gate=['L28 warna+monoton+gate laut','L29 simbol ≤0,3dtk/tabrak/ikon ≥40 pin ≥24',
                  'L30 pita/kepungan/garis halus','L31 satu bentuk satu arti/kontras tepi ≥3:1',
                  'L32 ikon PNG satu keluarga/terrain bersumber/border garis bersama'])
        prev = dict(kanvas=kanvas_id, tingkat=tingkat)

    # legenda yang masih antre di akhir babak: catat, jangan paksa tampil
    sisa_legenda = [dict(babak=b, jenis=js) for b, js in antre_legenda]

    cnt_zoom = collections.Counter(r['mt']['peta_baru']['tingkat_zoom'] for r in rows)
    cnt_kanvas = collections.Counter(r['mt']['peta_baru']['kanvas']['id'] for r in rows)
    cnt_legenda = sum(1 for r in rows if r['mt']['peta_baru']['legenda'])
    per_blok = {}
    for r in rows:
        k = f"{r['blok_nomor']}. {r['blok']}"
        e = per_blok.setdefault(k, collections.Counter())
        e[r['mt']['peta_baru']['tingkat_zoom']] += 1
        e['kanvas:'+r['mt']['peta_baru']['kanvas']['id']] += 1

    d['revisi_peta_baru'] = dict(
        tanggal='2026-12-14', perintah='Skipper: shot plan ditata ulang karena peta baru',
        hierarki_zoom='dunia → region → zoom-state/taktis; dipilih per event tergantung detail kebutuhan, tidak semua event turun taktis',
        ikon='ikon-peta-ukiran/ PNG transparan satu keluarga ukiran (kastel/kota/pelabuhan/kapal/utusan/gunung); pita/rute/cincin/kepungan tetap kode; pertempuran ✕ merah, ibu kota bintang emas kode (L31, bukan PNG mahkota/bintang-pertempuran)',
        terrain='topografi sumber open source termasking: Cliopatria administratif tahun event, NE 10m pantai/sungai, Copernicus GLO-30/NASADEM hillshade, ETOPO/SR_50M dunia (sumber-opensource-peta-20261214.md)',
        border='border provinsi sub-polity Cliopatria hanya status beda/berpindah, label yang dibahas saja',
        garis='spline Catmull-Rom smooth + gate laut sesudah smoothing (referensi-garis-rute-smooth-20261214.md)',
        legenda='saat dibutuhkan: pengenalan pertama jenis simbol di film, maks 3 baris, 2,5–3,5dtk, tidak bersamaan panel/kartu/tirai',
        timing_vo_naskah_berubah=False, hash_teks_offset_vo_jeda=hash_timing,
        cadangan='shot_plan.json.bak-pre-peta-baru-20261214')
    d['kanvas_registry_peta_baru'] = KANVAS
    d['validasi_peta_baru'] = dict(
        baris=len(rows), tingkat_zoom=dict(cnt_zoom), kanvas=dict(cnt_kanvas),
        legenda_tampil=cnt_legenda, legenda_antre_tidak_terpaksa=sisa_legenda,
        per_blok={k: dict(v) for k, v in per_blok.items()},
        semua_baris_bertanda=all('peta_baru' in r['mt'] for r in rows),
        hash_teks_offset_vo_jeda=hash_timing)

    with open(PLAN, 'w') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    print(json.dumps(d['validasi_peta_baru'], ensure_ascii=False, indent=1))

if __name__ == '__main__':
    main()
