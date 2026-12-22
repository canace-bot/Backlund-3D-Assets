"""Conform the short transition reels from the graded original frames and the new handles."""
import sys,subprocess
from functools import lru_cache
from pathlib import Path
from develop import base, develop, cv2, np, OpenEXR, transform, vignette
from conform import dirs, tags, prores_meta, to_709
from timeline import frames, joins
from join_effects import composite

proof=sys.argv[1]=='proof'
width,height=(960,400) if proof else (3840,1600)
folder=base/('checks/joins' if proof else 'post/joins')
handles=base/('tests/handles' if proof else 'renders/handles')
folder.mkdir(exist_ok=True)
cv2.setNumThreads(3)

@lru_cache(2)
def source(code,n):
    name=f'{code}_{n:04d}'
    if 1<=n<=frames[code]:
        if proof:
            frame=cv2.imdecode(np.fromfile(folder/f'input/{name}.png','B'),1)
            return cv2.cvtColor(frame,cv2.COLOR_BGR2RGB).astype('f')/255
        file=base/'renders'/dirs.get(code,code)/(name+'.exr')
    else:
        file=handles/code/(name+'.exr')
    a=develop(file)
    if a.shape[1]!=width:
        a=cv2.resize(a,(width,height),interpolation=cv2.INTER_LANCZOS4)
    return a.astype('f')/65535

def entrance(j):
    # The approved doorstep and breakfast have no external handles. Ease out the
    # last twenty frames of the doorstep only, keeping the escapement in sync.
    f=97+j-7*((j+21)/27)**2
    i=int(f)
    w=f-i
    a=source('B',i)
    if w<1e-5:return a
    b=source('B',i+1)
    small=[(cv2.cvtColor(cv2.resize(x,(960,400),interpolation=cv2.INTER_AREA),cv2.COLOR_RGB2GRAY)*255).astype('B') for x in (a,b)]
    dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    fwd=dis.calc(*small,None)
    rev=dis.calc(*small[::-1],None)
    xy=np.indices((height,width),dtype='f')[::-1].transpose(1,2,0).copy()
    def move(pic,flow,d):
        uv=xy-cv2.resize(flow,(width,height),interpolation=cv2.INTER_CUBIC)*(d*width/960)
        return cv2.remap(pic,uv,None,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
    return cv2.addWeighted(move(a,fwd,w),1-w,move(b,rev,1-w),w,0)

def foreground(pair,j):
    n=j-joins[pair][0]+1
    image=OpenEXR.File(str(handles/pair/f'{pair}_{n:04}.exr')).channels()['RGBA'].pixels.astype('f')
    if image.shape[1]!=width:image=cv2.resize(image,(width,height),interpolation=cv2.INTER_LINEAR)
    # Integrate the out-of-focus edge before unpremultiplying its colour.
    image=cv2.GaussianBlur(image,(0,0),width/960*(2.13 if pair=='KL' else 1.07))
    alpha=np.clip(image[:,:,3:],0,1)
    c=image[:,:,:3]/np.maximum(alpha,.0001)
    c*=vignette(width,height)
    transform.applyRGB(c)
    gray=cv2.cvtColor(c,cv2.COLOR_RGB2GRAY)[:,:,None]
    c=(gray+.846*(c-gray))*1.012+np.array([.004,.009,.012],'f')*(1-gray)**3
    return np.clip(c,0,1),alpha

def render(pair):
    left,right=pair
    first,stop=joins[pair]
    out=folder/(pair+('.mp4' if proof else '.mov'))
    if not proof and out.exists():return
    work=out.with_suffix('.work'+out.suffix)
    args=['-c:v','libx264','-crf','12','-preset','fast','-pix_fmt','yuv420p'] if proof else [
          '-c:v','prores_ks','-profile:v','3','-vendor','apl0','-pix_fmt','yuv422p10le','-bsf:v',prores_meta,'-timecode','01:00:00:00']
    writer=subprocess.Popen(['ffmpeg','-nostdin','-y','-v','error','-f','rawvideo','-pix_fmt','rgb48le',
          '-s',f'{width}x{height}','-framerate','24','-i','pipe:0','-filter_threads','2','-vf',to_709,
          *args,*tags,'-movflags','+write_colr+faststart','-threads','4',str(work)],stdin=subprocess.PIPE)
    for j in range(first,stop):
        @lru_cache(None)
        def shot(k):
            if k==left:
                return entrance(j) if pair=='BC' else source(left,frames[left]+j+1)
            return source(right,j+1)
        pic=composite(pair,j,shot,foreground,width,height)
        shot.cache_clear()
        writer.stdin.write(memoryview(np.clip(pic*65535+.5,0,65535).astype('<u2')))
        if proof:
            path=folder/f'{pair}_{j+40:02}.png'
            cv2.imencode('.png',np.clip(pic[:,:,::-1]*255+.5,0,255).astype('B'),[16,1])[1].tofile(path)
        if (j-first)%6==0:print(pair,j,flush=True)
    writer.stdin.close()
    assert writer.wait()==0
    work.replace(out)
    source.cache_clear()
    print('READY',out.name,stop-first,flush=True)

for pair in sys.argv[2:] or joins:render(pair)
