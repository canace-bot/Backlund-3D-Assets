"""Develop one shot to a self-contained 24 fps review clip. No concatenation."""
from finish import base,develop
import sys,subprocess,wave

titles={'A':('红月下的塔索克河',120),'B':('明斯克街15号',96),'C':('尚温的早餐',96),'D':('蒸汽站台',96),'E':('高地钟楼',120)}
out=base.parent/'贝克兰德_短样片_20261214'
def encode(folder):
    code=folder[0].upper()
    title,count=titles[code]
    out.mkdir(exist_ok=True)
    dest=out/(code+'_'+title+'.mp4')
    media=base/'renders'
    sound=media/(code+'.wav')
    files=[media/folder/f'{code}_{i:04}.exr' for i in range(1,count+1)]
    assert all(f.is_file() for f in files)
    with wave.open(str(sound),'rb') as a:assert a.getnframes()==count*2000
    path=media/(code+'.mp4')
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-y','-f','rawvideo','-pixel_format','rgb48le','-video_size','2400x1000','-framerate','24','-i','pipe:0',
        '-i',str(sound),'-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setsar=1,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709',
        '-colorspace','bt709','-color_range','tv','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264',
        '-preset','slow','-crf','11','-profile:v','high','-level:v','5.1','-threads','7','-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709:keyint=48:aq-mode=3:aq-strength=0.78:deblock=-1,-1',
        '-c:a','aac','-b:a','320k','-ar','48000','-metadata','title=贝克兰德  ·  '+code+'  '+title,'-movflags','+faststart',str(path)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as p:
        for i,f in enumerate(files,1):
            a=develop(f)
            assert a.shape==(1000,2400,3)
            p.stdin.write(a.tobytes())
            if not i%12:print(code,i,'/',count,flush=True)
        p.stdin.close()
        if p.wait()!=0:raise RuntimeError('H.264 encode failed')
    subprocess.run(['ffmpeg','-v','error','-xerror','-nostdin','-i',str(path),'-f','null','-'],check=True)
    path.replace(dest)
    print(dest,dest.stat().st_size)

if __name__=='__main__':encode(sys.argv[1])
