"""Blender 5.0.  Build tests or render the approved new scene, one EXR at a time."""
import bpy, sys, time, importlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'source'))
code,tag,w,spp,selection,*switch=sys.argv[sys.argv.index('--')+1:]
assert len(code)==1 and 'F'<=code<='Z'
scene=root/'scenes'/f'{code}.blend'
final=tag=='final'
if 'open' in switch or final:
    bpy.ops.wm.open_mainfile(filepath=str(scene),load_ui=False)
else:
    from stage import uniform_motion
    importlib.import_module(code)
    uniform_motion()

S=bpy.context.scene
R=S.render
pref=bpy.context.preferences.addons['cycles'].preferences
pref.compute_device_type='OPTIX'
pref.refresh_devices()
for dev in pref.devices:dev.use=dev.type=='OPTIX'
assert any(d.use for d in pref.devices)
if 'cpu' in switch:
    assert 'draft' in switch and not final and 'save' not in switch
    S.cycles.device='CPU'
    S.cycles.denoising_use_gpu=False
else:S.cycles.device='GPU'
R.resolution_x=int(w)
R.resolution_y=round(int(w)*5/12)
S.cycles.samples=int(spp)
for option in switch:
    if option.startswith('crop='):
        assert not final and 'save' not in switch
        R.use_border=True
        R.use_crop_to_border=True
        R.border_min_x,R.border_max_x,R.border_min_y,R.border_max_y=map(float,option[5:].split(','))
if 'draft' in switch:
    S.cycles.adaptive_threshold=.048
    S.cycles.adaptive_min_samples=3
if 'still' in switch:R.use_motion_blur=False
R.image_settings.file_format='OPEN_EXR'
R.image_settings.color_depth='16'
R.image_settings.exr_codec='PIZ'
out=root/'renders'/code if final else root/'tests'/tag
out.mkdir(parents=True,exist_ok=True)
if 'save' in switch:
    S.frame_set(1)
    for mat in [*bpy.data.materials,S.world]:
        t=mat.node_tree
        if not t or any(n.type=='FRAME' for n in t.nodes):continue
        def column(n,d):
            if n in depth and depth[n]>=d:return
            depth[n]=d
            for s in n.inputs:
                for link in s.links:column(link.from_node,d+1)
        depth={}
        for n in t.nodes:
            if n.type.startswith('OUTPUT_'):column(n,0)
        offsets={}
        for n,d in depth.items():
            n.location=(520-285*d,offsets.get(d,370))
            offsets[d]=n.location.y-(615 if n.type in ['BSDF_PRINCIPLED','TEX_IMAGE','VOLUME_PRINCIPLED'] else 340)
            n.select=False
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                v=area.spaces.active
                v.overlay.show_overlays=False
                v.region_3d.view_perspective='CAMERA'
                v.clip_end=S.camera.data.clip_end
                v.shading.color_type='MATERIAL'
    R.filepath='//../renders/'+code+'/'+code+'_'
    bpy.ops.wm.save_as_mainfile(filepath=str(scene),relative_remap=True,compress=True)
if final:
    assert R.use_motion_blur and S.frame_start==1
selected=[]
if selection=='all':selection=f'1-{S.frame_end}'
if selection!='none':
    for block in selection.split(','):
        if '-' in block:
            a,b=map(int,block.split('-'))
            selected.extend(range(a,b+1))
        else:selected.append(int(block))
print('Scene',code,tag,'frames',S.frame_end,'width',w,'samples',spp,'motion',R.motion_blur_shutter,'objects',len(S.objects),flush=True)
for i in selected:
    assert 1<=i<=S.frame_end
    dest=out/f'{code}_{i:04}.exr'
    if dest.exists():continue
    start=time.perf_counter()
    partial=dest.with_name(dest.stem+'_work.exr')
    S.frame_set(i)
    R.filepath=str(partial)
    bpy.ops.render.render(write_still=True)
    partial.replace(dest)
    elapsed=time.perf_counter()-start
    print('SHOT',code,i,'in %.2fs'%elapsed,flush=True)
    if final:
        with (root/'logs'/f'{code}_timing.csv').open('a',encoding='utf8') as timings:
            timings.write(f'{i},{elapsed:.3f},{dest.stat().st_size}\n')
print('DONE',code,tag,flush=True)
