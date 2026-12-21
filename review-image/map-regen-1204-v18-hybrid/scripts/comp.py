import numpy as np, sys
from PIL import Image
def comp(base_frame, vec_png, out=None, scale=1):
    b=np.asarray(Image.open(base_frame).convert('RGB'),np.float32)
    v=np.asarray(Image.open(vec_png).convert('RGBA'),np.float32); a=v[...,3:]/255
    o=b.copy(); o[:622,:1120]=b[:622,:1120]*(1-a)+v[...,:3]*a
    im=Image.fromarray(np.clip(o,0,255).astype(np.uint8))
    if out: im.save(out)
    return im
if __name__=='__main__': comp(sys.argv[1],sys.argv[2],sys.argv[3])
