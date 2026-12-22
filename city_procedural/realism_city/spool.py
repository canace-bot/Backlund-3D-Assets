"""Re-entrant, frame-accurate motion study. These low-bandwidth files are never final frames."""
from cut import *
import subprocess as sp,hashlib,time,sys,os,shutil
def run(tag,w,ids):
    h=w*9//16;assert (w,h) in [(608,342),(768,432),(960,540)]
    dest=OUT/tag;dest.mkdir(parents=True,exist_ok=True)
    rev=dest/'source'
    if not rev.exists():
        for sub in ('.','planning','render','wharf_edge','weather'):
            p=PROJECT/sub
            for ext in ('.py','.glsl'):
                for f in p.glob('*'+ext):
                    (rev/sub).mkdir(exist_ok=True,parents=True)
                    shutil.copyfile(f,rev/sub/f.name)
    (dest/'sheet.json').write_text(json.dumps(metadata(),indent=2))
    calibrate()
    t0=time.time();st=World(w,h,quality=0)
    print('ready for pictures',time.ctime(time.time()),int(time.time()-t0),flush=True)
    def audit(out,n):
        j=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=width,height,nb_frames,duration,r_frame_rate','-of','json',str(out)]))['streams'][0]
        assert int(j['nb_frames'])==n and j['r_frame_rate']=='24/1' and j['width']==w and j['height']==h
        assert abs(float(j['duration'])-n/24.)<.0001
        return j
    frames_done=0;t1=time.time()
    for k in ids:
        shot=L[k];frames=range(shot['first'],shot['last'])
        out=dest/f'p{k:02d}.mp4';tmp=out.with_suffix('.temp.mp4');dev=out.with_suffix('.json')
        if dev.exists() and out.exists() and json.loads(dev.read_text())['sha256']==hashlib.sha256(out.read_bytes()).hexdigest():
            audit(out,len(frames));continue
        board=Image.new('RGB',(4*376,2*229),'#13191d');dr=ImageDraw.Draw(board)
        key=[0]+[int(x) for x in np.linspace(.124,.862,6)*len(frames)]+[len(frames)-1]
        cmd=['ffmpeg','-loglevel','error','-nostdin','-y','-f','rawvideo','-pix_fmt','rgb24','-framerate','24','-s:v',f'{w}x{h}','-i','pipe:0','-an','-vf','vflip,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-threads','2','-crf','15','-preset','veryfast','-g','24','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(tmp)]
        t=time.time();p=sp.Popen(cmd,stdin=sp.PIPE)
        for i,f in enumerate(frames):
            cam=camera_at(f);a=st.view(cam,bytes_out=True);p.stdin.write(a)
            if i in key:
                idx=key.index(i);x=idx%4*376;y=idx//4*229
                im=Image.frombytes('RGB',(w,h),a).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
                board.paste(im.resize((376,211),Image.Resampling.LANCZOS),(x,y))
                dr.text((x+2,y+213),f"{shot['name']}   {f/24.:.3f} s",fill='#DCBF8F')
        p.stdin.close();assert p.wait()==0
        sp.run(['ffmpeg','-loglevel','error','-threads','2','-xerror','-i',str(tmp),'-f','null','-'],check=True)
        j=audit(tmp,len(frames));tmp.replace(out);frames_done+=len(frames)
        sec=time.time()-t
        item=dict(shot=k,start=frames[0],stop=frames[-1]+1,file=out.name,stats=j,sha256=hashlib.sha256(out.read_bytes()).hexdigest(),seconds=sec)
        board.save(out.with_suffix('.jpg'),quality=93)
        dev.write_text(json.dumps(item,indent=2))
        print(f"{time.ctime()} done {k} {shot['name']} {len(frames)} frames in {sec:.2f}. {frames_done} this session ({frames_done/(time.time()-t1):.2f} fps).",flush=True)
        if (dest/'stop-after-take').exists():return
    order=[dest/f'p{k:02d}.mp4' for k in range(len(L))]
    if all(f.is_file() and f.with_suffix('.json').is_file() for f in order):
        (dest/'list.txt').write_text(''.join("file '"+q.name+"'\n" for q in order),encoding='ascii')
        movie=dest/f'{tag}-picture.mp4'
        sp.run(['ffmpeg','-loglevel','error','-y','-f','concat','-i',str(dest/'list.txt'),'-an','-c:v','copy','-movflags','+faststart',str(movie)],check=True)
        print(audit(movie,TOTAL),flush=True)
if __name__=='__main__':
    ids=[int(v) for v in sys.argv[3:]]
    run(sys.argv[1],int(sys.argv[2]),ids or [2,16,32,3]+[j for j in range(len(L)) if j not in (2,16,32,3)])
