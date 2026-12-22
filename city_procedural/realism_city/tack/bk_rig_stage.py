"""Backlund / close road team. The original timetable, centre lines and emitters are read-only.
Only coaches(A,t,cam) is the integration point; nothing is registered on import.
Hero on the source clock 82..90, editorial 152..160 at true 24p.
"""
from bk_bridle import *
import bk_bridle as _base
import numpy as np
from math import pi, sin, cos, tau, atan2
from functools import lru_cache

AXLES=((-1.93,.712),(.181,.526))
WHEEL_OFFSET=.954
ROOT_X=np.array([1.834,1.834,2.938,2.938])
ROOT_Y=np.array([-.192,.192,-.176,.176])
ROOT_Z=np.array([1.325,1.325,1.301,1.301])
FOOT_X=np.array([1.761,1.761,2.991,2.991])
FOOT_Y=np.array([-.207,.207,-.193,.193])
FORE=np.array([False,False,True,True])
BONES=np.array([[.471,.504,.553],[.471,.504,.553],[.446,.478,.542],[.446,.478,.542]])
TURN=np.array([1.,1.,-1.,-1.])
def _unit(x):return x/np.maximum(1.e-10,np.linalg.norm(x,axis=-1,keepdims=True))
def _smooth(x):
    x=np.clip(x,0.,1.)
    return x*x*(3.-2.*x)
def carriage_basis(phase,brisk):
    """A little body pitch about the withers; driver pivots separately about the seat."""
    p=tau*phase
    bounce=(.039*np.cos(p+.91)-.005*np.sin(2*p+.36))*np.where(brisk,1.,.66)
    tilt=(.022*np.sin(p-.348)+.003*np.sin(2*p+.265))*np.where(brisk,1.,.59)
    return bounce,tilt
def landmarks(phase,stride,lock=None):
    """Return twelve local hind/fore landmarks plus exact sole centres and swing state.
    phi = unwrapped travel/stride + offset. In stance, dXlocal / dTravel = -1.
    The two end tangents of swing are also -1. No position reset or pose blending on contact.
    """
    phase=np.atleast_1d(np.asarray(phase,dtype=float))
    stride=np.broadcast_to(np.asarray(stride,dtype=float),phase.shape)
    brisk=stride>4.
    duty=np.where(brisk,.228,.359)[:,None]
    offsets=np.where(brisk[:,None],[0.,.25,.25,.50],[0.,.5,.5,0.])
    q=(phase[:,None]-offsets)%1.
    b=np.maximum(q-duty,0.)/(1.-duty)
    air=np.sin(pi*b)**2
    glide=.091+.014*FORE
    # Release only after the last loaded sample. Quintic swing with a matched exit/entry derivative.
    mid=b*b*b*(10.+b*(-15.+6.*b))
    slope=b*np.exp(-(b/glide)**2)-(1.-b)*np.exp(-((1.-b)/glide)**2)
    local=stride[:,None]*np.where(q<duty,duty*.5-q,duty*(mid-.5)-(1.-duty)*slope)
    rise=np.where(brisk[:,None],.339,.192)*air*(1.+np.where(FORE,.154,-.129)*np.sin(tau*b))
    bounce,tilt=carriage_basis(phase,brisk)
    co=np.cos(tilt[:,None]);si=np.sin(tilt[:,None])
    x0=2.38+co*(ROOT_X-2.38)+si*(ROOT_Z-1.33)
    z0=1.33+bounce[:,None]-si*(ROOT_X-2.38)+co*(ROOT_Z-1.33)
    x=FOOT_X+local;y=FOOT_Y+np.zeros_like(x)
    if lock is not None:
        x+=lock[:,:,0];y+=lock[:,:,1]
    # Three-link sagittal chain. Opposed flexion for carpus and hock.
    vx=x-.073;vz=.207+rise+.051*air
    dx=vx-x0;dz=vz-z0;chord=np.hypot(dx,dz)
    l1,l2,l3=BONES.T
    limit=np.arccos(np.clip((chord*chord+l1*l1-(l2+l3)**2)/(2*chord*l1),-1.,1.))
    goal=np.where(FORE,.597,.634)+.481*air
    # Smooth soft stop, not a sharp IK clamp at full extension.
    theta=(.896*limit+goal-np.hypot(.896*limit-goal,.041))*.5
    c=np.cos(theta);s=np.sin(theta)*TURN
    x1=x0+l1*(dx*c-dz*s)/chord
    z1=z0+l1*(dz*c+dx*s)/chord
    ux=vx-x1;uz=vz-z1;reach=np.hypot(ux,uz)
    axis=(l2*l2-l3*l3+reach*reach)/(2.*reach)
    bow=TURN*np.sqrt(np.maximum(0.,l2*l2-axis*axis))
    x2=x1+(axis*ux+bow*uz)/reach
    z2=z1+(axis*uz-bow*ux)/reach
    def p(a,h,side):return np.stack((a,np.broadcast_to(side,a.shape),h),axis=-1)
    root=p(x0,z0,ROOT_Y);top=p(x1,z1,ROOT_Y)
    knee=p(x2,z2,ROOT_Y*.42+y*.58);fet=p(vx,vz,y)
    toe=p(x,rise,y)
    # Rotate the coronet in the SAME frame as the shoe. In swing the toe
    # drops, so a fixed-height, fixed-x pastern would show daylight.
    pitch=air*np.where(FORE,.568,.327)
    yaw=0. if lock is None else lock[:,:,2]
    limb=-.039*np.cos(pitch)+.167*np.sin(pitch)
    guide=p(x+limb*np.cos(yaw),rise+.039*np.sin(pitch)+.167*np.cos(pitch),y+limb*np.sin(yaw))
    # Rings at the two joints preserve their volume when the leg folds.
    skin=np.stack((root,.53*root+.47*top,.18*root+.82*top,top,.78*top+.22*knee,
                   .24*top+.76*knee,knee,.857*knee+.143*fet,.224*knee+.776*fet,
                   fet,.56*fet+.44*guide,guide),axis=2)
    return skin,toe,q<duty,air,bounce,tilt,chord/(l1+l2+l3)
def _loft(centres,radii,n):
    """Normal-plane loops, not horizontal stamps: bent wrists still have a round cross section."""
    d=np.empty_like(centres)
    d[:,1:-1]=centres[:,2:]-centres[:,:-2]
    d[:,0]=centres[:,1]-centres[:,0];d[:,-1]=centres[:,-1]-centres[:,-2]
    d=_unit(d)
    nx=_unit(np.stack((-d[...,2],np.zeros_like(d[...,0]),d[...,0]),axis=-1))
    ny=_unit(np.cross(nx,d))
    angles=np.arange(n)*tau/n
    radius=radii[None,:,None,None]
    return centres[:,:,None,:]+radius*(nx[:,:,None,:]*np.cos(angles)[None,None,:,None]
                           +ny[:,:,None,:]*np.sin(angles)[None,None,:,None]*.844)
def _hoof(toe,air,n,lock=None):
    # Sole pitch vanishes on landing. Heel and toe move as one shoe, not independent layers.
    q=tau*np.arange(n)/n
    width=np.array([.05,.075,.083,.096,.097,.098,.093,.009])
    height=np.array([.167,.126,.099,.048,.022,.014,0.,0.])
    x=np.array([-.039,-.011,.001,.011,.018,.018,.018,.016])[:,None]+width[:,None]*np.cos(q)[None,:]*1.061
    y=width[:,None]*np.sin(q)[None,:]*.848
    z=np.broadcast_to(height[:,None],x.shape)
    angle=(air*np.where(FORE,.568,.327)).reshape(-1,1,1)
    ca=np.cos(angle);sa=np.sin(angle)
    points=np.stack((x*ca+z*sa,y+sa*0,z*ca-x*sa),axis=-1)
    if lock is not None:
        yaw=lock[:,:,2].reshape(-1,1,1)
        c=np.cos(yaw);s=np.sin(yaw)
        a,b=points[...,0].copy(),points[...,1].copy()
        points[...,0]=a*c-b*s;points[...,1]=a*s+b*c
    return points+toe.reshape(-1,1,1,3)

# Road geometry is parameterized by the centre-line station, not by the wall clock.
# Packed, disjoint station ranges amortize interpolation across pairs of city lanes.
WHEELS=tuple((x,y,r) for x,r in AXLES for y in (-WHEEL_OFFSET,WHEEL_OFFSET))
@lru_cache(1)
def _stations():
    a,s0,sign,v=initial()
    base=np.empty_like(a);lut=[];start=0.
    for lane,k in lanes():
        c=np.cos(lane.psi)*lane.sign;s=np.sin(lane.psi)*lane.sign
        pos=lane.pos;ds=np.diff(lane.s);correction=[]
        for dx,dy,r in WHEELS:
            x=pos[:,0]+dx*c-dy*s
            y=pos[:,1]+dx*s+dy*c
            dl=np.hypot(np.diff(x),np.diff(y))
            correction.append(np.r_[0.,np.cumsum(dl-ds)])
        lut.append(np.column_stack((lane.s+start,pos,lane.psi,lane.sign*lane.curv,*correction)))
        base[k]=start+a[k]
        start+=lane.length+10.
    table=np.concatenate(lut).T.copy()
    origin=np.stack([np.interp(base,table[0],q) for q in table[5:]],axis=-1)
    return table,base,s0,sign,origin

def wheel_paths(arc):
    """Per-wheel rolling arc, yaw tangent and unmodified centre station.
    Integrate actual offset paths incl. the fore/aft lever arms of both axles.
    Keep each original absolute rotation datum; straight lines have zero correction.
    """
    table,base,s0,sign,origin=_stations()
    station=base+sign*(arc-s0)
    delta=np.stack([np.interp(station,table[0],q) for q in table[5:]],axis=-1)-origin
    curve=np.interp(station,table[0],table[4])[:,None]
    dx,dy,_=np.asarray(WHEELS).T
    yaw=np.arctan2(dx*curve,1.-dy*curve)
    return arc[:,None]+delta*sign[:,None],yaw,station

def hoof_lock(k,centres,R,phase,stride,station):
    """Pin the entire shoe to a fixed lane stamp during loading, even around corners.
    Continue each stamp for a few degrees of release or approach, then fade it in flight.
    """
    table,base,s0,sign,origin=_stations()
    fast=stride>4.
    duty=np.where(fast,.228,.359)[:,None]
    offsets=np.where(fast[:,None],[0.,.25,.25,.50],[0.,.5,.5,0.])
    q=(phase[:,None]-offsets)%1.
    b=np.maximum(q-duty,0.)/(1.-duty)
    fade=1.-_smooth(np.minimum(b,1.-b)/.29)
    ds=stride[:,None]*(.5*duty-q+(b>.5))
    target=station[k,None]+sign[k,None]*ds
    x,y,psi=(np.interp(target,table[0],row) for row in table[1:4])
    c=np.cos(psi)*sign[k,None];s=np.sin(psi)*sign[k,None]
    wx=x-centres[:,None,0]+c*FOOT_X-s*FOOT_Y
    wy=y-centres[:,None,1]+s*FOOT_X+c*FOOT_Y
    ca=R[:,None,0,0];sa=R[:,None,1,0]
    ex=ca*wx+sa*wy-(FOOT_X+ds)
    ey=ca*wy-sa*wx-FOOT_Y
    return np.stack((ex,ey,np.arctan2(ca*s-sa*c,ca*c+sa*s)),axis=-1)*fade[:,:,None]

_RADII=np.array([.162,.154,.134,.119,.091,.068,.079,.064,.043,.057,.047,.048])
def _seam(legs,shoes):
    # One shared coronet loop. Preserve continuity even on a sharply tucked hoof.
    legs[:,-1]=shoes[:,0]
    legs[:,-2]=.5*legs[:,-2]+.25*(legs[:,-3]+legs[:,-1])

def _adaptive_legs(A,k,P,R,phase,stride,station,lod):
    lock=hoof_lock(k,P,R,phase,stride,station)
    skin,toe,planted,air,bounce,tilt,reach=landmarks(phase,stride,lock)
    count=14 if lod>1 else 8
    legs=_loft(skin.reshape(-1,12,3),_RADII,count)
    shoes=_hoof(toe,air,count,lock)
    _seam(legs,shoes)
    rot=np.repeat(R,4,axis=0);origin=np.repeat(P,4,axis=0)[:,None,None,:]
    def emit(grid):
        nxt=np.roll(grid,-1,axis=2)
        return quads(grid[:,:-1],grid[:,1:],nxt[:,1:],nxt[:,:-1])
    paint=np.repeat(np.array([rgb(HORSE_PAINT[(j*3)%7]) for j in k]),4,axis=0)
    for grid,ranges in ((legs,[(0,4,1.,11),(4,7,.79,11),(7,11,.56,11)]),
                        (shoes,[(0,4,'47352b',11),(4,5,'534537',1),(5,7,'343330',13)])):
        g=np.einsum('bij,bnkj->bnki',rot,grid)+origin
        n=_unit(np.cross(np.gradient(g,axis=1),np.roll(g,-1,axis=2)-np.roll(g,1,axis=2)))
        for i,j,col,mat in ranges:
            shade=col if isinstance(col,str) else '704329'
            data=triangles(emit(g[:,i:j+1]),shade,mat,emit(n[:,i:j+1]))
            if not isinstance(col,str):
                data.reshape(2,len(paint),-1,10)[:,:,:,6:9]=paint[None,:,None,:]*col
            A.raw.append(data)

@lru_cache(None)
def _band(radius,lod):
    # Axisymmetric running surface: a fixed vertex at six o'clock removes facet-hop.
    # All original felloes, bosses, spokes and fasteners still turn with distance.
    p=Part()
    n=96 if lod>1 else 56
    a=np.arange(n)*tau/n
    c=np.cos(a);s=np.sin(a)
    points=np.array([np.stack((c*(radius-h),np.full(n,y),s*(radius-h)),axis=-1)
                     for y,h in [(.040,.009),(.031,.001),(.024,0.),(-.024,0.),(-.031,.001),(-.040,.009)]])
    p.add(surface(points,'3b3a36',13))
    return p

@lru_cache(None)
def _wheel(radius,lod):
    src=roadwheel(radius,lod)
    if lod<2:return src
    # Do not mutate the original cache. Each brass pin shares its spoke's angular phase.
    obj=Part()
    for target,rows in zip(obj.parts,src.parts):target.extend(rows)
    obj.raw.extend(src.raw)
    m=14 if radius>.6 else 12
    for i in range(m):
        a=i*tau/m
        for side in (-1,1):
            obj.cyl(((radius-.075)*cos(a),side*.046,(radius-.075)*sin(a)),.012,.012,'9e784f',2,AXIS)
    return obj

_SEAT=np.array([.021,0.,1.774])
_SADDLE=np.array([2.38,0.,1.33])
def _elbow(side):return np.array([.279,side*.248,1.963])
def _grip(side):
    # Solve the first point exactly on the glove, not through the fist.
    gloved=np.array([.556,side*.207,2.101]);v=np.array([.057,side*.009,.004])
    return gloved+v/np.linalg.norm((v@yrot(-.29))/np.array([.088,.070,.067]))
def _bit(side):return np.array([3.532,side*.149,1.651])
def _collar(side):return np.array([2.725,side*.411,1.255])

@lru_cache(None)
def _seated(kind,lod):
    """Split only the close, clothed driver above his seated pelvis.
    Keep trunk, legs, hat and sleeves as the authored mesh; separate the two wrists.
    """
    src=cab(kind,lod)
    fixed=Part();chest=Part();hands=[Part(),Part()]
    fixed.raw.extend(src.raw)
    for j,rows in enumerate(src.parts):
        for row in rows:
            x,y,z=row[:3]
            obj=fixed
            if -.15<x<.70 and abs(y)<.416 and z>1.82 and row[15] in (10,11):
                obj=chest
                if .34<x<.6 and z<2.2:obj=hands[int(y>0.)]
            obj.parts[j].append(row)
    for side,wrist in zip((-1,1),hands):
        # Gloves overlap the old hand; only the cuff is hard-edged.
        wrist.sphere((.556,side*.207,2.101),(.088,.070,.067),'513628',1,yrot(-.29),low=lod<2)
        wrist.line((.469,side*.220,2.061),(.493,side*.216,2.073),.066,'694931',1)
        if lod>1:
            wrist.sphere((.578,side*.161,2.132),(.048,.029,.027),'64412c',1,yrot(-.40),low=True)
            for i in range(3):
                wrist.line((.569+i*.018,side*.257,2.099+i*.006),
                           (.574+i*.018,side*.24,2.061+i*.007),.008,'332721',1)
            # Coat facing and rain-darkened raised collar.
            chest.line((.198,side*.161,2.279),(.263,side*.065,2.084),.016,'544740',10)
            chest.line((.123,side*.154,2.295),(.227,side*.109,2.267),.024,'8b6a50',10)
            chest.line((.247,side*.089,2.502),(.273,side*.044,2.512),.007,'452f25',11)
    if lod>1:
        for i in range(3):
            chest.sphere((.276-i*.004,0,2.101-i*.057),.011,'957245',2,low=True)
    return fixed,chest,*hands

@lru_cache(None)
def _tack(kind,lod):
    """Breast collar, buckled trace loops, rolled harness seam and leather blinkers."""
    src=horse(kind,lod);obj=Part()
    for target,rows in zip(obj.parts,src.parts):target.extend(rows)
    obj.raw.extend(src.raw)
    for side in (-1,1):
        obj.line((2.718,side*.408,1.226),(2.703,side*.366,1.554),.027,'523829',1)
        obj.line((2.71,side*.366,1.546),(2.846,side*.227,1.841),.028,'5f422c',1)
        obj.line((3.245,side*.148,1.981),(3.315,side*.18,1.889),.013,'482f22',1)
        if lod<2:continue
        obj.line((2.721,side*.434,1.226),(2.707,side*.394,1.544),.006,'956848',1)
        obj.line((2.371,side*.405,1.096),(2.367,side*.406,1.529),.007,'815533',1)
        obj.line((3.372,side*.190,1.82),(3.584,side*.139,1.633),.005,'9c7654',1)
        obj.sphere((3.30,side*.165,1.917),(.055,.016,.068),'3e2b1f',1,yrot(-.24))
        obj.sphere((3.287,side*.179,1.91),(.035,.008,.048),'664735',1,yrot(-.24))
        for x,y,z in [(2.419,.399,1.407),(2.621,.391,1.431),(1.836,.388,1.399)]:
            obj.box((x,side*y,z),(.023,.020,.071),'976d43',2,yrot(-.09))
        # Ring-to-shaft bearer; moving straps are generated in carriage space.
        obj.loop((2.375,side*.430,1.146),.072,.011,'b28850',2,BOILER,15)
    return obj

def _driver(phase,brisk):
    # Small, delayed pitch on the sprung seat. No translation of the seat base.
    u=tau*phase
    turn=yrot(.037+(.022 if brisk else .012)*sin(u-.747)+.005*sin(2*u+.45))@xrot(.009*sin(u+1.1))
    chest=_SEAT-turn@_SEAT
    wrists=[]
    for side in (-1,1):
        pivot=_elbow(side)
        rot=yrot(.063*sin(u+.517+side*.219)+.019*sin(2.*u-.313))@zrot(side*.013*cos(u+.131))
        wrists.append((chest+turn@(pivot-rot@pivot),turn@rot))
    return chest,turn,wrists

def _team(phase,brisk,bounce,tilt):
    rot=yrot(tilt)
    off=_SADDLE+np.array([0,0,bounce])-rot@_SADDLE
    chest,turn,wrists=_driver(phase,brisk)
    return off,rot,chest,turn,wrists

def _reins(team,phase,lod):
    """Ends are expressed in the moving glove and bit frames. No world-space string."""
    off,rot,chest,turn,wrists=team
    q=np.linspace(0.,1.,17 if lod>1 else 10)
    curves=[]
    for side,(offset,wrist) in zip((-1,1),wrists):
        a=offset+wrist@_grip(side)
        b=off+rot@_bit(side)
        tension=.084+.014*sin(tau*phase-.93+side*.11)
        line=a[None,:]+q[:,None]*(b-a)
        arch=np.sin(pi*q)
        line[:,1]+=side*arch*(.277+.088*q+.020*np.sin(tau*phase-2.11*q))
        line[:,2]-=arch*(tension+.008*np.sin(tau*phase-3.66*q))
        curves.append(line)
    return curves

def _leather(team,phase,lod):
    details=Part();off,rot=team[:2]
    for side,line in zip((-1,1),_reins(team,phase,lod)):
        for a,b in zip(line[:-1],line[1:]):details.line(a,b,.011,'473120',1)
        # Cord to glove; leather passing through the lower turret into the collar.
        anchor=np.array([.642,side*.59,1.036])
        collar=off+rot@_collar(side)
        details.line(anchor,collar,.018,'533425',1)
        saddle=off+rot@np.array([2.375,side*.430,1.146])
        shaft=np.array([2.375,side*.487,1.083])
        details.line(saddle,shaft,.022,'3e261c',1)
        if lod>1:
            for f in (.18,.84):
                details.line((1.-f)*anchor+f*collar,(.98-f)*anchor+(f+.02)*collar,.023,'957353',2)
            details.line(.71*line[0]+.29*line[1],.38*line[0]+.62*line[1],.014,'825e42',1)
            details.line(line[-1],.72*line[-1]+.28*line[-2],.013,'84644a',1)
    return details

def _spray(A,t,P,R):
    # Preserve original emission IDs and ballistic age. Reduce only vertical energy
    # and elongation; keep wet-street flecks close to the tread, not white fountains.
    n=len(A.raw)
    wheel_spray(A,t)
    if len(A.raw)==n:return
    mouth=chase(t)
    for q in A.raw[n:]:
        pts=q[:,:3]-mouth
        pts[:,2]=.012+.58*(pts[:,2]-.012)
        q[:,:3]=pts@R.T+P
        q[:,5]/=.58
        q[:,3:6]=_unit(q[:,3:6])@R.T

def _yaws(a):
    C=np.cos(a);S=np.sin(a)
    out=np.zeros((*a.shape,3,3))
    out[...,0,0]=out[...,1,1]=C;out[...,0,1]=-S;out[...,1,0]=S;out[...,2,2]=1.
    return out
def _spins(a):
    C=np.cos(a);S=np.sin(a)
    out=np.zeros((*a.shape,3,3))
    out[...,0,0]=out[...,2,2]=C;out[...,0,2]=S;out[...,2,0]=-S;out[...,1,1]=1.
    return out

def coaches(A,t,cam):
    """Replacement for bk_bridle.coaches only. No runtime install by this module."""
    centers,R,speed,arc=traffic_pose(t)
    _spray(A,t,centers[0],R[0])
    dist=np.linalg.norm(centers-cam.eye,axis=1)
    level=(dist<111.).astype(int)+(dist<34.).astype(int)
    stride=np.where(speed>7.,5.875,2.327)
    phase=(arc/stride+np.arange(80)*.6183)%1.
    dur=stride/speed
    bob=.052*np.cos(tau*phase+.91)*np.where(speed>7.,1.,.67)
    bounce,tilt=carriage_basis(phase,speed>7.)
    tread,yaw,station=wheel_paths(arc)
    steer=R[:,None]@_yaws(yaw)
    wheel=steer@_spins(tread/np.array(WHEELS)[None,:,2])
    for l in range(3):
        k=np.flatnonzero(level==l)
        if not len(k):continue
        if l:
            _adaptive_legs(A,k,centers[k],R[k],phase[k],stride[k],station,l)
        else:
            animated_legs(A,centers[k],R[k],speed[k],phase[k],dur[k],l)
        for i,(x,y,r) in enumerate(WHEELS):
            pivot=centers[k]+R[k]@[x,y,r]
            A.many(_wheel(r,l),pivot,wheel[k,i])
            if l:A.many(_band(r,l),pivot,steer[k,i])
        for j in k:
            p=centers[j];rt=R[j]
            if not l:
                A.place(cab(j%7,l),p,rt)
                A.place(horse((j*3)%7,l),p+np.array([0,0,bob[j]]),rt)
                continue
            fixed,upper,left,right=_seated(j%7,l)
            team=_team(phase[j],speed[j]>7.,bounce[j],tilt[j])
            off,rot,w,torso,wrists=team
            A.place(fixed,p,rt)
            A.place(upper,p+rt@w,rt@torso)
            A.place(_tack((j*3)%7,l),p+rt@off,rt@rot)
            for obj,(offset,hand) in zip((left,right),wrists):
                A.place(obj,p+rt@offset,rt@hand)
            A.place(_leather(team,phase[j],l),p,rt)
        if l:
            h=centers[k].copy();h[:,2]=.029
            A.smoke(h+R[k]@[-1.3,0,0],1.65,BLACK,.41,3)
            A.smoke(h+R[k]@[2.44,0,0],1.26,BLACK,.34,3)

__all__=['coaches']

