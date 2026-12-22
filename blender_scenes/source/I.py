"""Below the works. Water from an awning, a line of returning workers, the cart."""
from stage import *
from weather import rain
from steam import plume,haze
from minsk import metal
from lane import paving
from people import walker,cut,cloth
from drops import spray
S.frame_end=168
C.adaptive_threshold=.016
C.adaptive_min_samples=6
C.max_bounces=5
C.diffuse_bounces=2
C.volume_max_steps=41
C.volume_step_rate=3.16
R.motion_blur_shutter=.469
rng=random.Random(1127)
U=rng.uniform
cam=camera(36.9,2.5)
cam.data.shift_y=.071
for f in shutter_frames():
    u=(f-1)/(S.frame_end-1)
    g=u*u*(3-2*u)
    drift=.5+.5*math.tanh((u-.361)*4.126)
    x=.326-.499*drift-.153*u
    y=.492+2.476*u+.816*g
    z=.571+.055*g+.087*u+.018*sin(pi*u)
    eye=Vector((x,y,z))
    rack=.5+.5*math.tanh((u-.151)*16.1)
    target=eye+Vector((.023-.012*drift-.013*u,1,-.147+.179*drift+.018*u))
    lens(cam,f,eye,target,1/((1-rack)/max(.762,2.08-y)+rack/(13.97-.231*u)))
environment('venice_dawn_1',.171,.296)
light('Heavy clouds',(0,7,18),(.617,.77,1.),1524,(6,14),(0,12,.01)).visible_glossy=False
light('Through the turn',(-2,39,6),(.662,.789,1.),4859,(9,13),(0,8,1)).visible_glossy=False
light('Reflected sky',(0,22,13),(.698,.812,1.),2372,(11,17),(0,12,.1)).visible_glossy=False
light('Bakehouse',(-5.08,13.354,1.73),(1,.413,.128),57,(1.62,1.148),(-2.38,13.3,.77))
light('Cellar',(-4.71,12.573,.291),(1,.41,.122),11,(.661,.36),(-3.94,12,.017))
light('Forge',(5.11,20.73,1.62),(1,.348,.121),46,(1.79,1.303),(3.434,18.5,1.1))
light('From above the awning',(-2.1,3.1,4.1),(.639,.786,1),49,(3,4),(.9,2.02,.526)).visible_glossy=False

group('02 | The closes and the mill')
def court():
    # Survey from a single virtual camera, calibrated to door and stair heights.
    # Fix the projection to world space so the moving taking lens reveals depth.
    m,t,o=material('East Court | no bridge')
    x,y,z=node(t,'SeparateXYZ',Vector=node(t,'NewGeometry').outputs['Position']).outputs
    f=1728
    u=bias(t,mathnode(t,'DIVIDE',x,y),f/1942,984/1942)
    v=bias(t,mathnode(t,'DIVIDE',add(t,z,-.511),y),f/809,178/809)
    img=node(t,'TexImage',Vector=xyz(t,u,v,0))
    img.image=D.images.load(str(assets/'plates'/'EastCourt.png'))
    img.extension='EXTEND'
    c=img.outputs['Color']
    sq=vec(t,'MULTIPLY',c,c)
    colour=vec(t,'ADD',vec(t,'SCALE',c,.716),vec(t,'SCALE',vec(t,'MULTIPLY',sq,sq),3.638))
    e=node(t,'Emission',Color=colour,Strength=1.03)
    connect(t,o.inputs['Surface'],e.outputs[0])
    m.cycles.emission_sampling='NONE'
    # Elevation breaks follow the shop front, lodging steps, workshop, arch and rear court.
    line=[(-152,9.95),(0,11.013),(302,12.971),(422,14.267),(454,16.992),(562,21.529),
        (601,21.316),(733,28.264),(801,32.439),(839,41.423),(917,51.736),(948,53.26),
        (1044,53.61),(1095,42.8),(1167,37.812),(1307,30.8),(1374,26.34),(1572,21.39),
        (1654,19.63),(1726,18.016),(1858,17.876),(1942,17.42),(2106,16.51)]
    verts=[]
    for pixel,depth in line:
        for h in (-.16,24.1):
            verts.append(((pixel-984)*depth/f,depth,h))
    block=mesh('Projected street elevations',verts,grid(2,len(line))[:,::-1],m)
    block.visible_shadow=False
    block.visible_diffuse=False
    block.visible_volume_scatter=False
court()
group('03 | Tumbled stone and flooded joints')
water=paving(156,12.7,1.246,23.11)
iron=metal('Pitted steel','252020',.447,.711)
wood=textured('Discoloured oak','dark_wood',1.62,(.451,.392,.354),.569,0,.008,.143)
tan=textured('Flour bins','wood_table_worn',1.13,(.313,.272,.201),.532,0,.011,.111)
stone=textured('Kerbstones','old_sandstone_02',1.712,(.133,.131,.121),.586,0,.019,.338)
for side in (-1,1):
    y=5.645
    for j in range(54):
        x=side*(3.633+.076*cos(y*.411)+.219*sin(y*.173))
        h=U(.091,.116)
        size=U(.62,1.14)
        box('Kerb',(x,y+.5*size,.5*h),(.246,size-.006,h),stone,.017)
        box('Slab',(x+side*1.462,y+.5*size,.49*h),(2.671,size-.007,h),stone,.012)
        y+=size
group('04 | People coming off shift')
walker('At the end of her shift',(-2.382,16.326,.001),1.577,.857,.69,height=1.617,coat='3b342c',trim='645649',skirt='353334',hat='bonnet',work=True,stoop=.084,gait='07_04')
runner=walker('Messenger',(2.931,17.731,-.002),1.823,1.172,.148,height=1.781,coat='40372c',trim='383230',hat='cap',load=True,stoop=.076,work=True,gait='08_01')
bundle=next(ob for ob in runner.children_recursive if ob.name.startswith('Parcel') and ob.type=='EMPTY')
roll=cloth('736145')
cylinder('Bolt of canvas',(.011,-.078,.193),.091,.913,roll,bundle,40,(pi/2,0,.102),.011)
for y in (-.23,.084):
    cylinder('Bale tie',(.011+.102*y,y-.078,.193),.094,.024,wood,bundle,24,(pi/2,0,.102))
# Solve the barrow as one rigid body riding over the actual stone crowns.
from mathutils.bvhtree import BVHTree
setts=D.objects['Crowns and joints'].data
road=BVHTree.FromPolygons([v.co for v in setts.vertices],[p.vertices[:] for p in setts.polygons])
az=1.453
origin=Vector((-.676,12.916,-.001))
stride=1.026
scale=1.776/1.74
turn=Matrix.Rotation(az,3,'Z')
def axle(f,d,h):
    level=[]
    for side in (-1,1):
        peaks=[]
        for j in range(-6,7):
            dx=j*.018
            for dy in (-.019,.019):
                where=origin+turn@Vector((d+1.512+dx,.586*side+dy,.1))*scale
                pt=road.ray_cast(where,Vector((0,0,-1)),.16)[0]
                if pt:peaks.append((pt.z-origin.z)/scale-dx*dx/.962)
        level.append(max(peaks))
    angle=Euler((atan2(level[1]-level[0],1.172),.474*(h-.939)+.0031*sin(f*.644),0))
    center=Vector((1.512,0,.481))
    return center-angle.to_matrix()@center+Vector((0,0,.5*sum(level))),angle
porter=walker('Coal porter',origin,az,stride,.31,height=1.776,coat='46392d',trim='291b15',hat='cap',work=True,push=axle,stoop=.157,gait='07_01')
del road
walker('Laundry',(2.141,28.712,.007),2.386,.776,.707,height=1.567,coat='473839',trim='514337',skirt='382322',hat='bonnet',work=True,stoop=.034,gait='35_01')
walker('Waiting for work',(3.923,22.334,.103),.45,0,.416,height=1.676,coat='192333',trim='302928',hat='cap',work=True,stoop=.118,glance=-.337,offer=True)
walker('Carter',(4.942,22.556,.108),-2.874,0,.863,height=1.77,coat='51453c',trim='403126',hat='bowler',glance=-.46,stoop=.069)
walker('Market',(-1.041,35.374,.004),-.868,.759,.398,height=1.721,coat='463438',trim='30252b',skirt='1e2025',umbrella='251e21',gait='07_04')
walker('Driver',(-1.733,39.461,0),-1.684,1.461,.663,height=1.79,coat='282525',trim='382e26',hat='bowler',gait='08_01')
walker('Apprentice',(-2.677,39.973,0),-1.662,1.337,.451,height=1.586,coat='453d38',trim='202020',hat='cap',work=True,stoop=.124)
walker('Pie shop',(-5.157,13.742,.104),-.215,0,.636,height=1.674,coat='2d3028',trim='272728',hat='cap',work=True,stoop=.143)

group('05 | Beneath the coal merchant’s awning')
tub=obj('Leaking corner',p=(.733,2.061,.006))
lead=metal('Hammered zinc','736d5f',.444,.671)
shader(lead).inputs['Coat Roughness'].default_value=.192
t=lead.node_tree
b=shader(lead)
p=coord(t)
x,y,z=node(t,'SeparateXYZ',Vector=p).outputs
wear=noise(t,vec(t,'MULTIPLY',p,(4,4,.81)),8,6,.727)
dots=noise(t,p,239,5,.731)
patch=photo(t,ph/'rusty_metal_04'/'Diffuse.jpg',vec(t,'SCALE',p,1.476))
concrete=photo(t,ph/'metal_plate_02'/'Displacement.jpg',vec(t,'SCALE',p,2.417),False)
rust=bias(t,add(t,wear,mul(t,dots,.497)),5.63,-3.97,True)
metallic=mix(t,bias(t,add(t,dots,concrete),1.094,-.541,True),'383733','8d8a81')
connect(t,b.inputs['Base Color'],mix(t,rust,metallic,patch,'MULTIPLY'))
connect(t,b.inputs['Roughness'],bias(t,add(t,wear,dots),.461,-.132,True))
connect(t,b.inputs['Coat Roughness'],bias(t,dots,.301,.014))
connect(t,b.inputs['Normal'],node(t,'Bump',Height=add(t,concrete,add(t,mul(t,wear,.482),mul(t,dots,.246))),Distance=.0037,Strength=.517).outputs[0])
pail=revolve('Pail',ZERO,[(0,.009),(.141,.004),(.147,.004),(.149,.012),(.147,.017),(.153,.073),
    (.155,.082),(.159,.086),(.158,.097),(.156,.101),(.164,.172),(.173,.231),(.182,.297),(.186,.302),(.186,.313),
    (.183,.317),(.191,.392),(.195,.396),(.197,.403),(.191,.408),(.182,.405),(.181,.401),(.189,.395),
    (.151,.107),(.143,.018),(0,.017)],lead,tub,144)
for v in pail.data.vertices:
    x,y,z=v.co
    a=atan2(y,x)
    d=.003*sin(4*a+z*13)-.016*exp(-((a+1.61)*3.4)**2-((z-.219)*18)**2)
    v.co+=Vector((d*cos(a),d*sin(a),.0026*cos(7*a)+.0011*sin(11*a)))
copper=metal('Weathered copper','804635',.418,.684)
for s in (-1,1):
    box('Ear',(.186*s,0,.334),(.014,.074,.081),lead,.009,tub,(0,.103*s,0))
    for off in (-.021,.021):
        cylinder('Rivet',(.193*s,off,.315),.0096,.009,copper,tub,24,(0,pi/2,0),.004)
    cylinder('Pin',(.194*s,0,.359),.013,.032,iron,tub,32,(0,pi/2,0),.005)
    rod('Curl',[(s*.201,.016*cos(a),.359+.016*sin(a)) for a in np.linspace(0,tau,32)],.0039,iron,tub)
rod('Bail',[(.199*cos(a),-.171*sin(a),.354-.126*sin(a)) for a in np.linspace(0,pi,61)],.0042,iron,tub)
cylinder('Grip',(0,-.173,.227),.013,.168,wood,tub,32,(0,pi/2,0),.005)
rod('Seam',[(r*cos(-1.12),r*sin(-1.12),z) for r,z in [(.148,.02),(.16,.115),(.169,.19),(.177,.279),(.189,.389)]],.00246,lead,tub)
for j in range(3):
    r=.153+.017*j
    cylinder('Seam tack',(r*cos(-1.12),r*sin(-1.12),.066+.141*j),.0056,.005,copper,tub,16,(pi/2,0,.45))
inside=plain('Depth of the pail','19201a',.027)
shader(inside).inputs['IOR'].default_value=1.333
n=114
a=np.linspace(0,tau,n)
r=np.linspace(.00001,.185,61)[:,None]
x=r*np.cos(a)
y=r*np.sin(a)
d=np.sqrt((x+.061)**2+(y-.019)**2)
wave=mesh('Capillary waves',np.stack([x,y,x*0+.377],axis=2).reshape(-1,3),grid(n,len(r)),inside,tub,smooth=True)
wave.shape_key_add(name='Still')
for i in range(4):
    k=wave.shape_key_add(name='Impact rings',from_mix=False)
    k.slider_min=-1
    z=.377+(.003 if i<2 else .0014)*np.sin(d*(196 if i<2 else 323)+pi/2*i)*np.exp(-10*d)
    k.data.foreach_set('co',np.stack([x,y,z],axis=2).astype('f').ravel())
    for f in shutter_frames():key(k,'value',cos((.811 if i<2 else 1.217)*f+.1*sin(.46*f)+i*pi/2),f)
drips,t,o=material('Water in free fall')
connect(t,o.inputs[0],node(t,'BsdfGlass',Color=(.981,.988,1.),Roughness=.039,IOR=1.333).outputs[0])
events=[]
for j in range(387):
    t=U(-.641,2.755)
    if sin(14*t)+sin(39*t+.274)<-.716:continue
    impact=.341+t
    events.append((-.086+U(-.009,.009),.021+U(-.01,.01),1.191,.062,.011,-.729,t,.343,U(.002,.0091)))
    for q in range(rng.randint(3,8)):
        a=U(0,tau);v=U(.12,1.34)
        speed=U(.091,.59)
        events.append((-.061+U(-.016,.015),.019+U(-.01,.01),.377,speed*cos(a),speed*sin(a),v,impact,2*v/9.81,U(.0007,.0023)))
spray('Leak',tub,events,drips)
light('Lantern reflection',(-.37,.64,.874),(1,.649,.432),15.773,(.26,.513),(.734,2.062,.28)).data.shape='ELLIPSE'
light('Tin edge',(1.109,2.447,.876),(.564,.749,1),6.23,(.128,.391),(.754,2.092,.419)).visible_glossy=True

group('06 | The coal merchant')
burlap=textured('Gunny','white_plaster_rough_02',.658,(.428,.298,.202),.811,0,.004)
pitch=textured('Tarred deal','wood_table_worn',1.743,(.073,.116,.133),.547,0,.007,.224)
rope=plain('Binding','70553c',.836)
paint=plain('Old sign paint','d4b587',.738)
coal=textured('Bituminous coal','chipped_concrete',.233,(.041,.037,.036),.432,.186,.007,.292)
def barrow_wheel(parent,x,y,r):
    hub=obj('Wheel',parent=parent,p=(x,y,r))
    ring=obj('Felloe',parent=hub)
    ring.rotation_euler.x=pi/2
    ring.scale=(r,)*3
    revolve('Tyre',ZERO,[(.953,-.064),(.979,-.065),(.996,-.055),(1,-.046),(1,.044),
        (.996,.056),(.972,.064),(.951,.063),(.951,-.062)],iron,ring,104)
    revolve('Bent ash',ZERO,[(.852,-.043),(.862,-.059),(.967,-.06),(.967,.059),(.855,.059),(.852,-.043)],wood,ring,96)
    cylinder('Nave',ZERO,.159,.463,wood,ring,40,lip=.016)
    for s in (-1,1):
        cylinder('Hub band',(0,0,s*.178),.162,.069,iron,ring,48,lip=.006)
        cylinder('Axle box',(0,0,s*.246),.104,.107,iron,ring,24,lip=.008)
        cylinder('Pin',(0,0,s*.308),.063,.046,copper,ring,8,lip=.003)
    for j in range(12):
        a=tau*j/12
        box('Spoke',(.487*cos(a),.487*sin(a),0),(.791,.061,.068),wood,.016,ring,(0,0,a))
        cylinder('Felloe bolt',(.913*cos(a),.913*sin(a),0),.018,.135,iron,ring,12)
    return hub
def sack(parent,p,scale,angle):
    bag=obj('Sack of coal',p=p,parent=parent)
    bag.scale=scale
    bag.rotation_euler=(U(-.081,.081),U(-.134,.111),angle)
    o=cut('Filled sack',[(.005,0,.143,.112),(.03,.004,.21,.149),(.108,-.016,.249,.165),(.213,-.022,.264,.177),
       (.336,-.011,.233,.162),(.428,.004,.201,.143),(.506,.016,.144,.109),(.556,.022,.061,.059),(.616,.037,.053,.048),
       (.697,.043,.123,.097)],burlap,bag,.021,48)
    for v in o.data.vertices:
        x,y,z=v.co
        fold=atan2(y,x-.034)
        neck=max(0,(z-.471)*4.42)
        scallop=neck*(.019*sin(fold*11+z*9)+.008*cos(fold*17))
        v.co+=Vector((.007*sin(39*y+4*z)+scallop*cos(fold),.009*cos(61*z+x*32)+scallop*sin(fold),.008*cos(x*33-y*19)+neck*.016*sin(5*fold)))
    o.modifiers.new('Stuffing','SUBSURF').render_levels=1
    for k in range(3):rod('Cord',[(.032+.071*cos(a),.067*sin(a),.567+.012*k+.004*cos(2*a+k*.528)) for a in np.linspace(0,tau,67)],.0062,rope,bag,True)
    rod('End',[(.022,.059,.596),(-.028,.144,.489),(-.069,.166,.381),(-.077,.191,.264)],.005,rope,bag)
cart=D.objects['Barrow']
wheels=[]
for s in (-1,1):
    wheels.append(barrow_wheel(cart,1.512,.586*s,.481))
    box('Shaft',(1.356,.392*s,.728),(1.701,.058,.056),wood,.009,cart,(0,.369,0))
    box('Handle post',(.583,.397*s,.914),(.069,.068,.263),pitch,.009,cart,(0,-.167,0))
    for j in range(3):
        box('Side',(1.496,.482*s,.7+.137*j),(1.236,.054,.13),wood,.008,cart)
    for x in (.929,1.991):
        box('Brace',(x,.506*s,.823),(.061,.03,.572),iron,.004,cart)
        for j in range(3):cylinder('Bolt',(x,.529*s,.698+.134*j),.014,.024,copper,cart,12,(pi/2,0,0))
    for j in range(3):
        box('Tailgate',(1.491+.602*s,0,.712+.136*j),(.049,.92,.127),wood,.009,cart)
box('Bed',(1.486,0,.577),(1.273,1.046,.114),wood,.016,cart)
cylinder('Cart axle',(1.512,0,.481),.042,1.416,iron,cart,24,(pi/2,0,0))
cylinder('Handrail',(.537,0,1.014),.022,.906,wood,cart,32,(pi/2,0,0))
for i in range(2):
    for j in range(2):
        sack(cart,(1.18+.559*j,-.21+.42*i,.635),(1.071,1.191,U(.914,1.147)),U(-.247,.261))
for f in shutter_frames():
    t=(f-1)/24
    d=stride/scale*(t+.027*sin(t*1.72+.31)-.027*sin(.31))
    for wheel in wheels:key(wheel,'rotation_euler',(0,d/.481,0),f)

splash=[]
for side in (-1,1):
    for t0 in (1.265,2.794,5.348):
        for j in range(54):
            t=U(t0-.269,t0+.182)+.154*side
            d=stride/scale*(t+.027*sin(t*1.72+.31)-.027*sin(.31))
            v=U(.128,1.037)
            splash.append((1.545+d+U(-.052,.049),.604*side,.002,U(-.27,.67),side*U(.13,.611),v,t+1/24,2*v/9.81,U(.002,.007)))
spray('Off the steel tyres',porter,splash,drips)
# Another trader has drawn up close to the gutter, with his own heavier wheels.
stall=obj('Charcoal stall',p=(2.052,3.534,.006))
stall.rotation_euler.z=pi/2+.116
for s in (-1,1):
    barrow_wheel(stall,0,.721*s,.54)
    for j in range(4):
        box('Boards',(0,.613*s,.673+j*.144),(2.487,.06,.14),pitch,.005,stall)
    for x in (-1.154,0,1.154):
        box('Cart iron',(x,s*.65,.829),(.056,.017,.682),iron,.004,stall)
        for j in range(4):
            cylinder('Bolt',(x,s*.661,.667+j*.148),.0123,.019,lead,stall,10,(pi/2,0,0))
    box('Stake',(-1.15,.513*s,1.396),(.079,.084,1.896),wood,.006,stall)
box('Cart bed',(0,0,.603),(2.563,1.326,.092),wood,.009,stall)
cylinder('Axle',(0,0,.54),.062,1.776,iron,stall,24,(pi/2,0,0))
for x in (-.843,-.398,.036,.556,.949):
    sack(stall,(x,.189,.774),(.969,1.244,U(.984,1.449)),U(-.3,.3))
for j in range(4):
    box('Headboard',(-1.213,0,.673+j*.144),(.055,1.24,.139),wood,.006,stall)
box('Chest',(1.159,3.529,.173),(.501,.861,.345),wood,.013,rot=(0,0,.163))
sack(None,(1.184,3.632,.335),(1,1.2,.91),.12)
sack(None,(1.178,2.772,.012),(1.02,.94,1.06),-1.995)
for x,y,s in [(-3.004,9.672,1.021),(-3.398,10.145,.826),(-3.219,9.191,.716),(3.586,16.414,.647)]:
    box('Packing case',(x,y,.223*s),(.69*s,.844*s,.446*s),tan,.012,rot=(0,0,U(-.161,.107)))
    for z in (.029,.41):
        box('Batten',(x,y,s*z),(.751*s,.868*s,.052*s),wood,.005)
    if s>1:sack(None,(x,y,.442*s),(1.073,1.219,.855),U(0,tau))
group('07 | Spillage and street grit')
from cast import primitive
v,faces,_=primitive(1,8)
rgen=np.random.default_rng(55)
chunks=[];debris=[]
for i in range(750):
    y=U(1.47,24)
    x=(3.547+.094*cos(y*.833)-rng.expovariate(1.78))*rng.choice([-1,1])
    if i>=279 and cos(y*.914*x)>-.08:continue
    if i<279:x,y=rgen.normal(1.105,.246),rgen.normal(2.691,.647)
    w=U(.005,.051)**1.122
    chunks.append(v*rgen.uniform(.76,1.41,v.shape)*np.array([w,1.155*w,w*.829])+(x,y,.48*w))
    debris.extend(tuple(np.array(face)+len(v)*(len(chunks)-1)) for face in faces)
mesh('Loose coal',np.vstack(chunks),debris,coal)

group('08 | The basement eating house')
ash=plain('Coal stain','1a1714',.828)
tin=metal('Tallow cup','796647',.547,.542)
# A cellar kitchen, the offcut counter at the doorway and sooted stove pipe.
stove=obj('Stove',p=(-3.924,12.121,.114))
cylinder('Body',(0,0,.388),.293,.652,iron,stove,56,lip=.023)
for z in (.071,.139,.694,.731):
    cylinder('Hoop',(0,0,z),.31,.028,tin if z<.14 else iron,stove,64,lip=.006)
fire=glow('Hot coals',(1,.179,.022),4.62)
for j in range(13):
    a=-1.01-.113*j
    box('Slit',(.294*cos(a),.294*sin(a),.319),(.009,.021,.138),fire,.004,stove,(0,0,a))
light('Stove window',(-.064,-.374,.312),(1,.285,.094),12.46,.204,parent=stove)
cylinder('Chimney',(-.211,.173,1.214),.071,1.059,iron,stove,36)
for z in (.864,1.561,1.746):
    cylinder('Collar',(-.211,.173,z),.082,.054,lead,stove)
revolve('Kettle',(.045,-.035,.745),[(.01,0),(.157,0),(.183,.033),(.177,.177),(.165,.214),(.185,.238),
    (.183,.254),(.149,.246),(.151,.179),(.003,.128)],iron,stove,64)
rod('Handle',[(.045+.179*cos(a),-.035,.951+.122*sin(a)) for a in np.linspace(0,pi,29)],.008,tin,stove)
cylinder('Tea',(.045,-.035,.96),.148,.009,inside,stove)
cab=obj('Pie counter',p=(-4.43,13.61,.113))
for s in (-1,1):
    for k in (-1,1):
        box('Trestle',(.359*s,.614*k,.36),(.064,.071,.772),wood,.007,cab,(.076*k,-.071*s,0))
for j in range(4):
    box('Board',(-.36+.239*j,0,.752),(.233,1.604,.055),tan,.006,cab)
for j in range(5):
    p=(.26,U(-.584,.585),.78)
    revolve('Tin mug',p,[(.022,0),(.049,0),(.054,.102),(.051,.106),(.045,.096),(.041,.013)],tin,cab,32)
cylinder('Crock',(-.086,-.533,.919),.177,.287,iron,cab,36,lip=.049)
cylinder('Lid',(-.086,-.533,1.068),.179,.031,lead,cab,36)
wick=glow('Tallow',(1,.543,.253),17.82)
for x,y,z in [(-4.373,12.629,1.981),(3.643,17.82,1.883)]:
    a=np.sign(x)
    mount=x+.574*a
    box('Lantern standard',(mount,y,z/2+.211),(.117,.117,z+.198),pitch,.012)
    cylinder('Weather cap',(mount,y,z+.378),.103,.107,iron,n=8,lip=.016)
    cylinder('Post foot',(mount,y,.167),.134,.157,iron,n=8,lip=.008)
    for h in (.25,.307,z-.152,z+.22):
        box('Iron band',(mount,y,h),(.137,.137,.036),iron,.004)
        cylinder('Square spike',(mount,y-.068,h),.016,.021,tin,None,4,(pi/2,0,.2))
    rod('Knee',[(mount,y,z-.177),(x+.126*a,y,z+.251)],.024,iron)
    rod('Scroll',[(mount-.199*a+.098*a*cos(u),y,z+.134+.098*sin(u)) for u in np.linspace(-pi*.68,pi*.98,27)],.012,iron)
    box('Timber bracket',(x+.298*np.sign(x),y,z+.284),(.702,.071,.086),wood,.009)
    rod('Lamp hook',[(x,y,z+.32),(x,y,z+.179),(x+.041,y,z+.132)],.009,iron)
    for k in (-1,1):
        cylinder('Lantern',(x,y,z+.149*k),.121,.063,iron,n=6)
        cylinder('Bead',(x,y,z+.132*k),.123,.012,tin,n=6)
    for a in np.arange(6)*tau/6:
        cylinder('Wire',(x+.101*cos(a),y+.101*sin(a),z),.007,.262,iron,n=9)
    cylinder('Flame',(x,y,z-.023),.027,.136,wick,n=24,lip=.016)
    o=light('Lantern glow',(x,y,z),(1,.479,.178),41,.136)
    for f in range(-3,S.frame_end+5,3):key(o.data,'energy',48.3+3.3*sin(f*.347)+1.33*sin(f*.681+x),f)
steam=plume(stove,(.032,-.023,.981),.536,.041,.382,True)
steam.parent.rotation_euler.z=2.64
steam=plume(stove,(-.211,.173,1.759),.975,.086,.396,False)
steam.parent.rotation_euler.z=-2.286
group('09 | Rain and ash')
rain(41,[(-5.2,1.15,.05),(6.04,13.75,6.66)],(-4.373,12.629,1.981),725,6.147)
rain(78,[(-6.3,13.95,.04),(6.93,35.9,13.445)],(3.643,17.82,1.883),1677,6.484)
m,t,o=material('Drifting coal fog')
p=coord(t)
mist=noise(t,vec(t,'ADD',p,xyz(t,animated(t,0,-3.658),0,0)),.237,4,.653)
haze(t,o,mul(t,mist,.0267),(.521,.634,.769),.217)
box('Mill haze',(0,27,6.172),(12.3,21,12.6),m)
light('A pale light through the mist',(-2.9,30.674,6.38),(.541,.708,1),5127,(5.84,6.271),(-.834,14,1.799)).visible_glossy=False
# Short clothesline along one upper gallery, never across the street.
line=[(-4.677-.091*u,17.431+5.081*u,3.32+.348*u-.224*sin(pi*u)) for u in np.linspace(0,1,81)]
for x,y,z in (line[0],line[-1]):
    box('Clothes pole',(x,y,z*.5+.129),(.071,.069,z+.102),wood,.01)
    rod('Tie to gallery',[(x,y,z),(-6.86,y,z+.218)],.014,iron)
    rod('Stud',[(x,y,z-.868),(-6.32,y,z+.16)],.027,wood)
rod('Washerwoman’s line',line,.006,rope)
for idx,(start,length,height,col) in enumerate([(4,8,.709,'706858'),(16,14,1.03,'b0a48c'),(33,6,.813,'62594b'),(48,21,.986,'8d8b7c')]):
    pieces=[]
    for a in np.linspace(0,1,19):
        for j in range(length+1):
            x,y,z=line[start+j]
            fold=.036*sin(j*1.233+.972*a)+.019*cos(12*a+.52*j)
            pieces.append((x+fold+.169*a*a,y+.038*sin(a*5+idx),z-a*(height+.044*cos(1.39*j))))
    sheet=mesh('Laundry',pieces,grid(length+1,19),cloth(col),smooth=True)
    sheet.shape_key_add(name='Wet')
    for k in range(2):
        flap=sheet.shape_key_add(name='Sway',from_mix=False)
        flap.slider_min=-1
        for j,v in enumerate(flap.data):
            a=(j//(length+1))/18
            v.co+=Vector((.081*a*a*sin(v.co.y*2.1+3.32*a+1.53*k),.031*a*a,.032*a*a))
        for f in range(-4,S.frame_end+6,2):key(flap,'value',.637*sin(f*.183+1.57*k+idx*.72)+.301*cos(.062*f+idx),f)
