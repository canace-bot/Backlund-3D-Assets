"""Procedural full frame-by-frame lightweight proxy. Does not render 4K."""
from ghost import *
from production import stats,validate,digest
import hashlib
WW,HH=896,504
AUDIO=TEAM/'sound_v2'/'final'/'Backlund.wav'
FILE=OUT/'Backlund_159s_reference.mp4'
def status(p):return OUT/('take_%02d.mp4'%(p+1))
def stage_up():
    from fieldcheck import MODULES
    cast=['bk_dailies' if m=='bk_eastyard' else m for m in MODULES]
    st=Stage(WW,HH,modules=cast)
    assert set(m.__name__ for m in st.modules)==set(cast)
    return st
def keyframes(z,st):
    screen=[]
    for j in z:
        p=L[j]
        for v in (.04,.5,.96):
            f=int(p['first']+(p['last']-p['first'])*v)
            screen.append((f/24,st.view(camera_at(f))))
    for i in range(0,len(screen),15):montage('cut2-%02d'%(i//15+1),screen[i:i+15],cols=3,w=400)
def render(j,st,again=False):
    p=L[j];n=p['last']-p['first'];final=status(j);tmp=final.with_suffix('.stage.mp4')
    proof=final.with_suffix('.json')
    if not again and final.is_file() and proof.is_file() and json.loads(proof.read_text())['sha256']==digest(final):
        validate(final,n,(WW,HH));print('keep',j+1,flush=True);return
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{WW}x{HH}','-framerate','24','-i','pipe:0','-an','-vf','vflip,scale=out_color_matrix=bt709:out_range=limited:in_range=full,format=yuv420p','-c:v','libx264','-preset','veryfast','-threads','3','-crf','15','-g','48','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-video_track_timescale','24000',str(tmp)]
    action=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    t0=time.time();hashes=[];bright=[];dm=[];last=None
    try:
        for f in range(p['first'],p['last']):
            if (OUT/'hold').exists():raise InterruptedError('Stopped at requested pause.')
            frame=st.view(camera_at(f),True)
            assert len(frame)==WW*HH*3
            hashes.append(hashlib.sha256(frame).digest())
            pixels=np.frombuffer(frame,'u1').reshape(HH,WW,3)[3::7,3::7,:].astype('f4')
            bright.append(round(float(np.mean(pixels)),2))
            if last is not None:dm.append(round(float(np.mean(np.abs(pixels-last))),3))
            last=pixels
            action.stdin.write(frame)
            if (f-p['first'])%24==0:
                (OUT/'progress.json').write_text(json.dumps(dict(beat=p['beat'],take=j+1,frame=f,frames=TOTAL,elapsed=round(time.time()-t0,2),pid=os.getpid(),utc=time.strftime('%H:%M:%S'))))
    finally:
        action.stdin.close();ret=action.wait()
    assert ret==0 and len(set(hashes))==n and min(bright)>3.0 and max(bright)<249.
    validate(tmp,n,(WW,HH));tmp.replace(final)
    record=dict(take=j+1,first=p['first'],end=p['last'],sha256=digest(final),source_rgb_unique=len(set(hashes)),source_mean=bright,source_step=dm)
    proof.write_text(json.dumps(record),encoding='utf8')
    print('take',j+1,p['name'],n,'frames',round(time.time()-t0,2),'s',min(bright),max(bright),'peak delta',max(dm),flush=True)
def combine(audio):
    listing=[]
    for j,k in enumerate(L):
        path=status(j);meta=json.loads(path.with_suffix('.json').read_text())
        assert digest(path)==meta['sha256']
        listing += ["file '"+path.name+"'","duration %.9f"%((k['last']-k['first'])/24)]
    q=OUT/'takes.txt';q.write_text('\n'.join(listing)+'\n',encoding='utf8')
    args=['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(q)]
    if audio:args+=['-i',str(AUDIO),'-map','0:v','-map','1:a','-c:a','aac','-b:a','224k']
    target=FILE if audio else OUT/'silent_159s.mp4'
    subprocess.run([*args,'-c:v','copy','-t','159','-video_track_timescale','24000','-movflags','+faststart',str(target)],check=True)
    validate(target,TOTAL,(WW,HH),bool(audio),True)
    print(target,target.stat().st_size,flush=True)
if __name__=='__main__':
    cmd=sys.argv[1:];keys()
    if 'silent' in cmd:combine(False)
    elif 'mix' in cmd:combine(True)
    else:
        indices=[int(x)-1 for x in cmd if x.isnumeric()] or list(range(len(L)))
        st=stage_up()
        if 'still' in cmd:keyframes(indices,st)
        else:
            for j in indices:render(j,st,'replace' in cmd)
            if 'join' in cmd:combine(False)

