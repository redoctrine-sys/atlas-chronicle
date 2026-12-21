#!/usr/bin/env python3
import json, os, re, subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import correlate
BASE=os.path.expanduser('~/workspace/produksi-1204')
OUT=f'{BASE}/paket-nonton-s1-s3-20261212'; SR=48000; hasil={}
def baca(p):
    sr,x=wavfile.read(p); assert sr==SR, (p,sr)
    return x.astype(np.float64)/32768 if x.dtype==np.int16 else x.astype(np.float64)
def lag(ref,uji,t0,dur=10.,cari=.5):
    a=ref[int(t0*SR):int((t0+dur)*SR)]; b=uji[int((t0-cari)*SR):int((t0+dur+cari)*SR)]
    a=a-a.mean(); b=b-b.mean(); c=correlate(b,a,mode='valid'); k=int(np.argmax(c))
    r=c[k]/(np.linalg.norm(a)*np.linalg.norm(b[k:k+len(a)])+1e-12)
    return [int(k-cari*SR),round(float(r),5)]
def ebur128(p):
    r=subprocess.run(['ffmpeg','-hide_banner','-nostdin','-i',p,'-map','0:a:0','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True)
    i=re.findall(r'I:\s+(-?\d+\.\d+) LUFS',r.stderr); tp=re.findall(r'Peak:\s+(-?\d+\.\d+) dBFS',r.stderr)
    return {'I_lufs':float(i[-1]),'TP_dbtp':float(tp[-1])}
segs=[(1,'segmen-01/render/segmen-01-v10_vo.wav','segmen-01-v10-mix_ANIMATIC.mp4'),
      (2,'segmen-02/render/segmen-02-v5_vo.wav','segmen-02-v5-mix_ANIMATIC.mp4'),
      (3,'segmen-03/render/segmen-03-v3_vo.wav','segmen-03-v3-mix_ANIMATIC.mp4')]
for seg,src,mp4 in segs:
    ref0=baca(f'{BASE}/{src}'); ref=ref0[:,0] if ref0.ndim==2 else ref0
    stem=baca(f'{OUT}/stems-segmen-0{seg}/vo.wav')[:,0]
    tmp=f'{OUT}/log/audio-akhir-s{seg}.wav'
    subprocess.run(['ffmpeg','-hide_banner','-nostdin','-y','-v','error','-i',f'{OUT}/{mp4}','-map','0:a:0','-c:a','pcm_f32le',tmp],check=True)
    akhir=baca(tmp)[:,0]; os.remove(tmp)
    hasil[f'lag_stem_s{seg}']=[lag(ref,stem,t) for t in (20.,80.,140.)]
    hasil[f'lag_mp4_s{seg}']=[lag(ref,akhir,t) for t in (20.,80.,140.)]
    bgm=baca(f'{OUT}/stems-segmen-0{seg}/bgm.wav')
    hasil[f'bgm_stereo_s{seg}']={
      'rms_L_dBFS':round(float(20*np.log10(np.sqrt(np.mean(bgm[:,0]**2))+1e-12)),2),
      'rms_R_dBFS':round(float(20*np.log10(np.sqrt(np.mean(bgm[:,1]**2))+1e-12)),2),
      'korelasi_LR':round(float(np.corrcoef(bgm[:,0],bgm[:,1])[0,1]),5),
      'identik_LR':bool(np.array_equal(bgm[:,0],bgm[:,1]))}
    man=json.load(open(f'{OUT}/{mp4}.manifest.json'))
    hasil[f'manifest_s{seg}']={k:man.get(k) for k in
      ('status','akhir_I_lufs','akhir_TP_dbtp','vo_ref_lufs','gain_vo_episode_db','C_dBTP_final','segmen_offset_dtk','segmen_durasi_dtk')}
    hasil[f'gerbang_aset_s{seg}']={
      'bgm_lolos':sum(a['lolos'] for a in man['bgm']['gerbang_aset']),
      'bgm_total':len(man['bgm']['gerbang_aset']),
      'sfx_lolos':sum(a['lolos'] for a in man['sfx']['gerbang_aset']),
      'sfx_total':len(man['sfx']['gerbang_aset']),
      'cues':len(man['sfx']['cues']),
      'peringatan_gain':man['sfx']['peringatan_gain']}
hasil['gabungan']=ebur128(f'{OUT}/nonton-s1-s3-bersuara_ANIMATIC.mp4')
print(json.dumps(hasil,indent=1,ensure_ascii=False))
json.dump(hasil,open(f'{OUT}/log/verifikasi.json','w'),indent=1,ensure_ascii=False)
