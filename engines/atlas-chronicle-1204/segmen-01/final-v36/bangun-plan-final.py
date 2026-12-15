#!/usr/bin/env python3
"""Plan final S1 v3.6 dari plan uji-v36 (izin Skipper 2026-12-12 23:56).
1. Sisip SH007A V007a Song/Jin (wash Song di kata 'Song China' +1,404 dtk
   terukur jeda frasa; Jin border+label baked saja; pin F nyala).
2. Jeda napas pra-VO 1,2 dtk lompat_narasi SH005/SH006/SH007/SH010:
   kamera+wash mulai tepat t_mulai_s, gerak kamera 1,065 selesai saat
   panel masuk (t_mulai+1,065), VO/panel/subtitle/slap geser +1,2.
3. SH013 wash barat->timur mengikuti V013: Angevin->Byzantine->Ayyubid
   ->Mongol->Southern Song, sapuan 0,45 dtk berurutan mulai kata 'watch'
   (+3,642), Song menyala ~kata China. mt.wash list (builder beku).
4. nama_wajib nama utama disebut VO yang dirancang tampil (dinamis/tag).
   Sebutan sambil lalu berkeputusan sembunyi (Jerusalem SH014/SH016)
   dan nama baked (Byzantine/Angevin/Southern Song/Great Jin di luar
   SH007A) tidak dimasukkan: gerbang hanya mengukur dinamis/tag.
Label dinamis: Jerusalem SH016 tampil=false; SH020 spec_x/y eksplisit
(2677,920) tenggara wash Ayyubid/Arabia; (2677,716) beririsan kotak Ayyubid -> keduanya sembunyi S1 0/215, bersih panel ev_012 (regresi zoom 2,2).
"""
import copy, hashlib, json
from pathlib import Path
SEG=Path('../../segmen-01')
UJI=SEG/'uji-v36'; FIN=SEG/'final-v36'
JEDA_SHOT={'SH005','SH006','SH007','SH010'}
SONG_SLOT=round(4.662+0.637,3)
NAMA={
 'SH001':[{'nama':'Constantinople','jenis':'tag','tag':'CONSTANTINOPLE'}],
 'SH002':[{'nama':'Venice','jenis':'dinamis','polity':'Republic of Venice'}],
 'SH005':[{'nama':'Constantinople','jenis':'tag','tag':'CONSTANTINOPLE'}],
 'SH006':[{'nama':'Normandy','jenis':'tag','tag':'NORMANDY'}],
 'SH007':[{'nama':'the steppe','jenis':'tag','tag':'THE STEPPE'}],
 'SH007A':[{'nama':'Song China','jenis':'tag','tag':'SONG CHINA'}],
 # Jin: label baked 'Great Jin' + border, tak terukur gerbang dinamis/tag
 'SH010':[{'nama':'Fustat','jenis':'tag','tag':'FUSTAT'}],
 'SH015':[{'nama':'Egypt','jenis':'tag','tag':'FUSTAT'},
          {'nama':'Ayyubid Sultanate','jenis':'dinamis','polity':'Ayyubid Sultanate'}],
 'SH016':[{'nama':'Egypt','jenis':'tag','tag':'FUSTAT'},
          {'nama':'Ayyubid Sultanate','jenis':'dinamis','polity':'Ayyubid Sultanate'}],
 'SH020':[{'nama':'Kingdom of Jerusalem','jenis':'dinamis','polity':'Kingdom of Jerusalem'}],
 'SH025':[{'nama':'Écry','jenis':'tag','tag':'ÉCRY'},
          {'nama':'France','jenis':'dinamis','polity':'Kingdom of France'}],
 'SH026':[{'nama':'Venice','jenis':'dinamis','polity':'Republic of Venice'}],
 'SH027':[{'nama':'Venice','jenis':'dinamis','polity':'Republic of Venice'}],
}
def geser_kunci(obj,delta,kunci):
    if isinstance(obj,dict):
        for k,v in obj.items():
            if k in kunci and isinstance(v,(int,float)): obj[k]=round(v+delta,3)
            else: geser_kunci(v,delta,kunci)
    elif isinstance(obj,list):
        for v in obj: geser_kunci(v,delta,kunci)

plan=json.loads((UJI/'shot-plan-segmen-01-uji-v36.json').read_text())
indeks=json.loads(Path('../../peta/garis-v4/indeks.json').read_text())['polities']
neighbors={s:v.get('neighbors',[]) for s,v in indeks.items()}

# --- sisip SH007A (klon SH008)
sh008=[s for s in plan['shots'] if s['id']=='SH008'][0]
song=copy.deepcopy(sh008)
song.update({'id':'SH007A','baris':['V007a'],'bab':'PROLOG',
 'teks':'And farther east, Song China was choosing war against the Jin.',
 'klaim_narasi':'And farther east, Song China was choosing war against the Jin.',
 'bukti_visual':'Peta v4 Song/Jin; wash Southern Song menyala di kata Song China + tag sekunder SONG CHINA; Jin border+label baked Great Jin; panel ev_007 selesai saat shot mulai',
 'durasi':SONG_SLOT,'wav':'../../vo-v3.6/V007a.wav','durasi_wav_dtk':4.662,
 'onset_s':0.092,'onset_metode':'silencedetect-terukur','jeda_pra_vo_dtk':0.0})
song['mt'].update({
 'rel':{'aktif':'ev_007','tampil':['ev_001','ev_004','ev_005','ev_006','ev_007'],'keluarga':'F','pointer_aktif':'The Steppe'},  # keluarga F hijau East Asia
 'polity_aktif':['southern-song'],
 'border_tampak':list(dict.fromkeys(['southern-song']+neighbors['southern-song']+['great-jin']+neighbors['great-jin'])),
 'k':{'southern-song':1,'mongol-empire':0.45},
 'wash':{'mulai_s':None,'durasi_dtk':0.9,'slug':'southern-song'},  # mulai diisi sesudah timing
 'marker':[{'tipe':'titik','jenis':'capital','lokasi':"Lin'an",'tag':'SONG CHINA','keadaan':'aktif','ukuran_px':22,'k':1}],  # ibu kota Song, bukan kota generik (review Opus final)
 # marker titik: dot tergambar (wilayah = PIN TAK TAMPAK cek_leader) +
 # target kamera; tag sekunder SONG CHINA. Jin: label baked + border.
 'pin_keluarga':{'nyala':['B','C','E','F'],'denyut':[],'tag':[]},
})
song['mt']['kamera'].update({'zoom':2.2,'zoom_dari':2.2,'gerak_durasi_s':1.2})
song['subtitle']={'cues':[{'teks':['And farther east, Song China was','choosing war against the Jin.'],'mulai_s':None,'selesai_s':None,'karakter_per_detik':13.5}]}
idx=[s['id'] for s in plan['shots']].index('SH007')
plan['shots'].insert(idx+1,song)

# --- timing ulang sekuensial
t=0.0
for sh in plan['shots']:
    lama_mulai=sh['t_mulai_s']; lama_slot=round(sh['t_selesai_s']-sh['t_mulai_s'],3)
    slot=SONG_SLOT if sh['id']=='SH007A' else round(lama_slot+(1.2 if sh['id'] in JEDA_SHOT else 0)+(0.971 if sh['id']=='SH010' else 0),3)  # ekor SH010: panel ev_009 min 6 dtk
    delta=round(t-lama_mulai,3) if sh['id']!='SH007A' else None
    jeda=1.2 if sh['id'] in JEDA_SHOT else 0.0
    if sh['id']=='SH007A':
        sh['t_mulai_s']=round(t,3); sh['t_selesai_s']=round(t+slot,3); sh['durasi']=slot
        sh['mt']['wash']['mulai_s']=round(t+1.404,3)
        sh['mt']['kamera']['mulai_s']=round(t,3)
        c=sh['subtitle']['cues'][0]; c['mulai_s']=round(t+0.092,3); c['selesai_s']=round(t+4.547,3)
    else:
        # waktu internal terikat VO/panel: delta+jeda; kamera/wash khusus di bawah
        geser_kunci(sh,round(delta+jeda,3),{'masuk_s','masuk_s_aktual','slap_s'})
        for c in sh['subtitle']['cues']:
            c['mulai_s']=round(c['mulai_s']+delta+jeda,3); c['selesai_s']=round(c['selesai_s']+delta+jeda,3)
        km=sh['mt']['kamera']
        if sh['id'] in JEDA_SHOT:
            km['mulai_s']=round(t,3); km['gerak_durasi_s']=1.065
            sh['mt']['wash']={'mulai_s':round(t,3),'durasi_dtk':0.9,'slug':sh['mt']['wash']['slug']}
            sh['jeda_pra_vo_dtk']=1.2; sh['jeda_alasan']='lompat_narasi'
        else:
            km['mulai_s']=round(km['mulai_s']+delta,3)
            if 'fase' in km:
                for f in km['fase']:
                    for k in ('dari_s','tiba_s','kamera_pindah_s','kamera_tiba_s'):
                        if isinstance(f.get(k),(int,float)): f[k]=round(f[k]+delta,3)
            w=sh['mt'].get('wash')
            if isinstance(w,dict) and w.get('mulai_s') is not None:
                w['mulai_s']=round(w['mulai_s']+delta,3)
        sh['t_mulai_s']=round(t,3); sh['t_selesai_s']=round(t+slot,3); sh['durasi']=slot
    t=round(t+slot,3)
plan['target_durasi']=t
plan['durasi_bicara_dtk']=round(sum(s['durasi_wav_dtk'] for s in plan['shots']),3)
plan['versi_rencana']='segmen-01-final-v36'
plan.setdefault('lokasi_latlon',{}).update({'Song China':[32.0,112.0],"Lin'an":[30.25,120.17],'Jin':[39.9,116.4]})
naskah=Path('../../naskah/naskah-1204-v3.6-padat.md').read_bytes()
baris_naskah=list(plan['naskah']['baris']); baris_naskah.insert(baris_naskah.index('V007')+1,'V007a')
plan['naskah']={'berkas':'produksi-1204/naskah/naskah-1204-v3.6-padat.md','sha256':hashlib.sha256(naskah).hexdigest(),'baris':baris_naskah}

byid={s['id']:s for s in plan['shots']}
# pin F nyala sejak SH007A; SH012 tag F jadi CONTINENTS (Song sudah dikenalkan)
for sid in ('SH008','SH009','SH010','SH011'):
    pf=byid[sid]['mt']['pin_keluarga']
    if 'F' not in pf['nyala']: pf['nyala'].append('F'); pf['nyala'].sort()
byid['SH012']['mt']['pin_keluarga']['tag'][0]['tampilan']='CONTINENTS'
# SH008 wash lampau Song
byid['SH008']['mt']['k']={'mongol-empire':0.45,'southern-song':0.45}
# SH013 wash barat->timur
sh13=byid['SH013']; t13=sh13['t_mulai_s']
urutan=[('angevin-empire',0.0),('byzantine-empire',0.0),('ayyubid-sultanate',0.45),('mongol-empire',0.45),('southern-song',0.0)]
sh13['mt']['k']={slug:1 for slug,_ in urutan}
sh13['mt']['wash']=[{'mulai_s':round(t13+3.642+i*0.45,3),'durasi_dtk':0.45,'slug':slug,'dari_k':dari} for i,(slug,dari) in enumerate(urutan)]
sh13['mt']['border_tampak']=list(dict.fromkeys([p for slug,_ in urutan for p in [slug]+neighbors.get(slug,[])]))
byid['SH010']['sinkron_catatan']='panel ev_009 min6: ekor shot +0,971 dtk sesudah VO V010 (jeda dramatis) supaya tampil panel tepat 6,0 dtk; pengecualian 6b gugur karena slot SH010 >6 dtk sesudah jeda napas.'
# subtitle SH008 seimbang (cue lama baris2 'change.' 1 kata, cek_subtitle GAGAL uji)
byid['SH008']['subtitle']['cues'][0]['teks']=['Within twelve years,','all of that would change.']
# nama_wajib
for sid,w in NAMA.items(): byid[sid]['mt']['nama_wajib']=w
# panel tampil/tahan hitung ulang (pola bangun-plan-uji, ev_010 dua_beat tetap)
panel_shots=[s for s in plan['shots'] if s.get('event')]
for i,sh in enumerate(panel_shots):
    ev=sh['event']
    if ev['id']=='ev_010': continue
    masuk_next=(panel_shots[i+1]['event']['panel']['masuk_s_aktual'] if i+1<len(panel_shots) else t)
    if ev['id']=='ev_007':
        # Panel stepa selesai saat SH007A mulai: tag THE STEPPE tertutup/
        # tanpa leader di kamera Song (cek_terpotong/cek_leader final);
        # beat peta Song/Jin tanpa panel, tampil 6,5 dtk >= min6.
        masuk_next=byid['SH007A']['t_mulai_s']
    tampil=round(masuk_next-ev['panel']['masuk_s_aktual'],1)
    ev['panel']['tampil_dtk']=tampil
    if tampil>=16:
        ev['panel']['tahan_dtk']=12.0; ev['panel']['fase_peta_dtk']=round(tampil-12.0,1)
        sh['mt']['panel']['tahan_dtk']=12.0; sh['mt']['panel']['fase_peta_dtk']=round(tampil-12.0,1)
    else:
        ev['panel']['tahan_dtk']=tampil; ev['panel']['fase_peta_dtk']=0.0
        sh['mt']['panel']['tahan_dtk']=tampil; sh['mt']['panel']['fase_peta_dtk']=0.0

plan['kamera_awal']={'zoom':1.02,'cx':1920.0,'cy':1080.0}  # S1 segmen pertama: dunia, cocok zoom_dari SH001 (review Opus final)
keluar=FIN/'shot-plan-segmen-01-final-v36.json'
keluar.write_text(json.dumps(plan,ensure_ascii=False,indent=1))
sha=hashlib.sha256(keluar.read_bytes()).hexdigest()
# label dinamis final
lab=json.loads((UJI/'label-dinamais-detail-uji-v36.json').read_text())
lab['shot_plan_sha256']=sha
for e in lab['entri']:
    if e['polity']=='Kingdom of Jerusalem' and e['shot']=='SH016':
        e['tampil']=False; e['catatan']='final S1: disembunyikan (review Opus v10 prioritas tertinggi; sebutan sambil lalu "held Jerusalem", label tampil di SH020 saat disebut sebagai subjek).'
    if e['polity']=='Kingdom of Jerusalem' and e['shot']=='SH020':
        e['spec_x']=2677.0; e['spec_y']=920.0
        e['catatan']='final S1: spec eksplisit tenggara wash Ayyubid (Arabia); spec (2677,716) beririsan kotak label Ayyubid sehingga S1 menyembunyikan keduanya 0/215 — posisi leader selatan lama tertutup panel/kliping ev_012 pada zoom 2,2 (0/215 frame uji); leader ke centroid 2260,6/703,1.'
(FIN/'label-dinamais-detail-final-v36.json').write_text(json.dumps(lab,ensure_ascii=False,indent=1))
(FIN/'label-dinamais-final-v36.json').write_text((UJI/'label-dinamais-uji-v36.json').read_text())
print('plan',keluar,'sha',sha,'total',t,'shots',len(plan['shots']))
for s in plan['shots']:
    km=s['mt']['kamera']
    print(s['id'],s['baris'][0],s['t_mulai_s'],s['t_selesai_s'],'jeda',s.get('jeda_pra_vo_dtk'),'cam',km['mulai_s'],km['gerak_durasi_s'],'k',s['mt'].get('k'),'wash',s['mt'].get('wash'))
