"""Eight past ten. The watch last seen on the breakfast table, now hanging in a dark room."""
from stage import *
from minsk import metal
S.frame_end=180
C.diffuse_bounces=2
C.glossy_bounces=5
C.transmission_bounces=6
C.max_bounces=10
C.adaptive_threshold=.013
C.adaptive_min_samples=7
R.motion_blur_shutter=.478
cam=camera(86,11.2)
cam.data.dof.aperture_blades=11
cam.data.clip_start=.003
environment('courtyard_night',.074,1.893)
group('02 | The hunting case')
watch=obj('The lodger’s watch')
parts=library('vintage_pocket_watch')
for part in parts:
    part.parent=watch
    if 'hour_hand' in part.name:part.rotation_euler.y=radians(-91.4)
    if 'minute_hand' in part.name:part.rotation_euler.y=radians(-6.68)
    if 'second_hand' in part.name:hand=part
    if part.name=='vintage_pocket_watch':case=part
# Replace the low-poly transparent shell with a thin double-curved mineral crystal.
g=bmesh.new()
g.from_mesh(case.data)
bmesh.ops.delete(g,geom=[p for p in g.faces if p.material_index==0],context='FACES')
g.to_mesh(case.data)
g.free()
lensmat,t,out=material('Antique crystal')
pv=coord(t)
grain=noise(t,pv,769,3,.56,.37)
streak=noise(t,vec(t,'MULTIPLY',pv,(1,1,43)),72,4,.6)
dimple=node(t,'Bump',Height=add(t,grain,mul(t,streak,.123)),Strength=.471,Distance=.000002)
crystal=node(t,'BsdfGlass',Color=(.978,.988,.997),Roughness=.0141,IOR=1.499,Normal=dimple.outputs[0])
# Replace refractive caustics on the tiny enamel dial with the attenuated shadow ray.
passglass=node(t,'MixShader')
connect(t,passglass.inputs[0],node(t,'LightPath').outputs['Is Shadow Ray'])
connect(t,passglass.inputs[1],crystal.outputs[0])
connect(t,passglass.inputs[2],node(t,'BsdfTransparent',Color=(.884,.872,.846)).outputs[0])
connect(t,out.inputs[0],passglass.outputs[0])
profile=[(r,sqrt(.03931**2-r**2)-.03238) for r in np.linspace(0,.01174,35)]
profile+=[(r,h-.00055) for r,h in profile[::-1]]
revolve('Ground lens',(.00009,0,-.00009),profile[::-1],lensmat,watch,144,(pi/2,0,0))
# Add hairline scoring and remove the polygonal silhouette of the large engraved rim.
brass=metal('Pale rolled gold','baa07b',.269,.912)
ox=metal('Creases','423734',.356,.871)
for r,y,rad,m in [(.03065,.00167,.00036,brass),(.03082,.00065,.000079,ox),(.011744,-.005132,.000139,brass)]:
    rod('Rolled edge',[(r*cos(a),y,r*sin(a)) for a in np.arange(292)*tau/292],rad,m,watch,True)
band=D.materials['vintage_pocket_watch']
t=band.node_tree
b=shader(band)
n=b.inputs['Normal']
if n.is_linked:
    prev=n.links[0].from_socket
    scratches=noise(t,vec(t,'MULTIPLY',coord(t),(1.667,.381,.107)),3101,3,.52,.39)
    norm=node(t,'Bump',Height=scratches,Strength=.388,Distance=.000005,Normal=prev)
    connect(t,n,norm.outputs[0])
# Keep the chain length invariant as the watch settles.
rootlink=obj('Hook',p=(0,0,.04871))
watch.parent=rootlink
watch.location=(0,0,-.04871)
for j in range(25):
    path=[]
    for a in np.arange(48)*tau/48:
        xy=.00144*sin(a)
        path.append((xy*(j%2),xy*(1-j%2),.05019+j*.00454+.002969*cos(a)))
    rod('Fob chain',path,.000327,brass,cyclic=True)
for f in shutter_frames():
    t=(f-1)/24
    # Hold the full watch beside the type through the fade, without repeating a frame.
    u=(f-1-36*max(0,(f-100)/80)**2)/143
    q=.281*u+.719*u*u*(3-2*u)
    # Mechanical fifths. It falters on the bell's decay and then steps anticlockwise.
    beat=min(9,math.floor(5*t+.23))-max(0,math.floor(5*(t-2.289)+.21))*2
    key(hand,'rotation_euler',(0,radians(64+1.2*beat),0),f)
    key(rootlink,'rotation_euler',(.036*sin(4.128*t+.672)*exp(-.621*t),.054*sin(4.728*t-.47)*exp(-.541*t),
         -.054+.153*exp(-.392*t)*sin(2.327*t+.682)),f)
    eye=Vector((-.043+.16*q,-.155-.259*q,.019-.037*q))
    aimpoint=Vector((.0001+.0443*q,0,.0004+.00127*q))
    dial=rootlink.location+rootlink.rotation_euler.to_matrix()@Vector((0,-.00276,-.04871))
    focus=(dial-eye).dot((aimpoint-eye).normalized())
    lens(cam,f,eye,aimpoint,focus)
    key(cam.data.dof,'aperture_fstop',14.78-10.483*q,f)
group('03 | Gaslight and reflected moon')
light('North light',(-.152,-.119,.107),(.389,.589,1),.168,(.081,.156),ZERO)
light('Gas mantle',(.091,-.034,.102),(1,.493,.172),.153,(.025,.139),ZERO)
light('Edge',(0,.047,.087),(1,.782,.522),.242,(.178,.048),ZERO)
light('Window',(.116,-.144,-.121),(.418,.632,1),.094,(.156,.099),ZERO)
light('Window bar',(-.176,-.096,-.034),(1,.397,.146),.061,(.021,.145),ZERO)
for src in (D.objects['North light'],D.objects['Window']):
    src.visible_glossy=False
    src.visible_transmission=False
# Narrow blades of cool, raking light define the engraved rim.
for j in range(3):
    light('Leaded glass',(-.107+j*.029,-.045,.189),(.718,.814,1),.036,(.021,.096),ZERO)
# Use the same crimson moon that was above the tower in E.
moon=plate('Nocturne in the crystal',assets/'Heights.png',-1.741,25.614,-(819-104)*25.614/1920+.106,1,13.973)
moon.location.x=-(1297-960)*25.614/1920+.093
moon.visible_camera=False
t=moon.data.materials[0].node_tree
e=t.nodes.get('Emission')
c=e.inputs[0].links[0].from_socket
bright=vec(t,'MULTIPLY',c,c)
connect(t,e.inputs[0],vec(t,'SCALE',bright,4.127))
group('04 | The room after dark')
walnut=textured('Worn walnut','wood_table_worn',.946,(.111,.048,.023),.582,0,.002)
dark=plain('Night','08090e',.71)
box('Shadow',(0,1.52,0),(4.7,.148,3.383),dark)
for j in range(9):box('Wainscot',(-.405+.089*j,.731,.139),(.084,.182,.983),walnut,.005)
rng=random.Random(929)
for i in range(17):
    x=rng.uniform(-.516,.416)
    y=rng.uniform(.38,.617)
    z=rng.uniform(-.14,.193)
    if abs(x)<.114:continue
    lamp=glow('Streetlight',(1,.411,.138) if i%4 else (.362,.552,1),rng.uniform(.277,1.934))
    cylinder('Distant gas lamp',(x,y,z),rng.uniform(.003,.009),.0132,lamp,n=16)

