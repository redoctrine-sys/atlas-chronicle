from PIL import Image
import subprocess, math
src=Image.open('../peta/peta-dunia-1204-plain-v4-borderless.png').convert('RGB')
W,H=1280,720; FPS=30; DUR=6.0; N=int(FPS*DUR)
# render at 2x then downscale for antialias
OW,OH=W*2,H*2
proc=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-pix_fmt','yuv420p','-crf','16','-preset','medium','../gerak-sampel-20261214/tes-zoom-center-dunia-borderless-v2-20261214.mp4'],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
sw,sh=src.size
for i in range(N):
    t=i/(N-1)
    # smootherstep: continuous velocity+acceleration at ends
    e=t*t*t*(t*(t*6-15)+10)
    zoom=math.exp(math.log(2.8)*e)  # log zoom, constant relative rate shaped by easing
    # visible source width in source px (float, never rounded)
    vw=sw/zoom; vh=vw*9/16
    cx,cy=sw/2,sh/2
    x0=cx-vw/2; y0=cy-vh/2
    # affine inverse: out(x,y)->src(x0 + x*vw/OW, y0 + y*vh/OH)
    frame=src.transform((OW,OH),Image.AFFINE,(vw/OW,0,x0,0,vh/OH,y0),resample=Image.BICUBIC)
    frame=frame.resize((W,H),Image.LANCZOS)
    proc.stdin.write(frame.tobytes())
proc.stdin.close(); proc.wait()
print('done',N)
