"""Backlund: public gas-lit station and 18 trailing passenger coaches.
Coordinate axes u along the viaduct, v normal toward the river; +z up.
No replacement rails, changed roads or duplicate motive power.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'edit'))
from coal import *
import bk_transit as tr
ORIGIN=V((0.,-230.,0.)); R=tr.RAIL_R; SCALE=tr.DIST
A=89.30; B=383.00; NEAR=4.40; FAR=15.41; Z=11.30
def site(u,v,h=0):return tr.world(ORIGIN,R,(u,v,h))
def unsite(p):return (np.asarray(p)-ORIGIN)@R
def expect(t):
    """Centre x/y/z of actual passenger cars, excluding engine and tender."""
    p,r=tr.train_pose(t)
    return tr.world(p[0],r[0],np.column_stack((-17.92-12.43*np.arange(22),np.zeros((22,2)))))
IRON='303639';IRON2='4a504b';DARK='20272b';GREEN='25483e';ENAMEL='325145';RUST='845340'
BRICK='8b5342';BRICK2='66453a';STONE='9d8471';PALE='baa68f';IVORY='d0bea0';BUFF='ad8559'
WOOD='704430';OAK='8b5b38';GOLD='d6ad65';BRASS='b98e50';RED='753331';GLOW='ffc474';LAMP='ffe3a8'
HOT='edbc77';BLUE='344352';GLASS='627e83';CLOTH='51463f';BLACK='242320'
UP=xrot(pi*.5); ALONG=yrot(pi*.5); HALF=pi*.5
@lru_cache(1)
def tail_detail():
    p=tr.Part()
    for side in [-1,1]:
        p.box((-5.887,.94*side,1.85),(.13,.21,.33),DARK,6)
        p.cyl((-5.98,.94*side,1.92),.107,.061,'cb3626',7,ALONG)
        p.cyl((-6.013,.94*side,1.92),.052,.02,'ed603c',7,ALONG)
    return p
@lru_cache(4)
def occupied(pattern):
    """Only northern compartment windows receive curtain and passenger detail."""
    a=tr.Part()
    for i,x in enumerate(np.linspace(-4.822,4.822,9)):
        if i%4==2:continue
        j=(pattern*3+i*7)%9
        if j in (0,1,6):
            # Folded lowering blind, not a modern louvre.
            bottom=2.412+(.284 if j==1 else 0.)
            a.box((x,1.34,(3.249+bottom)*.5),(.928,.019,3.249-bottom),'775137' if j==1 else '816854',10)
            a.box((x,1.363,bottom),(.919,.024,.023),BRASS,2)
        if j in (2,3,4,7,8):
            dx=x+(.113 if j%2 else -.11);z=2.626+.045*(j%2)
            a.sphere((dx,1.345,z),(.087,.022,.111),CLOTH if j%2 else BLUE,11,low=False)
            a.box((dx,1.346,z-.114),(.116,.019,.134),BLACK,10)
            a.sphere((dx-.019,1.346,z-.292),(.214,.027,.181),BLACK if j==7 else CLOTH,10,low=True)
            a.box((dx-.03,1.348,2.262),(.354,.019,.28),BLACK if j==7 else CLOTH,10)
            a.sphere((dx+.087,1.346,z-.008),(.024,.017,.023),BLACK,11,low=True)
            if j in (3,7):
                a.box((dx,1.348,z+.107),(.273,.03,.029),BLACK,10)
                a.box((dx,1.351,z+.151),(.197,.034,.093),BLACK,10)
    return a
@lru_cache(2)
def trailing(t):
    # Share exactly original body dimensions, coupler pitch, running radius and phase.
    pp=expect(t);q=pp[4:];n=len(q);rot=np.tile(R,(n,1,1))
    a=tr.Assembly();d=np.linalg.norm(q-tr.Cam(t).eye,axis=1)
    near=(d<104.)|((q[:,0]>74)&(q[:,0]<389))
    # No train depends on the presence of a camera; LOD only affects small detailing.
    for k,m in [(1,near),(0,~near)]:a.many(tr.stock(0,k,False),q[m],rot[m])
    for j,x in enumerate(q):
        if near[j]:a.place(occupied(j%4),x,R)
    wheel=np.array([[offset,.784*s,.456] for offset in (-4.19,-2.86,2.86,4.19) for s in [-1,1]])
    W=(q[:,None,:]+(wheel@R.T)[None]).reshape(-1,3)
    angle=t*21.*SCALE/.456
    a.many(tr.railwheel(.456,0),W,np.tile(R@yrot(angle),(len(W),1,1)))
    a.place(tail_detail(),q[-1],R)
    return a.finish()
def moving(s,t):tr.promote(s,trailing(float(t))[0])

# Forecourt vaults, arrivals stair, cast-iron canopy.
class Works(tr.Part):
    def post(self,x,y,a,b,r,c=IRON,m=6):self.cyl((x,y,(a+b)*.5),r,b-a,c,m)
    def beam(self,a,b,r,c=IRON,m=6):self.line(a,b,r,c,m,True)
    def tube(self,a,b,r,c=IRON,m=6):self.line(a,b,r,c,m)
    def run(self,x,X,y,w,a,b,c,m=0):self.box(((x+X)/2,y,(a+b)/2),(X-x,w,b-a),c,m)
    def arch(self,x,y,z,rx,rz,girth,depth,c,m=0,n=16,hub=False):
        ang=np.linspace(0,pi,n+1)
        points=np.stack((x+rx*np.cos(ang),np.full(n+1,y),z+rz*np.sin(ang)),axis=1)
        for j,(a,b) in enumerate(zip(points,points[1:])):
            dx,_,dz=b-a
            sz=girth*(1.26 if j in [n//2,n//2-1] and hub else 1.)
            self.box((a+b)*.5,(np.linalg.norm(a-b)+girth*.102,depth,sz),c,m,yrot(-atan2(dz,dx)))
    def lantern(self,x,y,z,sz=1):
        # Inverted four-pane gas head and clear burner.
        self.box((x,y,z),(.224*sz,.224*sz,.31*sz),LAMP,5)
        for s in [-1,1]:
            for e in [-1,1]:
                self.tube((x+s*.107*sz,y+e*.107*sz,z-.159*sz),(x+s*.135*sz,y+e*.135*sz,z+.16*sz),.012*sz,DARK)
        for k,r,h,c in [(-.18,.16,.048,DARK),(.182,.221,.061,GREEN),(.239,.137,.074,IRON),(.303,.067,.089,BRASS)]:
            self.cyl((x,y,z+k*sz),r*sz,h*sz,c,2 if c==BRASS else 6)
        self.sphere((x,y,z-.236*sz),.062*sz,BRASS,2,low=True)
    def floorlamp(self,x,y,z):
        for a,b,r,c,m in [(0,.18,.223,IRON,6),(.18,.67,.125,GREEN,14),(.64,.699,.149,BRASS,2),(.688,2.79,.071,GREEN,14),(2.515,2.56,.107,BRASS,2),(2.75,2.84,.164,IRON2,6)]:
            self.post(x,y,z+a,z+b,r,c,m)
        self.lantern(x,y,z+3.12,1.25)
    def bloom(self,x,y,z,rad=.4):
        # A narrow amber inset on damp flooring.
        self.box((x,y,z),(.037,rad,.019),BRASS,2)
    def clock(self,x,y,z,rad=.61,axis=0):
        def q(h,d,v):return (x+d,y+h,z+v) if axis==0 else (x+h,y+d,z+v)
        o=ALONG if axis==0 else UP
        for r,d,c,m in [(1.09,.246,IRON,6),(1.039,.268,GOLD,2),(.997,.276,DARK,6),(.919,.282,'ceaa74',4)]:self.cyl((x,y,z),rad*r,d,c,m,o)
        for side in [-1,1]:
            for i in range(60):
                ph=tau*i/60.;a,b=sin(ph)*rad,cos(ph)*rad
                self.beam(q(a*(.67 if i%5==0 else .819),.153*side,b*(.67 if i%5==0 else .819)),q(a*.869,.153*side,b*.869),.018 if i%5==0 else .0085,DARK)
            for ph,r,th in [(tau*.698,.68,.019),(tau*.893,.475,.032)]:
                h=sin(ph)*rad*side;v=cos(ph)*rad
                self.beam(q(-.113*h,.174*side,-.113*v),q(r*h,.174*side,r*v),th,BLACK)
            self.cyl(q(0,.19*side,0),.049,.063,BRASS,2,o)
    def undercroft(self):
        for j in range(12):
            a=A+(B-A)*j/12;b=A+(B-A)*(j+1)/12
            self.run(a,b,(NEAR+FAR)/2,FAR-NEAR,10.37,Z-.10,BRICK2,8)
            self.run(a,b,10.24,10.32,Z-.108,Z,STONE,0)
            self.run(a,b,4.887,.996,11.013,Z+.008,IVORY,3)
            self.run(a,b,5.355,.037,Z,Z+.011,DARK,13)
            self.run(a,b,5.511,.089,Z,Z+.008,BUFF,2)
            for v,r,h,c in [(6.06,.25,9.96,IRON),(10.97,.298,9.96,IRON),(15.04,.369,10.,IRON2)]:
                self.run(a,b,v,r,h,10.383,c,6)
                self.run(a,b,v,r+.152,h-.046,h+.038,GREEN,6)
            for h,w,d,c,m in [(10.49,.49,.16,PALE,0),(10.805,.56,.086,BRICK,8),(11.218,.562,.178,PALE,0)]:
                self.run(a,b,15.22,w,h-d*.5,h+d*.5,c,m)
            for i in range(15):
                x=a+i*(b-a)/15
                self.box((x,4.884,Z+.01),(.019,.96,.009),'706250',0)
                self.box((x,10.35,Z+.001),(.009,9.61,.004),'716051',0)
        # Keep public carriage roads at world x=110,243 open; beams transfer the spans.
        supports=[91,98.5,129,143,156,169,182,195,208,221,234,258,273,286,299,312,325,338,351,364,380]
        for u in supports:
            for v in (8.43,14.16):
                for a,b,r,c,m in [(0,.44,.67,STONE,0),(.44,.93,.541,BRICK2,8),(.93,1.13,.581,STONE,0),(1.13,7.73,.399,BRICK,8),(7.74,8.02,.443,PALE,0),(8.,9.79,.417,BRICK,8),(9.74,10.003,.678,STONE,0)]:
                    self.box((u,v,(a+b)*.5),(2*r,2*r,b-a),c,m)
                self.box((u,v+.412,3.07),(.42,.084,3.41),BRICK2,8)
                for s in (-1,1):self.beam((u,v,6.97),(u+s*3.53,v,9.98),.135,GREEN)
            self.box((u,10.31,9.82),(.46,10.13,.428),IRON,6)
            for v in (7.21,14.81):
                for s in [-1,1]:
                    self.box((u+s*.23,v,10.171),(.084,.437,.437),GREEN,6)
        for j,(a,b) in enumerate(zip(supports,supports[1:])):
            midpoint=(a+b)*.5
            self.arch(midpoint,14.14,7.8,(b-a)*.489,2.,.37,.86,PALE,0,16,True)
            self.arch(midpoint,14.27,7.8,(b-a)*.489,1.816,.161,.724,BRICK,8,16)
            if j in [5,6,9,11,13,16,18]:
                self.run(a,b,11.87,.412,0,9.962,BRICK2,8)
                self.run(a+1.96,b-1.96,12.15,.126,.09,4.64,WOOD,1)
                for k in [-1,1]:
                    self.box((midpoint+k*1.83,12.31,3.26),(2.51,.102,1.056),'9d7956',4)
                    for i in [-1,0,1]:self.box((midpoint+k*1.83+i*.543,12.387,3.26),(.045,.068,1.12),DARK,6)
                    self.box((midpoint+k*1.83,12.402,3.29),(2.516,.085,.05),DARK,6)
                    self.box((midpoint+k*.115,12.392,1.25),(.09,.08,2.45),IRON2,6)
                self.run(a+.42,b-.42,12.374,.326,4.66,4.885,STONE)
        for a,b in [(A,216.5),(224.3,B)]:
            n=round((b-a)/2.49);dx=(b-a)/n
            for j in range(n+1):
                u=a+j*dx
                self.post(u,15.27,Z,Z+1.034,.045,GREEN,6)
                self.sphere((u,15.27,Z+1.062),.065,BRASS,2,low=True)
                if j<n:
                    for h in (.276,.986):self.run(u,u+dx,15.27,.046,Z+h-.021,Z+h+.021,GREEN,6)
                    self.beam((u,15.27,Z+.3),(u+dx,15.27,Z+.965),.016,IRON2)
                    self.beam((u,15.27,Z+.965),(u+dx,15.27,Z+.3),.016,IRON2)
    def stairs(self):
        # Public side of the railway. Grades: cobble 0; landing .14; platform +11.30.
        def between(a,b,v,V,z,h,c=STONE,m=0):self.run(a,b,(v+V)/2,V-v,z-h,z,c,m)
        u0=191.1;d=.292;rest=1.685;rise=(Z-.14)/64;span=16*d
        between(181.,191.1,15.45,31.46,.14,.17,STONE)
        # Continuously paved footpath terminates at the existing south curb.
        # Every end cap is solved to y=-218.91 separately, rather than buried in the road.
        def curb(u):return (-218.915+230.)*SCALE+.18*u
        for a,b in [(182.,182.3),(182.3,189.7),(189.7,190.)]:
            top=[]
            for i in range(14):
                k=i/13
                p=[a,lerp(31.42,curb(a),k),.14];q=[b,lerp(31.42,curb(b),k),.14]
                if i:
                    c=PALE if b-a<.5 else ('998675','a58e74','98816d')[i%3]
                    self.add(tr.triangles([[a0,b0,q],[a0,q,p]],c,0))
                    if b-a<.5:self.beam(p,q,.019,IRON2)
                a0,b0=p,q
            self.box((a,(31.43+curb(a))*.5,.062),(.12,curb(a)-31.43,.138),STONE,0)
        for u in (182.6,189.4):
            self.floorlamp(u,30.416,.14);self.floorlamp(u,41.612,.14)
        # Chased gate to arched booking hall. Through route x=186 remains clear.
        for u in [181.49]:
            self.box((u,19.69,5.55),(.829,8.05,11.1),BRICK2,8)
            for z in [.59,3.4,6.46,10.23,11.01]:
                self.box((u,19.624,z),(1.02,8.42,.223),PALE,0)
        # Portal and adjacent panels. Cornice springs on two shallow buttresses.
        for u in (182.119,189.948):
            self.box((u,23.13,5.66),(2.463,.881,11.18),BRICK,8)
            for p in (u-.82,u+.82):
                self.box((p,23.65,3.03),(.287,.224,5.819),STONE,3)
                for h in (.46,3.666,5.915):self.box((p,23.65,h),(.435,.405,.273),PALE)
            self.lantern(u,24.18,3.04,1.27)
            self.beam((u,23.57,3.64),(u,24.18,3.64),.042)
            self.post(u,24.18,3.38,3.64,.041)
        self.run(181.005,191.08,23.23,.758,5.82,11.28,BRICK,8)
        for z,w,h,c in [(5.92,.923,.168,STONE),(6.32,1.09,.329,PALE),(10.23,1.01,.213,STONE),(10.651,1.49,.333,PALE),(11.239,1.187,.159,STONE)]:
            self.run(180.87,191.25,23.34,w,z,z+h,c)
        # Face around the arch, and leaded fanlight above the unblocked doorway.
        aa=np.linspace(0,pi,25)
        lo=np.stack([186+2.67*np.cos(aa),np.full(25,23.531),3.666+2.126*np.sin(aa)],axis=-1)
        hi=lo.copy();hi[:,2]=5.872
        self.add(tr.triangles(tr.quads(lo[:-1],hi[:-1],hi[1:],lo[1:]),BRICK,8))
        self.arch(186.,23.66,3.67,2.76,2.202,.39,.44,IVORY,0,22,True)
        self.arch(186.,23.605,3.67,2.506,1.976,.118,.26,GREEN,6,22)
        self.run(183.36,188.64,23.61,.25,3.574,3.762,DARK,6)
        arc=lo[::2].copy();arc[:,1]=23.449
        for i in range(12):
            self.add(tr.triangles([[[186.,23.449,3.68],arc[i],arc[i+1]]],('a06c38','905636','be9358')[i%3],4))
            self.tube((186.,23.59,3.68),arc[i]+[0,.185,0],.034,DARK)
        self.arch(186.,23.61,3.695,1.302,.989,.071,.128,GREEN,6,18)
        self.clock(186.,23.893,8.31,1.372,1)
        for s in [-1,1]:
            self.box((186+s*2.48,22.3,1.94),(.227,2.435,3.555),GREEN,14)
            for v in (21.39,22.52,23.31):self.post(186+s*2.354,v,.14,3.5,.059,BRASS,2)
            self.box((186+s*2.316,22.359,1.173),(.125,2.326,.174),OAK,1)
            self.box((186+s*2.316,22.359,2.728),(.125,2.326,.123),OAK,1)
            self.box((186+s*2.316,22.359,1.834),(.176,1.645,.057),BRASS,2)
            self.box((186+s*2.738,23.87,7.915),(1.626,.123,2.661),DARK,6)
            self.box((186+s*2.738,23.953,7.92),(1.436,.065,2.413),'bc8653',4)
            for h in (7.631,8.406):self.box((186+s*2.738,24.02,h),(1.51,.076,.088),GREEN,6)
            self.box((186+s*2.738,24.02,7.92),(.08,.07,2.48),GREEN,6)
        between(181.,191.272,15.44,23.549,11.254,.487,IRON2,6)
        for u in (185.071,188.475):
            self.post(u,19.5,3.903,10.889,.029)
            self.lantern(u,19.5,3.576,1.19)
        # Passage under east cheek of portal building turns to first ascending flight.
        # Section x=190.30 is pierced by a four-metre opening at the first flight.
        self.box((190.3,19.69,8.121),(.874,8.04,5.959),BRICK,8)
        for v in [16.475,22.496]:self.box((190.3,v,2.58),(.92,1.588,5.18),BRICK2,8)
        for f in range(4):
            u=u0+f*(span+rest);z=.14+f*16*rise
            for i in range(16):
                x=u+d*(i+.5);h=z+(i+1)*rise
                self.box((x,19.55,h/2),(d+.003,4.743,h),BRICK2,8)
                self.box((x-.002,19.55,h-.067),(d+.008,4.474,.135),('b29c80','a78d72','ad997e')[i%3],0)
                self.box((x-d*.5,19.55,h-.01),(.05,4.46,.028),BUFF,2)
                for v in [17.215,21.886]:
                    self.box((x,v,h-.017),(d+.013,.315,.181),STONE,0)
            if f<3:between(u+span,u+span+rest,17.16,21.96,z+16*rise,z+16*rise,STONE)
            for v in (17.41,21.69):
                for n in [0,4,8,12,16]:
                    x=u+n*d;h=z+n*rise
                    self.post(x,v,h,h+1.064,.043,GREEN)
                    self.sphere((x,v,h+1.096),.061,BRASS,2,low=True)
                for h,r,c,m in [(.482,.018,IRON,6),(1.034,.056,OAK,1)]:
                    p0=(u,v,z+h);p1=(u+span,v,z+h+16*rise)
                    self.tube(p0,p1,r,c,m)
                    if f<3:self.tube(p1,(u+span+rest,v,p1[2]),r,c,m)
            if f<3:self.floorlamp(u+span+.877,21.302,z+16*rise)
        u1=u0+4*span+3*rest
        between(u1,224.34,15.417,23.159,Z,.849,BRICK,8)
        between(u1,224.34,15.417,23.159,Z+.005,.139,STONE)
        for v in (16.44,22.49):
            for u in (216.145,223.53):
                self.box((u,v,5.29),(1.081,1.109,10.58),BRICK,8)
                for h in (.34,1.08,6.49,10.11):self.box((u,v,h),(1.318,1.33,.24),STONE)
            self.arch(219.838,v,6.49,3.437,3.351,.498,1.105,PALE,0,16,True)
        # A continuous outer balustrade; clear pass through at v=15.4 and the stair top.
        for a,b in [((u1,23.064),(224.19,23.064)),((224.19,23.064),(224.19,15.175)),((u1,17.385),(u1,15.377)),((u1,17.385),(216.55,15.416))]:
            self.railing(a,b,Z)
        for xx in [A+.066,B-.066]:self.railing((xx,4.735),(xx,15.279),Z)
        # Ticket inspection gate. Clear channel u=219..221 is open.
        for u in [216.83,218.663,221.45,223.925]:
            self.post(u,16.072,Z,Z+.91,.089,GREEN)
            self.sphere((u,16.072,Z+.94),.133,BRASS,2,low=True)
            for h in (.21,.69):self.cyl((u,16.072,Z+h),.13,.053,BRASS,2)
        for u in (217.769,222.665):
            self.post(u,16.072,Z,Z+.756,.104,IRON)
            self.cyl((u,16.072,Z+.815),.143,.154,BRASS,2)
            for i in range(3):
                a=i*tau/3+.287
                self.tube((u,16.072,Z+.82),(u+.761*cos(a),16.072+.761*sin(a),Z+.82),.035,OAK,1)
    def railing(self,a,b,z):
        v=np.asarray(b)-np.asarray(a);n=max(1,round(np.linalg.norm(v)/.65))
        for k in range(n+1):
            x,y=np.asarray(a)+k/n*v
            self.post(x,y,z,z+1.072,.031,GREEN)
        for h in (.21,.627,1.073):self.tube((*a,z+h),(*b,z+h),.037,IRON if h<1 else BRASS,6 if h<1 else 2)
    def booth(self):
        # A deep, staffed compartment, two open ticket slides and a miniature rack.
        self.run(181.84,190.03,13.82,.174,.012,4.584,BRICK2,8)
        self.run(181.84,190.03,14.912,2.24,3.177,3.34,GREEN,14)
        self.run(181.84,190.03,15.94,.224,3.09,6.658,BRICK,8)
        self.run(181.84,190.03,16.006,.339,.068,1.203,WOOD,1)
        self.run(181.85,190.03,14.914,2.376,.027,.14,WOOD,1)
        for h,w,v,c,m in [(.289,.109,16.231,OAK,1),(.983,.079,16.185,BRASS,2),(1.162,.108,16.189,OAK,1),
                          (1.241,.104,16.276,GOLD,2),(2.413,.104,16.192,OAK,1),(3.113,.112,16.198,WOOD,1),(3.258,.193,16.222,BRASS,2)]:
            self.run(181.853,190.11,v,.184,h,h+w,c,m)
        for x in (182.426,185.982,189.52):
            self.box((x,16.094,2.127),(1.046,.271,2.191),WOOD,1)
            for f in [-1,1]:self.box((x+f*.392,16.287,2.123),(.082,.164,2.098),ENAMEL,14)
            self.box((x,16.28,2.04),(.529,.131,1.317),GREEN,14)
            for h in [1.474,2.584]:self.box((x,16.37,h),(.499,.029,.048),GOLD,2)
            self.loop((x,16.369,2.12),.176,.022,BRASS,2,UP,n=18)
            for ang in np.arange(0,pi,.25*pi):
                self.tube((x-.181*cos(ang),16.38,2.12-.181*sin(ang)),(x+.181*cos(ang),16.38,2.12+.181*sin(ang)),.011,BRASS,2)
        for idx,x in enumerate((184.205,187.766)):
            self.box((x,13.966,2.128),(2.945,.095,1.984),'a87647',4)
            self.box((x,16.114,2.792),(2.561,.107,.646),'b67338',4)
            for i in range(-6,7):
                dx=i*.185
                self.box((x+dx,16.213,2.792),(.023,.047,.651),OAK,1)
                h=1.835 if abs(i)<=2 else 1.283
                self.post(x+dx,16.218,h,2.431,.011,BRASS,2)
                if i%3==0:self.box((x+dx,14.083,2.118),(.067,.136,2.08),GREEN,14)
            self.run(x-.469,x+.469,16.218,.066,1.823,1.874,BRASS,2)
            self.run(x-1.26,x+1.26,16.218,.065,2.206,2.245,BRASS,2)
            for dx in [-1.203,1.203,-.452,.452]:
                self.post(x+dx,16.219,1.278,2.449,.028,GREEN)
            self.box((x,16.131,1.236),(2.55,1.731,.115),OAK,1)
            self.box((x,16.26,.699),(2.411,.125,.524),GREEN,14)
            for dx in [-1.109,1.109]:
                self.box((x+dx,16.34,.717),(.086,.09,.621),OAK,1)
                self.beam((x+dx,16.318,.779),(x+dx,16.892,1.203),.067,IRON2)
            self.box((x,16.46,1.32),(.689,.419,.037),BLACK,13)
            # Turned brass change bowl, clipped paper ticket, pen and date stamp.
            for dx,dy in ((-.131,-.04),(-.048,.061),(.141,.011)):
                self.cyl((x+dx,16.46+dy,1.349),.033,.014,GOLD,2)
            for k in range(3):
                self.box((x+.373-.017*k,16.667+.008*k,1.311+.014*k),(.216,.122,.019),'dbb777' if idx==0 else 'd7a27b',18,zrot(.1*k))
            self.cyl((x-.417,16.366,1.342),.083,.075,GREEN,14)
            self.cyl((x-.417,16.366,1.427),.032,.101,BRASS,2)
            self.sphere((x-.417,16.366,1.495),(.061,.062,.057),WOOD,1,low=True)
            for k in range(3):
                self.box((x-.889,16.466,1.325+k*.057),(.419,.298,.056),[GREEN,OAK,RED][k],1,zrot(.064*k))
                self.box((x-.889,16.466,1.324+k*.057),(.405,.309,.023),IVORY,18,zrot(.064*k))
            self.post(x+.987,16.555,1.294,1.756,.022,BRASS,2)
            self.cyl((x+.987,16.555,1.326),.107,.046,BRASS,2)
            self.cyl((x+.987,16.555,1.78),.101,.176,HOT,4)
            self.cyl((x+.987,16.555,1.89),.167,.036,GREEN,14)
            self.cyl((x+.987,16.555,1.931),.126,.051,GREEN,14)
            # Staff behind the counter, hands in the active exchange rather than at their sides.
            cx=x+(-.09 if idx else .118); cy=15.713
            self.sphere((cx,cy,1.368),(.227,.163,.337),BLUE if idx else ENAMEL,10,low=True)
            self.sphere((cx,cy,1.55),(.282,.166,.143),GREEN if not idx else BLUE,10,low=True)
            self.sphere((cx,cy+.036,1.824),(.128,.122,.181),'b38166',11)
            self.cyl((cx,cy,1.683),.079,.16,IVORY,18)
            self.cyl((cx,cy,1.941),.173,.036,BLACK,10)
            self.cyl((cx,cy,2.002),.138,.107,DARK,10)
            self.cyl((cx,cy,1.966),.141,.032,BRASS,2)
            for j in range(3):self.sphere((cx,cy+.168,1.565-j*.077),.021,BRASS,2,low=True)
            for s in [-1,1]:
                self.sphere((cx+s*.048,cy+.15,1.86),(.018,.009,.013),BLACK,11,low=True)
                self.tube((cx+s*.174,cy+.01,1.552),(cx+s*.266,16.01,1.369),.072,BLUE if idx else GREEN,10)
                self.tube((cx+s*.266,16.01,1.369),(cx+s*.118,16.258,1.388),.055,BLUE if idx else GREEN,10)
                self.sphere((cx+s*.116,16.294,1.385),(.053,.084,.045),'b17d59',11,low=True)
            self.sphere((cx,cy+.16,1.817),(.022,.028,.036),'ab735a',11,low=True)
            self.box((cx,16.286,1.399),(.205,.181,.014),'e3bc81',18,zrot(.167))
        self.run(182.512,189.628,16.987,.063,1.21,1.307,BRASS,2)
        # A high wall clock at the ticket windows is readable from the street hall.
        self.clock(186.,16.466,4.276,.686,1)
        for u in (182.968,189.11):
            self.beam((u,16.091,3.975),(u,16.812,3.975),.044,GREEN)
            self.post(u,16.812,3.75,4.097,.037)
            self.lantern(u,16.812,3.463,1.221)
        for x in (184.518,187.623):
            self.post(x,18.395,.14,1.056,.047,GREEN,14)
            self.cyl((x,18.395,.183),.171,.085,GREEN,14)
            self.sphere((x,18.395,1.075),.087,BRASS,2,low=True)
        # Clasped baggage on the landing.
        self.case(216.97,21.219,Z+.005,.774,.561,.552,RED)
        self.case(217.051,21.22,Z+.558,.667,.499,.338,GREEN)
        for u in (132.,167.,234.,265.,318.,351.34):
            self.case(u,12.836,Z,.794,.441,.573,RED)
            self.case(u+.183,12.891,Z+.566,.541,.309,.324,BLUE)
    def canopy(self):
        for j in range(26):
            u=137.88+8.272*j; apex=9.96
            for v in (7.686,14.616):
                for a,b,r,c,m in [(0,.095,.269,STONE,0),(.095,.39,.182,IRON,6),(.39,.508,.205,BRASS,2),(.508,.666,.144,GREEN,14),(.666,3.858,.103,GREEN,14),(2.931,3.048,.136,BRASS,2),(3.536,3.657,.164,BRASS,2),(3.657,3.798,.219,IRON2,6),(3.798,3.957,.302,GREEN,14)]:
                    self.post(u,v,Z+a,Z+b,r,c,m)
                for s in (-1,1):
                    if not(j==0 and s<0 or j==25 and s>0):
                        self.beam((u,v,14.285),(u+s*1.697,v,15.232),.056,GREEN,14)
                        self.beam((u+s*.91,v,14.839),(u+s*.91,v,15.288),.038,IRON2)
                        if v<10:self.loop((u+s*.539,v,14.892),.229,.026,GOLD,2,UP,n=12)
                    if 5.21<v+s*1.508<15.8:self.beam((u,v,14.46),(u,v+s*1.508,15.296),.073,GREEN)
            self.box((u,10.145,15.279),(.179,11.477,.175),IRON,6)
            self.box((u,10.145,15.384),(.306,11.529,.059),GREEN,14)
            for k in range(11):
                v=4.5+1.12*k
                z=16.933-.232*abs(v-apex)
                self.beam((u,v,15.41),(u,v,z),.033,IRON)
                if k>0:self.beam((u,v-1.12,z if k%2 else 15.41),(u,v,15.41 if k%2 else z),.043,GREEN)
            if j%5==1:
                self.post(u,8.967,14.72,15.25,.037,GREEN)
                self.clock(u,8.967,14.161,.562,0)
            else:
                v=6.48 if j%2 else 11.845
                self.post(u,v,14.743,15.272,.036)
                self.lantern(u,v,14.381,1.061)
            if j in (0,25):
                for v in (7.686,14.616):
                    self.post(u,v,15.582,16.688,.077,GREEN)
                    self.sphere((u,v,16.712),.103,GOLD,2,low=True)
            if j==25:continue
            for s in [-1,1]:
                for t,w,c,m in [(.609,1.218,'465553',9),(1.865,1.28,'87989b',12),(4.16,3.325,'465553',9)]:
                    self.box((u+4.136,apex+s*t,16.962-.232*t),(8.279,w*1.027,.107),c,m,xrot(-s*.228))
                for v in (.03,1.232,2.548,4.092,5.74):
                    self.box((u+4.136,apex+s*v,16.927-.232*v),(8.307,.094,.193),IRON,6)
                self.beam((u,apex,16.903),(u,apex+s*5.79,15.563),.098,GREEN,14)
                for k in range(1,6):
                    x=u+k*8.272/6
                    self.beam((x,apex+s*1.216,16.61),(x,apex+s*2.499,16.298),.034,IRON2,6)
            for v in (4.336,7.683,14.615,15.758):
                self.run(u,u+8.281,v,.128,15.205,15.587,GREEN,14)
                self.run(u,u+8.281,v,.197,15.253,15.304,BRASS,2)
            # Deep scalloped canopy valance, in silhouette against coal haze.
            for k in range(8):
                x=u+(k+.5)*1.034
                self.box((x,4.363,15.151),(1.029,.04,.172),GREEN,14)
                self.box((x,4.363,15.044),(.1,.056,.235),BRASS,2,yrot(.72))
            if j%2==0:
                self.beam((u,7.688,15.227),(u+8.264,14.617,15.227),.032,IRON2)
                self.beam((u,14.617,15.227),(u+8.264,7.688,15.227),.032,IRON2)
        # Three wood-and-glass windbreaks rather than a continuous wall.
        for u,length in [(145.62,12),(193.37,11),(239.6,15),(288.,14),(330.3,11)]:
            self.run(u,u+length,14.85,.298,Z,Z+.911,WOOD,1)
            self.run(u,u+length,14.85,.097,Z+.926,Z+2.723,GLASS,17)
            self.run(u,u+length,14.85,.215,Z+2.703,Z+2.897,GREEN,14)
            for i in range(length+1):
                self.box((u+i,14.825,Z+1.391),(.087,.235,2.748),OAK,1)
                if i%3==1:self.box((u+i+.45,14.787,Z+1.958),(.848,.056,1.373),'846d56',4)
            for h in (.913,2.116,2.608):self.run(u,u+length,14.72,.124,Z+h-.035,Z+h+.035,GREEN,6)
        for u in (94.23,107.7,121.,130.,353.,365.7,378.1):
            for v in (8.367,14.02):self.floorlamp(u,v,Z)
        # Covered upper ticket landing and return: iron ridge, zinc roof.
        for u in (214.949,219.615,224.169):
            self.post(u,22.847,Z,Z+3.73,.092,GREEN)
            self.beam((u,22.847,15.078),(u,15.11,15.501),.103,GREEN)
            self.beam((u,22.847,13.717),(u,20.941,15.22),.084,IRON)
        self.box((219.63,19.463,15.373),(10.015,7.734,.19),IRON2,9,xrot(-.058))
        self.box((219.63,23.26,15.041),(10.019,.183,.344),GREEN,14)
        for u in (217.769,222.665):
            self.post(u,16.732,14.572,15.611,.03);self.lantern(u,16.732,14.233,1.199)
    def bench(self,u,v):
        for j in range(4):
            self.box((u,v+j*.127-.16,Z+.465),(2.631,.108,.058),OAK if j%2 else WOOD,1)
            self.box((u,v+.296+j*.019,Z+.609+j*.123),(2.61,.056,.098),OAK if j%2 else WOOD,1,xrot(-.152))
        for d in (-1.041,.991):
            x=u+d
            for s in [-1,1]:self.beam((x,v+s*.226,Z+.02),(x,v+s*.139,Z+.438),.036,GREEN)
            self.beam((x,v-.221,Z+.419),(x,v+.273,Z+.419),.038,GREEN)
            self.beam((x,v+.273,Z+.419),(x,v+.376,Z+.988),.04,GREEN)
            self.tube((x,v-.208,Z+.697),(x,v+.328,Z+.697),.038,BRASS,2)
            self.tube((x,v-.208,Z+.688),(x,v-.187,Z+.427),.023,GREEN)
    def case(self,u,v,h,w=.803,d=.421,H=.467,c=WOOD):
        self.box((u,v,h+H*.5),(w,d,H),c,1)
        for z in (.033,H-.061):self.box((u,v,h+z),(w+.01,d+.014,.027),IRON2,6)
        for x in (u-w*.305,u+w*.305):
            self.box((x,v,h+H*.512),(.04,d+.028,H+.006),BUFF,1)
            for s in (-1,1):self.box((x,v+s*(d*.5+.018),h+H*.758),(.067,.015,.074),BRASS,2)
        self.box((u,v,h+H+.058),(.194,.045,.036),BLACK,1)
        for s in (-1,1):self.box((u+s*.078,v,h+H+.027),(.034,.043,.075),BRASS,2)
    def trolley(self,u,v,h,flipped=1):
        for x in (u-.536,u+.536):
            for s in (-1,1):
                y=v+.432*s
                self.cyl((x,y,h+.221),.218,.061,IRON2,6,UP)
                self.cyl((x,y+.034*s,h+.221),.169,.03,BLACK,6,UP)
                self.cyl((x,y+.065*s,h+.221),.066,.061,BRASS,2,UP)
        for i in range(6):self.box((u,v-.345+.138*i,h+.46),(1.763,.131,.08),OAK,1)
        for s in [-1,1]:
            self.box((u,v+s*.431,h+.464),(1.889,.069,.134),GREEN,14)
            self.tube((u+.739*flipped,v+s*.381,h+.428),(u+flipped*1.021,v+s*.381,h+1.119),.03,GREEN)
        self.tube((u+flipped*1.021,v-.4,h+1.119),(u+flipped*1.021,v+.4,h+1.119),.046,OAK,1)
        self.case(u-.353,v,h+.504,1.021,.719,.641,RED)
        self.case(u-.472,v+.036,h+1.149,.739,.562,.338,BLUE)
        self.case(u+.435,v+.049,h+.504,.513,.569,.563,'805239')
    def person(self,u,v,h,theta,coat=BLUE,hat=BLACK,role=0):
        # Distinct porters, office travellers and long-skirt silhouettes.
        # Local +Y forward; role 0 office, 1 long skirt, 2 labour, 3 brim hat.
        rr=zrot(theta);origin=V([u,v,h]);short=role==1
        def p(x,y,z):return origin+rr@V([x,y,z*(.956 if short else 1)])
        def fig(x,y,z,w,d,k,c=coat,m=10):self.sphere(p(x,y,z),(w,d,k),c,m,rr,True)
        for s in [-1,1]:
            foot=.079*s
            self.tube(p(.096*s,0,.815),p(.111*s,foot,.308),.076,BLACK,10)
            self.tube(p(.115*s,foot,.431),p(.13*s,foot,.123),.061,DARK,10)
            fig(s*.126,foot+.055,.079,.082,.149,.069,BLACK)
        if short:
            self.cyl(p(0,0,.45),.263,.668,coat,10)
            fig(0,-.04,.498,.323,.284,.414)
            self.cyl(p(0,0,.212),.312,.065,BUFF,10)
        else:self.box(p(0,-.041,.766),(.394,.338,.339),coat,10,rr)
        fig(0,-.025,1.101,.226,.196,.417)
        fig(0,-.014,1.328,.279,.168,.165)
        self.cyl(p(0,0,1.495),.082,.194,'936c57',11)
        fig(0,.014,1.603,.126,.134,.172,'926852',11)
        fig(0,-.048,1.67,.137,.117,.134,'493631',11)
        fig(0,.134,1.593,.043,.041,.055,'a87756',11)
        self.cyl(p(0,0,1.724),.232 if short else .171,.025,hat,10)
        self.cyl(p(0,-.018,1.781),.126,.112 if role else .205,hat,10)
        self.cyl(p(0,-.018,1.748),.132,.026,BUFF if short or role==2 else IRON2,10)
        fig(0,.135,1.378,.136,.05,.057,BUFF if role==2 else PALE,10)
        for s in (-1,1):
            q=p(.278*s,.037 if s<0 else .138,1.131)
            b=p(.231*s,.173 if s<0 else .308,.885 if s<0 else 1.053)
            self.tube(p(.192*s,-.011,1.343),q,.084,coat,10)
            self.tube(q,b,.071,coat,10)
            self.sphere(b,.067,'815b45',11,low=True)
            if s<0 and role==0:
                self.box(p(-.246,.17,.664),(.159,.429,.323),'684232',1,rr)
                self.box(p(-.246,.17,.843),(.07,.171,.087),BRASS,2,rr)
            if s>0 and role in [1,3]:self.box(b+V([0,0,.088]),(.14,.013,.176),'d8bd8d',18,rr)
    def inhabitants(self):
        for u in [114.,148.17,154.,196.,202.,243.5,251.,294.,333.,360.]:self.bench(u,13.77)
        for j,u in enumerate([107.28,134.59,158.81,187.32,204.69,226.812,272.2,324.,355.,367.5]):
            v=8.799 if j%2 else 13.129
            self.trolley(u,v,Z,1 if j%3 else -1)
            if j%3==0:self.person(u+1.54,v-.125,Z,1.268,GREEN,BLUE,2)
        for j,u in enumerate([98.,116.,122.,129.,149.,163.7,177.,186.,194.,201.,211.,229.,248.,257.,268.,282.,296.,317.,328.,337.,341.,352.,363.,371.]):
            v=7.201+.429*(j%3) if j%2 else 12.219-.403*(j%3)
            if abs((u-137.88)/8.272-round((u-137.88)/8.272))<.127:v+=1.08
            c=[RED,BLUE,'4e463d','5a3c42',GREEN,BLACK][j%6]
            self.person(u,v,Z,pi+.35*sin(j*17.3),c,BLACK,j%4)
            if j%3==0:self.case(u+.572,v-.063,Z,.572,.367,.406,'744630')
            if j%4==1:self.person(u-1.07,v-.26,Z,-1.161,'54443b',BLUE,1)
        self.person(217.896,17.31,Z,.56,GREEN,BLUE,2)
        self.person(222.863,17.61,Z,2.37,WOOD,DARK,3)
        self.person(188.241,17.436,.14,2.88,BLUE,BLACK,0)
        self.person(183.895,17.461,.14,3.24,'744941',BLACK,1)
        self.trolley(183.88,26.14,.14)
        self.person(184.859,27.013,.14,2.848,GREEN,BLUE,2)
        self.person(188.243,32.76,.14,1.869,BLACK,DARK,0)
        self.person(187.589,32.281,.14,-1.536,'706050',BLACK,1)
        self.trolley(199.35,26.,0.,-1)
        self.trolley(231.43,18.23,0.)
        self.case(231.8,16.87,.0,1.45,.903,.697)
        self.case(231.6,16.99,.696,1.01,.687,.57,RED)
        for u in (271.52,277.65,282.35,313.31):self.case(u,15.361,0,1.417,1.01,.93,WOOD)
@lru_cache(1)
def baked():
    f=Works();f.undercroft();f.stairs();f.canopy();f.inhabitants();f.booth()
    a=tr.Assembly();a.place(f,ORIGIN,R)
    return a.finish()
def fixed(s):tr.promote(s,baked()[0])
def mesh():return baked()[1]

def through_route():
    """Public walking surface +Z (add eye height externally): south curb to rail.
    Emit centre points of all 64 stair treads and three level landings.
    """
    a=[(186,44.829,.14),(186,33.6,.14),(186,26.92,.14),
       (186,23.13,.14),(186,19.55,.14),(189.169,19.55,.14),(191.025,19.55,.14)]
    for f in range(4):
        u=191.1+f*(16*.292+1.685)
        for i in range(16):
            a.append((u+.292*(i+.5),19.55,.14+(16*f+i+1)*(Z-.14)/64))
        if f<3:a.append((u+16*.292+1.685*.5,19.55,.14+(16*f+16)*(Z-.14)/64))
    a.extend([(215.43,19.55,Z+.005),(220.034,19.55,Z+.005),
              (220.034,16.072,Z+.005),(220.034,13.831,Z),(220.034,10.619,Z),
              (220.034,5.979,Z)])
    return np.array([site(*q) for q in a])

