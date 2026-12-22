"""Ironwork and locomotive. Local +X lies along the train's original line."""
from cast import *
from steam import plume,haze
from minsk import metal
S.frame_end=96
end=S.frame_end
R.motion_blur_shutter=.438
C.volume_max_steps=78
C.volume_step_rate=2.31
C.transparent_max_bounces=12
C.sample_clamp_indirect=5
rng=random.Random(1831)
U=rng.uniform
speed=6.19
def position(f):return -15.75+speed*(f-1)/24
cam=camera(29,2.83)
for f in shutter_frames():
    u=(f-1)/(end-1)
    x=position(f)
    a=u*u*(3-2*u)
    eye=Vector((3.45+5.16*u,-5.08-.425*a,1.414-.194*a))
    target=Vector((x+1.963-2.146*a,-.151-.823*a,2.26-1.29*a))
    focus=Vector((x+4.186-3.919*a,-.429-.698*a,2.16-1.06*a))
    lens(cam,f,eye,target,(focus-eye).dot((target-eye).normalized()))
environment('venice_dawn_1',.241,2.07)
light('Turbid daylight',(-27.,-6.,13.),(.523,.751,1.),1245.,(16.,11.),(-13,0,1.2))
light('Station mouth',(-47.,.7,6.2),(.439,.692,1.),4212.,(12.,9.),(5,0,1.2))
light('Sky from west',(2.1,-9.,8.8),(.521,.682,1.),1508.,(8.,7.),(1.3,.1,1.61))
light('Return',(13.82,3.63,7.14),(1.,.644,.334),681.,(6.,5.),(1.,0.,1.2))
light('Brass key',(5.1,-5.17,1.61),(1.,.693,.462),83.,(5.1,1.31),(5.,-.82,.698))
light('Track bounce',(12.3,-3.81,1.268),(.471,.791,1.),112.,(2.26,1.71),(6.,-.96,1.07))
for o in list(D.objects):
    if o.type=='LIGHT':o.visible_glossy=False
group('02 | Class 214 · original engine')
m=transport()
m[4]=glow('Cab practical',(1,.411,.112),.409)
m[12]=plain('Shed daylight','648496',.17,.084)
m[15]=finish('Flue',.53,.51,.13,.76,.43,8.)
m[5]=glow('Gas mantle',(1.,.54,.219),6.487)
m[20]=plain('Cab glass','181e20',.17,.36)
m[21]=plain('Treads','362b26',.31,.853,.11)
m[22]=metal('Connecting rods','797876',.262,.93)
m[23]=metal('Oiled bronze','78522f',.33,.957)
m[24]=glow('An open compartment',(1.,.487,.164),1.19)
for idx in [4,24]:
    tt=m[idx].node_tree
    e=tt.nodes.get('Emission')
    p=coord(tt)
    grim=noise(tt,vec(tt,'MULTIPLY',p,(1.6,1.6,.28)),3.37,5,.657,.18)
    connect(tt,e.inputs['Strength'],mul(tt,e.inputs['Strength'].default_value,bias(tt,grim,3.62,-.969,True)))
iron=metal('Blackened iron','282722',.379,.782)
brass=metal('Darkened brass','bb8340',.304,.873)
steel=metal('Nickel','90877d',.266,.89)
black=plain('Pitch','100f0f',.76)
gilt=plain('Gilt lettering','dea963',.247,.72)
body=obj('Steam locomotive')
for f in (0,end+1):key(body,'location',(position(f),0,0),f)
def livery(k,p,a,c,i):
    if i in (10,11,16):return None
    if k==0 and abs(p[1])<.1 and 1.17<p[2]<1.53 and p[0]<.01:a[1]*=.413
    if -4.582<p[0]<-3.819 and abs(p[1])>1.37 and 1.91<p[2]<2.159 and i==2:return None
    if i==4:return 20
    return i
loco=cast('loco',m,body,livery)
bevel(loco,.0063,2)
tender=cast('tender',m,body)
tender.location=(-8.817,0,0)
coach=cast('coach',m,body,lambda k,p,a,c,i: 24 if i==4 and p[0]%2>.85 else i)
coach.location=(-17.92,0,0)
def instance(o,name,p,parent):
    copy=o.copy()
    o.users_collection[0].objects.link(copy)
    copy.name=name
    copy.parent=parent
    copy.location=p
    return copy
for j in range(1,4):instance(coach,'Carriage',(-17.92-12.43*j,0,0),body)
group('03 | Motion')
wheels={}
from engine import driver_casting,rods,oxblood,machined
def wheel(name,x,sgn,r,phase=0):
    p=(x,sgn*.784,r)
    if name in wheels:
        o=instance(wheels[name],name,p,body)
        o.animation_data_clear()
    else:
        def reface(k,p,a,c,i):
            if name=='driver' and k in (0,5):return None
            if i==13:return 21
            return i
        o=wheels[name]=cast(name,m,body,reface)
        o.location=p
    for f in (0,end+1):
        key(o,'rotation_euler',(0,phase+speed*(f-1)/(24*r),0),f)
    return o
for s in (-1,1):
    phase_offset=(pi*.5 if s<0 else 0)+.621
    for x in [-2.31,-.51,1.29]:
        driver_casting(wheel('driver',x,s,.841,phase_offset),s,m,steel,brass,iron)
    for x in [-4.66,2.844,3.98]:wheel('idler',x,s,.50)
    for x in [-1.84,0,1.84]:wheel('carwheel',-8.817+x,s,.456)
    for j in range(4):
        for x in (-4.19,-2.86,2.86,4.19):wheel('carwheel',-17.92-12.43*j+x,s,.456)
    def bearing(k,p,a,c,i):return {2:23,13:22,6:21}[i]
    coupling=cast('coupling',m,body,bearing)
    piston=cast('piston',m,body,bearing)
    cross=cast('cross',m,body,bearing)
    for o in (coupling,piston,cross):bevel(o,.012,3)
    rods((coupling,piston,cross),s,m,steel,brass,iron)
    for f in shutter_frames():
        a=phase_offset+speed*(f-1)/(.841*24)
        h=.841+.305*cos(a)
        x=-.51+.305*sin(a)
        angle=math.asin((h-1.025)/2.41)
        x2=x+2.41*cos(angle)
        key(coupling,'location',(x,s*.996,h),f)
        key(piston,'location',((x+x2)/2,s*1.154,(h+1.025)*.5),f)
        key(piston,'rotation_euler',(0,angle,0),f)
        key(cross,'location',(x2+.6375,s*1.154,1.025),f)

group('04 | Steam & smoke')
plume(body,(3.07,0,4.49),speed+.61,.671,2.46)
for s in (-1,1):
    vent=plume(body,(3.12,s*1.313,.754),speed,.421,2.46,True)
    vent.parent.rotation_euler=(-s*1.23,0,-s*.304)
    t=vent.data.materials[0].node_tree
    b=next(n for n in t.nodes if n.type=='PRINCIPLED_VOLUME')
    x=node(t,'SeparateXYZ',Vector=coord(t,vent.parent)).outputs[0]
    flow=add(t,animated(t,.0,(end-1)/24),mul(t,x,.06172))
    beat=bias(t,mathnode(t,'SINE',bias(t,flow,2*speed/.841,s*pi*.5)),.52,.59)
    power=mul(t,beat,bias(t,x,.105,1,True))
    old=b.inputs['Density'].links[0].from_socket
    connect(t,b.inputs['Density'],mul(t,old,mul(t,power,1.39)))
light('Headlight',(4.713,0,3.31),(1.,.547,.217),129,.126,parent=body).visible_glossy=False
for s in (-1,1):light('Marker',(4.73,s*1.104,1.803),(1.,.449,.17),28,.099,parent=body).visible_glossy=False


group('05 | Rails & platform')
stone=textured('Wet granite','seaworn_stone_tiles',1.81,(.46,.492,.553),.237,.043,.013,.41)
bed=textured('Railway ballast','cobblestone_floor_09',.583,(.344,.341,.369),.619,.044,.024)
wood=textured('Creosote','wood_table_worn',1.04,(.18,.181,.164),.61,0,.004)
kerb=textured('Limestone','chipped_concrete',1.46,(.66,.643,.59),.259,.052,.008,.36)
box('Track bed',(-22.,0,-.379),(126,5.22,.24),bed)
box('Platform',(-22.,8.74,.218),(126.,13.58,.96),stone,.03)
box('Apron',(-22.,-6.71,-.079),(126.,8.81,.549),stone,.026)
for side in (-1,1):
    y=.784*side
    for z,w,h,mat in [(-.031,.071,.062,steel),(-.089,.021,.093,iron),(-.144,.141,.031,iron)]:
        box('Rail',(-22,y,z),(126,w,h),mat,.007)
for i in range(-86,34):
    x=.619*i
    box('Sleeper',(x,0,-.222),(.259,2.57,.128),wood,.017,rot=(0,0,U(-.008,.008)))
    if x< -20:continue
    for s in (-1,1):
        for k in (-1,1):
            cylinder('Spike',(x,.784*s+.088*k,-.132),.023,.061,iron,n=8)
            box('Dog',(x+.007,.784*s+.076*k,-.132),(.059,.067,.032),iron,.004)
for i in range(-40,15):
    for s in (-1,1):
        y,z=(2.153,.637) if s==1 else (-2.497,.224)
        box('Coping',(i*1.229,y,z),(1.219,.55,.139),kerb,.012)
origin=281.14
shed=obj('Original platform',p=(-origin,-2.55,-10.6))
def apron(k,p,a,c,i):
    if p[0]<origin-80 or p[0]>origin+22 or p[1]>15.6:return None
    return i
cast('canopy',m,shed,apron)
for j in range(-7,3):
    x=137.88+8.272*(j+17)-origin
    light('Mantle',(x,3.93,3.55),(1,.485,.177),77,.147).visible_glossy=False
wall=textured('Station brick','brick_wall_09',2.985,(.48,.44,.42),.76,0,.029)
box('Booking hall',(-21,12.79,5.233),(114,.71,10.75),wall)
box('Inner wall',(-15,-10.811,6.02),(127,.71,12.91),wall)
roof=glow('Overcast glazing',(.359,.534,.742),.619)
sidewall,t,out=material('Soot-dimmed windows')
p=node(t,'NewGeometry').outputs['Position']
x,y,z=node(t,'SeparateXYZ',Vector=p).outputs
mask=noise(t,vec(t,'MULTIPLY',p,(1.4,.8,.41)),.428,5,.611,.16)
n=noise(t,vec(t,'MULTIPLY',p,(4,3.1,.61)),3.,4,.69)
blue=add(t,mul(t,mask,.84),mul(t,n,.32))
height=bias(t,z,.172,-.349,True)
v=bias(t,blue,1.75,-.541,True)
tone=mul(t,bias(t,v,1.137,.109),bias(t,height,.944,.138))
connect(t,out.inputs[0],node(t,'Emission',Color=(.492,.628,.824),Strength=tone).outputs[0])
sidewall.cycles.emission_sampling='NONE'
box('Vault',(-21.,1.,15.991),(118.,24.,.145),roof).visible_shadow=False
box('Glazing',(-72.,1.,7.24),(.12,24.,17.82),sidewall).visible_shadow=False
for j in range(-8,4):
    x=7.5*j-2
    for s in (-1,1):
        cylinder('Column',(x,1+10.91*s,4.108),.236,8.74,iron,n=16)
    for dx in [-.19,.19]:
        rod('Arch',[(x+dx,1+10.95*cos(a),7.81+7.204*sin(a)) for a in np.linspace(0,pi,39)],.142,iron)
    rod('Truss',[(x,1+10.9*cos(a),6.66+7.137*sin(a)) for a in np.linspace(0,pi,39)],.102,iron)
    rod('Cross braces',[(x,1+10.9*cos(a),6.66+7.137*sin(a)+(i%2)*1.207) for i,a in enumerate(np.linspace(0,pi,43))],.052,iron)
    box('Tie',(x,1,7.117),(.11,21.92,.202),iron)
    for k in range(-4,5):
        rod('Dropper',[(x,1+k*2,7.16),(x,1+k*2,6.67+7.137*sqrt(1-(k*2/10.9)**2))],.035,iron)
    for s in [-1,1]:
        y=1+4.8*s
        cylinder('Chain',(x,y,6.643),.022,1.367,iron)

        lamp=obj('Suspended gas lantern',p=(x,y,5.859))
        revolve('Reflector',ZERO,[(.277,.082),(.317,.098),(.31,.133),(.183,.16),(.142,.231),(.057,.278),(.029,.335)],brass,lamp,24)
        revolve('Opal diffuser',ZERO,[(.041,-.286),(.113,-.225),(.149,-.076),(.168,.097)],m[5],lamp,8)
        for a in np.arange(8)*tau/8:
            rod('Cage',[(r*cos(a),r*sin(a),z) for r,z in [(.187,.134),(.155,-.082),(.124,-.224),(.039,-.309)]],.011,iron,lamp)
        for z,r,h,mat in [(-.309,.078,.095,brass),(-.247,.119,.044,iron),(.078,.196,.065,iron),(.289,.087,.063,iron)]:
            cylinder('Collar',(0,0,z),r,h,mat,lamp,16,lip=.009)

        light('Gaslight',(x,y,5.696),(1.,.578,.216),103,.157).visible_glossy=False
for a in np.linspace(0,pi,17):
    box('Roof bar',(-19.,1+10.94*cos(a),7.783+7.308*sin(a)),(106.,.083,.183),iron)
group('06 | The platform haze')
mist,t,out=material('Coal fog')
haze(t,out,.0068,(.518,.612,.719),.27)
box('Haze',(-21.,1.,6.93),(118.,28.,15.11),mist)


group('07 | Worn flags and puddles')
flag=textured('Damp sandstone','old_sandstone_02',1.68,(.226,.251,.264),.469,0,.006,.041)
t=flag.node_tree
b=shader(flag)
p=node(t,'NewGeometry').outputs['Position']
cloud=noise(t,vec(t,'MULTIPLY',p,(.48,1.,.85)),2.0,5,.62,.287)
wet=bias(t,cloud,6.24,-2.439,True)
connect(t,b.inputs['Coat Weight'],bias(t,wet,.895,.068))
connect(t,b.inputs['Coat Roughness'],bias(t,wet,-.224,.301))
connect(t,b.inputs['Coat Normal'],node(t,'Bump',Height=noise(t,p,29.,4,.65),Distance=.00147,Strength=.42).outputs[0])
for j in range(7):
    for i in range(-31,19):
        x=i*.948-.475*(j%2)
        box('Granite flag',(x,-3.093-j*.631,.242+U(-.0028,.0029)),(.94,.625,.091),flag,.0047)
for j in range(3):
    for i in range(-33,17):
        box('Flags',(i*1.316+.657*(j%2),2.776+j*.692,.658+U(-.0015,.0018)),(1.308,.686,.102),flag,.004)
for j in range(-18,20):
    x=j*.711-.071
    box('Drain cover',(x,-2.699,.294),(.677,.118,.021),iron,.0047)
    for k in range(8):
        box('Slot',(x-.274+k*.077,-2.701,.3047),(.038,.082,.003),black,.0013)
group('08 | Platform throat')
for s in (-1,1):
    y=1+10.8*s
    for j in range(-12,6):
        x=j*4.39
        box('Window surround',(x,y,4.091),(.1,.31,8.334),iron,.012)
        box('Glazing',(x+2.195,y,4.692),(4.18,.116,5.23),sidewall).visible_shadow=False
        for z,w in [(1.96,.22),(3.51,.07),(5.181,.083),(7.226,.194)]:
            box('Window frame',(x+2.184,y-.027*s,z),(4.39,.222,w),iron)
        for j2 in range(1,6):
            box('Mullion',(x+.73166*j2,y,4.596),(.06,.186,5.34),iron)
for x in [-63.,-47.,-33.]:
    for j in range(-4,5):
        box('Portal rib',(x,j*2.323+1.,10.858),(.194,.176,8.554),iron)
    for z in [6.49,8.96,10.55,12.07]:
        box('Transom',(x,1.,z),(.155,21.6,.15),iron)
for x in [-37.1,-16.4,-3.18,9.21]:
    for z in [1.775,4.291,7.404,8.67]:
        box('Cornice',(x,-9.44,z),(19.,.38,.228),kerb)
# The arrival building and the upper glazed walk are visible against the end of the shed.
for x in [-28.2,-52.68]:
    box('Walkway',(x,1,6.179),(2.61,22.,.399),iron,.032)
    for dx in [-1.024,1.024]:
        box('Toprail',(x+dx,1,7.62),(.162,21.9,.148),iron)
        for y in np.arange(-9.811,11.6,.207):
            box('Rails',(x+dx,y,6.962),(.036,.036,1.371),iron)
for x in np.arange(-41.,20.,5.1):
    for y in [-4.26,4.924]:
        z=7.95
        for i in range(2):
            box('Trunk',(x,y+i*.16,z),(5.13,.108,.105),iron)
        cylinder('Support',(x,y,z+.631),.034,1.51,iron)
wall_dark=plain('Bottle green','102523',.308,.178,.25)
for x in (-18.,-3.6,10.8):
    sign=obj('Station sign',p=(x,4.918,3.256))
    sign.rotation_euler.z=pi*.402
    box('Way out',(0,0,0),(3.16,.122,.718),wall_dark,.048,sign)
    for z in [-.309,.309]:
        box('Rule',(0,-.067,z),(3.024,.021,.02),brass,.005,sign)
    for xx in [-1.502,1.502]:
        box('Rule',(xx,-.067,0),(.02,.021,.619),brass,.005,sign)
        cylinder('Hanger',(xx,0,.79),.016,.913,iron,sign)
    lettering('Arrival board','B A C K L U N D',(0,-.074,0),.347,plain('Bone enamel','eddfbe',.36),sign,font='timesbd.ttf',depth=.004)
group('09 | Fittings')
for s in (-1,1):
    box('Running board',(-.61,s*1.292,1.495),(10.104,.187,.123),iron,.008,body)
    box('Side beam',(-.6,s*.571,.71),(9.796,.081,.397),iron,.026,body)
    for x in (-2.31,-.51,1.29):
        cylinder('Axle',(x,0,.841),.135,1.632,steel,body,36,(pi/2,0,0))
        box('Horn block',(x,s*.584,.844),(.512,.138,.433),iron,.021,body)
        for i in range(6):
            r=.547-.036*i
            rod('Leaf spring',[(x+q*r,s*.631,1.282-.023*i+.071*q*q) for q in np.linspace(-1.,1.,17)],.0151,iron,body)
        for sx in [-1,1]:
            box('Hanger',(x+sx*.47,s*.631,1.346),(.068,.104,.294),steel,.0094,body)
    for x in np.arange(-2.524,2.464,.283):
        for z in [1.634,2.981]:
            y=math.sqrt(max(.0,.951**2-(z-2.39)**2))
            tip=Vector((0,s*y,z-2.39)).normalized()
            cylinder('Fastener',(x,s*y,z),.022,.021,brass,body,12,tip.to_track_quat('Z','Y').to_euler())
    lettering('Cab number','2 1 4',(-4.14,1.374*s,2.083),.261,gilt,body,'timesbd.ttf',(pi*.5,0,0 if s<0 else pi),.0041)
    for x in [-4.916,-4.154,-3.373]:
        box('Cab blind',(x,s*1.255,3.441),(.573,.02,.304),m[4],.017,body)
    for i in range(4):
        rod('Brake hose',[(4.519+q*.218+.185*sin(pi*q),s*(.32+.248*q)+.008*i,1.196-.798*q) for q in np.linspace(0.,1.,23)],.019,iron,body)
    for zz in (.981,1.231):
        for yy in [.236,.598,1.083,1.32]:
            cylinder('Buffer rivet',(4.521,s*yy,zz),.036,.053,steel,body,8,(0,pi/2,0))
    for rad,x,h,mat in [(.192,4.54,.071,iron),(.183,4.566,.057,brass),(.161,4.572,.054,iron),(.128,4.599,.014,brass)]:
        cylinder('Coupling lamp',(x,1.104*s,1.803),rad,h,mat,body,52,(0,pi/2,0))
    cylinder('Stem',(4.36,s*1.104,1.56),.064,.301,iron,body)
    box('Support',(4.345,s*1.104,1.361),(.242,.228,.13),iron,.019,body)
    rod('Handrail',[(4.193,s*.937,1.755),(4.329,s*.937,2.774),(4.28,s*.861,3.048),(4.082,s*.771,3.181)],.024,steel,body)
for h,r,mat,x in [(.128,.211,iron,4.5),(.068,.227,brass,4.569),(.046,.211,iron,4.59),(.025,.193,brass,4.613)]:
    cylinder('Headlamp',(x,0,3.31),r,h,mat,body,60,(0,pi/2,0))

# Ribbed reflector and a slightly smoked lens. Emission falls off at the bezel.
optic=plain('Pressed amber glass','693417',.127,.237,.51)
t=optic.node_tree
b=shader(optic)
x,y,z=node(t,'SeparateXYZ',Vector=coord(t)).outputs
r2=add(t,mul(t,x,x),mul(t,y,y))
f=mathnode(t,'POWER',bias(t,r2,-1,1,True),2.92)
ribs=bias(t,mathnode(t,'SINE',mul(t,mathnode(t,'SQRT',r2),51.97)),.241,.882)
power=mul(t,ribs,add(t,bias(t,f,6.97,.193),bias(t,r2,-739.,25.238,True)))
connect(t,b.inputs['Emission Color'],(1.,.521,.206))
connect(t,b.inputs['Emission Strength'],add(t,power,mul(t,bias(t,r2,-17.,1.85,True),24.7)))
optic.cycles.emission_sampling='NONE'
for y,z,r,x in [(0.,3.31,.178,4.625),(-1.104,1.803,.113,4.606),(1.104,1.803,.113,4.606)]:
    lensglass=revolve('Lens',(x,y,z),[(1,0),(.986,.061),(.949,.107),(.794,.142),(.622,.162),(.414,.179),(.114,.19),(0,.19)],optic,body,72,(0,pi/2,0))
    lensglass.scale=(r,)*3
    for depth in (-1,1):
        rod('Lamp guard',[(x+r*(.219-.156*u*u),y+r*u,z+r*depth*.674) for u in np.linspace(-.831,.831,11)],.006 if y==0 else .0045,iron,body)
    rod('Bezel',[(x+.005,y+r*cos(a),z+r*sin(a)) for a in np.arange(72)*tau/72],r*.052,brass,body,True)

box('Number plate',(4.223,0,2.879),(.058,.534,.223),brass,.021,body)
box('Enamel',(4.251,0,2.879),(.024,.511,.204),black,.016,body)
lettering('Engine no.','214',(4.272,0,2.88),.188,gilt,body,'timesbd.ttf',(pi*.5,0,pi*.5),.002)
for i in range(31):
    a=i*tau/31
    cylinder('Stud',(4.198,.697*cos(a),2.39+.697*sin(a)),.024,.059,iron,body,12,(0,pi/2,0))
rod('Handle',[(4.292,-.482,2.112),(4.371,-.463,2.126),(4.371,-.26,1.982),(4.281,-.252,1.967)],.018,steel,body)


group('10 | The end of the shed')
for x in [-59.,-53.6]:
    y=-.17
    box('Gallery',(x,1,6.182),(1.162,22.926,.483),iron)
    for z,width in [(5.8,.307),(6.36,.287),(7.68,.104)]:
        box('Bressummer',(x,1.,z),(.31,22.74,width),iron)
    for i in range(-3,4):
        box('Rib',(x,1+.71*i,9.076),(.114,.082,5.81),iron)
    for j in [-1,1]:
        box('Yard pier',(x,y+j*5.41,2.971),(1.761,4.673,6.281),wall,.036)
        for z,w in [(.694,.41),(3.377,.28),(6.069,.43)]:
            box('Quoin',(x,y+j*5.41,z),(1.974,4.859,w),kerb,.02)
    rod('Portal',[(x+.679,y+3.176*cos(a),3.481+2.47*sin(a)) for a in np.linspace(0,pi,41)],.334,kerb)
    for j in range(17):
        a=(j+.5)*pi/17
        box('Voussoir',(x+1.004,y+3.173*cos(a),3.481+2.47*sin(a)),(.42,.47,.612),kerb,.019,rot=(a-pi/2,0,0))
for k in range(8):
    x=-25.741+k*5.701
    for side in [-1,1]:
        y=-8.47 if side<0 else 8.991
        cylinder('Casting',(x,y,3.684),.159,7.058,iron,n=20)
        for z,r,h in [(.43,.311,.287),(.714,.255,.167),(1.22,.211,1.),(1.808,.264,.116),(1.965,.188,.307),(4.102,.221,.096),(5.716,.266,.097),(5.983,.247,.495),(6.629,.291,.265),(7.001,.461,.217)]:
            cylinder('Post',(x,y,z),r,h,iron if h>.13 else brass,n=20)
        for sign in [-1,1]:
            rod('Spandrel',[(x+sign*1.688*(1.-cos(a)),y,5.504+1.5*sin(a)) for a in np.linspace(0,pi/2,16)],.049,iron)
            rod('Flower',[(x+sign*(.448+.281*cos(a)),y,6.638+.281*sin(a)) for a in np.linspace(0,tau,32)],.033,iron,cyclic=True)
        box('Girder',(x,y,7.06),(5.717,.39,.303),iron)
        box('Soffit',(x,y,6.914),(5.717,.474,.082),brass)
    box('Timetable',(x,-8.312,2.741),(2.608,.292,1.657),iron,.016)

    box('Waiting room',(x,-8.14,2.73),(2.341,.073,1.441),m[4],.013)
    for i in (-1.5,-.5,.5,1.5):
        box('Frame',(x+i*.779,-8.082,2.73),(.049,.046,1.451),brass)
    for j in range(3):
        u=x+(j-1)*.779
        plate=obj('Enamel',p=(u,-8.086,2.73))
        plate.rotation_euler.z=pi
        a=[[1,0,1],[1,1,2],[2,0,1],[1,2,1],[1,1,0]][k%5][j]
        heading=['T I N G E N','D E P A R T U R E S','R O Y A L   M A I L'][a]
        box('Notice',(0,0,.423),(.673,.017,.203),wall_dark,.001,plate)
        lettering('Heading',heading,(0,-.013,.415),.063 if a else .092,gilt,plate,'timesbd.ttf',depth=.0009)
        for z in (-.528,.243,.58):
            box('Rule',(0,-.002,z),(.612,.007,.01),iron,parent=plate)
        if a==1:
            for h in range(11):
                for c in range(3):
                    box('Schedule',(-.19+c*.188,-.004,.169-.06*h),(.156-.029*((h+4*c+k)%3),.019,.015),iron,parent=plate)
        else:
            r=.192
            rod('Seal',[(r*cos(v),-.005,-.107+r*sin(v)) for v in np.linspace(0,tau,32)],.017,iron,plate,True)
            lettering('Monogram','R M' if a else 'B R',(0,-.012,-.104),.136,iron,plate,'timesbd.ttf',depth=.0008)
            for h in range(3):box('Rule',(0,-.004,-.377-.053*h),(.509-h*.067,.012,.018),iron,parent=plate)

group('11 | Baggage')
cases=library('vintage_suitcase')
for i,(x,y,z,a) in enumerate([(-2.635,-6.042,.289,.91),(-2.671,-5.557,.289,1.438),(-11.786,-6.031,.289,1.93),(-15.154,-6.44,.289,.379),(1.7,3.128,.714,.271)]):
    stand=obj('Case',p=(x,y,z))
    stand.rotation_euler.z=a
    for piece in cases:
        if '_0%d_'%(i%2+1) not in piece.name:continue
        p=piece.location.copy()
        p.x-=.4584 if i%2==0 else -.4559
        instance(piece,'Buckles',p,stand)
for piece in cases:piece.hide_render=True
for x,y,z0 in [(-6.34,3.81,.718),(.62,4.21,.709),(-14.,2.96,.712),(-12.1,-5.6,.29),(-19.1,-5.71,.29)]:
    bench=obj('Oak bench',p=(x,y,z0))
    if y<0:bench.rotation_euler.z=pi
    for q in (-1,1):
        for s in [-1,1]:
            rod('Foot',[(q*1.02,.24*s,.017),(q*1.02,.163*s,.266),(q*1.02,.238*s,.447)],.034,iron,bench)
        rod('Back',[(q*1.02,.238,.421),(q*1.02,.374,1.079)],.031,iron,bench)
    for j in range(5):
        box('Seat',(0,.103*j-.217,.457),(2.673,.094,.051),wood,.014,bench)
        box('Slat',(0,.239+j*.019,.591+.098*j),(2.673,.047,.083),wood,.014,bench,(.21,0,0))
# Light shafts along the platform pass through three square leaded bays.
group('12 | Rain light')
for x in (-12.5,-4.1,4.3):
    l=light('Scattered sky',(x-2.53,9.86,7.094),(.511,.673,1.),4220.,.285)
    l.data.type='SPOT'
    l.data.spot_size=.51
    l.data.spot_blend=.678
    l.visible_glossy=False
    aim(l,(x,-4.87,0.))
    light('Grazing sun',(x-.57,-5.95,1.077),(1.,.561,.264),78.,(2.417,1.516),(x+2.,-.981,.95)).visible_glossy=False


group('13 | Through the steam')
beam=light('Beam',(4.67,0,3.31),(1.,.617,.359),1261.,.163,parent=body)
beam.data.type='SPOT'
beam.data.spot_size=.487
beam.data.spot_blend=.873
aim(beam,(21.,0.,1.117))
beam.visible_glossy=False
# Riveted smokebox, lid dogs, hook, buffers and coupling.
for j in range(2):
    x=2.493+j*1.336
    for a in np.linspace(0,tau,51,endpoint=False):
        axis=Vector((0,cos(a),sin(a)))
        cylinder('Boiler rivet',(x,.976*cos(a),2.39+.976*sin(a)),.023,.015,iron,body,12,axis.to_track_quat('Z','Y').to_euler())
for z in (1.986,2.823):
    x=4.271
    cylinder('Lid hinge',(x,.673,z),.04,.197,iron,body,32)
    for h in (-.079,.079):
        cylinder('Cap',(x,.673,z+h),.053,.024,brass,body,28)
    box('Hinge strap',(x,.404,z),(.061,.478,.056),iron,.011,body)
    for y in (.23,.371,.511,.621):
        cylinder('Bolt',(x+.038,y,z),.016,.042,steel,body,8,(0,pi/2,0))
for y in [-.85,.85]:
    cylinder('Buffer rim',(5.056,y,1.124),.217,.028,iron,body,72,(0,pi/2,0))
    cylinder('Buffer face',(5.072,y,1.124),.181,.015,m[22],body,72,(0,pi/2,0))
    for i in range(7):
        cylinder('Spring',(4.623+.043*i,y,1.124),.171,.017,iron,body,34,(0,pi/2,0))
box('Shackle',(4.582,0.,1.127),(.261,.304,.293),iron,.027,body)
for j in range(3):
    x=4.773+.056*sin(1.43*j)
    rod('Draw-link',[(x+.091*cos(a)*cos(j*pi*.5),.091*cos(a)*sin(j*pi*.5),.983-.215*j+.152*sin(a)) for a in np.linspace(0,tau,42,endpoint=False)],.024,steel,body,True)
for xx in [-2.416,-1.371,-.294,.69,1.649]:
    for a in np.linspace(3.06,4.01,8):
        cylinder('Rivet',(xx,.943*cos(a),2.39+.943*sin(a)),.014,.015,brass,body,10,Vector((0,cos(a),sin(a))).to_track_quat('Z','Y').to_euler())
# Weathered plate, darker at the repeatedly oiled edges.
for k in (6,14,13,23):
    mat=m[k]
    t=mat.node_tree
    sh=shader(mat)
    p=coord(t)
    uv=vec(t,'MULTIPLY',p,(.637,.486,.411))
    scuff=photo(t,ph/'metal_plate_02'/'Diffuse.jpg',uv)
    grit=photo(t,ph/'rust_coarse_01'/'Diffuse.jpg',vec(t,'MULTIPLY',uv,(1.91,1.44,1.53)))
    pigment=sh.inputs['Base Color'].links[0].from_socket
    wear=add(t,noise(t,p,4.71,5,.643,.231),noise(t,p,61.,4,.715))
    mixval=bias(t,wear,2.36,-2.516,True)
    tint=mix(t,.414,pigment,scuff,'MULTIPLY')
    connect(t,sh.inputs['Base Color'],mix(t,mul(t,mixval,.48),tint,grit))
    old=sh.inputs['Roughness'].links[0].from_socket
    connect(t,sh.inputs['Roughness'],bias(t,add(t,old,mul(t,mixval,.24)),.953,.011,True))
    old=sh.inputs['Normal'].links[0].from_socket
    scratches=photo(t,ph/'metal_plate_02'/'Displacement.jpg',uv,False)
    connect(t,sh.inputs['Normal'],node(t,'Bump',Height=scratches,Normal=old,Distance=.0015 if k!=14 else .00064,Strength=.572).outputs[0])


group('14 | Timekeeper')
for j in (11,16):
    x=137.88+8.272*j-origin
    for i,num in enumerate(('XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI')):
        a=i*pi/6
        lettering('Numeral',num,(x+.145,6.417+.295*sin(a),3.561+.295*cos(a)),.102,iron,font='timesbd.ttf',rot=(pi/2,0,pi/2),depth=.0009)
    for r in (.493,.516,.575):
        rod('Clock trim',[(x+.142,6.417+r*cos(a),3.561+r*sin(a)) for a in np.arange(72)*pi/36],.008,brass,cyclic=True)
    lettering('Maker','L O E N',(x+.146,6.417,3.421),.045,iron,font='timesbd.ttf',rot=(pi/2,0,pi/2),depth=.0006)
    cylinder('Pin',(x+.223,6.417,3.561),.024,.017,gilt,n=12,rot=(0,pi/2,0))

# Fleeting passenger profiles, seen from the platform against the compartment lights.
group('15 | Carriage windows')
shade=plain('Shadow behind condensation','281e1b',.62)
cloth=plain('Heavy velvet','45261d',.82)
sash=metal('Painted metal sash','281b14',.376,.486)
for j in range(3):
    for k,cx in enumerate([-4.822,-3.616,-1.206,0.,1.206,3.616,4.822]):
        p=-17.92-12.43*j+cx
        h=U(.057,.36)
        box('Blind',(p,-1.341,3.236-h/2),(.918,.013,h),cloth,.003,body)
        box('Lower edge',(p,-1.348,3.231-h),(.916,.019,.018),sash,.003,body)
        box('Upper light',(p,-1.354,2.984),(.93,.031,.035),sash,.002,body)
        box('Sash',(p,-1.354,3.104),(.031,.031,.223),sash,.002,body)
        if (2*k+j)%4==1 or k==2:continue
        side=1 if U(0,1)>.44 else -1
        passenger=obj('Seated traveller',p=(p+U(-.205,.163),-1.357,2.231),parent=body)
        passenger.scale=(1.,.102,U(.842,1.064))
        passenger.rotation_euler.y=-.07*side
        revolve('Shoulders',ZERO,[(.192,0),(.19,.19),(.17,.26),(.066,.323),(.057,.412)],shade,passenger,24)
        head=obj('Profile',p=(.009*side,0,.453),parent=passenger)
        revolve('Passenger',ZERO,[(.018,-.104),(.074,-.08),(.094,-.024),(.088,.054),(.073,.089),(.023,.123)],shade,head,28)
        rod('Brow',[(side*.082,0,.014),(side*.101,0,-.011),(side*.078,0,-.035)],.01,shade,head)
        if (j+k)%3:
            cylinder('Brim',(.018*side,0,.051),.149,.019,shade,head,32)
            cylinder('Felt',ZERO,.091,.098,shade,head,32,lip=.02).location.z=.094
        for f,a in [(1,-.112),(U(24,46),.166),(96,-.042)]:
            key(head,'rotation_euler',(0,a*side,0),f)


group('16 | Light along the oilways')
for mat in (oxblood,machined,m[22]):
    t=mat.node_tree
    b=shader(mat)
    p=coord(t)
    offset=node(t,'ObjectInfo').outputs['Random']
    p=vec(t,'ADD',p,xyz(t,offset,0,offset))
    d=photo(t,ph/'rusty_painted_metal'/'Displacement.jpg',vec(t,'SCALE',p,1.678),False)
    n=noise(t,p,14.88,5,.74,.371)
    scar=noise(t,vec(t,'MULTIPLY',p,(3.72,8.12,24.9)),10.,4,.642)
    oil=noise(t,p,4.31,3,.55)
    wear=bias(t,add(t,add(t,mul(t,n,.868),mul(t,scar,.697)),mul(t,d,.39)),5.761,-6.173,True)
    if mat==oxblood:
        red=mix(t,bias(t,oil,2.38,-.73,True),'371710','812d20')
        aged=mix(t,wear,red,'211c16')
        connect(t,b.inputs['Base Color'],aged)
        connect(t,b.inputs['Metallic'],bias(t,wear,.47,.382))
        connect(t,b.inputs['Roughness'],bias(t,oil,.421,.161))
    else:
        alloy=mix(t,bias(t,add(t,oil,n),1.21,-.722,True),'585451','afa593' if mat==machined else '9a9180')
        connect(t,b.inputs['Base Color'],mix(t,wear,alloy,'252321'))
        connect(t,b.inputs['Roughness'],bias(t,add(t,scar,wear),.153,.157))
    connect(t,b.inputs['Normal'],node(t,'Bump',Height=add(t,add(t,n,mul(t,scar,.179)),d),Distance=.00244,Strength=.679).outputs[0])
for i in range(3):
    x=8.493-.972*i
    light('Raking window',(x,-6.92,1.197+1.063*i),(.512,.684,1.),44.,(.71,.79),(x+.378,-.728,.774)).data.shape='ELLIPSE'
for x in [2.94,11.44]:
    light('Platform reflection',(x,-7.163,.913),(1.,.57,.233),32.,(1.453,.442),(x-.743,-.93,.977)).data.shape='ELLIPSE'
for x in (-19.778,-8.993,1.792):
    l=light('Roof light',(x,8.084,12.717),(.619,.793,1.),17210.,.261)
    l.data.type='SPOT'
    l.data.spot_size=.338
    l.data.spot_blend=.643
    l.visible_glossy=False
    aim(l,(x+7.431,-4.006,0.))


group('17 | Porter’s light')

from minsk import glass
stand=obj('Storm lantern',p=(-3.81,-6.735,.29))
stand.rotation_euler.z=-.29
for r,z,h,mat in [(.144,.032,.064,iron),(.126,.073,.051,brass),(.116,.126,.062,iron),(.091,.17,.052,brass),(.128,.397,.04,iron),(.142,.422,.018,brass),(.099,.478,.091,iron),(.123,.528,.028,iron),(.051,.555,.026,brass)]:
    cylinder('Lamp housing',(0,0,z),r,h,mat,stand,48,lip=.007)
revolve('Chimney',ZERO,[(.08,.148),(.112,.201),(.117,.258),(.109,.302),(.089,.379),(.087,.418)],glass(),stand,48)
revolve('Wick',ZERO,[(.019,.176),(.036,.212),(.034,.232),(.015,.287),(.002,.338)],glow('Flame',(1,.46,.153),15),stand,28)
for s in (-1,1):
    y=.157*s
    rod('Side tube',[(0,.076*s,.074),(0,y,.142),(0,y,.441),(0,.087*s,.487)],.019,iron,stand)
    cylinder('Hinge',(0,y,.404),.03,.056,brass,stand,24,(pi/2,0,0))
    rod('Guard',[(.121*s*cos(a),.151*sin(a),.22+.106*sin(a)) for a in np.linspace(-pi/2,pi/2,24)],.006,iron,stand)
rod('Carry handle',[(.06*cos(v),.183*sin(v),.404+.321*cos(v)) for v in np.linspace(-pi/2,pi/2,38)],.009,iron,stand)
light('Pool of light',(-3.75,-6.593,.54),(1.,.498,.168),7.39,.086).visible_glossy=False
light('Oil flame',(-3.798,-6.743,.527),(1.,.406,.144),3.68,.026)
ticket=textured('Buff card','white_plaster_rough_02',.4,(1.,.77,.467),.853,0,.0003)
rod('Twine',[(-2.588,-5.547,.843),(-2.53,-5.47,.811),(-2.46,-5.467,.732)],.0035,wood)
box('Luggage tag',(-2.467,-5.456,.702),(.007,.073,.139),ticket,.004,rot=(.166,.087,-.127))

# Fishplates at the two joints heard as the drivers pass.
for x in [-9.66,2.74]:
    for s in (-1,1):
        y=.784*s
        box('Joint',(x,y,.0005),(.014,.066,.002),black)
        for k in (-1,1):
            box('Fishplate',(x,y+k*.021,-.089),(.617,.021,.064),iron,.002)
            for dx in (-.238,-.14,.14,.238):
                cylinder('Bolt',(x+dx,y+k*.04,-.089),.019,.023,steel,n=6,rot=(pi/2,0,0))


from porter import platform_porter
platform_porter(iron,brass,wood)
from traveller import waiting
waiting(brass,iron,ticket)

