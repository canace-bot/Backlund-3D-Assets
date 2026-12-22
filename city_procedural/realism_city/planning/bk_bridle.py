"""Bridle and shaft alignment on occupied roads; right-of-way distance replaces nominal x.
Rolling phase and leading feet use the same travelled distance. Original traffic meshes imported read-only.
"""
from bk_transit import *
from lots import remap
import bk_transit as original
class Line:
    def __init__(self,y,sign,a,b):
        self.start=a;self.nominal=b-a;self.y=y;self.sign=sign
        self.xx=x=np.arange(a,b+.12,.25)
        # Center paths are smoothed in their own coordinate, never filter across branches.
        def smooth(p,r):
            w=np.arange(-r,r+1)
            k=np.exp(-.5*(w/(.33*r))**2);k/=k.sum()
            lo=p[0]+(p[1]-p[0])*w[:r,None]
            hi=p[-1]+(p[-1]-p[-2])*w[r+1:,None]
            return np.column_stack([np.convolve(v,k,'valid') for v in np.vstack([lo,p,hi]).T])
        def offset(d):
            a=remap(np.column_stack([x,np.full(len(x),y-sign*d)]))
            return smooth(a,23)
        ref=offset(.0)
        tangent=unit(np.gradient(ref,axis=0))
        N=np.stack((tangent[:,1],-tangent[:,0]),axis=-1)*sign
        edge=offset(5.92 if y==247. else 4.62 if y not in (517.,610.,706.,795.) else 5.92)
        gap=((edge-ref)*N).sum(axis=1)
        track=np.clip(.57*gap,1.672,2.7)
        track=np.where(gap>4.52,2.7,track)
        lane=smooth(ref+N*track[:,None],16)
        self.pos=lane
        yx=np.gradient(lane,axis=0)
        self.psi=np.arctan2(yx[:,1],yx[:,0])
        ds=np.linalg.norm(np.diff(lane,axis=0),axis=1)
        self.s=np.r_[.0,ds.cumsum()]
        self.curv=np.gradient(self.psi,self.s)
        self.length=self.s[-1]
        self.clear=(gap-track).min()
    def pose(self,s):
        u=s
        return np.stack([np.interp(u,self.s,z) for z in (self.pos[:,0],self.pos[:,1],self.psi)],axis=-1)
    def station(self,x):
        return np.interp(self.start+(x-self.start)%self.nominal,self.xx,self.s)
@lru_cache(1)
def lanes():
    x,y,dr,u,a,b=traffic_table()
    b=np.where(a< -500.,-176.,b)
    cy=np.r_[np.full(6,247.),y];sign=np.r_[1.,1.,1.,-1.,-1.,-1.,dr]
    catalog={}
    for i,(r,e,lo,hi) in enumerate(zip(cy,sign,np.r_[np.full(6,-818.),a],np.r_[np.full(6,-157.),b])):
        catalog.setdefault((r,e,lo,hi),[]).append(i)
    return [(Line(*key),np.asarray(v,dtype=int)) for key,v in catalog.items()]
# Signed distance timetable, no wrapping or teleportation. The clip can visit 0..208 s continuously.
WINDOW=208.
@lru_cache(1)
def initial():
    c,forward,speed,arc=original.traffic(.0);a=np.empty(len(c))
    for L,k in lanes():
        rng=np.random.default_rng(int(L.y*23+L.sign*3))
        route=L.length
        # Reserve the whole vehicle and space for the last axle at both ends of the film.
        v=min(speed[k[0]],(route-40.-72.*(len(k)-1))/WINDOW)
        speed[k]=v
        free=route-WINDOW*v
        spacing=np.linspace(.0,1.,len(k))
        if len(k)>2:spacing[1]=rng.uniform(.427,.573)
        station=17.+(free-34.)*spacing
        a[k]=station if L.sign>0 else route-station
        if L.y==392. and L.sign>0:
            # Hand-off at the fuel merchant, preserve the filmed lead at the instant of the bend.
            target=L.station(float(original.traffic(49.2)[0][k[0],0]))
            a[k[0]]=target-v*49.2
        if L.y==247. and L.sign>0:
            a[k]=[308.-1.86*82.-(11.75-1.86)*1.7,85.,19.]
            speed[k]=[1.86,1.857,1.927]
    return a,arc,forward,speed
def timetable(t):
    a,arc0,d,s0=initial()
    travel=s0*t;speed=s0.copy()
    if t<82.:
        e=exp((t-82.)/1.7);speed[0]=1.86+(11.75-1.86)*e
        travel[0]=308.-a[0]+1.86*(t-82.)+(11.75-1.86)*1.7*(e-1.)
    elif t<90.:
        travel[0]=308.-a[0]+11.75*(t-82.);speed[0]=11.75
    else:
        e=exp((90.-t)/1.7);speed[0]=1.792+(11.75-1.792)*e
        travel[0]=402.-a[0]+1.792*(t-90.)+(11.75-1.792)*1.7*(1.-e)
    dist=a+d*travel
    return dist,speed,arc0+travel
def traffic_pose(t):
    d=initial()[2]
    dist,speed,arc=timetable(t)
    pos=np.zeros((len(d),3),dtype=float)
    for lane,k in lanes():pos[k]=lane.pose(dist[k])
    psi=pos[:,2].copy();pos[:,2]=0.
    si=np.sin(psi)*d;co=np.cos(psi)*d
    R=np.zeros((len(d),3,3));R[:,0,0]=R[:,1,1]=co;R[:,1,0]=si;R[:,0,1]=-si;R[:,2,2]=1.
    return pos,R,speed,arc
def traffic(t):
    p,ro,v,s=traffic_pose(t)
    return p,initial()[2],v,s
visitor=None
def camera(cam):
    global visitor
    visitor=cam;all_at.cache_clear()
def animated_legs(A,p,sgn,speed,phase,duration,lod):
    # Vectorized limb loft and world transform for all four legs of each horse.
    if not len(p):return
    bones,radius,mask=pose_legs(speed,phase,duration,lod)
    pts=bones.reshape(-1,len(radius),3)
    n=(10 if lod>1 else (6 if lod else 4))
    c=oval(n);v=np.array([1.13,0.,.0]);u=np.array([.0,.84,0.])
    offset=(c[:,0,None]*v+c[:,1,None]*u)
    grid=pts[:,:,None]+radius[None,:,None,None]*offset[None,None]
    # Widen thigh and flatten the hoof. Rings at floor are flat by construction.
    grid[:,0:2,:,0]+=radius[None,:2,None]*c[None,None,:,0]*.27
    grid=np.einsum("bij,bnkj->bnki",np.repeat(sgn,4,axis=0),grid)+np.repeat(p,4,axis=0)[:,None,None,:]
    def emit(t):
        q=np.roll(t,-1,axis=2);return quads(t[:,:-1],t[:,1:],q[:,1:],q[:,:-1])
    if lod:
        N=unit(np.cross(np.gradient(grid,axis=1),np.roll(grid,-1,axis=2)-np.roll(grid,1,axis=2)))
    else:N=None
    for m0,m1,col,mat in [(0,3 if lod else 2,'653822',11),(3 if lod else 2,7 if lod else 4,'40291e',11),(7 if lod else 4,len(radius)-1,'27231f',13)]:
        raw=emit(grid[:,m0:m1+1])
        A.raw.append(triangles(raw,col,mat,emit(N[:,m0:m1+1]) if lod else None))

def coaches(A,t,cam):
    wheel_spray(A,t)
    centers,R,speed,arc=traffic_pose(t)
    dist=np.linalg.norm(centers-cam.eye,axis=1)
    level=(dist<111.).astype(int)+(dist<34.).astype(int)
    phase=(arc/np.where(speed>7.,5.875,2.327)+np.arange(80)*.6183)%1.
    dur=np.where(speed>7.,5.875,2.327)/speed
    bob=.052*np.cos(tau*phase+.91)*np.where(speed>7.,1.,.67)
    for l in range(3):
        k=np.flatnonzero(level==l)
        if not len(k):continue
        animated_legs(A,centers[k],R[k],speed[k],phase[k],dur[k],l)
        for x,r in [(-1.93,.712),(.181,.526)]:
            theta=arc[k]/r
            C=np.cos(theta);S=np.sin(theta)
            turn=np.zeros((len(k),3,3));turn[:,0,0]=turn[:,2,2]=C;turn[:,0,2]=S;turn[:,2,0]=-S;turn[:,1,1]=1
            matrices=R[k]@turn
            for y in (-.954,.954):
                A.many(roadwheel(r,l),centers[k]+R[k]@[x,y,r],matrices)
        for j in k:
            p=centers[j];rt=R[j]
            A.place(cab(j%7,l),p,rt)
            horsepos=p+np.array([0,0,bob[j]])
            A.place(horse((j*3)%7,l),horsepos,rt)
            if not l:continue
            details=Part()
            for side in (-1,1):
                # Bent reins connect hand, harness and moving bit, retaining a small arc.
                q=np.linspace(0.,1.,11)
                pts=np.stack((.561+3.026*q,side*(.208-.058*q+.254*np.sin(pi*q)),2.102+(-.47+bob[j])*q-.136*np.sin(pi*q)),axis=-1)
                for aa,bb in zip(pts[:-1],pts[1:]):details.line(aa,bb,.011,'48301f',1)
                details.line((.642,side*.59,1.036),(2.688,side*.411,1.29+bob[j]),.018,'533425',1)
            A.place(details,p,rt)
        if l:
            h=centers[k].copy();h[:,2]=.029
            A.smoke(h+R[k]@[-1.3,0,0],1.65,BLACK,.41,3)
            A.smoke(h+R[k]@[2.44,0,0],1.26,BLACK,.34,3)

@lru_cache(1)
def all_at(t):
    cam=visitor or Cam(t);A=Assembly();trains(A,t,cam)
    if 'boats' in globals():boats(A,t,cam)
    if 'coaches' in globals():coaches(A,t,cam)
    return A.finish()
def moving(s,t):promote(s,all_at(float(t))[0])
def move_mesh(t):return all_at(float(t))[1]
def billboards(t):return all_at(float(t))[2]

