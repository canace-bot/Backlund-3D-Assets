"""Street-side construction in local metres. Exposed landings and parapets are geometry.
Distant blocks lose wrought iron before they lose their roof, depth and individual entrances.
"""
from coal import *
from lots import *
from functools import lru_cache
IRON='303436';SHADOW='1D2429';ZINC='52595B';MOSS='37413D';CREAM='B7A581';BRONZE='80613D';BRICK='704836';SOOT='423933'
WALL={
 'west':('988575','BAA684','9D8872','988176','B9ACA0','81705F','A99982','735648','9D8C73'),
 'east':('704032','884D37','6D4436','77574B','533936','623F3B','75493A','7F4F3B'),
 'port':('604A3B','614239','60433A','6D4534','4B4037','804F39','705243','796055')}
SLATES=('353E42','414447','403E3D','4B514F','413936','45464A','393D43')
PAINT=('42382E','36423B','513530','483931','414037','343C43','57483F','3E3333','433632','554438')
def tint(c,k):
    return tuple(np.clip(np.asarray(rgb(c))*k,0.,1.))
class Skin:
    def __init__(self):
        self.faces=[]
    def face(self,q,col,m,n=None):
        # Convex triangle/quad; compute in local float64, store in float32 once.
        a,b,c=q[:3];u,v=b-a,c-a
        if n is None:
            n=V([u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]])
            n/=max(1e-9,math.sqrt(n.dot(n)))
        shade=(*n,*rgb(col),m)
        for j in range(1,len(q)-1):
            self.faces.extend([(*a,*shade),(*q[j],*shade),(*q[j+1],*shade)])
    def packed(self):return np.array(self.faces,dtype='f4').reshape(-1,10)
class Factory:
    def __init__(self,s,near,m,q,hearth):
        self.s=s;self.n=near;self.m=m;self.q=q;self.hearth=hearth
        self.r=random.Random(q.seed*31+491)
        self.w=q.w;self.d=q.h;self.z=q.top;self.g=q.pad;self.k=q.seed
        R=q.R.copy();R[:,1]*=q.face;self.R=R
        self.O=q.p-.5*q.h*R[:,1];self.f=q.floors;self.floor=(self.z-self.g)/self.f
        self.industrial=q.kind=='port';self.rich=q.family in ('villa','garden','exchange','terrace')
        self.sooty=q.family in ('sharing','workshop','loft','tenement')
        self.rent=q.family in ('rental','clerks')
        self.stone=self.rich or self.rent
        self.leaf=self.r.choice(WALL['west' if self.rich else 'port' if self.industrial else 'east'])
        if self.rent:self.leaf=self.r.choice(('785242','89604A','89644E','905E4A','8C7565'))
        self.tint=self.r.choice(('77614C','9B8067','9E8C73','857463','937C5F','958775')) if not self.rich else self.r.choice(('C0AF96','A99E8A','C7BBA8','988772'))
        self.slate=self.r.choice(SLATES);self.paint=self.r.choice(PAINT)
        self.mat=37 if self.rich else 35
        self.reg=(23 if self.industrial else 21 if self.stone else 22)
        self.nc=max(2,round(self.w/(3.28 if self.stone else 4.2 if self.industrial else 2.67)))
        self.bay=self.w/self.nc
        self.front=(self.r.randrange(self.nc) if self.nc<4 else self.r.choice([0,1,self.nc-1,self.nc//2]))
        x,y=q.p[:2]
        self.coal=119<x<132 and 401<y<416
        self.first=(49<x<202 and 358<y<437)
        self.dense=self.first or (-754<x<-461 and 213<y<274) or (83<x<238 and 227<y<313) or (320<x<440 and 312<y<355)
        self.dense&=self.w>6.2 and self.d>5.8 and not self.industrial
        self.medium=self.dense or (-820<x<935 and -341<y<531)
    def p(self,x,y,z):return self.O+self.R[:,0]*x+self.R[:,1]*y+V((0.,0.,z))
    def block(self,x,y,z,w,d,h,c,m=0,r=None,near=False):
        if min(w,d,h)<=.0001:return
        (self.n if near else self.s).box(self.p(x,y,z),(w,d,h),c,m,self.R if r is None else self.R@r)
    def part(self,x,y,z,w,d,h,c,m=0,r=None):self.block(x,y,z,w,d,h,c,m,r,True)
    def rod(self,a,b,r,c=IRON,m=6,near=True,cheap=False):(self.n if near else self.s).line(self.p(*a),self.p(*b),r,c,m,cheap)
    def tube(self,x,y,z,r,h,c,m=6,R=None,near=False):(self.n if near else self.s).cyl(self.p(x,y,z),r,h,c,m,self.R if R is None else self.R@R)
    def face(self,pts,c,m,invert=False):
        data=[self.p(*p) for p in pts]
        if (self.q.face==-1)^invert:data.reverse()
        self.m.face(data,c,m)
    def roof(self):
        w,d,z=self.w+.216,self.d+.224,self.z
        a=w*.5;D=self.d;h=clamp(self.r.uniform(.183,.391)*d,1.31,7.48)
        style=self.q.roof;c=self.slate
        self.block(0,D*.5,z-.112,w+.14,d+.068,.246,self.tint,37)
        # Both exposed returns and the ridge are built. The gable-end wall follows the masonry below.
        def ridge(y0,y1,height,x0=-1.,x1=1.,cross=False,offset=.51,saw=False):
            x0*=a;x1*=a
            v=(1.-offset)*y0+offset*y1
            def point(x,y,dh):
                if not cross:return (x,y,z+dh)
                return ((y/D-.5)*w,(x/w+.5)*D,z+dh)
            p=[point(x0,y0,0),point(x1,y0,0),point(x1,y1,0),point(x0,y1,0)]
            q=[point(x0,v,height),point(x1,v,height)]
            self.face([p[0],p[1],q[1],q[0]],c,9,cross)
            self.face([p[3],q[0],q[1],p[2]],'474D4D' if saw else c,38 if saw else 9,cross)
            for i,j,k in ((0,3,0),(2,1,1)):
                self.face([p[i],q[k],p[j]],self.leaf,self.mat,cross)
            if self.medium:
                self.rod(q[0],q[1],.085,'545657',9,False,True)
        if style=='parapet':
            h=self.r.uniform(.414,.865)
            self.block(0,D*.5,z+.059,w,d,.131,c,9)
            for x in [-1,1]:
                self.block(x*(a-.126),D*.5,z+h*.5,.24,d,h,self.leaf,35)
                self.block(0,D*.5+x*(d*.5-.11),z+h*.5,w,.24,h,self.leaf,35)
                self.part(0,D*.5+x*(d*.5-.11),z+h+.055,w+.115,.403,.115,self.tint,37)
            self.block(w*.21,d*.56,z+h*.61,w*.31,d*.28,1.58,c,9)
        elif style in ('double','saw'):
            n=2 if style=='double' else max(2,round(d/10.))
            h=clamp(d/n*self.r.uniform(.25,.431),1.43,3.667)
            for j in range(n):ridge(D*j/n,D*(j+1)/n,h,offset=.815 if style=='saw' else self.r.uniform(.43,.571),saw=style=='saw')
        elif style=='shed':
            h=clamp(.18*d,.944,3.633)
            self.face([(-a,-.119,z),(a,-.119,z),(a,D+.119,z+h),(-a,D+.119,z+h)],c,9)
            self.face([(-a,D+.119,z),(-a,D+.119,z+h),(a,D+.119,z+h),(a,D+.119,z)],self.leaf,35)
            for i in [-1,1]:self.face([(i*a,-.119,z),(i*a,D+.119,z),(i*a,D+.119,z+h)],self.leaf,35,i==-1)
        elif style in ('hip','french','lantern'):
            fascia=style!='hip'
            h=clamp(self.r.uniform(.19,.355)*d,1.784,5.336)
            xcut=min(w*.39,h*(.37 if fascia else .91))
            ycut=min(d*.39,h*.406) if fascia else d*.472
            b=[(-a,-.112,z),(a,-.112,z),(a,D+.112,z),(-a,D+.112,z)]
            l=[(-a+xcut,-.112+ycut,z+h),(a-xcut,-.112+ycut,z+h),(a-xcut,D+.112-ycut,z+h),(-a+xcut,D+.112-ycut,z+h)]
            for i in range(4):self.face([b[i-1],b[i],l[i],l[i-1]],c,9)
            self.face(l,c,9)
            if style=='lantern':
                x=w*self.r.uniform(-.22,.22)
                r=min(w,d)*self.r.uniform(.092,.151)
                self.tube(x,D*.5,z+h+.853,r,2.032,self.tint,37)
                self.tube(x,D*.5,z+h+1.951,r*1.14,.246,IRON)
                self.s.sphere(self.p(x,D*.5,z+h+1.949),(r*1.13,r*1.13,r*1.279),self.r.choice(('395451','485656','4B4942')),32,low=True)
                self.tube(x,D*.5,z+h+2.63+r*1.216,.073,1.744,BRONZE,39)
        elif style in ('cross','step','pediment'):
            h=min(h,w*.379)
            ridge(0,D,h,cross=True)
            if style=='step':
                n=int(clamp(w*.481,5,11))
                for i in range(n):
                    pw=w/n;xx=(i+.5)*pw-a
                    y=h*(1.-abs(xx)/a)+.41
                    self.block(xx,-.041,z+.5*y,pw+.009,.304,y,self.leaf,35)
                    self.part(xx,-.041,z+y+.074,pw+.092,.41,.152,self.tint,37)
            elif style=='pediment':
                for i in (-1,1):
                    self.rod((i*a,-.064,z+.116),(.011,-.064,z+h+.113),.161,self.tint,37,False,True)
                self.tube(.0,-.102,z+h*.354,min(.62,.196*h),.217,IRON,6,xrot(pi*.5))
        else:ridge(-.11,D+.11,h,offset=self.r.uniform(.426,.575))
        if style in ('french','dormer') and w>7.3:
            count=2+(w>14.);v=min(2.,self.d*.19)
            for i in range(count):
                x=(i+.5)/count*w-.5*w
                b=1.172+.54*self.r.random()
                self.block(x,v,z+.825,1.54,1.852,b,self.tint,37)
                self.block(x,v-.956,z+.808,1.052,.122,b*.663,SHADOW if self.r.random()<.796 else '826040',12)
                self.block(x,v,z+.916+.5*b,1.854,2.202,.14,c,9,xrot(.108))
                self.part(x,v-1.031,z+.827,.074,.059,b*.732,self.paint,34)
        return h
    def stacks(self,h):
        w,d,z=self.w,self.d,self.z;r=self.r
        if self.industrial and r.random()<.442:
            cx=r.uniform(-.314,.314)*w;cy=d*r.uniform(.276,.68)
            rad=clamp(.071*min(w,d),.825,2.41)
            height=r.uniform(14.,45.)*(1.45 if self.q.family=='foundry' else .94)
            for j in range(4):
                rr=rad*(1.-.091*j)
                self.tube(cx,cy,z+height*(j+.5)/4,rr,height/4+.015,'5F4033',35)
                self.tube(cx,cy,z+height*(j+1)/4-.266,rr+.134,.305,'342F2C',6)
            if r.random()<.628:self.hearth.append((*self.p(cx,cy,z+height+.043),rad*.826))
        else:
            count=1+int(w>10.9 and r.random()<.593)+int(self.rich and w>19.)
            for i in range(count):
                cx=w*r.uniform(.294,.387)*(1 if (i+self.k)%2 else -1)
                cy=r.uniform(.313,.719)*d;hh=h+r.uniform(.42,1.84)
                width=min(w*.26,r.uniform(.841,1.667))
                self.block(cx,cy,z+hh*.5,width,.81,hh,r.choice(('674C41','64564C','76584A','4B3B33')),35)
                self.block(cx,cy,z+hh-.072,width+.227,1.01,.216,'705A49',37)
                pots=2+int(width>1.362)
                for j in range(pots):
                    xx=cx+width*(.8*(j+.5)/pots-.4);rise=r.uniform(.39,.889)
                    self.tube(xx,cy,z+hh+rise*.5,.154,rise,'594033',35.1,near=True)
                    self.tube(xx,cy,z+hh+rise-.041,.192,.114,'47342B',35.1,near=True)
                if r.random()<.149:self.hearth.append((*self.p(cx,cy,z+hh+.704),r.uniform(.18,.534)))
    def build(self):
        w,d,z,g=self.w,self.d,self.z,self.g
        recess=.311 if self.dense else 0.
        self.block(0,d*.5,g*.5,w+.035,d+.028,g,'635D53',37)
        self.block(0,(d+recess)*.5,g+(z-g)*.5,w,d-recess,z-g,self.leaf,self.reg+.01*self.f)
        if self.dense:
            # Opaque layer between glass and the shadowed body avoids a second window behind the sash.
            self.block(0,recess-.026,g+(z-g)*.5,w-.035,.054,z-g,'252B2C',34)
        h=self.roof();self.stacks(h)
        from joinery import facade
        facade(self)

