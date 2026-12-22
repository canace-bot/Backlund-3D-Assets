"""Cut directly from the graded reels. The master copies all ProRes picture packets."""
from timeline import *
from conform import tags,prores_meta,avc_meta
import sys,subprocess,json

delivery=home.parent/'贝克兰德_全片交付_20261215'
master=home/'post/Backlund.mov'
credit=(home/'发布署名.txt').read_text(encoding='utf-8').strip()
hevc_meta='hevc_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0'

def encode(dest,args,count):
    tmp=dest.with_name(dest.stem+'.part'+dest.suffix)
    subprocess.run(['ffmpeg','-v','warning','-nostdin','-y','-nostats',*args,*tags,'-metadata','title=贝克兰德 · BACKLUND',
        '-metadata','comment='+credit,'-movflags','+faststart+write_colr',str(tmp)],check=True)
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-of','json','-show_streams',str(tmp)]))
    v,a=[next(s for s in info['streams'] if s['codec_type']==kind) for kind in ['video','audio']]
    print(dest.name,v['nb_frames'],v['width'],v['height'],v['pix_fmt'],v['avg_frame_rate'],a['sample_rate'],a['duration'],flush=True)
    assert int(v['nb_frames'])==count and v['avg_frame_rate']=='24/1'
    assert float(v['start_time'])==float(a['start_time'])==0
    assert all(v.get(k)=='bt709' for k in ('color_primaries','color_transfer','color_space'))
    assert int(a['sample_rate'])==rate and a['channels']==2 and abs(float(a['duration'])-count/fps)<.001
    tmp.replace(dest)

def cut(last,proxy,name):
    codes=list(frames)[:list(frames).index(last)+1]
    count=sum(frames[c] for c in codes)
    folder=home/('checks' if proxy else 'post')
    suffix='_picture.mp4' if proxy else '.mov'
    manifest=folder/(name+'.ffconcat')
    content='ffconcat version 1.0\n'
    if proxy:
        content+=''.join(f"file '{k}{suffix}'\nduration {frames[k]/fps:.6f}\n" for k in codes)
    else:
        # Bound each trim inside its frame interval. ffconcat reads whole microseconds.
        for k,src,t,n in reels():
            file=('joins/' if k in joins else '')+k+suffix
            begin=(src*1000000+fps-1)//fps
            end=((src+n)*1000000)//fps
            content+=f"file '{file}'\ninpoint {begin}us\noutpoint {end}us\nduration {n/fps:.6f}\n"
    manifest.write_text(content,encoding='ascii')
    sound=home/'audio/Film.wav'
    args=['-f','concat','-safe','1','-i',str(manifest),'-i',str(sound),
          '-map','0:v:0','-map','1:a:0','-c:v','copy','-bsf:v',avc_meta if proxy else prores_meta]
    if last!='O':
        args+=['-af',f'atrim=end_sample={count*2000},afade=t=out:st={count/fps-.51}:d=0.51']
    if proxy:
        args+=['-c:a','aac','-b:a','320k']
        dest=folder/(name+'.mp4')
    else:
        args+=['-copyts','-c:a','copy' if last=='O' else 'pcm_s24le','-timecode','01:00:00:00']
        dest=master
    encode(dest,args,count)

def release(kind):
    args=['-threads','4','-i',str(master),'-map','0:v:0','-map','0:a:0','-map_metadata','-1','-write_tmcd','0','-c:a','aac','-b:a','320k']
    if kind=='share':
        target='贝克兰德_分享版_1920x800.mp4'
        effects='贝克兰德_仅音效_1920x800.mp4'
        args+=['-vf','scale=1920:800:flags=lanczos+accurate_rnd,format=yuv420p','-c:v','libx264','-preset','slow',
               '-crf','15','-profile:v','high','-level:v','4.1','-maxrate','28M','-bufsize','36M','-threads','9','-bsf:v',avc_meta]
    else:
        target='贝克兰德_4K_10bit.mp4'
        effects='贝克兰德_仅音效_4K.mp4'
        args+=['-vf','format=yuv420p10le','-c:v','libx265','-tag:v','hvc1','-profile:v','main10','-crf','14',
            '-preset','slow','-tune','grain','-x265-params','pools=9:frame-threads=3:colorprim=bt709:transfer=bt709:colormatrix=bt709:log-level=warning','-bsf:v',hevc_meta]
    encode(delivery/target,args,total)
    # Both sound versions use the same compressed video packets.
    encode(delivery/effects,['-i',str(delivery/target),'-i',str(home/'audio/FXOnly.wav'),
        '-map','0:v:0','-map','1:a:0','-map_metadata','-1','-c:v','copy',
        '-tag:v','avc1' if kind=='share' else 'hvc1','-c:a','aac','-b:a','320k'],total)

if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='review':cut(sys.argv[2],True,sys.argv[3])
    elif mode=='master':cut('O',False,'Backlund')
    elif mode in ('share','4k'):release(mode)
    else:raise ValueError(mode)
