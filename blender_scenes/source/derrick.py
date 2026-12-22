"""Dock-side steam crane. The paid-out line drives the head sheave and the winch."""
from harbour import *
from people import walker
import json

def girder(name,a,b,width,depth,m,parent):
    v=Vector(b)-Vector(a)
    part=box(name,Vector(a)+v*.5,(width,depth,v.length+.027),m,.006,parent)
    part.rotation_euler=v.to_track_quat('Z','Y').to_euler()
    return part

def crane():
    base=Vector((-5.011,19.806,2.394))
    pin=obj('Turntable',p=base)
    paint=metal('Weathered Prussian blue','202e36',.404,.642)
    yaxis=(pi/2,0,0)
    for h,r,t,m in [(.218,1.713,.431,iron),(.451,1.749,.142,steel),(.572,1.684,.196,iron),(.688,1.763,.071,brass)]:
        cylinder('Pedestal',tuple(base+Vector((0,0,h))),r,t,m,n=128,lip=.024)
    for i in range(46):
        a=tau*i/46
        cylinder('Rim bolt',(base.x+1.626*cos(a),base.y+1.626*sin(a),base.z+.728),.051,.066,steel,n=6)
    box('Bed',(-.403,0,.887),(4.307,2.918,.342),paint,.056,pin)
    box('Foot tread',(-.381,0,1.064),(4.491,3.067,.046),wood,.021,pin)
    boiler=obj('Donkey boiler',p=(-1.644,.096,1.091),parent=pin)
    cylinder('Firebox',(0,0,.697),.668,1.39,iron,boiler,70,lip=.061)
    revolve('Boiler',ZERO,[(.698,1.258),(.707,1.434),(.642,1.451),(.642,2.782),(.606,2.865),(.23,3.068),(.183,3.16)],paint,boiler,80)
    for h in (.356,.533,1.253,1.413,1.678,2.798):
        r=.717 if h<1.5 else .672
        cylinder('Binding',(0,0,h),r,.049,steel,boiler,68,lip=.009)
        for a in np.arange(24)*tau/24:
            cylinder('Stud',(r*cos(a),r*sin(a),h),.017,.063,iron,boiler,10,lip=.009)
    cylinder('Short chimney',(0,0,3.742),.211,1.473,iron,boiler,48)
    cylinder('Cowl',(0,0,4.431),.279,.126,iron,boiler,48)
    plume(boiler,(0,0,4.474),2.891,.398,3.239)
    rod('Valve exhaust',[(-.472,-.234,2.354),(-.723,-.271,2.354),(-.797,-.272,2.443),(-.797,-.272,2.813)],.059,brass,boiler)
    cylinder('Safety cap',(-.797,-.272,2.789),.109,.106,steel,boiler,24)
    jet=plume(boiler,(-.797,-.272,2.869),2.712,.261,3.64,True)
    t=jet.data.materials[0].node_tree
    v=next(n for n in t.nodes if n.type=='PRINCIPLED_VOLUME')
    d=v.inputs['Density']
    x=next(n for n in t.nodes if n.type=='SEPXYZ').outputs[0]
    age=add(t,animated(t,0,(S.frame_end-1)/24),mul(t,x,.261/2.712))
    gate=mul(t,bias(t,age,5.38,-12.491,True),bias(t,age,-3.45,14.943,True))
    connect(t,d,mul(t,d.links[0].from_socket,gate))
    fire=glow('Beneath the grate',(1,.168,.018),6.51)
    t=fire.node_tree
    sparks=noise(t,vec(t,'ADD',coord(t),xyz(t,0,0,animated(t,0,-2.914))),5.41,3,.71,.24)
    connect(t,t.nodes.get('Emission').inputs['Strength'],bias(t,sparks,11.437,-1.678))
    box('Fire door',(0,-.658,.731),(.597,.169,.479),rust,.048,boiler)
    box('Grate',(0,-.748,.731),(.463,.024,.301),fire,.012,boiler)
    for j in range(4):
        box('Tuyere',(0,-.769,.597+j*.089),(.499,.041,.038),iron,.007,boiler,(.136,0,0))
    for x in (-.256,-.074,.113,.263):
        box('Bar',(x,-.786,.743),(.018,.026,.398),iron,.006,boiler)
    for h in (.601,.912):cylinder('Hinge',(-.291,-.761,h),.042,.107,steel,boiler,16)
    l=light('Firebox',(0,-.817,.651),(1,.263,.07),48,.198,parent=boiler)
    l.visible_glossy=False
    for f in shutter_frames():key(l.data,'energy',37+4.739*sin(.341*f)+6.263*cos(.663*f)+2.101*sin(1.26*f),f)
    for z in (1.492,2.213):
        rod('Steam pipe',[(0,-.59,z),(.371,-.695,z),(.584,-.63,z-.081),(.768,-.621,z-.161),(.817,-.579,z-.206),(.837+.106*(z-1.492),-.526,.941)],.054,brass,boiler)
        cylinder('Socket',(0,-.618,z),.106,.138,steel,boiler,16,yaxis)
    cylinder('Valve chest',(.837,-.526,1.094),.132,.482,iron,boiler,24)
    for s in (-1,1):
        for x in (-2.549,-1.13,-.119,1.587):
            cylinder('Rail',(x,s*1.461,1.581),.039,1.143,iron,pin,24)
        for h in (1.612,2.127):
            rod('Stanchion',[(-2.549,s*1.461,h),(1.674,s*1.461,h)],.036,iron,pin)
    # Raised bearing frames and the lattice boom.
    start=Vector((.852,0,1.835))
    top=Vector((8.723,0,8.287))
    throat=Vector((-.472,0,5.141))
    up=Vector((0,1,0)).cross(top-start).normalized()
    def rail(v,s,q):
        return start.lerp(top,v)+Vector((0,s*(.781-.596*v),0))+q*up*(.373-.204*v)
    for s in (-1,1):
        girder('King post',(-1.086,s*1.092,1.122),(-.462,s*.358,5.141),.136,.163,paint,pin)
        girder('Stay',(.859,s*.858,1.096),(-.462,s*.358,5.141),.11,.142,paint,pin)
        for q in (-1,1):
            girder('Chord',rail(0,s,q),rail(1,s,q),.097,.094,paint,pin)
            for i in range(13):
                p=rail(i/12,s,q)
                if i<12:
                    girder('Lattice',p,rail((i+1)/12,s,-q),.052,.051,iron,pin)
                    if s==1:girder('Cross tie',p,rail((i+1)/12,-s,q),.036,.042,iron,pin)
                cylinder('Boss',p,.049,.132,steel,pin,12,yaxis,.005)
        for k in range(2):
            offset=(k-.5)*.092
            rod('Purchase',[(1.316,s*1.038,1.137),(-.427,s*(.382+offset),5.286),
                         (8.679,s*(.226+offset),8.474)],.027,steel,pin)
        box('Cheek',(.663,s*.95,1.554),(.943,.128,1.1),paint,.046,pin)
        cylinder('Pin',(.799,s*1.004,1.771),.177,.246,steel,pin,48,yaxis,.02)
    cable=plain('Wire rope','393634',.362,.774)
    def hoist(name,p,r):
        rim=obj(name,p=p,parent=pin)
        for k in (-1,1):cylinder('Cheek plate',(0,k*.113,0),r+.041,.048,iron,rim,64,yaxis,.009)
        cylinder('Wire drum',ZERO,r,.233,cable,rim,80,yaxis,.012)
        for j in range(12):
            a=j*tau/12
            cylinder('Nut',(.83*r*cos(a),0,.83*r*sin(a)),.027,.309,brass,rim,8,yaxis,.004)
        cylinder('Hub',ZERO,r*.41,.699,steel,rim,40,yaxis,.013)
        return rim
    head=hoist('Crown wheel',top,.311)
    guide=hoist('Lead sheave',throat,.241)
    drumpos=Vector((-.159,0,1.968))
    drum=hoist('Main winch',drumpos,.626)
    rod('Upper cable',[drumpos+Vector((-.626,0,0)),throat+Vector((-.242,0,0)),throat+Vector((-.168,0,.198)),
                     throat+Vector((-.081,0,.229)),top+Vector((-.102,0,.297))],.026,cable,pin)
    for s in (-1,1):
        wheel=obj('Spur wheel',parent=drum,p=(0,s*.517,0))
        revolve('Cast rim',ZERO,[(.441,-.083),(.547,-.083),(.547,.083),(.441,.083),(.441,-.083)],iron,wheel,72,yaxis)
        for j in range(32):
            a=tau*j/32
            box('Tooth',(.561*cos(a),0,.561*sin(a)),(.062,.137,.053),steel,.007,wheel,(0,-a,0))
        for j in range(4):box('Spoke',ZERO,(1.032,.076,.058),paint,.014,wheel,(0,j*pi/4,0))
    # The slings go right round two skids and converge below the lifting hook.
    hook=obj('Swivel')
    chest(hook,(0,0,-1.716),0,'TEA',1.52)
    for s in (-1,1):
        for x in (-.723,.723):
            rod('Sling',[(0,0,-.096),(x,.927*s,-.928),(x,.927*s,-2.533),(x,0,-2.533)],.028,cord,hook)
    for k,h in enumerate([0,.102,.201]):
        rod('Shackle',[(.073*cos(a)*(1-k%2),.073*cos(a)*(k%2),.104*sin(a)+h) for a in np.linspace(0,tau,31)],.025,steel,hook,True)
    fall=rod('Hoisting line',[ZERO,ZERO],.029,cable)
    records=[]
    for f in shutter_frames():
        t=(f-1)/24
        u=(f-1)/(S.frame_end-1)
        move=.5+.5*math.tanh(4.051*(u-.491))
        slew=.5+.5*math.tanh(6.913*(u-.796))
        yaw=-.248+.561*slew
        key(pin,'rotation_euler',(0,0,yaw),f)
        pivot=base+Matrix.Rotation(yaw,3,'Z')@(top+Vector((.311,0,0)))
        # Rotate about the suspension point. Allow lag as slewing begins.
        arc=Euler((-.022*sin(2.064*t)-.087*sin(5.99*(u-.531))*exp(-((u-.757)/.18)**2),
            .018*sin(1.616*t-.071),yaw*.619+.114*sin(t*1.123)))
        point=pivot+arc.to_matrix()@Vector((0,0,-(6.469-4.018*move)))
        key(hook,'location',point,f)
        key(hook,'rotation_euler',arc,f)
        tip=point+arc.to_matrix()@Vector((0,0,.24))
        for p,q in zip(fall.data.splines[0].points,[pivot,tip]):key(p,'co',(*q,1),f)
        takeup=(6.469-.24)-(tip-pivot).length
        for wheel,r in [(drum,.626),(guide,.241),(head,.311)]:
            key(wheel,'rotation_euler',(0,-takeup/r,0),f)
        records.append((f,round(yaw,6),round(takeup,6),*[round(k,6) for k in point]))
    (root/'checks/M_hoist.json').write_text(json.dumps(records))
    tender=walker('Steam man',(-.513,-1.091,1.088),0,0,.132,coat='433731',hat='cap',stoop=.092,work=True,glance=.351,offer='lever')
    tender.parent=pin
    return hook
