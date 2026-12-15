from PIL import Image
import subprocess, math
import numpy as np
src=Image.open('../peta/peta-dunia-1204-plain-v4-borderless.png').convert('RGB')
sw,sh=src.size
# Robinson proj exactly as render_peta_dunia_1204_v4.py, final canvas 3840x2160 (SS downscaled)
RX=np.array([1.0000,0.9986,0.9954,0.9900,0.9822,0.9730,0.9600,0.9427,0.9216,0.8962,0.8679,0.8350,0.7986,0.7597,0.7186,0.6732,0.6213,0.5722,0.5322])
RY=np.array([0.0000,0.0620,0.1240,0.1860,0.2480,0.3100,0.3720,0.4340,0.4958,0.5571,0.6176,0.6769,0.7346,0.7903,0.8435,0.8936,0.9394,0.9761,1.0000])
K=3840/2560.0; SS=2; CW,CH=3840*SS,2160*SS
SCALE=(2440.0*K)/(2*0.8487*math.pi)*SS
def proj1(lon,lat):
    a=abs(lat); i=min(int(a//5),17); f=(a-i*5)/5.0
    rx=RX[i]*(1-f)+RX[i+1]*f; ry=RY[i]*(1-f)+RY[i+1]*f
    x=0.8487*math.radians(lon)*rx; y=1.3523*ry*(1 if lat>=0 else -1)
    return (CW/2+x*SCALE)/SS,(CH/2-y*SCALE)/SS
tx,ty=proj1(1.402,49.237)  # Chateau Gaillard
print('target px',tx,ty,'frac',tx/sw,ty/sh)
W,H=1280,720; FPS=30; DUR=8.0; N=int(FPS*DUR); OW,OH=W*2,H*2
out='../gerak-sampel-20261214/tes-zoom-gaillard-dunia-borderless-v3-20261214.mp4'
proc=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-pix_fmt','yuv420p','-crf','16','-preset','medium',out],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
def smoother(t): return t*t*t*(t*(t*6-15)+10)
for i in range(N):
    t=i/(N-1)
    # phase1 0-0.45 pan center->target slight zoom 1->1.35; phase2 zoom anchored target 1.35->4.2
    if t<0.45:
        e=smoother(t/0.45); cx=sw/2+(tx-sw/2)*e; cy=sh/2+(ty-sh/2)*e; zoom=math.exp(math.log(1.35)*e)
    else:
        e=smoother((t-0.45)/0.55); cx,cy=tx,ty; zoom=1.35*math.exp(math.log(4.2/1.35)*e)
    vw=sw/zoom; vh=vw*9/16
    # clamp view inside source smoothly (target near top: vh/2 may exceed ty at low zoom only, pan phase handles)
    x0=min(max(cx-vw/2,0),sw-vw); y0=min(max(cy-vh/2,0),sh-vh)
    frame=src.transform((OW,OH),Image.AFFINE,(vw/OW,0,x0,0,vh/OH,y0),resample=Image.BICUBIC)
    frame=frame.resize((W,H),Image.LANCZOS)
    proc.stdin.write(frame.tobytes())
    if i in (0,N//2,N-1): frame.save(f'/tmp/zoomv3-{i}.jpg',quality=90)
proc.stdin.close(); proc.wait(); print('done',out)
