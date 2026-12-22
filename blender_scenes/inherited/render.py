"""Build or open one independent short insert. E.g. blender -b -P source/render.py -- A pass1 960 12 1,61,120"""
import sys, bpy, time
from pathlib import Path
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'source'))
shot,run,width,samples,frames,*opts=sys.argv[sys.argv.index('--')+1:]
film=base/(shot+'.blend')
if 'open' in opts:
    bpy.ops.wm.open_mainfile(filepath=str(film))
else:
    from stage import *
    import importlib
    importlib.import_module(shot)
    uniform_motion()
S=bpy.context.scene
R=S.render
pref=bpy.context.preferences.addons['cycles'].preferences
pref.compute_device_type='OPTIX'
pref.refresh_devices()
for dev in pref.devices:dev.use=dev.type=='OPTIX'
S.cycles.device='GPU'
R.resolution_x=int(width)
R.resolution_y=round(int(width)*5/12)
S.cycles.samples=int(samples)
if 'quick' in opts:
    R.use_motion_blur=False
    S.cycles.adaptive_threshold=.06
    S.cycles.adaptive_min_samples=2
    S.cycles.max_bounces=3
if 'raw' in opts:
    R.image_settings.file_format='OPEN_EXR'
    R.image_settings.color_depth='16'
    R.image_settings.exr_codec='PIZ'
out=base/'renders'/run
out.mkdir(parents=True,exist_ok=True)
if 'save' in opts:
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
    R.filepath='//renders/'+shot+'/'+shot+'_'
    bpy.ops.wm.save_as_mainfile(filepath=str(film),relative_remap=True,compress=True)
selected=[]
if frames!='none':
    for block in frames.split(','):
        if '-' in block:
            a,b=map(int,block.split('-'))
            selected.extend(range(a,b+1))
        else:selected.append(int(block))
for f in selected:
    assert 1<=f<=S.frame_end
    stamp=time.perf_counter()
    dest=out/('%s_%04d%s'%(shot,f,R.file_extension))
    if 'resume' in opts and dest.exists():continue
    S.frame_set(f)
    R.filepath=str(dest)
    bpy.ops.render.render(write_still=True)
    print('SHOT',shot,f,'in %.2fs'%(time.perf_counter()-stamp),flush=True)

