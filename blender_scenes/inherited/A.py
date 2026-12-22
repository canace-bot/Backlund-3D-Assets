"""The Tussock. Packet, wheels and masts from the original city, with a new set and water."""
from cast import *
S.frame_end=120
C.volume_max_steps=88
C.volume_step_rate=3.3
end=S.frame_end
random.seed(504)
environment('venice_dawn_1',.13,1.68)
edge=light('Last warm sky',(38,61,32),(1,.52,.25),67000,(39,15),(0,0,4))
edge.visible_glossy=False
light('Cold cloud',(-34,-12,60),(.67,.79,1),40000,(74,50),(0,0,0)).visible_glossy=False
cam=camera(43,2.8)
cam.data.shift_y=.074
for f in (1,30,60,90,end):
    u=(f-1)/(end-1)
    p=(-4.9+8.5*u,-104+6*u,3.41-.73*u)
    lens(cam,f,p,(p[0]-.1+.75*u,p[1]+121,p[2]),104-6*u)

group('02 | Far north bank · beyond the channel')
bank=plate('Stone city',assets/'NorthBank.png',285,348,-.41,.766,1.0)
t=bank.data.materials[0].node_tree
e=t.nodes.get('Emission')
c=e.inputs[0].links[0].from_socket
sq=vec(t,'MULTIPLY',c,c)
connect(t,e.inputs[0],vec(t,'ADD',vec(t,'SCALE',c,.89),vec(t,'SCALE',vec(t,'MULTIPLY',sq,sq),3.8)))

group('03 | Twin-stack packet · original hull')
ship=obj('Packet · waterline')
heading=-.335
speed=7.12
through_water=speed/cos(heading)
wheel_rate=through_water*1.08/1.91
def shipx(f):return -19.04+speed*(f-1)/24
for f in shutter_frames():
    t=(f-1)/24
    x=shipx(f)
    key(ship,'location',(x,x*math.tan(heading),-.189+.064*sin(2.1*t+.3)),f)
    key(ship,'rotation_euler',(.011*sin(2.37*t),.005*cos(1.94*t),heading+.004*sin(.7*t)),f)
mats=transport()
for k,value in enumerate([.024,.095,.154,.282,.463,.738,1.192,2.008]):
    mats[50+k]=glow('Porthole',(1,.45,.14),value)
mats[41]=plain('Through saloon','433b32',.23,.36)
mats[42]=finish('Waterline enamel',.33,.32,.39,.61,.33)
def select(k,p,a,c,m):
    if m==4 and k==0:return 41
    if m==4:return random.choice([50,51,51,53,53,54,55,56,56,57])
    if k==5 and m==1:return 42
    return m
cast('packet',mats,ship,select)
for sign in (-1,1):
    w=cast('paddle',mats,ship)
    w.location=(-2.10,sign*3.986,1.38)
    for f in (0,end+1):key(w,'rotation_euler',(0,.22+wheel_rate*(f-1)/24,0),f)
for x in (-.182,-5.427):
    stack=cast('funnel',mats,ship)
    stack.location=(x,0,4.12)
    stack.rotation_euler.y=-.125
for x,z in [(-13.36,4.19),(12.70,2.18)]:
    mast=cast('mast',mats,ship)
    mast.location=(x,0,z)
    for dx,y in [(-3.6,-1.36),(3.2,1.48),(-2,1.59),(2.49,-1.74)]:
        rod('Stay',[(x+dx,y,2.36),(x+.36*dx,y*.37,z+5.6),(x,0,z+7.94)],.019,mats[6],ship)
    light('Mast lamp',(x,0,z+8.26),(1,.49,.16),47,.19,parent=ship)
for side in [-1,1]:
    for x in (-.182,-5.427):
        for dx in (-2.5,2.5):rod('Shroud',[(x+dx,2.30*side,4.1),(x-.66,.44*side,9.14)],.018,mats[6],ship)
rod('Signal line',[(x,0,12.17-.079*(x+13.36)-.98*sin((x+13.36)*pi/26.06)) for x in np.linspace(-13.36,12.7,36)],.017,mats[6],ship)
windows=[glow('Cabin %02d'%i,(1,.443+.017*i,.144+.013*i),v) for i,v in enumerate([.038,.077,.19,.35,.57,.96,1.38,2.92])]
for cx,w,cy,h,z,n in [(-8.,11.1,2.10,.82,3.41,11),(5.38,8.96,2.10,.82,3.41,9),(5.99,4.09,1.75,.7,5.10,5)]:
    for xx in np.linspace(cx-w/2,cx+w/2,n+1)[:-1]:
        x=xx+.5*w/n
        k=random.choice([0,1,2,2,3,4,5,5,6,7])
        box('Lamp behind glass',(x,-cy-.007,z),(.85*w/n,.023,h),windows[k],parent=ship)
        box('Muntin',(x,-cy-.023,z),(.026,.012,h),mats[41],parent=ship)
        if random.uniform(0,1)<.63:box('Transom',(x,-cy-.025,z+.148),(.85*w/n,.012,.035),mats[41],parent=ship)
        if random.random()<.66:
            size=random.uniform(.07,.42)
            box('Blind',(x,-cy-.04,z+h*.5-size/2),(.83*w/n,.026,size),mats[41],parent=ship)
        if random.random()<.4:
            box('Drape',(x+random.uniform(-.29,.24),-cy-.046,z-.11),(.11,.033,h*.72),mats[41],parent=ship)
for x in (-13.,-6,2.14,7.7,14.6):
    z=4.39 if x<9 else 3.55
    light('Deck light',(x,-2.47,z),(1,.5,.22),86,.18,parent=ship)
    cylinder('Brass lens',(x,-2.46,z),.096,.23,mats[5],ship)
    cylinder('Shade',(x,-2.46,z+.145),.15,.078,mats[2],ship)
    rod('Lamp post',[(x,-2.46,2.37),(x,-2.46,z)],.037,mats[6],ship)

group('04 | Wind-driven river')
def water_shader():
    m=plain('River · green silt','0d1c1e',.054)
    t=m.node_tree
    b=shader(m)
    b.inputs['IOR'].default_value=1.341
    b.inputs['Specular IOR Level'].default_value=.54
    p=coord(t)
    offset=animated(t,0,-3.5)
    n1=noise(t,vec(t,'ADD',vec(t,'MULTIPLY',p,(.52,1.38,1)),xyz(t,offset,mul(t,offset,.27),0)),1.61,4,.54,.41)
    n2=noise(t,vec(t,'ADD',vec(t,'MULTIPLY',p,(1.57,3.28,.6)),xyz(t,mul(t,offset,-1.07),offset,0)),3.2,3,.56,.27)
    bump=node(t,'Bump',Height=add(t,n1,mul(t,n2,.16)),Strength=.62,Distance=.047)
    connect(t,b.inputs['Normal'],bump.outputs[0])
    return m

def water():
    nx,ny=532,428
    u=np.linspace(0,1,ny)
    x,y=np.meshgrid(np.linspace(-1,1,nx),(-88+185*u+205*u**3))
    x*=19+.51*(y+120)
    data=np.stack((x,y,np.zeros_like(x)),axis=-1).reshape(-1,3).astype('f')
    o=mesh('Tussock · travelling waves',data,grid(nx,ny),water_shader(),smooth=True)
    o.shape_key_add(name='Level')
    for i,(length,angle,height) in enumerate([(9,.64,.064),(6,1.33,.047),(4.11,2.12,.037),(3.16,-.93,.034),(2.23,1.65,.024),(1.61,2.23,.019),(1.27,-1.48,.018),(.923,1.01,.013)]):
        k=tau/length
        a=(x*cos(angle)+y*sin(angle))*k+random.random()*tau
        omega=sqrt(9.81*k)
        for j in (0,1):
            wave=o.shape_key_add(name='Swell %d %s'%(i,'cs'[j]),from_mix=False)
            data[:,2]=height*np.cos(a-j*pi/2).ravel()
            wave.data.foreach_set('co',data.ravel())
            wave.slider_min=-1
            for f in shutter_frames():key(wave,'value',cos((f-1)*omega/24-j*pi/2),f)
    # Steady deep-water modes. p = ky/kx and (speed*kx)^2 = g*|k|.
    side=y*cos(heading)-x*sin(heading)
    aft=19.33+shipx(1)/cos(heading)-x*cos(heading)-y*sin(heading)
    near=(np.abs(side)<53)&(aft>-42)&(aft<124)
    d0=aft[near,None]
    cross=side[near,None]
    p=np.linspace(.018,2.89,81)
    k=9.81*np.sqrt(1+p*p)/through_water**2
    spectrum=(1+1.06*p*p)*np.exp(-.283*p*p-(p/2.748)**6)
    amplitude=np.cos(cross*(k*p))*(spectrum*.51/spectrum.sum())
    def pressure(d):
        s=np.maximum(d,0)
        envelope=(1-np.exp(-s*s/8))*np.exp(-(s/88)**2)*np.clip((124-s)/18,0,1)
        return envelope*np.sum(np.sin(s*k+.388)*amplitude,axis=1,keepdims=True)
    data[:,2]=0
    # Interpolate the displacement on the same mesh as the ambient swell.
    for centre in range(-4,end+7,5):
        d=d0+through_water*(centre-1)/24
        clearance=1-.749*np.exp(-(.146*cross)**2-(np.maximum(0,d-37)/9)**2)
        data[near.ravel(),2]=(clearance*(pressure(d)-.546*pressure(d-35.7))).ravel()
        wave=o.shape_key_add(name='Kelvin %03d'%centre,from_mix=False)
        wave.data.foreach_set('co',data.ravel())
        for f in range(centre-10,centre+11):
            a=abs(f-centre)/5
            key(wave,'value',((2-a)**3-4*max(0,1-a)**3)/6,f)
    return o
river=water()


from steam import plume,haze
group('05 | Exhaust and river fog')
for x in (-.182,-5.427):
    plume(ship,(x-.723,0,9.94),8.6,1.04,1.66)


def river_fog():
    for k,(y,thick,mist_height) in enumerate([(-41,.119,16),(63,.235,18),(181,.24,34)]):
        mat,t,out=material('Early mist %d'%k)
        p=node(t,'NewGeometry').outputs['Position']
        x,_,z=node(t,'SeparateXYZ',Vector=p).outputs
        wind=xyz(t,animated(t,0,4.8),0,0)
        density=noise(t,vec(t,'MULTIPLY',vec(t,'ADD',p,wind),(.15,.29,1)),.149,4,.62,.27)
        mist=bias(t,density,1.97,-.54,True)
        height=bias(t,z,-1/mist_height,1,True)
        alpha=mul(t,height,bias(t,mist,thick,thick*.32,True))
        cool=mix(t,bias(t,x,.007,.33,True),(.084,.119,.153),(.224,.182,.146))
        summation=node(t,'AddShader')
        connect(t,summation.inputs[0],node(t,'BsdfTransparent',Color=xyz(t,*([bias(t,alpha,-1,1)]*3))).outputs[0])
        connect(t,summation.inputs[1],node(t,'Emission',Color=cool,Strength=alpha).outputs[0])
        connect(t,out.inputs[0],summation.outputs[0])
        mat.cycles.emission_sampling='NONE'
        o=mesh('Low bank mist',[(-178,y,-4),(178,y,-4),(178,y,mist_height),(-178,y,mist_height)],[(0,1,2,3)],mat)
        o.visible_shadow=False
        o.visible_diffuse=False
        o.visible_volume_scatter=False
river_fog()

group('06 | Turbulence along the waterline')
def wake():
    m=river.data.materials[0]
    b=shader(m)
    t=m.node_tree
    p=coord(t,ship)
    x,y,z=node(t,'SeparateXYZ',Vector=p).outputs
    y=mathnode(t,'ABSOLUTE',y)
    q=vec(t,'ADD',p,xyz(t,animated(t,0,.867*through_water*(end-1)/24),0,0))
    n=noise(t,q,1.43,4,.61,.46)
    f=noise(t,vec(t,'MULTIPLY',q,(.58,1.34,.5)),4.3,2,.65)
    def band(axis,centre,k):
        return bias(t,mathnode(t,'ABSOLUTE',mathnode(t,'SUBTRACT',axis,centre)),-1/k,1,True)
    def fan(origin,slope,w,y0,duration):
        d=mathnode(t,'SUBTRACT',origin,x)
        cy=bias(t,d,slope,y0)
        dy=mathnode(t,'SUBTRACT',add(t,y,bias(t,n,1.68,-.84)),cy)
        falloff=bias(t,d,-1/duration,1,True)
        weight=mathnode(t,'DIVIDE',mathnode(t,'ABSOLUTE',dy),bias(t,d,.052,w))
        return mul(t,mul(t,bias(t,weight,-1,1,True),falloff),bias(t,d,.94,.18,True))
    bow=fan(19.57, .51,1.24,0,15)
    blade=fan(-.6,.172,1.55,4.37,30)
    crest=fan(14.3,.238,.69,2.23,49)
    prop=mul(t,band(y,1.3,3.89),band(x,-21,18))
    foam=add(t,add(t,bow,blade),add(t,mul(t,crest,.49),mul(t,prop,.43)))
    patch=bias(t,add(t,n,f),2.24,-1.71,True)
    amount=bias(t,mul(t,foam,patch),2.6,0,True)
    connect(t,b.inputs['Base Color'],mix(t,amount,'0d1c1e','c5dae0'))
    connect(t,b.inputs['Roughness'],bias(t,amount,.5,.054))
    connect(t,b.inputs['Emission Color'],( .61,.68,.77))
    connect(t,b.inputs['Emission Strength'],mul(t,amount,.21))
    old=b.inputs['Normal'].links[0].from_socket
    connect(t,b.inputs['Normal'],node(t,'Bump',Height=mul(t,amount,f),Distance=.12,Strength=.61,Normal=old).outputs[0])
wake()

# Follow the blade exit and the bow with short ballistic spray arcs.
def spray():
    rng=np.random.default_rng(929)
    count=4390
    u=rng.uniform(0,1,count)
    paddle=np.arange(count)<2760
    start=rng.uniform(0,1,count)
    velocity=rng.uniform(1.36,4.67,count)*np.where(paddle,1,.761)
    cycle=tau/(wheel_rate*12)
    span=2*velocity/9.81
    # Each bucket sheds a fan on exit, droplets return under gravity.
    period=np.where(paddle,np.ceil(span/cycle)*cycle,span)
    start=np.where(paddle,(np.floor(start*period/cycle)+np.clip(rng.normal(.34,.129,count),.01,.77))*cycle/period,start)
    sz=rng.uniform(.004,.023,count)
    template=np.array([[0,0,1.85],[0,0,-1.1],[1,0,0],[0,1,0],[-1,0,0],[0,-1,0]],dtype='f')
    tri=np.array([(0,2,3),(0,3,4),(0,4,5),(0,5,2),(1,3,2),(1,4,3),(1,5,4),(1,2,5)])
    fs=(tri[None]+6*np.arange(count)[:,None,None]).reshape(-1,3)
    def arcs(t):
        dt=(t+period*start)%period
        a=np.minimum(1,dt/span)
        dt=span*a
        x=np.where(paddle,-3.17-u*1.33,19.43-u*1.07)-dt*(4.95+u*1.77)
        y=np.where(paddle,-3.426-u*1.217,-.18-u*.576)-dt*np.where(paddle,.8+u*1.77,1.635+u*1.457)
        z=velocity*dt-4.905*dt*dt+.19+.073*cos(t*2.43)
        r=sz*np.sin(a*pi)**.791
        return (np.stack([x,y,z],axis=1)[:,None]+r[:,None,None]*template).astype('f').reshape(-1,3)
    mat=plain('Whitewater','cfdee4',.237)
    shader(mat).inputs['Emission Color'].default_value=(.32,.35,.38,1)
    shader(mat).inputs['Emission Strength'].default_value=.58
    o=mesh('Bow spray and paddle drops',arcs(0),fs,mat,ship,smooth=True)
    o.visible_shadow=False
    o.visible_glossy=False
    o.cycles.use_motion_blur=True
    o.shape_key_add(name='Basis')
    o.data.shape_keys.use_relative=False
    for f in range(2,end+1):
        k=o.shape_key_add(name='Spray %03d'%f,from_mix=False)
        k.data.foreach_set('co',arcs((f-1)/24).ravel())
        k.interpolation='KEY_LINEAR'
    key(o.data.shape_keys,'eval_time',0,1)
    key(o.data.shape_keys,'eval_time',10*(end-1),end)
spray()


group('07 | Timber berth')
pier=obj('Tide piles',p=(-8.83,-91.1,-.87))
pier.rotation_euler.z=.37
for o in library('modular_wooden_pier',lambda n:'section_0' in n and not n.endswith('05')):
    o.parent=pier
post=library('street_lamp_01')[0]
post.parent=pier
post.location=(.77,4.34,2.64)
glass,t,out=material('Lamp · sooted panes')
p=coord(t)
d=node(t,'VectorMath')
d.operation='DISTANCE'
connect(t,d.inputs[0],p)
connect(t,d.inputs[1],(0,0,3.327))
blaze=mathnode(t,'POWER',bias(t,d.outputs[1],-3.24,1.635,True),5)
soot=noise(t,p,26,4)
value=mul(t,bias(t,blaze,13,.51),bias(t,soot,1.37,.33))
connect(t,out.inputs[0],node(t,'Emission',Color=mix(t,blaze,(1,.26,.039),(1,.71,.32)),Strength=value).outputs[0])
glass.cycles.emission_sampling='NONE'
post.data.materials[1]=glass
post.visible_shadow=False
post.data.materials[2]=mats[5]
light('Berth lamp',(.84,4.23,5.92),(1,.49,.148),175,.28,parent=pier).visible_glossy=False


group('08 | On deck')
iron=plain('Cold iron','3d4244',.35,.7,.1)
brass=plain('Hand-polished brass','b58045',.28,.85,.15)
timber=textured('Chestnut','wood_table_worn',2.4,(.45,.32,.31),.32,.04,.006,.4)
canvas=plain('Canvas','a5957c',.84)
rope=plain('Hemp','5d4b3b',.68)
# The old deck lamps, watch rail and lightning conductors catch the sky at grazing angles.
for x in (-.182,-5.427):
    for dx in (.63,-.67):
        rod('Copper pipe',[(x+dx,-.48,4.11),(x+dx-.59,-.48,8.8),(x+dx-.68,-.48,9.5)],.035,brass,ship)
    rod('Halyard',[(x+.53,-1.73,4.22),(x-.84,-.70,9.71),(x-1.49,-2.,4.33)],.019,iron,ship)
for x,width,z in ((-8.,11.53,4.07),(5.38,9.32,4.07),(6.,4.72,5.78)):
    y=-2.47 if z<5 else -1.94
    box('Eave',(x,y,z),(width,.11,.105),timber,.018,ship)
    for i in range(round(width/.71)+1):
        u=x-width/2+width*i/round(width/.71)
        rod('Lifeline stanchion',[(u,y,z),(u,y,z+.64)],.015,iron,ship)
        if z<5:rod('Awning support',[(u,y-.22,2.05),(u,y-.22,3.48),(u,y,z)],.021,timber,ship)
    for dz in (.4,.64):
        rod('Rail',[(x-width/2,y,z+dz),(x+width/2,y,z+dz)],.021,brass if dz>.5 else iron,ship)
for i in range(13):
    rod('Spoke cap',[(-2.1+cos(a)*2.09,-4.80,1.38+sin(a)*2.09) for a in np.linspace(i*pi/13+.012,(i+1)*pi/13-.012,6)],.069,timber,ship)
rod('Paddle shield',[(-2.1+cos(a)*2.275,-4.79,1.38+sin(a)*2.275) for a in np.linspace(0,pi,48)],.078,brass,ship)
for x in (-10.26,1.8,9.16):
    for sign in (-1,1):
        rod('Vent',[(x,1.7*sign,4.18),(x-.045,1.7*sign,4.93),(x+.05,1.7*sign,5.21),(x+.33,1.7*sign,5.28)],.10,iron,ship)
for x in (-6.5,2.5,14.1):
    rod('Rope fender',[(x,-3.5 if x<10 else -2.6,2.31),(x+.06,-3.44 if x<10 else -2.59,1.32)],.085,rope,ship)
for side in [-1,1]:
    p=[(-17.5,.44,.24),(-17,1.67,.22),(-16,2.43,.13),(-14,2.91,.1),(-11,3.17,.03),(-7,3.26,0),(-.4,3.28,0),(7,3.24,.07),(11.9,2.91,.14),(14.4,2.36,.25),(16.5,1.55,.44),(18,.87,.58),(19.3,.018,.67)]
    for z in (1.74,1.93):
        rod('Rubbing strake',[(x,side*w*1.013,z+h) for x,w,h in p],.062,timber if z<1.9 else brass,ship)
from packet_finish import hull_details
hull_details(ship,p,mats,brass,timber,rope,iron,canvas)
# Lit silhouettes are only a few pixels high in this wide angle.
coat=plain('Oilskin','312e2c',.53)
face=plain('Skin in shadow','885339',.62)
def passenger(x,y,z,a,hat=True):
    man=obj('Commuter',p=(x,y,z),parent=ship)
    man.rotation_euler.z=a
    for side in [-1,1]:
        rod('Trousers',[(side*.11,0,.02),(side*.108,0,.6),(side*.11,0,.91)],.087,coat,man)
        rod('Sleeve',[(side*.194,0,1.32),(side*.263,-.04,1.01),(side*.194,-.216,.87)],.075,coat,man)
    body=revolve('Coat',ZERO,[(.265,.49),(.216,.94),(.231,1.29),(.195,1.392),(.105,1.446),(.064,1.46)],coat,man,16)
    body.scale.y=.68
    neck=obj('Gaze',p=(0,-.02,1.40),parent=man)
    head=revolve('Head',ZERO,[(.06,0),(.065,.041),(.093,.092),(.102,.2),(.076,.25),(.001,.267)],face,neck,14)
    head.scale.y=1.17
    revolve('Felt hat',(0,.007,.177),[(.166,0),(.181,.025),(.123,.041),(.116,.144 if hat else .087),(.01,.158 if hat else .098)],coat,neck,20)
    man.scale.z=.954+.073*sin(x*7.76)
    for f in range(1,end+1,3):
        t=(f-1)/24
        key(neck,'rotation_euler',(.115*sin(t*1.66+x),.036,.381*cos(t*1.144-x)),f)
        key(man,'rotation_euler',(-.018*sin(2.37*t)+.024*cos(1.61*t+x),.022*sin(t+x),a+.135*cos(t*1.2+x)),f)
for x,y,a in [(-9.6,-2.78,-.5),(-7.51,-2.73,-1.10),(-6.92,-2.74,1.42),(3.61,-2.71,-.28),(9.77,-2.5,-.95)]:
    passenger(x,y,2.04,a,x<0)
passenger(14.76,-1.28,2.45,1.76,False)
# Relief, loose hemp and low warm bounce on the berth.
light('Bounced lamplight',(.42,4.34,5.41),(1,.46,.11),156,1.24,(.4,4.4,2.62),parent=pier)
for k in range(3):
    rod('Hawser coil',[(.478+(.37+.008*a)*cos(a),5.57+(.32+.007*a)*sin(a),2.718+.036*k+.013*sin(5*a)) for a in np.linspace(0,2*tau,86)],.026,rope,pier)
for side in [-1,1]:
    rod('Slack hawser',[(side*.98+.026*cos(a*7),5.84+2.84*a,3.218-.338*sin(pi*a)) for a in np.linspace(0,1,48)],.041,rope,pier)

def bow_whitewater():
    mat=plain('Entrained bubbles','839597',.31)
    t=mat.node_tree
    b=shader(mat)
    flow=vec(t,'ADD',coord(t),xyz(t,animated(t,0,.817*through_water*(end-1)/24),0,0))
    low=noise(t,flow,2.4,4,.66)
    high=noise(t,flow,11,3,.63)
    curl=bias(t,add(t,mul(t,low,.68),high),2.82,-1.75,True)
    connect(t,b.inputs['Normal'],node(t,'Bump',Height=curl,Strength=.74,Distance=.042).outputs[0])
    connect(t,b.inputs['Base Color'],mix(t,curl,'152c36','f8f7ee'))
    connect(t,b.inputs['Emission Color'],(.36,.41,.43))
    connect(t,b.inputs['Emission Strength'],mul(t,curl,.372))

    # The moving waterline both drives and occludes these breaking crests.
    for x0,y0,slope,length,h,w in [(19.64,.089,.473,10.42,.736,.89),(-2.47,4.053,.23,10.14,.618,1.16),(-15.955,1.636,.28,11.1,.426,1.81)]:
        u,v=np.meshgrid(np.linspace(0,1,171),np.linspace(-1,1,26))
        radius=(.536+u*1.44)*w
        envelope=(1-u)**1.61*np.minimum(u*(10.6 if x0>0 else 5.4),1)
        x=x0-u*length
        def crest(t):
            heave=-.189+.064*sin(2.1*t+.3)
            y=-y0-u*slope*length+v*radius
            phase=(u*length-.817*through_water*t)
            swell=.151*np.sin(2.61*phase+2.3*v+.62*np.cos(19*u))
            fold=.077*np.cos(6.43*phase+v*6.632+1.31*np.sin(u*4.29-t))
            chop=.047*np.sin(11.3*phase-7.676*v+.661*np.cos(5.3*t+v*9))
            swell+=fold+chop
            y+=swell*envelope*.727
            roll=.011*sin(2.37*t)*y-.005*cos(1.94*t)*x
            z=(h+swell)*envelope*(1-v*v)**1.821
            z+=(-heave-roll)*.79-.119-.315*v*v+swell*.201
            return np.stack([x,y,z],axis=-1).reshape(-1,3).astype('f')
        a=mesh('Breaking crest',crest(0),grid(171,26)[:,::-1].copy(),mat,ship,smooth=True)
        a.visible_shadow=False
        a.shape_key_add(name='Surface')
        a.data.shape_keys.use_relative=False
        for f in range(2,end+1):
            shape=a.shape_key_add(name='Foam %03d'%f,from_mix=False)
            shape.data.foreach_set('co',crest((f-1)/24).ravel())
            shape.interpolation='KEY_LINEAR'
        key(a.data.shape_keys,'eval_time',0,1)
        key(a.data.shape_keys,'eval_time',10*(end-1),end)

bow_whitewater()


group('09 | Rooks above the river')
# Inboard rotation drives the elbow, the primaries fold on the return stroke.

from rook import build_rook,beat
def rook(index,far):
    g=random.Random(934+index)
    root_bird,arms=build_rook(index,g.uniform(.68,1.19))

    if far:
        bx,by,bz=g.uniform(14,42),g.uniform(101,169),g.uniform(26.1,37)
        vx,vy=g.uniform(8.7,11.4),g.uniform(-3.2,2.7)
    else:
        bx,by,bz=g.uniform(32,59),g.uniform(-24,20),g.uniform(13.2,18.5)
        vx,vy=-g.uniform(10.7,13.4),g.uniform(-3.1,3.5)
    phase=g.random()*tau
    rate=tau*g.uniform(2.5,3.85)
    for f in shutter_frames():
        t=(f-1)/24
        ang=phase+rate*t
        flap=np.clip(.53+.86*sin(2.8*t+phase),0,1)
        bank=.37*sin(1.72*t+phase)
        y=by+vy*t+1.18*cos(1.72*t+phase)
        key(root_bird,'location',(bx+vx*t,y,bz+1.15*sin(.91*t+phase)+.64*t+.046*cos(ang)*flap),f)
        key(root_bird,'rotation_euler',(bank,-.052+.056*flap*cos(ang),(pi if vx<0 else 0)+math.atan((vy-2.03*sin(1.72*t+phase))/vx)),f)

        beat(arms,f,ang,flap)

for j in range(18):rook(j,j>3)

group('10 | Lighters at anchor')
def lighter(x,y,length,angle):
    bx=x
    moor=obj('Coal barge',p=(x,y,0))
    moor.rotation_euler.z=angle
    hull=plain('Barge tar','292728',.61)
    deck=plain('Hood canvas','574335',.76)
    box('Barge hull',(0,0,.18),(length,4.4,1.38),hull,.44,moor)
    box('Gunwale',(0,0,.9),(length-.3,4.36,.14),timber,.07,moor)
    box('Load',(0,0,1.32),(length*.61,3.57,1.24),deck,.41,moor)
    for j in range(8):
        u=(j-3.5)*length*.079
        rod('Lashing',[(u,-2.06,.97),(u,-1.46,2.01),(u,1.46,2.01),(u,2.06,.97)],.038,rope,moor)
    x=-length*.38
    box('Cabin',(x,0,1.64),(length*.15,3.36,1.57),timber,.085,moor)
    for j in (-1,0,1):box('Light',(x+j*.74,-1.69,1.88),(.48,.024,.49),windows[j+4],parent=moor)
    box('Cabin roof',(x,0,2.49),(length*.16,3.74,.24),iron,.046,moor)
    rod('Funnel',[(x,0,2.5),(x-.18,0,3.48)],.15,hull,moor)
    p=length*.37
    rod('Hoist',[(p,0,.74),(p+.17,0,8.93)],.11,timber,moor)
    rod('Boom',[(p,0,2.8),(p-5.29,0,7.04)],.105,timber,moor)
    for q in [(p-5.29,0,7.04),(p+1.72,-1.44,1),(p-10,-1.77,1)]:
        rod('Halyard',[q,(p+.17,0,8.91)],.024,iron,moor)
    cylinder('Riding light',(p+.17,0,8.9),.112,.28,mats[5],moor)
    for f in range(1,end+1,3):
        t=f/24
        key(moor,'rotation_euler',(.023*cos(t*2.7+x),.006*cos(t*1.64+x),angle+.009*sin(t*1.29)),f)
        key(moor,'location',(bx,y,.088*sin(1.77*t+x)),f)
lighter(-63,89,21,.33)
lighter(-39,192,16,-.78)


# Short pressure release, two frames ahead of the arrival of the river whistle.
group('11 | Whistle')
cylinder('Whistle',(1.13,-.43,5.32),.088,2.56,brass,ship)
cylinder('Whistle lip',(1.13,-.43,6.62),.162,.24,brass,ship)
vent=plume(ship,(1.132,-.43,6.69),5.1,.406,2.8,True)
t=vent.data.materials[0].node_tree
bs=next(n for n in t.nodes if n.type=='PRINCIPLED_VOLUME')
inflow=bs.inputs['Density'].links[0].from_socket
x=node(t,'SeparateXYZ',Vector=coord(t,vent.parent)).outputs[0]
s=animated(t,-2.03,2.93)
age=add(t,s,mul(t,x,.055))
jet=mul(t,bias(t,age,8.8,0,True),bias(t,age,-4.95,3.72,True))
connect(t,bs.inputs['Density'],mul(t,mul(t,inflow,jet),2.55))
for f,v in [(1,True),(49,False),(110,True)]:key(vent,'hide_render',v,f)
# Vary the saloon light inside the glazed openings. Damp, streaked panes catch the sky.
for mat in windows:
    t=mat.node_tree
    e=t.nodes.get('Emission')
    p=coord(t,ship)
    nc=noise(t,vec(t,'MULTIPLY',p,(1.9,.66,.47)),1.42,4,.64)
    connect(t,e.inputs['Strength'],mul(t,e.inputs['Strength'].default_value,bias(t,nc,2.21,-.12,True)))
# Thin, high moisture changes density across the high cloud layer.
t=bank.data.materials[0].node_tree
e=t.nodes.get('Emission')
p=coord(t,bank)
z=node(t,'SeparateXYZ',Vector=p).outputs[2]
wind=xyz(t,animated(t,0,8.4),0,0)
nc=noise(t,vec(t,'MULTIPLY',vec(t,'ADD',p,wind),(.38,.22,1.07)),.146,4,.61,.41)
attenuation=mul(t,bias(t,z,.052,-3.02,True),bias(t,nc,.56,-.22))
connect(t,e.inputs['Strength'],bias(t,attenuation,-1,1))


group('12 | Stern ensign')
red=plain('Wool bunting','811e1b',.69)
rod('Ensign staff',[(-16.86,0,2.26),(-17.33,0,5.47)],.034,timber,ship)
nx,ny=34,12
u,v=np.meshgrid(np.linspace(0,1,nx),np.linspace(0,1,ny))
def billow(t):
    wave=8.8*u-9.1*t+1.14*v
    x=-17.331+.153*v-1.784*u+.071*u*np.cos(wave)
    y=.041-.28*u+.203*(1.12-v*.29)*u**.6*np.sin(wave)+.057*u*np.sin(2.23*wave)
    z=5.407-v*.993-.195*u+.14*u*np.cos(wave*.89+u*.9)
    return np.stack([x,y,z],axis=-1).astype('f').reshape(-1,3)
flag=mesh('Ensign',billow(0),grid(nx,ny),red,ship,smooth=True)
flag.data.materials.append(canvas)
for face in flag.data.polygons:
    if face.index//(nx-1)==3:face.material_index=1
flag.shape_key_add(name='Hoisted')
flag.data.shape_keys.use_relative=False
for f in range(2,end+1):
    k=flag.shape_key_add(name='Bunting %03d'%f,from_mix=False)
    k.data.foreach_set('co',billow((f-1)/24).ravel())
    k.interpolation='KEY_LINEAR'
key(flag.data.shape_keys,'eval_time',0,1)
key(flag.data.shape_keys,'eval_time',10*(end-1),end)


# Soft advection above the two works chimneys on the far bank.
group('13 | River works')
for x,z,r,opacity in [(-29.72,38.69,1.071,.393),(-25.86,36.38,.82,.294)]:
    wind=obj('Flue',p=(x,277.,z))
    wind.rotation_euler=(0,.199,3.071)
    plume(wind,ZERO,2.283,r,opacity)

