"""Port of Backlund. Swell, packing cases and a moored harbour lighter."""
from stage import *
from minsk import metal
from steam import plume

iron=metal('Wrought iron','2a2b29',.419,.798)
steel=metal('Salt steel','5b5751',.312,.904)
brass=metal('Verdigris','bd8244',.296,.762)
wood=textured('Saturated timber','dark_wood',(1.817,2.841,1.338),(.334,.283,.247),.462,0,.006,.232)
oak=textured('Bare planking','wood_table_worn',(2.38,1.224,.783),(.651,.537,.417),.491,0,.007,.141)
tar=plain('Tarred oak','202021',.531,.038,.253)
rust=textured('Patched rust','rusty_metal_04',1.627,(.373,.271,.196),.537,.62,.008)
cord=textured('Hemp','brown_leather',.113,(.582,.552,.426),.651,.017,.005)
fibres=cord.node_tree
connect(fibres,shader(cord).inputs['Normal'],node(fibres,'Bump',Height=noise(fibres,coord(fibres),522,3,.68),Strength=.793,Distance=.0021).outputs[0])
lamp=glow('Lamp wick',(1,.456,.131),21.928)
pitch=plain('Warehouse ink','281f1a',.779)
seed=random.Random(1317)
U=seed.uniform
swells=[(length,angle,amp,U(0,tau)) for length,angle,amp in [(9,.64,.061),(6,1.33,.051),(4.11,2.12,.033),
        (3.16,-.93,.036),(2.23,1.65,.025),(1.61,2.23,.024),(1.27,-1.48,.017),(.923,1.01,.014)]]
def launch():
    # Small river launch taking the last passengers east. Seen beyond the cargo.
    p=obj('Mill ferry')
    for f in shutter_frames():
        t=(f-1)/24
        key(p,'location',(38.93+3.165*t,158.39-.592*t,.052*sin(2.081*t)),f)
        key(p,'rotation_euler',(.016*sin(2.333*t),.0073*cos(2.081*t),-.185),f)
    lit=glow('Steerage',(1,.394,.087),2.49)
    stations=[(-9.17,.574,.466),(-8.281,1.773,.298),(-6.775,2.229,.236),(-2.176,2.291,.156),
              (3.682,2.276,.21),(6.616,1.681,.35),(8.346,.826,.441),(9.54,.012,.676)]
    sections=[(0,-.79),(.928,-.23),(1,1.17),(.937,1.261),(0,1.261)]
    for s in (-1,1):
        mesh('Clinker sides',[(x,s*a*w,z+h) for x,w,h in stations for a,z in sections],
            grid(len(sections),len(stations))[:,::s],tar,p,smooth=True)
        rod('Strake',[(x,s*w,1.141+h) for x,w,h in stations],.096,wood,p)
        for i in range(10):
            box('Port',(-6.358+1.067*i,s*1.762,2.442),(.687,.09,.426),lit if i%6 else oak,.041,p)
        for i in (0,2,3,7,8):
            x=-6.33+1.067*i+.131*cos(i)
            cylinder('Fanlight bar',(x,s*1.828,2.435),.044,.514,wood,p,10)
        for i in range(26):
            cylinder('Rail',(-7.116+.537*i,s*1.622,1.931),.038,1.033,iron,p,9)
        rod('Rail',[(-7.19,s*1.622,2.351),(6.541,s*1.622,2.351)],.043,iron,p)
        for x in (-6,0,5):
            cylinder('Fender',(x,s*2.127,.946),.21,1.313,cord,p,12)
    box('Saloon',(-1.564,0,2.071),(11.326,3.447,1.627),wood,.084,p)
    box('Awnings',(-1.529,0,2.917),(12.149,3.9,.141),tar,.06,p)
    box('Helm',(4.231,0,2.623),(2.517,2.905,2.691),wood,.072,p)
    for x in (3.526,4.212,4.946):
        box('Wheelhouse lights',(x,-1.46,3.321),(.531,.032,.497),lit,.023,p)
    box('Canopy',(4.228,0,4.016),(2.976,3.292,.184),iron,.063,p)
    cylinder('Chimney',(-1.616,0,4.527),.548,4.271,iron,p,28,(0,-.118,0))
    cylinder('Rim',(-1.845,0,6.588),.631,.144,rust,p,28,(0,-.118,0))
    plume(p,(-1.889,0,6.648),4.721,.783,2.593)
    for x,h in [(-6.413,6.423),(5.856,8.241)]:
        cylinder('Spar',(x,0,h*.5+.881),.067,h,wood,p,12)
        cylinder('Tops',(x,0,h+.831),.162,.353,lamp,p,14)
        for a in (-2.314,1.959):rod('Shroud',[(x,0,h+.102),(x+a,-.934,1.56)],.026,cord,p)
    return p

def water(launch):
    # Reuse A's wind-driven surface spectrum, redistribute the vertices along this lens.
    m=plain('Tussock · docks','102024',.062)
    t=m.node_tree
    b=shader(m)
    b.inputs['IOR'].default_value=1.341
    b.inputs['Specular IOR Level'].default_value=.546
    p=coord(t)
    offset=animated(t,0,-5.399)
    n=noise(t,vec(t,'ADD',vec(t,'MULTIPLY',p,(.52,1.38,1)),xyz(t,offset,mul(t,offset,.27),0)),1.61,4,.54,.41)
    n2=noise(t,vec(t,'ADD',vec(t,'MULTIPLY',p,(1.57,3.28,.6)),xyz(t,mul(t,offset,-1.07),offset,0)),3.2,3,.56,.27)
    connect(t,b.inputs['Normal'],node(t,'Bump',Height=add(t,n,mul(t,n2,.16)),Strength=.57,Distance=.041).outputs[0])
    # The turbulent trail is attached to the ferry, the undisturbed swells to the river.
    sx,sy,sz=node(t,'SeparateXYZ',Vector=coord(t,launch)).outputs
    cross=mathnode(t,'ABSOLUTE',sy)
    aft=bias(t,sx,-.063,.59,True)
    fade=bias(t,sx,.044,1.67,True)
    band=add(t,cross,bias(t,sx,.237,-2.27))
    crest=bias(t,mul(t,band,band),-2.619,1,True)
    churn=bias(t,cross,-.492,1,True)
    edge=mathnode(t,'MAXIMUM',mul(t,crest,.937),churn)
    foam=mul(t,mul(t,edge,fade),mul(t,bias(t,aft,3.81,0,True),bias(t,n2,4.242,-1.738,True)))
    connect(t,b.inputs['Base Color'],mix(t,foam,'102024','ab9891'))
    connect(t,b.inputs['Roughness'],bias(t,foam,.486,.062))
    nx,ny=416,431
    u=np.linspace(0,1,ny)
    x,y=np.meshgrid(np.linspace(-1,1,nx),(-1+52*u+223*u**4))
    x*=11+.847*(y+1)
    v=np.stack([x,y,np.zeros_like(y)],axis=2).reshape(-1,3).astype('f')
    o=mesh('Tide',v,grid(nx,ny),m,smooth=True)
    o.shape_key_add(name='Level')
    for i,(length,angle,height,phi) in enumerate(swells):
        k=tau/length
        a=(x*cos(angle)+y*sin(angle))*k+phi
        for j in (0,1):
            wave=o.shape_key_add(name='Mode %d %s'%(i,'cs'[j]),from_mix=False)
            v[:,2]=height*np.cos(a-j*pi/2).ravel()
            wave.data.foreach_set('co',v.ravel())
            wave.slider_min=-1
            for f in shutter_frames():key(wave,'value',cos((f-1)*sqrt(9.81*k)/24-j*pi/2),f)
    return o

def floater(o,x,y,heading):
    for f in shutter_frames():
        t=(f-1)/24
        swell,wx,wy=0.,0.,0.
        for length,angle,h,phi in swells[:4]:
            k=tau/length
            a=(x*cos(angle)+y*sin(angle))*k+phi-sqrt(9.81*k)*t
            swell+=.58*h*cos(a)
            wx-=h*.371*k*sin(a)*cos(angle)
            wy-=h*.119*k*sin(a)*sin(angle)
        key(o,'location',(x+.047*sin(.817*t),y+.029*cos(.991*t),swell),f)
        key(o,'rotation_euler',(wy,-wx,heading+.0054*sin(t*1.331+.129)),f)

def chest(parent,p,a,mark='',scale=1):
    load=obj('Packing case',p=p,parent=parent)
    load.rotation_euler.z=a
    load.scale=(scale,)*3
    for j in range(6):
        box('Slat',(0,0,-.39+.157*j),(1.411,1.027,.154),oak,.006,load)
    for s in (-1,1):
        for y in (-.539,.539):
            box('Upright',(s*.654,y,0),(.118,.059,.955),wood,.008,load)
            for z in (-.389,.389):
                cylinder('Nail',(s*.652,y+.031*np.sign(y),z),.011,.014,iron,load,10,(pi/2,0,0))
        box('Skid',(s*.642,0,-.489),(.146,1.112,.072),wood,.009,load)
        box('Cross rail',(s*.719,0,0),(.055,1.214,.089),wood,.006,load,(s*.654,0,0))
        for h in (-.421,.421):
            box('Frame',(0,s*.547,h),(1.186,.066,.104),wood,.006,load)
        rod('Hoop',[(s*.489,y,z) for y,z in [(-.588,-.489),(-.588,.504),(.588,.504),(.588,-.489)]],.014,iron,load,True)
    for y in (-.394,.394):
        box('Hoop end',(0,y,.486),(1.414,.111,.047),wood,.006,load)
    if mark:
        lettering('Export mark',mark,(0,-.52,.134),.171,pitch,load,font='GARABD.TTF',depth=.0018)
        lettering('Destination','B A C K L U N D',(0,-.52,-.055),.093,pitch,load,depth=.0015)
        lettering('Bill number','Nº  '+str(seed.randint(112,899)),(0,-.52,-.179),.083,pitch,load,depth=.0014)
    return load

def lighter():
    boat=obj('The Plough')
    floater(boat,3.557,23.07,.021)
    # First the bow, rising out of the water, then station frames towards the stern.
    hull=plain('Coal tar','20262b',.337,.291,.352)
    t=hull.node_tree
    b=shader(hull)
    p=coord(t)
    x,y,z=node(t,'SeparateXYZ',Vector=p).outputs
    scuff=noise(t,vec(t,'MULTIPLY',p,(2.51,.41,5)),3.74,6,.681)
    streak=noise(t,vec(t,'MULTIPLY',p,(2.533,1.92,.23)),6.23,4,.567)
    flake=mul(t,streak,scuff)
    dye=mix(t,bias(t,flake,6.114,-1.793,True),'202021','462b1e')
    stripe=bias(t,add(t,z,mul(t,scuff,.116)),-137,51,True)
    wet=bias(t,z,-2.33,1.31,True)
    connect(t,b.inputs['Base Color'],mix(t,stripe,dye,'693626'))
    connect(t,b.inputs['Coat Weight'],bias(t,wet,.657,.21))
    connect(t,b.inputs['Roughness'],bias(t,scuff,.571,.213))
    connect(t,b.inputs['Normal'],node(t,'Bump',Height=flake,Distance=.011,Strength=.629).outputs[0])
    stations=[(-10.774,.069,2.073),(-10.441,.673,2.021),(-9.84,1.277,1.968),(-9.162,1.714,1.868),
        (-8.621,1.972,1.769),(-7.564,2.347,1.656),(-6.288,2.549,1.539),(-4.713,2.629,1.467),
        (-2.073,2.679,1.432),(.288,2.683,1.441),(3.41,2.669,1.469),(6.177,2.533,1.554),(8.09,2.32,1.651),
        (9.117,2.019,1.783),(9.888,1.661,1.865),(10.256,1.266,1.952),(10.421,.769,1.98),(10.495,.093,2.014)]
    for s in (-1,1):
        frames=[]
        for y,x,h in stations:
            frames+=[(s*x*k,y,z) for k,z in [(.28,-1.1),(.78,-.692),(.914,-.431),(.963,-.19),(.993,.251),
               (1,h*.781),(.998,h),(.954,h),(.943,1.189)]]
        mesh('Carvel plating',frames,grid(9,len(stations))[:,::s],hull,boat,smooth=True)
        for k,dh,r,m in [(1,-.198,.047,rust),(1,-.097,.064,tar),(.997,.023,.051,oak),(.967,.028,.056,wood)]:
            rod('Strake',[(s*k*x,y,h+dh) for y,x,h in stations],r,m,boat)
        for y,x,h in stations[1:-1]:
            rod('Frame',[(s*x*.919,y,1.257),(s*x*.956,y,h)],.061,wood,boat)
        for i in range(len(stations)-1):
            a,b=map(np.array,stations[i:i+2])
            n=round((b[0]-a[0])/.227)
            for y,x,h in np.linspace(a,b,n+1)[:-1]:
                cylinder('Rivet head',(s*x,y,h-.276),.019,.031,iron,boat,10,(0,pi/2,0))
        for y in (-8.029,-6.473,-2.531,.84,2.53,7.263):
            x,h=[np.interp(y,*np.array(stations).T[[0,j]]) for j in (1,2)]
            cylinder('Horn',(s*(x-.172),y,h+.043),.064,.389,iron,boat,24)
            cylinder('Cleat',(s*(x-.172),y,h+.156),.039,.371,iron,boat,24,(pi/2,0,0))
    for y,x,h in stations[::len(stations)-1]:
        cylinder('Stem',(0,y,.716),.109,2.756,hull,boat,32)
    mesh('Deck',[(x*k,y,1.246) for y,x,h in stations for k in (-.947,.947)],grid(2,len(stations)),wood,boat)
    # Rubberised anchor hawse and raised forward deck.
    mesh('Forecastle',[(x*k,y,h-.063) for y,x,h in stations[:6] for k in (-.95,.95)],grid(2,6),wood,boat)
    box('Forward bulkhead',(0,-7.573,1.437),(4.449,.114,.379),wood,.018,boat)
    for s in (-1,1):
        cap=obj('Bow roller',p=(s*.742,-9.149,1.837),parent=boat)
        cylinder('Fairlead',ZERO,.093,.363,iron,cap,28)
        cylinder('Hood',(0,0,.181),.137,.072,iron,cap,32,lip=.013)
        for k in range(3):
            rod('Tie',[(.12*cos(a),.12*sin(a),.021+.039*k) for a in np.linspace(0,tau,34)],.02,cord,cap,True)
    for i in (4,5,6):
        y=-7.114+i*1.22
        for s in (-1,1):
            if s<0:continue
            chest(boat,(1.616*s,y,1.653),U(-.039,.039),'',.777)
    box('Deckhouse',(0,5.694,2.129),(4.066,3.166,1.814),wood,.086,boat)
    box('Roof',(0,5.72,3.21),(4.517,3.632,.26),tar,.061,boat)
    warm=glow('Low lamplight',(1,.496,.171),1.017)
    for x in (-1.419,-.491,.491,1.419):
        box('Window',(x,4.092,2.32),(.683,.048,.706),warm,.024,boat)
        for a in range(-1,2):
            box('Frame',(x+.336*a,4.042,2.32),(.051,.063,.794),wood,.009,boat)
            box('Transom',(x,4.041,2.32+.334*a),(.742,.059,.042),wood,.008,boat)
    for s in (-1,1):
        box('Port',(2.037*s,5.739,2.367),(.042,1.819,.731),warm,.014,boat)
        for j in range(7):box('Bar',(2.073*s,4.82+.304*j,2.338),(.049,.04,.843),wood,.006,boat)
    light('Hatch light',(0,3.832,2.331),(1,.471,.211),52,.751,parent=boat).visible_glossy=False
    cylinder('Funnel',(-1.512,6.426,5.185),.448,4.374,iron,boat,56,rot=(.077,0,0),lip=.016)
    for z,h,r,m in [(3.497,.382,.556,steel),(5.837,.232,.465,rust),(6.881,.032,.467,brass),(7.294,.147,.492,tar)]:
        cylinder('Band',(-1.512,6.426-.077*(z-5.185),z),r,h,m,boat,64,rot=(.077,0,0))
    plume(boat,(-1.512,6.255,7.53),2.574,.49,2.61)
    # The mast and shrouds stay clear of the swept volume of the lifting hook.
    x=1.964
    y=1.792
    cylinder('Mast',(x,y,6.049),.102,9.6,wood,boat,44)
    for z in (1.46,1.81,3.681,4.579,9.224,10.362,10.824):
        cylinder('Mast band',(x,y,z),.116,.13,iron,boat,36)
    for a,b,z in [(-2.382,1.667,1.46),(-.746,7.194,3.322),(2.283,7.362,1.751),(2.313,-1.174,1.516)]:
        rod('Stay',[(a,b,z),(x,y,10.373)],.0217,cord,boat)
    cylinder('All round white',(x,y,9.787),.118,.246,lamp,boat,28)
    for z in (9.656,9.919):cylinder('Globe ring',(x,y,z),.161,.041,brass,boat,28)
    for z in (1.605,1.755,2.882,3.055):
        box('Moulding',(0,4.071,z),(4.176,.111,.063),oak,.013,boat)
    box('Companion roof',(0,3.975,3.081),(4.66,.447,.077),wood,.023,boat)
    for j in range(3):
        a=2.68+j*.348
        rod('Sheet',[(1.963,1.792,9.263),(1.92+.127*j,a,1.391)],.012,cord,boat)
    for s in (-1,1):
        for x in (.914,1.893):box('Pilaster',(x*s,4.033,2.365),(.119,.157,1.44),wood,.021,boat)
        cap=obj('Oil lantern',p=(1.633*s,3.786,2.84),parent=boat)
        cylinder('Lantern',ZERO,.089,.244,lamp,cap,24)
        for h in (-.121,.118):cylinder('Cap',(0,0,h),.117,.058,brass,cap,24,lip=.013)
        rod('Hanger',[(0,0,.15),(0,0,.231),(0,.203,.236)],.014,iron,cap)
        light('Glow',(0,-.137,-.138),(1,.391,.154),13,.254,parent=cap).visible_glossy=False
        for j in range(5):
            y=-6.427+j*2.762
            x,h=[np.interp(y,*np.array(stations).T[[0,j]]) for j in (1,2)]
            rod('Worn cable',[(s*(x-.286),y,1.32),(s*x,y,h+.073),(s*(x+.12),y,.947)],.025,cord,boat)
            cylinder('Rope fender',(s*(x+.112),y,.951),.092,.749,cord,boat,16,lip=.071)
    for a in [-1.53,.12,1.62]:
        for j in range(3):
            rod('Bow hawser',[(a+.282*cos(t),-6.678+.28*sin(t),1.292+.055*j) for t in np.linspace(0,tau,51)],.032,cord,boat,True)

    return boat
