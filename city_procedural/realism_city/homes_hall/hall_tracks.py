"""Hall estate walk continuity tests; not film footage.
Run from project root with 'py -B realism_city/homes_hall/hall_tracks.py check'
or 'py -B realism_city/homes_hall/hall_tracks.py preview'. Diagnostics use accelerated playback;
in the film import pose('family-dining'/'staff-dining', elapsed_s) with 1.405 m/s ground rate.
All positions are authored world coordinates. Foot motion stays on the exact tested polyline,
including every corner. Anticipation only affects the direction of the head.
"""
from pathlib import Path
import sys, json, hashlib, subprocess as sp
F=Path(__file__).resolve().parent;sys.path.insert(0,str(F.parent))
from cinema import *
import bk_hall_r as m
import imageio_ffmpeg
from functools import lru_cache
fps=8
steps={'family-dining':128,'staff-dining':208}
ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
speed=1.405
vase=m.WORLD+np.array((8.849,5.126,2.427))
def smooth(x):
    a=np.clip(x,0.,1.);return a*a*(3-2*a)
def logistic(s,beg,end):
    return smooth((s-beg)/(end-beg))
def bump(s,a,b,c,d):
    return logistic(s,a,b)*(1.-logistic(s,c,d))
def unit(a):
    return a/max(1e-12,np.linalg.norm(a))
@lru_cache(4)
def knots(name):
    p=np.asarray(m.walks()[name],'f8')
    # account for time spent turning: approach corners carefully, do not cut, and look ahead
    ds=np.linalg.norm(np.diff(p,axis=0),axis=1)
    s=np.r_[0.,ds.cumsum()]
    t=np.r_[0.,(ds/speed).cumsum()]
    for i in range(1,len(s)-1):
        a,b=unit((p[i]-p[i-1])[:2]),unit((p[i+1]-p[i])[:2])
        if np.dot(a,b)<.9:
            t[i:]+=.35;t[i+1:]+=.35
    return p,s,t
def foot(name,d):
    p,s,t=knots(name)
    return np.array([np.interp(d,s,a) for a in p.T])
def pose(name,seconds,scene_start=27.3):
    p,s,t=knots(name)
    d=np.interp(seconds,t,s)
    a=foot(name,d)
    eye=a+np.array([0.,0.,1.65])
    # average the horizontal tangent on a wide interval for natural eye lead around corners
    ahead=unit(foot(name,d+2.215)[:2]-foot(name,d-.956)[:2])
    grade=foot(name,d+2.495)[2]-foot(name,d-.611)[2]
    if name=='family-dining':
        slope=.089-.137*logistic(d,8,16)-.061*bump(d,18.,22.,24.,27.)-.129*bump(d,s[19],s[21],s[22],s[23]+1.)
        drift=.046*bump(d,11.,16.,19.,23.)
    else:
        slope=.027-.086*logistic(d,12,20)-.141*bump(d,s[8]-2.,s[9]-.566,s[10],s[12]+.75)
        drift=-.201*bump(d,s[8]-1.,s[9]-.782,s[9],s[12])-.184*bump(d,s[12],s[13],s[14],s[14]+1.)
    v=unit(np.array([ahead[0]+ahead[1]*drift,ahead[1]-ahead[0]*drift,slope+grade*.207]))
    w=logistic(d,s[-1]-3.881,s[-1]-.421)
    # Keep the exact same room landmark on the optical axis on arrival from both sides.
    target=eye+(1-w)*(v*5.896)+w*(vase-eye)
    return walk(*a,target,t=scene_start+seconds,fl=.886,id=4)
def times(name):
    # 0.5s hold to read both ends; diagnostic playback is much faster than physical motion.
    sec=knots(name)[-1][-1]
    return np.clip(np.linspace(-sec*3/(steps[name]-7),sec*(1+3/(steps[name]-7)),steps[name]),0,sec)
def pack(P):
    return np.round(P,6).tolist()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def evidence():
    a=json.loads((F/'clearance_ha.json').read_text());z=json.loads((F/'clearance_hd.json').read_text())
    result={'asset_sha256':sha(F/'bk_hall_r.py'),'units':'world xyz metres, Z up. Times seconds at walking speed. Preview playback accelerated 8 fps only. Foot follows straight segments, not a smoothing spline; only sight direction is smoothed.',
            'shared_landmark':pack(vase),'eye_height':1.65,'focal_height':.886,'method':z['method'],'items':{}}
    for name,n in steps.items():
        p,s,t=knots(name);A=a['routes'][name];Z=z['routes'][name]
        assert np.array_equal(p,z['route_source'][name]) and np.array_equal(p,a['route_source'][name])
        assert Z['headroom'][0]>2.35 and min(v[0] for v in Z['probes'].values())>.23
        poses=[]
        for i,secs in enumerate(times(name)):
            c=pose(name,secs)
            q=foot(name,np.interp(secs,t,s))
            assert np.linalg.norm(c.eye-q-[0,0,1.65])<1e-8
            assert np.isfinite(c.focus).all()
            poses.append(dict(i=i,seconds=round(float(secs),6),eye=pack(c.eye),focus=pack(c.focus)))
        assert np.linalg.norm(c.focus-vase)<.00001
        dirs=np.stack([-pose(name,sec).z for sec in np.linspace(0,t[-1],int(np.ceil(t[-1]*25)+1))])
        df=np.degrees(np.arccos(np.clip((dirs[:-1]*dirs[1:]).sum(1),-1,1)))
        print(name,'length',round(s[-1],3),'time',round(t[-1],3),'max 25Hz turn',round(df.max(),3),'samples',Z['samples'],'headroom',Z['headroom'][0],flush=True)
        result['items'][name]=dict(length_m=s[-1],duration_s=t[-1],checked_samples=Z['samples'],samples_match_A_to_D=True,
            min_headroom_A=A['headroom'][0],min_headroom_D=Z['headroom'][0],min_static_probe_D=min(v[0] for v in Z['probes'].values()),
            corners_foot_xyz=pack(p),metres=pack(s),seconds=pack(t),max_natural_turn_degrees_per_25hz_sample=df.max(),
            poses_accelerated=poses)
    (F/'tracks.json').write_text(json.dumps(result,separators=(',',':')),encoding='utf-8')
    detail=Image.new('RGB',(1296,756),'#191d20')
    meta={}
    for i,(u,v) in enumerate([(.39,.46),(.53,.684),(.46,.478),(.38,.507)]):
        f=F/('native-%02d.jpg'%i)
        with Image.open(f) as im:
            im.load();assert im.size==(3840,2160)
            box=(int(im.width*u)-324,int(im.height*v)-189,int(im.width*u)+324,int(im.height*v)+189)
            detail.paste(im.crop(box),((i%2)*648,(i//2)*378))
            meta[f.name]=dict(width=im.width,height=im.height,sha256=sha(f),crop=box)
    detail.save(F/'native-pixels.png')
    (F/'native.json').write_text(json.dumps(meta,indent=1))
def preview():
    w,h=480,270
    modules=['bk_hall_r','bk_arch','bk_sodela','bk_minsk_r','minsk_rest']
    st=World(w,h,0,modules=modules)
    info={}
    for name,n in steps.items():
        out=F/(name+'.mp4')
        tmp=F/(name+'.partial.mp4')
        pick=sorted(set(np.rint(np.linspace(2,n-3,16)).astype(int)))
        board=Image.new('RGB',(320*4,180*4))
        print('Starting',name,n,flush=True)
        enc=sp.Popen([ffmpeg,'-nostdin','-v','error','-y','-f','rawvideo','-vcodec','rawvideo','-s',f'{w}x{h}','-pix_fmt','rgb24','-framerate',str(fps),'-i','-','-an','-c:v','libx264','-threads','2','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(tmp)],stdin=sp.PIPE)
        try:
            for i,t in enumerate(times(name)):
                im=st.view(pose(name,t))
                if i in pick:
                    k=pick.index(i)
                    board.paste(im.resize((320,180),Image.Resampling.LANCZOS),(k%4*320,k//4*180))
                enc.stdin.write(im.convert('RGB').tobytes())
                if i%40==39:print(name,i+1,flush=True)
        finally:
            enc.stdin.close();rc=enc.wait()
        assert rc==0
        reader=imageio_ffmpeg.read_frames(str(tmp),pix_fmt='rgb24',input_params=['-threads','2'])
        md=next(reader);nn=sum(1 for _ in reader)
        assert nn==n and tuple(md['size'])==(w,h)
        assert abs(md['fps']-fps)<.001
        tmp.replace(out)
        board.save(F/(name+'-frames.jpg'),quality=94)
        info[name]={'width':w,'height':h,'frames_decoded':nn,'fps':fps,'seconds':nn/fps,'sha256':sha(out),'bytes':out.stat().st_size,'preview_indices':list(map(int,pick))}
        print(name,info[name],flush=True)
    (F/'tracks-check.json').write_text(json.dumps(info,indent=1))
if __name__=='__main__':
    evidence()
    if 'preview' in sys.argv:preview()
