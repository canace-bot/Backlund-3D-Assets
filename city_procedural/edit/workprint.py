"""Private 24fps motion rushes and exactly-timed mixed workprint. Not final."""
from production import *
LENS_DIR=HERE/'rushes';LENS_DIR.mkdir(exist_ok=True)
FILE=LENS_DIR/'Backlund_workprint_960.mp4'
def rolling(st,idx):
    shot=SHOTS[idx-1];first,end=shot['firstFrame'],shot['endFrameExclusive'];n=end-first
    label='rush%02d'%idx;p=LENS_DIR/(label+'.mp4');temp=LENS_DIR/(label+'.stage.mp4')
    args=['ffmpeg','-hide_banner','-v','error','-nostats','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','960x540','-framerate','24','-i','pipe:0','-an','-vf','vflip,scale=out_color_matrix=bt709:out_range=limited:in_range=full,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','15','-threads','3','-g','48','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','24000',str(temp)]
    t0=time.time();write=subprocess.Popen(args,stdin=subprocess.PIPE)
    try:
        for f in range(first,end):write.stdin.write(st.draw(f/24.,True))
    finally:
        write.stdin.close();code=write.wait()
    assert code==0
    validate(temp,n,(960,540));temp.replace(p)
    print(label,n,round(time.time()-t0,2),flush=True)
def cut():
    q=LENS_DIR/'list.txt'
    q.write_text(''.join("file 'rush%02d.mp4'\nduration %.6f\n"%(m['id'],m['end']-m['start']) for m in SHOTS),encoding='utf8')
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(q),'-i',str(AUDIO),'-c:v','copy','-c:a','aac','-b:a','224k','-t','120','-video_track_timescale','24000','-movflags','+faststart',str(FILE)],check=True)
    validate(FILE,2880,(960,540),True,True)
    print('Workprint locked',FILE,FILE.stat().st_size,flush=True)
if __name__=='__main__':
    args=sys.argv[1:]
    if args[0]=='cut':cut()
    else:
        st=Stage(960,540,modules=(['bk_arch','bk_transit'] if 'base' in args else None))
        for i in args:
            if i.isnumeric():rolling(st,int(i))
        if 'mix' in args:cut()
