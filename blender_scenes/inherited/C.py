"""No. 15, breakfast seen just after the door opens. Tabletop is the local zero."""
from minsk import *
from steam import haze
from weather import rain,beads
S.frame_end=96
end=S.frame_end
C.transparent_max_bounces=14
C.max_bounces=8
C.volume_max_steps=74
C.volume_step_rate=2.
R.motion_blur_shutter=.442
rng=random.Random(48)
U=rng.uniform

watch_pos=(.043,-.006,.01489)
cup=(.162,-.168,.0067)
cam=camera(52,5.63)
for f in shutter_frames():
    u=(f-1)/(end-1)
    a=u-.107*sin(tau*u)
    p=Vector((.044+.157*a,.247+.369*a,.193+.027*sin(pi*u)+.002*a))
    target=Vector((.002+.09*a,-.017-.112*a,.016+.047*a))
    rack=np.clip((u-.211)/.574,0,1)
    rack=rack*rack*(3-2*rack)
    line=(target-p).normalized()
    near=line.dot(Vector(watch_pos)-p)+.0081
    far=line.dot(Vector((cup[0],cup[1]+.019,.068))-p)
    lens(cam,f,p,target,1/((1-rack)/near+rack/far))
    key(cam.data.dof,'aperture_fstop',6.52-3.68*rack,f)
environment('venice_dawn_1',.133,2.78)
# Kept just outside the sash to produce a single motivated window key.
light('Blue rain',(.35,-1.99,.91),(.421,.658,1),45,(1.38,1.49),(-.143,.027,.032))
light('Glaze',(.868,-.722,.656),(.47,.686,1),16.1,(.385,1.28),(.06,-.061,.057))
light('Skylight',(-.83,.32,.926),(.66,.78,1),2.37,(1.044,1.62),(-.061,.135,.29)).visible_glossy=False
light('Hallway',(-1.53,.253,.263),(1,.409,.164),3.86,(.713,1.55),(-.21,0,.06))
light('Brass bounce',(.232,.613,.074),(1,.514,.241),.49,(.81,.133),(.049,.061,.026)).visible_glossy=False
group('02 | The bay')
house=obj('The room',p=(1.1,-.41,-1.365))
m=house_mats()
def visible(k,p,a,c,idx):
    if p[1]>.44 or p[2]>4. or p[0]>1.:return None
    return idx
cast('minsk',m,house,visible)
box('Bay glass',(-1.43,-.902,1.66),(2.27,.004,.872),m[38],parent=house)
for x in [-2.52,-1.43,-.34]:
    box('Lower sash',(x,-.948,1.68),(.038,.062,.91),m[34],.004,house)
box('Sash',(-1.43,-.951,1.689),(2.27,.05,.024),m[34],.004,house)
street_plate(-22,4.1).parent=house
rain(436,((-2,-4.,-1.),(2,-1.37,2.1)),(-1.,-3.,1.168),710)
glass_rain=[]
for j in range(820):
    r=U(.00074,.0031)
    glass_rain.append(((U(-1.12,.758),-1.314,U(-.09,.694)),(r,.73*r,r*U(1.,3.73))))
beads('Water on glass',glass_rain)

group('03 | Mahogany & morocco')
oak=textured('Polished mahogany','wood_table_worn',1.323,(.746,.46,.341),.283,.04,.00089,.27)
box('Desk',(-.383,-.019,-.043),(2.089,1.115,.086),oak,.014)
morocco=textured('Morocco','brown_leather',.396,(.053,.163,.148),.362,0,.00053,.11)
gold=metal('Copper alloy','bb923e',.292,.92)
ink=plain('Lamp black','191311',.63)
mat=obj('Blotter',p=(-.26,0,0))
mat.rotation_euler.z=-.05
box('Leather',(.0,.0,.003),(1.238,.743,.006),morocco,.0027,mat)
for d in [.012,.016,.031]:
    for s in (-1,1):
        box('Gilded ruling',((.619-d)*s,0,.00612),(.00083,.743-2*d,.00012),gold,parent=mat)
        box('Gilded ruling',(0,(.3715-d)*s,.00612),(1.238-2*d,.00081,.00012),gold,parent=mat)
group('04 | Morning edition')
paper=plain('Groundwood pulp','d4c19d',.789)
t=paper.node_tree
b=shader(paper)
p=coord(t)
damp=noise(t,p,9.,6,.723,.374)
grain=noise(t,vec(t,'MULTIPLY',p,(1,2.9,1)),812,4,.71)
fibres=add(t,grain,damp)
color=mix(t,bias(t,fibres,.79,-.26,True),'795b39','e2d7bd')
connect(t,b.inputs['Base Color'],color)
connect(t,b.inputs['Normal'],node(t,'Bump',Height=fibres,Distance=.000343,Strength=.673).outputs[0])
front=paper.copy()
front.name='Morning edition · letterpress'
t=front.node_tree
b=shader(front)
p=coord(t)
stock=b.inputs['Base Color'].links[0].from_socket
mask=photo(t,assets/'Post.png',None,False)
mask=bias(t,mask,.99,.008,True)
smudge=add(t,noise(t,p,514.,3),noise(t,p,31.5,4))
c=mix(t,bias(t,smudge,.82,-.473,True),'0d0b08','493825')
emboss=mul(t,mask,bias(t,noise(t,p,348.,4,.72),.197,.887,True))
connect(t,b.inputs['Base Color'],mix(t,emboss,c,stock))
connect(t,b.inputs['Normal'],node(t,'Bump',Normal=b.inputs['Normal'].links[0].from_socket,Height=mask,Distance=.000082,Strength=.38).outputs[0])
connect(t,b.inputs['Roughness'],bias(t,mask,.168,.58))
page=obj('The Backlund Post',p=(-.075,.082,.00615))
page.rotation_euler.z=pi+.073
nx,ny=88,116
u,v=np.meshgrid(np.linspace(0,1,nx),np.linspace(0,1,ny))
px,py=(u-.5)*.334,(v-.5)*.424
for j in range(9):
    h=.000195*(j+1)+.00082*(np.abs(px/.166))**1.56
    h+=.0012*np.exp(-np.abs(px)*183)+.00132*np.exp(-np.abs(py)*121)
    h+=.00026*np.sin(88*px+13*py)+.00013*np.cos(183*py+15*px)
    h+=.0049*u**12*(.001+(1-v)**8)+.00246*v**19*np.sin(14*u+1.)**2
    h+=.0021*(1-u)**17*(v**13)*j/8
    o=mesh('Folded newsprint',np.stack([px,py,h],axis=2).reshape(-1,3),grid(nx,ny),front if j==8 else paper,page,smooth=True)
    if j<8:
        o.rotation_euler.z=U(-.018,.018)
        o.location=(U(-.002,.002),U(-.002,.002),0.)
    else:
        sheet=o
        uv=o.data.uv_layers.new()
        uv.data.foreach_set('uv',np.stack([u,v],axis=2).reshape(-1,2)[grid(nx,ny)].astype('f').ravel())
        o.shape_key_add(name='Still')
        drift=o.shape_key_add(name='Corner in draught')
        lift=.0067*u**10*v**11+.0018*v**18*np.cos(9*u+.6)**2
        drift.data.foreach_set('co',np.stack([px,py-lift*.21,h+lift],axis=2).astype('f').ravel())
        for f in range(1,end+1,2):
            key(drift,'value',.12+.866*exp(-((f-55)/17)**2)*(.64+.35*sin(.37*f)),f)

group('05 | Pocket watch')
watch=obj('Fob watch',p=watch_pos)
watch.rotation_euler=(-.5*pi,0,pi-.542)
for o in library('vintage_pocket_watch'):
    o.parent=watch
    if 'hour_hand' in o.name:o.rotation_euler.y=radians(215.5)
    if 'minute_hand' in o.name:o.rotation_euler.y=radians(49)
    if 'second_hand' in o.name:
        for f in range(1,end+1):
            beats=math.floor((f-1+.34)/4.8)
            key(o,'rotation_euler',(0,beats*tau/300.,0),f)
D.materials['vintage_pocket_watch_glass'].cycles.emission_sampling='NONE'
bpy.context.view_layer.update()
start=watch.matrix_world@Vector((0,.0,.0486))
local=sheet.matrix_world.inverted()
# Curve length sets the pitch so alternating links always meet.
u=np.linspace(0,1,2201)
path=np.stack([start.x+.101*u+.068*np.sin(pi*u)*np.sin(pi*u+.344),start.y+.26*u-.082*np.sin(pi*u),.0063+.00863*np.exp(-u*38)],axis=1)
dist=np.cumsum(np.r_[0,np.linalg.norm(np.diff(path,axis=0),axis=1)])
links=path[np.searchsorted(dist,np.arange(0,dist[-1],.00492))]
for i,(p,q) in enumerate(zip(links,links[1:])):
    a=atan2(q[1]-p[1],q[0]-p[0])
    e=(p+q)*.5
    axis=Vector((cos(a),sin(a),0))
    tilt=(-1)**i*.777+sin(i*.31)*.353
    side=Vector((-sin(a)*cos(tilt),cos(a)*cos(tilt),sin(tilt)))
    ring=[axis*(.00327*cos(t))+side*(.00187*sin(t)) for t in np.linspace(0,tau,20,endpoint=False)]
    for v in ring:
        projected=local@Vector((e[0]+v.x,e[1]+v.y,.2))
        if -.16782<projected.x<-.167:projected.x=-.16698
        hit,q,_,_=sheet.ray_cast(projected,(0,0,-1))
        h=(sheet.matrix_world@q).z if hit else .006
        e[2]=max(e[2],h+.000486-v.z)
    rod('Chain link',[Vector(e)+v for v in ring],.00049,gold,cyclic=True)

group('06 | A cup of black tea')
china=library('tea_set_01',lambda n:n.endswith(('cup_small_01','saucer_circular_03','plate_large_circular_03','teapot_01','teapot_01_lid')))
for o in china:
    if 'teapot' in o.name:
        o.location=(.309,-.341,.00623+o.location.z)
        o.rotation_euler.z=-1.28
    elif 'plate' in o.name:
        o.location=(.255,.041,.00683)
        o.scale=(1.126,1.126,1)
    else:
        o.location=cup
        o.rotation_euler.z=1.257
liquid=plain('Black tea','451907',.083,.085,.31)
b=shader(liquid)
b.inputs['IOR'].default_value=1.336
t=liquid.node_tree
p=coord(t)
x,y,z=node(t,'SeparateXYZ',Vector=p).outputs
r=mathnode(t,'SQRT',add(t,mul(t,x,x),mul(t,y,y)))
rim=mathnode(t,'POWER',bias(t,r,23.,-.036,True),15.)
connect(t,b.inputs['Base Color'],mix(t,rim,'261005','ab3e09'))
connect(t,b.inputs['Normal'],node(t,'Bump',Height=noise(t,vec(t,'ADD',p,xyz(t,animated(t,0,.026),0,animated(t,.0,-.014))),136,2),Distance=.000047,Strength=.32).outputs[0])
revolve('Meniscus',cup,[(.04642,.06),(.04575,.0583),(.04481,.05804),(.043,.058),(.04,.058),(0,.058)],liquid,n=136)
group('07 | Lamp and window light')
lamp=obj('Kerosene lamp',p=(-.18,-.44,0))
lamp.scale=(.849,)*3
for o in library('vintage_oil_lamp'):o.parent=lamp
flame=light('Living flame',(-.18,-.438,.423),(1,.386,.113),3.45,.038)
for f in range(1,end+1,2):
    t=f/24
    key(flame.data,'energy',3.45*(1+.044*sin(7.3*t)+.029*sin(21*t)+.019*sin(27.8*t+1.13)),f)
light('Backscatter',(-.179,-.39,.327),(1,.448,.123),2.73,(.172,.217),(.08,-.067,.042))


group('08 | Tea vapour')
ref=obj('Convection',p=(cup[0],cup[1],cup[2]+.058))
vapour,t,out=material('A breath of steam')
p=coord(t,ref)
x,y,z=node(t,'SeparateXYZ',Vector=p).outputs
time=animated(t,0,(end-1)/24)
# Warm air rises and curls, thinning as it cools.
height=bias(t,z,6.,0.,True)
flow=vec(t,'ADD',p,xyz(t,mul(t,time,-.019),mul(t,time,.013),mul(t,time,-.107)))
n=node(t,'TexNoise',Vector=flow,Scale=11.4,Detail=4,Roughness=.574,Distortion=.714).outputs[1]
offset=vec(t,'SCALE',vec(t,'SUBTRACT',n,(.5,.5,.5)),bias(t,height,.138,.063))
bent=vec(t,'ADD',flow,offset)
s=noise(t,vec(t,'MULTIPLY',bent,(1.32,2.1,.416)),46.,3,.548,.083)
twist=mul(t,mathnode(t,'SINE',add(t,mul(t,z,64),mul(t,time,-4.1))),mul(t,z,.137))
centre=vec(t,'ADD',xyz(t,add(t,x,add(t,twist,mul(t,z,.27))),y,0),vec(t,'MULTIPLY',offset,(.72,1,0)))
d=node(t,'VectorMath')
d.operation='LENGTH'
connect(t,d.inputs[0],centre)
rad=bias(t,d.outputs[1],-25.,1.,True)
shape=mathnode(t,'POWER',bias(t,s,4.59,-1.72,True),3.92)
opacity=mul(t,shape,mul(t,rad,bias(t,height,-1.28,1.22,True)))
haze(t,out,mul(t,opacity,5.83),(.97,.984,1),.39)
vapour.cycles.volume_step_rate=.89
box('Warm tea',(-.025,0,.0905),(.213,.157,.181),vapour,parent=ref)
light('Steam kicker',(.169,-.704,.265),(.743,.88,1),6.8,(.178,.478),(.122,-.154,.11)).visible_glossy=False
group('09 | The writing things')
green_glass=plain('Bottle green glass','9cb2a0',.127)
b=shader(green_glass)
b.inputs['Transmission Weight'].default_value=.996
b.inputs['IOR'].default_value=1.461
bottle=obj('Inkwell',p=(-.148,-.227,.0062))
bottle.rotation_euler.z=-.17
box('Cut lead glass',(.0,.0,.029),(.068,.071,.055),green_glass,.0084,bottle)
black=plain('Iron gall ink','0c0e12',.138,.18,.14)
box('Ink level',(.0,.0,.027),(.06,.062,.038),black,.0081,bottle)
revolve('Shoulder',(0,0,.052),[(.034,0),(.031,.005),(.024,.009),(.019,.013),(.02,.021),(.024,.022),(.025,.027),(.017,.029),(.015,.022)],green_glass,bottle)
bronze=metal('Cap','9b6c2c',.36,.847)
revolve('Collar',(0,0,.065),[(.021,0),(.026,.002),(.025,.005),(.022,.007),(.025,.011),(.024,.018),(.019,.021),(.017,.019),(.016,.011)],bronze,bottle,72)
cylinder('Ink',(0,0,.072),.016,.008,black,bottle)
pen=obj('Dip pen',p=(0,0,.053),parent=bottle)
pen.rotation_euler=(-.112,-.392,0)
revolve('Turned ebony',(0,0,0),[(.003,0),(.005,.029),(.0062,.043),(.0041,.115),(.002,.192),(.0001,.196)],black,pen)
for z in [.037,.041,.053,.057,.137]:
    cylinder('Brass band',(0,0,z),.00635 if z<.1 else .00442,.0011,gold,pen)


group('10 | Buttered toast & silver')
silver=plain('Sheffield plate','b4b0a3',.23,.946,.048)
spoon=obj('Teaspoon',p=(cup[0]-.012,cup[1]+.05,cup[2]+.010092))
spoon.rotation_euler=(0,.0266,3.127)
n=32
r,angle=np.meshgrid(np.linspace(.017,1.,12),np.linspace(0,tau,n+1))
x=.022*r*np.cos(angle)
y=.014*r*np.sin(angle)*(1+x*11)
z=.0056*r**1.9+.047*x
bowl=mesh('Bowl',np.stack([x,y,z],axis=2).reshape(-1,3),grid(12,n+1),silver,spoon,smooth=True)
bowl.modifiers.new('Edge','SOLIDIFY').thickness=.00061
profile=[(.014,.009,.005),(.022,.008,.0066),(.032,.004,.0098),(.061,.0038,.0142),(.078,.0044,.0099),(.098,.0065,.00001),(.108,.0054,-.0028),(.112,.0021,-.00354)]
u=np.array([-1.,-.81,.0,.81,1.])
v=[]
for x,w,h in profile:
    for q in u:v.append((x,w*q,h-.00097*q*q))
handle=mesh('Handle',v,grid(5,len(profile)),silver,spoon,smooth=True)
sub=handle.modifiers.new('Polish','SUBSURF')
sub.render_levels=2
handle.modifiers.new('Thickness','SOLIDIFY').thickness=.0012
# Off-centre, uneven slices with a crumb interior and a thinner toasted skin.
platepos=(.255,.041,.01731)
toast=obj('Toast',p=platepos)
toast.rotation_euler.z=.33
toast.scale=(.93,.93,1)
baked=plain('Dry crumb','c59457',.746)
t=baked.node_tree
b=shader(baked)
p=coord(t)
d=noise(t,p,67,6,.615,.32)
holes=node(t,'TexVoronoi',Vector=p,Scale=662.,Randomness=.96).outputs['Distance']
pore=bias(t,holes,4.9,-.421,True)
c=mix(t,bias(t,d,3.6,-1.14,True),'66351d','e5ba76')
connect(t,b.inputs['Base Color'],mix(t,pore,'6b3517',c))
crisp=add(t,pore,noise(t,p,586,4,.61))
connect(t,b.inputs['Normal'],node(t,'Bump',Height=crisp,Distance=.0013,Strength=.864).outputs[0])
crust=plain('Crust','87401c',.61)
t=crust.node_tree
b=shader(crust)
p=coord(t)
s=noise(t,vec(t,'MULTIPLY',p,(.61,.61,1.91)),126.,6,.67,.57)
connect(t,b.inputs['Base Color'],mix(t,bias(t,s,3.75,-1.21,True),'44200e','bd732b'))
connect(t,b.inputs['Normal'],node(t,'Bump',Height=s,Distance=.00171,Strength=.84).outputs[0])
butter=plain('Butter','e6bd61',.33,0,.12)
for j in range(2):
    rings=[(.89,.0001),(.963,.0001),(.995,.0013),(1.,.0134),(.995,.0151),(.977,.0162),(.91,.0166),(.77,.01674),(.624,.01686),(.42,.017),(.213,.017),(0.,.0172)]
    a=np.linspace(0,tau,129)
    s=1+.022*np.sin(9*a+j)+.009*np.sin(22*a+j*3.)-.066*np.exp(-((np.sin(a)-.54)/.18)**2)
    x=.061*np.sign(np.cos(a))*np.abs(np.cos(a))**.434*s
    y=.057*np.sign(np.sin(a))*np.abs(np.sin(a))**.54*s+.005*np.maximum(np.sin(a),0)**3
    pts=np.concatenate([np.stack([x*r,y*r,h+.00052*np.sin(4*a+j)*r+.00043*np.sin(33*a+1.43*r)*r],axis=1) for r,h in rings])
    o=mesh('Slice',pts,grid(len(a),len(rings)),crust,toast,(.003*j,.004*j,.0185*j),True)
    o.rotation_euler.z=-.29*j
    o.data.materials.append(baked)
    for poly in o.data.polygons:
        if poly.index>=5*128:poly.material_index=1
box('Salted butter',(.004,.003,.0172),(.108,.103,.0038),butter,.0014,toast)
box('Butter curl',(-.011,.016,.0375),(.031,.019,.0054),butter,.0017,toast,(0,0,-.402))
for j in range(49):
    a=U(0,tau)
    r=U(.074,.095) if j<29 else U(.107,.125)
    s=U(.00039,.0022)
    p=(platepos[0]+r*cos(a),platepos[1]+r*sin(a),(.0146+(r-.074)*.371 if r<.10 else .0067)+s*.38)
    if p[0]<.346:box('Crumb',p,(s*1.6,s*.84,s),crust if j%3 else baked,s*.194,rot=(U(-.4,.4),.38,a))


group('11 | Correspondence')
mail=obj('Letter',p=(.007,-.226,.0062))
mail.rotation_euler.z=-.17
vellum=plain('Foolscap','b0966a',.77)
t=vellum.node_tree
p=coord(t)
b=shader(vellum)
connect(t,b.inputs['Base Color'],mix(t,noise(t,p,24,6,.7),'79654d','e5cb9a'))
connect(t,b.inputs['Normal'],node(t,'Bump',Height=noise(t,p,687,3),Distance=.00028,Strength=.46).outputs[0])
for j in range(3):
    box('Letter',(j*.003,.004*j,.001+j*.00178),(.158,.093,.00173),vellum,.00053,mail,(0,0,.096*j-.187))
mesh('Flap',[(-.073,-.038,.00562),(.085,-.038,.00552),(.008,.016,.0062)],[(0,1,2)],paper,mail)
wax=plain('Burgundy wax','63141d',.31,.094,.162)
seal=revolve('Seal',(.007,.008,.0058),[(.005,0),(.014,.00042),(.0153,.001),(.0158,.0032),(.0142,.0049),(.0119,.00422),(.0107,.00313),(0,.0031)],wax,mail,n=76)
for q in seal.data.vertices:
    a=atan2(q.co.y,q.co.x)
    q.co.xy*=1+.077*sin(3*a)+.053*cos(5*a)+.033*sin(13*a)
    q.co.z+=.00028*sin(4*a)
lettering('Monogram','B',(.007,.008,.0092),.0172,wax,mail,font='GARA.TTF',rot=(0,0,pi+.16),depth=.00038)

