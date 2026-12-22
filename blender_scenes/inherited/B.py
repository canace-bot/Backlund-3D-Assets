from minsk import *
S.frame_end=96
end=S.frame_end
R.motion_blur_shutter=.442
C.max_bounces=7
C.transparent_max_bounces=12
cam=camera(34,2.42)
for f in shutter_frames():
    u=(f-1)/(end-1)
    a=u+.011*sin(pi*u)-.038*sin(tau*u)
    p=(1.852+.337*sin(pi*u)-.478*a,-8.65+5.51*a,1.183+.411*a)
    target=(.718+.886*a,0,1.88+.069*a)
    focus=np.clip((u-.045)/.245,0,1)
    focus=focus*focus*(3-2*focus)
    distance=1.868-4.77*a
    lens(cam,f,p,target,1/((1-focus)/max(.561,distance)+focus/(-p[1]-.02)))
environment('venice_dawn_1',.158,2.78)
street_plate(-22,5.12)
light('Last blue hour',(-3.56,-3.45,7.56),(.34,.592,1),438,(5.9,4.8),(1.,0,1.91))
light('Gas on the pavement',(5.65,-6.2,3.7),(.45,.627,1),148,3.7,(1.,0,2.1))
light('Gas lamp',(1.05,-.478,3.04),(1,.428,.146),44,.092)
light('Side light',(-5.26,-5.24,3.3),(.438,.68,1),338,(1.24,3.55),(1.87,-1.34,1.4))
light('Hall gas',(1.91,1.85,2.88),(1,.499,.207),53,.167)
light('Ceiling bounce',(2.16,2.97,2.56),(1,.58,.304),64,(1.1,2.1),(2.16,.132,1.84))
light('By the stairs',(2.38,5.02,2.89),(1,.523,.194),51,.166)
light('Window practical',(-1.943,-.263,1.861),(1,.432,.155),24,.126)
light('Fire',(-1.71,3.579,1.24),(1,.333,.109),95,.46)
for l in list(D.objects):
    if l.type=='LIGHT':
        l.visible_glossy=False
        l.visible_transmission=False
m=house_mats()
m[43]=plain('Plaster · ceiling','8d806c',.96)
m[44]=plain('Deep runner','5e2131',.92)
m[45]=glow('Landing · early light',(.406,.644,.981),.227)
group('02 | Street face · 15')
facade=obj('No. 15')
def adapt(k,p,a,c,idx):
    x,y,z=p
    if 2.315<x<2.881 and .126<y<1.56 and .58<z<2.831 and idx in (33,34,39):return None
    if .73<x<1.35 and y<-.025 and 1.919<z<2.346:return None
    if 1.016<x<1.268 and 1.466<z<1.751 and y<-.029:return None
    if 1.847<x<2.326 and y<-.30 and 3.45<z<4.039:return None
    if k==0 and idx==31 and z>3.5:return 43
    if k==0 and idx==0 and y<.202:p[1]-=.00645
    if idx==4:
        if 2.844<z<3.535 and y>.04 and x>1.4:return 41
        if z>4:return 45 if y>10 else 42
    if idx==34 and c[1]>c[0]*1.18:return 40
    if idx==37 and z<.584:return 19
    return idx
shell=cast('minsk',m,facade,adapt)
v=np.empty(len(shell.data.vertices)*3,'f')
shell.data.vertices.foreach_get('co',v)
xyzs=v.reshape(-1,3)
x,y,z=xyzs.T
edge=(y>-.025)&(y<.009)&(z>.148)&(z<4.182)
for i,w in [(0,.001),(2,.00132),(1,.00042)]:
    xyzs[edge,i]+=w*np.sin(x[edge]*133.35+z[edge]*113.66+i*7.)
shell.data.vertices.foreach_set('co',v)
for side in (-1,1):
    o=shell.copy()
    facade.users_collection[0].objects.link(o)
    o.location=(side*7.7,1.266,0)
group('03 | Approach and stairwell')
def room_material(k,p,a,c,idx):
    if k==5 and abs(p[0]-2.014)<.182 and abs(p[1]-3.647)<.182 and 2.79<p[2]<3.26:return None
    if p[1]>4.82 and 1.45<p[0]<2.88 and idx==31:return 44
    return idx
room=cast('room',m,facade,room_material)
cast('hall',m,facade)
def ironwork(k,p,a,c,idx):
    if k==4 and abs(p[0]-1.246)<.012 and abs(p[2]-1.558)<.01:return None
    return 19 if idx==37 and p[2]<.22 else idx
fence=cast('balustrade',m,facade,ironwork)
ground=textured('Wet setts','cobblestone_floor_09',2.25,(.52,.59,.74),.33,.01,.027,.37)
box('Setts',(0,-11,-.12),(42,9,.211),ground)
box('Footpath',(0,-7.73,.042),(26,1.743,.184),m[19],.016)
box('Yard east',(5.8,-3.17,.025),(6.1,7.095,.192),m[19])
box('Yard west',(-6.99,-3.17,.025),(6.1,7.095,.192),m[19])
# A wet, hand-painted front door pivoting on the original brass hinges.
group('04 | Door leaf and hardware')
pivot=obj('Hinge',p=(2.686,.157,.583))
door=obj('Green door',p=(-.603,0,0),parent=pivot)
green=m[40]
gilt=m[39]
bronze=metal('Bronze in shadow','68432e',.29,.84)
for f in shutter_frames():
    a=np.clip((f-46)/52,0,1)
    key(pivot,'rotation_euler',(0,0,-.015-1.24*a*a*(3-2*a)),f)
box('Panel core',(0,0,1.12),(1.197,.046,2.226),green,.004,door)
for x in [-.531,0,.531]:box('Stile',(x,-.024,1.12),(.128,.04,2.226),green,.004,door)
for z,h in [(.109,.207),(1,.218),(2.139,.184)]:
    box('Cross rail',(0,-.025,z),(.944,.042,h),green,.005,door)
for x in (-.266,.266):
    for z,h in [(.549,.68),(1.58,.94)]:
        box('Panel',(x,-.03,z),(.314,.035,h-.082),green,.013,door)
        for d,w,e in [(.0,.027,.042),(.019,.016,.049),(.034,.012,.033),(.049,.014,.041)]:
            for sign in (-1,1):
                box('Ogee moulding',(x+sign*(.201-d),-e,z),(w,.023,h-2*d),green,.005,door)
                box('Ogee moulding',(x,-e,z+sign*(h/2-d)),(.413-2*d,.023,w),green,.005,door)
for z in (.279,1.184,1.991):
    cylinder('Butt hinge',(.587,.027,z),.016,.145,bronze,door)
metalblack=plain('Slot','11100f',.79)
box('Letter plate',(0,-.061,1.028),(.371,.032,.109),bronze,.011,door)
box('Slot',(0,-.078,1.023),(.298,.008,.045),metalblack,.004,door)
box('Lip',(0,-.095,1.045),(.329,.041,.022),gilt,.005,door,rot=(-.196,0,0))
lettering('Letters','L E T T E R S',(0,-.1079,1.054),.0196,gilt,door,font='timesbd.ttf',depth=.00042)
box('Kick plate',(0,-.051,.092),(1.092,.008,.117),bronze,.005,door)
for j in range(9):
    cylinder('Stud',(-.51+j*.127,-.058,.129),.005,.009,gilt,door,14,(pi/2,0,0))
box('Escutcheon',(-.526,-.054,.983),(.098,.021,.288),bronze,.007,door)
cylinder('Rose',(-.526,-.071,1.041),.065,.022,gilt,door,48,(pi/2,0,0))
revolve('Handle',(-.526,-.081,1.041),[(.023,0),(.031,.012),(.019,.033),(.028,.061),(.053,.078),(.059,.117),(.043,.144),(.028,.15),(.001,.153)],gilt,door,48,(pi/2,0,0))
cylinder('Key',(-.526,-.072,.917),.012,.018,metalblack,door,18,(pi/2,0,0))
lion=library('lion_head')[0]
lion.parent=door
lion.location=(0,-.044,1.451)
lion.scale=(.482,)*3
lion.data.materials[0]=gilt
knocker=rod('Door knocker',[(.087*cos(a),.016*sin(a)-.016,.098*(sin(a)-1)) for a in np.linspace(0,tau,72)],.013,gilt,door,True)
knocker.location=(0,-.143,1.54)
for f in range(45,end+1):
    t=(f-45)/24
    key(knocker,'rotation_euler',(-.013*abs(sin(t*16))*exp(-t*1.83)-.056*max(0,sin(3.14*t)),0,0),f)
cylinder('Anvil',(0,-.083,1.342),.039,.116,bronze,door,44,(pi/2,0,0))
numerals=plain('Gilding','e6c884',.28,.63)
lettering('Number','15',(1.055,-.127,2.124),.307,numerals,font='times.ttf',depth=.004)

group('05 | Window')
table=textured('Table','wood_table_worn',1.7,(.97,.78,.62),.45,0,.003,.15)
box('Writing table',(-1.483,.391,1.322),(2.089,1.115,.086),table,.018)
lamp=obj('Oil lamp',p=(-1.28,-.03,1.365))
lamp.scale=(.849,)*3
for o in library('vintage_oil_lamp'):o.parent=lamp
light('Oil flame',(-1.37,-.053,1.793),(1,.446,.131),36,.098).visible_glossy=False
box('Bay glass',(-1.43,-.902,1.66),(2.27,.004,.872),m[38])
for x in [-2.52,-1.43,-.34]:
    box('Lower sash',(x,-.948,1.68),(.038,.062,.91),m[34],.004)
box('Sash',(-1.43,-.951,1.689),(2.27,.05,.024),m[34],.004)


group('06 | Bracket')
warm=library('street_lamp_02')[0]
warm.scale=(.58,)*3
warm.location=(1.05,-.043,2.618)
warm.visible_shadow=False
bulb=glow('White gas mantle',(1,.69,.283),58)
warm.data.materials[2]=bulb
gas,t,out=material('Gaslight in old glass')
p=coord(t)
n=node(t,'VectorMath')
n.operation='DISTANCE'
connect(t,n.inputs[0],p)
connect(t,n.inputs[1],(0,-.621,.717))
atten=bias(t,n.outputs[1],-3.27,1.52,True)
val=mathnode(t,'POWER',atten,7)
strength=mul(t,bias(t,val,31,.38),bias(t,noise(t,p,42,6),1.14,.35))
connect(t,out.inputs[0],node(t,'Emission',Color=mix(t,atten,(1,.199,.05),(1,.667,.281)),Strength=strength).outputs[0])
gas.cycles.emission_sampling='NONE'
warm.data.materials[1]=gas
box('Post cap',(1.246,-6.89,1.455),(.229,.227,.081),m[32],.008)
finial=metal('Water polished brass','977044',.23,.91)
revolve('Finial',(1.246,-6.89,1.558),[(.078*cos(a),.078*sin(a)) for a in np.linspace(-pi*.5,pi*.5,48)],finial,n=96)
revolve('Fluted plinth',(1.246,-6.89,1.489),[(.084,0),(.085,.011),(.08,.014),(.077,.015),(.078,.021),(.076,.023),(.061,.025),(.056,.031)],finial,n=88)
for i in range(11):
    q=(2.892-i*.141*.105,-6.791+i*.141*.99,1.318+.05*sin(i/3))
    revolve('Drop finial',q,[(.017,-.031),(.022,-.025),(.021,-.014),(.016,-.012),(.021,.012),(.012,.03),(.001,.037)],m[32],n=24)
for x in (1.246,2.895):
    for z,w,r in [(1.39,.196,.037),(1.36,.186,.017),(1.117,.196,.028),(.61,.201,.049),(.5,.232,.074)]:
        box('Cast collar',(x,-6.89,z),(w,w,r),m[32],.004)
    for y in (-6.986,-6.793):
        box('Inset border',(x,y,1.246),(.123,.021,.167),m[32],.009)
        box('Inset',(x,y-.009,1.246),(.092,.016,.135),m[32],.004)
    for dx in [-.064,.064]:
        rod('Edge',[(x+dx,-6.985,.635),(x+dx,-6.985,1.38)],.009,m[32])


group('07 | The bell and porcelain plate')
black=metal('Porcelain enamel','0c2524',.237,.296)
def badge(name,x,z,dx,dz,y,h,mat):
    o=cylinder(name,(x,-y,z),dx,h,mat,n=96,rot=(pi/2,0,0),lip=.004)
    o.scale.y=dz/dx
    return o
badge('Ebonised mount',1.058,2.127,.254,.190,.059,.077,m[32])
badge('Gold border',1.058,2.127,.243,.181,.095,.023,bronze)
badge('Sign',1.058,2.127,.232,.171,.106,.019,black)
for r in [.213,.219]:
    rod('Hairline',[(1.058+cos(a)*r,-.117,2.127+.701*r*sin(a)) for a in np.linspace(0,tau,78)],.0018,numerals,cyclic=True)
for x in (.87,1.246):
    badge('Slotted fixing',x,2.127,.011,.011,.116,.009,gilt)
    box('Slot',(x,-.1209,2.127),(.014,.0014,.0021),metalblack,rot=(0,-.62,0))
x,z=1.108,1.609
box('Bell mounting block',(x,-.071,z),(.167,.105,.273),table,.012)
box('Bell mounting plate',(x,-.124,z),(.124,.024,.211),bronze,.008)
for q in [z-.082,z+.082]:
    badge('Stud',x,q,.008,.008,.137,.012,gilt)
    box('Turn',(x,-.1431,q),(.009,.0006,.0016),metalblack,rot=(0,.34,0))
revolve('Bell surround',(x,-.13,z),[(.061,0),(.064,.014),(.061,.018),(.053,.022),(.053,.027),(.048,.029),(.045,.036),(.031,.049),(.028,.049),(.026,.021)],gilt,n=64,rot=(pi/2,0,0))
badge('Ivory button',x,z,.027,.027,.173,.029,plain('Porcelain','d4be99',.21,0,.34))
lettering('PUSH','PUSH',(x,-.188,z),.013,metalblack,font='timesbd.ttf',depth=.00023)
# Recessed reveals and a glazed transom.
box('Deep rebate',(2.083,.092,2.843),(1.264,.249,.109),green,.008)
for x in (1.444,2.707):
    box('Rebate',(x,.124,1.723),(.081,.264,2.38),green,.008)
    box('Weather strip',(x,.01,1.723),(.098,.087,2.38),green,.006)
for h in (.129,.272,.556):
    rod('Brass fan',[(2.08+h*cos(a),-.085,2.891+h*sin(a)) for a in np.linspace(0,pi,58)],.0071,gilt)
for j in range(7):
    a=(j+.5)*pi/7
    rod('Leaded glass',[(2.08+.26*cos(a),-.091,2.891+.26*sin(a)),(2.08+.562*cos(a-.17),-.091,2.891+.562*sin(a-.17))],.0045,gilt)
    rod('Leaded glass',[(2.08+.26*cos(a),-.091,2.891+.26*sin(a)),(2.08+.562*cos(a+.17),-.091,2.891+.562*sin(a+.17))],.0045,gilt)
t=m[41].node_tree
p=coord(t)
d=node(t,'VectorMath')
d.operation='DISTANCE'
connect(t,d.inputs[0],p)
connect(t,d.inputs[1],(2.01,.115,2.916))
frost=mul(t,bias(t,d.outputs[1],-1.37,.86,True),bias(t,noise(t,p,72,5),1.21,.39))
connect(t,t.nodes.get('Emission').inputs['Strength'],bias(t,frost,1.15,.115))
# Water distortion on original panes.
t=m[38].node_tree
p=coord(t)
v=node(t,'TexVoronoi',Scale=78,Vector=vec(t,'MULTIPLY',p,(1.26,1.18,.74)))
droplets=bias(t,v.outputs['Distance'],-6.23,1,True)
streak=noise(t,vec(t,'MULTIPLY',p,(9.2,8.4,.36)),12.4,4,.65,.26)
drips=add(t,droplets,bias(t,streak,3.8,-2.31,True))
gloss=next(n for n in t.nodes if n.type in ('BSDF_ANISOTROPIC','BSDF_GLOSSY'))
old=gloss.inputs['Normal'].links[0].from_socket
connect(t,gloss.inputs['Normal'],node(t,'Bump',Normal=old,Height=drips,Strength=.68,Distance=.00138).outputs[0])


from weather import ivy,rain,beads
group('08 | Cold fill')
light('Glint',(4.01,-4.13,5.66),(.55,.76,1),278,(1.82,3.99),(2,0.,1.65))
light('Between clouds',(2.13,-3.32,4.34),(.64,.81,1),26,(2.61,2.03),(2,.211,1.691)).visible_glossy=False
light('Pale sky',(-2.1,-9.74,4.23),(.708,.837,1),250,(2.3,.48),(1.18,-6.71,1.48))
light('Warm edge light',(-.11,-5.87,2.81),(1,.51,.186),62,.65,(1.21,-6.72,1.39))
light('Porch bounce',(.87,-1.11,2.677),(1,.618,.332),5,.3,(1.39,0,1.758))
# Sidelight through the open door. A low pool of light sits behind the threshold.
light('Hall glow',(1.51,1.18,.918),(1,.47,.173),10,.31).visible_glossy=False
light('The landing',(1.4,8.41,4.42),(.436,.671,1.),63,.786)
light('Oak rail',(2.63,5.64,2.391),(1.,.46,.175),28,.43).visible_glossy=False
light('Closed door rim',(.67,-.912,1.865),(1.,.421,.158),3,(.087,.43),(2.064,.113,2.)).visible_glossy=False
group('09 | Opal glass')
pendant=(2.014,3.647,2.903)
opal,t,out=material('Frosted bell')
p=coord(t)
x,y,z=node(t,'SeparateXYZ',Vector=p).outputs
e=mathnode(t,'POWER',bias(t,mathnode(t,'ABSOLUTE',z),-6.73,1.,True),.93)
e=mul(t,bias(t,e,4.38,.491),bias(t,noise(t,p,52,3),.576,.704))
connect(t,out.inputs[0],node(t,'Emission',Color=(1,.57,.206),Strength=e).outputs[0])
opal.cycles.emission_sampling='NONE'
revolve('Etched bell glass',pendant,[(.061,-.122),(.079,-.111),(.135,-.063),(.15,-.015),(.144,.032),(.118,.076),(.103,.109),(.085,.131)],opal)
revolve('Brass cap',pendant,[(.111,.096),(.12,.101),(.119,.11),(.107,.111),(.082,.143),(.033,.162),(.014,.173),(.014,.265)],bronze)
revolve('Brass base',pendant,[(0,-.164),(.028,-.157),(.029,-.134),(.078,-.119),(.075,-.113),(.05,-.109)],bronze)
for i in range(6):
    a=tau*i/6
    rod('Frame',[(2.014+r*cos(a),3.647+r*sin(a),2.903+h) for r,h in [(.07,-.12),(.139,-.064),(.153,-.015),(.147,.034),(.11,.105)]],.0038,bronze)
group('10 | Rain garden')
ivy([(3.19,-.142,.21,3.72,.046,.077),(3.421,-.118,1.61,2.86,-.117,.091),
     (.49,-.162,.28,1.367,.008,.060),(.459,-.136,3.61,-.823,.014,.061),
     (-.13,-1.226,.27,1.31,-.35,.082),(-1.83,-1.214,.41,1.029,.37,.106),
     (.136,-4.679,.293,.614,.18,.067),(.281,-4.524,.251,.893,-.26,.052),
     (-2.14,-1.22,.218,1.83,-.379,.132),(-3.61,-.17,.31,3.13,-.341,.106)])
rng=random.Random(9234)
U=rng.uniform
drops=[]
for j in range(286):
    a=U(-pi,0)
    vz=U(-.48,1)
    rad=.0006+.00263*rng.random()**2
    R0=.07792-.27*rad
    q=R0*sqrt(1-vz*vz)
    drops.append(((1.246+q*cos(a),-6.89+q*sin(a),1.558+R0*vz),(rad,.88*rad,rad*U(1.03,1.86))))
for j in range(313):
    dx=U(-.109,.109)
    rad=.00063+.00267*rng.random()**1.6
    if j%3:drops.append(((1.246+dx,-7.0033,1.45+U(-.029,.03)),(rad,.92*rad,rad*U(1,2.15))))
    else:drops.append(((1.246+dx,-6.880+U(-.11,.09),1.4953),(rad,rad,rad*.78)))
for j in range(334):
    x=U(.844,1.277)
    z=U(1.984,2.26)
    if ((x-1.058)/.236)**2+((z-2.126)/.152)**2<1:
        rad=.00057+.00197*rng.random()**1.42
        drops.append(((x,-.1155,z),(rad,rad*.62,rad*U(1,1.85))))
beads('Raindrops',drops)
group('11 | Rain')
rain(523,((-4.8,-9.2,0),(6.7,-.15,5.3)),(1.05,-.478,3.04),2500)

