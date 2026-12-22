"""Street and river layers after cadastral relaxation."""
from anatomy import *
import fittings
def pave(a,b,skin):
    # One continuous curb ribbon. Subdivide before moving vertices; the old right-of-way is the topological guide.
    runs=[]
    for x,y,X,Y,band in old.W:
        n=int(math.ceil((X-x)/5.91))
        v=np.linspace(x,X,n+1)
        runs.append((np.stack((v,v*0+y),axis=1),np.stack((v,v*0+Y),axis=1),band))
    for V0,V1,band in runs:
        A=remap(V0);B=remap(V1)
        top=.134
        U=lambda p,z:np.r_[p,z]
        stone={'west':'8C8980','port':'625F58','east':'777570'}[band]
        for j in range(len(A)-1):
            C,E,F,G=U(A[j],top),U(A[j+1],top),U(B[j+1],top),U(B[j],top)
            skin.face([C,E,F,G],stone,24)
            skin.face([E,C,C-[0,0,.144],E-[0,0,.144]],'635E52',37)
            skin.face([G,F,F-[0,0,.144],G-[0,0,.144]],'635E52',37)
    # Narrow gas flame, tall frosted chimney and lead cap. All 3969 luminaires use mapped curb positions.
    lamps=np.asarray([q[:3] for q in old.L]);lamps[:,:2]=remap(lamps[:,:2])
    for i,(x,y,h) in enumerate(lamps):
        core=30 if i==0 else 5
        a.box((x,y,h*.5),(.088,.088,h),'262C28',6)
        a.box((x,y,h),(.274,.274,.447),'C3A05C',core)
        b.cyl((x,y,.39),.161,.78,'34302A',32)
        b.cyl((x,y,.126),.224,.248,'333434',32)
        b.cyl((x,y,.807),.169,.099,'72563A',39)
        b.cyl((x,y,h-.295),.184,.147,'413630',32)
        b.cyl((x,y,h+.311),.262,.063,IRON,32)
        b.cyl((x,y,h+.417),.063,.219,'746045',39)
        b.sphere((x,y,h+.549),.076,'786348',39,low=True)
        for k in (-1,1):
            for j in (-1,1):b.box((x+.144*k,y+.144*j,h),(.028,.028,.534),IRON,6)
    return lamps.astype('f4')
def ports(s,b,hearth):
    # The launch stair and south freight quay retain their independent circulation corridors.
    rng=random.Random(93873)
    for x in np.arange(-1450,1451,12.):
        for side in (-1,1):
            if min(abs(x-k) for k in BRIDGES)<14 or 140.<=x<=176.:continue
            y=river(x)+side*52.
            a=atan2(-.18+52/270*cos(x/270),1.)
            b.box((x,y,.177),(12.11/cos(a),.713,.351),'796F61',37,zrot(a))
            if x>585 and side==-1:
                b.cyl((x,y-.6,.44),.26,.87,'443F38',6)
                b.cyl((x,y-.6,.85),.39,.21,'443F38',6)
                if 530<x<925:continue
                for j in range(rng.randint(1,4)):
                    xx=x+rng.uniform(-4,4);h=rng.uniform(1.26,2.661)
                    s.box((xx,river(xx)-52+rng.uniform(-8.33,-3.81),h*.5),(rng.uniform(1.99,3.81),2.15,h),'644A37',33,zrot(a+rng.uniform(-.11,.13)))
    fittings.gashouse(s,hearth)
    hearth.extend([(913,-453,50,1.45),(960,-455,62,1.65)])
    # Haze fringe remains uncounted. Very distant rooftop stock is articulated in rising and falling groups.
    for n in range(2700):
        x=rng.uniform(-3100,3100);y=rng.uniform(-2160,2320)
        if -1605<x<1605 and -1145<y<1080 or abs(y-river(x))<79:continue
        h=rng.uniform(12.,33.)*(1.+.23*sin(x*.014)*cos(y*.027))
        w,d=rng.uniform(16,67),rng.uniform(24,61)
        s.box((x,y,h*.5),(w,d,h),rng.choice(('4B453F','63564A','564943')),22.04,zrot(.233*sin(x*.008)))
        if n%5==0:s.box((x,y,h+1.1),(2.,1.9,9.35),'41362C',35)

