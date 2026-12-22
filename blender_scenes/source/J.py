"""St George's. Crossing from the boiler gallery to the engine beds."""
from stage import *
from minsk import metal
from steam import plume,haze
from drops import spray
from people import walker

S.frame_end=144
R.motion_blur_shutter=.453
C.max_bounces=5
C.adaptive_threshold=.016
C.adaptive_min_samples=6
C.volume_max_steps=29
C.volume_step_rate=4.09
rng=random.Random(131)
U=rng.uniform
ax=(0,pi/2,0)
front=(pi/2,0,0)
cam=camera(36,2.967)
cx=-2.249
zc=2.232
rr=2.526
meter=Vector((-3.741,-5.76,1.743))
for f in shutter_frames():
    u=(f-1)/(S.frame_end-1)
    move=u*u*(3-2*u)
    depart=.5+.5*math.tanh((u-.179)*12.27)
    dolly=.034*u+.194*move+.772*move*depart
    pan=.5+.5*math.tanh((u-.344)*6.119)
    eye=Vector((-4.033+7.314*dolly,-6.94-6.373*dolly,1.771-.893*move+.073*sin(tau*u)))
    aimpoint=eye+Vector((.179-.173*pan-.223*dolly,1,-.017+.072*pan+.062*dolly))
    change=.5+.5*math.tanh((u-.201)*23.93)
    lens(cam,f,eye,aimpoint,1/((1-change)/max(.421,(meter-eye).length-.042)+change/(-eye.y-.621)))
environment('courtyard_night',.081,1.24)
light('Window to the left',(-9.416,1.185,7.356),(.576,.762,1),3421,(5.916,8.12),(-1,-1,1.828))
light('Backlight',(-2.63,9.2,7.27),(.839,.894,1),3978,(8.914,6.934),(-1.611,0,1.311))
light('Roof glass',(.14,2.61,11.88),(.566,.723,1),1287,(9.42,3.27),(.012,-.71,2.749))
light('From the ashes',(3.169,-6.591,1.364),(1,.342,.093),227,(4.336,.87),(1.3,.12,1.51))
light('Firebox',(8.446,5.061,2.436),(1,.319,.085),2282,(6.031,2.433),(1,.562,1.3))
light('The annealing pit',(-1.814,-.941,-1.674),(1,.257,.058),274,(3.57,.681),(cx,0,1.844))
light('Glimmer behind the glass',(-5.331,-6.218,2.27),(.586,.758,1),19,(1,1.72),meter)
light('Glint on the bezel',(-3.08,-6.083,1.514),(1,.521,.218),3.59,(.103,.896),meter)
light('Boiler house window',(-4.076,-7.437,2.731),(.769,.871,1),52,(1.12,.654),meter).visible_glossy=False
light('Oil lamp',(-2.978,-6.898,1.217),(1,.578,.277),24,(.481,.622),meter).visible_glossy=False
group('02 | Iron and oil')
iron=metal('Black oxide','2c2925',.366,.865)
brass=metal('Oiled bronze','ad7233',.341,.896)
enamel=metal('Coach green','163637',.329,.326)
oxide=metal('Red lead','702616',.496,.49)
gold=metal('Banded leaf','b0834a',.385,.846)
steel=plain('Ground steel','a19e96',.281,.948,.156)
coal=plain('Soot','161412',.619)
leather=textured('Bitumen and leather','brown_leather',.817,(.242,.218,.195),.674,0,.001)
wall=textured('Mill foundation','worn_brick_wall',4.771,(.235,.184,.147),.68,0,.021,.143)
ashlar=textured('Engine bed','large_sandstone_blocks_01',3.71,(.428,.383,.342),.553,0,.0137,.22)
for mat,c in [(iron,'2a2725'),(enamel,'193632'),(oxide,'6b2718'),(brass,'b08446'),(steel,'928b82')]:
    t=mat.node_tree
    b=shader(mat)
    p=coord(t)
    aged=photo(t,ph/'rust_coarse_01'/'Diffuse.jpg',vec(t,'SCALE',p,1.245))
    pits=noise(t,p,13.81,5,.74,.172)
    scratches=photo(t,ph/'rust_coarse_01'/'Displacement.jpg',vec(t,'SCALE',p,1.716),False)
    rubbed=noise(t,vec(t,'MULTIPLY',p,(1,1,7.7)),21.68,4,.68)
    mottled=noise(t,p,6.7,6,.672,.23)
    state=add(t,mul(t,mottled,.766),mul(t,scratches,.527))
    mixin=bias(t,add(t,state,mul(t,pits,.521)),5.812,-5.941,True)
    deep=mix(t,.423,c,aged,'MULTIPLY')
    connect(t,b.inputs['Base Color'],mix(t,mixin,deep,'614935' if mat!=steel else '928271'))
    connect(t,b.inputs['Roughness'],bias(t,add(t,state,mul(t,rubbed,.522)),.503,-.223 if mat==steel else -.035,True))
    connect(t,b.inputs['Coat Roughness'],bias(t,rubbed,.579,-.089,True))
    marks=add(t,pits,add(t,mul(t,rubbed,.35),mul(t,scratches,.681)))
    connect(t,b.inputs['Normal'],node(t,'Bump',Height=marks,Distance=.000297 if mat==steel else .00172,Strength=.68).outputs[0])

group('03 | Indicating pressure')
gauge=obj('Compound gauge',p=meter)
gauge.rotation_euler=(.037,.028,-.193)
def face_disc(name,p,r,length,mat,parent=gauge,n=96,bead=.003):
    return cylinder(name,p,r,length,mat,parent,n,front,bead)
face_disc('Back shell',(0,.078,0),.217,.114,iron,n=144,bead=.012)
revolve('Rolled bronze rim',ZERO,[(.187,-.033),(.211,-.042),(.222,-.025),(.224,-.009),(.221,-.001),
    (.221,.013),(.223,.014),(.221,.023),(.216,.025),(.212,.032),(.206,.034),(.204,.037),(.198,.036),(.194,.031),
    (.185,.017),(.184,.012),(.184,-.002),(.201,-.01),(.187,-.033)],brass,gauge,192,front)
for r in (.211,.219):
    rod('Turning mark',[(r*sin(a),-.027-(.211-r)*1.34,r*cos(a)) for a in np.linspace(0,tau,160)],.0017,steel,gauge,True)
paper=textured('Baked porcelain','clay_plaster',.672,(1.552,1.466,1.177),.624,0,.00024)
ink=plain('Lampblack','28211b',.574)
red=plain('Red mark','871b08',.508)
face_disc('Dial',(0,.007,0),.193,.009,paper,n=160)
def polar(rad,a,y):return (rad*sin(a),y,rad*cos(a))
for j in range(101):
    a=(j-50)*.0454
    l=.029 if j%10==0 else .021 if j%5==0 else .011
    box('Graduation',polar(.179-.5*l,a,.0012),(.00231 if j%5==0 else .00118,.0009,l),red if j>=85 else ink,.00016,gauge,(0,a,0))
    if not j%10:
        lettering('Pressure',str(j*2),polar(.131,a,.0008),.022,ink,gauge,'GARABD.TTF',depth=.00018)
for item,y,h,font in [('ST. GEORGE',-.062,.017,'GARABD.TTF'),('B A C K L U N D',-.083,.009,'GARA.TTF'),
                       ('Lb. per sq. in.',.072,.014,'GARAIT.TTF'),('No. 3296',-.15,.01,'GARAIT.TTF')]:
    lettering('Mark',item,(0,.0011,y),h,ink,gauge,font,depth=.00027)
for a in np.arange(6)*pi/3+.311:
    p=polar(.213,a,-.027)
    face_disc('Brass screw',p,.006,.009,steel,bead=.0017,n=28)
    box('Slot',polar(.213,a,-.0316),(.011,.00013,.0011),coal,.0001,gauge,(0,U(0,pi),0))
arm=obj('Needle',p=(0,-.007,0),parent=gauge)
mesh('Blue steel hand',[(x,0,z) for x,z in [(-.003,-.042),(-.009,0),(-.004,.063),(0,.169),(.004,.063),(.009,0),(.003,-.042)]],[(0,1,2,3,4,5,6)],ink,arm)
face_disc('Bob',(0,0,-.038),.011,.005,ink,arm,40)
face_disc('Cap',(0,-.009,0),.014,.016,brass)
face_disc('Pinhole',(0,-.017,0),.006,.004,steel)
for f in shutter_frames():
    t=(f-1)/24
    key(arm,'rotation_euler',(0,.487+.084*sin(6.946*t)+.219*sin(t*2.271)+.009*sin(24.7*t+.3),0),f)
# Old plate glass. A light skim of oil on the inside of the gauge.
m,t,o=material('Gauge cover')
p=coord(t)
n=noise(t,p,98,5,.697)
dust=bias(t,n,2.62,-1.167,True)
bump=node(t,'Bump',Height=n,Distance=.00016,Strength=.28).outputs[0]
refl=node(t,'BsdfAnisotropic',Color=(.76,.879,1),Roughness=bias(t,dust,.267,.053),Normal=bump)
through=node(t,'BsdfTransparent',Color=(.848,.843,.791))
mixn=node(t,'MixShader')
connect(t,mixn.inputs[0],bias(t,node(t,'Fresnel',IOR=1.451).outputs[0],.731,.046))
connect(t,mixn.inputs[1],through.outputs[0])
connect(t,mixn.inputs[2],refl.outputs[0])
connect(t,o.inputs[0],mixn.outputs[0])
revolve('Plate glass',(0,-.023,0),[(.193,0),(.15,.003),(.09,.005),(0,.0057)],m,gauge,144,front)
for h,r,l,mat,n in [(-.229,.041,.058,brass,36),(-.272,.052,.043,iron,6),(-.317,.038,.064,steel,32),
        (-.364,.056,.042,brass,6),(-.452,.041,.21,brass,32),(-.551,.074,.031,iron,36),(-1.212,.082,1.311,iron,56)]:
    cylinder('Union',(0,.071,h),r,l,mat,gauge,n,lip=.004)
rod('Syphon',[(0,.074,-.382),(-.11,.074,-.382),(-.15,.074,-.334),(-.246,.074,-.313),(-.349,.074,-.313),(-.741,.074,-.313)],.016,brass,gauge)
for x in (-.716,-.571,-.438):
    cylinder('Steam main',(meter.x+x,-5.58,4.2),.122,9,iron,n=48)

group('04 | Mill walls and footings')
back=plate('Window bank',assets/'plates'/'RollingMill.png',18.4,38.87,-.021,733/809,1.)
t=back.data.materials[0].node_tree
e=t.nodes.get('Emission')
p=e.inputs[0].links[0].from_socket
sq=vec(t,'MULTIPLY',p,p)
burn=vec(t,'MULTIPLY',sq,sq)
connect(t,e.inputs[0],vec(t,'ADD',vec(t,'SCALE',p,.527),vec(t,'MULTIPLY',burn,(5.56,3.72,3.09))))
floor=textured('Oil and sand','seaworn_stone_tiles',3.311,(.217,.179,.131),.419,0,.013,.254)
t=floor.node_tree
b=shader(floor)
wet=noise(t,coord(t),.88,5,.72,.38)
connect(t,b.inputs['Coat Roughness'],bias(t,wet,.87,-.239,True))
connect(t,b.inputs['Coat Weight'],bias(t,wet,3.8,-1.482,True))
box('Rear yard',(0,10.028,-.106),(43,17,.212),floor)
box('Shop floor',(0,-8.113,-.114),(42,13.22,.228),floor)
box('Beside the trough',(-9.03,.021,-.124),(7.564,3.44,.248),floor)
box('Cylinder side',(7.523,.028,-.124),(15.064,3.44,.248),floor)
box('Pit',(0,0,-2.39),(25,14,.347),wall)
for s in (-1,1):
    box('Brick pit wall',(cx,1.592*s,-1.075),(5.745,.231,2.182),wall,.021)
    box('Coping',(cx,1.614*s,.046),(5.76,.302,.104),iron,.012)
    for j in range(12):
        cylinder('Stud',(cx+2.64-.48*j,1.614*s,.099),.034,.034,steel,n=6,lip=.004)
for j in range(8):
    x=-12.7+3.686*j
    for y in (5.763,14.4):
        box('Pillar foot',(x,y,.409),(.871,.867,.836),ashlar,.032)
        parent=obj('Column',p=(x,y,.812))
        revolve('Cast column',ZERO,[(.393,0),(.393,.061),(.327,.076),(.322,.239),(.361,.294),(.36,.348),
            (.283,.367),(.24,.613),(.203,5.802),(.227,5.847),(.227,5.94),(.275,6.035),(.321,6.09),(.381,6.137),(.393,6.217)],iron,parent)
        for a in np.arange(8)*pi/4:
            cylinder('Base bolt',(.348*cos(a),.348*sin(a),.083),.028,.063,steel,parent,6)
        for h in (2.701,6.973):
            box('Cap plate',(0,0,h-.81),(.784,.742,.084),iron,.008,parent)
        box('Truss',(x,y,10.331),(.438,.482,6.668),iron,.008)
    box('Cross beam',(x,10.214,7.425),(.374,10.9,.742),iron,.009)
for y in (5.76,14.4):
    for h in (3.869,7.376):
        box('Crane track',(0,y,h),(36,.152,.436),iron,.014)
        for z in (-.242,.242):
            box('Rail',(0,y,h+z),(36,.441,.077),iron,.008)
    box('Gantry',(0,y-.728,4.138),(35,1.117,.12),iron,.016)
    for j in range(27):
        x=-16+j*1.232
        cylinder('Standard',(x,y-1.188,4.708),.031,1.079,iron)
        cylinder('Knob',(x,y-1.188,5.227),.062,.076,brass,lip=.013)
    for z in (4.674,5.221):cylinder('Guard',(0,y-1.188,z),.029,32.863,iron,None,32,ax)
for j in range(6):
    x=U(-12.66,12.17)
    y=U(7.842,11.619)
    if abs(x)<2:x+=2.01
    box('Stock block',(x,y,.288),(1.411,.827,.576),iron,.027)
    for k in range(rng.randint(3,10)):
        cylinder('Billet',(x,y+U(-.315,.311),.63+.126*k),.084,2.019,steel,n=8,rot=(0,pi/2,U(-.13,.162)),lip=.009)

group('05 | Crankshaft and rope wheel')
def crank(f):
    t=(f-1)/24
    return .294+3.473*t+.044*sin(6.946*t)
drive=obj('Main shaft',p=(cx,0,zc))
for f in shutter_frames():key(drive,'rotation_euler',(0,crank(f),0),f)
face_disc('Forged axle',ZERO,.222,1.717,steel,drive,112,.015)
wheel=obj('Flywheel',parent=drive)
wheel.rotation_euler=front
revolve('Rim',ZERO,[(2.262,-.233),(2.361,-.257),(2.475,-.249),(2.493,-.221),(2.493,.227),
     (2.482,.247),(2.343,.247),(2.331,.216),(2.282,.216),(2.238,.185),(2.238,-.211),(2.262,-.233)],oxide,wheel,224)
for s in (-1,1):
    revolve('Wear face',(0,0,.249*s),[(2.334,-.015),(2.48,-.015),(2.486,-.009),(2.486,.01),(2.478,.016),
        (2.341,.016),(2.334,.01),(2.334,-.015)],steel,wheel,224)
    for rad in (2.299,2.452):
        rod('Liner',[(rad*cos(a),rad*sin(a),(.219 if rad<2.4 else .265)*s) for a in np.linspace(0,tau,197)],.0073,gold,wheel,True)
for j in range(10):
    a=j*tau/10
    spoke=obj('Spoke',parent=wheel)
    spoke.rotation_euler.z=a
    # Cast flanges, thickened at the two bosses.
    outline=[(.272,.221),(.438,.269),(.625,.163),(1.881,.087),(2.126,.126),(2.208,.214),(2.323,.222)]
    edge=outline+[(x,-y) for x,y in reversed(outline)]
    def web(name,z,w,scale):
        n=len(edge)
        points=[(x,y*scale,z+side*w) for side in (-.5,.5) for x,y in edge]
        faces=[(j,j+n,(j+1)%n+n,(j+1)%n) for j in range(n)]
        faces.extend([tuple(range(n)),tuple(reversed(range(n,2*n)))])
        bevel(mesh(name,points,faces,oxide,spoke),.018)
    web('Web',0,.284,.404)
    for s in (-1,1):
        web('Rib',s*.136,.057,1.)
        box('Rim connection',(2.239,0,.19*s),(.132,.497,.122),iron,.021,spoke)
        for q in (-1,1):
            cylinder('Fitted bolt',(2.301,q*.139,s*.263),.048,.062,steel,spoke,6,lip=.006)
        cylinder('Hub nut',(.401,0,.302*s),.056,.061,steel,spoke,6,lip=.006)
revolve('Split hub',ZERO,[(.22,-.37),(.296,-.37),(.34,-.307),(.472,-.304),(.504,-.277),
    (.507,.271),(.478,.302),(.319,.319),(.283,.364),(.222,.364)],oxide,wheel,108)
for s in (-1,1):
    cylinder('Boss',(0,0,.358*s),.327,.094,brass,wheel,96,lip=.014)
# Endless ropes cross the high-level drive to the left. Join both pulleys at common tangents.
sx,sz=-9.116,5.689
small=.793
L=math.hypot(sx-cx,sz-zc)
a0=atan2(sz-zc,sx-cx)
a1=math.acos((rr-small)/L)
jack=obj('Line shaft',p=(sx,0,sz))
for f in shutter_frames():key(jack,'rotation_euler',(0,crank(f)*rr/small,0),f)
face_disc('Shaft',ZERO,.141,9.534,steel,jack)
face_disc('Fast pulley',ZERO,small-.029,.584,iron,jack)
for j in range(7):
    y=.066*(j-3)
    points=[(cx+rr*cos(a),y,zc+rr*sin(a)) for a in np.linspace(a0+a1,a0+tau-a1,115)]
    points+=[(sx+small*cos(a),y,sz+small*sin(a)) for a in np.linspace(a0-a1,a0+a1,74)]
    rod('Tarred drive rope',points,.032,leather,cyclic=True)
for s in (-1,1):
    for k in range(5):box('Bearing block',(cx,s*.557,.181+k*.362),(1.218+U(-.016,.026),.393,.357),ashlar,.012)
    box('Sole plate',(cx,s*.531,1.877),(1.442,.511,.158),iron,.023)
    face_disc('Pedestal',(cx,s*.519,zc),.416,.434,enamel,None,96,.028)
    face_disc('Bearing liner',(cx,s*.641,zc),.274,.257,brass,None,72,.026)
    for q in (-1,1):
        box('Ear',(cx+q*.462,s*.529,zc),(.327,.382,.169),enamel,.014)
        cylinder('Through bolt',(cx+q*.462,s*.529,zc+.031),.047,.557,steel,n=28)
        cylinder('Nut',(cx+q*.462,s*.529,zc+.141),.082,.124,brass,n=6,lip=.009)
    cylinder('Oiler',(cx,s*.551,2.762),.073,.294,brass,n=32,lip=.013)
    cylinder('Cap',(cx,s*.551,2.923),.098,.059,steel,n=32,lip=.008)

group('06 | High and low pressure')
def flange(x,y,z,r,mat,parent=None,n=16):
    cylinder('Flange',(x,y,z),r,.116,mat,parent,96,ax,.012)
    for j in range(n):
        a=tau*(j+.5)/n
        dy,dz=.922*r*cos(a),.922*r*sin(a)
        cylinder('Head',(x-.079,y+dy,z+dz),.048*r,.08,steel,parent,6,ax,.004)
        cylinder('Tip',(x-.119,y+dy,z+dz),.026*r,.027,iron,parent,12,ax,.003)
for s in (-1,1):
    y=s*1.219
    rot=(1+s)*pi/4
    throw=.672
    length=3.961
    crankweb=obj('Crank disc',p=(cx,s*.889,zc))
    face_disc('Counterweight carrier',ZERO,.671,.179,iron,crankweb,108,.031)
    face_disc('Secondary inset',(0,.102*s,0),.583,.051,oxide,crankweb,104,.016)
    face_disc('Centre of shaft',(0,.151*s,0),.213,.121,iron,crankweb,88,.021)
    face_disc('Keep',(0,.213*s,0),.141,.047,brass,crankweb,64,.008)
    for j in range(8):
        a=tau*j/8
        face_disc('Cap nut',(.169*cos(a),.22*s,.169*sin(a)),.026,.039,steel,crankweb,6,.003)
    for a in np.linspace(-1.202,1.202,21):
        box('Balance',(-.647*cos(a),s*.122,.647*sin(a)),(.287,.137,.113),iron,.013,crankweb,(0,a,0))
    box('Crank throw',(.296,0,0),(.88,.231,.432),steel,.067,crankweb)
    face_disc('Crank pin',(throw,.288*s,0),.142,.608,brass,crankweb,80,.02)
    billet=obj('Connecting rod')
    cylinder('Taper centre',(length*.51,0,0),.095,length-.291,steel,billet,64,ax,.028)
    slide=obj('Crosshead')
    for q,x,r in [(1,0,.288),(-1,length,.243)]:
        face_disc('Big end',(x,0,0),r,.296,steel,billet,88,.031)
        face_disc('Brass bush',(x,0,0),r*.697,.343,brass,billet,72,.013)
        face_disc('Outside nut',(x,.182*s,0),r*.512,.076,iron,billet,8,.007)
        face_disc('End pin',(x,.229*s,0),r*.351,.098,steel,billet,30,.007)
        box('Strap',(x+q*.209,0,0),(.292,.246,.387),steel,.028,billet)
        for v in (-1,1):
            box('Gib',(x+q*.341,v*.094,0),(.109,.056,.424),brass,.008,billet)
            cylinder('Cotter',(x+q*.341,v*.094,.188),.04,.098,iron,billet,6,lip=.006)
    for f in shutter_frames():
        a=crank(f)+rot
        x=cx+throw*cos(a)
        z=zc-throw*sin(a)
        dx=sqrt(length**2-(z-zc)**2)
        key(crankweb,'rotation_euler',(0,a,0),f)
        key(billet,'location',(x,y,z),f)
        key(billet,'rotation_euler',(0,atan2(z-zc,dx),0),f)
        key(slide,'location',(x+dx,y,zc),f)
    cylinder('Polished piston rod',(1.181,0,0),.122,2.654,steel,slide,88,ax,.013)
    for q in (-1,1):
        box('Slipper',(0,0,.234*q),(.652,.511,.094),iron,.014,slide)
        box('Gib brass',(0,0,.295*q),(.623,.483,.031),brass,.006,slide)
        box('Guide',(1.941,y,zc+q*.392),(2.573,.665,.156),enamel,.026)
        box('Wearing strip',(1.937,y,zc+q*.322),(2.576,.576,.021),steel,.004)
        for j in range(9):
            face_disc('Dowel',(.794+j*.287,y+s*.34,zc+q*.399),.035,.027,brass,None,6,.005)
    r=.733 if s<0 else .894
    for k in range(3):
        edges=[.546]+[.553+j*1.598+.226*(-1)**(j+k)+U(-.18,.14) for j in range(1,4)]+[6.817]
        for x0,x1 in zip(edges,edges[1:]):
            rock=box('Stone block',((x0+x1)/2,y+U(-.009,.009),.221+.437*k),(x1-x0-.009,1.741,.431),ashlar,.014)
            for v in rock.data.vertices:v.co+=Vector((U(-.003,.003),U(-.003,.003),U(-.002,.002)))
    box('Plinth top',(3.681,y,1.321),(6.467,1.883,.192),iron,.029)
    for x in (.844,1.716,2.717,4.054,5.431,6.124):
        box('Support',(x,y,1.634),(.324,1.184,.468),enamel,.037)
        box('Bolting down',(x,y,1.462),(.536,1.723,.161),iron,.017)
        for j in (-1,1):
            for q in (-1,1):
                cylinder('Bolt',(x+.177*j,y+q*.741,1.57),.047,.194,steel,n=6,lip=.004)
    for x in (.766,3.125):
        box('Guide back',(x,y-s*.318,zc),(.196,.187,.829),enamel,.019)
    cylinder('Cylinder',(4.962,y,zc),r,2.676,enamel,n=138,rot=ax,lip=.037)
    for j in range(36):
        a=tau*j/36
        box('Cladding seam',(4.923,y+r*cos(a),zc+r*sin(a)),(2.491,.018,.016),iron,.005,rot=(a,0,0))
    for x in (3.613,6.289):
        flange(x,y,zc,r+.106,iron,n=26)
    for x in (3.763,4.49,5.446,6.094):
        cylinder('Polished binding',(x,y,zc),r+.026,.087,brass,None,132,ax,.009)
        cylinder('Trim',(x-.089,y,zc),r+.018,.014,gold,None,128,ax,.003)
    cylinder('Cover',(3.543,y,zc),r*.843,.196,oxide,None,96,ax,.046)
    cylinder('Neck',(3.33,y,zc),.249,.473,iron,None,72,ax,.018)
    flange(3.136,y,zc,.339,brass,n=8)
    cylinder('Stuffing box',(3.014,y,zc),.184,.334,brass,None,48,ax,.028)
    # Steam chest, valve stem and elbow.
    box('Valve chest',(4.746,y,zc+r), (1.894,.772,.622),enamel,.097)
    box('Chest cover',(4.746,y,zc+r+.29), (1.912,.827,.097),brass,.014)
    for j in range(13):
        for v in (-1,1):
            cylinder('Stud',(3.877+.144*j,y+.361*v,zc+r+.356),.031,.073,iron,n=6,lip=.003)
    elbow=[(4.923,y,zc+r+.265),(4.923,y,zc+r+.511)]
    elbow.extend((5.28-.357*cos(a),y,zc+r+.511+.357*sin(a)) for a in np.linspace(0,pi/2,23))
    elbow.append((10.614,y,zc+r+.868))
    rod('Lagged pipe',elbow,.187,iron)
    for x in (5.839,7.641,9.616):
        flange(x,y,zc+r+.868,.283,steel,n=8)
    for x in (3.946,5.472):
        cylinder('Oil feed union',(x,y,zc+r+.387),.071,.167,brass,n=6,lip=.006)
        rod('Copper oil feed',[(x,y,zc+r+.296),(x,y,3.827),(x-.171,y,3.913),(x-.421,y,3.915),(x-.453,y,4.029)],.026,brass)
        cylinder('Lubricator',(x-.451,y,4.053),.102,.251,brass,n=48,lip=.018)
        cylinder('Cap',(x-.451,y,4.188),.121,.046,steel,n=48,lip=.012)
    for j in range(12):
        x=-5.687+1.098*j
        cylinder('Barrier',(x,2.513*s,.527),.031,1.069,iron,n=24,lip=.006)
        for h in (.134,.577,1.033):cylinder('Ring',(x,2.513*s,h),.051,.075,brass if h>.9 else iron,n=36,lip=.012)
        cylinder('Foot',(x,2.513*s,.053),.079,.113,iron,n=36,lip=.012)
    for z in (1.044,.573):
        cylinder('Barrier rail',(.306,2.513*s,z),.026,12.037,brass if z>.9 else iron,None,40,ax,.007)

group('07 | At the works')
walker('Engine tenter',(-7.43,3.436,.005),.074,1.178,.279,height=1.819,coat='4c423b',trim='37302c',hat='cap',glance=-.473,work=True,gait='08_01')
walker('From the valve house',(5.737,5.081,4.205),3.139,.978,.649,height=1.657,coat='352923',trim='3a302b',hat='cap',glance=.338,stoop=.083,work=True,gait='07_01')
walker('Stoker',(6.929,-2.908,.001),.157,0,.766,height=1.726,coat='292723',trim='443731',hat='cap',stoop=.088,work=True)
walker('Mill hand',(-6.092,-2.954,.002),1.941,0,.12,height=1.789,coat='2f2722',trim='503d34',hat='cap',glance=.743,work=True,stoop=.093)
m,t,o=material('Heat haze')
haze(t,o,.0074,(.433,.493,.551),.336)
box('Mill air',(0,8.797,5.231),(29.836,16.6,11.7),m)
steam=plume(None,(3.069,-1.971,2.132),2.974,.193,6.68,True)
steam.parent.rotation_euler=(0,.293,.674)
t=steam.data.materials[0].node_tree
b=next(n for n in t.nodes if n.type=='PRINCIPLED_VOLUME')
v=b.inputs['Density'].links[0].from_socket
opening=node(t,'Value').outputs[0]
for f in shutter_frames():
    sec=(f-1)/24
    key(opening,'default_value',.042+1.2*exp(-((sec-4.671)/.566)**2)+.381*exp(-((sec-3.143)/.339)**2),f)
connect(t,b.inputs['Density'],mul(t,v,opening))
smoke=plume(None,(6.061,-2.032,.021),.938,.249,1.218,False)
smoke.parent.rotation_euler=(0,.745,-.46)
coalbed=glow('Furnace slit',(1,.283,.049),26.57)
box('Furnace',(10.639,-2.744,1.668),(3.239,3.051,3.476),wall,.067)
box('Fire mouth',(8.927,-2.736,1.046),(.047,1.873,1.116),coalbed,.019)
furnace=light('Bar heat',(8.374,-2.741,1.03),(1,.267,.044),3423,(2.047,1.249),(2.761,-2.07,1.24))
for f in shutter_frames():
    t=f/24
    key(furnace.data,'energy',732+1627*exp(-((t-4.617)/.672)**2)+226*sin(9.17*t)+188*sin(18.4*t+.48)+83*cos(t*39),f)
for i in range(3):
    mat=glow('Scale',[(1,.105,.019),(1,.339,.045),(1,.546,.137)][i],[7.481,15.009,34.611][i])
    hot=[]
    for j in range(541):
        when=U(-.482,6.244) if j<216 else rng.gauss(4.526,.175)
        hot.append((U(4.246,5.318),U(-4.832,-3.655),U(.031,.25),U(-5.429,-.744),U(-1.56,.738),
                    U(1.81,5.261),when,U(.209,1.168),U(.0018,.0061)))
    spray('Iron scale',None,hot,mat)

group('08 | Steam line, oilers and maintenance')
# Glass behind the dial has a thin rim gasket and a ring of specks under the seal.
rod('Sealing cord',[(.186*cos(a),-.016,.186*sin(a)) for a in np.linspace(0,tau,192)],.0035,coal,gauge,True)
for r in (.103,.111,.181):
    rod('Circular rule',[(r*sin(a),.001,r*cos(a)) for a in np.linspace(-2.27,2.27,181)],.00059,ink,gauge)
for z in (-.117,.041):
    box('Rule',(0,.0003,z),(.073,.0007,.0008),ink,.00014,gauge)
for a in (-2.391,2.391):
    face_disc('Needle stop',polar(.153,a,-.004),.0046,.014,brass,gauge,18,.0011)
for ix,x in enumerate((-.716,-.571,-.438)):
    for z in (1.219+ix*.328,3.132+ix*.47,4.359):
        cylinder('Iron collar',(meter.x+x,-5.58,z),.138,.089,iron,n=56,lip=.007)
# Bleed valve in the driver's line of sight.
for x in (1.896,2.11,2.269):
    y=-2.234+.113*math.sin(2.71*x)
    rod('Feed pipe',[(x,y,-.031),(x,y,.977),(x+.069,y,1.086),(x+.724,y,1.086),
        (x+.861,y+.012,1.121),(x+.933,y+.084,1.123),(x+.96,-1.51,1.126)],.038 if x>2 else .052,brass)
    for z in (.234,.679,.834):
        cylinder('Coupling',(x,y,z),.062,.069,steel,n=8,lip=.004)
    box('Clamp',(x,y,.435),(.124,.282,.053),iron,.009)
rod('Drip rail',[(.713,-2.195,.744),(1.779,-2.195,.744),(1.906,-2.046,.832),(1.965,-1.868,.957)],.055,iron)
for x in (.821,1.275,1.726):
    cylinder('Valve',(x,-2.195,.814),.085,.189,brass,n=36,lip=.011)
    cylinder('Spindle',(x,-2.195,.979),.022,.206,steel,n=24,lip=.004)
    rod('Wheel',[(x+.143*sin(a),-2.195+.143*cos(a),1.073) for a in np.linspace(0,tau,49)],.019,oxide,cyclic=True)
    for q in range(5):
        a=q*tau/5
        rod('Curve',[(x+.14*u*cos(a+.374*u),-2.195+.14*u*sin(a+.374*u),1.076-.023*(1-u)) for u in np.linspace(0,1,9)],.012,oxide)
    cylinder('End nut',(x,-2.195,1.076),.037,.047,brass,n=6,lip=.003)
# Maker's cartouche cast into the frame. Keep all fittings clear of the swept volume.
box('Cartouche',(4.748,-1.618,2.971),(1.448,.043,.409),brass,.032)
box('Recess',(4.748,-1.645,2.971),(1.407,.023,.371),enamel,.021)
for x in (4.103,5.391):
    for z in (2.827,3.116):
        face_disc('Bolt',(x,-1.666,z),.017,.021,brass,None,14,.004)
lettering('Works','ST.  GEORGE',(4.748,-1.666,3.017),.177,gold,font='GARABD.TTF',depth=.004)
lettering('Stamp','B A C K L U N D',(4.748,-1.666,2.887),.087,brass,font='GARA.TTF',depth=.003)
for z in (1.01,1.192):
    cylinder('Drain',(4.781,-2.114,z),.054,3.363,iron,None,48,ax,.007)
for x in (3.363,4.229,5.183,6.14):
    box('Clasp',(x,-2.111,1.101),(.074,.155,.339),brass,.012)
    face_disc('Clasp bolt',(x,-2.185,1.101),.024,.043,iron,None,6,.002)
for sx,sy in ((-7.037,3.888),(6.376,3.886)):
    for x in (sx-.326,sx+.326):
        rod('Stile',[(x,sy-.611,0),(x,sy,4.361),(x,sy,5.088),(x,sy+.067,5.218),(x,sy+.864,5.218)],.048,iron)
    for j in range(14):
        h=.236+.296*j
        cylinder('Rung',(sx,sy-.611+.611*h/4.361,h),.027,.669,iron,None,32,ax,.004)
for x,y,z in [(-7.717,6.809,3.572),(-1.156,11.334,2.797),(3.879,5.641,3.263),(7.04,12,3.38)]:
    rod('Gas pipe',[(x,y,6.81),(x,y,z+.137)],.022,iron)
    revolve('Hood',(x,y,z+.118),[(.327,0),(.291,.023),(.151,.113),(.119,.224),(.066,.236),(.06,.289)],iron,n=64)
    revolve('Light',(x,y,z),[(0,-.139),(.056,-.127),(.102,-.078),(.119,.031),(.106,.114),(.079,.166),(0,.171)],coalbed,n=40)
    light('Gaslight',(x,y,z-.118),(1,.414,.191),64,.218)

# A reflection from the band of windows behind the inspector's gallery.
light('High clerestory',(-3.783,-8.42,2.203),(.553,.761,1),5.934,(1.213,.074),meter)
light('Glazing bar',(-3.471,-8.42,2.296),(.619,.784,1),1.439,(.081,.349),meter)
for r in (.201,.218):
    for s in range(16):
        a=U(0,tau)
        length=U(.011,.164)
        rod('Fine score',[(r*cos(q),-.035+(.21-r)*.375,r*sin(q)) for q in np.linspace(a,a+length,12)],U(.00008,.000209),oxide,gauge)
# Collecting oil drips, the relief outlet and its four bolts.
cylinder('Gland',(3.184,-1.556,2.181),.079,.268,brass,n=40,rot=front,lip=.012)
face_disc('Inspection plate',(3.184,-1.687,2.181),.117,.023,iron,None,48,.005)
for j in range(4):
    a=tau*j/4+.785
    face_disc('Small nut',(3.184+.089*cos(a),-1.705,2.181+.089*sin(a)),.021,.032,steel,None,6,.002)
rod('Copper bleed',[(3.184,-1.686,2.181),(3.184,-1.894,2.181),(3.162,-1.954,2.177),(3.078,-1.971,2.136)],.042,brass)
cylinder('Outlet',(3.083,-1.971,2.141),.061,.041,iron,n=24,rot=(0,1.121,0))
