"""Assemble relative media in the Video Editing workspace. No scene rendering."""
from pathlib import Path
import bpy,sys
home=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(home/'source'))
from timeline import *
test='trial' in sys.argv
bpy.ops.wm.read_factory_settings(app_template='Video_Editing')
bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene
s.name='贝克兰德 · BACKLUND'
s.frame_start=1
s.frame_end=total
s.sync_mode='AUDIO_SYNC'
r=s.render
r.resolution_x,r.resolution_y=3840,1600
r.resolution_percentage=100
r.fps,r.fps_base=fps,1
r.use_sequencer=True
r.image_settings.file_format='FFMPEG'
r.ffmpeg.format='MPEG4'
r.ffmpeg.codec='H264'
r.ffmpeg.constant_rate_factor='HIGH'
r.ffmpeg.audio_codec='AAC'
r.ffmpeg.audio_bitrate=320
r.ffmpeg.audio_mixrate=48000
r.ffmpeg.audio_channels='STEREO'
r.filepath='//Backlund_recut'
s.view_settings.view_transform='Standard'
s.view_settings.look='None'
s.sequencer_colorspace_settings.name='sRGB'
e=s.sequence_editor_create()
e.use_prefetch=False
for i,text in enumerate(['音乐 · MUSIC','现场与动作 · FX','底色 · BLACK','剪辑 · PICTURE','片名 · TYPE','转场 · BRIDGES'],1):
    e.channels[i].name=text
for i,name in enumerate(('Violin','Continuity'),1):
    a=e.strips.new_sound(name,str(home/f'audio/{name}.wav'),i,1)
    a.show_waveform=True
    a.color_tag='COLOR_04' if i==1 else 'COLOR_05'
    a.select=False
    assert a.frame_duration==total
matte=e.strips.new_effect('Closing black','COLOR',3,starts['O']+1,length=frames['O'])
matte.color=(0.,0.,0.)
matte.select=False
for i,(k,count) in enumerate(frames.items(),1):
    first=starts[k]+1
    name=f'{i:02}   {k}  ·  {places[k]}'
    src=home/'post'/('O_clean.mov' if k=='O' else f'{k}.mov')
    if test and not src.exists():continue
    s.timeline_markers.new(f'{i:02}  {places[k]}',frame=first)
    v=e.strips.new_movie(name,str(src),channel=4,frame_start=first)
    assert v.frame_duration==count and v.fps==fps
    v.use_float=True
    v.select=False
    v.color_tag='COLOR_07' if k in 'ABCDE' else 'COLOR_06'
    if k=='O':
        v.blend_type='ALPHA_OVER'
        for f in range(148,175):
            u=(174-f)/26
            v.blend_alpha=u*u*(3-2*u)
            v.keyframe_insert(data_path='blend_alpha',frame=starts['O']+f)
    print(k,v.frame_start,v.frame_final_end-1,v.fps,v.colorspace_settings.name,flush=True)
title=e.strips.new_image('贝克兰德 · 片名 16-bit',str(home/'edit/Type/T_0080.png'),5,starts['O']+80)
for f in range(81,174):title.elements.append(f'T_{f:04}.png')
title.frame_final_duration=94
print('Engraving',len(title.elements),title.frame_duration,title.frame_final_duration,title.transform.scale_x)
title.transform.offset_x=856
title.use_float=True
title.blend_type='ALPHA_OVER'
title.color_tag='COLOR_02'
title.select=False
for pair,(a,b) in joins.items():
    src=home/'post/joins'/f'{pair}.mov'
    if test and not src.exists():continue
    first=starts[pair[1]]+a+1
    v=e.strips.new_movie(f'{pair}  ·  {places[pair[0]]} → {places[pair[1]]}',str(src),channel=6,frame_start=first)
    assert v.frame_duration==b-a and v.fps==fps
    v.use_float=True
    v.blend_type='REPLACE'
    v.color_tag='COLOR_03'
    v.select=False
e.active_strip=next(v for v in e.strips if v.name.startswith('01 '))
s.frame_set(s.frame_start)
dst=home/('checks/sequence_trial.blend' if test else 'Backlund_Edit.blend')
bpy.ops.wm.save_as_mainfile(filepath=str(dst),relative_remap=True,compress=True)
