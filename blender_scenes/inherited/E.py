"""The ridge: from the great bell through a real arch to the city below."""
from cast import *
from minsk import metal
from steam import haze,plume
S.frame_end=120
end=S.frame_end
C.volume_max_steps=77
C.volume_step_rate=2.81
C.max_bounces=6
C.transparent_max_bounces=11
R.motion_blur_shutter=.451
rng=random.Random(5233)
U=rng.uniform
cam=camera(27.8,3.03)
# Local floor level of the original tower is +86.765 m.
for f in shutter_frames():
    u=(f-1)/(end-1)
    age=max(0,(f-37)/24)
    tremor=sin(tau*8.63*age)*exp(-8.43*age)
    a=u*u*(3-2*u)
    x=6.339+2.552*sin(u*pi*1.192)-1.24*a
    y=-11.762+8.081*u+20.737*u*u
    z=3.578+4.104*a+.265*u+.018*tremor
    eye=Vector((x,y,z))
    r=.337-.214*a+.153*u+.078*exp(-((u-.352)/.196)**2)
    slope=-.107+.029*exp(-((u-.037)/.191)**2)+.054*a+.021*exp(-((u-.315)/.143)**2)+.0026*tremor
    direction=Vector((-sin(r),cos(r),slope)).normalized()
    focus=np.interp(u,[0,.194,.329,.438,.533,.623,.698,.824,1],[8.21,8.98,7.29,5.08,4.15,8.35,27.62,94.,175.])
    lens(cam,f,eye,eye+direction,focus)
environment('venice_dawn_1',.189,2.17)
light('Loaded sky',(-4.,21.,15.),(.429,.669,1.),3094.,(16.,14.),(1.,-3.,6.))
light('Winter afternoon',(-19.,.96,7.77),(1,.472,.184),3734.,(5.,8.),(1.4,-5.,3.41))
light('Silver rim',(23.11,5.21,12.33),(.428,.703,1.),2457.,(8.,9.),(4.,0.,6.))
light('Edge of the arch',(2.14,-23.,9.47),(.552,.638,.782),1547.,(10.,8.),(1.,1.,6.))
light('Lamplight',(10.38,-6.91,2.413),(1.,.458,.143),161.,(.39,1.716),(4.37,-3.22,3.46))
light('Firelight',(3.62,-9.846,6.251),(1.,.54,.243),289.,(1.1,4.6),(1.014,-4.56,3.57))
light('Belfry skylight',(16.52,3.14,8.48),(.468,.681,1.),854.,(2.31,7.33),(5.21,.63,3.93))
for o in list(D.objects):
    if o.type=='LIGHT':o.visible_glossy=False
group('02 | Vista')
distance=749.
sky=obj('Heights of Backlund')
sky.rotation_euler.z=.293
far=plate('The river from the Heights',assets/'Heights.png',distance,1316.,-379.41,1.,.94)
far.parent=sky
t=far.data.materials[0].node_tree
e=t.nodes.get('Emission')
c=e.inputs[0].links[0].from_socket
high=vec(t,'MULTIPLY',c,c)
col=vec(t,'ADD',vec(t,'SCALE',c,.976),vec(t,'SCALE',vec(t,'MULTIPLY',high,high),6.9))
connect(t,e.inputs[0],col)

group('03 | Bell of order')
iron=metal('Forge blackened iron','292525',.345,.88)
brass=metal('Old gold','ae7431',.321,.939)
verdigris=metal('Copper','604933',.389,.85)
ashlar=textured('Honey stone','large_sandstone_blocks_01',5.55,(.58,.581,.556),.813,.019,.038)
sandstone=textured('Limestone','old_sandstone_02',1.933,(.541,.569,.618),.61,0,.013)
slate=textured('Storm-wet slate','roof_slates_03',5.6,(.527,.587,.711),.412,.171,.029,.256)
oak=textured('Ancient oak','wood_table_worn',3.69,(.274,.226,.216),.476,0,.028)
floor=textured('Landing','seaworn_stone_tiles',5.18,(.518,.492,.42),.568,.04,.044,.015)
fired=textured('Bricks','worn_brick_wall',4.11,(.447,.407,.39),.778,0,.016)
warm=glow('The lamp lighters',(1.,.493,.179),3.8)
face=glow('Opal',(1.,.581,.264),1.359)
t=face.node_tree
e=t.nodes.get('Emission')
p=vec(t,'SUBTRACT',coord(t),(-188.42,351.6,75.41))
components=node(t,'SeparateXYZ',Vector=p).outputs
r2=mathnode(t,'MINIMUM',mul(t,components[0],components[0]),mul(t,components[1],components[1]))
r2=add(t,r2,mul(t,components[2],components[2]))
grain=noise(t,p,1.782,5,.732)
stain=noise(t,p,.692,5,.692,.421)
falloff=bias(t,r2,-.0181,1.361)
connect(t,e.inputs['Strength'],mul(t,falloff,bias(t,add(t,grain,stain),1.112,.304)))
m={0:sandstone,1:oak,2:brass,3:ashlar,4:warm,5:warm,6:iron,9:slate,16:face,17:plain('Loophole','171912',.58)}
def remove_bell(k,p,a,c,i):
    r=math.hypot(p[0]+259.1,p[1]-284.63)
    if k in (2,4,5) and r<7.4 and 86.1<p[2]<102.71:return None
    if k==0 and r<.15 and 86.04<p[2]<86.43:return 0
    return i
tower=cast('belfry',m,None,remove_bell)
tower.location=(259.1,-284.63,-86.765)
box('Stone flags',(0,0,-.068),(24.61,24.61,.17),floor,.035)
town=obj('Chancellery',p=(-4.16,8.41,0))
town.rotation_euler.z=1.38
def remove_old_roof(k,p,a,c,i):
    if p[2]>92.94 and math.hypot(p[0]+188.42,p[1]-351.6)<8.27:return None
    return i
clock=cast('chancellery',m,town,remove_old_roof)
clock.location=tower.location
bronze=plain('Bell metal · soot and verdigris','805e42',.314,.834,.069)
t=bronze.node_tree
b=shader(bronze)
p=coord(t)
s=noise(t,p,.817,6,.69,.345)
stains=noise(t,vec(t,'MULTIPLY',p,(3.61,3.61,.583)),2.12,5,.683,.374)
grime=noise(t,p,36.,6,.716,.425)
wear=bias(t,add(t,add(t,s,stains),mul(t,grime,.59)),1.28,-1.234,True)
c=mix(t,wear,'b0844b','2e241d')
oxide=photo(t,ph/'metal_plate_02'/'Diffuse.jpg',vec(t,'SCALE',p,.447))
rust=photo(t,ph/'rust_coarse_01'/'Displacement.jpg',vec(t,'SCALE',p,.397),False)
c=mix(t,.493,c,oxide,'MULTIPLY')
patina=bias(t,add(t,s,rust),2.85,-3.097,True)
connect(t,b.inputs['Base Color'],mix(t,patina,c,'314b41'))
connect(t,b.inputs['Metallic'],bias(t,patina,-.589,.894))
connect(t,b.inputs['Roughness'],bias(t,wear,.314,.184))
connect(t,b.inputs['Normal'],node(t,'Bump',Height=add(t,grime,rust),Distance=.009,Strength=.677).outputs[0])
bell=obj('The great bell')
profile=[(0,12.36),(1.06,12.36),(2.63,12.18),(3.06,11.91),(3.251,11.42),(3.246,10.44),
  (3.44,8.49),(3.81,6.59),(4.36,5.124),(5.012,3.79),(5.331,2.68),(5.49,2.61),(5.796,2.64),
  (5.972,2.96),(6.018,3.076),(6.016,3.218),(5.957,3.381),(5.894,3.866),(5.81,3.972),
  (5.68,4.05),(5.466,4.414),(4.909,5.24),(4.587,5.837),(4.142,6.439),(3.751,8.32),
  (3.62,9.742),(3.567,11.361),(3.563,11.642),(3.297,11.986),(2.894,12.535),
  (2.311,12.771),(1.171,13.097),(.989,14.783),(.114,15.238),(0,15.245)]
revolve('Bronze',ZERO,profile,bronze,bell,n=256)
for r,z,w,mat in [(6.017,3.11,.051,bronze),(6.011,3.237,.018,brass),(5.836,3.937,.039,bronze),(5.739,4.008,.041,brass),
    (5.484,4.338,.076,bronze),(5.431,4.445,.037,brass),(4.904,5.211,.043,brass),(4.84,5.333,.068,bronze),(4.166,6.431,.125,brass),
    (3.821,8.14,.093,bronze),(3.677,9.121,.09,brass),(3.572,11.317,.193,brass)]:
    revolve('Casting band',(0,0,z),[(r+w*cos(a),w*sin(a)) for a in np.linspace(0,tau,13)],mat,bell,168)
cylinder('Clapper',(0,0,6.88),.286,10.86,iron,n=48)
revolve('Clapper ball',(0,0,1.48),[(.888*cos(a),.936*sin(a)) for a in np.linspace(-pi*.5,pi*.5,38)],bronze,n=72)
# Striking hammer. Its face meets the sound bow on frame 37, at the peal.
support=obj('Strike',p=(0,0,0))
support.rotation_euler.z=.065

ax=8.35683
pivot=obj('Hammer pivot',p=(ax,0,1.172),parent=support)
box('Arm',(0,0,1.493),(.32,.382,3.146),iron,.024,pivot)
# Slightly crowned face at the normal of the sound bow.
head=(0.,0.,3.116)
tilt=(0.,2.085,0.)
revolve('Hammer head',head,[(0,-.564),(.14,-.551),(.226,-.53),(.359,-.47),(.43,-.396),(.45,-.334),(.45,.473),(.434,.513),(.264,.549),(0,.549)],iron,pivot,96,tilt)
for s in [-1,1]:
    cylinder('Ferrule',(.309*sin(tilt[1])*s,0,head[2]+.309*cos(tilt[1])*s),.463,.096,brass,pivot,68,tilt,.012)
    box('Bed',(ax, .451*s,.521),(1.066,.326,1.055),oak,.059,support)
    cylinder('Bearing',(ax,.451*s,1.172),.408,.417,bronze,support,64,(pi*.5,0,0))
cylinder('Hinge',(ax,0,1.172),.199,1.662,iron,support,64,(pi*.5,0,0))
for f in range(1,end+1):
    s=max(0.,min(1.,(f-26)/11))
    age=max((f-37)/24,0.)
    lift=.141*exp(-((min(f,26)-26)/9.)**2)
    a=-.365+lift-.419*s*s
    if f>37:a=-.425-.218*exp(-5.657*age)*cos(11.2*age)

    key(pivot,'rotation_euler',(0,a,0),f)
    key(bell,'rotation_euler',(0,.00064*sin(37*age)*exp(-3.1*age),0),f)

# Raised foundry lettering and actual low-relief metalwork follow the curvature.
group('04 | The casting')
gilt=metal('Gilt relief','a57743',.362,.9)
for j,ch in enumerate('BACKLUND'):
    a=-1.013+(j-3.5)*.0734
    lettering('Foundry mark',ch,(5.933*cos(a),5.933*sin(a),3.574),.544,gilt,bell,'GARABD.TTF',(1.442,0,a+pi/2),.017)
for a in (-2.414,-1.941,-1.48,-.546):
    boss=obj('Rose',p=(5.937*cos(a),5.937*sin(a),3.573),parent=bell)
    boss.rotation_euler=(0,1.442,a)
    cylinder('Medallion',ZERO,.079,.051,brass,boss,32,lip=.011)
    for r in (.176,.192):
        rod('Rim',[(r*cos(v),r*sin(v),0.) for v in np.arange(48)*tau/48],.011,gilt,boss,True)
    for j in range(8):
        b=j*pi/4
        rod('Petal',[((.104+.053*cos(v))*cos(b)-.028*sin(b)*sin(v),(.104+.053*cos(v))*sin(b)+.028*cos(b)*sin(v),.015) for v in np.arange(24)*pi/12],.012,brass,boss,True)
for a in np.arange(-2.66,.91,tau/48):
    for side in (-1,1):
        points=[]
        for v in np.linspace(0,1,22):
            h=4.567+.549*(1.-v*v)
            r=5.466-.6742*(h-4.414)+.003
            theta=a+side*pi/48*(1-(1.-v)**2)
            points.append((r*cos(theta),r*sin(theta),h))
        rod('Arcade',points,.024,gilt,bell)
    rod('Thorn',[(5.45*cos(a),5.45*sin(a),4.428),(5.29*cos(a),5.29*sin(a),4.708)],.032,gilt,bell)
    cylinder('Bud',(5.265*cos(a),5.265*sin(a),4.73),.071,.052,brass,bell,28,(0,.976,a),.016)
for z,r in ((1.994,.74),(2.182,.604),(2.398,.311),(2.462,.298)):
    cylinder('Clapper collar',(0,0,z),r,.11,bronze,n=72,lip=.03)

group('05 | Bell cage and striking train')
cross=(pi/2,0,0)
for s in [-1,1]:
    y=.451*s
    box('Skid',(ax+.544,y,.113),(3.556,.405,.216),iron,.022,support)
    for i in range(3):
        x=ax-.43+i*.43
        box('Strap',(x,y,.618),(.149,.373,.805),iron,.016,support)
        for z in (.345,.825):
            cylinder('Bolt',(x,y+.192*s,z),.057,.076,brass,support,6,cross,.006)
    for i in range(3):
        cylinder('Bearing and key',(ax,y+(.183+i*.046)*s,1.172),[.367,.312,.259][i],.079,[brass,iron,verdigris][i],support,48,cross,.01)
    for h,z in [(2.472,.132),(2.654,.106),(1.186,.249),(.432,.212)]:
        box('Strap',(0,0,h),(.364,.426,z),brass,.012,pivot)
        cylinder('Bolt',(0,.216*s,h),.063,.071,iron,pivot,8,cross,.009)
    box('Inlay',(0,.192*s,1.79),(.117,.014,1.086),verdigris,.012,pivot)
    for y0 in (-.506,.506):
        x=ax+(.45+1.22*s)
        cylinder('Anchor',(x,y0,.238),.083,.107,iron,support,6,lip=.016)
# Cast wheel of the striking train.
cylinder('Axle',(ax,-.596,1.172),.136,1.045,iron,support,48,cross,.006)
for r,w,d in [(.64,.073,-.878),(.671,.035,-.878),(.179,.098,-.878)]:
    revolve('Rocker rim',(0,d,0),[(r+w*cos(v),.069*sin(v)) for v in np.linspace(0,tau,13)],iron if r>.4 else brass,pivot,80,cross)
for j in range(8):
    a=j*pi/4
    box('Rib',(.379*sin(a),-.878,.379*cos(a)),(.085,.107,.536),verdigris,.014,pivot,(0,a,0))
    cylinder('Treenail',(.637*sin(a),-.945,.637*cos(a)),.038,.037,brass,pivot,6,cross)
for j in range(42):
    a=j*tau/42
    box('Cog',(.74*sin(a),-.878,.74*cos(a)),(.046,.103,.068),iron,.01,pivot,(0,a,0))
cylinder('Hub',(0,-1.013,0),.165,.101,brass,pivot,8,cross,.021)
box('Keeper',(0,-1.106,0),(.039,.079,.381),iron,.01,pivot)
for y in (-.446,.446):
    rod('Strut',[(ax+.256,y,1.048),(ax+1.806,y,.235)],.131,iron,support)
    box('Plinth',(ax+1.723,y,.337),(.476,.364,.24),oak,.024,support)
# A structural rail, bearings and pinion driving the sector.
pinion=obj('Pinion',p=(ax+.992,-.878,1.172),parent=support)
cylinder('Pinion',ZERO,.207,.188,brass,pinion,48,cross,.011)
for j in range(14):
    a=(j+.5)*tau/14
    box('Tooth',(.239*sin(a),0,.239*cos(a)),(.044,.131,.064),brass,.008,pinion,(0,a,0))
cylinder('Shaft',(0,.336,0),.096,1.164,iron,pinion,32,cross)
cylinder('Cap',(0,-.137,0),.12,.09,iron,pinion,8,cross,.009)
for f in range(1,end+1):
    S.frame_set(f)
    key(pinion,'rotation_euler',(0,-3*pivot.rotation_euler.y,0),f)
for y in (-.615,-1.147):
    box('Journal',(ax+.992,y,.69),(.202,.128,1.224),iron,.016,support)
    cylinder('Cap',(ax+.992,y,1.172),.19,.158,verdigris,support,48,cross,.015)
for y in (-1.25,-.41):
    box('Steel sill',(ax+1.488,y,.095),(1.991,.287,.171),iron,.02,support)
for z,h,r in [(.327,.198,.491),(.776,.778,.34),(1.32,.287,.444),(1.637,.318,.37),(1.848,.126,.445)]:
    cylinder('Counterweight',(ax+1.767,-1.221,z),r,h,iron if h>.2 else verdigris,support,40,lip=.022)
for a in (0,pi/2):
    o=obj('Cable frame')
    o.rotation_euler.z=a
    for j in (-1,1):
        for z in (.129,.239):
            box('Foot rail',(0,j*6.67,z),(17.02,.304,.138),iron,.027,o)
        for k in range(-8,9):
            cylinder('Coach screw',(k,j*6.67,.331),.055,.068,verdigris,o,6,lip=.011)


group('06 | Gallery')
# Balustrade to the void, with different profiles for iron, ashlar and bronze.
for i in (0,-1,1):
    gallery=obj('Parapet')
    gallery.rotation_euler.z=i*pi/2
    box('Sill',(0,11.647,.122),(21,.706,.281),ashlar,.045,gallery)
    for z,r,mat in ((1.533,.086,verdigris),(1.369,.044,iron),(.424,.038,iron)):
        rod('Cap rail',[(-10.4,11.628,z),(10.4,11.628,z)],r,mat,gallery)
    for j in range(-28,29):
        x=j*.302
        if j%7==0:
            revolve('Standard',(x,11.628,0),[(.125,.209),(.155,.34),(.107,.477),(.081,1.316),(.113,1.394),(.096,1.54),(.047,1.646),(.098,1.748),(0,1.951)],iron,gallery,18)
            cylinder('Finial',(x,11.628,1.603),.126,.116,brass,gallery,28,lip=.019)
        else:
            cylinder('Picket',(x,11.628,.858),.025,1.218,iron,gallery,12)
            cylinder('Knop',(x,11.628,.94),.068,.134,verdigris,gallery,12,lip=.021)
for side in (1,-1):
    for cx,cy,r in [(8.212,9.648,.488),(8.862,9.386,.285),(8.097,10.202,.213),(8.209,11.205,.194),(8.186,12.338,.326)]:
        cylinder('Gothic order',(cx*side,cy,.96),r*1.48,1.9,sandstone,n=12,lip=.045)
        for i in range(11):
            cylinder('Engaged pier',(cx*side,cy,2.738+.992*i),r,.997,sandstone if i%4==1 else ashlar,n=36,lip=.022)
        for z,w,a in [(1.94,.103,1.41),(2.112,.08,1.63),(2.314,.296,1.43),(2.557,.084,1.16),(4.89,.141,1.13),(5.05,.066,1.22),(5.193,.151,1.098),(9.221,.078,1.166)]:
            cylinder('Pier moulding',(cx*side,cy,z),r*a,w,ashlar if w>.081 else verdigris,n=36,lip=.025)
for x in (7.95,-7.95):
    cylinder('Tie rod',(x,8.861,9.092),.036,12.05,iron,n=18)
    for z in [3.425,3.874,6.323,6.77,8.97,9.54]:
        cylinder('Tie',(x,8.861,z),.079,.186,brass,n=32,lip=.01)
    box('Corbel',(x,9.277,3.248),(1.013,1.314,.264),sandstone,.075)
    for q in [-.147,.147]:
        rod('Knee',[(x+q,9.463,2.06),(x+q,8.766,3.21)],.083,verdigris)
# Hand-blown lantern on a wall bracket, its glass lit from within.
from minsk import glass
glass_lantern=glass()
hot=glow('Gas mantle',(1.,.437,.115),24)
for x in (7.748,-7.748):
    stand=obj('Lantern',p=(x,8.402,5.297))
    box('Bracket',(0,.565,0),(.117,1.33,.148),iron,.025,stand)
    rod('Scroll',[(0,1.042-1.011*sin(a),-1.08*cos(a)) for a in np.linspace(.04,pi/2,14)],.047,iron,stand)
    for z,r,h,mat in [(0,.347,.141,verdigris),(.075,.326,.086,iron),(.173,.224,.174,brass),(.85,.311,.12,iron),(.941,.337,.081,brass),(1.18,.143,.211,iron)]:
        cylinder('Lamp frame',(0,0,z),r,h,mat,stand,8,lip=.012)
    revolve('Lamp crown',ZERO,[(.361,.957),(.124,1.152),(.116,1.263),(.036,1.31),(0,1.43)],verdigris,stand,8)
    cylinder('Glass',(0,0,.497),.273,.712,glass_lantern,stand,8)
    for i in range(8):
        angle=i*pi/4
        cylinder('Lead',(cos(angle)*.275,sin(angle)*.275,.526),.017,.784,iron,stand,12)
    revolve('Mantle',ZERO,[(0,.245),(.116,.279),(.117,.592),(.061,.658),(.055,.748),(0,.775)],hot,stand,32)
    light('Gas',(0,-.328,.489),(1,.437,.151),52,.23,parent=stand)
    light('Wall reflection',(0,.391,.498),(1,.398,.123),34,.294,parent=stand)


group('07 | Chancellery')
roof=obj('Clock gallery',p=(70.68,66.97,2.235),parent=town)
copper=plain('Oxidised cupola','4a483c',.366,.749,.18)
t=copper.node_tree
b=shader(copper)
p=coord(t,roof)
n=vec(t,'MULTIPLY',p,(.81,.81,.246))
oxide=noise(t,n,.49,6,.671,.615)
streak=noise(t,n,3.42,5,.612,.32)
nick=photo(t,ph/'rusty_metal_04'/'Diffuse.jpg',vec(t,'SCALE',p,.179))
old=bias(t,add(t,oxide,mul(t,streak,.32)),3.51,-1.576,True)
a=mix(t,old,'87522e','345152')
connect(t,b.inputs['Base Color'],mix(t,.658,a,nick,'MULTIPLY'))
connect(t,b.inputs['Roughness'],bias(t,streak,.473,.152))
connect(t,b.inputs['Normal'],node(t,'Bump',Height=streak,Strength=.79,Distance=.043).outputs[0])
for z,r,h,mat in [(3.47,7.55,.213,verdigris),(3.761,7.72,.353,sandstone),(4.126,7.676,.414,ashlar),(4.426,7.997,.245,iron),(4.605,7.49,.128,brass)]:
    cylinder('Cornice',(0,0,z),r,h,mat,roof,96,lip=.039)
def surface(a,v,lift=0):
    r=7.23*(.182+.825*cos(v))+lift
    return r*cos(a),r*sin(a),4.492+8.08*sin(v)
revolve('Dome',ZERO,[(surface(0,j)[0],surface(0,j)[2]) for j in np.linspace(0,pi/2,51)],copper,roof,192)
for j in range(48):
    a=j*pi/24
    rod('Lead roll',[surface(a,v,.031) for v in np.linspace(0,1.42,42)],.094 if j%4==0 else .026,verdigris if j%4==0 else iron,roof)
    if j%2==0:
        cylinder('Drip moulding',(7.641*cos(a),7.641*sin(a),3.82),.226,.584,sandstone,roof,12)
        rod('Pinnacle',[(8*cos(a),8*sin(a),4.36),(8.084*cos(a),8.084*sin(a),4.629)],.048,brass,roof)
    if j%4==0:
        for s in [-1,1]:
            angle=a+s*.114
            cylinder('Lookout jamb',(7.311*cos(angle),7.311*sin(angle),2.13),.177,2.191,sandstone,roof,12)
        for z in (1.267,1.834,2.76):
            box('Transom',(7.355*cos(a),7.355*sin(a),z),( .126,1.989,.074),iron,.01,roof,(0,0,a))
for v in (.02,.167,.333,.497,.658,.82,.989,1.158,1.324,1.461):
    rod('Apron',[surface(a,v,.019) for a in np.arange(120)*pi/60],.036,iron,roof,True)
for h,r,w,mat in [(12.19,2.34,.271,iron),(12.455,2.141,.323,verdigris),(13.441,1.423,1.849,warm),(14.392,1.842,.329,brass),(14.683,1.719,.288,copper)]:
    cylinder('Cupola',(0,0,h),r,w,mat,roof,24,lip=.047)
revolve('Finial',ZERO,[(1.732,14.75),(1.168,15.23),(.811,16.17),(.434,16.47),(.229,17.074),(.297,17.134),(.302,17.637),(0,18.588)],copper,roof)
for j in range(12):
    a=j*pi/6
    cylinder('Pier',(1.417*cos(a),1.417*sin(a),13.453),.153,1.987,iron,roof,12)
for j in range(4):
    side=obj('Face',parent=roof)
    side.rotation_euler.z=j*pi/2
    for z,h,deep,mat in [(-23.912,.406,1.733,iron),(-22.291,.422,1.041,sandstone),(-6.23,.369,1.233,ashlar),(-3.218,.266,1.62,iron),(-2.14,.237,1.958,sandstone),(-.291,.456,1.718,copper),(.067,.148,1.97,iron)]:
        box('Cornice',(0,-9.483,z),(19.319,deep,h),mat,.036,side)
    for i in range(-14,15):
        x=i*.659
        box('Dentil',(x,-9.555,-2.664),(.298,1.181,.516),sandstone,.035,side)
        if i%2==0:
            rod('Console',[(x,-10.159,-2.101),(x,-9.262,-3.686)],.109,verdigris,side)
    for s in [-1,1]:
        x=s*7.89
        cylinder('Mullion',(x,-9.794,-14.299),.459,27.84,sandstone,side,12,lip=.051)
        for z in (-22.62,-20.778,-6.234,-4.544,-.107):
            cylinder('Moulding',(x,-9.794,z),.612,.464,ashlar,side,12,lip=.051)
    x,y=-7.515,-8.041
    for z,r,h,mat in [(1.335,1.561,.264,ashlar),(2.694,1.428,.215,copper),(3.101,1.388,.454,sandstone),(3.41,1.632,.273,iron)]:
        cylinder('Turret',(x,y,z),r,h,mat,side,8,lip=.027)
    revolve('Crocket',(x,y,0),[(1.553,3.417),(.784,5.599),(.539,7.169),(.147,8.156),(.27,8.774),(0,9.941)],copper,side,8)
    for k in range(8):
        a=k*pi/4
        cylinder('Finial',(x+1.316*cos(a),y+1.316*sin(a),2.094),.152,2.359,verdigris,side,12)
        rod('Gable',[(x+rad*cos(a),y+rad*sin(a),zz) for rad,zz in [(1.573,3.422),(.808,5.633),(.546,7.197),(.159,8.246)]],.082,brass,side)
# Directional edge light from the sunset and dim bounce off river haze.
light('Heliograph',(-85.,66.,17.5),(1.,.436,.157),18091.,(17.,7.),(-55.,89.,3.98))
light('From the reach',(-28.,32.,36.45),(.417,.605,1.),20163.,(33.,26.),(-51.,81.,3.98))
light('Grazing light on the copper',(10.49,-4.173,4.912),(1.,.475,.187),235.,.309)
light('Window on the west',(-2.171,-7.286,4.19),(1.,.576,.247),248.,.454)
light('Sky return',(4.744,4.39,1.535),(.388,.582,1.),99.,.479).visible_glossy=False
light('Turn of the hammer',(11.16,-3.762,4.629),(.424,.65,1.),561.,(1.331,2.462),(6.14,1,3.63)).visible_glossy=False
mist,t,out=material('Dust in the lantern')
haze(t,out,.00327,(.716,.73,.745),.293)
box('Interior haze',(0,0,7.88),(25.67,24.475,17.21),mist)


group('08 | After the strike')
cord=textured('Bell rope','brown_leather',.444,(.739,.627,.439),.846,0,.0014)
for x,y,n in [(-4.94,5.733,9),(7.644,4.161,5),(-7.563,-1.611,7)]:
    loops=np.linspace(0,tau*n,n*56)
    points=[]
    for a in loops:
        r=.47+.089*sin(a*.94)+.147*sin(a*.082)
        points.append((x+r*cos(a),y+.741*r*sin(a),.065+.014*a))
    rod('Laid rope',points,.049,cord)
    rod('Running end',[points[-1],(x+.73,y-.231,.78*n/9),(x+.728,y-.334,1.716),(x+.672,y-.224,6.157),(x+.717,y-.419,16.51)],.048,cord)
# Faint clouds of grit from the keeper and outer casting after impact.
grit=plain('Oxide flecks','997f64',.75)
proto=mesh('Scale',[(-1,0,0),(.7,.673,.2),(.166,-.656,.074),(-.3,.041,.44)],[(0,1,2),(0,2,3),(1,3,2),(1,0,3)],grit)
for j in range(218):
    o=proto if j==0 else obj('Scale',proto.data)
    a=U(-1.232,.152)
    h=U(3.867,5.842)
    q=np.interp(h,[3.86,4.05,5.24,5.84],[5.91,5.748,4.957,4.623])
    t0=U(36.7,39.8)
    drift=U(.19,.614)
    speed=U(.394,1.294)
    lift=U(-.125,.471)
    size=U(.003,.015)
    for i in range(14):
        dt=i*.093
        t=t0+dt*24
        r=q+.007+speed*(1.-exp(-dt*2.61))*.451
        z=max(.032,h+lift*dt-4.57*dt*dt)
        key(o,'scale',((size if 0<i<13 else 0),)*3,t)
        key(o,'location',(r*cos(a)+.13*dt,r*sin(a)+drift*.13*dt,z),t)
    for k in (0,1):key(o,'rotation_euler',(U(0,6),U(0,5),U(0,5)),t0+k*32)
# Small pieces of fallen mortar collect against the iron.
for j in range(285):
    o=obj('Loose grit',proto.data)
    y=U(-6.39,7.)
    x=6.54-abs(rng.gauss(.19,.48))
    if j%3==0:x=U(-6.59,6.391);y=6.5-abs(rng.gauss(.18,.24))
    o.location=(x,y,.027)
    r=U(.003,.041)
    o.scale=(r,.86*r,r)
    o.rotation_euler.z=U(0,tau)

from rook import build_rook,beat
group('09 | The flight')
for j in range(21):
    bird,arms=build_rook(j,U(.764,1.117))
    bx,by,bz=U(-35.517,-24.046),U(43.,71.),U(-.799,5.593)
    if j<3:
        bx,by,bz=-28.17-3.39*j,31.731+5.871*j,-1.81+2.51*j
    by+={3:1.2,9:2.6,10:-.4,11:-4.,14:.6,15:4.2,17:1.2,20:-1.6}.get(j,0.)
    phase=U(.0,tau)
    rate=tau*U(2.726,3.361)
    vx=U(10.311,14.82)
    vy=U(-3.16,3.117)
    climb=U(1.316,3.175)
    for f in shutter_frames():
        t=(f-37)/24
        ang=phase+rate*t
        bank=1.717*t+phase
        flap=np.clip(.639+.776*sin(2.714*t+phase),0,1)
        y=by+vy*t+1.434*sin(bank)
        x=bx+vx*t
        z=bz+climb*t+.744*sin(.974*t+phase)+.043*cos(ang)*flap
        key(bird,'location',(x,y,z),f)
        key(bird,'rotation_euler',(.36*sin(bank),-.082+.042*flap*cos(ang),atan2(vy+2.462*cos(bank),vx)),f)
        beat(arms,f,ang,flap)

group('10 | Far traffic')
# Second appearance of the packet along the eastern reach, below bridge level.
boat=obj('Packet',p=(165.,539.,-86.84),parent=sky)
boat.scale=(.748,)*3
boat.rotation_euler.z=-.182
materials=transport()
materials[4]=glow('Saloon',(1,.498,.194),.612)
cast('packet',materials,boat)
for sign in (-1,1):
    wheel=cast('paddle',materials,boat)
    wheel.location=(-2.10,sign*3.986,1.38)
    for f in (1,end):key(wheel,'rotation_euler',(0,.22+5.89/(.748*1.88)*(f-1)/24,0),f)
for f in (1,end):
    t=(f-1)/24
    key(boat,'location',(156.71+5.89*cos(.182)*t,542.64-5.89*sin(.182)*t,-86.854),f)
for x in (-.182,-5.427):
    stack=cast('funnel',materials,boat)
    stack.location=(x,0,4.12)
    stack.rotation_euler.y=-.125
for x,z in [(-13.36,4.19),(12.70,2.18)]:
    mast=cast('mast',materials,boat)
    mast.location=(x,0,z)
    cylinder('Lantern',(x,0,z+7.96),.285,.582,hot,boat)
plume(boat,(-4.239,0.,9.834),7.309,1.14,.726)
# The white water fans out and loses contrast behind the paddle boxes.
foam=glow('Wake',(.351,.377,.439),.084)
for i in range(756):
    d=U(0,1)**1.9
    x=11.44-d*74.61
    y=(4.7+11.66*d+rng.gauss(0,.414+3.48*d))*(-1 if i%2 else 1)
    r=(1-d)**.81*U(.08,.84)
    box('Foam',(x,y,.126+U(-.081,.081)),(3.99*r,r,.225*r),foam,parent=boat)
# Foreground chimneys below us, in front of the distant roofscape.
for x,y,z,power in [(33.,132.,-28.98,.556),(-34.,158.,-42.35,.67)]:
    flue=obj('Stack',p=(x,y,z),parent=sky)
    box('Brick flue',(0,0,-5.9),(3.237,1.249,11.98),fired,.046,flue)
    for z1 in (-1.156,-.318,-.072):box('Brick course',(0,0,z1),(3.414,1.371,.169),fired if z1!=-.072 else sandstone,.024,flue)
    for j in (-1,0,1):
        cylinder('Pot',(j,0,.69),.391,1.337,fired,flue,28,lip=.038)
        cylinder('Coping',(j,0,1.329),.454,.241,fired,flue,36,lip=.035)
        cylinder('Open pot',(j,0,1.454),.314,.037,iron,flue,36,lip=.015)
    # Same breeze as the smoke in the distance.
    flue.rotation_euler.z=3.23
    plume(flue,(0.,0.,1.373),2.11,1.06,power)


# A ripple patch at water level catches the boat's actual light and obscures its keel.
water,t,out=material('Disturbed water')
p=coord(t)
x,y,z=node(t,'SeparateXYZ',Vector=p).outputs
rx=mul(t,x,.037)
ry=mul(t,add(t,y,3.),.0718)
alpha=bias(t,add(t,mul(t,rx,rx),mul(t,ry,ry)),-1.65,1.34,True)
motion=animated(t,0,36.)
h=noise(t,xyz(t,add(t,x,motion),mul(t,y,2.867),0.),.339,4,.637,.418)
n=node(t,'Bump',Height=h,Strength=.778,Distance=.153).outputs[0]
spec=node(t,'BsdfAnisotropic',Color=(.683,.752,.828),Normal=n,Roughness=.114)
mirror=node(t,'MixShader')
connect(t,mirror.inputs[0],alpha)
connect(t,mirror.inputs[1],node(t,'BsdfTransparent').outputs[0])
connect(t,mirror.inputs[2],spec.outputs[0])
connect(t,out.inputs[0],mirror.outputs[0])
mesh('Bow ripples',[(-28,-19,.089),(28,-19,.089),(28,12,.089),(-28,12,.089)],[(0,1,2,3)],water,boat)

