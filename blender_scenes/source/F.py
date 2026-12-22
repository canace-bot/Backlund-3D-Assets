"""The last crossing before dawn. Roofs, suspended carriage and twin-screw dirigible."""
from cast import *
from minsk import metal
from steam import plume
S.frame_end=168
C.volume_max_steps=54
C.volume_step_rate=3.32
C.adaptive_threshold=.015
C.adaptive_min_samples=6
R.motion_blur_shutter=.476
rng=random.Random(1383)
U=rng.uniform
cam=camera(46,4.46,3100)
for f in shutter_frames():
    u=(f-1)/(S.frame_end-1)
    a=u*u*(3-2*u)
    eye=Vector((-3.27+5.87*u+1.07*a,-4.56+8.64*u+2.46*a,1.964+1.28*u+2.693*a+.384*sin(pi*u)))
    yaw=-.054+.059*u+.028*a
    pitch=.004-.031*a-.005*sin(2.1*pi*u)
    focus=1/(.0031+.164/(1+exp(31*(u-.129))))
    lens(cam,f,eye,eye+Vector((sin(yaw),cos(yaw),pitch)),focus)
environment('venice_dawn_1',.273,1.77)
light('Blue cloud vault',(6,1,21),(.454,.705,1.),2480,(19,24),(0,6,0))
light('Peach rim',(-18,17,7),(1.,.559,.318),3760,(16,5),(0,7,1))
sun=D.lights.new('Light under the cloud','SUN')
sun.energy=2.35
sun.color=(1,.623,.367)
sun.angle=.114
aim(obj('Low eastern sky',sun,(-46,72,16)),(0,0,0))
group('02 | The station district and the twin spires')
horizon=1070
span=1060
sky=plate('The Tussock at six',assets/'plates'/'EarlyBank.png',horizon,span,4-.586*span*809/1942,1,1.)
t=sky.data.materials[0].node_tree
e=t.nodes.get('Emission')
pix=e.inputs[0].links[0].from_socket
bright=vec(t,'MULTIPLY',pix,pix)
connect(t,e.inputs[0],vec(t,'ADD',vec(t,'SCALE',pix,.856),vec(t,'SCALE',vec(t,'MULTIPLY',bright,bright),5.46)))

group('03 | Post Office airship · canvas gas cells')
ship=obj('Royal mail • No. 7')
for f in shutter_frames():
    t=(f-1)/24
    key(ship,'location',(-119.63+13.41*t,455-6.17*t,33.31+.101*t+.271*sin(.83*t)),f)
    key(ship,'rotation_euler',(.056+.043*sin(t*.51),-.026-.0085*cos(.77*t),-.481+.033*sin(t*.575)),f)
def aerial(mat):
    t=mat.node_tree
    out=t.nodes.get('Material Output').inputs['Surface']
    bsdf=out.links[0].from_socket
    mixsh=node(t,'MixShader')
    connect(t,mixsh.inputs[0],.124)
    connect(t,mixsh.inputs[1],bsdf)
    connect(t,mixsh.inputs[2],node(t,'Emission',Color=(.394,.461,.55),Strength=1.).outputs[0])
    connect(t,out,mixsh.outputs[0])
    mat.cycles.emission_sampling='NONE'
    return mat
canvas=aerial(textured('Lacquered twill','white_plaster_rough_02',11.21,(.192,.218,.229),.657,.091,.047,.046))
rib=aerial(plain('Graphited rib tape','313237',.653,.094))
gilt=aerial(plain('Ochre piping','b5793a',.428,.54))
coal=aerial(plain('Airframe','28252a',.413,.44,.09))
bronze=aerial(plain('Muntz sheathing','875533',.364,.693))
garnet=aerial(plain('Royal madder','632323',.632))
lit=glow('Cabin port',(1.,.481,.218),1.53)
pale=glow('Navigation lamp',(1.,.643,.342),16.)
def gas(x,r,angle):
    return (x,-r*cos(angle),r*sin(angle))
# Thirty longitudinal gores. A little fabric rises between the bands.
stations=[(-41,.32),(-40,1.53),(-38,2.8),(-34,4.51),(-28,6.32),(-22,7.64),(-16,8.63),(-9,9.28),(-2,9.69),(5,9.94),(12,9.91),(19,9.58),(25,8.96),(30,7.86),(34,6.29),(36,4.92),(37.4,3.32),(38.2,1.49),(38.39,.08)]
n=30
v=[];faces=[];ids=[]
for i,((x0,r0),(x1,r1)) in enumerate(zip(stations,stations[1:])):
    for j in range(n):
        off=len(v)
        for b in range(5):
            h=b/4
            for k in range(5):
                s=k/4
                r=r0+(r1-r0)*h+.051*sin(pi*h)*sin(pi*s)+.037*sin(pi*s)
                v.append(gas(x0+h*(x1-x0),r,(j+s)*tau/n))
        faces.extend((grid(5,5)[:,::-1]+off).tolist())
        ids.extend([1 if i==0 or i==17 else 2 if i==3 else 0]*16)
    rod('Hoop seam',[gas(x0,r0+.018,a) for a in np.linspace(0,tau,n*3,endpoint=False)],.041 if i not in (3,4,13,14) else .078,gilt if i in (3,4,13,14) else rib,ship,True)
hull=mesh('Varnished cotton envelope',v,faces,canvas,ship,smooth=True)
hull.data.materials.append(bronze)
hull.data.materials.append(garnet)
hull.data.polygons.foreach_set('material_index',np.array(ids,np.int32))
for j in range(n):
    rod('Doped fabric seam',[gas(x,r+.007,tau*j/n) for x,r in stations],.032,rib,ship)
for j in range(4):
    tail=obj('Tail stock',parent=ship)
    tail.rotation_euler.x=pi/2*j+.293
    pts=[(-42,-.097,.32),(-41,-.097,10.36),(-38.86,-.097,11.92),(-33.2,-.097,11.86),(-22,-.097,7.35),(-28,-.097,.53)]
    fin=mesh('Tail plane',pts,[(0,1,2,3,4,5)],coal,tail)
    fin.modifiers.new('Dope thickness','SOLIDIFY').thickness=.185
    rod('Edge tape',pts,.122,bronze,tail,True)
    for i in range(6):
        x=-41+i*2.41
        high=np.interp(x,[-41,-38.86,-33.2,-22],[10.36,11.92,11.86,7.35])
        rod('Fin spar',[(x,-.13,1),(x,-.13,high)],.066,rib,tail)
    rod('Control cable',[(-37,0,9.84),(-14,0,8.74)],.043,coal,tail)
for side in (-1,1):
    for x,r in stations[5:14]:
        for off in (-1,1):
            rod('Bridle',[(x,side*r*.63,-.77*r),(x*.63+off*2.,side*1.6,-12.33)],.043,coal,ship)
    for z in (-12.31,-13.94,-15.06):
        rod('Cabin trim',[(-16.54,side*1.849,z),(18.62,side*1.849,z)],.093,bronze,ship)
    for j in range(26):
        x=-15.48+j*1.305
        box('Observation window',(x,side*1.833,-13.19),(.839,.077,1.019),lit if j%7 not in [2,3] else rib,.046,ship)
    for x in (-10.38,9.76):
        for dx in (-2,2):
            rod('Screw brace',[(x+dx,side*1.41,-14.72),(x,side*6.65,-13.63),(x-dx,side*1.41,-12.53)],.149,coal,ship)
        nacelle=obj('Side engine',p=(x,side*6.74,-13.67),parent=ship)
        cylinder('Fairing',ZERO,.943,5.12,coal,nacelle,24,(0,pi/2,0),.437)
        cylinder('Coupling',(-2.67,0,0),.37,1.46,bronze,nacelle,24,(0,pi/2,0))
        screw=obj('Air screw',p=(-3.1,0,0),parent=nacelle)
        for k in range(4):
            blade=mesh('Ash blade',[(0,0,0),(.11,.39,1.44),(.02,.28,3.14),(-.083,0,3.54),(-.142,-.331,3.18),(-.175,-.33,1.02)],[(0,1,2,3,4,5)],coal,screw)
            blade.rotation_euler.x=k*pi/2
        for f in (-2,171):key(screw,'rotation_euler',(side*1.386*(f-1),0,0),f)
box('Gondola',(1.,0,-13.67),(35.51,3.64,2.979),coal,.527,ship)
box('Promenade deck',(1,0,-12.18),(36.76,4.29,.31),bronze,.135,ship)
for j in range(4):box('Skylight',(-11+7.36*j,0,-11.84),(4.85,2.93,.83),coal,.27,ship)
rod('Keel',[(-31,0,-5.22),(-16,0,-15.22),(18.3,0,-15.22),(28,0,-8.07)],.178,coal,ship)
for x,z in [(-41,0),(18.58,-13.96)]:
    cylinder('Signal',(x,0,z),.183,.373,pale,ship)
for j in range(4):
    cylinder('Exhaust',(-15.29+j*.627,-2.08,-12.48),.232,1.97,coal,ship)
plume(ship,(-15.31,-2.08,-11.584),10.,.397,.671)
light('Sun along the canvas',(-128,480,79),(1.,.617,.349),39291,(106,32),(-70,434,33))
light('Open sky on the envelope',(-21,377,58),(.542,.734,1.),29444,(123,51),(-73,429,33))

group('04 | Chimney pots and wet Welsh slates')
slate=textured('Wet fish-scale slate','roof_slates_03',3.97,(.426,.391,.343),.495,.041,.029,.148)
charcoal=metal('Old flashing','444649',.388,.48)
mortar=textured('Cinders and lime','white_plaster_rough_02',.734,(.24,.213,.198),.728,.022,.004)
brick=textured('Hearth','worn_brick_wall',2.733,(.493,.363,.278),.768,.01,.025,.08)
red=textured('Kiln flash','brick_wall_09',2.781,(.522,.411,.344),.641,.0,.014,.067)
shades=[plain('Window light','181721',.18,.62),glow('Scullery',(1.,.51,.196),1.67),glow('Kitchen',(1.,.632,.417),.462)]
coping=textured('Lime caps','old_sandstone_02',1.48,(.524,.454,.403),.741,0,.016,.1)
iron=metal('Tie wires','302927',.46,.719)
tile=plain('Glazed stone','242529',.46,.08,.18)
t=tile.node_tree
b=shader(tile)
a=node(t,'Attribute')
a.attribute_name='State'
p=coord(t)
h=photo(t,ph/'chipped_concrete'/'Displacement.jpg',vec(t,'SCALE',p,.82),False)
d=photo(t,ph/'chipped_concrete'/'Diffuse.jpg',vec(t,'SCALE',p,.82))
grit=noise(t,p,22,5,.687,.2)
shine=bias(t,noise(t,p,2.33,4),1.6,-.42,True)
connect(t,b.inputs['Base Color'],mix(t,.69,a.outputs['Color'],d,'MULTIPLY'))
connect(t,b.inputs['Roughness'],bias(t,add(t,shine,grit),.24,.164))
connect(t,b.inputs['Coat Roughness'],bias(t,shine,.233,.046))
connect(t,b.inputs['Normal'],node(t,'Bump',Height=add(t,h,mul(t,grit,.136)),Strength=.631,Distance=.012).outputs[0])
soot=plain('Coal soot','151417',.83)
fired=[]
for i,rgb in enumerate([(.46,.241,.139),(.253,.184,.14),(.49,.276,.174),(.224,.132,.089)]):
    m=textured('Fumed terracotta','white_plaster_rough_01',.57,rgb,.636,0,.0024,.136)
    t=m.node_tree
    b=shader(m)
    p=coord(t)
    z=node(t,'SeparateXYZ',Vector=p).outputs[2]
    patina=bias(t,add(t,mul(t,z,.74),noise(t,p,4,4,.67)),1.89,-1.632,True)
    d=b.inputs['Base Color'].links[0].from_socket
    connect(t,b.inputs['Base Color'],mix(t,patina,d,'211918'))
    fired.append(m)
def stack(parent,x,z,h,n,r=1,hot=False,style=0):
    ob=obj('Gable chimney',p=(x,0,z),parent=parent)
    ob.scale=(r,r,r)
    w=n*.381+.242
    laid=red if style%2 else brick
    box('Brick chimney',(0,0,(h-2)*.5),(w,.706,h+2),laid,.016,ob)
    for dz,off,hh,m in [(0,.178,.097,coping),(-.082,.137,.092,brick),(-.178,.088,.083,brick),(-.544,.039,.063,mortar),(-.627,.084,.097,brick)]:
        if style%3==1 and dz<-.1:continue
        if style%3==2 and dz<-.2:continue
        box('Corbel',(0,0,h+dz),(w+off,.706+off,hh),laid if m==brick else m,.012,ob)
    if style%3==2:
        for xx in np.arange(-w*.5+.073,w*.5,.233):
            box('Soldier brick',(xx,-.365,h-.224),(.118,.17,.283),laid,.012,ob)
    if style%2:
        for k in [-.43,-1.026]:
            box('Stack iron',(0,0,h+k),(w+.046,.741,.061),iron,.008,ob)
            for s in (-1,1):
                cylinder('Stud',(s*(w*.5-.062),-.38,h+k),.022,.033,iron,ob,8,(pi/2,0,0))
    for j in range(n):
        u=(j-(n-1)*.5)*.385
        ht=U(.77,1.32)*[1,.643,1.16,.962][style%4]
        profile=[(.185,0),(.181,.097),(.166,.114),(.161,.172),(.127,.194),(.142,.214),(.126,.264),(.12,.62),(.141,.652),(.137,.708),(.151,.721),(.153,.781),(.147,.803),(.113,.803),(.109,.778),(.107,.577),(.096,.075),(0,.072)]
        if style%3==1:profile=[(.182,0),(.15,.072),(.143,.32),(.16,.611),(.17,.769),(.161,.811),(.128,.817),(.11,.37),(.106,0),(0,0)]
        if style%3==2:profile=[(.178,0),(.151,.04),(.139,.21),(.107,.271),(.086,.833),(.113,.863),(.118,.926),(.066,.935),(.06,.57),(.07,0),(0,0)]
        pot=revolve('Open clay pot',(u,U(-.036,.036),h+.047),profile,rng.choice(fired),ob,48)
        pot.scale.z=ht
        pot.rotation_euler.y=U(-.029,.029)
        pot.data.materials.append(soot)
        for face in list(pot.data.polygons)[48*(len(profile)-4):]:face.material_index=1
        if (j+style)%4==1:
            tip=h+ht*profile[-5][1]+.046
            for a in (0,2.094,4.188):
                cylinder('Cowl stay',(u+.117*cos(a),.117*sin(a),tip+.086),.012,.21,iron,ob,12)
            revolve('Rain cap',(u,0,tip+.178),[(.194,0),(.193,.042),(.071,.141),(0,.153)],charcoal,ob,24)
        if j==0 and hot:
            flue=obj('Warm air',p=(u,0,h+.77*ht),parent=ob)
            flue.rotation_euler.z=pi+.114-parent.rotation_euler.z
            plume(flue,ZERO,2.113,.368,3.462,style%2==0)
    return ob
def roof(x,y,z,w,angle,close=False):
    ob=obj('Party wall',p=(x,y,z))
    ob.rotation_euler.z=angle
    # One slope laid course by course where the lens travels over it.
    for sign in (-1,1):
        k=sign*.654
        slope=obj('Purlin',parent=ob)
        slope.rotation_euler.x=-k
        box('Slate batten',(0,sign*2.423,-.103),(w,4.85,.148),slate,.023,slope)
        if close:
            v=[];f=[];tone=[]
            for row in reversed(range(22)):
                for col in range(round(w/.285)):
                    yy=sign*(row*.223+.002+U(-.005,.005))
                    xx=col*.285-w*.5-.141*(row%2)
                    dz=-.009+U(-.004,.004)
                    span=U(.279,.284)
                    off=len(v)
                    color=np.array(rng.choice([(.042,.054,.069),(.047,.053,.059),(.036,.05,.061),(.073,.081,.092),(.056,.055,.046)]))*U(.76,1.31)
                    for a in (0,-.011):
                        for dx,dy in [(0,0),(span,0),(span,.224),(span-.017,.249),(.023,.249),(0,.237)]:
                            v.append((xx+dx,yy+sign*dy,dz+a+dy*.069+U(-.002,.002)))
                    f.append(tuple(range(off,off+6)))
                    tone.append(color)
                    for l in range(6):
                        u=off+l
                        q=off+(l+1)%6
                        f.append((u,u+6,q+6,q))
                        tone.append(color*.594)
            tiles=mesh('Hand cut slate',v,f,tile,slope)
            tiles.data.attributes.new('State','FLOAT_VECTOR','FACE').data.foreach_set('vector',np.array(tone,dtype='f').ravel())
            bevel(tiles,.0022,2)
        rod('Cast gutter',[(-w/2,sign*4.871,-.139),(w/2,sign*4.871,-.139)],.093,iron,slope)
    for j in range(round(w/.486)+1):
        p=-w/2+.484*j
        cylinder('Half round ridge',(p,0,.006),.118,.486,slate,ob,32,(0,pi/2,0),.013)
        cylinder('Collar',(p-.215,0,.006),.129,.045,charcoal,ob,32,(0,pi/2,0),.006)
    if not close:
        for s in (-1,1):
            d=s*(w*.5-.122)
            gable=mesh('Gable face',[(d,-3.81,-3.02),(d,3.81,-3.02),(d,0,-.06)],[(0,1,2)],red if s<0 else brick,ob)
            gable.modifiers.new('Thickness','SOLIDIFY').thickness=.078
        for j in range(int(w/3.82)):
            xx=-w*.5+2.071+3.806*j
            skylight=obj('Garret skylight',parent=ob,p=(xx,-1.56,-1.092))
            skylight.rotation_euler.x=.654
            box('Flashing',ZERO,(1.494,1.808,.133),charcoal,.012,skylight)
            box('Glass',(0,0,.077),(1.31,1.646,.027),rng.choice([shades[0]]*5+shades[1:]),.009,skylight)
            for u in (-.666,-.223,.223,.666):box('Glazing bar',(u,0,.106),(.042,1.709,.072),iron,.009,skylight)
            for u in (-.814,0,.814):box('Light bar',(0,u,.093),(1.34,.05,.059),iron,.009,skylight)
    return ob

ridge=roof(-1.43,3.99,1.359,13.44,.267,True)
first=stack(ridge,-3.62,0,1.321,4,style=3)
stack(ridge,5.364,0,1.07,2)
for sign in (-1,1):
    box('Step flashing',(0,sign*.456,-.231),(2.119,.426,.068),charcoal,.013,first,(-sign*.641,0,0))
    box('Upstand',(0,sign*.361,-.052),(1.904,.039,.419),charcoal,.013,first)
for x in (-.822,.772):
    cylinder('Lead tie',(x,-.396,.073),.031,.048,iron,first,8,(pi/2,0,0))

for x,y,z,w,angle,places in [
        (-3.67,16.53,.273,19.18,-.243,[(-5.13,1.702,3,False),(6.06,1.102,2,False)]),
        (5.23,27.93,-.544,23.53,.326,[(5.04,2.566,4,True),(-6.61,1.012,3,False)]),
        (-18.8,34.26,.72,20.13,-.09,[(1.317,1.86,3,False),(8.041,1.801,4,True)]),
        (14.16,50.8,-3.26,24.66,-.216,[(1.38,2.04,3,False),(8.96,1.03,3,False)]),
        (-19.32,55.6,-3.341,30.79,-.07,[(-10.53,2.04,3,False),(-4.76,2.74,3,False),(11.45,1.66,5,True)])]:
    r=roof(x,y,z,w,angle)
    for xx,h,n,hot in places:stack(r,xx,0,h,n,U(.91,1.112),hot,rng.randint(0,5))
    box('Attic',(0,0,-6.62),(w-.27,7.529,7.731),brick,.013,r)

group('05 | Cross-river traffic')
bankmat=transport()
bankmat[4]=glow('Berth lights',(1.,.522,.228),.497)
for m in set(bankmat.values()):
    if shader(m):aerial(m)
def mooring(px,py,depth):
    v=Vector(((px-971)*span/1942,horizon,(.414*809-py)*span/1942))
    return Vector((0,0,4))+v*(depth/horizon)
for i,(px,py,depth,length,heading,rate) in enumerate([(1158,537,691,.812,-.699,5.16),(921,503,847,.667,2.642,4.67),(1442,579,549,.585,2.442,3.04)]):
    boat=obj('Mail paddle steamer' if i==0 else 'Coal lighter')
    boat.rotation_euler.z=heading
    boat.scale=(length,)*3
    base=mooring(px,py,depth)
    for f in (-3,173):
        age=(f-85)/24
        key(boat,'location',base+rate*age*Vector((cos(heading),sin(heading),0)),f)
    if i==0:
        hull=cast('packet',bankmat,boat)
        # The plate has no solid river bed. Cut away the underwater shell at its draft.
        bm=bmesh.new()
        bm.from_mesh(hull.data)
        bmesh.ops.bisect_plane(bm,geom=[*bm.verts,*bm.edges,*bm.faces],plane_co=(0,0,.135),plane_no=(0,0,1),clear_inner=True)
        bm.to_mesh(hull.data)
        bm.free()
        for side in (-1,1):
            wheel=cast('paddle',bankmat,boat)
            wheel.location=(-2.1,3.986*side,1.38)
            for f in (-3,173):key(wheel,'rotation_euler',(0,rate/(length*1.88)*(f-1)/24,0),f)
        for x in (-.182,-5.427):
            stackpipe=cast('funnel',bankmat,boat)
            stackpipe.location=(x,0,4.12)
            stackpipe.rotation_euler.y=-.125
        for x,z in [(-13.36,4.19),(12.70,2.18)]:
            mast=cast('mast',bankmat,boat)
            mast.location=(x,0,z)
            cylinder('Forelight',(x,0,z+7.96),.181,.37,lit,boat)
        plume(boat,(-5.4,0,10.138),4.71,.987,1.72)
    else:
        box('Tarred punt',(0,0,.37),(27.,6.19,1.54),rib,1.13,boat)
        box('Stern house',(-8.16,0,2.23),(5.19,4.37,2.422),coal,.27,boat)
        rod('Main yard',[(-3.19,0,1.1),(-3.43,0,13.6)],.109,coal,boat)
        rod('Stay',[(-12.38,0,1.1),(-3.43,0,13.6),(12.88,0,1.112)],.036,coal,boat)
        for k in range(4):
            box('Coal scuttle',(-3.87+4.16*k,0,1.36),(3.86,5.38,1.36),rib,.546,boat)
        cylinder('Lantern',(-8,0,3.64),.214,.446,lit,boat)
    wake=glow('Bow wash',(.721,.774,.863),.458)
    for j in range(193):
        q=U(0,1)
        width=(1.086-q*.932)*U(.23,1.06)
        x=11.23-54*q
        y=(3.21+9*q+rng.gauss(0,.28+q*3.62))*(-1 if j%2 else 1)
        box('Breaking crest',(x,y,.08),(3.987*width,width,.294*width),wake,parent=boat)
    water,t,out=material('Rippling reflection')
    x,y,z=node(t,'SeparateXYZ',Vector=coord(t)).outputs
    drift=animated(t,0,rate*167/24/length)
    ripple=noise(t,xyz(t,add(t,x,drift),mul(t,y,2.7),0.),.512,3,.625,.28)
    normal=node(t,'Bump',Height=ripple,Distance=.109,Strength=.759).outputs[0]
    glossy=node(t,'BsdfAnisotropic',Color=(.731,.79,.871),Roughness=.094,Normal=normal)
    xx=mul(t,x,.036)
    yy=mul(t,y,.057)
    alpha=bias(t,add(t,mul(t,xx,xx),mul(t,yy,yy)),-.885,.814,True)
    refl=node(t,'MixShader')
    connect(t,refl.inputs[0],alpha)
    connect(t,refl.inputs[1],node(t,'BsdfTransparent').outputs[0])
    connect(t,refl.inputs[2],glossy.outputs[0])
    connect(t,out.inputs[0],refl.outputs[0])
    mesh('Reflected hull',[(-30,-19,.139),(30,-19,.139),(30,19,.139),(-30,19,.139)],[(0,1,2,3)],water,boat)

group('06 | Distant mills in the easterly')
for i,(x,z) in enumerate([(626,319),(945,314),(1178,308),(1589,302)]):
    chimney=obj('Distant stack',p=mooring(x,z,1012))
    chimney.rotation_euler.z=pi+.23
    plume(chimney,ZERO,4.62+.431*i,1.172+i*.084,.152+i*.018)

from rook import build_rook,beat
group('07 | Flight from the wharves')
for j in range(19):
    bird,arms=build_rook(j,U(.738,1.08))
    tx,ty,tz=U(-17,8),U(79,138),U(-2.31,2.1)
    speed=U(10.91,14.4)
    drift=U(-2.2,1.08)
    bank=U(0,tau)
    omega=U(2.91,3.46)*tau
    phase=U(0,tau)
    for f in shutter_frames():
        t=(f-100)/24
        b=bank+t*1.424
        a=phase+omega*t
        flap=min(1.,max(.0,.55+.68*sin(2.631*t+phase)))
        loc=(tx+speed*t,ty+drift*t+1.566*sin(b),tz+1.484*t+.82*sin(b*.77)+.041*cos(a)*flap)
        key(bird,'location',loc,f)
        key(bird,'rotation_euler',(.41*sin(b),-.102+.061*flap*cos(a),atan2(drift+2.23*cos(b),speed)),f)
        beat(arms,f,a,flap)
for lamp in D.objects:
    if lamp.type=='LIGHT' and lamp.data.type=='AREA':lamp.visible_glossy=False
