"""Three-second controlled city bend on the inherited camera baseline; no score, no titles."""
from doppel import *
import subprocess, json,time
OUT=PROJECT/'review'/'bend';OUT.mkdir(parents=True,exist_ok=True)
def take(i):
    u=i/72.
    a=math.sin(u*math.pi*.5)
    eye=(101.32+u*29.21,391.21+.76*a-.79*math.sin(u*math.pi),14.38-8.845*u*(.38+.62*u))
    aim=(155.365+u*15.29,398.34+2.23*a,8.89-6.5*a)
    return Visit(eye,aim,49.2+i/24.,.986)
def rows():
    for i in range(72):
        c=take(i)
        yield dict(frame=i,time=round(c.t,6),eye=c.eye.tolist(),aim=c.focus.tolist(),fl=c.fl)
if __name__=='__main__':
    tag=sys.argv[1];assert tag=='base' or tag.startswith('run') 
    before=tag=='base'
    f=OUT/(tag+'.mp4')
    (OUT/(tag+'-curve.json')).write_text(json.dumps(list(rows()),indent=1),encoding='utf-8')
    s=Stage(3840,2160,modules=SECTORS,quality=1) if before else World(3840,2160,quality=1)
    args=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s:v','3840x2160','-r','24','-i','pipe:0','-an','-vf','vflip,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','h264_nvenc','-preset','p4','-rc','vbr','-cq','15','-b:v','64M','-maxrate','110M','-bufsize','120M','-g','24','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(f)]
    proc=subprocess.Popen(args,stdin=subprocess.PIPE)
    start=time.monotonic()
    try:
        for i in range(72):
            cam=take(i);pix=s.view(cam,bytes_out=True)
            assert len(pix)==24883200
            proc.stdin.write(pix)
            if i%12==0:print(tag,i,round(time.monotonic()-start,2),flush=True)
    finally:proc.stdin.close()
    assert proc.wait()==0
    print('completed',tag,time.monotonic()-start,flush=True)
    subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,r_frame_rate,nb_frames,duration',str(f)],check=True)
