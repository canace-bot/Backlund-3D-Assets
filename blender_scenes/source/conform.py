"""Develop locked EXRs to individual editorial masters. 24p, full aperture 2.40:1."""
from develop import base, develop, cv2, np, sys, subprocess

dirs=dict(zip('ABCDE',['Aster','Bronze','Cinder','Departure','Ember']))
W,H=3840,1600
prores_meta='prores_metadata=color_primaries=bt709:color_trc=bt709:colorspace=bt709'
avc_meta='h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0'
tags=['-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-color_range','tv']
to_709=('scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,'
        'setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709')
def write_master(code,count):
    dest=base/'post'/(code+'.mov')
    if dest.exists():return
    source='O' if code=='O_clean' else code
    folder=base/'renders'/dirs.get(source,source)
    files=[folder/f'{source}_{f:04d}.exr' for f in range(1,count+1)]
    assert all(x.is_file() for x in files),f'Incomplete {code}'
    work=dest.with_suffix('.part.mov')
    enc=subprocess.Popen(['ffmpeg','-nostdin','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb48le',
        '-s',f'{W}x{H}','-framerate','24','-i','pipe:0','-vf',to_709,'-pix_fmt','yuv422p10le',
        *tags,'-c:v','prores_ks','-profile:v','3','-vendor','apl0','-threads','4','-bsf:v',prores_meta,'-movflags','+write_colr','-timecode','01:00:00:00',str(work)],stdin=subprocess.PIPE)
    if code=='O':from letterpress import finish
    for n,f in enumerate(files,1):
        frame=develop(f)
        if code=='O':frame=finish(frame,n)
        if frame.shape[:2]!=(H,W):
            # The five approved shots are conformed from the original scene-linear sequences.
            frame=cv2.resize(frame,(W,H),interpolation=cv2.INTER_LANCZOS4)
        enc.stdin.write(memoryview(frame))
        if n%12==0:print(code,n,'/',count,flush=True)
    enc.stdin.close()
    assert enc.wait()==0
    work.replace(dest)
    # Review copy made from the ProRes media that will actually be cut together.
    subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-y','-i',str(dest),'-an','-map','0:v',
        '-vf','scale=1920:800:flags=lanczos,format=yuv420p',*tags,'-c:v','libx264','-crf','15','-threads','5',
        '-preset','fast','-bsf:v',avc_meta,'-movflags','+faststart+write_colr',str(base/'checks'/f'{code}_picture.mp4')],check=True)
    print('Ready',dest,flush=True)
if __name__=='__main__':
    for take in sys.argv[1:]:
        if take=='O_clean':write_master(take,180)
        else:write_master(take[0],int(take[1:]))
