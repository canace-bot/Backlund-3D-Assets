"""Shoot only the extra frames on either side of the editorial cuts. Blender 5.0."""
import bpy, importlib, sys, time
from pathlib import Path
home=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(home/'source'))
from timeline import frames
from stage import S, R, C, D, uniform_motion
import stage

code,*options=sys.argv[sys.argv.index('--')+1:]
# Pre-roll, post-roll, approved sample ceiling. The source clock never changes.
before,after,spp={
    'F':(0,17,108),'G':(5,11,112),'H':(15,7,112),'I':(7,7,108),
    'J':(8,12,104),'L':(0,13,108),'M':(11,13,108),'N':(17,12,120),'O':(20,0,120)
}[code]
last=frames[code]
test='proof' in options
matte=code=='H' and 'matte' in options
folder=home/('tests/handles' if test else 'renders/handles')/code
if matte:folder=home/'renders/mattes'
folder.mkdir(exist_ok=True,parents=True)
stage.shutter_frames=lambda:range(-4-before,S.frame_end+6+after)
if code=='M':
    # Keep the original hoist sound cue list untouched.
    import derrick
    derrick.root=folder
    (folder/'checks').mkdir(exist_ok=True)
importlib.import_module(code)
uniform_motion()
assert S.frame_end==last and R.use_motion_blur
for action in D.actions:
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for c in bag.fcurves:
                    pts=c.keyframe_points
                    if len(pts)==2 and pts[0].interpolation=='LINEAR':
                        c.extrapolation='LINEAR'
# Continue the tangent of the camera rig where a polynomial ease would reverse.
if code in 'HJM':
    for obj in [S.camera,S.camera.data]:
        a=obj.animation_data.action
        for c in a.layers[0].strips[0].channelbag(obj.animation_data.action_slot).fcurves:
            y0,y1=c.evaluate(1),c.evaluate(last)
            left=(c.evaluate(2)-c.evaluate(0))*.5
            right=(c.evaluate(last+1)-c.evaluate(last-1))*.5
            for pt in c.keyframe_points:
                x=pt.co.x
                if x<1:pt.co.y=y0+left*(x-1)
                if x>last:pt.co.y=y1+right*(x-last)
            c.update()

R.resolution_x,R.resolution_y=(768,320) if test else (3840,1600)
C.samples=6 if test else spp
R.image_settings.file_format='OPEN_EXR'
R.image_settings.color_depth='16'
R.image_settings.exr_codec='PIZ'
take=[*range(1-before,1),*range(last+1,last+after+1)]
if matte:
    # Opaque white for water, black for the stone, transparent for the defocused courtyard.
    take=range(last-13,last+after+1)
    C.device='CPU'
    C.samples=12
    C.use_denoising=C.use_adaptive_sampling=False
    C.max_bounces=0
    R.film_transparent=R.use_border=True
    R.border_min_x=.59
    R.image_settings.color_mode='RGBA'
    fountain=D.collections['05 | The fountain and the lion masks']
    for ob in S.objects:
        ob.hide_render=ob!=S.camera and ob.name not in fountain.objects
    for m in {slot.material for ob in fountain.objects for slot in ob.material_slots}|{D.materials['Entrained air']}:
        t=m.node_tree
        t.nodes.clear()
        light=t.nodes.new('ShaderNodeEmission')
        light.inputs['Strength'].default_value=float(m.name=='Entrained air')
        t.links.new(light.outputs[0],t.nodes.new('ShaderNodeOutputMaterial').inputs[0])
elif test:
    C.device='CPU'
    C.denoising_use_gpu=False
    C.adaptive_min_samples=3
    C.adaptive_threshold=.061
else:
    pref=bpy.context.preferences.addons['cycles'].preferences
    pref.compute_device_type='OPTIX'
    pref.refresh_devices()
    for dev in pref.devices:dev.use=dev.type=='OPTIX'
    assert any(d.use for d in pref.devices)
    C.device='GPU'

if test and 'ends' in options:
    take=sorted(set([take[0],take[-1],*([0] if before else []),*([last+1] if after else [])]))
print('HANDLES',code,take,len(S.objects),R.motion_blur_shutter,flush=True)
for f in take:
    dest=folder/f'{code}_{f:04}.exr'
    if dest.exists():continue
    S.frame_set(f)
    t=time.perf_counter()
    partial=dest.with_suffix('.work.exr')
    R.filepath=str(partial)
    bpy.ops.render.render(write_still=True)
    partial.replace(dest)
    print('NEW',code,f,'seconds',round(time.perf_counter()-t,2),dest.stat().st_size,flush=True)
print('READY',code,flush=True)
