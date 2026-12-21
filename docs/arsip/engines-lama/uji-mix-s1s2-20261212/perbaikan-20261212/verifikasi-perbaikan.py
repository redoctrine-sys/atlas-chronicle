#!/usr/bin/env python3
import json, os, subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import correlate
BASE=os.path.expanduser('~/workspace/produksi-1204/uji-mix-s1s2-20261212')
OUT=f'{BASE}/perbaikan-20261212'; SR=48000; hasil={}
def baca(p):
 sr,x=wavfile.read(p); assert sr==SR
 x=x.astype(np.float64)/32768 if x.dtype==np.int16 else x.astype(np.float64)
 return x
def lag(ref,uji,t0,dur=10.,cari=.5):
 a=ref[int(t0*SR):int((t0+dur)*SR)]; b=uji[int((t0-cari)*SR):int((t0+dur+cari)*SR)]
 a=a-a.mean(); b=b-b.mean(); c=correlate(b,a,mode='valid'); k=int(np.argmax(c))
 r=c[k]/(np.linalg.norm(a)*np.linalg.norm(b[k:k+len(a)])+1e-12)
 return int(k-cari*SR),round(float(r),5)
for seg,src in ((1,'segmen-01/render/segmen-01-v10_vo.wav'),(2,'segmen-02/render/segmen-02-v5_vo.wav')):
 _r=baca(os.path.expanduser('~/workspace/produksi-1204/'+src)); ref=_r[:,0] if _r.ndim==2 else _r
 stem=baca(f'{OUT}/stems-segmen-0{seg}/vo.wav')[:,0]
 tmp=f'{OUT}/audio-akhir-s{seg}.wav'
 subprocess.run(['ffmpeg','-hide_banner','-nostdin','-y','-v','error','-i',f'{OUT}/uji-mix-segmen-0{seg}-PLACEHOLDER_ANIMATIC.mp4','-map','0:a:0','-c:a','pcm_f32le',tmp],check=True)
 akhir=baca(tmp)[:,0]; os.remove(tmp)
 hasil[f'lag_stem_s{seg}']=[lag(ref,stem,t) for t in (20.,80.,140.)]
 hasil[f'lag_mp4_s{seg}']=[lag(ref,akhir,t) for t in (20.,80.,140.)]
 bgm=baca(f'{OUT}/stems-segmen-0{seg}/bgm.wav')
 hasil[f'bgm_stereo_s{seg}']={'rms_L_dBFS':round(float(20*np.log10(np.sqrt(np.mean(bgm[:,0]**2))+1e-12)),2),'rms_R_dBFS':round(float(20*np.log10(np.sqrt(np.mean(bgm[:,1]**2))+1e-12)),2),'korelasi_LR':round(float(np.corrcoef(bgm[:,0],bgm[:,1])[0,1]),5),'identik_LR':bool(np.array_equal(bgm[:,0],bgm[:,1]))}
 man=json.load(open(f'{OUT}/uji-mix-segmen-0{seg}-PLACEHOLDER_ANIMATIC.mp4.manifest.json'))
 hasil[f'manifest_s{seg}']={k:man.get(k) for k in ('status','akhir_I_lufs','akhir_TP_dbtp','gain_vo_episode_db','C_dBTP_final','prediksi_I_lufs','prediksi_TP_dbtp')}
 hasil[f'percobaan_s{seg}']=man.get('limiter_percobaan')
print(json.dumps(hasil,indent=1,ensure_ascii=False))
json.dump(hasil,open(f'{OUT}/log/verifikasi-perbaikan.json','w'),indent=1,ensure_ascii=False)
