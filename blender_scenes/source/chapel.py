"""Silver tracery around a half-lit, ruby-glass moon. Standing in front of the stone screen."""
from stage import *

def shrine(centre,r):
    altar=obj('Oculus',p=centre)
    altar.scale=(r,)*3
    def hoop(name,rad,y,h,m,par=altar):
        return rod(name,[(rad*cos(a),y,rad*sin(a)) for a in np.linspace(0,tau,256)],h,m,par,True)
    silver=plain('Smoked silver','777675',.326,.902,.198)
    gilt=plain('Water gilding','bba17b',.279,.819)
    lead=plain('Patinated lead','24242a',.339,.882)
    velvet=plain('Blue-black enamel','0c0f1e',.472,.133,.197)
    b=shader(velvet)
    b.inputs['Emission Color'].default_value=(.00213,.00249,.00527,1)
    b.inputs['Emission Strength'].default_value=.88
    cylinder('Fields of sleep',ZERO,.989,.041,velvet,altar,256,(pi/2,0,0))
    for h,d,y,m in [(.981,.039,-.021,silver),(.914,.006,-.02,silver),(.963,.007,-.053,gilt),(.302,.009,-.054,silver),(.289,.004,-.055,gilt)]:
        hoop('Tracery',h,y,d,m)
    for j in range(48):
        a=tau*j/48
        def point(rad,offset=0,depth=-.033):
            return (rad*cos(a+offset),depth,rad*sin(a+offset))
        rod('Trefoil',[point(.872+.032*cos(3*b)+.037*cos(b),.051*sin(b)) for b in np.linspace(0,tau,33)],.0056,silver,altar,True)
        cylinder('Rivet',point(.952,0,-.056),.013,.011,gilt,altar,12,(pi/2,0,0))
        if j%2==0:
            rod('Mullion',[point(.304,-pi/48),point(.39,-.053),point(.832,-.001),point(.946)],.0036,lead,altar)
    # A bed of hand-cast glass. The dark half carries a very faint edge reflection.
    m,t,o=material('Ruby glass')
    x,z,y=node(t,'SeparateXYZ',Vector=coord(t)).outputs
    wall=noise(t,coord(t),12.134,6,.672)
    fine=noise(t,coord(t),163,4,.642)
    colour=mix(t,bias(t,wall,2.213,-.653,True),(.16,.0003,.0018),(1,.009,.018))
    lit=bias(t,add(t,mul(t,x,-.864),mul(t,z,.501)),139,.5,True)
    dist=add(t,mul(t,x,x),mul(t,z,z))
    rim=bias(t,dist,4.74,.591,True)
    col=vec(t,'SCALE',colour,mul(t,mul(t,lit,rim),bias(t,fine,.81,.834)))
    sh=node(t,'BsdfPrincipled',Base_Color='2c0d18',Metallic=.43,Roughness=.214,Coat_Weight=.261,
        Emission_Color=col,Emission_Strength=1.722)
    connect(t,sh.inputs['Normal'],node(t,'Bump',Height=wall,Distance=.013,Strength=.668).outputs[0])
    connect(t,o.inputs[0],sh.outputs[0])
    m.cycles.emission_sampling='NONE'
    cylinder('Crimson moon',(0,-.039,0),.286,.023,m,altar,192,(pi/2,0,0))
    for h in (.101,.211):
        hoop('Cut glass',h,-.052,.0018,lead)
    for j in range(19):
        a=j*tau/19
        rod('Came',[(h*cos(a-h*1.317),-.052,h*sin(a-h*1.317)) for h in np.linspace(.028,.29,22)],.0016,lead,altar)
    rng=random.Random(603)
    U=rng.uniform
    stars=[glow('Points of light',col,w) for col,w in [((.616,.704,1),2.779),((.739,.803,1),6.741),((1,.941,.799),18.31)]]
    v=[[] for _ in stars]
    f=[[] for _ in stars]
    for j in range(1326):
        h=sqrt(U(.11,.861))
        a=U(0,tau)
        worth=U(0,1)**4
        k=2 if j<28 else 1 if j<382 else 0
        w=(.001+.0021*worth)*(2.54 if k==2 else 1.7 if k else 1)
        x=h*cos(a)
        z=h*sin(a)
        i=len(v[k])
        ps=[(x+w*cos(q),-.041,z+w*sin(q)) for q in np.arange(6)*tau/6]
        v[k].extend(ps)
        f[k].append(tuple(range(i,i+6)))
        if j<12:
            cylinder('Star setting',(x,-.034,z),w*3,.009,silver,altar,16,(pi/2,0,0))
            for q in range(7):
                r=q*tau/7
                rod('Silver point',[(x,-.039,z),(x+w*6*cos(r),-.039,z+w*6*sin(r))],.0017,gilt,altar)
    for i in range(3):mesh('Stars',v[i],f[i],stars[i],altar)
    return stars

def pew(oak,walnut,brass):
    group('Carved bench | prototype')
    width=5.621
    x=width*.5
    box('Seat',(x,0,.479),(width,.416,.059),oak,.022)
    box('Sill',(x,.137,.406),(width,.048,.103),walnut,.006)
    box('Back',(x,-.224,.673),(width,.072,.512),oak,.014,rot=(.139,0,0))
    box('Capping',(x,-.259,.944),(width+.042,.134,.057),walnut,.019)
    box('Book rest',(x,-.335,.722),(width-.088,.158,.027),walnut,.006)
    box('Ledge',(x,-.401,.763),(width-.088,.026,.082),oak,.006)
    cylinder('Hand rail',(x,-.264,.976),.047,width+.051,oak,n=28,rot=(0,pi/2,0),lip=.009)
    for z in (.506,.866,.908):
        cylinder('Bead',(x,-.279,z),.013,width,walnut,n=12,rot=(0,pi/2,0))
    box('Seat support',(x,-.019,.237),(.058,.254,.462),walnut,.012)
    for j in range(14):
        for z in (.538,.859):
            box('Mortise',(width*(j+.5)/14,-.266,z),(.321,.051,.028),oak,.007)
        for q in (-1,1):
            box('Stile',(width*(j+.5)/14+q*.149,-.269,.706),(.021,.055,.309),walnut,.007)
    for p in (0,width):
        box('Foot',(p,-.028,.065),(.122,.619,.116),walnut,.021)
        box('High side',(p,-.039,.521),(.092,.481,.94),oak,.029)
        box('Rail end',(p,-.035,.994),(.134,.553,.068),walnut,.021)
        for y in (-.247,.162):
            cylinder('Corner',(p,y,.568),.081,1.031,oak,n=24,lip=.016)
            revolve('Capital',(p,y,1.041),[(.096,0),(.105,.018),(.105,.034),(.073,.043),(.064,.089),
                (.037,.116),(.061,.132),(.064,.156),(.056,.179),(.024,.197),(.022,.211),(0,.224)],walnut,n=16)
            for z in (.218,.279,.863,.926):
                cylinder('Turning',(p,y,z),.092,.039,walnut,n=24,lip=.011)
            cylinder('Inlay',(p,y,1.132),.055,.014,brass,n=36,lip=.003)
            for a in np.arange(10)*tau/10:
                rod('Flute',[(p+.081*cos(a),y+.081*sin(a),.317),(p+.081*cos(a),y+.081*sin(a),.834)],.008,walnut)
                rod('Acorn',[(p+.063*cos(a)*sin(b),y+.063*sin(a)*sin(b),1.196-.051*cos(b)) for b in np.linspace(.361,2.616,18)],.0049,oak)
        for s in (-1,1):
            # Each pointed arch has two separate raised mouldings.
            for w in (.111,.136):
                points=[(p+s*.048,-.039-w,.183),(p+s*.048,-.039-w,.668)]
                points.extend((p+s*.048,-.039+q*w,.668+1.761*w*(1-q*q)**.711) for q in np.linspace(-1,1,36))
                points.append((p+s*.048,-.039+w,.183))
                rod('Ogive',points,.009,walnut)
            rod('Quatrefoil',[(p+.049*s,-.039+.066*sin(a)*(.944+.257*cos(4*a)),.688+.069*cos(a)*(.944+.261*cos(4*a))) for a in np.linspace(0,tau,57)],.0081,brass,cyclic=True)
            for y in (-.124,.046):
                cylinder('Peg',(p+.057*s,y,.934),.011,.022,brass,n=18,rot=(0,pi/2,0))
            cylinder('Peg',(p+.071*s,.154,1.081),.013,.021,brass,n=16,rot=(0,pi/2,0))
    original=D.collections['Carved bench | prototype']
    group('05 | The congregation')
    S.collection.children.unlink(original)
    return original
