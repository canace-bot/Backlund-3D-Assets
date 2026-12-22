"""Deterministic cadastral reconstruction. Street constraints are metric, not painted roads.
Build a bijective off-axis survey over the approved axial guide. Preserve circulation corridors and test the resulting mesh.
"""
from coal import *
import city as old
from dataclasses import dataclass
from collections import Counter,defaultdict
import importlib.util
ROOT=Path(__file__).resolve().parent.parent
def sat(v):return np.clip(v,0,1)
def sm(v):
    v=sat(v);return v*v*(3.-2.*v)
GRID=4.;X0=-1650;Y0=-1150
def rect(x,y,a,b,c,d):
    return np.maximum(np.maximum(a-x,x-c),np.maximum(b-y,y-d))
LOCK=[(-480,235,-137,484),(-704,258,-568,424),(-818,231,-320,263),(-149,382,135,403),
      (83,117,120,403),(95,243,262,286),(110,253,191,334),(310,309,489,348),
      (-158,375,-34,451),(119,375,134,416),(-275,-4,-230,247),(-268,212,-208,263),
      (-310,-230,772,-195),(-273,-230,-218,-40),(88,-273,391,-207),
      (756,-242,849,-185),(850,-475,993,-383),(-234,-174,-140,-102),
      (97,-213,129,162),(93,29,181,89),(92,-91,183,-26)]
# Each protected ring reaches the next building edge. Do not extrapolate a regular urban grid under the water.
@lru_cache(1)
def field():
    x,y=np.meshgrid(np.arange(X0,-X0+5,GRID),np.arange(Y0,-Y0+5,GRID))
    n=np.full_like(x,7777.)
    for a,b,c,d in LOCK+old.NO_BUILD:
        n=np.minimum(n,rect(x,y,a,b,c,d))
    for p in BRIDGES:
        n=np.minimum(n,rect(x,y,p-13,river(p)-85,p+13,river(p)+85))
    # The south railway is independent of the roads, and lies on a strict tangent.
    n=np.minimum(n,np.abs(y-rail(x))-16.)
    n=np.minimum(n,np.abs(y-river(x))-55.)
    # Keep entire straight cart passages. Where a transverse street crosses, allow tiny plan variation.
    west=np.minimum(abs(x+142)-2,80.)
    # Old western lands bend around the ridge; eastern court plots pack tightly along the river.
    sx=np.sin(y/153.+.88*np.sin(x/316.))
    sy=np.cos(x/228.+.63*np.sin(y/219.))
    phase=.22*np.sin(y/41.+x/227.)+.17*np.sin(y/59.-x/346.)
    wrinkle=.21*np.sin(x/54.+y/421.)+.23*np.sin(x/119.-y/343.)
    dx=46.*sx+23.*np.sin(y/113.-x/721.)+17.*phase+4.5*np.sin((x+y*.753)/114.)
    dy=54.*sy+23.*np.sin(x/95.+y/636.)+20.*wrinkle
    # Riverfront sheds follow local tide lines rather than a repeated orthogonal survey.
    dR=y-river(x)
    proximity=1.-sm((np.abs(dR)-88.)/280.)
    dy+=proximity*.62*(river(x)+.18*x)
    dx*=.88;dy*=.92
    scale=np.maximum(1.,np.hypot(dx,dy))
    extent=np.maximum(n-6.,0.)
    weight=np.minimum(1.,extent*.38/scale)
    dx*=weight;dy*=weight
    # Relax four-metre samples into a Lipschitz deformation. The pair of vector partials
    # cannot collapse or reverse the survey, including along protected interfaces.
    F=np.dstack([dx,dy]);hard=n<5.
    for i in range(65):
        for dim in (0,1):
            for offset in (0,1):
                if dim:a=F[:,offset:-1:2];b=F[:,offset+1::2]
                else:a=F[offset:-1:2];b=F[offset+1::2]
                delta=b-a;dist=np.sum(delta**2,axis=2)
                q=dist>(GRID*.407)**2
                if q.any():
                    clampv=.5*(1.-(GRID*.407)/np.sqrt(dist[q]))[:,None]*delta[q]
                    a[q]+=clampv;b[q]-=clampv
        F[hard]=0.
        if i%8==7:
            F[1:-1,1:-1]=.56*F[1:-1,1:-1]+.11*(F[2:,1:-1]+F[:-2,1:-1]+F[1:-1,:-2]+F[1:-1,2:])
            F[hard]=0.
        if i>10 and all(float(np.max(np.linalg.norm(np.diff(F,axis=k),axis=2)))<GRID*.427 for k in range(2)):break
    for i in range(4):
        F[1:-1,1:-1]=.40*F[1:-1,1:-1]+.15*(F[2:,1:-1]+F[:-2,1:-1]+F[1:-1,:-2]+F[1:-1,2:])
        F[hard]=0.
    return F
def remap(xy):
    p=np.asarray(xy,dtype=float);F=field()
    y,x=F.shape[:2]
    u,v=np.moveaxis((p-V((X0,Y0)))/GRID,-1,0)
    j=np.clip(u.astype(int),0,x-2);k=np.clip(v.astype(int),0,y-2)
    a=np.clip(u-j,0.,1.)[...,None];b=np.clip(v-k,0.,1.)[...,None]
    return p+(1.-a)*(F[k,j]*(1.-b)+F[k+1,j]*b)+a*(F[k,j+1]*(1.-b)+F[k+1,j+1]*b)
def corners(p,w,d):
    return p+.5*V([[-w,-d],[w,-d],[w,d],[-w,d]])
def bounds(a):
    return (*a.min(axis=0),*a.max(axis=0))
def legal(A,B,eps=.07):
    for Q in (A,B):
        delta=np.roll(Q,-1,axis=0)-Q
        v=np.stack([-delta[:,1],delta[:,0]],axis=0);v/=np.maximum(1e-9,np.linalg.norm(v,axis=0)[None,:])
        a=A@v;b=B@v
        if np.any(a.max(axis=0)+eps<b.min(axis=0)) or np.any(a.min(axis=0)>b.max(axis=0)+eps):return True
    return False
@dataclass
class Parcel:
    key:int;seed:int;kind:str;family:str;face:int;floors:int
    p:np.ndarray;w:float;h:float;top:float;pad:float;front_gap:float
    angle:float;R:np.ndarray;site:np.ndarray;roof:str;source:tuple
    def poly(self):
        return corners(V([.0,.0]),self.w,self.h)@self.R[:2,:2].T+self.p[:2]
    def local(self,x,y,z):
        return self.p+self.R@np.array([x,y,z],float)
    def report(self):
        return dict(key=self.key,seed=int(self.seed),quarter=self.kind,family=self.family,roof=self.roof,storeys=self.floors,entry_side=self.face,center=self.p.round(4).tolist(),w=round(self.w,3),d=round(self.h,3),eaves=round(self.top,3),rise=round(self.pad,3),setback=round(self.front_gap,3),yaw_deg=round(math.degrees(self.angle),3),hull=self.poly().round(4).tolist())
def styles(q):
    x,y,w,d,z,sg,f,kind,k,band=q
    if band=='port':
        if abs(y-river(x))<158:return 'tide'
        return 'foundry' if ((x/85+y/250)%3)<1.35 else 'yard'
    z=old.tissue(q)
    if z!='unaltered':return z
    if band=='east':
        if abs(x-110)<120 and 338<y<471:return 'sharing' if x>110 else 'rental'
        return ['tenement','workshop','tenement','loft','tenement'][int(k%5)]
    return ['terrace','villa','exchange','terrace','clerks'][int(k%5)]
def develop(i,q,site,family):
    x,y,w,d,z,sg,f,kind,k,band=q
    rng=random.Random(int(k)+99123);U=rng.uniform
    W=band=='west';I=band=='port';rich=family in ('garden','villa');rent=family in ('rental','clerks')
    # The existing fuel merchant must keep its corner wall and viewer's eye line.
    fixed=119<x<131 and 401<y<415
    modest=family in ('tenement','workshop','sharing','loft')
    frontgap=U(.084,.84) if modest else U(.288,1.18)
    if rich:frontgap=U(4.3,7.1)
    if rent:frontgap=U(1.67,4.55)
    if I:frontgap=U(1.23,5.11)
    if abs(y-247)<29 and x< -340:frontgap=min(frontgap,1.87)
    if fixed:frontgap=0.
    # Splayed front or retaining corner: inscribe a buildable rectangle; spare triangles become service courts.
    v=site[1]-site[0] if sg==1 else site[2]-site[3]
    theta=atan2(v[1],v[0])
    if fixed:theta=0.
    else:theta+=U(-.036,.036) if rich or I else U(-.012,.012)
    R=zrot(theta);G=R[:2,:2];o=site.mean(axis=0)
    reduced=(site-o)@G
    yt=sg*reduced[:,1];y0=max(np.sort(yt)[:2]);y1=min(np.sort(yt)[2:])
    span=y1-y0;frontgap=min(frontgap,span*.351)
    backgap=min(U(.271,2.41) if modest else U(.33,1.62),span*.102)
    # Exact intersection of the two side lines at the front and back eave of the proposed building.
    def A(k):return reduced[k,0]
    def interp(j,k,yy):return A(j)+(A(k)-A(j))*((yy-yt[j])/(yt[k]-yt[j]))
    ys=[y0+frontgap,y1-backgap]
    x0=max(interp(0,3,yy) for yy in ys)
    x1=min(interp(1,2,yy) for yy in ys)
    trim=.015 if fixed else U(.043,.161)
    aw=x1-x0-trim*2;ah=ys[1]-ys[0]
    if rich:aw*=U(.784,.949)
    if I:aw*=U(.861,.977)
    ctr=o+G@V([.5*(x0+x1),sg*.5*sum(ys)])
    if fixed:ctr=V([x,y]);aw=w;ah=d
    if aw<=2.84 or ah<=3.9:
        # Rare, acute service cuts become narrow gable workshops centred in the available site.
        C=reduced
        vectors=np.roll(C,-1,axis=0)-C
        margins=-(vectors[:,0]*C[:,1]-vectors[:,1]*C[:,0])
        aw=.85*(C[:,0].max()-C[:,0].min());ah=.74*(C[:,1].max()-C[:,1].min())
        factor=min(1.,float(np.min(margins/(abs(vectors[:,0])*ah*.5+abs(vectors[:,1])*aw*.5))))
        aw*=factor*.97;ah*=factor*.97;ctr=o;frontgap=.277
    rise=U(.26,.8) if W else U(.06,.21)
    if rich:
        rise=U(.564,1.189)+1.14*sm((y-305)/154)*sm((-x-135)/294)
        f=2+int(rng.random()<.51)
    if rent:f=rng.choice([2,2,2,3]);rise=U(.31,.698)
    if I:
        f=rng.choice([2,2,2,3,3,4,5]);rise=U(.184,.618)
        z=rise+f*U(3.61,5.09)+min(5.,U(.114,2.354))
    elif modest:
        f=rng.choice([3,3,4,4,4,5,5]) if not fixed else f
        z=rise+f*U(2.907,3.371)
    else:
        if family=='exchange':f=rng.choice([3,4,4,5,5,6])
        z=rise+f*(U(3.73,4.966) if not rent else U(3.07,3.619))
    if rich:roof=rng.choice(['hip','lantern','french','hip','cross'])
    elif I:roof=rng.choice(['saw','saw','gable','shed','double','parapet'])
    elif rent:roof=rng.choice(['gable','hip','cross','gable','dormer'])
    elif W:roof=rng.choice(['french','hip','lantern','cross','pediment','dormer'])
    else:roof=rng.choice(['gable','dormer','gable','parapet','step','shed','double'])
    if min(aw,ah)<4.21:
        f=rng.choice([1,1,2]);rise=.138;z=rise+3.14*f;roof='gable' if min(aw,ah)>3.3 else 'shed'
    if fixed:roof='step';z=10.18;rise=.16
    return Parcel(i,int(k),band,family,sg,f,V([*ctr,0.]),float(aw),float(ah),z,rise,frontgap,theta,R,site,roof,q)
def collisions(lots):
    bins=defaultdict(list);pairs=[]
    for i,l in enumerate(lots):
        G=l.poly();x,y,X,Y=bounds(G);checked=set()
        for a in range(math.floor(x/27),math.floor(X/27)+1):
            for b in range(math.floor(y/27),math.floor(Y/27)+1):
                for j in bins[a,b]:
                    if j in checked:continue
                    checked.add(j)
                    F=lots[j].poly()
                    if min(F[:,0])>X+.1 or max(F[:,0])<x-.1 or min(F[:,1])>Y+.1 or max(F[:,1])<y-.1:continue
                    if not legal(G,F):pairs.append((j,i))
                bins[a,b].append(i)
    return pairs
@lru_cache(2)
def plan(shared=False):
    rows=old.ORIGINAL;corn=V([corners(V([x,y]),w,d) for x,y,w,d,*q in rows])
    new=remap(corn);lots=[]
    for i,(q,site) in enumerate(zip(rows,new)):
        if shared and (-119<q[0]<-85 and 397<q[1]<428):continue
        lots.append(develop(i,q,site,styles(q)))
    for _ in range(5):
        issues=collisions(lots)
        if not issues:break
        for j,i in issues:
            for k in (i,j):
                lots[k].w*=.95;lots[k].h*=.95
    return lots
def run():
    t0=time.time();p=plan(importlib.util.find_spec('bk_shared_r') is not None);F=field()
    ds=F[:-1,1:]-F[:-1,:-1];dt=F[1:,:-1]-F[:-1,:-1]
    J=(1.+ds[:,:,0]/4.)*(1.+dt[:,:,1]/4.)-dt[:,:,0]*ds[:,:,1]/16.
    hits=collisions(p)
    report={'units':'m','mass_count':len(p),'roof_taxonomy':dict(Counter(q.roof for q in p)),'typologies':dict(Counter(q.family for q in p)),'mapped_bounds_overlap':hits,'min_local_jacobian_sample':round(float(J.min()),4),'lots_yawed_over_2degrees':sum(1 for q in p if abs(q.angle)>pi/90),'narrowest':round(min(q.w for q in p),3),'smallest_depth':round(min(q.h for q in p),3),'maximum_displacement':round(float(np.linalg.norm(F,axis=2).max()),2)}
    print(report,time.time()-t0)
    rec=ROOT/'review'
    (rec/'survey.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    (rec/'parcels.json').write_text(json.dumps([q.report() for q in p]),encoding='utf8')
    np.save(rec/'field.npy',F)
if __name__=='__main__':run()

