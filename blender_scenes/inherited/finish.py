"""Linear plate finishing and 24 fps encode for the short tests only."""
from pathlib import Path
import os, sys, subprocess
from functools import lru_cache
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'.support'))
import OpenEXR, numpy as np, cv2, PyOpenColorIO as ocio
cv2.setNumThreads(4)
cfg=ocio.Config.CreateFromFile(r'D:\blender-5.0.0-windows-x64\5.0\datafiles\colormanagement\config.ocio')
sp=cfg.getRoleColorSpace('scene_linear')
view=ocio.DisplayViewTransform(src=sp,display='sRGB',view='AgX')
look=ocio.LookTransform(src=sp,dst=sp,looks='AgX - Medium High Contrast')
transform=cfg.getProcessor(ocio.GroupTransform([look,view])).getDefaultCPUProcessor()

def diffusion(a,rad):
    h,w=a.shape[:2]
    f=max(1,round(rad/3))
    small=cv2.resize(a, (w//f,h//f),interpolation=cv2.INTER_AREA) if f>1 else a
    blur=cv2.GaussianBlur(small,(0,0),rad/f,sigmaY=rad*.86/f)
    if f>1:blur=cv2.resize(blur,(w,h),interpolation=cv2.INTER_LINEAR)
    return blur

@lru_cache(None)
def vignette(w,h):
    r2=np.linspace(-1,1,w,dtype='f')[None]**2+np.linspace(-.61,.61,h,dtype='f')[:,None]**2
    return (1/(1+.138*r2)**2)[:,:,None]

def develop(path,grain=True):
    a=OpenEXR.File(str(path)).channels()['RGB'].pixels.astype('f')
    h,w=a.shape[:2]
    assert np.isfinite(a).all()
    code=path.name[0]
    frame=int(path.stem.split('_')[1])
    a*=np.array({'A':(1.012,1.02,1.03),'B':(.938,.978,1.04),'C':(1.,1.,1.),'D':(1.,1.,1.),'E':(1.,1.,1.)}[code],dtype='f')
    if code=='D':
        # Open up a third of a stop as the engine cuts off the shed windows.
        u=min(1,max(0,(frame-31)/38))
        a*=2**(.35*u*u*(3-2*u))
    a*=vignette(w,h)
    # Diffusion and halation are integrated before the display transform.
    hot=np.maximum(a-.38,0)
    hot/=1+hot/12
    tight=diffusion(hot,w*.0018)
    mid=diffusion(hot,w*.0074)
    wide=diffusion(hot,w*.029)
    a+=.071*tight + mid*np.array([.097,.061,.045],dtype='f')+.112*wide
    transform.applyRGB(a)
    y=cv2.cvtColor(a,cv2.COLOR_RGB2GRAY)[:,:,None]
    a=y+.846*(a-y)
    a*=1.012
    a+=np.array([.004,.009,.012],'f')*(1-y)**3
    if grain:
        rng=np.random.default_rng(frame+ord(code)*192)
        g=rng.standard_normal((h,w),dtype=np.float32)
        a+=cv2.GaussianBlur(g,(3,3),.51)[:,:,None]*(.0025+.009*y*(1-y))
    return np.clip(a*65535+.5,0,65535).astype('<u2')

if __name__=='__main__':
    run=sys.argv[1]
    shot=run[0].upper()
    folder=base/'renders'/run
    for f in map(int,sys.argv[2:]):
        file=folder/(shot+'_%04d.exr'%f)
        a=develop(file)
        ok,data=cv2.imencode('.jpg',(a[:,:,::-1]//257).astype('uint8'),[cv2.IMWRITE_JPEG_QUALITY,98])
        assert ok
        (base/'checks'/('%s_%04d.jpg'%(run,f))).write_bytes(data)
        print(f,np.percentile(a,[0,1,10,50,90,99,100])/257)

