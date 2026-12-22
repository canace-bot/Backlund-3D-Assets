"""Near-camera passes. The plates on either side keep their original frame numbers."""
import sys, time
from pathlib import Path
home=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(home/'source'))
from stage import *

code,*options=sys.argv[sys.argv.index('--')+1:]
test='proof' in options
S.frame_end=24 if code=='KL' else 28
R.film_transparent=True
R.motion_blur_shutter=.467
R.image_settings.file_format='OPEN_EXR'
R.image_settings.color_mode='RGBA'
R.image_settings.color_depth='16'
R.image_settings.exr_codec='PIZ'
C.max_bounces=4
C.diffuse_bounces=1
C.adaptive_threshold=.014
C.adaptive_min_samples=8

if code=='KL':
    from people import walker
    environment('venice_dawn_1',.088,1.846)
    cam=camera(42.6,2.63)
    group('02 | Crossing the threshold')
    walker('Late for evensong',(.624,.395,0),pi,1.284,.371,height=1.79,coat='352f2d',
           trim='272427',umbrella='201e22',hat='bowler',gait='35_01')
    rim=light('Street behind',(.771,1.47,2.372),(1,.617,.321),168,(1.164,1.734),(0,.41,1.1))
    key(rim.data,'color',(1,.617,.321),9)
    key(rim.data,'color',(.472,.659,1),16)
    light('Sky at the porch',(-1.32,-.02,2.36),(.714,.732,.812),33,(1.577,1.05),(0,.41,1.1))
    light('Stone bounce',(-.311,-.87,.197),(1,.697,.446),8.62,(1.064,1.507),(0,.41,1.1))
    for f in shutter_frames():
        x=(f-12.5)*.431/24
        lens(cam,f,Vector((x,0,1.094)),(x,1,1.136),18.48)
else:
    assert code=='MA'
    from harbour import iron,steel,wood,brass,cord
    environment('venice_dawn_1',.134,.871)
    cam=camera(35.2,3.74)
    group('02 | Passing rigging')
    spar=obj('River sail')
    cylinder('Tarred mast',ZERO,.136,3.78,wood,spar,64)
    for z in [-.296,.116,.207]:
        cylinder('Band',(0,0,z),.144,.037,iron,spar,64,lip=.004)
        for i in range(14):
            a=i*tau/14
            cylinder('Stud',(.145*cos(a),.145*sin(a),z),.0067,.007,brass,spar,12,(0,pi/2,a))
    for i in range(3):
        q=tau*i/3
        helix=[]
        for a in np.linspace(0,6.7*pi,527):
            r=.151+.008*cos(15.13*a+q)
            helix.append((r*cos(a),r*sin(a),-.116+.0055*a+.008*sin(15.13*a+q)))
        rod('Wet binding',helix,.0094,cord,spar)
        for s,dx in [(-1,.15),(1,.226)]:
            points=[(dx*s+.216*s*z+.007*sin(87*z+q),-.04+.008*cos(87*z+q),z) for z in np.linspace(-.8,.92,263)]
            rod('Shroud',points,.0083,cord,spar)
    light('Evening rim',(1.73,1.611,1.172),(1,.47,.239),215,(.67,1.296),(0,.948,0))
    light('Quay',(-1.483,.413,.621),(.479,.652,1),19,(1.664,1.342),(0,.948,0))
    light('Last window',(.374,-.279,-.43),(1,.618,.386),3.61,(.737,.447),(0,.948,0))
    for f in shutter_frames():
        t=(f-14)/24
        key(spar,'location',(-1.834*t,.94+.106*t,.012+.071*sin(2.79*t+.382)),f)
        key(spar,'rotation_euler',(.061*sin(2.781*t),-.087+.03*cos(2.41*t+.427),.086*t),f)
        lens(cam,f,Vector((0,0,0)),(0,1,0),24.)
uniform_motion()
R.resolution_x,R.resolution_y=(768,320) if test else (3840,1600)
C.samples=9 if test else 96
if test:
    C.device='CPU'
    C.denoising_use_gpu=False
else:
    pref=bpy.context.preferences.addons['cycles'].preferences
    pref.compute_device_type='OPTIX'
    pref.refresh_devices()
    for dev in pref.devices:dev.use=dev.type=='OPTIX'
    assert any(d.use for d in pref.devices)
    C.device='GPU'
folder=home/('tests/handles' if test else 'renders/handles')/code
folder.mkdir(exist_ok=True,parents=True)
if not test:
    bpy.ops.wm.save_as_mainfile(filepath=str(home/'scenes'/f'{code}_foreground.blend'),relative_remap=True,compress=True)
for f in range(1,S.frame_end+1):
    dest=folder/f'{code}_{f:04}.exr'
    if dest.exists():continue
    S.frame_set(f)
    t=time.perf_counter()
    partial=dest.with_suffix('.work.exr')
    R.filepath=str(partial)
    bpy.ops.render.render(write_still=True)
    partial.replace(dest)
    print('PASS',code,f,round(time.perf_counter()-t,2),flush=True)
print('READY',code,flush=True)
