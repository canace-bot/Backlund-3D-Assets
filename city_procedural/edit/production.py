"""Native-render transaction: self-check every full resolution frame before committing a shot."""
from studio import *
import hashlib,concurrent.futures as fut, shutil
ROOT=HERE.parent
ENV=HERE/'segments';TEST=HERE/'test';DEST=ROOT/'final'
SHOTS=json.loads((ROOT/'direction'/'world.json').read_text(encoding='utf-8-sig'))['shots']
META=DEST/'Backlund_4K.mp4'
PREVIEW=DEST/'Backlund_preview.mp4'
AUDIO=ROOT/'sound'/'final'/'Backlund.wav'
W,H=3840,2160
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def stats(p,read=False):
    args=['ffprobe','-v','error','-of','json','-show_streams','-show_format']
    if read:args+=['-count_frames']
    return json.loads(subprocess.check_output([*args,str(p)]))
def validate(path,n,wh=(W,H),aud=False,read=False):
    info=stats(path,read);v=next(x for x in info['streams'] if x['codec_type']=='video')
    assert (v['width'],v['height'])==wh and v['r_frame_rate']=='24/1',v
    assert v['codec_name']=='h264' and v['pix_fmt']=='yuv420p' and v['color_space']=='bt709'
    assert int(v['nb_frames'])==n and abs(float(v['duration'])-n/24)<.0001,v
    if read:assert int(v['nb_read_frames'])==n
    if aud:
        a=next(x for x in info['streams'] if x['codec_type']=='audio')
        assert a['channels']==2 and a['sample_rate']=='48000' and abs(float(a['duration'])-n/24)<.025
    return info
def rawencode(temp,err):
    args=['ffmpeg','-hide_banner','-loglevel','error','-nostats','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','3840x2160','-framerate','24','-i','pipe:0','-an','-vf','vflip,scale=out_color_matrix=bt709:in_range=full:out_range=limited:flags=lanczos,format=yuv420p','-c:v','h264_nvenc','-profile:v','high','-level:v','5.1','-preset','p5','-tune','hq','-rc','vbr','-cq:v','16','-b:v','56M','-maxrate:v','92M','-bufsize:v','122M','-spatial-aq','1','-aq-strength','7','-g','48','-bf','3','-video_track_timescale','24000','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(temp)]
    return subprocess.Popen(args,stdin=subprocess.PIPE,stderr=err)
def shot(st,idx,nmax=None):
    s=SHOTS[idx-1];start=s['firstFrame'];end=s['endFrameExclusive']
    label='%02d'%idx
    if nmax is not None:
        label='probe'+label;start=int(.5*(start+end));end=start+nmax
    path=ENV/(label+'.mp4');temp=ENV/(label+'.open.mp4');log=ENV/(label+'.json')
    if path.is_file() and log.is_file() and nmax is None:
        validate(path,end-start);print('Complete',label,flush=True);return
    native=[];begin=time.perf_counter()
    with (ENV/(label+'.err')).open('wb') as err:
        p=rawencode(temp,err)
        def feed(data):
            assert len(data)==W*H*3
            digest=hashlib.sha256(data).hexdigest()
            y=np.frombuffer(data,'u1').reshape(H,W,3)[6::12,8::16,:].mean()
            assert 3.<y<249.,('abnormal image',y)
            p.stdin.write(data);return digest,round(float(y),3)
        job=None
        try:
            with fut.ThreadPoolExecutor(max_workers=1) as thread:
                for f in range(start,end):
                    if (ENV/"pause.request").exists():raise InterruptedError("Render paused; committed shots retained")
                    rgb=st.draw(f/24.,True)
                    if job is not None:native.append(job.result())
                    job=thread.submit(feed,rgb)
                    if f==start or (f-start+1)%24==0:
                        elapsed=round(time.perf_counter()-begin,1)
                        (ENV/'progress.json').write_text(json.dumps(dict(shot=idx,frame=f,seconds=elapsed,target=end-1,pid=os.getpid(),updated=time.strftime('%Y-%m-%d %H:%M:%S'))))
                        print('render',label,f-start+1,'/',end-start,elapsed,'s',flush=True)
                if job:native.append(job.result())
        finally:
            try:p.stdin.close()
            finally:result=p.wait()
        assert not result, (ENV/(label+'.err')).read_text()
    assert len(native)==end-start and len(set(q[0] for q in native))==len(native)
    validate(temp,end-start)
    temp.replace(path)
    data={'shot':idx,'frame_begin':start,'frame_end_exclusive':end,'native_resolution':[W,H],'fps':24,
          'render_seconds':round(time.perf_counter()-begin,2),'gpu':st.c.info['GL_RENDERER'],'sha256':digest(path),
          'frames_rgb24_bottom_up':[{'frame':i,'sha256':k,'sample_mean':v} for i,(k,v) in enumerate(native,start)]}
    log.write_text(json.dumps(data,indent=2),encoding='utf8')
    print('COMMIT',label,'elapsed',data['render_seconds'],flush=True)
def encode(indices,nmax=None,modules=None):
    assert shutil.disk_usage(ENV).free>4*1024**3
    st=Stage(W,H,modules=modules,quality=1)
    for idx in indices:shot(st,idx,nmax)
def combine():
    frames=[];files=[]
    for i in range(1,17):
        d=json.loads((ENV/f'{i:02}.json').read_text(encoding='utf8'))
        assert d['sha256']==digest(ENV/f'{i:02}.mp4')
        frames.extend(d['frames_rgb24_bottom_up'])
        files += [f"file '{i:02}.mp4'",'duration %.6f'%((d['frame_end_exclusive']-d['frame_begin'])/24)]
    assert [q['frame'] for q in frames]==list(range(2880))
    assert len(set(q['sha256'] for q in frames))==2880
    (ENV/'join.txt').write_text('\n'.join(files)+'\n',encoding='utf8')
    target=META.with_suffix('.building.mp4')
    a=['ffmpeg','-hide_banner','-v','error','-y','-f','concat','-safe','0','-i',str(ENV/'join.txt'),'-i',str(AUDIO),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','288k','-ar','48000','-t','120','-movflags','+faststart','-video_track_timescale','24000','-metadata','title=Backlund | Embers in the Fog','-metadata','comment=Original independent city study, non-commercial concept film.',str(target)]
    subprocess.run(a,check=True)
    info=validate(target,2880,aud=True)
    target.replace(META)
    (ENV/'native.json').write_text(json.dumps(frames,indent=2),encoding='utf8')
    print('MASTER',META,META.stat().st_size,digest(META),flush=True)
def preview(rate=1170):
    prefix=str(HERE/'temp'/'preview')
    for n in [1,2]:
        target=PREVIEW.with_suffix('.building.mp4')
        a=['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','5','-i',str(META),'-vf','scale=960:540:flags=lanczos:out_color_matrix=bt709,format=yuv420p','-threads','6','-c:v','libx264','-preset','fast','-profile:v','high','-g','72','-b:v',str(rate)+'k','-pass',str(n),'-passlogfile',prefix,'-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709']
        if n==1:a+=['-an','-f','null',os.devnull]
        else:a+=['-c:a','aac','-b:a','112k','-ar','48000','-movflags','+faststart','-video_track_timescale','24000',str(target)]
        subprocess.run(a,check=True);print('preview pass',n,flush=True)
    validate(target,2880,(960,540),True)
    if target.stat().st_size>=20*1024**2:return preview(rate-90)
    target.replace(PREVIEW);print('PROXY',PREVIEW,PREVIEW.stat().st_size,digest(PREVIEW),flush=True)
if __name__=='__main__':
    opts=sys.argv[1:]
    if opts[0]=='probe':encode([int(i) for i in opts[1:]],nmax=12)
    elif opts[0]=='render':encode([int(i) for i in opts[1:]])
    elif opts[0]=='master':combine()
    elif opts[0]=='proxy':preview()
    elif opts[0]=='finish':combine();preview()
