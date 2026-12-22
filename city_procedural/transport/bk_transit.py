"""Coal, claret & brass — procedural Victorian transport. Metres / Z up / local +X forward."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'edit'))
from coal import *
from camera import Cam
TROOT=Path(__file__).resolve().parent
BLACK='191b1c';IRON='33393e';STEEL='777978';BRASS='ce9654';GOLD='e1b972'
RUST='734c3b';MID='514846';GLASS='415768';WARM='ebb473';RED='a73e2b'
AXIS=xrot(pi*.5);BOILER=yrot(pi*.5);EYE=np.eye(3)
RAIL_ANGLE=atan2(-.18,1);RAIL_R=zrot(RAIL_ANGLE);DIST=sqrt(1.+.18**2)
EMPTY9=np.empty((0,9),'f4')
def unit(v):return v/np.maximum(1e-9,np.linalg.norm(v,axis=-1,keepdims=True))
def triangles(p,c,m,ns=None):
    p=np.asarray(p).reshape(-1,3,3)
    if ns is None:ns=unit(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]))[:,None]
    a=np.empty((*p.shape[:2],10),'f4');a[:,:,:3]=p;a[:,:,3:6]=ns;a[:,:,6:9]=rgb(c);a[:,:,9]=m
    return a.reshape(-1,10)
def quads(a,b,c,d):
    return np.concatenate((np.stack([a,b,c],axis=-2).reshape(-1,3,3),np.stack([a,c,d],axis=-2).reshape(-1,3,3)))
def surface(p,c,m,smooth=True):
    def fold(p):
        q=np.roll(p,-1,axis=1)
        return quads(p[:-1],q[:-1],q[1:],p[1:])
    n=unit(np.cross(np.roll(p,-1,axis=1)-np.roll(p,1,axis=1),np.gradient(p,axis=0))) if smooth else None
    return triangles(fold(p),c,m,fold(n) if smooth else None)
def sweep(points,c,m=11,n=14):
    # Body spine: X,Y,Z, lateral radius, dorsoventral radius.
    q=np.array(points);p=q[:,:3];w=unit(np.gradient(p,axis=0))
    v=unit(np.cross(w,[0.,1.,0.]));u=unit(np.cross(v,w))
    a=np.arange(n)*tau/n
    skin=p[:,None]+u[:,None]*q[:,None,3:4]*np.cos(a)[None,:,None]+v[:,None]*q[:,None,4:5]*np.sin(a)[None,:,None]
    return surface(skin,c,m)
def rim(x,y,z,r,w,d,c,m,n=40,theta=0.):
    # Rounded wheel tyre, centred on Y axle.
    a=(np.arange(n)*tau/n+theta)[None,:];b=np.linspace(0,-tau,7)[:,None]
    h=r+w*np.cos(b);p=np.stack([x+h*np.cos(a),y+d*np.sin(b)+a*0,z+h*np.sin(a)],axis=-1)
    return surface(p,c,m)
class Part(Shapes):
    def __init__(self):
        super().__init__();self.raw=[]
    def add(self,*a):self.raw.extend(a)
    def bake(self):
        if not hasattr(self,"baked"):self.baked=([(k,v) for k,v in enumerate(self.freeze()) if len(v)],(np.concatenate(self.raw) if self.raw else EMPTY))
        return self.baked
    def trim(self,p,q,w,c=BRASS,m=2):self.line(p,q,w,c,m)
class Assembly:
    """Batch a common local object over many rigid transforms, on the CPU once per frame."""
    def __init__(self):
        self.batches={};self.out=[[] for _ in range(5)];self.raw=[];self.fog=[]
    def place(self,obj,P,R=EYE):
        lst=self.batches.setdefault(obj,[[],[]])
        lst[0].append(P);lst[1].append(R)
    def many(self,obj,P,R):
        if not len(P):return
        lst=self.batches.setdefault(obj,[[],[]]);lst[0].extend(P);lst[1].extend(R)
    def smoke(self,X,r,c,o,k):
        n=len(X);a=np.empty((n,9),'f4');a[:,:3]=X;a[:,3]=r;a[:,4:7]=rgb(c);a[:,7]=o;a[:,8]=k
        self.fog.append(a[(a[:,7]>.002)&(a[:,3]>.002)])
    def finish(self):
        for obj,(P,R) in self.batches.items():
            shapes,raw=obj.bake();p=np.asarray(P,'f4');rot=np.asarray(R,'f4').transpose(0,2,1)
            for k,a in shapes:
                x=np.empty((len(p),len(a),16),'f4')
                x[:,:,:12]=(a[:,:12].reshape(-1,3)@rot).reshape(len(p),len(a),12)
                x[:,:,:3]+=p[:,None];x[:,:,12:]=a[:,12:]
                self.out[k].append(x.reshape(-1,16))
            if len(raw):
                x=np.empty((len(p),len(raw),10),'f4')
                x[:,:,:6]=(raw[:,:6].reshape(-1,3)@rot).reshape(len(p),len(raw),6)
                x[:,:,:3]+=p[:,None];x[:,:,6:]=raw[:,6:]
                self.raw.append(x.reshape(-1,10))
        return ([np.concatenate(g) if g else np.empty((0,16),'f4') for g in self.out],
            np.concatenate(self.raw) if self.raw else EMPTY,np.concatenate(self.fog) if self.fog else EMPTY9)
def promote(s,values):
    for k,x in enumerate(values):
        if len(x):s.parts[k].extend(x)

def world(P,R,q):return np.asarray(P)+np.asarray(q)@R.T
def arc(a,b,n):return np.linspace(a,b,n)
def hash1(a):return (np.sin(np.asarray(a)*62.71+97.53)*32173.51)%1.
def oval(n):
    q=np.arange(n)*tau/n
    return np.stack([np.cos(q),np.sin(q)],axis=-1)

# -------- Separate raised permanent way, undercroft and continuous running rails -------
@lru_cache(1)
def viaduct():
    f=Part();L=26.;xs=np.arange(-65,66)*L
    for u in xs:
        # Viaduct span starts and ends outside the photographed city.
        f.box((u,0,9.47),(26.02,11.3,1.1),'5b5149',8)
        f.box((u,0,10.065),(26.,10.87,.18),'4b4746',6)
        for side in (-1,1):
            y=side*2.55/DIST
            for gauge in (-.784,.784):
                f.box((u,y+gauge,10.365),(26.016,.183,.104),'694c40',6)
                f.box((u,y+gauge,10.485),(26.016,.072,.175),'6e6152',6)
                f.box((u,y+gauge,10.558),(26.016,.115,.084),'a39e87',13)
            for x in np.arange(-12.6,13.,26./31):
                f.box((u+x,y,10.221),(.23,2.24,.175),'544137',1)
            for z,dep,h,c in [(8.87,.44,.33,'837561'),(9.35,.18,.12,'3e3936'),(9.87,.6,.27,'887661'),(10.13,.41,.24,'776453')]:
                f.box((u,side*5.57,z),(26.02,dep,h),c,0)
            for k in range(6):
                x=u-13.+k*L/6
                f.box((x,side*5.55,10.629),(.085,.111,.96),BLACK,6)
                if k==0:f.box((x,side*5.53,10.28),(.55,.6,.35),MID,0)
            for z in [10.53,10.99]:f.box((u,side*5.55,z),(26.02,.064,.065),IRON,6)
        f.box((u-13,0,2.04),(3.38,11.03,4.6),'726456',8)
        f.box((u-13,0,.48),(3.85,11.36,1.03),'5f544c',0)
        f.box((u-13,0,4.10),(3.84,11.34,.52),'9d8b75',0)
        f.box((u-13,0,6.53),(3.32,10.91,4.72),'665345',8)
        # Open voussoir haunches. Individual keystones distinguish spandrels.
        a=np.linspace(0,pi,21)
        r=11.36
        x=u+r*np.cos(a);z=4.18+4.19*np.sin(a)
        low=np.stack((x,np.zeros_like(x),z),axis=-1)
        hi=low.copy();hi[:,2]=9.
        p=low+[0,5.439,0];q=low-[0,5.439,0]
        f.add(triangles(quads(p[:-1],p[1:],q[1:],q[:-1]),'50453c',8))
        for side in [-1,1]:
            add=np.array([0.,5.44*side,0.])
            v=low+add;h=hi+add
            f.add(triangles(quads(v[:-1],h[:-1],h[1:],v[1:]),'6f5648',8))
            for j in range(20):
                p,q=v[j],v[j+1];d=q-p
                h=.74 if j in (9,10) else .49
                f.box(.5*(p+q)+[0,.125*side,h*.36],(np.linalg.norm(d)-.028,.39,h),('8f7d6b','857565','a5917b')[j%3],0,yrot(-atan2(d[2],d[0])))
    a=Assembly();a.place(f,[0,-230,0],RAIL_R)
    return a.finish()
def fixed(s):promote(s,viaduct()[0])
def mesh():return viaduct()[1]

# ---------- Coal-fired three-coupled engines and period compartment stock ---------
LIV=('28443a','583932','2c3d4b')
CARR=('503b32','4e383c','343b43')
def train_pose(t):
    x0=track(t)
    # Wrap only beyond the built strip; no train shares the same position or overtakes.
    x=np.array([x0,1004.-17.7*t,x0-1472.])
    x=(x+1646.)%3292.-1646.
    positions=np.stack((x,rail(x)+[2.55,-2.55,2.55],np.full_like(x,10.6)),axis=-1)
    angles=[RAIL_R,zrot(RAIL_ANGLE+pi),RAIL_R]
    return positions,angles
@lru_cache(None)
def railwheel(radius,lod,red=False):
    p=Part();r=radius
    c='743728' if red else IRON
    if lod==0:
        p.cyl((0,0,0),r,.167,c,6,AXIS)
        return p
    p.add(rim(0,0,0,r-.054,.054,.071,'998676',13,36 if lod>1 else 18))
    p.add(rim(0,0,0,r-.113,.048,.059,c,14,32 if lod>1 else 16))
    for i in range(8):
        q=i*pi/8;d=(r-.115)*np.array([cos(q),0,sin(q)])
        p.line(-d,d,.031 if red else .022,c,6,True)
    p.cyl((0,0,0),.144,.199,'895943',6,AXIS)
    p.cyl((0,0,0),.09,.222,'b09770',2,AXIS)
    if red:
        p.box((0,0,-.57*r),(.36,.111,.245),'453934',13)
        p.cyl((0,0,.305),.088,.268,STEEL,13,AXIS)
    return p
@lru_cache(None)
def locomotive(kind,lod):
    f=Part();main=LIV[kind]
    f.box((-.62,0,1.23),(9.95,2.59,.34),BLACK,6)
    f.box((-.60,0,1.49),(10.1,2.76,.135),IRON,13)
    f.box((-.62,0,.927),(9.41,1.14,.56),IRON,6)
    f.cyl((.36,0,2.39),.945,6.77,main,14,BOILER)
    f.cyl((3.19,0,2.39),.974,1.77,'272a28',13,BOILER)
    f.cyl((4.08,0,2.39),.925,.17,IRON,6,BOILER)
    f.cyl((4.17,0,2.39),.781,.065,BLACK,13,BOILER)
    f.cyl((3.07,0,3.71),.305,1.40,BLACK,15)
    f.cyl((3.07,0,4.395),.401,.158,IRON,6)
    f.cyl((3.07,0,4.44),.42,.047,BRASS,2)
    for i,x in enumerate((-1.94,.86)):
        f.cyl((x,0,3.4),.39,.55,BRASS if i else main,2 if i else 14)
        f.sphere((x,0,3.676),(.39,.39,.25),'bb8747' if i else main,2 if i else 14,low=lod<2)
    f.box((-4.15,0,2.02),(2.63,2.54,1.11),main,14)
    f.box((-4.15,0,3.77),(2.61,2.58,.18),main,14)
    f.box((-4.15,0,3.96),(2.89,2.82,.194),BLACK,9)
    f.box((-2.98,0,3.105),(.14,2.53,1.35),main,14)
    f.box((-5.45,0,3.105),(.14,2.53,1.35),main,14)
    for side in [-1,1]:
        f.box((-4.12,side*1.21,3.12),(2.35,.067,1.12),'825b39',4)
        for x in (-5.35,-4.6,-3.75,-3.04):
            f.box((x,side*1.27,3.13),(.14,.13,1.2),main,14)
        f.box((-.67,side*1.334,1.395),(9.96,.108,.105),'8e3223',14)
        f.cyl((2.85,side*1.068,1.025),.295,1.32,IRON,13,BOILER)
        f.box((4.36,0,1.10),(.29,2.81,.39),'922d20',14)
        f.cyl((4.72,side*.85,1.124),.147,.6,BLACK,13,BOILER)
        f.cyl((5.01,side*.85,1.124),.237,.097,IRON,6,BOILER)
        f.cyl((4.372,side*1.104,1.803),.175,.278,BLACK,6,BOILER)
        f.cyl((4.53,side*1.104,1.803),.139,.065,WARM,16,BOILER)
    f.cyl((4.295,0,3.31),.256,.37,BRASS,2,BOILER)
    f.cyl((4.49,0,3.31),.211,.035,'ffdb94',16,BOILER)
    if lod==0:return f
    # Polished hoop bands, smokebox dogs, copper plumbing, steam whistle and valve stand.
    for i,x in enumerate((-2.64,-1.76,-.82,.122,1.048,1.98,2.39,3.96)):
        f.cyl((x,0,2.39),.977 if i<6 else .999,.038 if i<6 else .044,BRASS,2,BOILER)
    for r,col in [(.87,STEEL),(.74,BRASS),(.20,BRASS)]:f.loop((4.215,0,2.39),r,.018,col,2,BOILER,36)
    for i in range(15):
        a=i*tau/15;f.box((4.235,.794*cos(a),2.39+.794*sin(a)),(.065,.077,.085),BRASS if i%4==0 else STEEL,6,xrot(a))
    for a in np.arange(3)*pi/3:
        d=.17*np.array([0.,cos(a),sin(a)])
        f.line((4.263,0,2.39)-d,(4.263,0,2.39)+d,.021,BRASS,2)
    f.cyl((4.32,0,2.39),.071,.182,STEEL,6,BOILER)
    f.cyl((3.07,0,3.412),.437,.18,BLACK,6)
    f.cyl((3.07,0,3.452),.446,.052,BRASS,2)
    f.cyl((-2.60,.22,3.65),.058,.877,BRASS,2)
    f.cyl((-2.6,.22,4.04),.109,.25,GOLD,2)
    for side in (-1,1):
        for z,y,r,c in [(2.56,.992,.034,BRASS),(1.72,1.10,.045,'a66041'),(1.638,1.18,.028,STEEL)]:
            f.line((-2.89,side*y,z),(3.94,side*y,z),r,c,2)
            for x in [-2.24,-.95,.34,1.62,2.9,3.88]:
                f.cyl((x,side*y,z),r+.016,.08,GOLD,2,BOILER)
                f.line((x,side*y,z),(x,side*.65,z),.023,STEEL,6)
        for x in [2.39,3.31]:f.cyl((x,side*1.068,1.025),.315,.055,BRASS,2,BOILER)
        for x in (-2.31,-.51,1.29):
            f.loop((x,side*.889,.844),.904,.057,'57423d',6,AXIS,16,.21,pi-.21)
            f.loop((x,side*.925,.844),.952,.022,BRASS,2,AXIS,17,.21,pi-.21)
        for z in [1.72,2.42,2.594,3.66,3.844]:
            f.box((-4.189,side*1.30,z),(2.528,.04,.032),BRASS,2)
        for x in (-5.25,-3.03):
            f.line((x,side*1.353,1.56),(x,side*1.353,3.71),.029,GOLD,2)
        for i in range(4):f.box((-4.94,side*1.292,.427+.233*i),(.780,.314,.063),IRON,6)
        f.line((-5.345,side*1.315,.42),(-5.345,side*1.315,1.57),.041,IRON,6,True)
        if lod<2:continue
        for x in np.arange(-5.18,4.23,.223):
            f.cyl((x,side*1.402,1.495),.024,.037,'a6957e',6,AXIS)
        for x in (-5.13,-4.72,-4.29,-3.86,-3.43):
            f.cyl((x,side*1.347,2.095),.038,.032,BRASS,2,AXIS)
        f.box((-4.14,side*1.334,2.08),(.9,.042,.35),BRASS,2)
        f.box((-4.14,side*1.359,2.08),(.829,.018,.281),BLACK,14)
        for x in (-4.40,-4.24,-4.08,-3.92):f.box((x,side*1.374,2.08),(.064,.025,.15),BRASS,2,yrot(.22))
        # Cab sill, driver silhouette, lapel and peaked cap.
        f.sphere((-4.10,side*1.17,3.12),(.136,.146,.165),'995e43',11)
        f.cyl((-4.1,side*1.17,3.27),.167,.082,BLACK,10)
        f.sphere((-4.11,side*1.19,2.794),(.229,.159,.245),'333d47',10)
        f.line((-4.10,side*1.256,2.902),(-3.77,side*1.31,2.58),.071,IRON,10)
    return f

@lru_cache(None)
def stock(kind,lod,tender):
    p=Part();c=CARR[kind];l=5.4 if tender else 11.75
    p.box((0,0,1.04),(l,2.74,.3),BLACK,6)
    p.box((0,0,1.64),(l-.23,2.67,1.01),LIV[kind] if tender else c,14 if tender else 1)
    p.box((0,0,.78),(l-.64,1.53,.41),IRON,6)
    if tender:
        p.box((0,0,2.31),(l-.27,2.65,.49),LIV[kind],14)
        p.sphere((0,0,2.54),(2.41,1.22,.53),BLACK,15,low=not lod)
        if lod:
            rng=np.random.default_rng(kind+43)
            for i in range(64):
                x,y=rng.uniform(-2.17,2.17),rng.uniform(-1.,1.)
                p.sphere((x,y,2.74+.31*max(0.,1.-x*x*.18-y*y*.72)),(.23,.24,.206),'383638' if i%3 else '191b1b',15,low=True)
    else:
        p.box((0,0,2.745),(l-.28,2.48,1.34),'b98451',4)
        p.box((0,0,3.487),(l-.23,2.68,.293),c,1)
        p.box((0,0,3.705),(l-.05,2.957,.21),'474443',9)
        p.box((0,0,3.901),(l-.15,2.14,.20),'3f4241',9)
        for x in (-5.64,5.64):
            p.box((x,0,2.73),(.225,2.695,1.37),c,1)
            p.box((x,0,1.879),(.425,1.06,2.407),IRON,6)
        for x in np.linspace(-5.43,5.43,10):
            p.box((x,0,2.763),(.278,2.668,1.32),c,1)
    for s in (-1,1):
        for z in (1.279,1.999):p.box((0,s*1.344,z),(l-.331,.04,.048),BRASS,2)
        if not lod:continue
        if not tender:
            p.box((0,s*1.362,3.427),(11.41,.07,.052),GOLD,2)
            for j,x in enumerate(np.linspace(-4.822,4.822,9)):
                p.box((x,s*1.31,2.731),(.927,.041,1.013),GLASS if j%4==2 else ('e4b374' if j%3 else 'ab855f'),17 if j%4==2 else 4)
                p.box((x,s*1.361,3.07),(.971,.052,.065),c,1)
                p.box((x-.439,s*1.35,1.61),(.043,.042,.71),BRASS,2)
                p.box((x,s*1.366,1.59),(.81,.06,.42),'724633',1)
                p.box((x+.291,s*1.393,1.817),(.14,.054,.048),GOLD,2)
        for x in [l*.31,-l*.31]:
            p.box((x,s*1.09,.73),(l*.27,.16,.141),IRON,6)
        p.box((0,s*1.267,.83),(l*.88,.41,.063),'514337',1)
    p.cyl((-l*.529,0,1.05),.087,.69,IRON,6,BOILER)
    return p
@lru_cache(None)
def rod(len_,r,c):
    p=Part();p.box((0,0,0),(len_,r,r*1.29),c,13)
    for j in [-1,1]:
        p.cyl((j*len_*.5,0,0),r*1.18,r*1.11,IRON,6,AXIS)
        p.cyl((j*len_*.5,0,0),r*.644,r*1.46,GOLD,2,AXIS)
    return p

def trains(A,t,cam):
    P,R=train_pose(t)
    for i,(p,rot) in enumerate(zip(P,R)):
        d=np.linalg.norm(cam.eye-p)
        lod=2 if d<83 else (1 if d<178 else 0)
        def emit(obj,pos,turn=EYE):
            A.place(obj,world(p,rot,pos),rot@turn)
        emit(locomotive(i,lod),(0,0,0))
        speed=(17.7 if i==1 else 21.)*DIST
        length=t*speed+2.15*i
        for side in (-1,1):
            ph=length/.841+(pi*.5 if side<0 else 0)
            for x in (-2.31,-.51,1.29):
                emit(railwheel(.841,lod,True),(x,side*.784,.841),yrot(ph))
            for x in (-4.66,2.844,3.98):
                emit(railwheel(.50,1 if lod>1 else 0),(x,side*.784,.5),yrot(length/.5))
            if lod:
                off=.305*sin(ph);h=.841+.305*cos(ph)
                emit(rod(3.60,.118,STEEL),(-.51+off,side*.996,h))
                x=-.51+off
                angle=math.asin((h-1.025)/2.41)
                x2=x+2.41*cos(angle)
                emit(rod(2.41,.114,'a29d92'),((x+x2)/2.,side*1.154,(h+1.025)*.5),yrot(angle))
                emit(rod(1.275,.08,'aca48d'),(x2+.6375,side*1.154,1.025))
        emit(stock(i,lod,True),(-8.817,0,0))
        for j in range(5):
            shift=-8.817 if j==0 else -17.92-(j-1)*12.43
            if j:emit(stock(i,1 if lod and j<4 else 0,False),(shift,0,0))
            wheelset=([-1.84,0,1.84] if not j else [-4.19,-2.86,2.86,4.19])
            for x in wheelset:
                for s in (-1,1):
                    emit(railwheel(.456,1 if lod>1 and j<2 else 0),(shift+x,s*.784,.456),yrot(length/.456))
        if d<1950 or i==0:
            # True time-of-emission world positions; exhaust stays behind a moving stack.
            age=(t+np.arange(98)*.052)%5.096;seed=np.round((t-age)*25)
            a=age;off=hash1(seed+157*i)-.5
            q=np.stack([3.07-a*speed+.54*a,-.45*a+off*(.18+a),4.59+2.036*a+.31*off*a],axis=1)
            puff=world(p,rot,q)
            A.smoke(puff,.61+a*(1.61+.77*off),'292a2b',(.64+.26*off)*(1.-a/5.096)**1.5,0)
            if lod:
                A.smoke(world(p,rot,[[4.546,0,3.31],[4.606,1.104,1.803],[4.606,-1.104,1.803]]),[1.18,.572,.572],'ffbd65',[.36,.27,.27],2)
                for sign in [-1,1]:
                    a=(t+np.arange(27)*.049)%1.323
                    emit_phase=(t-a)*speed/.841+(pi*.5 if sign<0 else 0)
                    q=np.stack([3.31-a*speed,sign*(1.06+2.78*a),.711+1.38*a*a],axis=1)
                    A.smoke(world(p,rot,q),.215+1.34*a,'dddddb',(.149+.102*np.sin(emit_phase))*(1.-a/1.323),1)
                if i==0:
                    for onset in [16.60,18.63]:
                        whistle(A,t,onset,p,rot,[-2.60,.22,4.17],speed)
def whistle(A,t,onset,p,R,source,speed):
    if t<onset or t>onset+2.0:return
    age=t-onset-np.arange(21)*.024
    a=age[(age>=0)&(age<1.51)]
    # A pressured first jet, then curl into the slipstream rather than a straight cone.
    n=hash1(np.round((t-a)*1000.))-.5
    gust=.35*np.sin(10.*a+onset)*a
    q=np.stack([-.56*speed*a*(1.-np.exp(-3.1*a))+n*a*.97, .47*a+gust+n*.91*a,1.68*(1.-np.exp(-8.26*a))+2.14*a+.27*np.sin(a*7.)+n*1.49*a],axis=1)+source
    A.smoke(world(p,R,q),.138+(1.75+.89*n)*a,'d6d9d6',(.194+.099*n)*(1.-a/1.51)**1.42,1)

# ---------- Packet steamer. Rib-lofted hull, paddle buckets, hinged stacks -------------
def voyage(t):
    # Crossing the hero mark at survey velocity. Throttle down to clear the later bridge camera.
    a=max(0.,t-16.)
    x=float(ship(t)[0])-3.9*(a-2.5*(1.-exp(-a/2.5)))
    # Off-centre at the first broadside, then take the centre opening.
    y=float(river(x))-9.*(1.-smooth((t-16.)/7.))
    speed=9.-3.9*(1.-exp(-a/2.5))
    dy=-.18+(52./270.)*cos(x/270.)
    if 16.<t<23.:
        k=(t-16.)/7.;dy+=54.*k*(1.-k)/(7.*speed)
    d=min(abs(x-b) for b in BRIDGES)
    stow=1.-smooth((d-27.)/24.)
    return V([x,y,-4.6]),zrot(atan2(dy,1)),speed*sqrt(1+dy*dy),stow
@lru_cache(None)
def packet(lod):
    f=Part()
    # Oak planking over stations, with a slightly flaring bow.
    x=np.array([-17.6,-17.,-16.,-14.,-11.,-7.,-.4,7.,11.9,14.4,16.5,18.,19.3])
    w=np.array([.11,1.67,2.43,2.91,3.17,3.26,3.28,3.24,2.91,2.36,1.55,.87,.012])
    sheer=np.array([.26,.22,.13,.1,.03,0,0,.07,.14,.25,.44,.58,.67])
    stations=[(-1.82,.52),(-.71,.86),(.11,.934),(.42,.965),(.57,.974),(1.21,.986),(1.46,.992),(1.547,1.),(1.912,.99),(2.00,1.03)]
    hullcols=['74382c','893b2e','722b24','c0ae8a','303b41','23303b',BRASS,'29333b','c49c68']
    for side in [-1,1]:
        profile=np.array([np.stack([x,side*w*k,z+sheer*(.37+z*.336)],axis=-1) for z,k in stations])
        for i,(p,q) in enumerate(zip(profile[:-1],profile[1:])):
            f.add(triangles(quads(p[:-1],q[:-1],q[1:],p[1:]),hullcols[i],2 if i in [6,8] else 1))
        p=profile[-1];q=p*[1.,0.,1.]
        f.add(triangles(quads(p[:-1],q[:-1],q[1:],p[1:]),'93704e',1))
        if lod:
            for i in range(len(x)-1):
                a=p[i];b=p[i+1]
                for z in [.34,.88]:
                    f.trim(a+[0,0,z],b+[0,0,z],.031,GOLD if z>.6 else IRON,2)
                for k in range(max(1,int((x[i+1]-x[i])/.87))):
                    pos=lerp(a,b,k/max(1,int((x[i+1]-x[i])/.87)))
                    f.trim(pos,pos+[0,0,.896],.026,IRON,6)
            for xx in np.arange(-14.,14.,1.7):
                yy=side*np.interp(xx,x,w)*.997
                h=1.154+np.interp(xx,x,sheer)
                f.cyl((xx,yy,h),.203,.078,BRASS,2,AXIS)
                f.cyl((xx,yy+side*.054,h),.14,.056,'cb925c',4,AXIS)
            for xx in (-13.9,13.9,15.3):
                yy=np.interp(xx,x,w)*.639*side
                f.cyl((xx,yy,2.36),.135,.542,IRON,6)
                f.cyl((xx,yy,2.658),.214,.084,BLACK,6)
        f.box((-2.10,side*3.48,2.14),(6.22,2.47,.184),'434542',6)
        # Open semicircular paddle guard and fan-shaped brass staves.
        f.box((-2.10,side*4.46,2.76),(3.47,.181,.45),'465250',14)
        if lod:
            f.loop((-2.1,side*4.66,1.38),2.27,.114,IRON,6,AXIS,40,.034,pi-.034)
            f.loop((-2.1,side*4.735,1.38),2.32,.032,GOLD,2,AXIS,40,.034,pi-.034)
            for a in np.linspace(.28,pi-.28,13):
                d=np.array([cos(a),0,sin(a)]);c=np.array([-2.1,side*4.677,1.38])
                f.line(c+d*.45,c+d*2.24,.037,BRASS,2)
            f.cyl((-2.1,side*4.759,1.38),.38,.13,'3a4f51',14,AXIS)
            f.cyl((-2.1,side*4.829,1.38),.237,.04,BRASS,2,AXIS)
        f.cyl((7.4,side*2.1,4.42),.123,.238,WARM if side<0 else 'f27942',5 if side<0 else 7)
    for xx,span in [(-8.,11.1),(5.38,8.96)]:
        f.box((xx,0,2.48),(span,4.21,.905),'663d2a',1)
        f.box((xx,0,3.402),(span-.11,4.10,1.047),'c3864d',4)
        f.box((xx,0,3.99),(span+.59,4.96,.218),'655944',1)
        f.box((xx,0,4.063),(span+.66,5.01,.069),'a58c68',2)
        for s in [-1,1]:
            f.box((xx,s*2.152,2.91),(span,.078,.09),GOLD,2)
            for u in np.linspace(-span/2.,span/2.,int(span*.95)+2):
                f.box((xx+u,s*2.14,3.44),(.164,.143,1.12),'604231',1)
                if lod:
                    f.box((xx+u+.201,s*2.10,3.613),(.04,.072,.59),'735138',1)
                    f.box((xx+u,s*2.34,4.42),(.049,.059,.694),BLACK,6)
            if lod:
                for h in (4.55,4.76):
                    f.box((xx,s*2.34,h),(span,.063,.043),BRASS,2)
                f.box((xx,s*2.135,3.65),(span,.081,.048),'6f4937',1)
    f.box((5.99,0,4.42),(4.3,3.53,.78),'4e3c32',1)
    f.box((5.99,0,5.122),(4.23,3.46,.774),'d8b17b',4)
    f.box((5.99,0,5.60),(4.801,3.94,.18),'4c4f4b',9)
    f.box((5.99,0,5.704),(4.875,3.96,.066),BRASS,2)
    for s in [-1,1]:
        for j in range(6):
            f.box((3.91+.818*j,s*1.75,5.08),(.122,.15,.88),'613d29',1)
        f.box((8.133,s*.43,5.08),(.12,.129,.88),'613d29',1)
        for j in range(3):
            f.cyl((-12.4+1.03*j,s*1.18,4.52),.29,.867,'b49053',2)
            f.sphere((-12.4+1.03*j,s*1.18,4.93),(.315,.313,.293),'aa894f',2,low=True)
            f.cyl((-12.19+1.03*j,s*1.18,4.947),.241,.30,BLACK,6,BOILER)
        f.box((-.98,s*2.709,2.201),(.24,.29,.574),IRON,6)
        if lod:
            for j in range(4):
                xx=10.64+(j%2)*1.26;yy=s*(.57+(j//2)*1.07)
                f.box((xx,yy,2.681),(1.22,1.03,1.108),'825b38',1)
                f.box((xx,yy,3.235),(1.241,.967,.063),'9c744d',1)
                f.line((xx-.57,yy+s*.515,2.20),(xx+.57,yy+s*.515,3.18),.044,'b58b5b',1,True)
            for j in range(3):
                c=(-11.41+3.13*j,s*2.31,3.089)
                f.loop(c,.319,.077,'ae5835',14,AXIS,18)
                for a in [0.,pi/2.,pi,pi*1.5]:
                    f.box(np.array(c)+[.319*cos(a),0,.319*sin(a)],(.175,.159,.114),'ead6ac',18,yrot(-a))
    if lod:
        for xx in [-15.5,15.4]:
            f.box((xx,0,2.45),(.79,1.68,.409),IRON,6)
            f.cyl((xx,0,2.903),.284,1.35,'71553a',1,AXIS)
            for s in [-1,1]:f.cyl((xx,s*.69,2.901),.432,.067,BRASS,2,AXIS)
        for xx in [-10.,8.06,15.31]:
            f.cyl((xx,0,4.46 if xx!=15.31 else 3.46),.12,.37,WARM,5)
    return f
@lru_cache(None)
def funnel(lod):
    f=Part()
    f.cyl((0,0,2.91),.632,5.82,'373b39',15)
    f.cyl((0,0,4.39),.659,1.26,'8e392b',14)
    for h in (.18,2.84,3.73,5.01,5.59):
        f.cyl((0,0,h),.699,.109 if h<5.5 else .247,'b38349' if h<5.5 else BLACK,2 if h<5.5 else 6)
    f.cyl((0,0,5.797),.544,.073,BLACK,15)
    if lod:
        for h in np.arange(.55,5.41,.33):f.line((-.74,-.226,h),(-.74,.226,h),.023,'966742',2)
        for s in [-1,1]:
            f.line((-.74,.216*s,0),(-.74,.216*s,5.45),.024,BRASS,2)
            for h in np.arange(1,5.,.5):f.line((-.74,.216*s,h),(-.48,.216*s,h),.021,BRASS,2)
    return f
@lru_cache(None)
def paddle(lod):
    f=Part()
    f.cyl((0,0,0),.211,1.474,IRON,6,AXIS)
    n=12
    for j in range(n):
        a=j*tau/n;d=V([cos(a),0,sin(a)])
        f.box(1.91*d,(.421,1.02,.135),'784a2d',1,yrot(-a))
        for s in [-1,1]:
            f.line([0.,s*.385,0],d*1.911+[0.,s*.385,0],.059,'87513b',6,True)
    if lod:
        for side in [-1,1]:f.add(rim(0,side*.38,0,1.63,.069,.043,IRON,6,28))
    return f
@lru_cache(None)
def mast(lod):
    p=Part();p.cyl((0,0,3.994),.09,8.12,'735239',1)
    for h in [2.48,5.79,7.91]:p.cyl((0,0,h),.147,.147,BRASS,2)
    p.cyl((0,0,8.21),.127,.168,WARM,5);p.line((0,-1.42,6.76),(0,1.42,6.76),.052,'836348',1)
    return p
def boats(A,t,cam):
    p,R,speed,stow=voyage(t)
    lod=int(np.linalg.norm(cam.eye-p)<186.)
    A.place(packet(lod),p,R)
    for s in [-1,1]:
        center=world(p,R,(-2.1,3.986*s,1.38))
        A.place(paddle(lod),center,R@yrot((t-8.)*tau/(.32*12.)+.068))
    for j,x in enumerate([-.182,-5.427]):
        q=np.array([x,0.,4.12])
        hinge=yrot(-.125-stow*(pi*.5-.132))
        A.place(funnel(lod),world(p,R,q),R@hinge)
        if stow<.91:
            src=q+hinge@[0.,0.,5.89]
            a=(t+np.arange(86)*.105)%9.03
            h=hash1(np.round((t-a)*11.03)+j)-.5
            pts=src+np.stack([-speed*.785*a,.48*a+h*(.2+a*.838),a*1.51+.49*np.sin(a*1.64)+h*a*.531],axis=1)
            A.smoke(world(p,R,pts),.74+.994*a*(1.+.46*h),'463f37',(.28+.14*h)*(1.-a/9.03)**1.34*(1.-stow),0)
            if j==0:whistle(A,t,11.90,p,R,[.57,.42,5.41],speed)
    for j,x in enumerate([-13.36,12.7]):
        base=np.array([x,0.,4.19 if j==0 else 2.18])
        rot=yrot((1 if j==0 else 1)*stow*1.51)
        A.place(mast(lod),world(p,R,base),R@rot)
        if lod:
            g=Part()
            for end in [[x-4.,-1.87,2.35],[x+3.,1.87,2.35],[x-2.,1.76,2.35],[x+2.5,-1.8,2.35]]:
                g.line(base+rot@[0,0,7.75],end,.025,'59493a',1)
            A.place(g,p,R)
    if lod:
        # Each paddle releases a fan of short white shards and atomized mist.
        for s in [-1,1]:
            i=np.arange(228)
            a=(t-8.+(i%3)*.32+(i//3)*.001339)%.96
            h=hash1(i+3)-.5;g=hash1(i*42.+6)
            side=(-1)**i
            local=np.stack([-2.15+1.4*side-a*(4.21+2.*g),s*(4.+h+.612*a),.015+(1.91+g*2.67)*a-5.64*a*a],axis=1)
            keep=local[:,2]>.02;local=local[keep];a=a[keep]
            wide=(.024+.063*g[keep])[:,None]*np.array([1.,.15,.24])
            up=np.stack([-.16-.11*a,np.full(len(a),.028),.23-.64*a],axis=1)
            face=np.stack([local-wide,local+wide,local+up],axis=1)
            A.raw.append(triangles(world(p,R,face),'ccd3cf',18))
            A.smoke(world(p,R,local[::5]),.33+.73*a[::5],'b7c9c6',.22*(1.-a[::5]),1)

# ---------- Eighty individual cabs; one close four-wheel brougham -------------------
CAB_PAINT=('571f28','2c4542','353e4f','472f2a','463a31','1d3236','3a303a')
HORSE_PAINT=('7d4025','5c3924','392c29','917566','56301c','5a4738','ad8763')
def body_shell(p,x,y,z,segments,corner,c,m):
    # Convex rounded panel carriage. Vary the footprint over height for a tucked waist.
    q=[]
    for h,l,d in segments:
        row=[]
        for u,v,a in ((1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,1.5*pi)):
            for b in np.linspace(a,a+pi/2,5):
                row.append([x+u*(l-corner)+corner*cos(b),y+v*(d-corner)+corner*sin(b),z+h])
        q.append(row)
    p.add(surface(np.array(q),c,m,False))
@lru_cache(None)
def cab(kind,lod):
    f=Part();body=CAB_PAINT[kind];bright='ac8652';roof='302722'
    x=-1.422
    f.box((-1.026,0,.799),(3.06,1.039,.209),BLACK,1)
    f.box((x,0,1.224),(2.259,1.384,.707),body,14)
    f.box((x,0,2.011),(2.199,1.421,.927),GLASS if kind%3 else '654630',12 if kind%3 else 4)
    f.box((x,0,2.543),(2.561,1.742,.151),roof,9)
    f.box((.017,0,1.339),(.781,1.432,.581),body,14)
    f.box((.524,0,1.068),(.51,1.25,.161),'533928',1)
    f.box((.044,0,1.702),(.62,1.355,.197),'4e2d1d',10)
    for s in [-1,1]:
        for dx in (-1.088,-.443,.443,1.088):f.box((x+dx,s*.719,2.012),(.114,.092,.944),body,14)
        for z in (1.59,2.396):f.box((x,s*.719,z),(2.329,.147,.137),body,14)
        f.line((.29,s*.618,1.037),(3.169,s*.435,1.101),.043,'754c2d',1)
        f.box((-2.583,s*.704,1.64),(.118,.127,.251),'ae472b',7)
    # Coachman's silhouette.
    suit='353339' if kind%2==0 else '404347'
    f.sphere((.078,0,2.061),(.201,.245,.351),suit,10,yrot(.143),low=lod<2)
    f.sphere((.159,0,2.453),(.135,.121,.166),'af7451',11,low=lod<2)
    f.cyl((.133,0,2.674),.169,.227,BLACK,10)
    f.cyl((.133,0,2.567),.224,.039,BLACK,10)
    if lod==0:return f
    f.box((x,0,2.628),(2.379,1.557,.089),BLACK,9)
    f.box((x,0,.94),(2.161,1.331,.22),body,14)
    f.box((x,0,1.594),(2.337,1.491,.039),BRASS,2)
    f.box((x,0,2.462),(2.463,1.693,.047),BRASS,2)
    f.box((.018,0,1.76),(.62,1.356,.078),'533425',10)
    f.cyl((.133,0,2.598),.173,.062,'694930',10)
    for j,(xx,r) in enumerate(((-1.93,.712),(.181,.526))):
        f.cyl((xx,0,r),.089,1.999,BLACK,6,AXIS)
        for s in [-1,1]:
            f.box((xx,s*.711,r+.107),(.781,.089,.092),IRON,6)
            f.line((xx-.39,s*.711,r+.108),(xx-.51,s*.711,.883),.032,IRON,6,True)
            f.line((xx+.39,s*.711,r+.108),(xx+.51,s*.711,.883),.032,IRON,6,True)
    for s in [-1,1]:
        y=s*.769
        # Recessed door and lower field.
        f.box((x,y,1.204),(.937,.072,.732),body,14)
        f.box((x,s*.807,1.204),(.781,.034,.495),'48222a' if not kind else body,14)
        f.box((x,s*.881,.69),(.922,.321,.061),IRON,6)
        f.box((x,s*.932,.724),(.794,.186,.034),'765539',1)
        for dx in (-.441,.441):
            f.box((x+dx,s*.815,1.218),(.028,.028,.66),bright,2)
            f.box((x+dx,s*.783,1.998),(.024,.03,.763),bright,2)
            f.line((x+dx*.84,s*.76,.915),(x+dx*.84,s*.883,.675),.031,BLACK,6,True)
        for z in [.893,1.548,2.393]:f.box((x,s*.819,z),(.901,.019,.027),GOLD,2)
        f.box((x+.294,s*.856,1.502),(.172,.073,.044),GOLD,2)
        f.box((x-.84,s*.735,2.00),(.089,.032,.717),'a4563b',10)
        for dx in (-1.114,1.114):
            f.line((x+dx*.95,s*.717,1.599),(x+dx,s*.724,2.434),.021,BRASS,2)
        f.box((.337,s*.141,1.781),(.529,.188,.198),suit,10,yrot(.218))
        f.line((.584,s*.138,1.709),(.625,s*.151,1.228),.089,BLACK,10)
        f.sphere((.687,s*.155,1.188),(.159,.094,.082),'3e2824',10,low=True)
        f.line((.14,s*.197,2.24),(.279,s*.248,1.963),.079,suit,10)
        f.line((.276,s*.247,1.971),(.539,s*.209,2.101),.062,suit,10)
        f.sphere((.553,s*.205,2.101),(.082,.066,.063),'71442b',11,low=True)
        # Running lamps with hand-turned chimneys and warm glass.
        f.line((-.175,s*.641,1.711),(-.12,s*.86,1.848),.023,BRASS,2)
        f.cyl((-.133,s*.854,1.927),.088,.198,'ffcb82',5)
        for z in (1.811,2.038):
            f.cyl((-.133,s*.854,z),.105,.039,BRASS,2)
        f.cyl((-.133,s*.854,2.082),.066,.077,BLACK,6)
        f.line((-.21,s*.43,.932),(.79,s*.631,1.029),.046,IRON,6)
        if lod<2:continue
        # Lacquer pinstripes, hand rail, curb step, crest and moulded half-rounds.
        for z in (1.021,1.409):
            f.box((x,s*.835,z),(.719,.014,.013),GOLD,2)
            for dx in (-.352,.352):f.box((x+dx,s*.836,1.219),(.011,.013,.392),GOLD,2)
        f.loop((x,s*.846,1.217),.141,.011,BRASS,2,AXIS,24)
        for a in np.arange(8)*pi/4:
            d=V([cos(a),0,sin(a)])
            f.line(V([x,s*.856,1.217])+.05*d,V([x,s*.856,1.217])+.119*d,.009,GOLD,2)
        f.cyl((x,s*.854,1.217),.039,.02,BRASS,2,AXIS)
        for yy in [.84,.88]:
            f.box((x,s*yy,2.533),(2.39,.017,.038),'73513a',1)
        for dx in (-1.061,1.061):
            f.line((x+dx,s*.667,2.624),(x+dx,s*.667,2.793),.019,BLACK,6)
        f.line((x-1.061,s*.667,2.793),(x+1.061,s*.667,2.793),.019,'8f6b48',2)
        for xx in (-.047,-.212):
            for yy in (.807,.904):
                f.line((xx,s*yy,1.832),(xx,s*yy,2.026),.011,BRASS,2)
        f.box((-2.551,s*.361,2.019),(.05,.572,.696),'2b211a',1)
        f.box((-2.594,s*.361,2.019),(.064,.515,.652),'604934',4)
        f.box((-2.641,s*.362,2.02),(.021,.548,.046),'372a20',1)
        for z in (.98,1.062,1.421):f.box((-2.57,s*.365,z),(.039,.619,.026),BRASS,2)
        for h in (1.07,1.475):
            f.box((x-.474,s*.833,h),(.066,.048,.093),BRASS,2)
        for z in (1.81,2.051):
            f.cyl((-2.644,s*.725,z),.081,.081,BRASS,2)
        f.cyl((-2.644,s*.725,1.928),.067,.191,'ef8e51',7)
        # Dark mirrored main pane: two smaller lamps behind curtains, lacquered sash.
        f.box((x,s*.743,1.995),(.756,.037,.672),'374049',12)
        f.box((x,s*.761,2.319),(.765,.014,.084),'79573c',4)
        for pane in (-.791,0.,.791):
            f.box((x+pane,s*.789,2.26),(.509 if pane else .762,.035,.039),'66412c',1)
        for pane in (-.734,.734):
            f.box((x+pane,s*.788,1.936),(.027,.028,.569),BRASS,2)
        # Crimson curtains along the near field; fold highlights.
        for k in range(5):
            v=x-.37+.029*k
            f.box((v,s*.771,2.012),(.036,.052,.665),'7c3529' if k%2 else '974339',10)
        f.line((.022,s*.263,2.30),(.05,s*.119,2.188),.042,'5c3e35',10)
        f.sphere((.17,s*.117,2.413),(.034,.031,.051),'915737',11)
        f.sphere((.265,s*.057,2.486),(.022,.015,.009),BLACK,11)
        f.sphere((.172,s*.092,2.348),(.069,.039,.073),'5e3b29',11)
        # Tapered shafts with brass bands.
        for q in (.11,.49,.931):
            pt=lerp(np.array([.29,s*.618,1.037]),np.array([3.169,s*.435,1.101]),q)
            f.cyl(pt,.051,.068,GOLD,2,BOILER)
    if lod>1:
        f.sphere((.286,0,2.43),(.031,.037,.057),'b87b56',11)
        f.sphere((.26,0,2.372),(.047,.081,.033),'482c20',11)
        f.sphere((.108,0,2.229),(.176,.226,.121),'654535',10)
        f.box((-.64,0,2.85),(.568,1.183,.365),'795038',1)
        for y in (-.471,.471):f.box((-.64,y,2.855),(.587,.08,.385),'39271e',1)
        for xx in (x-1.061,x+1.061):f.line((xx,-.667,2.793),(xx,.667,2.793),.018,BRASS,2)
        body_shell(f,x,0,.0,[(.867,.87,.53),(.91,1.112,.69),(1.24,1.144,.756),(1.536,1.171,.786),(1.577,1.152,.777)],.176,body,14)
        body_shell(f,x,0,.0,[(2.469,1.24,.83),(2.58,1.291,.874),(2.65,1.171,.783)],.17,roof,9)
    return f
@lru_cache(None)
def roadwheel(radius,lod):
    p=Part();r=radius
    if not lod:
        p.cyl((0,0,0),r,.096,BLACK,6,AXIS)
        p.cyl((0,0,0),.112,.162,'9f7544',2,AXIS)
        return p
    n=44 if lod>1 else 22
    p.add(rim(0,0,0,r-.021,.021,.047,'343532',13,n))
    p.add(rim(0,0,0,r-.067,.047,.044,'785034',1,n))
    spokes=7 if r>.60 else 6
    for i in range(spokes):
        d=V([cos(pi*i/spokes),0,sin(pi*i/spokes)])*(r-.078)
        p.line(-d,d,.023,'98673e',1,True)
        if lod>1:
            for k in [-1.,1.]:
                p.line(k*d*.87,k*d*.96,.026,'c09063',2)
    p.cyl((0,0,0),.118,.168,'754524',1,AXIS)
    p.cyl((0,0,0),.087,.207,BRASS,2,AXIS)
    p.cyl((0,0,0),.051,.235,BLACK,6,AXIS)
    if lod>1:
        for side in (-.038,.038):p.add(rim(0,side,0,r-.063,.008,.011,'cc9a64',2,36))
    return p

# ---------- Horse anatomy. Lofted bodies, animated haunch-to-hoof skin --------
@lru_cache(None)
def horse(kind,lod):
    f=Part();c=HORSE_PAINT[kind];mane='30251e';leather='35241a'
    n=20 if lod>1 else (12 if lod else 6)
    def shell(profile,paint=c,sections=n):
        f.add(sweep([(x,0.,z,w,h) for x,z,w,h in profile],paint,11,sections))
    shell([(1.472,1.349,.015,.01),(1.555,1.323,.245,.285),(1.72,1.343,.347,.381),(1.969,1.335,.349,.405),(2.17,1.295,.323,.353),(2.423,1.267,.368,.388),(2.723,1.299,.373,.415),(2.958,1.34,.328,.402),(3.126,1.379,.214,.26),(3.198,1.372,.023,.075)])
    shell([(2.471,1.377,.282,.183),(2.673,1.505,.335,.308),(2.863,1.696,.259,.289),(3.055,1.869,.185,.245),(3.258,1.949,.124,.156),(3.366,1.993,.043,.051)])
    shell([(3.126,1.92,.081,.096),(3.248,1.915,.161,.213),(3.362,1.88,.166,.203),(3.478,1.786,.115,.133),(3.598,1.687,.108,.098),(3.682,1.622,.118,.087),(3.715,1.582,.031,.027)])
    shell([(3.533,1.706,.101,.081),(3.655,1.629,.132,.112),(3.715,1.582,.099,.076),(3.749,1.559,.012,.017)],'50382c')
    shell([(1.778,1.57,.085,.085),(1.445,1.52,.115,.105),(1.235,1.379,.109,.114),(1.072,1.167,.079,.085),(.909,.978,.019,.021)],mane)
    shell([(2.56,1.689,.043,.036),(2.825,1.973,.086,.087),(3.057,2.087,.073,.074),(3.307,2.109,.033,.041)],mane)
    for s in [-1,1]:
        f.add(sweep([(3.274,.087*s,2.016,.061,.066),(3.281,.123*s,2.177,.036,.045),(3.321,.147*s,2.256,.003,.004)],c,11,7))
        if not lod:continue
        f.sphere((3.39,s*.154,1.925),(.033,.027,.038),'221b18',11,low=lod<2)
        f.sphere((3.672,s*.116,1.659),(.046,.018,.021),'291c18',11,yrot(.212),low=True)
        # Collar and leather breeching, brass rosettes.
        for a,b,r in [
            ((2.723,.365*s,1.159),(2.722,.324*s,1.54),.054),
            ((2.722,.324*s,1.54),(2.881,.219*s,1.863),.055),
            ((2.714,.364*s,1.438),(2.426,.389*s,1.411),.025),
            ((2.426,.389*s,1.411),(1.823,.371*s,1.383),.027),
            ((1.823,.371*s,1.383),(1.512,.271*s,1.298),.029),
            ((2.357,.391*s,1.079),(2.366,.379*s,1.488),.038),
            ((2.366,.379*s,1.488),(2.357,.173*s,1.68),.038),
            ((3.218,.133*s,2.047),(3.371,.177*s,1.82),.021),
            ((3.371,.177*s,1.82),(3.602,.121*s,1.623),.018),
            ((3.565,.111*s,1.777),(3.513,.122*s,1.649),.019)]:
            f.line(a,b,r,leather,1)
        for p in [(2.725,.41*s,1.255),(2.357,.422*s,1.381),(3.252,.159*s,2.005),(3.571,.149*s,1.649)]:
            f.cyl(p,.042,.034,GOLD,2,AXIS)
        if lod<2:continue
        f.sphere((3.41,.174*s,1.937),(.009,.008,.008),'ead7a2',2,low=True)
        f.line((3.569,.107*s,1.557),(3.723,.074*s,1.57),.008,BLACK,11)
        f.loop((3.58,s*.149,1.633),.052,.009,GOLD,2,AXIS,14)
        f.loop((2.72,s*.44,1.176),.079,.014,GOLD,2,AXIS,18)
        f.sphere((1.78,s*.213,1.27),(.231,.17,.307),c,11,yrot(-.34))
        f.sphere((2.891,s*.206,1.277),(.198,.177,.351),c,11,yrot(.19))
        for k in range(12):
            q=k/12.
            f.line((2.78+.423*q,s*.047,1.939+.189*q),(2.557+.54*q,s*.18,1.79+.212*q),.019,mane,11)
        for k in range(7):
            f.line((1.331,s*.049,1.427),(1.005-.043*k,s*(.021+.011*k),.83+.049*k),.015,mane,11)
    if lod:
        for x,z,r in [(2.354,1.283,.411),(2.731,1.377,.434)]:
            f.loop((x,0,z),r,.026,leather,1,BOILER,21)
        f.line((3.564,-.116,1.788),(3.564,.116,1.788),.018,leather,1)
        f.line((3.554,-.139,1.623),(3.554,.139,1.623),.012,BRASS,2)
        f.line((3.34,-.141,2.061),(3.34,.141,2.061),.017,leather,1)
    if lod>1:
        # Pale blaze down the plane of the face.
        f.add(sweep([(3.364,0,2.076,.043,.022),(3.467,0,1.983,.041,.032),(3.574,0,1.842,.028,.026),(3.653,0,1.733,.047,.018)],'dec7a4',11,8))
    return f
def pose_legs(speed,phase,duration,lod):
    """Ground contact in metres. Correct planted x(s) with cycloidal swing and matched tangents."""
    # left foremost is the lead. Hind R, hind L + fore R, then fore L.
    canter=speed>7.
    shifts=np.where(canter[:,None],[0.,.25,.25,.50],[0.,.50,.50,0.])
    duty=np.where(canter,.228,.359)[:,None]
    q=(phase[:,None]-shifts)%1.
    stride=(speed*duration)[:,None]
    b=np.maximum(0.,q-duty)/(1.-duty)
    advance=stride*(.5*duty-q+b-np.sin(tau*b)/tau)
    height=np.where(canter[:,None],.394,.226)*np.sin(pi*b)**2
    hoof=np.array([1.771,1.771,2.973,2.973])+advance
    hip=np.array([1.831,1.831,2.933,2.933])+0.*q
    z=np.array([1.328,1.328,1.301,1.301])+np.where(canter,.064,.038)[:,None]*np.cos(tau*phase[:,None]+.91)
    flex=np.sin(pi*b)
    rear=np.array([1.,1.,0.,0.])
    hock=.58*hip+.42*hoof+(.14+.194*flex)*(1.-2.*rear)
    stifle=.83*hip+.17*hoof+.21*rear-.094*(1.-rear)
    fet=.13*hip+.87*hoof-.052
    width=np.array([-.212,.212,-.197,.197])+0.*q
    if lod:
        X=np.stack((hip,stifle,hock,hock,fet,fet,hoof-.028,hoof+.014,hoof+.048,hoof+.042),axis=2)
        Z=np.stack((z,.793*z+.121*height,.578*z+.51*height,.49*z+.552*height,.31+.88*height,.218+.92*height,.148+height,.123+height,.013+height,height),axis=2)
        sizes=np.array([.159,.142,.082,.068,.038,.049,.042,.074,.081,.004])
    else:
        X=np.stack((hip,stifle,hock,fet,hoof,hoof+.031),axis=2)
        Z=np.stack((z,.753*z+.146*height,.51*z+.48*height,.239+.91*height,.096+height,height),axis=2)
        sizes=np.array([.135,.128,.070,.047,.079,.061])
    Y=width[:,:,None]*(1.+.066*np.sin(pi*b)[:,:,None])+0.*Z
    Y+=.012*np.sin(phase[:,None,None]*tau)*np.sin(pi*b)[:,:,None]*np.linspace(0.,1.,Z.shape[-1])
    return np.stack((X,Y,Z),axis=-1),sizes,q<duty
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
    grid=grid* np.repeat(sgn,4,axis=0)[:,None,None,:]+np.repeat(p,4,axis=0)[:,None,None,:]
    def emit(t):
        q=np.roll(t,-1,axis=2);return quads(t[:,:-1],t[:,1:],q[:,1:],q[:,:-1])
    if lod:
        N=unit(np.cross(np.gradient(grid,axis=1),np.roll(grid,-1,axis=2)-np.roll(grid,1,axis=2)))
    else:N=None
    for m0,m1,col,mat in [(0,3 if lod else 2,'653822',11),(3 if lod else 2,7 if lod else 4,'40291e',11),(7 if lod else 4,len(radius)-1,'27231f',13)]:
        raw=emit(grid[:,m0:m1+1])
        A.raw.append(triangles(raw,col,mat,emit(N[:,m0:m1+1]) if lod else None))

# ---------- Traffic ledger and synchronized running gear ----------
@lru_cache(1)
def traffic_table():
    rows=[]
    rng=np.random.default_rng(818897)
    for y in [517.,610.,706.,795.,136.,204.,264.,330.,392.,470.,560.,645.,745.]:
        west=y>=517. and y in (517.,610.,706.,795.)
        a,b=(-916.,-71.) if west else (-127.,1274.)
        if y in (264.,330.):a=535.
        for sign in (1,-1):
            n=2 if sign<0 and west else 3
            u=rng.uniform(2.71,4.11)
            dx=(b-a)/n
            xx=a+rng.uniform(0.,dx)
            if y==264.:xx=(181. if sign>0 else 118.)-49.*sign*u
            if y==330.:xx=(451. if sign>0 else 417.)-64.*sign*u
            for j in range(n):
                rows.append((xx+j*dx+rng.uniform(-.09,.09)*dx*(j>0),y,sign,u,a,b))
    assert len(rows)==74
    return np.asarray(rows).T
def chase_x(t):
    if t<82.:
        u=(t-82.)/1.7
        return -510.+3.*(t-82.)+8.75*1.7*(exp(u)-1.),3.+8.75*exp(u)
    if t<90.:return chase(t)[0],11.75
    u=(t-90.)/1.7
    return -416.+3.*(t-90.)+8.75*1.7*(1.-exp(-u)),3.+8.75*exp(-u)
def traffic(t):
    x,y,d,u,a,b=traffic_table()
    hx,vel=chase_x(t)
    west=np.r_[hx,hx+328.,hx-199.,np.array([-791.,-590.,-180.])-3.5*(t-40.)]
    centers=np.r_[-818.+(west+818.)%661.,a+(x+d*u*t-a)%(b-a)]
    forward=np.r_[1.,1.,1.,-1.,-1.,-1.,d]
    speed=np.r_[vel,vel,vel,3.5,3.5,3.5,u]
    s=np.r_[hx+510.,hx+622.,hx+233.,3.5*t+17.,3.5*t-65.,3.5*t+39.,u*t]
    p=np.stack((centers,np.r_[np.full(6,247.),y]-2.7*forward,np.zeros(80)),axis=-1)
    return p,forward,speed,s

@lru_cache(1)
def _spray_pattern():
    # Time-stable emission IDs. Spray is sparse, tight to the contact patch and individually ballistic.
    n=132
    ids=np.arange(4*n)
    wheel=ids//n
    side=np.where(wheel%2,1.,-1.)
    r=np.where(wheel<2,.712,.526)
    x=np.where(wheel<2,-1.93,.181)
    rnd=np.random.default_rng(281613)
    u=rnd.uniform
    delay=(ids%n+u(-.36,.36,len(ids)))*.00292
    jitter=u(-.05,.05,len(ids))
    a=.079+.36*u(0.,1.,len(ids))**1.64
    return x,r,side,delay,a,jitter,u(.35,.826,len(ids)),u(.0033,.0130,len(ids)),u(.39,1.52,len(ids)),u(.02,1.,len(ids))
def wheel_spray(A,t):
    if not 82.<=t<90.:return
    p=chase(t);v=11.75
    x,r,side,delay,theta,jit,energy,width,lateral,light=_spray_pattern()
    age=(t-82.-delay)%(132*.00292)
    omega=v/r
    # The releasing tread has a backwards tangent in camera space (+X in the world).
    a=theta+.037*np.sin(omega*(t-age)*2.+side*1.23)
    vx=-v*np.cos(a)*(.91+.076*energy);vy=side*lateral
    vz=v*np.sin(a)*energy
    z=r*(1.-np.cos(a))+.0031+vz*age-5.8*age*age
    xx=x-r*np.sin(a)+vx*age
    yy=side*.954+jit+vy*age
    mask=(z>.017)&(age<.364)&(age<(energy-.1)*.59)
    pos=np.stack([xx,yy,z],axis=-1)[mask]+p
    tangent=np.stack([vx,vy,vz-11.6*age],axis=1)[mask]*(.0021+.00136*energy[mask,None])
    perp=unit(np.cross(tangent,[0.,1.,0.]))*width[mask,None]*(1.-age[mask,None]*1.51)
    glint=light[mask]
    for active,base,mat in [(glint>.92,'a28057',16),((glint>.51)&(glint<=.92),'8f9698',18),(glint<=.51,'777e83',13)]:
        o=pos[active];d=tangent[active];w=perp[active]
        A.raw.append(triangles(quads(o-d,o-w,o+d,o+w),base,mat))

def coaches(A,t,cam):
    wheel_spray(A,t)
    centers,d,speed,arc=traffic(t)
    sgn=np.stack((d,d,np.ones_like(d)),axis=1)
    R=sgn[:,None,:]*np.eye(3)[None]
    dist=np.linalg.norm(centers-cam.eye,axis=1)
    level=(dist<111.).astype(int)+(dist<34.).astype(int)
    phase=(arc/np.where(speed>7.,5.875,2.327)+np.arange(80)*.6183)%1.
    dur=np.where(speed>7.,5.875,2.327)/speed
    bob=.052*np.cos(tau*phase+.91)*np.where(speed>7.,1.,.67)
    for l in range(3):
        k=np.flatnonzero(level==l)
        if not len(k):continue
        animated_legs(A,centers[k],sgn[k],speed[k],phase[k],dur[k],l)
        for x,r in [(-1.93,.712),(.181,.526)]:
            theta=arc[k]/r
            C=np.cos(theta);S=np.sin(theta)
            turn=np.zeros((len(k),3,3));turn[:,0,0]=turn[:,2,2]=C;turn[:,0,2]=S;turn[:,2,0]=-S;turn[:,1,1]=1
            matrices=R[k]@turn
            for y in (-.954,.954):
                A.many(roadwheel(r,l),centers[k]+sgn[k]*[x,y,r],matrices)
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
            A.smoke(h+sgn[k]*[-1.3,0,0],1.65,BLACK,.41,3)
            A.smoke(h+sgn[k]*[2.44,0,0],1.26,BLACK,.34,3)

@lru_cache(1)
def all_at(t):
    cam=Cam(t);A=Assembly();trains(A,t,cam)
    if 'boats' in globals():boats(A,t,cam)
    if 'coaches' in globals():coaches(A,t,cam)
    return A.finish()
def moving(s,t):promote(s,all_at(float(t))[0])
def move_mesh(t):return all_at(float(t))[1]
def billboards(t):return all_at(float(t))[2]
if __name__=='__main__':
    print('viaduct instances, faces:',[len(a) for a in viaduct()[0]],len(mesh())//3)
    for t in [0,8,9.75,12.6,16,18.8,20.5,23.4,24,28,31,42,49,53,55,63,70,82.,85.,88.,89.,114.]:
        a=time.perf_counter();sh,raw,bb=all_at(t)
        assert np.isfinite(raw).all() and np.isfinite(bb).all() and all(np.isfinite(q).all() for q in sh)
        print(t,sum(map(len,sh)),len(raw)//3,len(bb),round((time.perf_counter()-a)*1000,1))
