"""Last sheets of the morning edition. Actual rolling contact and sheet travel in metres."""
from stage import *
from minsk import metal
S.frame_end=120
R.motion_blur_shutter=.462
C.adaptive_threshold=.014
C.max_bounces=5
C.diffuse_bounces=2
rng=random.Random(346)
U=rng.uniform
cam=camera(49,7.31)
def ease(x):
    x=max(0,min(1,x))
    return x*x*(3-2*x)
def transport(f):
    # Integrate the smooth clutch release instead of changing the page UVs.
    t=(f-1)/24
    h=min(max((t-1.731)/2.52,0.),1.)
    return .499*t-.478*(2.52*(h**3-h**4/2)+max(t-4.251,0))
end=transport(S.frame_end)
for f in shutter_frames():
    u=(f-1)/(S.frame_end-1)
    s=ease((u+.042)/.937)
    k=ease((u-.144)/.719)
    eye=Vector((.662-.423*s-.137*u,-.324-.177*s-.067*u,.116+.252*k+.089*u))
    target=Vector((.312-.255*s-.077*u,-.027-.15*k-.069*u,.052+.057*sin(pi*u)-.053*k))
    focus=(eye-target).length-.013*(1-k)+(-.012*sin(pi*u)+.041*exp(-((u-.561)/.122)**2))
    lens(cam,f,eye,target,focus)
environment('venice_dawn_1',.065,2.71)
light('Mill window',(-1.59,1.56,2.043),(.391,.628,1),64,(1.31,1.87),(0,0,0))
light('Long light on the platen',(-.47,.28,.82),(.376,.641,1.),4.63,(1.49,.119),(0,-.13,0))
light('Brass reading lamp',(.487,-.166,.412),(1.,.526,.259),6.73,(.27,.127),(0,-.112,.06))
light('Amber edge',(.085,.319,.233),(1,.421,.166),5.45,(.121,.109),(.309,0,.019))
light('Ceiling bounce',(-.492,-.486,.455),(.561,.742,1),1.31,(.424,.34),(.069,-.212,0))
light('Door glass',(.721,-.149,.294),(.527,.741,1.),2.09,(.089,.534),(.372,0,.096))
light('Transom at the back',(.644,-.542,.037),(.69,.832,1.),.826,(.194,.451),(.31,.002,.05))
group('02 | Foundry iron and cut steel')
iron=metal('Ferrous casting','302926',.356,.781)
brass=metal('Warm brass','bb8643',.347,.91)
wine=metal('Crimson lake','631d13',.32,.436)
coal=plain('Ink rollers','191818',.279,.115,.41)
gold=plain('Leaf sizing','b68d52',.362,.831,.171)
rubber=plain('Leather belt','301c13',.583,.029)
green=metal('Coach varnish','19302c',.312,.284)
oak=textured('American oak','wood_table_worn',1.113,(.447,.326,.267),.36,.04,.0029,.22)
steel=plain('Turned steel','979088',.241,.956,.138)
nickel=plain('Nickel','c7c1b3',.178,.92,.163)
for m,shade in [(wine,'692215'),(brass,'b9864e'),(green,'1d322f'),(iron,'383634')]:
    t=m.node_tree;b=shader(m)
    p=coord(t)
    dents=photo(t,ph/'rust_coarse_01'/'Displacement.jpg',vec(t,'SCALE',p,8.147),False)
    burnish=photo(t,ph/'rusty_metal_04'/'Diffuse.jpg',vec(t,'SCALE',p,4.42))
    rough=noise(t,p,268,6,.688)
    patch=noise(t,p,37,4,.637,.324)
    scratch=bias(t,add(t,patch,mul(t,dents,.841)),5.27,-4.94,True)
    base=mix(t,.572,shade,burnish,'MULTIPLY')
    connect(t,b.inputs['Base Color'],mix(t,scratch,base,'746551' if m!=brass else '292620'))
    connect(t,b.inputs['Roughness'],bias(t,add(t,rough,patch),.438,-.059,True))
    connect(t,b.inputs['Normal'],node(t,'Bump',Height=add(t,dents,mul(t,rough,.32)),Distance=.000553,Strength=.68).outputs[0])
    connect(t,b.inputs['Coat Roughness'],bias(t,rough,.57,.026))
for mat in (steel,nickel,coal,rubber):
    b=shader(mat);t=mat.node_tree;p=coord(t)
    score=noise(t,vec(t,'MULTIPLY',p,(.34,.46,16.9)),87,4,.69)
    oil=noise(t,p,39,6,.581,.46)
    tone=bias(t,add(t,oil,score),.391,-.125 if mat!=rubber else .14,True)
    connect(t,b.inputs['Roughness'],tone)
    connect(t,b.inputs['Normal'],node(t,'Bump',Height=add(t,score,oil),Distance=.000078,Strength=.381).outputs[0])
ax=(0,pi/2,0)
pitch=.432
r=pitch/tau
def roll(name,p,ratio):
    hub=obj(name,p=p)
    for f in shutter_frames():key(hub,'rotation_euler',(ratio*transport(f)/r,0,0),f)
    return hub
def sleeve(parent,x,rad,w,mat,name='Ferrule'):
    return cylinder(name,(x,0,0),rad,w,mat,parent,96,ax,.00051)
def screw(x,y,z,parent,size):
    cylinder('Bezel',(x,y,z),size*1.31,.31*size,steel,parent,32,ax,.00047)
    cylinder('Nut',(x+.42*size,y,z),size,.715*size,brass,parent,6,ax,.0004)
    cylinder('End of stud',(x+.873*size,y,z),size*.54,.369*size,iron,parent,32,ax,.00024)
    box('Saw cut',(x+1.056*size,y,z),(.00021,size*.172,size*.97),coal,.000063,parent,(U(0,pi),0,0))

group('03 | The two cylinders and the inking train')
z0=.00165
upper=roll('Stereotype cylinder',(0,0,z0+r),-1)
lower=roll('Impression cylinder',(0,0,z0-r),1)
sleeve(lower,0,r-.00029,.369,rubber,'Packing')
sleeve(upper,0,r-.00021,.363,steel,'Forme')
# Relief transferred from the same relief print as the breakfast table prop.
plateiron=plain('Ink on curved stereotype','252228',.341,.76,.147)
t=plateiron.node_tree
b=shader(plateiron)
ink=photo(t,assets/'Post.png',None,False)
connect(t,b.inputs['Base Color'],mix(t,ink,'0c0a09','373334'))
connect(t,b.inputs['Roughness'],bias(t,ink,.217,.185))
surface=noise(t,coord(t),911,3,.61)
connect(t,b.inputs['Normal'],node(t,'Bump',Height=add(t,mul(t,ink,-1),mul(t,surface,.092)),Distance=.00066,Strength=.811).outputs[0])
margin=.147
a=np.linspace(-.424,0,289)
theta=(a+end-margin)/r
v=[(x,(r-.000135)*sin(q),-(r-.000135)*cos(q)) for q in theta for x in (-.167,.167)]
# At the nip, a local +X turn moves a point on the lower radius in +Y.
shell=mesh('Stereotype relief',v,grid(2,len(a))[:,::-1],plateiron,upper,smooth=True)
uv=shell.data.uv_layers.new()
for l in shell.data.loops:
    i=l.vertex_index
    uv.data[l.index].uv=(i%2,(i//2)/(len(a)-1))
for assembly in (upper,lower):
    sleeve(assembly,.026,.019,.586,steel,'Drive shaft')
    for side in (-1,1):
        for x,rad,w,m in [(.17,r+.0001,.004,brass),(.179,r-.00027,.003,iron),(.184,r-.0021,.007,steel),(.188,r-.014,.004,brass),(.194,r*.619,.018,iron),(.202,r*.448,.011,brass)]:
            sleeve(assembly,side*x,rad,w,m)
for yy,zz,rad,ratio,m in [(-.027,.166,.0305,1,coal),(.044,.164,.0345,1,coal),(.009,.232,.042,-1,steel),(.092,.228,.0462,-1,coal)]:
    rotor=roll('Ink distributor',(0,yy,zz),ratio*r/rad)
    sleeve(rotor,0,rad,.359,m,'Ink roller')
    sleeve(rotor,0,.009,.475,iron)
    for s in (-1,1):
        sleeve(rotor,.184*s,rad*.921,.009,nickel)
        sleeve(rotor,.192*s,rad*.541,.014,brass)
        sleeve(rotor,.198*s,rad*.576,.0015,iron)
for s in (-1,1):
    x=s*.217
    for p,size in [((x,0,-.152),(.033,.436,.051)),((x,.136,.042),(.033,.063,.38)),((x,0,.057),(.031,.091,.386)),((x,.031,.229),(.034,.193,.053))]:
        box('Enamel cheek',p,size,green,.009)
    for z in (.071,-.067,.171,.232):
        y=0 if z<.15 else -.027 if z<.2 else .009
        for xx,rad,w,m in [(.216,.051,.044,green),(.235,.044,.01,iron),(.239,.029,.008,brass)]:
            cylinder('Pedestal bearing',(s*xx,y,z),rad*(.65 if z>.15 else 1),w,m,None,72,ax,.0017)
    box('Side of bed',(s*.207,-.421,-.046),(.032,.768,.069),green,.0036)
    box('Brass rule',(s*.207,-.421,-.009),(.031,.768,.003),brass,.00068)
    box('Oak base',(s*.218,-.421,-.108),(.058,.811,.083),oak,.0041)
    for k in range(11):
        y=-.087-.0691*k
        cylinder('Screw cap',(s*.207,y,-.006),.0054,.0033,steel,n=32,lip=.00049)
        box('Slot',(s*.207,y,-.0043),(.0084,.00076,.00013),coal,.00004,rot=(0,0,U(-1.6,1.6)))
group('04 | Synchronous gears and flywheel')
def gear(hub,phase):
    v=[];f=[]
    n=54
    for i in range(n):
        for u,delta in [(-.5,-.00314),(-.321,-.00314),(-.241,.00004),(-.147,.00224),(.147,.00224),(.241,.00004),(.321,-.00314)]:
            a=(phase+i+u)*tau/n
            for x,rad in [(.245,r-.0122),(.245,r+delta),(.261,r+delta),(.261,r-.0122)]:
                v.append((x,rad*cos(a),rad*sin(a)))
    for i in range(0,len(v),4):
        j=(i+4)%len(v)
        f.extend((i+a,j+a,j+(a+1)%4,i+(a+1)%4) for a in range(4))
    bevel(mesh('54 cut teeth',v,f,steel,hub),.00032,2)
    sleeve(hub,.253,.0581,.0093,iron)
    sleeve(hub,.254,.024,.021,brass)
    for i in range(8):
        a=i*tau/8
        box('Gear land',(.259,.041*cos(a),.041*sin(a)),(.006,.04,.009),wine,.0014,hub,(a,0,0))
        screw(.261,.032*cos(a),.032*sin(a),hub,.0033)
gear(upper,0)
gear(lower,.5)
for depth,width,rad in [(.276,.019,.128),(.297,.015,.024),(.311,.017,.0183)]:
    if rad<.1:
        sleeve(upper,depth,rad,width,brass if depth>.3 else iron)
    else:
        revolve('Flywheel',ZERO,[(.103,.264),(.104,.26),(.119,.26),(.123,.262),(.126,.266),(.127,.269),(.127,.285),(.125,.289),(.119,.292),(.11,.292),(.106,.289),(.103,.286),(.103,.264)],wine,upper,192,ax)
        for radius,x,w,m in [(.1274,.276,.019,steel),(.119,.292,.0016,gold),(.108,.291,.0019,brass),(.124,.288,.002,iron)]:
            revolve('Flywheel lining',ZERO,[(radius-.00142,x-w/2),(radius,x-w/2),(radius,x+w/2),(radius-.00142,x+w/2)],m,upper,192,ax)
sleeve(upper,.276,.029,.042,wine)
sleeve(upper,.319,.0114,.009,nickel)
cylinder('Keyed nut',(.326,0,0),.0141,.0097,brass,upper,6,ax,.00087)
sleeve(upper,.332,.008,.0036,iron)
box('Key',(.334,0,0),(.0018,.0094,.00112),steel,.00023,upper)
for i in range(8):
    a=i*tau/8
    v=[]
    for h,w,d in [(.02,.012,.011),(.031,.008,.009),(.042,.0063,.0074),(.087,.0052,.0063),(.099,.0074,.0093),(.109,.013,.0116)]:
        for x,y in [(-d,-w),(d,-w),(d,w),(-d,w)]:
            v.append((.276+x,h*cos(a)-y*sin(a),h*sin(a)+y*cos(a)))
    f=[(k+q,k+(q+1)%4,k+(q+1)%4+4,k+q+4) for k in range(0,20,4) for q in range(4)]
    bevel(mesh('Spoke',v,f,wine,upper),.00193)
    screw(.295,.0244*cos(a),.0244*sin(a),upper,.00233)
    screw(.291,.113*cos(a),.113*sin(a),upper,.00284)

group('05 | Paper in the delivery tapes')
box('Delivery table',(0,-.549,-.018),(.394,1.023,.032),oak,.0032)
box('Feeding table',(0,.48,-.016),(.388,.88,.028),iron,.0023)
for x in (-.154,-.091,0,.091,.154):
    box('Flat belt',(x,-.522,-.0013),(.018,.99,.00567),rubber,.00093)
    box('Intake tape',(x,.46,-.0013),(.018,.868,.00567),rubber,.00093)
for s in (-1,1):
    box('Paper guide',(s*.174,-.451,.004),(.0069,.739,.009),steel,.0016)
    for j in range(4):
        y=-.133-j*.178
        box('Finger support',(s*.194,y,.007),(.029,.0148,.047),green,.0021)
        shaft=obj('Hold down roller',p=(s*.163,y,.015))
        for f in shutter_frames():key(shaft,'rotation_euler',(-transport(f)/.01328,0,0),f)
        sleeve(shaft,s*.016,.0036,.055,nickel)
        sleeve(shaft,0,.01325,.0121,coal)
        sleeve(shaft,0,.01114,.0148,brass)
        sleeve(shaft,0,.0081,.0152,iron)
        screw(.206,y,.015,None,.0056)
        rod('Spring',[(s*.191,y-.049,-.008),(s*.191,y-.044,.021),(s*.191,y-.032,.034),(s*.191,y+.008,.034)],.00136,brass)
news=plain('Rag and groundwood','c7b18a',.8)
t=news.node_tree
b=shader(news)
p=coord(t)
dry=noise(t,p,12,5,.704,.481)
fibres=noise(t,vec(t,'MULTIPLY',p,(.7,2.91,1)),864,4,.718)
pulp=add(t,fibres,mul(t,dry,.446))
base=mix(t,bias(t,pulp,.827,-.069,True),'83674c','eadfc7')
mask=photo(t,assets/'Post.png',None,False)
z=node(t,'NewGeometry').outputs['Position']
feed=node(t,'SeparateXYZ',Vector=z).outputs[1]
printed=mathnode(t,'MAXIMUM',mask,bias(t,feed,1300,.5,True))
ink=mix(t,bias(t,add(t,noise(t,p,611.,3),noise(t,p,29,3)),1.01,-.764,True),'0f0b08','4a3a28')
connect(t,b.inputs['Base Color'],mix(t,printed,ink,base))
connect(t,b.inputs['Normal'],node(t,'Bump',Height=add(t,pulp,mul(t,printed,.186)),Distance=.000297,Strength=.61).outputs[0])
connect(t,b.inputs['Roughness'],bias(t,printed,.436,.328))
nx,ny=48,78
u,v=np.meshgrid(np.linspace(0,1,nx),np.linspace(0,1,ny))
for j in range(-7,2):
    x=(u-.5)*.334
    y=(v-1)*.424
    z=np.full_like(x,z0)+.000043*np.sin(x*105+.1*j)+.000031*np.cos(y*116)
    page=mesh('Sheet %02d'%(10+j),np.stack([x,y,z],axis=2).reshape(-1,3),grid(nx,ny),news,smooth=True)
    uv=page.data.uv_layers.new()
    idx=grid(nx,ny).reshape(-1)
    uv.data.foreach_set('uv',np.stack((u.ravel()[idx],v.ravel()[idx]),axis=-1).astype('f').ravel())
    page.modifiers.new('Paper caliper','SOLIDIFY').thickness=.000071
    for f in shutter_frames():
        key(page,'location',(0,end-margin-transport(f)+pitch*j,0),f)
    page.shape_key_add(name='Flat on tapes')
    curl=page.shape_key_add(name='Unrestrained fore-edge')
    d=z+.00421*(1-v)**13*(.117+np.sin(4.83*u-.37*j)**2)+.000274*np.sin(45*u+j)*(1-v)**3
    curl.data.foreach_set('co',np.stack([x,y,d],axis=2).reshape(-1).astype('f'))
    for f in shutter_frames():
        travel=transport(f)-end+margin-pitch*j+.424
        key(curl,'value',ease((travel-.064)/.09)*(.69+.276*sin(21*travel+.431*f)),f)
group('06 | Pressure adjusters, oil cup and label')
for s in (-1,1):
    x=s*.219
    for z,rad,w,m in [(.262,.019,.019,brass),(.281,.0092,.053,steel),(.312,.018,.025,iron),(.323,.013,.012,brass)]:
        cylinder('Pressure adjuster',(x,.003,z),rad,w,m,lip=.001)
    for j in range(19):
        cylinder('Thread',(x,.003,.271+j*.00164),.00963,.00091,brass,lip=.00028)
    cylinder('Wrench',(x,0,.312),.0046,.163,steel,n=32,rot=(pi/2,0,.257))
    for sign in (-1,1):
        cylinder('Grip',(x+sign*.0184,-sign*.0701,.312),.0081,.0391,oak,n=32,rot=(pi/2,0,.257),lip=.003)
    for z,rad,w,m in [(.09,.009,.034,brass),(.113,.0139,.018,iron),(.131,.0148,.027,brass),(.146,.0175,.004,steel),(.151,.008,.006,brass)]:
        cylinder('Oil cup',(x,-.062,z),rad,w,m,lip=.00087)
    rod('Lubricator',[(x,-.062,.101),(x,-.062,.063),(x,-.038,.04)],.0037,brass)
box('Nameplate',(.233,.132,.069),(.0031,.055,.127),brass,.0012)
box('Lacquer',(.2348,.132,.069),(.00075,.049,.121),green,.00034)
letters=lettering('Foundry mark','BELL  &  SONS',(.2354,.132,.069),.0156,gold,font='GARABD.TTF',rot=(pi/2,-pi/2,pi/2),depth=.00021)
for y in (.113,.151):
    for z in (.016,.122):screw(.235,y,z,None,.00231)
wall=textured('Old works','worn_brick_wall',2.26,(.394,.318,.269),.862,0,.022)
box('Masonry',(0,2.1,.3),(6,.1,4),wall)
box('Boards',(0,0,-1.1),(7,7,.071),oak)
for i in range(13):
    x=-1.16+i*.163
    cylinder('Column',(x,.719,.322),.026,2.82,iron)
    cylinder('Valves',(x,.719,U(.06,.36)),.062,.112,brass)
