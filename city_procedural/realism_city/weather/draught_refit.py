"""Original Backlund weather module (staging). Z-up metres; seconds = source clock.
The host calls fixed(), mesh(), moving(), move_mesh(), billboards() and optionally
camera(). No rendering, files, multiprocessing or global patches inside this module.
"""
from functools import lru_cache
import math,random
import numpy as np
from coal import Shapes,rgb,xrot,yrot,zrot
import bk_eastyard as old
E=np.array([151.5,271.,0.])
H=np.array([-401.,343.,0.])
TAU=2*math.pi
YLINES=np.array([11.77,16.51,31.117,35.51])
BLANK=np.empty((0,10),'f4')
CLOTH=('735644','B5AF9A','908C7A','6D7572','B0A58A','917962','575A4B')
def vec(*p):return np.stack(np.broadcast_arrays(*p),-1)
def unit(v):return v/np.maximum(1.e-12,np.linalg.norm(v,axis=-1,keepdims=True))
def sm(lo,hi,x):
    w=np.clip((x-lo)/(hi-lo),0.,1.)
    return w*w*(3.-2.*w)
def mix(a,b,f):return np.asarray(a)+(np.asarray(b)-a)*f
def bell(x):return np.exp(-x*x)
def quad(p,col,m=31,n=None,rev=False,wrap=False):
    if n is None:
        u=np.roll(p,-1,-2)-np.roll(p,1,-2) if wrap else np.gradient(p,axis=-2)
        v=np.gradient(p,axis=-3)
        n=unit(np.cross(u,v))
    a=np.empty((*p.shape[:-1],10),'f4')
    a[...,:3]=p;a[...,3:6]=-n if rev else n
    a[...,6:9]=np.clip(col,.003,.999);a[...,9]=m
    if wrap:a=np.concatenate([a,a[...,:1,:]],-2)
    A=a[...,:-1,:-1,:];B=a[...,:-1,1:,:];C=a[...,1:,1:,:];D=a[...,1:,:-1,:]
    q=np.empty((*A.shape[:-1],6,10),'f4')
    for j,r in enumerate((A,D,C,A,C,B) if rev else (A,B,C,A,C,D)):q[...,j,:]=r
    return q.reshape(-1,10)
def ropes(k,u):
    k=np.asarray(k);u=np.asarray(u)
    return E+vec(-9.65+19.3*u,YLINES[k]+.326*np.sin(u*4.7+k),5.763+1.82*(k%2)-(.802+.111*k)*np.sin(np.pi*u))
def descriptors():
    rng=random.Random(3610)
    for k in range(4):
        for j in range(12):
            u=.039+j*.078;ww=rng.uniform(.036,.068);height=rng.uniform(.581,1.529)
            yield k,j,u,ww,height,rng.choice(CLOTH)
GARMENTS=tuple(descriptors())
@lru_cache(1)
def old_masks():
    """Match every old pinned panel by its three vertices, and all old lines
    and mending tabs by their 16 instance channels. No spatial cut, no source mutation."""
    parts,surface=old.make();test=Shapes();want=[]
    for k in range(4):
        r=ropes(k,np.arange(22)/21.)
        for a,b in zip(r,r[1:]):test.line(a,b,.015,'70543E',1,True)
    for k,j,u,ww,h,col in GARMENTS:
        def cloth(i,d):
            p=ropes(k,u+i/6*ww).copy()
            p[1]+=-.07*d*h+.096*math.sin(i*3.2+j*.86)*d
            p[2]+=-d*h+.063*d*math.sin(i*2.37)
            return p
        for i in range(6):
            a,b,c,d=cloth(i,0),cloth(i,1),cloth(i+1,1),cloth(i+1,0)
            want.extend([(a,b,c),(a,c,d)])
        if j%4==1:
            p=ropes(k,u+.017)-[0.,.07*h*.62+.107,h*.62]
            test.box(p,[.201,.018,.223],'655D4F',10)
    def key(p):
        a=np.ascontiguousarray(p,dtype='f4').copy()
        a[a==0]=0.
        return a.reshape(len(a),-1).view(np.dtype((np.void,4*a.size//len(a)))).ravel()
    candidates=test.freeze()[0]
    fixed_mask=np.isin(key(np.round(parts[0],6)),key(np.round(candidates,6)))
    raw_mask=np.isin(key(surface.reshape(-1,3,10)[:,:,:3]),key(np.asarray(want)))
    matched=int(fixed_mask.sum()),int(raw_mask.sum())
    if matched!=(96,576):raise RuntimeError('Unexpected East-yard version: exact match '+str(matched))
    return fixed_mask,raw_mask
@lru_cache(1)
def kept():
    orig,raw=old.make()
    fixed_mask,raw_mask=old_masks()
    return [orig[0][~fixed_mask],*orig[1:]],raw.reshape(-1,3,10)[~raw_mask].reshape(-1,10)
@lru_cache(2)
def cloth_index(far=False):
    k,j,u,w,height,col=zip(*GARMENTS)
    def layout(v):return np.asarray(v)[:,None,None]
    K=layout(k);J=layout(j);top=layout(u);W=layout(w);L=layout(height)
    dye=np.array([rgb(c) for c in col])[:,None,None,:]
    x=np.array([0.,.029,.071,.157,.261,.379,.5,.615,.736,.829,.928,.972,1.]) if not far else np.linspace(0.,1.,6)
    d=np.array([0.,.042,.131,.251,.364,.477,.581,.682,.783,.888,.953,.983,1.]) if not far else np.linspace(0.,1.,4)
    q=x[None,None,:];v=d[None,:,None]
    mass=layout([(.97,.71,1.21,.87,1.08,.62,1.29)[CLOTH.index(c)] for c in col])
    topedge=ropes(K,top+W*q)
    pattern=J*.819+K*2.412
    end=.031*np.sin(q*7.71+pattern)+.018*np.cos(q*14.92+1.3*pattern)
    lengths=L+end
    A=np.array([.162,.222,.089,.117])[K]
    tint=dye*(.963+.031*np.sin(38.*q+pattern)+.024*np.sin(14.*v+.63*pattern))[...,None]
    tint*=1.-.166*sm(.769,.991,v)[...,None]*(.39+.41*mass[...,None])
    tint*=1.-.161*((q<.042)|(q>.957)|(v>.976))[...,None]
    sel=((J+2*K)%5==1)&(q>.032)&(q<.167)
    tint=mix(tint,[.411,.218,.14],.63*sel[...,None])
    # Old rigid patches become part of the deforming panel.
    darn=((J%4)==1)&(abs((q*W-.017)*19.3)<.112)&(abs((v-.62)*L)<.132)
    tint=mix(tint,[.396,.359,.309],.79*darn[...,None])
    return K,J,W,mass,q,v,topedge,lengths,A,pattern,tint
def cloth_grid(t,far=False):
    k,j,w,mass,q,v,p,L,amp,seed,tint=cloth_index(far)
    x=p[...,0]-E[0]
    phase=t-49.671-.031*x-np.array([.162,.0,.459,.299])[k]
    # Temporal advection plus an attenuating low-frequency response and a distinct
    # damped hem mode. Delays are gradual along the warp, longer for heavy cloth.
    lag=(.184+.132*mass)*v**1.431
    a=phase-lag
    wave=bell((a+.211)/.386)-.696*bell((a-.317)/.278)+.326*bell((a-.767)/.337)
    slow=.283*np.sin(2.346*a+.344*k-.171*x)+.143*np.sin(3.293*a+seed*.721)
    tail=.132*np.sin((5.67+1.46/mass)*a+.759*seed)*np.exp(-.46*abs(a-.276))
    side=.81+.17*np.cos(q*2.14+seed)+.13*sm(-1.,6.,x)
    push=amp*(wave+slow+tail+.266)*side/(.49+.58*mass)
    fold=.047*np.sin(16.64*q+seed+.32*v)+.024*np.sin(33.86*q+.634*seed-.225*v)
    flutter=.011*np.sin(11.54*q+7.34*a/mass+seed+3.131*v)*v**2.16
    Y=(.113+.887*v)*fold+push*v**1.266+flutter
    Y-=Y[:,:1,:]
    X=.036*push*v+.023*(.5-q)*v*np.sin(seed+1.82*a)+.014*np.sin(3.842*v+seed+q)*v
    # Solve each downward warp segment at its true rest length.
    l=np.diff(v,axis=1)*L
    dx=np.diff(X,axis=1);dy=np.diff(Y,axis=1)
    scale=np.minimum(1.,.827*l/np.maximum(1.e-9,np.hypot(dx,dy)))
    dx*=scale;dy*=scale;dz=-np.sqrt(np.maximum(1.e-10,l*l-dx*dx-dy*dy))
    move=vec(dx,dy,dz)
    grid=np.concatenate([p,p+np.cumsum(move,axis=1)],axis=1)
    if not far:
        # Hold weft lengths around the resting pleat. Take up gathering across
        # each panel, not at a single edge. Preserving the top row is exact.
        fy=.887*v*fold
        fz=-np.sqrt(np.maximum(1.e-10,l*l-np.square(np.diff(fy,axis=1))))
        ref=np.concatenate([p,p+np.cumsum(vec(dx*0.,np.diff(fy,axis=1),fz),axis=1)],axis=1)
        width2=np.sum(np.square(np.diff(ref,axis=2)),axis=-1)
        xmin2=.164*np.square(np.diff(p[...,0],axis=2))
        for _ in range(4):
            edge=np.diff(grid,axis=2)
            def folded(value):
                shift=np.cumsum(value,axis=2)
                shift=np.concatenate([shift[:,:,:1]*0.,shift],2)
                return shift-np.mean(shift,axis=2,keepdims=True)
            planar=width2-np.square(edge[...,2])
            limit=np.sqrt(np.maximum(.003*width2,planar-xmin2))
            eps=.125*limit;over=np.abs(edge[...,1])-limit
            trim=np.where(over>=eps,over,np.square(np.maximum(0.,over+eps))/(4.*eps))
            actual=edge[...,1]-np.sign(edge[...,1])*trim
            target=np.sqrt(np.maximum(xmin2,planar-np.square(actual)))
            X+=.943*folded(target-edge[...,0])
            Y+=.943*folded(actual-edge[...,1])
            dx=np.diff(X,axis=1);dy=np.diff(Y,axis=1)
            weight=np.minimum(1.,.923*l/np.maximum(1.e-9,np.hypot(dx,dy)))
            dx*=weight;dy*=weight
            dz=-np.sqrt(np.maximum(1.e-10,l*l-dx*dx-dy*dy))
            grid[:,1:]=p+np.cumsum(vec(dx,dy,dz),axis=1)
    return grid,tint
def linens(t,far=False):
    g,c=cloth_grid(t,far)
    main=quad(g,c,31,rev=True)
    if far:return main
    wet=g[:,-1:,:,:];lift=unit(g[:,-2:-1,:,:]-wet)
    one=wet+lift*.009+[0.,-.005,.0]
    two=wet+lift*.019+[0.,-.003,.0]
    trim=np.concatenate([wet,one,two],1)
    return np.concatenate([main,quad(trim,c[:,-1:,:,:]*.955,31)])
# Staging remains separate from the existing hall; the garden module supplies
# only the living tips on the already modelled topiary and two sheltered pots.
@lru_cache(1)
def garden():
    rng=np.random.default_rng(411728)
    U=rng.uniform
    roots=[];height=[];light=[];side=[]
    for sign in (-1.,1.):
        # Pre-existing hedge y=-17.981 +/- 3.955, crown height .837.
        # The two root clusters favour the passage-facing edge but stay clear of iron.
        for n,cy in [(41,-20.17),(41,-16.132)]:
            x=sign*(4.486+U(-.282,.253,n))
            y=cy+U(-1.67,1.67,n)
            roots.append(H+vec(x,y,U(.724,.775,n)))
            height.append(U(.222,.436,n))
            light.append(.62+.35*sm(-14.,-21.6,y))
            side.append(np.full(n,sign))
        n=17
        angle=U(0.,TAU,n);r=U(.04,.174,n)
        roots.append(H+vec(3.431*sign+np.cos(angle)*r,-1.317+np.sin(angle)*r,1.949))
        height.append(U(.423,.81,n))
        light.append(U(.083,.14,n))
        side.append(np.full(n,sign))
    anchor=np.concatenate(roots);n=len(anchor)
    size=np.concatenate(height)
    exposure=np.concatenate(light)
    sg=np.concatenate(side)
    phi=U(.0,TAU,n);tone=U(.0,1.,n)
    axis=unit(vec(np.cos(phi)*.421-.163*sg,np.sin(phi)*.516,1.))
    lateral=unit(vec(np.sin(phi),-np.cos(phi),.17))
    rest=size[:,None]*axis
    # Each leaf is attached to a real stem joint, with its own rotation and mass.
    b=np.repeat(np.arange(n),8)
    node=np.tile([2,2,3,3,4,4,5,5],n)
    a=phi[b]+node*2.394+np.arange(len(b))*3.088+U(-.25,.218,len(b))
    S=U(.045,.117,len(b))*(1.-.231*sm(.8,1.,exposure[b]))
    blade=unit(vec(np.cos(a),np.sin(a),U(-.36,.891,len(b))))
    across=unit(vec(-np.sin(a),np.cos(a),U(-.269,.318,len(b))))
    base=mix([.138,.209,.103],[.322,.391,.169],np.clip(.39*tone[b]+U(-.19,.57,len(b)),0.,1.)[:,None])
    base*=1.+U(-.12,.13,(len(b),1))
    tick=U(3.17,6.432,len(b));shift=U(.0,TAU,len(b))
    return anchor,rest,lateral,exposure,phi,b,node,S,blade,across,base,tick,shift
def branch_grid(t):
    anchor,rest,lateral,exposure,phi,b,node,length,blade,across,green,tick,shift=garden()
    u=np.array([0.,.18,.411,.633,.827,1.])[None,:]
    x,y,z=anchor.T
    # Low-frequency branch bend, then transmitted small tip flutter. Turbulence
    # advects through the hedge before the portico load subsides in its wind shadow.
    w=t-26.522-.048*(x-H[0])+.071*(y-322.)
    pressure=.364+.68*bell((w+.371)/.421)-.57*bell((w-.253)/.36)+.363*bell((w-.994)/.289)
    pressure+=.112*np.sin(3.139*w+phi)+.081*np.sin(4.452*w-.376*phi)
    leverage=np.linalg.norm(rest,axis=1)
    d=.192*exposure*pressure*leverage
    fields=vec(-d,.371*d,-.037*d)
    sway=u**1.79
    p=anchor[:,None]+rest[:,None]*u[:,:,None]+fields[:,None]*sway[:,:,None]
    p+=.037*(leverage[:,None]*np.sin(u*math.pi))[...,None]*lateral[:,None]
    # Return to the unstrained segment lengths while keeping heel coordinates exact.
    lengths=np.diff(u,axis=1)*leverage[:,None]
    p[:,1:]=p[:,:1]+np.cumsum(unit(np.diff(p,axis=1))*lengths[:,:,None],axis=1)
    start=p[b,node]
    jitter=(.183*np.sin(w[b]*tick+shift)+.057*np.sin(8.7*w[b]-.458*shift))*exposure[b]
    local=unit(blade+vec(-.124*pressure[b]*exposure[b],.112*jitter,jitter))
    tip=start+local*length[:,None]
    up=unit(np.cross(local,across))
    # Reverse normals only when the lamina is on its back.
    up*=np.where(up[:,2:3]<0.,-1.,1.)
    r=np.array([0.,.441,.746,1.])[None,:]
    centre=start[:,None]+r[...,None]*(tip-start)[:,None]
    centre[:,:,2]+=length[:,None]*(.147*np.sin(r*np.pi)-.061*r*r)
    off=length[:,None]*np.array([.027,.249,.182,.019])
    tilt=across[:,None]+up[:,None]*jitter[:,None,None]*r[...,None]
    width=off[...,None]*tilt
    surface=np.stack([centre-width,centre+width],2)
    return p,surface
def foliage(t):
    p,L=branch_grid(t)
    n=len(p)
    # A tapered tube is attached to every moving branch from heel to terminal bud.
    tx=unit(np.gradient(p,axis=1))
    q=unit(np.cross(tx,np.array([1.,0.,.0])));w=np.cross(tx,q)
    a=np.arange(4)*TAU/4.
    normal=q[:,:,None]*np.cos(a)[None,None,:,None]+w[:,:,None]*np.sin(a)[None,None,:,None]
    diam=np.array([.0095,.0087,.007,.0058,.0039,.0018])[None,:,None,None]
    wood=quad(p[:,:,None]+normal*diam,[.229,.182,.127],33,normal,wrap=True)
    c=garden()[-3][:,None,None,:]*np.array([.65,.936,1.07,1.138])[None,:,None,None]
    c=c*np.array([.881,1.026])[None,None,:,None]
    nn=unit(np.cross(np.gradient(L,axis=2),np.gradient(L,axis=1)))
    nn*=np.where(nn[:,:,:,2:3]<0.,-1.,1.)
    leaves=quad(L,c,31,nn)
    return np.concatenate([wood,leaves])

# A metal collector fits beneath the south lip of the physical wash-house roof.
# Its actual join is 0.077 m south of the timber face. Gravity and impact agree.
SPILL=E+np.array([-3.032,22.873,3.327])
PAVE=.139
GRAV=9.81
V0=.046
FLIGHT=(math.sqrt(V0*V0+2.*GRAV*(SPILL[2]-PAVE))-V0)/GRAV
RAIN_DRIFT=np.array([-.041,.017,.0])
HIT=SPILL+RAIN_DRIFT*FLIGHT**2
HIT[2]=PAVE
@lru_cache(1)
def gutter():
    # Open half-round sheet, rolled lips, and a cut into the drop throat.
    # Two side sections bridge the spout; the underside is deliberately open.
    left,drain,right=-6.84,-3.032,-1.852
    xs=np.array([left,-6.617,-6.035,-5.484,-4.76,-4.048,-3.58,drain-.019,drain+.019,-2.343,right])
    aa=np.array([-.136,.0,.267,.523,.785,1.047,1.259,1.571,1.883,2.094,2.356,2.618,2.875,np.pi,np.pi+.136])
    sheets=[]
    for radius,base,inner in [(.057,[.233,.244,.231],False),(.0538,[.175,.211,.209],True)]:
        x=xs[:,None];a=aa[None,:]
        d=.002*bell((x+4.182)/.24)*np.sin(3.217*a)
        p=E+vec(x,22.916+(radius+d)*np.cos(a),3.422+.012*np.abs(x-drain)-(radius+d)*np.sin(a))
        # Opposite face normals on opposite sides of the sheet.
        c=np.array(base)*(.98+.127*np.sin(5.02*x+.81*a)+.069*np.cos(1.68*x+3.92*a))[...,None]
        faces=quad(p,c,32,rev=not inner).reshape(len(xs)-1,len(aa)-1,6,10)
        sel=np.ones(faces.shape[:2],bool)
        sel[7,6:8]=False
        sheets.append(faces[sel].reshape(-1,10))
    return np.concatenate(sheets)
def lip(s):
    # A short, weathered half-round gutter with clamps, a damaged joint, and an outlet.
    for a,b in [(-6.84,-3.032),(-3.032,-1.852)]:
        for y in (22.859,22.973):
            s.line(E+[a,y,3.43+.012*abs(a+3.032)],E+[b,y,3.43+.012*abs(b+3.032)],.0058,'635E51',32)
    for x in (-6.64,-5.37,-4.36,-3.04,-2.43,-1.937):
        z=3.422+.012*abs(x+3.032)
        s.line(E+[x,22.915,z],E+[x,23.12,3.523],.014,'5D5A4D',32)
        s.loop(E+[x,22.916,z],.059,.009,'73624B',32,yrot(np.pi/2),10)
    s.line(SPILL,SPILL+[.0,.043,.041],.024,'534736',32)
    s.cyl(SPILL,.025,.011,'37322E',32)
    s.loop(SPILL,.026,.004,'79654C',32,n=11)
@lru_cache(1)
def events():
    rng=np.random.default_rng(78121)
    # Deterministic non-periodic collection intervals; each bead grows, then releases.
    return np.r_[35.,35.+np.cumsum(rng.uniform(.211,.524,112))]
def drop(t):
    return SPILL+RAIN_DRIFT*t*t-np.array([.0,.0,V0*t+.5*GRAV*t*t])
def drops(s,t):
    times=events();u=t-times
    for sec in u[(u>=0.)&(u<FLIGHT)]:
        p=drop(sec);vertical=V0+GRAV*sec
        half=min(.028,.007+.0039*vertical,max(.001,p[2]-PAVE))
        s.sphere(p,(.0058,.0058,half),'979992',12,low=True)
    nxt=times[times>t]
    if len(nxt):
        wet=sm(.207,.0,nxt[0]-t)
        r=.0028+.0061*wet
        s.sphere(SPILL-[0.,0.,r*.69],(r,r,1.46*r),'92978F',12,low=True)
def rain_puddle(t):
    # Four advancing capillary ridges displace one continuous pool, not additive rings.
    u=t-events()-FLIGHT
    age=u[(u>0.)&(u<.781)]
    a=np.arange(42)[None,:]*TAU/42.
    f=np.linspace(.008,1.,38)[:,None]
    extent=.384+.036*np.sin(3.*a+.14)+.029*np.sin(7.*a-1.76)
    x=f*extent*np.cos(a);y=f*extent*np.sin(a)*.637
    r=np.hypot(x,y)
    dz=np.zeros_like(r);wet=np.zeros_like(r)
    for dt in age:
        front=.427*dt**.779
        q=r-front;strength=sm(.0,.035,dt)*sm(.781,.218,dt)*sm(.361,.195,r)
        dz+=strength*.0032*bell(q/.063)*np.cos(q*94.)
        wet+=.103*strength*bell(q/.019)
    # Capillary fringe takes the 3.9 x 6.9 joints/metre of the actual paving.
    qy=(HIT[1]+y)*6.9;qx=(HIT[0]+x)*3.9+.5*np.mod(np.floor(qy),2.)
    groove=bell(np.minimum(abs(qy-np.rint(qy))/.135,abs(qx-np.rint(qx))/.085))
    rim=sm(.697,.892,f)
    z=dz+PAVE-.003*rim-.0054*sm(.821,.954,f)+.0039*groove*rim*(1.-sm(.953,1.,f))
    pts=vec(HIT[0]+x,HIT[1]+y,z)
    bed=np.array([.212,.211,.196])+.012*np.cos(4.*a)[...,None]+wet[...,None]
    bed=mix(bed,np.array([.223,.198,.181]),rim[...,None])
    bed*=1.-.131*(groove*rim)[...,None]
    # Polar UVs grow outward; angular x radial points down, so wind the face up.
    ring=quad(pts,bed,13,rev=True,wrap=True)
    bands=ring.reshape(len(f)-1,len(a[0]),6,10)
    bands[f[1:,0]>.835,...,9]=19.
    base=bands[0,:,0]
    centre=np.broadcast_to(np.r_[HIT,0.,0.,1.,np.mean(bed[0],axis=0),13.],base.shape).astype('f4')
    centre[:,2]=base[:,2].mean()
    fan=np.stack((centre,base,np.roll(base,-1,axis=0)),1).reshape(-1,10)
    return np.concatenate([ring,fan])
@lru_cache(1)
def anchors():
    s=Shapes()
    for k in range(4):
        # Include all upper fold knots in the tension path for exact fastening.
        q=cloth_index()[4].ravel()
        knots=np.unique(np.r_[.0,1.,np.concatenate([u+w*q for i,j,u,w,h,c in GARMENTS if i==k])])
        cord=ropes(k,knots)
        for a,b in zip(cord,cord[1:]):
            s.line(a,b,.0118,'674C34',1)
        for side in (-1.,1.):
            p=cord[0 if side<0. else -1]
            # A short hook rises to the underside of the floor or the gallery rail.
            z=6.107 if k%2==0 else 7.181
            iron=np.array([E[0]+side*9.647,p[1],z])
            s.line(p,iron,.022,'423C36',6)
            s.cyl(iron,.039,.075,'41382D',6)
            s.loop(p,.036,.009,'605145',6,yrot(np.pi/2),9)
    for k,j,u,w,h,c in GARMENTS:
        for inward,sign in ((.071,-1.),(.928,1.)):
            p=ropes(k,u+w*inward)
            # Classic split wooden laundry pegs (two jaws, spring barrel and pivot).
            for jaw in (-1.,1.):
                delta=np.array([0.,.013*jaw,.0])
                s.box(p+delta+[.0,.0,.018],[.019,.013,.103],'927759',33,xrot(-.113*jaw)@yrot(sign*.063))
            s.cyl(p+[0.,.0,.024],.009,.024,'88765E',32,yrot(np.pi/2))
    # Under-portico twigs have their own pots; the bright lane uses existing beds.
    for sign in (-1.,1.):
        center=H+[sign*3.431,-1.317,1.445]
        for z,r,h,col,m in [(.039,.243,.079,'8B7860',37),(.194,.202,.247,'6A5A47',37),
                          (.329,.244,.06,'A18A6E',37),(.416,.246,.139,'796B59',37),
                          (.506,.271,.053,'AE9676',37),(.532,.222,.013,'41342A',33)]:
            s.cyl(center+[0.,0.,z],r,h,col,m)
    lip(s)
    return s.freeze()
def fixed(s):
    before=kept()[0]
    for dst,oldset,newset in zip(s.parts,before,anchors()):
        dst.extend(oldset);dst.extend(newset)
@lru_cache(1)
def mesh():return np.concatenate([kept()[1],gutter()])
def billboards(t):return old.billboards(t)
_cam=None
def camera(c):
    global _cam
    _cam=c
def eyezone(t):
    # Camera distance decides which motion bank is sampled. Not dependent on
    # frame order: seeking backwards through dailies gives identical geometry.
    if _cam is not None and abs(float(_cam.t)-t)<.0001:
        e=np.asarray(_cam.eye)
        return np.linalg.norm(e-E-[0,25.,3.])<133.,np.linalg.norm(e-H-[0.,-16.,2.])<111.
    return 45.<=t<=55.,23.<=t<=32.
@lru_cache(1)
def dormant():
    return linens(48.05,True)
def moving(s,t):
    if eyezone(t)[0]:drops(s,t)
def move_mesh(t):
    yard,hall=eyezone(t)
    if yard:return np.concatenate([linens(t),rain_puddle(t)])
    if hall:return np.concatenate([dormant(),foliage(t)])
    return dormant()
