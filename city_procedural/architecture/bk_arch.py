"""The Tussock ward — original Victorian structures for the Backlund film.
Array geometry right-handed in metres, with Z up. Camera convention: dry streets at z=0.
Public hooks: fixed(s), mesh(), moving(s,t), billboards(t). No geographic or stock inputs.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'edit'))
from coal import Shapes,river,BRIDGES,quay
from math import pi,tau,sin,cos,sqrt,atan2,floor,exp,radians
from functools import lru_cache
from random import Random
import numpy as np
DARK=('353034',0); CINDER=('514B4B',0); FREE=('756C61',0); PIER=('676360',0)
PORT=('AB9E87',3); CREAM=('C8B592',3); CHALK=('E5CEAE',3); GROUT=('372F2B',0)
GRIT=('877D70',3); SMOKE=('645A4F',3); BASALT=('48454A',0)
TERRA=('874B37',8); BRICK=('694139',8); COAL=('4A3837',8)
TEAK=('5B3426',1); OAK=('422B27',1); EBONY=('231E22',1)
INK=('282836',9); ROOF=('494952',9); TURQ=('3F6564',9); MOSS=('526760',14)
IRON=('313037',6); WET=('363B41',13); BLACK=('22272D',6); LEAD=('4D4F55',6)
COPPER=('986039',2); BRASS=('B68344',2); GILT=('EDD098',2); PATINA=('685435',2)
DULL=('382E30',17); COLD=('53606B',12); GLASS=('859099',12); WARM=('FFA34C',4)
FIRE=('FF7523',7); GAS=('FFBE64',5); VARNISH=('244342',14); OX=('5F2220',14)
V=np.array; Z=V([0.,0.,1.])
def rz(a):return V(((cos(a),-sin(a),0.),(sin(a),cos(a),0.),(0.,0.,1.)))
def ry(a):return V(((cos(a),0.,sin(a)),(0.,1.,0.),(-sin(a),0.,cos(a))))
def pt(p,r,a,h=0):return (p[0]+r*cos(a),p[1]+r*sin(a),p[2]+h)
def unit(v):return v/max(1e-8,np.linalg.norm(v))
def _rail(p,q):
    x,y,z=V(q)-p;w=sqrt(x*x+y*y);L=sqrt(w*w+z*z)
    if w<1.e-5:return np.eye(3),L
    u=x/w;v=y/w;h=z/L;s=w/L
    return V([[-v,-u*h,u*s],[u,-v*h,v*s],[0,s,h]]),L
def bar(s,p,q,r,mat,b=None):
    R,L=_rail(p,q)
    if L>.0001:s.box((V(p)+q)*.5,(r,b or r,L+.016),*mat,R)
def pipe(s,p,q,r,mat):
    R,L=_rail(p,q)
    if L>.0001:s.put(3,(V(p)+q)*.5,(r,r,L+.016),*mat,R)
def box(s,p,d,mat,A=0):
    s.box(p,d,*mat,rz(A) if A else None)
def ball(s,p,d,mat):s.sphere(p,d,*mat,low=True)
def cyl(s,p,r,h,mat):s.cyl(p,r,h,*mat)
@lru_cache(None)
def rgb(m):return (*[v/255 for v in bytes.fromhex(m[0])],m[1])
def mesh_pack(tris,vals):
    tris=np.asarray(tris,dtype='f4').reshape(-1,3,3)
    delta=tris[:,1:]-tris[:,:1]
    n=np.cross(delta[:,0],delta[:,1])
    l=np.linalg.norm(n,axis=1)
    good=l>1.e-7
    a=np.empty((len(l),3,10),dtype='f4')
    a[:,:,:3]=tris;a[:,:,3:6]=(n/np.maximum(l[:,None],.0000001))[:,None,:]
    a[:,:,6:]=np.asarray(vals,dtype='f4').reshape(-1,1,4)
    return a[good].reshape(-1,10)
class Mesh:
    def __init__(self):self.tris=[];self.vals=[]
    def tri(self,a,b,c,m):
        self.tris.append((a,b,c));self.vals.append(rgb(m))
    def q(self,a,b,c,d,m):
        self.tris.extend(((a,b,c),(a,c,d)));self.vals.extend((rgb(m),)*2)
    def pack(self):return mesh_pack(self.tris,self.vals)
    def ring(self,p,r,w,m,n=48,A=0):
        o=[pt(p,r+w*.5,j*tau/n+A) for j in range(n)]
        i=[pt(p,r-w*.5,j*tau/n+A) for j in range(n)]
        for j in range(n):self.q(i[j-1],o[j-1],o[j],i[j],m)
    def lathe(self,p,profile,n=12,A=0,flute=0):
        last=None
        for z,r,m in profile:
            row=[pt(p,r*(1+flute*(j%2)),j*tau/n+A,z) for j in range(n)]
            if last is not None:
                for j in range(n):self.q(last[j-1],last[j],row[j],row[j-1],m)
            last=row

def rx(a):return V(((1.,0.,0.),(0.,cos(a),-sin(a)),(0.,sin(a),cos(a))))
def lamp(s,m,p,size=1):
    p=V(p);q=size
    private=-390<p[0]<-370 and p[1]>250 and p[1]<280
    GLOW=('B48457',4) if private else GAS
    m.lathe(p,[(0,.29*q,None),(.27*q,.28*q,BLACK),(.31*q,.21*q,BRASS),(.66*q,.19*q,IRON),
         (.79*q,.14*q,PATINA),(1.1*q,.12*q,WET),(2.61*q,.082*q,IRON),(2.78*q,.15*q,BRASS),
         (2.91*q,.32*q,BLACK),(3.54*q,.43*q,('FFC270',4)),(3.69*q,.5*q,BLACK),(3.89*q,.18*q,IRON),
         (4.13*q,.039*q,BRASS)],8,pi/8)
    ball(s,p+Z*3.25*q,(.31*q,.31*q,.39*q),GLOW)
    for j in range(4):
        a=pi/8+j*pi/2
        bar(s,pt(p,.315*q,a,2.86*q),pt(p,.44*q,a,3.55*q),.046*q,IRON)
    for h,d in ((.9,.15),(1.16,.154),(2.61,.128)):
        cyl(s,p+Z*h*q,d*q,.073*q,BRASS)
class Face:
    """U runs along the elevation; positive normal projects toward the spectator. Local Z up."""
    def __init__(self,s,m,p,A=0):
        self.s=s;self.m=m;self.p=V(p);self.A=A;self.R=rz(A)
        self.U=self.R[:,0];self.O=-self.R[:,1]
    def P(self,u,z,d=0):return self.p+u*self.U+z*Z+d*self.O
    def B(self,u,z,d,w,h,b,mat):box(self.s,self.P(u,z,d),(w,b,h),mat,self.A)
    def T(self,u,z,d,r,h,mat):cyl(self.s,self.P(u,z,d),r,h,mat)
    def Q(self,u,z,d,w,h,mat):
        self.m.q(self.P(u-w*.5,z-h*.5,d),self.P(u+w*.5,z-h*.5,d),
                self.P(u+w*.5,z+h*.5,d),self.P(u-w*.5,z+h*.5,d),mat)
    def C(self,u,z,d,r,l,mat):
        self.s.cyl(self.P(u,z,d),r,l,*mat,self.R@rx(pi*.5))
    def L(self,a,b,w,mat,depth=None):bar(self.s,self.P(*a),self.P(*b),w,mat,depth)
    def band(self,u,z,d,r,w,mat,n=36,a=0,b=tau,depth=0,side=None):
        def q(t,R,D):return self.P(u+cos(t)*R,z+sin(t)*R,D)
        for i in range(n):
            l=a+(b-a)*i/n;h=a+(b-a)*(i+1)/n
            A=q(l,r-.5*w,d);B=q(l,r+.5*w,d);C=q(h,r+.5*w,d);D=q(h,r-.5*w,d)
            self.m.q(A,B,C,D,mat)
            if depth:
                self.m.q(B,q(l,r+.5*w,d-depth),q(h,r+.5*w,d-depth),C,side or mat)
                self.m.q(A,D,q(h,r-.5*w,d-depth),q(l,r-.5*w,d-depth),side or mat)
    def ring(self,u,z,d,r,w,mat,n=20):
        self.band(u,z,d,r,w,mat,n,depth=.64*w)
    def sub(self,u,z,d):return Face(self.s,self.m,self.P(u,z,d),self.A)
def ledge(s,p,w,d,z,mat,h=.28):
    box(s,(p[0],p[1],p[2]+z),(w,d,h),mat)


def bridge(s,m,index,X):
    Y=float(river(X));hero=index==3;stone=index in (0,3,4)
    mat=[GRIT,BLACK,MOSS,PORT,BRICK,LEAD][index]
    curb=[FREE,WET,IRON,GRIT,CINDER,IRON][index]
    # All six decks meet the same graded embankment standard.
    box(s,(X,Y,3.697),(14.,112.,.606),CINDER if stone else WET)
    for sg in (-1,1):
        box(s,(X+sg*5.93,Y,4.07),(2.14,112.,.18),SMOKE)
        box(s,(X+sg*4.94,Y,4.16),(.22,112.,.14),GRIT)
        box(s,(X+sg*6.97,Y,3.86),(.27,112.,.24),mat)
        box(s,(X+sg*6.84,Y,4.24),(.38,112.,.31),curb)
        for z,r,M in ((4.49,.09,IRON),(5.21,.095,IRON),(5.46,.15,BRASS if hero else IRON)):
            box(s,(X+sg*6.84,Y,z),(r,112.,r),M)
        n=152 if hero else 80
        for i in range(n+1):
            y=Y+112.*(i/n-.5);r=.19 if i%4==0 else .078
            box(s,(X+sg*6.84,y,4.88),(r,r,1.03),WET)
            if hero and i%4==0:
                ball(s,(X+sg*6.84,y,5.6),.145,BRASS)
            if hero and i:
                b=Y+112.*((i-.5)/n-.5)
                for k in (-1,1):
                    bar(s,(X+sg*6.84,b+.32*k,4.91),(X+sg*6.84,b,5.16),.065,IRON)
                    bar(s,(X+sg*6.84,b+.32*k,4.91),(X+sg*6.84,b,4.57),.065,IRON)
        # Sloped end deck from Z4 to bank Z0; its masonry base is closed down to the quay.
        R=rx(-sg*atan2(4.,27.))
        s.box((X,Y+sg*69.5,1.65),(14.,sqrt(745.),.69),*FREE,R)
        for k in (-1,1):
            s.box((X+6.34*k,Y+sg*69.5,2.07),(1.42,sqrt(745.),.16),*GRIT,R)
            s.box((X+6.81*k,Y+sg*69.5,2.46),(.44,sqrt(745.),.86),*curb,R)
            s.box((X+6.81*k,Y+sg*69.5,2.98),(.51,sqrt(745.),.18),*mat,R)
            x=X+k*6.84
            m.q((x,Y+sg*56.,-.43),(x,Y+sg*83.,-.43),(x,Y+sg*83.,-.16),(x,Y+sg*56.,3.72),curb)
        box(s,(X,Y+sg*53.,-1.12),(14.86,6.17,9.11),curb)
        for j in range(-2,3):
            if not hero and j%2:continue
            y=Y+25.48*j
            box(s,(X+sg*6.39,y,4.69),(.93,.93,1.19),mat if stone else FREE)
            box(s,(X+sg*6.39,y,5.36),(1.1,1.1,.19),GRIT)
            lamp(s,m,(X+sg*6.39,y,5.44),1.14 if hero else .88)
    # Three clear waterways span the river, tied at a pair of cutwaters.
    for sg in (-1,1):
        yc=Y+sg*23.61
        for z,w,b,h,M in [(-3.92,19.3,6.35,3.18,BASALT),(-1.77,16.91,5.48,1.39,curb),
                           (.58,15.4,5.12,4.37,FREE),(2.86,16.86,5.69,.42,GRIT),(3.29,15.81,5.54,.46,curb)]:
            box(s,(X,yc,z),(w,b,h),M)
        for k in (-1,1):
            pt0=(X+k*7.,yc,0.)
            m.lathe(pt0,[(-6.,3.22,None),(-3.6,3.22,BASALT),(-3.4,3.31,GRIT),(-3.1,2.86,PIER),
                 (2.4,2.53,FREE),(2.7,2.86,PORT),(3.28,2.91,GRIT),(3.72,2.55,PORT),(3.72,0.,GRIT)],10)
            if hero:
                for j in range(-3,3):cyl(s,pt(pt0,0.,0,j+.34),2.73-.07*j,.095,PATINA)
                cyl(s,(X+k*7.8,yc,4.01),1.44,.86,PORT)
                cyl(s,(X+k*7.8,yc,4.83),.86,.99,GRIT)
                lamp(s,m,(X+k*7.8,yc,5.26),1.37)
    for span,(cy,R) in enumerate(((0.,21.23),(-38.,12.11),(38.,12.11))):
        yc=Y+cy;rise=7.14 if not span else 6.35;zc=2.68
        n=42 if hero else 24
        def S(u):return yc+R*sin(u),zc+rise*(sqrt(max(0.,cos(u)))-1.)
        for i in range(n):
            u0=pi*(i/n-.5);u1=pi*((i+1)/n-.5)
            y0,z0=S(u0);y1,z1=S(u1)
            if stone:
                # Running bonds across the cope and segmental barrel. Extra ribbing inside hero bridge.
                if hero:
                    for j in range(12):
                        x=X-7.+j*14/12
                        M=[FREE,PIER,('66605A',0),('5A554F',0)][(i*13+j*13+i*j)%4]
                        m.q((x,y0,z0),(x,y1,z1),(x+14/12,y1,z1),(x+14/12,y0,z0),M)
                    if not span:
                        for j in range(-3,4):
                            x=X+2.19*j
                            bar(s,(x,y0,z0-.053),(x,y1,z1-.053),.29,GRIT,.191)
                            if j%2==0:
                                bar(s,(x-.19,y0,z0-.03),(x-.19,y1,z1-.03),.075,BRASS)
                        for j in range(-3,3):
                            x=X+2.19*(j+.5)
                            if i%2==0:
                                box(s,(x,y0,z0-.04),(1.87,.07,.071),DARK)
                else:m.q((X-7,y0,z0),(X-7,y1,z1),(X+7,y1,z1),(X+7,y0,z0),curb)
                for k in (-1,1):
                    xx=X+k*7
                    m.q((xx,y0,z0),(xx,y1,z1),(xx,y1,3.71),(xx,y0,3.71),curb)
                    # Radiating stepped voussoirs and bevelled keystones stand proud of the face.
                    a,b=S(u0+.004);c1,d1=S(u1-.004)
                    q=xx+k*.18
                    P=(q,a,b);Q=(q,c1,d1)
                    pa=(q,a+.64*sin(u0),b+.64*cos(u0))
                    qa=(q,c1+.64*sin(u1),d1+.64*cos(u1))
                    m.q(P,Q,qa,pa,mat if i%3 else (CREAM if hero else GRIT))
                    m.q((xx,a,b),(xx,c1,d1),Q,P,PIER)
                    m.q(pa,qa,(xx,qa[1],qa[2]),(xx,pa[1],pa[2]),GRIT)
                    bar(s,pa,qa,.097,GRIT if not hero else PORT)
                    if hero:
                        bar(s,P,Q,.099,PATINA)
                        if i%2:
                            p=(q+k*.05,(pa[1]+Q[1])*.5,(pa[2]+Q[2])*.5)
                            ball(s,p,(.129,.156,.156),BRASS)
            else:
                # Bolted iron ribs and spandrel lattices leave the sky open under three crossings.
                for j in (-2,-1,0,1,2):
                    x=X+j*3.4
                    bar(s,(x,y0,z0),(x,y1,z1),.52,mat,.41)
                    if abs(j)==2:
                        bar(s,(x,y0,z0+.26),(x,y1,z1+.26),.61,WET,.094)
                        if i%2==0:
                            bar(s,(x,y0,z0),(x,y0,3.42),.19,LEAD)
                            Y1,Z1=S(u0+2*pi/n)
                            bar(s,(x,y0,z0),(x,Y1,3.39),.09,IRON)
                    if i%4==0 and j<2:bar(s,(x,y0,z0),(x+3.4,y0,z0),.24,WET)
    if index in (1,2,5):
        for k in (-1,1):
            x=X+k*6.56
            for cy,w,h in [(0,23.5,7.3),(-38.5,14.,4.2),(38.5,14.,4.2)]:
                if index==1 and cy:continue
                for j in range(16):
                    def tr(t):
                        y=Y+cy+w*(2*t-1.)
                        z=(h*(sin(t*pi)**.87) if index==1 else h*.74*(1.-abs(t-.5)**3*6.) if index==2 else h*.56)+5.27
                        return y,z
                    y0,z0=tr(j/16);y1,z1=tr((j+1)/16)
                    bar(s,(x,y0,z0),(x,y1,z1),.38,mat)
                    bar(s,(x,y0,4.17),(x,y0,z0),.173,IRON)
                    if index!=1:
                        bar(s,(x,y0,5.2 if j%2 else z0),(x,y1,z1 if j%2 else 5.2),.155,mat)
    if hero:
        for sg in (-1,1):
            for k in (-1,1):
                x=X+sg*6.18;y=Y+k*14.14
                # Pendants highlight the edges of the water passage, outside the navigation channel.
                pipe(s,(x,y,1.96),(x,y,.673),.044,IRON)
                m.lathe((x,y,0),[(.08,.048,None),(.22,.21,BRASS),(.72,.24,WARM),(.82,.37,WET),(1.,.08,PATINA)],8)
                ball(s,(x,y,.55),.214,GAS)
        for sg in (-1,1):
            fc=Face(s,m,(X+sg*7.146,Y,3.01),sg*pi/2)
            fc.C(0,0,.094,.82,.26,GRIT);fc.C(0,0,.254,.673,.12,VARNISH)
            fc.ring(0,0,.338,.63,.059,GILT)
            for j in range(9):
                a=j*tau/9
                fc.L((.2*cos(a),.2*sin(a),.353),(.512*cos(a+.13),.512*sin(a+.13),.353),.071,BRASS)
            fc.C(0,0,.346,.163,.084,GILT)
def bridges(s,m):
    for j,x in enumerate(BRIDGES):bridge(s,m,j,x)


# ---- Choir, rose windows and the high crossing ---------------------------------------
JEWELS=[('E2AA67',16),('C24B47',16),('F1BD6A',16),('52739E',16),('892F49',16),('437375',16),('874259',16)]
def lancet(f,u,z,d,w,h,lit,rich=False):
    """Lead-light lancet whose apex is made by two circular sweeps, laid in three planes."""
    r=w*.5;t=min(.31,w*.074);spring=z+h-r*1.66
    f.B(u,(spring+z)*.5,d,w,spring-z,.17,lit)
    for sg in (-1,1):
        f.B(u+sg*(r+.09*t),(spring+z)*.5,d+.087,t*1.21,spring-z,.34,GRIT)
        if rich:
            f.B(u+sg*r*.42,(spring+z)*.5,d+.13,t*.49,spring-z,.16,BASALT)
            f.B(u+sg*(r+.95*t),z+(spring-z)*.5,d+.073,.103,spring-z,.41,CREAM)
    f.B(u,z,d+.16,w+.21,.18,.5,GRIT)
    for i in range(1,5 if rich else 3):
        f.Q(u,z+i*(spring-z)/(5 if rich else 3),d+.107,w,.085,IRON)
    for sg in (-1,1):
        last=None
        for i in range(11):
            a=i*pi/30
            X=u+sg*r*(2.*cos(a)-1.);H=spring+r*1.915*sin(a)
            P=f.P(X,H,d+.081)
            if last is not None:
                f.m.q(f.P(u,h0,d+.081),last,P,f.P(u,H,d+.081),lit)
                bar(f.s,last+.095*f.O,P+.095*f.O,t*1.09,PORT)
                if rich:
                    x0=X+sg*t*.95*cos(a);y0=H+t*.93*sin(a)
                    bar(f.s,f.P(xp,yp,d+.27),f.P(x0,y0,d+.27),t*.53,GRIT)
            xp=X+sg*t*.95*cos(a);yp=H+t*.93*sin(a);last=P;h0=H
    if rich:
        f.ring(u,spring+.476*r,d+.19,.411*r,.115,DARK,12)
        for sg in (-1,1):
            f.band(u+.48*sg*r,spring,d+.25,.465*r,.14,BASALT,9,0.,pi,.12)
def rose(f,u,z,d,r,n=12):
    """Rose built as concentric glass cells and layered stonework, not an image decal."""
    M=f.m;centre=f.P(u,z,d)
    f.C(u,z,d-.08,r*1.14,.4,DARK)
    for radius,w,h,mat in [(1.144,.086,.24,GRIT),(1.088,.049,.33,CREAM),(1.039,.051,.43,PORT),
         (1.,.033,.46,SMOKE),(.94,.034,.36,BRASS),(.8,.034,.34,GRIT),(.38,.05,.42,PORT),
         (.324,.033,.44,BRASS),(.14,.028,.39,GRIT)]:
        f.band(u,z,d+h,r*radius,w*r,mat,n*6,depth=h-.1,side=SMOKE)
    rng=Random(521)
    def P(a,v,k=.17):return f.P(u+v*r*cos(a),z+v*r*sin(a),d+k)
    for j in range(72):
        a=j*tau/72
        b=(j+1)*tau/72
        radial=[.0,.072,.179,.26,.319,.414,.56,.681,.797,.938,.99]
        for i in range(len(radial)-1):
            v0,v1=radial[i:i+2]
            idx=((j%6+2*i)%7 if i%2==1 else (i*3+j//6)%7)
            if i==0:idx=2
            if i in (4,7):idx=(1 if j%6<3 else 3)
            M.q(P(a,v0),P(a,v1),P(b,v1),P(b,v0),JEWELS[idx])
            if i in (4,5,7,8):M.tri(P(a,v0,.18),P(a,v1,.18),P(b,v1,.18),JEWELS[(idx+1)%7])
        if j%2==0:
            f.m.q(P(a-.003,.113,.19),P(a-.003,1.,.19),P(a+.003,1.,.19),P(a+.003,.113,.19),IRON)
        if j%3==0:
            ball(f.s,P(a,1.09,.48),.024*r,CREAM)
    for j in range(n):
        a=tau*j/n;A=a+pi/n
        bar(f.s,P(a,.32,.34),P(a,.93,.34),.035*r,GRIT)
        pipe(f.s,P(a,.37,.525),P(a,.88,.525),.006*r,CREAM)
        for rad,wid in ((.648,.171),(.872,.067),(.23,.062)):
            col=PORT if rad==.648 else GRIT
            x=u+r*rad*cos(A);y=z+r*rad*sin(A)
            f.ring(x,y,d+.42,r*wid,.021*r,col,16)
            if rad==.648:
                for k in range(4):
                    ang=A+pi/2*k
                    f.ring(x+.077*r*cos(ang),y+.077*r*sin(ang),d+.359,.068*r,.008*r,BRASS,8)
        for side in (-1,1):
            v=P(A,.327,.354)
            for kk in range(1,8):
                k=kk/7
                h=P(A+side*.92*pi/n*sin(k*pi)**.64,.327+k*.581,.354)
                bar(f.s,v,h,.019*r,PORT);v=h
    f.C(u,z,d+.23,.115*r,.16,JEWELS[2])
    for i in range(8):
        t=tau*i/8
        f.ring(u+cos(t)*r*.089,z+sin(t)*r*.089,d+.446,.031*r,r*.013,PORT,10)
def finial(s,m,p,k):
    m.lathe(p,[(0,.52*k,None),(.24*k,.52*k,GRIT),(.26*k,.48*k,PORT),(1.3*k,.412*k,GRIT),
               (1.45*k,.56*k,PORT),(1.69*k,.46*k,GRIT),(3.61*k,.09*k,SMOKE),(3.83*k,.049*k,CREAM)],8,pi/8)
    bar(s,V(p)+Z*3.7*k,V(p)+Z*4.23*k,.084*k,BRASS)
    ball(s,V(p)+Z*3.89*k,.136*k,BRASS)
def spire(s,m,p,r,H,metal=TURQ,hero=False):
    m.lathe(p,[(0.,1.15*r,None),(.03*H,1.03*r,LEAD),(.12*H,.89*r,metal),
               (.22*H,.738*r,metal),(.237*H,.756*r,BRASS),(.49*H,.463*r,metal),
               (.509*H,.489*r,LEAD),(.94*H,.077*r,metal),(H,.017*r,BRASS)],8,pi/8)
    for j in range(8):
        a=j*pi/4+pi/8
        for (u,h),(v,z) in zip([(1.15,0.),(.884,.115),(.74,.224),(.465,.506)],[(.884,.115),(.74,.224),(.465,.506),(.049,.966)]):
            bar(s,pt(p,r*u,a,H*h),pt(p,r*v,a,H*z),r*.028,BRASS if hero else LEAD)
        if hero:
            f=Face(s,m,pt(p,r*.757,j*pi/4),pi/2+j*pi/4)
            f.B(0,H*.115,0,.231*r,.132*H,.28*r,SMOKE)
            lancet(f,0,.078*H,.143*r,.129*r,H*.104,DULL)
            f.m.tri(f.P(-.13*r,.17*H,.151*r),f.P(.13*r,.17*H,.151*r),f.P(0,.24*H,.151*r),GRIT)
    cyl(s,V(p)+Z*H,.068*r,.26*r,BRASS)
    cyl(s,V(p)+Z*(H+.21*r),.021*r,.42*r,GILT)
    ball(s,V(p)+Z*(H+.432*r),.068*r,GILT)
def gable(s,m,p,w,l,z,h):
    """Slate roof with sculpted ridges and regular metal seam battens."""
    x,y,_=p
    def P(dx,dy,dz):return x+dx,y+dy,z+dz
    for sg in (-1,1):
        yy=sg*l
        m.tri(P(-w,yy,0.),P(w,yy,0.),P(0.,yy,h),FREE)
        m.q(P(0,-l,h),P(w*sg,-l,0),P(w*sg,l,0),P(0,l,h),ROOF)
        for k in (-1,1):
            bar(s,P(k*w,yy,0),P(0,yy,h),.58,PORT)
        for i in range(15):
            q=(i/7-1)*l
            bar(s,P(w*sg,q,.08),P(0,q,h+.09),.19,LEAD)
    bar(s,P(0,-l,h+.094),P(0,l,h+.094),.43,PATINA)
def cathedral(s,m):
    x,y=-619.,354.
    # A transverse masonry nave and cloister built in local bay widths.
    for z,w,d,h,mat in [(.86,68.,90.,2.8,FREE),(1.91,66.,87.,1.2,GRIT),(16.1,48.,78.,28.,CINDER),
            (33.,29.3,78.,39.,FREE),(32.4,59.6,21.7,26.3,FREE)]:
        box(s,(x,y,z),(w,d,h),mat)
    gable(s,m,(x,y,0),15.91,40.6,52.17,13.3)
    # The soaring choir roof and lead-capped buttresses.
    for sg in (-1,1):
        xw=x+sg*24.
        for i in range(7):
            yy=y+(i-3)*11.8
            f=Face(s,m,(xw,yy,0.),sg*pi/2)
            f.B(0,17,.22,2.01,30.,2.42,PIER)
            for zz,ww in [(4.2,2.6),(17.96,2.29),(27.43,2.19),(31.2,2.51)]:f.B(0,zz,.22,ww,.56,2.94,PORT)
            finial(s,m,(xw+sg*.46,yy,31.5),1.44)
            if i<6:
                for u in (3.31,8.63):
                    lancet(f,u*sg,6.1,.03,3.2,19.65,DULL if i%2 else JEWELS[1])
                    lancet(f,u*sg,33.,-9.32,3.79,16.75,JEWELS[(i+1)%7])
            for zz in (29.74,35.91):
                prev=None
                for j in range(9):
                    t=j/8
                    p=(xw-sg*(t*10.),yy,zz+9.18*sqrt(t))
                    if j:bar(s,prev,p,.93,GRIT,1.08)
                    if j in (1,3,5,7):bar(s,p,(p[0],p[1],p[2]-3.82),.23,PORT)
                    prev=p
                bar(s,(xw,yy,zz+2.87),(xw-sg*10.,yy,zz+10.68),.68,PORT)
        side=Face(s,m,(x+29.8*sg,y,0),sg*pi/2)
        rose(side,0,33.,.15,7.65)
        for u in (-10.,10.):
            side.B(u,25.,.36,1.16,40.,1.69,GRIT);finial(s,m,side.P(u,45.1,.39),1.45)
        side.m.tri(side.P(-11.,45.19),side.P(11.,45.19),side.P(0,58.),SMOKE)
        for u in (-1,1):side.L((u*11.41,45.,.28),(0,58.,.28),.76,PORT)
    # Two closed crossing wings and stone seam caps.
    for sg in (-1,1):
        for v in (-1,1):
            y0=y+v*11.17;Q=(x+sg*30.41,y0,45.22);R=(x+sg*30.41,y,58.27)
            m.q(Q,R,(x,y,58.27),(x,y0,45.22),ROOF)
            bar(s,Q,R,.62,GRIT)
            for z in range(4,30,3):
                bar(s,(x+sg*z,y0,45.3),(x+sg*z,y,58.3),.19,LEAD)
    m.tri((x-13.78,321.16,64.4),(x+13.78,321.16,64.4),(x,321.16,77.03),GRIT)
    for sg in (-1,1):
        m.q((x+sg*13.8,313.37,64.27),(x,313.37,77.03),(x,321.16,77.03),(x+sg*13.8,321.16,64.27),ROOF)
    # Façade rises past the aisle roof into a decorated gable. South rose is a 21 m instrument.
    box(s,(x,317.29,33.),(27.3,7.64,64.),FREE)
    F=Face(s,m,(x,313.37,0.),0.)
    F.m.tri(F.P(-13.77,64.4),F.P(13.77,64.4),F.P(0,77.03),GRIT)
    for sg in (-1,1):
        F.L((sg*13.77,64.28,.24),(0,77.03,.24),.94,PORT)
        for j in range(4):finial(s,m,F.P(sg*(11.59-2.66*j),66.29+j*2.43,.19),.58)
        F.B(sg*12.68,36.66,.32,1.35,59.,.94,PORT)
        F.B(sg*11.93,36.,.21,.26,57.,.69,SMOKE)
    rose(F,0.,51.43,.32,10.17)
    rose(F,0.,68.25,.29,2.56,8)
    for i in range(-3,4):lancet(F,i*3.25,26.4,.23,2.46,10.35,JEWELS[(i+5)%7],True)
    for h,w,M in ((23.6,.82,GRIT),(24.56,.37,PORT),(37.5,.98,GRIT),(38.35,.35,CREAM),(63.43,.71,PORT)):
        F.B(0,h,.28,27.92,w,1.74,M)
    for i in (-1,0,1):
        lancet(F,i*8.11,2.36,.5,6.72,18.74-2.18*abs(i),EBONY,True)
        for u in (-3.6,3.6):
            xx=i*8.11+u
            F.T(xx,10.72,.87,.31,16.6,PORT);finial(s,m,F.P(xx,18.72,.86),.61)
    # Pair of accessible belfries with dark sounding boards set behind traceried openings.
    for sg in (-1,1):
        c=V((x+sg*20.17,322.13,0.))
        for zz,w,h,M in [(34.5,13.92,66.,PIER),(57.56,14.51,2.,PORT),(67.,14.67,.88,GRIT),
                (68.21,15.76,.76,PORT),(69.04,15.42,.66,SMOKE),(70.,14.39,1.55,GRIT)]:
            box(s,c+Z*zz,(w,w,h),M)
        for j in range(4):
            A=j*pi/2;f=Face(s,m,c-rz(A)[:,1]*6.98,A)
            for h in (5.,21.,36.,55.06,65.6):f.B(0,h,.17,14.36,.52,.86,PORT)
            for u in (-3.06,3.06):
                for zz,hh in ((7.,12.),(23.,11.7),(38.,15.),(56.79,8.43)):
                    lancet(f,u,zz,.24,4.28,hh,DULL if zz>53 else JEWELS[3 if sg>0 else 0],True)
                for r in range(9):f.B(u,57.+r*.54,.42,3.79,.18,.31,LEAD)
            f.B(5.79,35.,.71,1.56,65.61,1.92,GRIT)
            f.B(5.79,45.,1.76,.53,45.,.61,PORT)
            for zz in (6.,22.,36.,56.,65.):f.B(5.79,zz,.86,1.92,.66,2.5,CREAM)
            finial(s,m,f.P(5.97,69.12,.51),2.41)
            for u in (-3.,0.,3.):finial(s,m,f.P(u,70.64,.06),.77)
        spire(s,m,c+Z*70.2,6.34,28.61,TURQ,True)
    # Broach spire rising out of the crossing, with eight deeply recessed louvres.
    C=V((x,358.,0.))
    m.lathe(C,[(43.,10.,None),(64.1,10.,SMOKE),(64.58,10.22,GRIT),(65.14,9.88,PORT),
              (75.28,9.46,FREE),(75.8,10.13,GRIT),(76.41,10.32,PORT),(77.,9.82,SMOKE)],8,pi/8)
    for j in range(8):
        a=j*pi/4;f=Face(s,m,pt(C,9.12,a),a+pi/2)
        lancet(f,0.,65.26,.12,4.36,9.53,JEWELS[2],True)
        finial(s,m,pt(C,9.47,a+pi/8,76.8),1.64)
    spire(s,m,C+77.*Z,9.54,33.41,INK,True)
    for sg in (-1,1):
        p=(x+sg*21.,385.,0)
        box(s,(p[0],p[1],18.),(9.,9.,34.8),GRIT)
        spire(s,m,(p[0],p[1],35.1),5.01,14.2,TURQ)


def dial(f,R):
    """Enameled lamp-backed four-face clock, cast chapter ring and raised Roman characters."""
    f.C(0,0,.1,R*1.187,.54,LEAD)
    f.C(0,0,.45,R*1.102,.33,BLACK)
    f.C(0,0,.627,R*1.013,.22,('AD8E5E',16))
    for rad,t,M in [(1.187,.043,BRASS),(1.117,.067,GRIT),(1.061,.034,GILT),(1.013,.012,BLACK),
                     (.972,.052,PATINA),(.907,.025,IRON),(.68,.026,IRON),(.56,.014,PATINA),(.41,.016,BRASS)]:
        f.band(0.,0.,.86,rad*R,t*R,M,72,depth=.23)
    def v(a,v,h=.888):return f.P(sin(a)*R*v,cos(a)*R*v,h)
    for j in range(60):
        a=j*pi/30
        bar(f.s,v(a,.903),v(a,.973),R*(.019 if j%5==0 else .0092),BLACK)
        if j%5==0:
            ball(f.s,v(a,1.053,.964),R*.026,BRASS)
            bar(f.s,v(a,.552,.792),v(a,.68,.792),R*.013,BLACK)
    for j,txt in enumerate(('XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI')):
        a=j*pi/6
        U=f.U*cos(a)-Z*sin(a);W=f.U*sin(a)+Z*cos(a)
        C=f.P(0,0,.927)+.788*R*W
        def P(x,y):return C+U*R*x+W*R*y
        offset=0.;weights=[.058 if c=='I' else .11 for c in txt]
        for k,c in enumerate(txt):
            center=-.5*sum(weights)+offset+.5*weights[k]
            offset+=weights[k]
            if c=='I':
                bar(f.s,P(center,-.083),P(center,.083),R*.024,BLACK)
                for u in [-.078,.078]:bar(f.s,P(center-.026,u),P(center+.026,u),R*.014,BLACK)
            else:
                for q in (-1,1):
                    bar(f.s,P(center+.043*q,.083),P(center-(.039*q if c=='X' else 0),-.082),R*.019,BLACK)
    for k in range(12):
        a=k*pi/6
        for sg in (-1,1):
            bar(f.s,v(a,.187,.853),v(a+.184*sg,.407,.853),R*.017,BRASS)
            bar(f.s,v(a+.184*sg,.407,.853),v(a,.563,.853),R*.017,BRASS)
    f.C(0.,0.,1.02,.116*R,.41,BRASS)
    f.C(0.,0.,1.33,.054*R,.23,BLACK)
    # 10:08; an open skeleton pair with diamond terminals.
    for j,(a,w,k) in enumerate(((tau*8/60,.856,.046),(tau*(10+8/60)/12,.658,.072))):
        d=1.13+j*.12
        bar(f.s,v(a,-.214,d),v(a,w*.76,d),k*R,BLACK)
        for sg in (-1,1):
            bar(f.s,v(a,w*.53,d),v(a+.084*sg,w*.728,d),k*R*.49,BLACK)
            bar(f.s,v(a+.084*sg,w*.728,d),v(a,w,d),k*R*.43,BLACK)
        ball(f.s,v(a,-.169,d),.061*R,BLACK)
def clockhouse(s,m):
    cx=-380.;cy=430.;p=V((cx,cy,0.))
    for z,w,h,M in ((2.11,41.2,5.4,PIER),(11.4,34.6,16.4,FREE),(19.92,35.4,1.73,PORT),(21.63,33.52,1.75,SMOKE),
            (43.4,23.6,44.55,BRICK),(62.34,24.11,2.72,GRIT),(64.6,24.71,1.08,CREAM),
            (66.48,23.88,2.86,FREE),(77.27,23.46,20.91,FREE),(87.16,24.8,1.34,GRIT),
            (88.16,25.7,1.47,PORT),(89.11,24.84,.77,PATINA),(91.12,22.64,3.42,LEAD)):
        box(s,p+Z*z,(w,w,h),M)
    for j in range(4):
        a=j*pi/2
        f=Face(s,m,p-rz(a)[:,1]*11.82,a)
        for u in (-13.24,-6.62,0.,6.62,13.24):
            lancet(f,u,5.74,5.64,4.16,11.71,DULL if u else WARM)
        for u in (-6.,-2.,2.,6.):
            for z in (25.,42.6):lancet(f,u,z,.08,3.16,15.2,DULL if u<0 else ('AF6A36',4),True)
        for v in (25.,41.,59.9,64.08,86.67):
            f.B(0,v,.19,23.36,.76,1.26,GRIT)
            f.B(0,v+.44,.3,23.67,.13,1.27,PORT)
        for u in (-10.,10.):
            f.B(u,45.,.68,2.18,43.,1.38,GRIT)
            f.B(u,78.,.68,2.11,19.,1.47,GRIT)
            f.B(u,76.32,1.43,.51,17.38,.16,PORT)
            for v in (25.,41.,59.9,64.08,86.67):f.B(u,v,.86,2.59,1.17,1.42,PORT)
            finial(s,m,f.P(u,87.68,-.23),2.28)
        for i in range(-6,7):
            f.B(i*1.493,65.4,.62,.77,.88,1.19,FREE)
            f.B(i*1.493,86.12,.62,.77,.97,1.12,SMOKE)
        dial(f.sub(0,76.48,.24),7.88)
        for i in (-1,1):
            for k in (-1,1):
                F=f.sub(i*8.13,76.56+k*8.24,.67)
                F.C(0,0,.17,1.17,.43,BLACK)
                F.ring(0.,0.,.43,.99,.19,BRASS)
                for u in range(4):F.ring(.49*cos(u*pi/2),.49*sin(u*pi/2),.51,.32,.09,PORT,9)
    # Weathered copper mansard with a bell lantern. Distinct from the cathedral.
    for i in range(4):
        f=Face(s,m,p,i*pi/2)
        m.q(f.P(-12.79,90.,12.79),f.P(12.79,90.,12.79),f.P(5.93,100.,5.93),f.P(-5.93,100.,5.93),TURQ)
        for j in range(-4,5):
            f.L((3.2*j,90.,12.86),(1.48*j,100.,5.98),.21,BRASS if abs(j)==4 else LEAD)
        for j in (-2,-1,0,1,2):
            f.B(j*1.96,103,5.42,1.05,7.,1.23,PORT)
        f.B(0,103,4.11,10.,6.,.9,DARK)
    for h,w in ((100.2,13.1),(105.9,12.5),(106.64,13.62)):
        ledge(s,p,w,w,h,GRIT,.78)
    m.lathe(p,[(106.88,7.41,None),(108.,6.42,LEAD),(110.,4.77,TURQ),(111.76,1.93,TURQ),
                 (112.57,1.49,BRASS),(113.2,.79,BRASS),(116.34,.16,PATINA)],16)
    ball(s,p+Z*115.,.53,GILT)


def panel(f,x,y,d,w,h,M,E):
    """Raised panel with moulded inset, square corner beads and a shadow rebate."""
    BRASS=('5B5445',2)
    f.B(x,y,d,w,h,.065,M)
    for sg in (-1,1):
        f.B(x+sg*(w*.5-.049),y,d+.041,.089,h,.071,E)
        f.B(x,y+sg*(h*.5-.046),d+.047,w,.091,.076,E)
        f.B(x+sg*(w*.5-.111),y,d+.038,.024,h-.157,.026,BRASS)
        f.B(x,y+sg*(h*.5-.102),d+.042,w-.17,.026,.034,BRASS)
    f.B(x,y,d+.064,w-.286,h-.286,.044,M)
def seal(f,r):
    """Unlettered eye-and-key plate. Two lids, double escutcheon, fluted brass bezel."""
    f.C(0,0,0.,r*1.096,.082,EBONY)
    f.C(0,0,.05,r*1.03,.083,BRASS)
    f.C(0,0,.108,r*.954,.072,VARNISH)
    f.ring(0,0,.146,r*.917,.033*r,GILT,48)
    f.ring(0,0,.145,r*.827,.018*r,BRASS,48)
    for k in range(24):
        a=pi*k/12;f.C(r*.866*cos(a),r*.866*sin(a),.164,.014*r,.044,BRASS)
        if k%3==0:f.C(r*.872*cos(a),r*.872*sin(a),.197,.028*r,.033,GILT)
    for sg in (-1,1):
        for i in range(16):
            a=i/16;b=(i+1)/16
            f.L(((a-.5)*1.59*r,sg*sin(pi*a)*.377*r+.129*r,.174),
                ((b-.5)*1.59*r,sg*sin(pi*b)*.377*r+.129*r,.174),r*.049,GILT)
        for k in range(4):
            q=.099+(.134*k)
            f.L((q*r*sg,-.338*r,.168),((q+.052)*r*sg,-(.452-.043*k)*r,.168),.029*r,BRASS)
    f.C(0,.127*r,.185,.294*r,.04,BRASS)
    f.ring(0,.127*r,.222,.247*r,.024*r,GILT)
    f.C(0,.127*r,.219,.118*r,.035,BLACK)
    f.B(0,-.278*r,.186,.127*r,.68*r,.052,GILT)
    f.B(.079*r,-.486*r,.189,.194*r,.134*r,.055,BRASS)
    f.B(.089*r,-.616*r,.191,.227*r,.081*r,.062,GILT)
def office(s,m):
    # Soot-darkened street hardware, dissimilar to gilded civic and church mouldings.
    BRASS=('75674F',2);GILT=('9A8662',2);PORT=('867F75',3);GRIT=('575553',0)
    TEAK=('402E29',1);VARNISH=('273534',1);OAK=('2C2625',1)
    c=(-381.,270.,0.);f=Face(s,m,c);rng=Random(819)
    f.B(0,10.59,-12,36.,21.32,24.,BRICK)
    f.B(0,3.85,-.07,35.76,7.69,.37,FREE)
    f.B(0,.55,.17,36.54,1.14,.48,PIER)
    # Rusticated limestone floor plus courses of Flemish bond; signs are all sculpted, no type.
    for j in range(11):
        for i in range(-8,9):
            u=2.19*i+(j%2)*.48
            if abs(u)<3.89 or abs(u)>17.2:continue
            f.B(u,1.21+j*.55,.163,2.155,.523,.14,rng.choice((GRIT,FREE,('817664',3),('74675B',3))))
    for zh,w,b,M in ((.29,.48,.29,DARK),(1.02,.38,.26,GRIT),(6.79,.26,.41,PORT),
            (7.33,.58,.67,PIER),(7.72,.27,.93,PORT),(12.91,.41,.29,GRIT),(18.73,.44,.41,PORT),
            (20.32,.58,1.02,FREE),(20.93,.24,1.49,PORT)):
        f.B(0,zh,b*.34,36.73,w,b,M)
    for u in (-17.24,-12.48,-7.46,7.46,12.48,17.24):
        for v in range(12):f.B(u,1.31+v*.465,.427,.84,.441,.45,GRIT if v%2 else FREE)
        f.B(u,6.53,.53,1.17,.48,.72,PORT)
    # Canted bay windows; individual sash pieces and central radiused fanlights.
    for sg in (-1,1):
        for ii in range(3):
            u=sg*(5.18+4.91*ii)
            for z,h in [(3.87,4.12),(10.29,3.74),(15.95,3.52)]:
                base=.41 if z<7 else .095
                f.B(u,z,base,3.22,h,.36,EBONY)
                f.B(u,z,base+.19,2.89,h-.17,.084,('996A4B',4) if ((ii==1 or z<7 and sg<0) and ii>0) else ('423F40',17))
                for k in range(-3,4):
                    f.B(u+k*.483,z,base+.299,.072 if abs(k)<3 else .134,h,.112,OAK)
                for k in range(-2,3):
                    f.B(u,z+(h-.22)*k/5,base+.302,2.96,.076,.111,TEAK)
                for side in (-1,1):
                    f.B(u,z+side*h*.52,base+.05,3.58,.223,.71,PORT)
                    f.B(u+side*1.706,z,base+.035,.22,h,.54,FREE)
                if z<7:
                    for k in range(-3,4):
                        f.L((u+k*.448-.35,z-h*.42,base+.324),(u+k*.448+.35,z-h*.09,base+.324),.049,IRON)
                        f.L((u+k*.448+.35,z-h*.42,base+.324),(u+k*.448-.35,z-h*.09,base+.324),.049,IRON)
            # Shed roof dormers on an inset slate mansard.
            f.B(u,21.79,-1.57,2.81,2.88,2.69,ROOF)
            f.B(u,21.91,-.201,2.18,1.94,.105,DULL)
            f.B(u,21.88,-.083,.13,2.11,.15,GRIT)
            f.m.tri(f.P(u-1.61,23.21,-.17),f.P(u+1.61,23.21,-.17),f.P(u,24.81,-.17),FREE)
    for j in range(3):
        u=(j-1)*2.98
        for zz in (10.39,16.02):
            f.B(u,zz,.17,2.47,3.73,.34,PIER)
            f.B(u,zz,.41,2.13,3.36,.15,COLD if j%2 else DULL)
            for sub in (-.73,0,.73):f.B(u+sub,zz,.498,.064,3.4,.082,WET)
            for sub in (-.84,0,.84):f.B(u,zz+sub,.501,2.24,.065,.082,WET)
    f.B(0,22.57,-12.,35.,3.74,19.67,INK)
    for v in (-1.,1.):
        m.q(f.P(-18.,20.99,-12.+v*12),f.P(18.,20.99,-12.+v*12),
            f.P(17.52,24.38,-12.+v*8.33),f.P(-17.52,24.38,-12.+v*8.33),ROOF)
        for u in (-1.,1.):
            f.B(v*13.36,24.66,-12.+u*7.52,2.8,6.44,1.66,TERRA)
            f.B(v*13.36,27.65,-12.+u*7.52,3.16,.41,1.98,DARK)
            for j in (-1,0,1):f.T(v*13.36+j*.89,28.26,-12.+u*7.52,.259,1.09,COAL)
    for sg in (-1,1):
        side=Face(s,m,(-381.+sg*18,282.,0),sg*pi/2)
        for zz in (.37,1.18,7.36,13.09,20.65):side.B(0,zz,.09,24.07,.37,.39,GRIT)
        for k in (-2,-1,0,1,2):
            for z in (3.81,10.34,16.21):
                u=k*4.31
                side.B(u,z,.129,2.76,3.92,.32,PIER)
                side.B(u,z,.317,2.46,3.53,.143,WARM if k==1 else DULL)
                for j in (-1,0,1):side.B(u+.62*j,z,.45,.083,3.41,.128,IRON)
                for j in (-1,0,1):side.B(u,z+.83*j,.453,2.45,.084,.132,IRON)
        side.B(11.37,10.3,.176,.76,20.28,.47,FREE)
        side.B(-11.37,10.3,.176,.76,20.28,.47,FREE)
    # Stoop and jambs. Front path kept open to y=265.4 at all heights.
    for j in range(5):
        f.B(0,.157+j*.158,2.07-j*.284,7.3-.19*j,.304,4.18-.57*j,GRIT if j%2 else SMOKE)
        f.B(0,.292+j*.158,4.12-.565*j,7.35-.19*j,.063,.13,PORT)
    f.B(0,3.15,.358,5.11,5.81,.57,EBONY)
    for sg in (-1,1):
        # Geometric carving on solid door leaves; aged brass fastenings.
        u=sg*.929
        f.B(u,3.027,.68,1.812,4.389,.16,OAK)
        panel(f,u,1.68,.807,1.51,1.21,TEAK,EBONY)
        panel(f,u,3.50,.824,1.51,2.046,VARNISH,OAK)
        f.B(u,1.042,.849,1.622,.23,.049,BRASS)
        f.B(u,4.922,.828,1.52,.53,.075,('95603B',4))
        for j in range(9):f.B(u+(j-4)*.171,4.921,.902,.042,.564,.087,EBONY)
        for k in range(19):
            f.C(sg*1.777,1.1+.207*k,.858,.029,.033,BRASS)
        for h in (1.69,3.96):
            f.C(sg*1.842,h,.914,.072,.069,PATINA)
            f.B(sg*1.63,h,.906,.48,.079,.052,PATINA)
        x=sg*.264
        f.B(x,2.75,.973,.216,.79,.058,BRASS)
        for zz in (2.48,3.01):f.C(x,zz,1.049,.087,.139,BRASS)
        f.T(x,2.74,1.126,.051,.538,GILT)
        f.ring(u,3.56,1.012,.248,.049,BRASS,24);f.C(u,3.835,1.027,.093,.087,GILT)
        # Sunk ring mount, a working latch, and letter flap beneath each knocker.
        f.C(u,3.56,.942,.33,.088,EBONY);f.C(u,3.56,.996,.286,.058,BLACK)
        f.ring(u,3.56,1.027,.311,.021,BRASS,32)
        for j in range(8):
            a=j*pi/4
            f.C(u+.287*cos(a),3.56+.287*sin(a),1.058,.024,.048,PATINA)
        f.ring(u,3.56,1.07,.227,.039,BRASS,32)
        f.B(u,3.136,.938,.709,.076,.117,BLACK)
        f.C(u,3.01,.988,.079,.071,BRASS)
        f.B(u,2.956,1.031,.044,.144,.041,BLACK)
        f.B(u,2.34,.919,.946,.247,.081,BRASS)
        f.B(u,2.337,.967,.748,.126,.028,EBONY)
        f.B(u,2.386,.984,.782,.077,.023,PATINA)
        for n in (-1,1):
            f.C(u+n*.434,2.34,.98,.024,.042,BLACK)
            for h in (1.29,2.02,2.692,4.314):
                f.C(u+n*.569,h,.947,.021,.032,PATINA)
        for j in range(7):
            f.B(u+(.158*(j-3)),1.683,.913,.014,.868,.03,EBONY)
        # Soot-black ashlar jambs with restrained narrow ribs.
        f.B(sg*2.47,3.816,.64,1.09,5.78,.89,PIER)
        for j in range(13):
            f.B(sg*2.463,1.59+.412*j,1.052,1.039,.389,.226,GRIT if j%3 else CINDER)
        for q in (-1,1):
            f.B(sg*2.468+.386*q,3.938,1.218,.131,4.906,.21,FREE)
            f.B(sg*2.471+.461*q,3.938,1.278,.044,4.867,.098,LEAD)
        f.B(sg*2.467,1.31,.911,1.23,.877,.973,PIER)
        f.B(sg*2.467,1.783,.96,1.28,.143,1.11,FREE)
        f.B(sg*2.467,6.233,1.022,1.268,.143,.94,FREE)
        for r in (.22,.35):
            f.ring(sg*2.467,5.61,1.259,r,.033,BLACK)
        lamp(s,m,f.P(sg*3.17,1.281,3.03),.751)
        f.B(sg*3.17,.894,3.033,.82,.779,.83,PIER)
        f.B(sg*3.17,1.313,3.032,.967,.124,.954,PORT)
    # Upper fanlight, lead web, guarding lion's eye medallion and cobalt enamel surround.
    f.B(0,5.271,.89,3.78,.167,.19,BRASS)
    for sg in (-1,1):
        f.B(sg*1.939,5.786,.842,.117,1.26,.211,IRON)
    for n in range(32):
        def gp(a,r):return f.P(r*cos(a),5.31+sin(a)*r*.86,.756)
        lo=pi*n/32;hi=pi*(n+1)/32
        m.tri(gp(lo,0.),gp(lo,1.85),gp(hi,1.85),('A46D46',4) if n%4 else ('715646',12))
        bar(s,gp(lo,1.91),gp(hi,1.91),.119,BRASS)
        if n%2==0:bar(s,gp(lo,.093)+.088*f.O,gp(lo,1.88)+.088*f.O,.037,IRON)
    for rr in (1.08,1.41):
        for j in range(25):bar(s,gp(j*pi/25,rr)+.133*f.O,gp((j+1)*pi/25,rr)+.133*f.O,.046,BLACK)
    for z,w,h,d0,mat in ((6.93,6.94,.42,1.11,FREE),(7.16,7.1,.12,1.29,BRASS),(7.39,7.35,.34,1.41,PORT)):
        f.B(0,z,d0*.52,w,h,d0,mat)
    seal(f.sub(0,5.863,1.),.688)
    # Small unlettered cast plate and a bell push set into the left jamb.
    plaque=f.sub(-3.15,3.81,.61)
    panel(plaque,0.,0.,0.,.846,1.24,GRIT,PATINA)
    plaque.C(0,.079,.17,.143,.134,BRASS);plaque.C(0,.079,.264,.097,.13,BLACK)
    plaque.B(0,-.278,.165,.44,.081,.023,BLACK)
    for sg in (-1,1):
        for i in range(31):
            x=sg*(4.38+i*.442)
            f.T(x,1.032,3.27,.034,1.57,BLACK)
            ball(s,f.P(x,1.88,3.27),(.053,.053,.143),BRASS if not i%5 else PATINA)
        for h in (.87,1.67):f.B(sg*11.05,h,3.27,13.48,.071,.079,WET)
        for i in range(8):
            x=sg*(4.42+i*1.888)
            f.B(x,1.18,3.26,.164,1.74,.17,BLACK)
            ball(s,f.P(x,2.08,3.26),.139,BRASS)


# ---- Ironworks, flywheel and quay ----------------------------------------------------
def flanged(s,a,b,r,mat=IRON,n=3,bolts=False):
    a,b=V(a),V(b);R,L=_rail(a,b)
    s.cyl((a+b)*.5,r,L,*mat,R)
    for i in range(n+1):
        c=a+(b-a)*i/n
        s.cyl(c,r*1.34,r*.56,*LEAD,R)
        if bolts:
            for j in range(6):
                p=c+(R[:,0]*cos(j*pi/3)+R[:,1]*sin(j*pi/3))*r*1.14
                s.put(3,p,(r*.102,r*.102,r*.77),*BRASS,R)
def gauge(f,u,z,d,r,phase):
    f.C(u,z,d,r*1.14,.34,IRON)
    f.C(u,z,d+.21,r,.17,('A58C5A',16))
    f.ring(u,z,d+.35,r*1.04,r*.138,BRASS,32)
    for i in range(17):
        a=pi*(-.23+1.46*i/16);p=V((u,z))
        f.L((u+.81*r*cos(a),z+.81*r*sin(a),d+.36),(u+.963*r*cos(a),z+.963*r*sin(a),d+.36),r*.06,BLACK)
    f.L((u,z,d+.4),(u+r*.718*cos(phase),z+r*.718*sin(phase),d+.4),r*.078,OX)
    f.C(u,z,d+.436,.118*r,.091,COPPER)
def valve(f,x,z,d,r):
    f.C(x,z,d,r*.42,1.4,LEAD)
    f.C(x,z,d+.7,r*.23,.64,BRASS)
    f.ring(x,z,d+1.1,r,.164*r,OX,28)
    f.ring(x,z,d+1.13,r*.95,.069*r,('9B3526',14),28)
    for i in range(6):
        a=i*pi/3
        f.L((x,z,d+1.057),(x+r*cos(a),z+r*sin(a),d+1.057),.118*r,OX)
    f.C(x,z,d+1.179,r*.234,.17,PATINA)
def foundry(s,m):
    X=935.;Y=-444.;F=Face(s,m,(X,Y+20.,0.),pi)
    box(s,(X,Y,11.46),(72.,40.,23.41),BRICK)
    for k in range(3):
        # Long skylights with venting ridge and steel purlins.
        x=X+(k-1)*24
        gable(s,m,(x,Y,0.),12.,20.41,23.13,6.18)
        box(s,(x,Y,29.42),(3.91,34.76,1.48),DULL)
        box(s,(x,Y,30.29),(4.26,35.56,.47),WET)
        for i in range(19):box(s,(x,Y+1.86*(i-9),29.62),(4.18,.14,1.11),LEAD)
        f=F.sub(X-x,0,.5)
        f.C(0.,25.,.13,1.84,.355,BLACK);f.ring(0,25,.36,1.67,.18,BRASS)
        for j in range(-3,4):f.B(0,25.+.38*j,.29,2*sqrt(max(.021,1.64**2-(.38*j)**2)),.163,.18,LEAD)
    for z,h,d,col in ((1.,2.,.182,BASALT),(8.41,.57,.27,COAL),(17.6,.42,.36,GRIT),(20.92,.69,.36,FREE),(22.46,.32,.44,DARK)):
        F.B(0.,z,d,72.43,h,1.25*d,col)
    for j in range(-6,7):
        u=j*5.82
        F.B(u,11.83,.39,.86,23.,.91,COAL)
        F.B(u,1.28,.511,1.48,2.26,1.16,PIER)
        F.B(u,21.16,.58,1.383,.837,1.39,SMOKE)
        if j<6:
            v=u+2.91
            for z,h in ((4.96,5.68),(13.07,7.47),(19.32,2.21)):
                M=FIRE if j in (-1,1,4) and z<5 else (DULL if (j+int(h))%3 else ('D77B3F',4))
                F.B(v,z,.22,4.6,h,.26,BLACK);F.B(v,z,.374,4.36,h-.18,.13,M)
                for i in range(-2,3):F.B(v+i*.827,z,.49,.095,h,.13,IRON)
                for i in range(1,8):F.B(v,z+(i/8-.5)*h,.507,4.38,.093,.156,IRON)
                if z<18:F.B(v,z-h*.5,.44,4.77,.21,.74,FREE)
    # Long brick return walls with sooty sash rows, kiln vents and rainwater leaders.
    for sg in (-1,1):
        side=Face(s,m,(X+sg*36,Y,0.),sg*pi*.5)
        for j in range(-3,4):
            u=j*5.56
            side.B(u,11.42,.293,.729,22.98,.92,COAL)
            if j<3:
                for v,h in ((5.42,6.41),(14.69,7.38)):
                    side.B(u+2.78,v,.196,4.37,h,.18,IRON)
                    side.B(u+2.78,v,.37,4.15,h-.187,.174,DULL if j%3 else ('A16531',4))
                    for k in range(-2,3):side.B(u+2.78+k*.784,v,.48,.104,h,.116,WET)
                    for k in range(-3,4):side.B(u+2.78,v+h*k/8,.477,4.23,.092,.126,WET)
            if j%2:
                flanged(s,side.P(u,1.,.94),side.P(u,22.82,.94),.19,IRON,7)
        for zz in (1.52,9.8,19.26,22.78):side.B(0,zz,.45,40.22,.41,.76,FREE)
    # Paired chimney stacks on the roof ridge. Height shared with the FX smoke emitters.
    for x,y,h in ((913.,-453.,50.),(960.,-455.,62.)):
        p=(x,y,0)
        m.lathe(p,[(6.,4.48,None),(21.,4.03,COAL),(26.,3.57,TERRA),(27.,3.88,PIER),
               (h-5.,2.69,TERRA),(h-4.8,2.86,FREE),(h-3.9,2.79,COAL),(h-3.37,2.93,BRICK),
               (h-1.88,3.19,COAL),(h-.88,3.41,DARK),(h-.14,3.42,('373538',15)),(h,2.79,LEAD),(h-3.,2.72,DARK)],32)
        for i in range(6):
            z=28+(h-32)*i/6
            cyl(s,(x,y,z),3.71-.14*i,.17,WET)
        for i in range(int((h-29.)/.61)):
            z=27.+i*.61;r=3.87-(z-27.)/(h-27.)
            bar(s,(x-.37,y+r,z),(x+.37,y+r,z),.082,BLACK)
        for sg in (-1,1):bar(s,(x+.37*sg,y+3.89,27.),(x+.37*sg,y+2.87,h-.34),.111,IRON)
    # Cast-iron mounting bed and bright exposed gearing at the mill façade.
    F.C(1,10.5,1.34,8.45,.55,('312A29',15))
    F.C(1,10.5,1.67,8.09,.24,OX)
    F.C(1,10.5,1.89,7.63,.28,BLACK)
    for rr in (2.6,4.82,6.99,7.24):F.ring(1,10.5,2.057,rr,.122,LEAD,48)
    for i in range(24):
        a=i*pi/12
        F.L((1+7.18*cos(a),10.5+7.18*sin(a),2.01),(1+2.36*cos(a),10.5+2.36*sin(a),2.01),.162,IRON)
    F.B(1.,1.03,2.31,19.47,2.2,4.17,COAL)
    F.B(1.,2.16,2.39,20.08,.24,4.36,GRIT)
    F.B(16.53,9.11,3.92,16.64,.41,1.22,WET)
    F.B(16.53,11.94,3.92,16.64,.41,1.22,WET)
    F.C(24.91,10.5,3.92,1.71,1.51,IRON)
    for q in (-1,1):
        F.L((1,10.5,2.213),(1+q*7.78,2.16,2.246),.89,OX)
        for zz in (7.24,14.23):F.B(q*19.,zz,1.22,29.23,.42,.57,LEAD)
    for j,h in enumerate((4.1,6.45,16.81,19.15)):
        r=(.47,.36,.516,.29)[j]
        flanged(s,F.P(-35.,h,1.52),F.P(34.6,h,1.52),r,COPPER if j%2 else IRON,14,j in (0,2))
    for i,u in enumerate((-31.,-24.,-18.,-11.3,11.17,17.82,25.38,31.61)):
        hh=18.9 if i%3 else 16.75
        flanged(s,F.P(u,2.05,2.),F.P(u,hh,2.),.458,COPPER if i%2 else WET,4,True)
        valve(F,u,6.45 if i%2==0 else 13.49,2.55,1.02)
        gauge(F,u,15.37 if i%2 else 9.728,2.52,.73,.87+i*.216)
        flanged(s,F.P(u,hh,2.),F.P(u,hh,1.53),.452,PATINA,1)
    for x in (904.44,922.66,947.21):
        flanged(s,(x,-422.,16.52),(x,-422.,22.35),.214,IRON,3)
        flanged(s,(x,-422.,22.36),(x,-421.,22.36),.215,PATINA,1)
    # Riveted tank jackets and caged maintenance walk.
    for u in (-29.,29.):
        P=F.P(u,0,4.73)
        m.lathe(P,[(0.,1.78,None),(.48,2.17,BLACK),(1.1,2.16,IRON),(12.42,2.17,WET),
                (13.1,2.04,IRON),(13.73,1.35,LEAD),(14.09,.38,IRON),(14.33,.16,BRASS)],20)
        for j in range(5):
            cyl(s,P+Z*(1.36+2.55*j),2.22,.15,BRASS if j==3 else LEAD)
            for k in range(20):ball(s,pt(P,2.23,k*pi/10,1.36+2.55*j),.078,PATINA)
        for q in (-1,1):
            for h in (14.26,15.26):F.B(u,h,5.+q*2.84,6.29,.12,.14,IRON)
            F.B(u,.43,5.+q*2.12,5.28,.79,.63,BASALT)
            for k in range(-3,4):F.B(u+k,14.43,5.+q*2.84,.086,1.62,.094,IRON)
        F.B(u,13.92,5.,6.49,.26,6.01,WET)
def wheel(s,f,a,r,n=18):
    # Deep rim, two layers of turned spoke ends and forged split spokes.
    def p(v,A,d):return f.P(r*v*cos(A),r*v*sin(A),d)
    for i in range(n*3):
        al=a+i*tau/(3*n);be=a+(i+1)*tau/(3*n)
        bar(s,p(.955,al,0),p(.955,be,0),r*.087,IRON,r*.11)
        bar(s,p(.982,al,.428),p(.982,be,.428),r*.036,LEAD,r*.017)
        bar(s,p(.911,al,.42),p(.911,be,.42),r*.041,BRASS,r*.014)
        if i%3!=0:continue
        bar(s,p(.146,al,0),p(.856,al,0),r*.052,OX,r*.068)
        bar(s,p(.149,al,.223),p(.677,al,.223),r*.019,COPPER,r*.027)
        for sg in (-1,1):
            bar(s,p(.73,al,.01),p(.951,al+sg*.069,0.),r*.042,OX,r*.059)
        ball(s,p(.959,al,.498),.117,BRASS)
    for rr,w,d,M in ((.197,.87,.05,WET),(.163,.24,.56,OX),(.135,.18,.79,BRASS),(.089,.31,.91,IRON)):
        f.C(0.,0.,d,rr*r,w,M)
    for i in range(12):ball(s,p(.152,a+i*pi/6,.75),.107,PORT)
def moving(s,t):
    A=(t-57.)*1.338;f=Face(s,None,(934.,-420.95,10.5),pi)
    wheel(s,f,A,8.,16)
    # Piston kinematics, constant rod length. Crosshead moves only along the slider.
    u=3.76*cos(A);v=3.76*sin(A)
    h=u+sqrt(13.2**2-v*v)
    f.C(u,v,.772,.732,1.37,PATINA);f.C(u,v,1.61,.478,.28,BRASS)
    f.L((u,v,1.231),(h,0,1.231),.67,LEAD,.49)
    f.L((u,v,1.484),(h,0,1.484),.24,WET,.11)
    f.C(h,0.,1.26,.94,.671,OX);f.C(h,0.,1.73,.53,.27,BRASS)
    f.B((24.6+h)*.5,0.,1.03,24.6-h,.56,.72,LEAD)
    for j in range(3):lift(s,j,t)
def billboards(t):
    out=[]
    for j,x in enumerate((904.44,922.66,947.21)):
        for k in range(24):
            age=((t*.478+.05*j+k/24)%1)
            pulse=.62+.38*sin(4.26*(t-age*2.092)+2.8*j)
            fade=(1.-age)**1.84
            out.append((x+age**2*6.2+.67*age*sin(k*3.4+t),-421.+age*(2.8-age)+.45*age*cos(k+t),
                    22.37+age*(2.+4.71*age),.419+3.55*age,.76,.74,.69,.269*pulse*fade,1))
    return V(out,dtype='f4')


DOCKX=(735.,805.,878.)
def cargo(s,p,w,b,h,tag=0):
    p=V(p);wood=[('734A34',1),('876247',1),('635246',1),('5D4836',1)][tag%4]
    box(s,p+Z*(.5*h),(w,b,h),wood)
    for j in (-1,1):
        for k in (-1,1):
            box(s,p+V((j*w*.454,k*b*.469,.5*h)),(.16,.147,h+.05),OAK)
            box(s,p+V((j*w*.465,0.,.5*h+k*.435*h)),(.117,b+.069,.132),OAK)
            box(s,p+V((0.,k*b*.481,.5*h+j*.45*h)),(w+.068,.122,.147),OAK)
        bar(s,p+V((-w*.427,j*b*.514,.086)),p+V((w*.427,j*b*.514,h-.086)),.143,OAK)
        box(s,p+V((w*.276*j,0.,h+.017)),(.116,b+.07,.063),WET)
def docks(s,m):
    for j,x in enumerate(DOCKX):
        y=float(quay(x))-6.;o=V((x,y,0.))
        def P(u,v,z):return (x+u,y+v,z)
        accent=(OX,MOSS,('6E3927',14))[j]
        box(s,P(0.,0.,.36),(9.16,8.7,.92),BASALT)
        for u in (-1,1):
            for v in (-1,1):
                box(s,P(u*3.78,v*3.46,.89),(1.49,1.38,1.18),IRON)
                bar(s,P(3.78*u,3.46*v,1.),P(2.18*u,1.85*v,9.2),.61,WET)
                bar(s,P(3.67*u,3.17*v,2.1),P(-2.76*u,2.21*v,6.95),.23,IRON)
                bar(s,P(3.71*u,3.13*v,2.1),P(2.86*u,-2.26*v,6.95),.23,IRON)
                bar(s,P(3.06*u,2.57*v,5.),P(-3.06*u,2.57*v,5.),.24,accent)
        for z,r,h,M in ((9.03,3.78,.73,IRON),(9.59,3.93,.37,BRASS),(9.95,3.66,.47,WET),(10.48,3.97,.56,accent)):
            cyl(s,P(0.,0.,z),r,h,M)
        box(s,P(0.,-.68,10.98),(8.31,9.17,.46),LEAD)
        box(s,P(0.,-3.98,12.01),(6.19,3.33,2.46),IRON)
        box(s,P(1.87,-1.1,12.89),(2.58,3.68,3.6),accent)
        box(s,P(1.87,-1.1,14.81),(2.96,4.06,.27),IRON)
        for k in range(-1,2):
            box(s,P(1.86+k*.73,.757,13.64),(.62,.147,1.48),WARM if j==1 else GLASS)
            box(s,P(3.19,-1.08+k*.96,13.64),(.098,.748,1.48),WARM if j==1 else DULL)
        for sg in (-1,1):
            bar(s,P(sg*2.63,-4.43,11.16),P(sg*.734,-1.83,22.81),.31,WET)
            bar(s,P(sg*2.81,2.75,11.16),P(sg*.734,-1.83,22.81),.32,WET)
            pipe(s,P(sg*.744,-1.83,22.81),P(sg*.47,18.,21.62),.092,BLACK)
            pipe(s,P(sg*.744,-1.83,22.81),P(sg*1.18,8.4,17.75),.062,BLACK)
            def node(i,g):
                a=i/12;return P(sg*(1.44-.81*a),2.11+15.89*a,11.22+9.12*a+g*(1.95-.74*a))
            for i in range(12):
                for g in (0,1):
                    bar(s,node(i,g),node(i+1,g),.21,accent)
                    bar(s,node(i,g),node(i+1,1-g),.105,IRON)
                bar(s,node(i,1),node(i,0),.124,LEAD)
                p=node(i,1);bar(s,p,(2*x-p[0],p[1],p[2]),.165,LEAD)
                if sg>0:
                    ball(s,p,.117,BRASS)
            bar(s,P(sg*.03,-1.77,22.86),P(sg*.84,-1.82,22.88),.29,WET)
            s.cyl(P(sg*.65,18.,21.14),.63,.28,*IRON,ry(pi/2))
            s.cyl(P(sg*.748,18.,21.14),.27,.31,*BRASS,ry(pi/2))
        # Ladder, rails, turning gears.
        for sg in (-1,1):
            pipe(s,P(sg*.437,3.66,.53),P(sg*.437,3.66,12.38),.073,IRON)
            for z in (11.48,12.04):bar(s,P(sg*4.01,-5.,z),P(sg*4.01,3.89,z),.087,BLACK)
            for i in range(8):bar(s,P(sg*4.01,-4.88+i*1.18,11.1),P(sg*4.01,-4.88+i*1.18,12.1),.088,IRON)
        for i in range(26):bar(s,P(-.437,3.66,.81+i*.36),P(.437,3.66,.81+i*.36),.062,IRON)
        # Quayside stores, layered stacks, cleats and worn iron barrel hoops.
        rng=Random(452+j)
        for i in range(-8,9):
            if abs(i)<2:continue
            u=i*3.21;Y=float(quay(x+u))-2.62
            n=rng.randint(1,3);h=rng.uniform(1.49,2.08)
            for k in range(n):cargo(s,(x+u,Y,h*k),2.8,2.53,h,i+k)
            if i%2:
                for q in (-1,1):
                    c=(x+u+q*.74,Y-2.68,0.)
                    m.lathe(c,[(0,.56,None),(.11,.63,OAK),(.19,.65,IRON),(.74,.72,TEAK),(.83,.73,WET),
                           (1.39,.65,TEAK),(1.49,.64,IRON),(1.59,.58,OAK),(1.59,.0,TEAK)],12)
            cyl(s,(x+u,Y+1.82,.37),.33,.75,WET);cyl(s,(x+u,Y+1.82,.81),.45,.127,LEAD)
def lift(s,j,t):
    x=DOCKX[j];y=float(quay(x))+12.
    h=4.8+j*1.23+1.71*sin(t*.51+j*1.1)
    p=V((x+.47*sin(t*.91+j),y+.39*sin(t*.84),h))
    for sg in (-1,1):
        pipe(s,(x+sg*.61,y,21.14),p+V((sg*.21,0,3.87)),.059,BLACK)
        for k in (-1,1):pipe(s,p+Z*3.69,p+V((1.39*sg,k*1.04,1.74)),.056,WET)
    box(s,p+Z*3.91,(.87,.66,.81),IRON);cyl(s,p+Z*4.44,.317,.23,BRASS)
    cargo(s,p,3.31,2.48,1.91,j)



@lru_cache(1)
def build():
    s=Shapes();m=Mesh()
    for fn in (bridges,cathedral,clockhouse,office,foundry,docks):
        b=len(m.tris);fn(s,m)
        if __name__=='__main__':print(fn.__name__,len(m.tris)-b,'tris; cumulative',list(map(len,s.parts)))
    return s,m.pack()
def fixed(s):
    src,_=build()
    for a,b in zip(s.parts,src.parts):a.extend(b)
def mesh():
    return build()[1]
if __name__=='__main__':
    s,tri=build()
    print('STATIC',sum(map(len,s.parts)),len(tri)//3)
    assert np.isfinite(tri).all() and all(np.isfinite(k).all() for k in s.freeze())

