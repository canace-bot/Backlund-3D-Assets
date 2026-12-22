"""The second bell / private study: a night shift on the southern public wharf.
All dimensions in metres. Anonymous workers, architecture and routines devised for this scene.
No data files; no assets, labels, logos, passwords or network. x tangent to river, y toward water.
"""
from coal import Shapes, np, V, zrot, xrot, yrot, rgb, norm, quay, exp, sin, cos, tau, pi, atan2
import random
from functools import lru_cache

AZ=atan2(-.18+52/270*cos(805/270),1.)
BASE=V([805.,float(quay(805))-19.,0.])
R=zrot(AZ)
def site(x,y,z=0):return tuple(BASE+R@V((x,y,z)))
IRON='252b2a';STEEL='474a47';BLACK='1b1a1d';OAK='794632';OLD='5d4939'
PLANK='9d6a48';SAND='c29768';RAW='cdae78';SAGE='31554c';BRASS='b47d45'
COPPER='a15c37';RUST='6f3928';CREAM='deceb0';SLATE='3b4048'
RUBY='87332d';BLUE='324453';GLOW='ffc580';GLASS='3f5358';COLD='578077'
XAX=yrot(pi/2);YAX=xrot(pi/2)
class Yard:
    def __init__(self,s=None,tri=False):
        self.s=s; self.r=random.Random(341079);self.tri=tri;self.faces=[]
    def b(self,x,y,z,w,d,h,c,m=1,A=None):
        if self.s is not None:self.s.box(site(x,y,z),(w,d,h),c,m,R if A is None else R@A)
    def c(self,x,y,z,r,h,c,m=6,A=None):
        if self.s is not None:self.s.cyl(site(x,y,z),r,h,c,m,R if A is None else R@A)
    def e(self,x,y,z,w,d,h,c,m=11,A=None):
        if self.s is not None:self.s.sphere(site(x,y,z),(w,d,h),c,m,R if A is None else R@A,low=True)
    def l(self,a,b,r,c,m=1,box=False):
        if self.s is not None:self.s.line(site(*a),site(*b),r,c,m,cheap=box)
    def arc(self,p,r,e,c,m=6,A=None,n=16,l=0,h=tau):
        if self.s is not None:self.s.loop(site(*p),r,e,c,m,R if A is None else R@A,n,l,h)
    def face(self,a,b,c,hue,mat=1):
        if not self.tri:return
        p,q,r=(V(site(*v)) for v in [a,b,c])
        m=(*norm(np.cross(q-p,r-p)),*rgb(hue),mat)
        self.faces.extend([(*p,*m),(*q,*m),(*r,*m)])
    def quad(self,a,b,c,d,hue,m=1):
        self.face(a,b,c,hue,m);self.face(c,d,a,hue,m)
    def lathe(self,x,y,z,rows,n=13,m=1,offset=0):
        if not self.tri:return
        def v(i,r):return (x+r[1]*cos(offset+tau*i/n),y+r[1]*sin(offset+tau*i/n),z+r[0])
        for j in range(1,len(rows)):
            a,b=rows[j-1],rows[j]
            for i in range(n):
                self.quad(v(i,a),v(i+1,a),v(i+1,b),v(i,b),b[2],b[3] if len(b)>3 else m)
    def lamp(self,x,y,z,scale=1,hanging=False):
        k=scale
        for d,r,h,c,m in [(-.216,.174,.065,BLACK,6),(-.167,.126,.048,BRASS,2),(0,.107,.283,GLOW,5),(.170,.162,.054,IRON,6),(.222,.11,.059,COPPER,2)]:
            self.c(x,y,z+d*k,r*k,h*k,c,m)
        for i in [-1,1]:
            for j in [-1,1]:
                self.b(x+i*.091*k,y+j*.091*k,z,.018*k,.018*k,.373*k,IRON,6)
        if not hanging:self.c(x,y,z+.286*k,.033*k,.079*k,BRASS,2)
    def fixed(self):
        self.roofs()
        self.windows()
        self.elevations()
        self.scales()
        self.teashop()
        self.yard()
        self.people()
        self.exchange()
        self.touches()
        self.finishes()
    def roofs(self):
        # North-light loading sheds, one attached public office and one dockside co-operative.
        for x,w,d,wall,peak,kind in [(-18.62,18.24,6.7,4.66,6.51,0),(-5.46,7.94,6.64,4.29,6.21,1),(7.26,16.67,6.7,4.69,6.48,2),(38.74,11.38,6.69,4.92,6.86,3)]:
            y=-6.51
            self.b(x,y,.115,w,d,.232,'675f56',0)
            self.b(x,y-d/2+.14,wall*.5,w,.28,wall,'713b2f',8)
            for j in [-1,1]:
                a=x+j*(w/2-.12)
                self.b(a,y,wall*.5,.23,d,wall,'743f35' if kind!=2 else OLD,8 if kind!=2 else 1)
                self.face((a+.13*j,y-d/2,wall-.008),(a+.13*j,y+d/2,wall-.008),(a+.13*j,y,peak-.08),'6a3b32',8)
                for b in [-1,1]:self.l((a+.15*j,y+b*d*.51,wall),(a+.15*j,y,peak),.103,IRON,6,True)
                if kind!=2:self.b(a+.16*j,y,wall*.74,.08,d+.12,.11,'a1836c',3)
                # Lead roof, raised standing seams, eaves and external drain elbows.
                angle=atan2(peak-wall,d*.56)
                self.b(x,y+j*d*.28,(wall+peak)*.5,w+.6,d*.57/cos(angle),.137,'3d474a',9,xrot(-j*angle))
                for u in np.linspace(-w/2,w/2,round(w/.76)+1):
                    self.l((x+u,y+j*d*.56,wall+.109),(x+u,y,peak+.109),.026,STEEL,6,True)
                self.l((x-w/2-.25,y+j*d*.56,wall),(x+w/2+.25,y+j*d*.56,wall),.104,IRON,6)
                self.b(x,y+j*d*.55,wall-.13,w+.63,.119,.183,SAGE if kind!=1 else RUBY,1)
            self.l((x-w/2-.31,y,peak+.07),(x+w/2+.31,y,peak+.07),.135,'4d5054',6)
            self.b(x,y+d*.5+.09,wall-.156,w+.3,.28,.31,OLD)
            for u in np.linspace(-w*.46,w*.46,max(2,round(w/5.3))):
                self.c(x+u,y,peak+.395,.263,.81,IRON)
                self.c(x+u,y,peak+.82,.36,.13,STEEL)
                self.c(x+u,y,peak+.708,.27,.088,BRASS,2)
            # Girders and weather-protected lamp brackets.
            bays=[4,2,4,3][kind]
            for i in range(bays+1):
                a=x-w/2+i*w/bays
                self.b(a,-3.156,wall*.49,.249,.31,wall*.98,IRON,6)
                self.b(a,-3.156,.38,.38,.42,.76,'50483f',0)
                for side in [-1,1]:
                    if i==0 and side<0 or i==bays and side>0:continue
                    self.l((a,-3.18,wall-1.22),(a+.946*side,-3.18,wall-.27),.074,IRON,6,True)
                if i in (0,bays):
                    self.l((a,-2.77,wall),(a,-2.77,wall-.47),.071,IRON,6)
                    self.l((a,-2.77,wall-.47),(a,-2.89,wall-.68),.069,IRON,6)
                    self.l((a,-2.89,wall-.68),(a,-2.89,.18),.071,IRON,6)
                    for j in [.66,2.,3.39]:self.c(a,-2.89,j,.091,.055,BRASS,2)
                if i<bays:
                    bx=a+w/(2*bays)
                    self.l((bx,-3.39,wall-.18),(bx,-3.39,3.37),.024,IRON,6)
                    self.lamp(bx,-3.39,3.15,.96,True)
            if kind in (0,3):
                # Two rolling leaves recessed on a rail, bolts and a band of top lights.
                for i in range(bays):
                    a=x-w/2+(i+.5)*w/bays
                    dw=w/bays-.3
                    opened=i==(1 if kind==0 else 2)
                    self.b(a,-3.44,3.89,dw,.18,1.36,'774234',8)
                    self.window(a,-3.261,3.84,dw-.32,.78,6,1,True)
                    self.b(a,-3.184,3.165,dw+.17,.135,.13,IRON,6)
                    for side in [-1,1]:
                        q=a+side*dw*(.4 if opened else .249)
                        span=dw*(.193 if opened else .49)
                        self.b(q,-3.42,1.67,span,.159,2.89,OLD)
                        for k in range(6):self.b(q+span*((k+.5)/6-.5),-3.322,1.66,span*.158,.047,2.79,self.r.choice([OLD,'73523e','82583c']))
                        for h in [.49,1.87,2.88]:self.b(q,-3.243,h,span+.04,.065,.124,STEEL,6)
                        self.l((q-span*.44,-3.25,.48),(q+span*.44,-3.25,2.87),.052,IRON,6,True)
                        self.c(q-side*span*.34,-3.182,1.42,.043,.21,BRASS,2)
                        for b in [-1,1]:
                            self.c(q+b*span*.34,-3.171,3.086,.085,.06,STEEL,6,YAX)
            if kind==2:
                for u in [-.36,-.11,.14,.37]:
                    self.window(x+u*w,-9.56,2.21,2.93,2.74,4,3,True)
                    for k in [-1,1]:
                        self.l((x+u*w,-6.5,6.11),(x+u*w,-6.5+k*2.78,4.46),.073,IRON,6,True)
                    self.b(x+u*w,-6.5,4.28,.176,6.21,.193,IRON,6)
                for k in range(10):
                    self.b(7.3,-3.41-k*.62,.244,16.54,.585,.054,'826149',1)
                self.b(7.3,-3.04,.16,16.74,.14,.211,IRON,6)
            if kind==1:
                
                self.b(x,-3.19,.487,w-.19,.163,.964,SAGE,1)
                
                self.b(x+2.54,-3.156,1.607,1.299,.254,2.85,SAGE,1)
                self.window(x+2.54,-2.996,2.19,.87,1.037,2,2,False)
                self.c(x+2.921,-2.986,1.458,.062,.096,BRASS,2,YAX)
                self.b(x+2.54,-2.872,.126,1.62,.92,.253,'827566',0)
                self.b(x,-2.956,.835,w-.54,.292,.11,OLD,1)
                self.b(x-1.08,-2.791,1.172,4.68,.793,.124,PLANK)
                self.b(x-1.08,-2.384,1.170,4.64,.045,.078,BRASS,2)
                for i in range(23):self.b(x-3.241+i*.193,-3.063,.601,.026,.06,1.129,'496852')
                # The dock's clock is visual punctuation, not a signboard.
                self.b(x,-2.94,4.586,2.27,.374,2.01,SAGE)
                self.c(x,-2.692,4.698,.947,.244,IRON,6,YAX)
                self.c(x,-2.536,4.698,.826,.099,CREAM,4,YAX)
                self.arc((x,-2.44,4.698),.856,.045,BRASS,2,YAX,32)
                for k in range(12):
                    an=tau*k/12
                    self.l((x+.629*sin(an),-2.445,4.698+.629*cos(an)),(x+.753*sin(an),-2.445,4.698+.753*cos(an)),.022,IRON,6,True)
                for an,r in [(.73,.64),(-1.35,.466)]:
                    self.l((x,-2.356,4.698),(x+r*sin(an),-2.356,4.698+r*cos(an)),.035,BLACK,6,True)
                self.c(x,-2.328,4.698,.075,.086,BRASS,2,YAX)
    def window(self,x,y,z,w,h,n,k,lit):
        self.b(x,y,z,w+.153,.112,h+.169,IRON,6)
        for i in range(n):
            for j in range(k):
                bright=lit and self.r.random()>.17
                self.b(x+w*((i+.5)/n-.5),y+.077,z+h*((j+.5)/k-.5),w/n-.061,.056,h/k-.052,(['986640','ae7948','bc8049','c59058'][i%4]) if bright else GLASS,4 if bright else 17)
        self.b(x,y+.068,z-h/2-.077,w+.275,.231,.12,'968672',3)
    def windows(self):
        # Clerestory strips in the blank walls; no fake lettering.
        for x in [-18.62,38.74]:
            w=18.24 if x<0 else 11.38
            for k in [-1,1]:
                a=x+k*(w/2+.014)
                self.b(a,-6.48,2.79,.19,4.2,2.26,IRON,6)
                for i in range(5):
                    for j in range(3):
                        self.b(a+k*.099,-8.108+i*.814,2.076+j*.707,.055,.751,.65,'bb8152' if i!=3 else GLASS,4 if i!=3 else 17)
    def case(self,x,y,z,w,d,h,j=0):
        c=[PLANK,'805033','7c604b','84503b','715642','926343'][j%6]
        self.b(x,y,z+h*.5,w,d,h,c)
        for k in [-1,1]:
            for side in [-1,1]:
                self.b(x+side*(w*.5-.042),y+k*d*.502,z+h*.5,.084,.071,h+.028,OLD)
                self.b(x+side*(w*.5-.042),y,z+.015+(.5+.464*k)*h,.086,d+.07,.064,'463531')
                self.b(x,y+side*(d*.5+.008),z+h*(.5+.452*k),w+.017,.048,.091,OLD)
            self.l((x-w*.43,y+k*(d*.5+.026),z+.05),(x+w*.43,y+k*(d*.5+.026),z+h-.05),.039,'5b4331',1,True)
        # Paper spine and paired waxed cord loops.
        self.b(x-w*.17,y+d*.5+.064,z+h*.61,w*.245,.013,h*.274,'ccb28c',18)
        self.b(x-w*.197,y+d*.5+.074,z+h*.61,.055,.018,.114,RUBY,10)
        for side in [-1,1]:
            self.b(x+side*w*.39,y,z+h+.04,.021,d+.041,.044,'392621',1)
    def sack(self,x,y,z,shift=0,scale=1.):
        # Folded square-bottomed sacking. Unequal shoulders gather to a tied throat.
        hue=['ba945f','ab8458','a58c6d','b79e76','a58a5e'][shift%5]
        grain='725b41'
        if self.tri:
            rings=[(.002,.223,.249),(.066,.281,.29),(.204,.289,.313),(.326,.277,.298),(.411,.226,.238),(.497,.101,.141),(.543,.069,.054),(.597,.109,.098),(.611,.014,.02)]
            def sec(k,j):
                level,r,d=rings[k];p=tau*j/16.
                a=cos(p);b=sin(p);m=.78 if k<4 else .90
                folds=1.+(.025+.011*k)*sin(p*6+shift+k*.19)+.027*cos(p*4+k*.15)
                dx=np.sign(a)*abs(a)**m*r*folds-.049*level*level*4
                dy=np.sign(b)*abs(b)**m*d*folds+.037*level*level*4*cos(shift)
                return (x+dx*scale,y+dy*scale,z+scale*(level+.008*sin(p*4+shift)*level))
            for k in range(8):
                for j in range(16):self.quad(sec(k,j),sec(k,j+1),sec(k+1,j+1),sec(k+1,j),hue,10)
        self.c(x-.057*scale,y+.041*scale*cos(shift),z+.533*scale,.088*scale,.034*scale,grain,10)
        for j in [-1,1]:
            self.l((x-.047*scale,y+.018,z+.525*scale),(x-.132*scale,y+.147*j*scale,z+.492*scale),.009,grain,10)
            self.l((x-.132*scale,y+.147*j*scale,z+.492*scale),(x-.166*scale,y+.211*j*scale,z+.409*scale),.008,grain,10)
    def cask(self,x,y,z,h=1.05):
        r=.36*h
        self.lathe(x,y,z,[(0,r*.84,OLD),(.085*h,r,'795239'),(.51*h,r*1.12,'865b3e'),(.92*h,r,'70432e'),(h,r*.89,OLD),(h,0,'907052')],13,1)
        for f,edge in [(.095,1.),(.32,1.089),(.693,1.09),(.91,1.014)]:
            self.c(x,y,z+h*f,(edge+.03)*r,.041,STEEL)
        self.c(x+.09,y+.072,z+h+.003,.047,.023,BLACK)
    def elevation_cart(self,x,y,d=1):
        # A two-handled luggage truck tipped back on its axle.
        a=x
        for j in [-1,1]:
            self.l((a+j*.261,y,.224),(a+j*.261,y-.56,1.44),.036,OLD)
            self.l((a+j*.261,y-.51,1.32),(a+j*.261,y-.644,1.58),.046,BLACK,6)
            self.c(a+j*.337,y-.115,.219,.224,.083,BLACK,6,XAX)
            self.c(a+j*.388,y-.115,.219,.157,.024,STEEL,6,XAX)
            self.c(a+j*.408,y-.115,.219,.054,.052,BRASS,2,XAX)
        for k in range(5):self.b(x,y-.071-.086*k,.36+.185*k,.52,.046,.107,PLANK,1,xrot(.424))
        self.b(x,y+.078,.301,.654,.47,.053,IRON,6,xrot(.424))
        if d:self.sack(x,y+.093,.336,3,.95)
    def elevations(self):
        # A recessed storage aisle; leave the middle clear for real passage.
        for i in range(8):
            x=-26.4+i*2.24
            for k in range(1+i%3):
                self.case(x,-6.41,.24+1.04*k,1.86,1.71,.986,i+k)
        for x,y,z,j in [(-16.2,-3.81,.24,5),(-22.36,-2.39,0,2),(-23.61,-2.42,0,4),(-23.10,-2.41,.88,1),(1.3,-6.5,.27,1),(1.4,-6.51,1.03,2),(13.52,-7.14,.29,2),(14.21,-7.22,1.16,5),(14.78,-7.19,.29,3),(38.86,-4.96,.25,1),(41.92,-3.98,.24,0)]:
            self.case(x,y,z,1.176,1.047,.781,j)
        for x,y,z in [(-26.72,-2.17,0),(-27.53,-2.24,0),(-12.72,-2.32,0),(4.27,-3.91,.272),(3.36,-4.12,.272),(3.72,-4.92,.272),(2.96,-5.01,.272),(14.38,-4.3,.272),(13.61,-4.94,.272),(41.32,-2.36,0.),(42.33,-1.95,0.)]:self.cask(x,y,z)
        for i in range(3):
            for j in range(5):self.sack(.91+.527*j,-3.92-.73*i,.268,j+i,.84)
        for i in range(6):self.sack(8.42+.6*i,-6.97,.267,i,1.)
        for a,b in [(-19.71,-2.33),(11.58,-2.38),(12.53,-2.41),(37.4,-2.11)]:
            self.elevation_cart(a,b)
        # Clock-in board. Brass tabs on worn rails and enamel trays.
        self.b(-1.993,-3.05,2.04,.715,.097,1.145,'684535')
        for i in range(5):
            for j in range(4):
                self.b(-2.22+j*.15,-2.975,1.64+i*.192,.085,.062,.112,BRASS if (i+3*j)%3 else BLACK,2)
        for i in range(3):
            self.b(-7.819+i*.048,-2.79,1.26+.065*i,.672,.381,.062,['643b32','3c453c','764a2c'][i],10,zrot(.074*i))
            self.b(-7.82+i*.048,-2.753,1.258+.065*i,.636,.345,.041,CREAM,18,zrot(.074*i))
        self.b(-6.569,-2.645,1.248,.592,.346,.017,CREAM,18,zrot(-.131))
        self.c(-6.009,-2.71,1.287,.071,.116,BLACK)
        self.l((-6.01,-2.71,1.344),(-5.88,-2.78,1.571),.009,PLANK)
        self.lamp(-4.851,-2.697,1.492,.84)
    def scales(self):
        # Equal-arm balance, left pan carries an incoming sack; the other holds nested weights.
        x=7.44;y=-3.65
        self.b(x,y,.438,3.01,1.11,.30,'44342b')
        self.c(x,y,1.327,.12,1.471,SAGE)
        self.c(x,y,.714,.286,.312,BRASS,2)
        self.b(x,y,2.086,2.642,.127,.102,BRASS,2,yrot(.043))
        self.c(x,y+.108,2.077,.123,.164,IRON,6,YAX)
        self.c(x,y+.214,2.077,.045,.061,BRASS,2,YAX)
        self.l((x,y,2.04),(x+.076,y,1.522),.017,BRASS,2)
        for j in [-1,1]:
            a=x+1.22*j;z=.889-.053*j
            self.c(a,y,z,.492,.085,STEEL)
            for k in range(3):
                u=tau*k/3
                self.l((a,y,2.08-j*.053),(a+.461*cos(u),y+.461*sin(u),z),.013,BRASS,2)
            if j<0:self.sack(a,y,z+.052,2,.96)
            else:
                for k in range(4):
                    u=tau*k/4
                    self.c(a+.208*cos(u),y+.208*sin(u),z+.144,.119,.197,IRON)
                    self.c(a+.208*cos(u),y+.208*sin(u),z+.247,.062,.061,BRASS,2)
        self.b(10.46,-3.772,.736,1.44,.661,.142,OLD)
        for j in [-1,1]:
            for i in [-1,1]:self.b(10.46+.6*j,-3.77+.24*i,.437,.075,.077,.419,SAGE)
        for j in range(4):self.c(9.96+j*.286,-3.771,.913,.11,.204,IRON)
        for i in range(7):
            self.sack(3.41+(i%4)*.641,-6.359-(i//4)*.777,.27,i,.98)
    def seat(self,x,y,h=.53):
        self.c(x,y,h-.036,.216,.078,PLANK,1)
        for j in range(3):
            a=tau*j/3
            self.l((x+.147*cos(a),y+.147*sin(a),h-.052),(x+.211*cos(a),y+.211*sin(a),0),.023,OLD)
        self.arc((x,y,.136),.18,.015,IRON,n=9)
    def mug(self,x,y,z,j):
        self.c(x,y,z+.075,.076,.147,CREAM if j%3 else SAGE,14)
        self.c(x,y,z+.153,.074,.016,'25221e',14)
        self.arc((x+.071,y,z+.082),.05,.01,BRASS if j%3 else CREAM,2,YAX,9)
    def teashop(self):
        x=24.33;y=-5.72
        # A low worker-run booth: folded rainfly, narrow kettle flue, griddle and bread trays.
        self.b(x,y-1.17,1.398,6.34,.219,2.82,SAGE)
        self.window(x-1.04,y-1.046,1.78,2.93,1.52,5,2,True)
        self.b(x,y-.51,.092,6.6,2.99,.184,'6f543d')
        for sign in [-1,1]:
            a=x+3.09*sign
            self.b(a,y-.436,.719,.173,1.59,1.38,SAGE)
            for k in range(5):self.b(a,y-1.19+k*.392,1.984,.078,.333,1.281,'875638')
            self.b(a,y-.41,2.321,.165,2.41,.087,OLD)
            for side in [-1,1]:
                self.b(a,y-.141+side*1.14,1.522,.147,.154,3.034,SAGE)
            self.l((a,y+.927,2.111),(a,y+2.34,2.365),.045,IRON,6)
            self.l((a,y-.092,2.988),(a,y+2.57,2.344),.047,BRASS,2)
        # Striped canopy, individually scalloped drops, no advertising.
        self.b(x,y-.881,3.039,6.809,2.303,.136,SLATE,9)
        for i in range(17):
            a=x+(i-8)*.401;co='963b34' if i%2==0 else 'ddc19a'
            self.b(a,y+1.15,2.729,.406,3.086,.044,co,10,xrot(-.243))
            self.b(a,y+2.639,2.273,.404,.055,.204,co,10)
            self.e(a,y+2.642,2.166,.204,.031,.106,co,10)
        self.b(x,y+1.04,.548,6.199,.58,1.105,SAGE)
        for i in range(27):self.b(x+(i-13)*.224,y+1.347,.572,.193,.052,.973,['274740','3a564c','36564b'][i%3])
        self.b(x,y+1.044,1.175,6.538,.893,.16,PLANK)
        self.b(x,y+1.511,1.195,6.449,.049,.082,BRASS,2)
        for j in [-1,1]:
            self.lamp(x+2.677*j,y+1.369,2.159,.86,True)
            self.l((x+2.677*j,y+1.369,2.37),(x+2.677*j,y+1.369,2.679),.013,IRON,6)
        # Coal stove and copper urn.
        a=x+1.957;b=y+1.057
        self.c(a,b,1.333,.297,.181,BLACK)
        self.lathe(a,b,1.411,[(0,.189,COPPER),(.052,.266,BRASS,2),(.382,.263,COPPER,2),(.513,.216,'c28a53',2),(.551,.272,BRASS,2),(.611,.12,COPPER,2),(.612,0,COPPER,2)],22)
        self.c(a,b,2.049,.048,.061,BLACK)
        for k in [-1,1]:self.arc((a+.257*k,b,1.751),.099,.015,BRASS,2,YAX,11)
        self.l((a,b+.19,1.587),(a,b+.398,1.598),.023,BRASS,2)
        self.l((a,b+.398,1.598),(a,b+.398,1.547),.023,BRASS,2)
        for i in range(3):
            self.mug(x+.251+i*.303,y+1.397,1.258,i)
        self.b(x-1.526,y+1.086,1.292,1.374,.664,.06,OLD)
        for i in range(5):
            for j in range(2):
                self.e(x-2.021+.245*i,y+.96+j*.243,1.404,.113,.131,.077,['ae7744','d1904b','b97639'][i%3],10,zrot(.16*i))
        a=x+2.126
        self.c(a,y-.18,.771,.378,1.2,IRON)
        self.b(a,y+.179,.713,.364,.072,.229,'eb824e',7)
        self.c(a,y-.311,2.5,.103,2.86,STEEL)
        for z in [1.48,2.23,3.09,3.77]:self.c(a,y-.311,z,.118,.067,COPPER,2)
        self.c(a,y-.311,3.964,.158,.098,IRON)
        for i in [-1.59,-.75,.09,.96,1.82]:self.seat(x+i,y+2.135,.71)
        self.c(19.77,-4.32,.847,.755,.108,PLANK,1)
        self.c(19.77,-4.32,.441,.108,.881,IRON)
        self.c(19.77,-4.32,.081,.41,.159,STEEL)
        for j in range(3):self.mug(19.52+.24*j,-4.21,.912,j)
        for x0,y0 in [(18.94,-4.01),(20.57,-4.97),(19.31,-5.13)]:self.seat(x0,y0)
        for a in [29.041,29.931]:self.cask(a,-4.441,0)
    def yard(self):
        # Short spur. The 2.2 m clear public lane is along local y=−0.45, outside both rails.
        for y in [1.49,2.63]:
            self.b(7.43,y,.029,75.8,.111,.054,STEEL,6)
            self.b(7.43,y+.066,.022,75.8,.023,.039,IRON,6)
        for i in range(63):
            self.b(-29.82+i*1.192,2.068,.012,.203,1.681,.025,OLD)
        for x,j in [(-14.1,0),(7.71,1),(33.24,2)]:
            y=2.063
            self.b(x,y,.487,2.94,1.749,.183,IRON,6)
            for k in range(10):self.b(x-1.302+k*.29,y,.625,.275,1.833,.092,PLANK)
            for side in [-1,1]:
                a=x+.961*side
                self.l((a,y-.713,.288),(a,y+.713,.288),.071,STEEL,6)
                for v in [-1,1]:
                    self.c(a,y+.57*v,.279,.231,.117,STEEL,6,YAX)
                    self.c(a,y+.652*v,.279,.161,.063,IRON,6,YAX)
                    self.c(a,y+.714*v,.279,.064,.064,BRASS,2,YAX)
                    self.b(x+side*1.364,y+.741*v,.954,.087,.084,.828,OLD)
                self.b(x+side*1.364,y,1.347,.061,1.55,.069,IRON,6)
            if j==0:
                self.case(x+.459,y,.671,1.132,1.286,.841,3)
                for i in range(2):self.sack(x-.614,y-.332+.648*i,.674,i,.76)
            if j==1:
                self.sack(x+.838,y-.241,.67,5,.91)
                self.sack(x+.77,y+.37,.67,3,.82)
                if self.s is not None:
                    try:
                        from linen import bale
                        bale(self.s,site(x-.517,y-.275,.674),size=1.,angle=AZ+.049)
                        bale(self.s,site(x-.683,y+.359,.674),size=.877,angle=AZ-.087)
                    except ImportError:pass
            if j==2:
                for i in [-1,0,1]:
                    self.cask(x+i*.779,y,.677,.935)
        for a in [-27.416,-17.21,-8.08,3.69,15.901,23.78,32.324,42.74]:
            y=4.039
            self.c(a,y,.409,.142,.817,IRON)
            self.c(a,y,1.994,.061,3.493,IRON)
            for z in [.124,.803,2.898,3.301]:self.c(a,y,z,.092,.074,COPPER,2)
            self.b(a,y-.463,3.666,.09,1.014,.107,IRON,6)
            self.l((a,y,3.129),(a,y-.779,3.666),.037,IRON,6)
            self.lamp(a,y-.865,3.29,1.297,True)
        # Tarred line laid over wooden chocks; a short attached storage rack.
        for x in [-22.55,-10.85,17.52,38.11]:
            for k in range(4):
                self.arc((x,5.227,.085+.097*k),.537-.086*(k%2),.061,'a9885f',10,None,15)
            self.l((x+.41,5.341,.066),(x+1.401,5.717,.068),.043,SAND,10)
            self.l((x+1.401,5.717,.068),(x+2.41,5.522,.061),.043,SAND,10)
        for a in [(-19.86,5.108),(22.,5.517),(23.64,5.181),(34.16,5.476),(-7.293,5.686)]:
            self.cask(a[0],a[1],0)
        for a in [-25.34,13.39,29.93,42.74]:
            for i in range(5):
                for j in range(2):self.sack(a+(i-2)*.542,5.712+j*.673,0,i+j,.837)
            for i in range(4):self.sack(a+(i-1.5)*.542,5.722,.473,i,.823)
        for x in [6.671,36.56]:
            y=5.119
            for i in [-1,1]:
                self.b(x+1.641*i,y,1.151,.147,.17,2.302,OLD)
                self.b(x+1.641*i,y,.121,.29,.978,.242,IRON,6)
            self.b(x,y,2.172,3.613,.123,.144,OLD)
            for j in range(6):
                a=x-1.243+j*.481
                self.l((a,y,2.211),(a,y-.126,1.826),.034,STEEL,6)
                self.arc((a-.091,y-.127,1.814),.087,.024,BRASS,2,YAX,8,pi,tau)
                if j%3:
                    h=.771+.163*sin(j*1.447);rope=[SAND,'674735','af8861','80573e'][j%4]
                    self.arc((a-.08,y-.143,1.557),.163,.032,rope,10,YAX,14,0,pi)
                    self.l((a-.251,y-.14,1.565),(a-.244,y-.139,h),.031,rope,10)
                    self.l((a+.094,y-.143,1.565),(a+.094,y-.118,h),.031,rope,10)
                    self.arc((a-.082,y-.144,h),.17,.031,rope,10,YAX,9,pi,tau)
        for u in [-11.1,18.74,30.91]:
            # Cross-lane stormwater channels, slotted iron covers and broad low footboards.
            for j in [-1,1]:
                a=u+j*.343
                self.b(a,-.33,.017,.078,3.619,.028,STEEL,6)
            self.b(u,-.33,.011,.64,3.61,.022,BLACK,6)
            for k in range(24):self.b(u,-2.005+k*.144,.032,.624,.066,.018,STEEL,6)
    def porter(self,x,y,ang,pattern,i,z=0.,height=1.,targets=None,apron=False):
        # Pose built about the soles; heading = local +Y. Each worker has one task and a contact point.
        A=zrot(ang); C=V([x,y,z]); h=height
        face=['ae795a','996a4c','b67f61','97684c','b6845d','91694c'][i%6]
        cloth=['425269','61483e','5a6759','473d39','365557','785039','664446','525555'][i%8]
        pants=['34343b','3f3631','29353b','4b3a32'][i%4]
        hat=['302a24','313940','49382d','373430'][i%4]
        scarf=['934633','a9936c','6f814a','92524f','456474'][i%5]
        sitting=pattern=='sit'
        bend={'lean':.191,'lift':.26,'push':.24,'log':.21,'sit':.096,'hang':.046,'read':.15,'pour':.14}.get(pattern,0.)
        def p(u,v,w):return tuple(C+A@V((u*h,v*h,w*h)))
        def oval(u,v,w,a,b,d,c,q=None,m=11):self.e(*p(u,v,w),a*h,b*h,d*h,c,m,A if q is None else A@q)
        def box(u,v,w,a,b,d,c,q=None,m=11):self.b(*p(u,v,w),a*h,b*h,d*h,c,m,A if q is None else A@q)
        def line(a,b,r,c,m=11):self.l(p(*a),p(*b),r*h,c,m)
        hip=.605 if sitting else (.799 if pattern=='lift' else .891)
        shoulder=hip+.484-bend*.26;eyeh=shoulder+.227
        if self.tri:
            rings=[(-.064,.197,.147,0),(.123,.178,.134,.172),(.219,.17,.114,.371),(.349,.203,.139,.648),(.431,.213,.121,.883),(.495,.076,.077,1)]
            def seam(r,j):
                a,b,d,f=r;phi=tau*j/12
                return p(b*cos(phi),f*bend+d*sin(phi),hip-.029+a-bend*.24*f)
            for q in range(1,len(rings)):
                for j in range(12):
                    a,b=rings[q-1],rings[q]
                    self.quad(seam(a,j),seam(a,j+1),seam(b,j+1),seam(b,j),cloth,11)
        oval(0,0,hip-.028,.159,.106,.081,pants)
        for side in [-1,1]:
            foot=side*(.163 if pattern in ('push','step','carry') else .08)
            knee=(side*.131,.374 if sitting else .069+foot*.61,.504 if sitting else .472)
            ankle=(side*.145,.341 if sitting else foot,.117)
            line((side*.084,.0,hip),knee,.098,pants)
            line(knee,ankle,.082,pants)
            oval(*knee,.095,.094,.102,pants)
            oval(ankle[0],ankle[1]+.058,.073,.087,.162,.071,BLACK)
            line(ankle,(ankle[0],ankle[1],.226),.089,'392922')
        # Shirt, wool collar, apron and individual lapels.
        line((0,bend*.93,shoulder-.024),(0,bend+.036,eyeh-.081),.073,face)
        oval(0,bend,shoulder+.024,.123,.116,.049,scarf)
        for side in [-1,1]:
            line((side*.122,bend+.087,shoulder-.023),(side*.036,bend*.661+.134,shoulder-.184),.021,scarf)
        if apron:
            box(0,bend*.45+.137,hip+.055,.299,.029,.583,'b8a181',xrot(-bend*.94),10)
            box(0,bend*.61+.168,hip+.137,.313,.027,.037,OLD,xrot(-bend*.94),10)
        if not apron:
            for j in range(3):oval(.019,.123+(j+1)*bend*.21,hip+.079+.087*j,.011,.016,.011,BRASS,None,2)
        oval(0,bend+.023,eyeh,.106,.101,.138,face,xrot(-bend*.853))
        oval(0,bend-.014,eyeh+.045,.107,.101,.106,'54392c' if i%2 else '392b29')
        if i%3==0:oval(0,bend+.094,eyeh-.050,.062,.026,.026,'432f24')
        oval(0,bend+.116,eyeh-.012,.023,.022,.027,face)
        for side in [-1,1]:
            oval(side*.099,bend+.016,eyeh-.013,.019,.021,.039,face)
            oval(side*.041,bend+.11,eyeh+.021,.011,.009,.007,'322926')
            line((side*.022,bend+.115,eyeh+.034),(side*.063,bend+.095,eyeh+.034),.005,'503627')
        if i%4==0:
            oval(.007,bend-.087,eyeh+.051,.081,.064,.082,'473026')
            oval(0,bend,eyeh+.091,.119,.129,.062,scarf)
        else:
            oval(.009,bend+.023,eyeh+.106,.126,.137,.067,hat,xrot(-.053))
            oval(0,bend+.091,eyeh+.078,.133,.123,.016,hat,xrot(-.19))
        for n,side in enumerate([-1,1]):
            q=(side*.202,bend*.9,shoulder-.045)
            elbow=(side*.237,bend+.065,shoulder-.307)
            if pattern in ('hold','read','lift','push','log','pour','lean','hang'):
                elbow=(side*.251,bend+.122,shoulder-.232)
            elif pattern=='carry':elbow=(side*.267,.266,shoulder-.208)
            elif pattern=='sit':elbow=(side*.203,.185,shoulder-.208)
            goal=p(side*.231,bend+.121,hip+.003)
            if targets is not None and targets[n] is not None:
                goal=targets[n]
                tip=A.T@(V(goal)-C)/h
                if tip[2]>(shoulder+.06):elbow=(side*.284,bend+.202,shoulder+.066)
                elif np.linalg.norm(tip-V(elbow))>.36:elbow=tuple(V(q)*.5+tip*.5+V([.069*side,-.022,-.039]))
            if targets is None:
                if pattern=='carry':goal=p(side*.265,.251,hip+.182)
                if pattern=='step':goal=p(side*.216,-side*.132,hip+.015)
                if pattern=='sit':goal=p(side*.139,.341,hip+.095)
                if pattern=='hold':goal=p(side*.121,.301,hip+.287)
            line(q,elbow,.081,cloth)
            oval(*elbow,.076,.073,.079,cloth)
            self.l(p(*elbow),goal,.066*h,cloth,11)
            a=V(p(*elbow));b=V(goal)
            self.l(a*.239+b*.761,a*.099+b*.901,.068*h,'87725d' if i%2 else pants,10)
            self.e(*goal,.047*h,.056*h,.049*h,face,11,A)
            oval(*q,.085,.083,.088,cloth)
        if pattern in ('push','read','log','lean','carry','lift'):
            line((-.193,.056+ bend*.67,hip+.312),(.093,.117,hip+.088),.019,'926c41',10)
        if pattern=='hold':self.mug(*p(0,.314,hip+.236),i)
        if pattern=='carry':
            box(0,.309,hip+.226,.471,.349,.273,PLANK,None,1)
            for side in [-1,1]:box(side*.181,.316,hip+.225,.051,.358,.293,OLD,None,1)
    def people(self):
        self.porter(-24.71,-2.04,-1.24,'step',5)
        self.porter(-15.973,2.064,-pi/2,'push',3,targets=[(-15.465,2.301,1.347),(-15.465,1.806,1.347)])
        self.porter(-11.739,1.22,1.246,'carry',6,height=.941)
        self.porter(-6.51,-2.024,pi,'log',4,targets=[(-6.403,-2.608,1.26),(-6.718,-2.561,1.26)])
        self.l((-6.421,-2.604,1.264),(-6.376,-2.613,1.398),.009,BLACK,6)
        self.porter(-7.859,-1.722,2.692,'read',2,targets=[(-7.379,-1.873,1.279),(-7.689,-2.007,1.281)])
        self.b(-7.521,-1.932,1.278,.324,.222,.016,CREAM,18,zrot(.41))
        self.porter(-2.155,-2.441,3.012,'hang',0,targets=[(-1.959,-2.914,1.879),None])
        self.porter(5.01,-2.341,-2.3,'step',8,height=1.036)
        self.porter(6.29,-2.718,pi,'lean',1,targets=[(6.468,-3.321,1.264),(6.151,-3.264,1.242)],apron=True)
        self.porter(10.43,-3.12,pi,'lift',7,targets=[(10.682,-3.693,1.012),(10.332,-3.678,1.013)])
        self.porter(6.64,4.56,-.077,'hang',5,targets=[(6.313,4.941,1.837),None])
        self.porter(9.591,2.016,pi/2,'push',8,height=.984,targets=[(9.081,1.845,1.372),(9.081,2.239,1.367)])
        self.porter(14.78,-4.27,1.25,'hold',2,z=.273)
        self.porter(17.01,4.08,-.26,'carry',3,height=.948)
        self.porter(18.942,-4.01,-1.71,'sit',2,height=.99)
        self.porter(19.31,-5.13,-.71,'sit',7,height=.973)
        self.porter(21.67,-3.54,-2.52,'hold',1)
        self.porter(24.84,-5.302,-.543,'pour',4,z=.186,targets=[(24.602,-4.642,1.424),(25.06,-4.679,1.429)],apron=True)
        self.porter(23.568,-3.284,-2.994,'read',8,height=.967,targets=[(23.512,-3.792,1.333),(23.273,-3.791,1.341)])
        self.porter(26.14,-3.124,2.93,'hold',3)
        self.porter(30.317,-3.72,1.217,'step',5)
        self.porter(33.81,3.543,2.932,'lean',6,targets=[(34.005,2.92,1.39),(33.721,2.92,1.344)])
        self.porter(38.31,-2.357,-2.23,'step',4)
        self.porter(42.639,3.449,1.66,'carry',1)
    def exchange(self):
        # A true open bay. Shelves, binders, ticket slats, a return tray and two ink wells.
        x=-6.591
        self.b(x,-3.34,.561,4.74,.199,1.09,'593b2f',8)
        self.b(x,-3.335,3.29,4.732,.187,1.396,'67342c',8)
        for ax,w in [(-9.044,.632),(-1.956,4.544)]:self.b(ax,-3.345,2.058,w,.18,3.798,'69392c',8)
        self.b(x,-6.65,1.724,4.95,.19,3.25,'3f352c')
        self.b(x,-4.62,.214,4.71,2.72,.142,PLANK)
        for h in [1.003,1.41,1.84,2.24,2.68]:
            self.b(x,-6.311,h,4.51,.399,.079,OLD)
            for i in range(17):
                if (i+round(h*10))%7==0:continue
                c=['655143','375348','744b37','926740','394552','843f2f'][i%6];a=x-1.94+i*.237
                self.b(a,-6.233,h+.187,.17,.281,.287,c,10)
                self.b(a,-6.072,h+.242,.131,.019,.059,RAW,18)
        for j in [-1,1]:
            a=x+2.034*j
            self.b(a,-3.061,2.009,.11,.224,1.86,SAGE)
            self.b(a,-3.012,1.944,.083,.194,1.721,BRASS,2)
            self.b(a,-3.11,1.974,.129,.112,1.666,OLD)
            self.lamp(a-j*.113,-4.533,2.024,.86,True)
            self.l((a-j*.113,-4.533,2.227),(a-j*.113,-4.533,3.59),.016,IRON,6)
        self.window(x,-3.171,2.771,4.129,.573,6,1,True)
        self.b(x,-3.08,2.397,4.21,.195,.102,SAGE)
        for j in [-1,1]:
            self.b(x+j*1.244,-3.089,1.765,.072,.127,1.304,SAGE)
            for k in range(5):self.b(x+j*(1.351+.134*k),-3.085,1.79,.016,.057,1.175,BRASS,2)
        self.b(x,-3.375,1.17,4.179,.509,.114,PLANK)
        self.b(x,-4.96,.589,1.205,.927,.613,'44352b')
        self.b(x,-3.423,1.231,.642,.493,.024,CREAM,18)
        for j in range(5):self.b(x+.79+j*.057,-3.355,1.276,.045,.131,.1,OLD if j%2 else RAW)
        self.b(x+.93,-3.355,1.35,.37,.14,.026,OLD)
        self.b(x+.93,-3.355,1.392,.26,.102,.064,CREAM,18)
        self.porter(-6.715,-3.757,-.09,'read',2,z=.275,height=.989,targets=[(-6.959,-3.254,1.314),(-6.534,-3.102,1.376)])
        self.b(-6.543,-3.004,1.366,.198,.18,.013,'e0c595',18,zrot(.13)@xrot(.125))
        # Column faces with inset jade enamel and brass trim.
        for a in [-8.957,-4.25,-2.254]:
            self.b(a,-3.096,2.229,.29,.253,2.372,SAGE)
            self.b(a,-2.951,2.119,.139,.037,1.841,'203e32')
            for z in [1.221,3.064]:self.b(a,-2.965,z,.247,.089,.077,BRASS,2)
    def touches(self):
        # Repairs, scarred lower planks, lamp chains, line drying, woven goods baskets.
        for a in [-26.57,-21.66,-16.63,-11.54,34.81,38.81,42.18]:
            for k in range(12):
                x=a+self.r.uniform(-.809,.808)
                z=self.r.uniform(.39,2.77)
                self.b(x,-3.292,z,.021,.023,self.r.uniform(.129,.45),self.r.choice(['664632','85614c','634431']),1,yrot(self.r.uniform(-.018,.016)))
            for j in [-1,1]:
                for z in [.492,1.882,2.894]:self.c(a+.624*j,-3.164,z,.028,.022,BRASS,2,YAX)
        for i in range(7):
            x=1.21+i*2.145
            self.l((x,-3.397,4.117),(x,-9.416,4.117),.049,OLD,1,True)
            self.l((x,-6.422,5.748),(x,-6.422,4.056),.05,IRON,6)
            self.l((x,-6.466,5.441),(x,-4.403,4.12),.043,STEEL,6)
            self.l((x,-6.466,5.441),(x,-8.465,4.12),.043,STEEL,6)
        for i in [-1,1]:
            x=19.77+i*1.061
            self.l((x,-4.57,.04),(x,-4.57,2.881),.035,IRON,6)
            self.c(x,-4.57,.147,.093,.287,STEEL,6)
        self.b(19.77,-4.57,2.836,2.37,.074,.113,OLD)
        for j in range(8):
            x=18.643+j*.321
            self.b(x,-4.75,2.734,.323,2.081,.066,'c8b395' if j%2 else SAGE,10,xrot(-.096))
            self.b(x,-3.704,2.576,.323,.047,.144,'c8b395' if j%2 else SAGE,10)
        self.l((19.77,-4.29,2.651),(19.77,-4.29,2.319),.014,IRON,6)
        self.lamp(19.77,-4.29,2.107,.72,True)
        for i in range(5):
            self.l((21.256+i*1.534,-5.56,2.926),(21.256+i*1.534,-3.092,2.286),.021,OLD)
        for a,y,z in [(-20.812,4.911,0.),(1.231,5.109,0.),(18.332,-5.865,0.),(27.961,-3.809,0.),(28.413,-4.32,0.),(10.058,-4.806,.27)]:
            self.c(a,y,z+.229,.307,.441,'886241',1)
            for j in range(5):self.arc((a,y,z+.055+.082*j),.321,.021,SAND,10,None,12)
            for j in range(12):
                q=tau*j/12;dx=.331*cos(q);dy=.331*sin(q)
                self.l((a+dx,y+dy,z+.039),(a+dx,y+dy,z+.475),.016,OLD)
            self.arc((a,y,z+.45),.31,.027,SAND,10,YAX,13,0,pi)
            for j in range(16):
                u=tau*j/8; r=.223 if j<8 else .127
                self.e(a+r*cos(u),y+r*sin(u),z+.465+(j//8)*.063,.071,.072,.069,['a65934','91592e','985037','d89441'][j%4],10)
        # Wear on handrails, a little tarped timber stack, rope over end posts.
        for x,y in [(17.076,-5.931),(-3.297,4.277),(36.063,-4.11)]:
            for j in range(4):
                for k in range(4-j):
                    a=x+(k-1.5+j*.5)*.237
                    self.l((a,y-.569,.139+.198*j),(a,y+.813,.139+.199*j),.113,'6c452d')
                    self.c(a,y+.822,.14+.2*j,.101,.024,RAW,1,YAX)
        for x in [-13.11,4.27,12.77,24.28,33.35,40.78]:
            self.b(x,7.277,.171,2.51,1.261,.303,OLD)
            for j in range(7):self.b(x-1.079+j*.359,7.27,.356,.335,1.299,.085,PLANK)
            for j in range(3):self.sack(x-.611+.623*j,7.21,.4,j+6,.93)
    def finishes(self):
        # Thickened iron corners, wheel stops, truss-slung lamps and fittings used in transit.
        for x in [-14.1,7.71,33.24]:
            for dx in [-1,1]:
                for dy in [-1,1]:
                    a=x+dx*1.365;b=2.063+dy*.745
                    self.b(a,b,.754,.112,.117,.227,STEEL,6)
                    self.b(a,b,1.347,.111,.119,.094,OLD,1)
                    for z in [.699,.792,1.353]:
                        self.c(a,b+.058*dy,z,.022,.019,BRASS,2,YAX)
                    self.b(a+dx*.063,b-.107*dy,.627,.064,.258,.119,IRON,6)
                    self.b(a-.131*dx,b+.115*dy,.627,.37,.164,.111,STEEL,6)
                    self.c(a-.256*dx,b+.119*dy,.691,.026,.016,BLACK,6)
                self.b(x+dx*1.353,2.063,1.349,.074,.861,.083,'81523b',1)
                self.b(x+dx*1.407,2.063,.509,.19,1.14,.113,OLD,1)
                for y in [1.579,2.515]:self.c(x+dx*1.532,y,.508,.086,.079,BLACK,6,XAX)
            for j in range(9):
                a=x-1.29+.291*j
                for k in [-1,1]:
                    b=2.061+.813*k
                    self.c(a,b,.677,.012,.009,'433733',6)
                    if j%3:self.b(a+.071,b-.119*k,.674,.012,.201,.004,'79482e',1)
        # Replace visually empty end wall with a rainpipe and braced, shaded planks.
        for x in [-28.29,-9.07,-1.41,15.72,32.94,44.57]:
            for z in [.438,1.27,4.08]:
                self.b(x,-6.611,z,.186,6.451,.128,'655143',1)
            for k in range(6):
                self.b(x,-8.94+k*.938,.875,.151,.068,.832,'463a32',1)
            self.c(x,-4.118,2.349,.089,4.638,STEEL,6)
            for z in [.391,2.21,4.11]:self.c(x,-4.118,z,.122,.051,BRASS,2)
            self.l((x,-4.118,.279),(x,-3.81,.101),.089,IRON,6)
        for x in [-28.11,-9.72,-.84,15.24,33.48,43.91]:
            self.l((x,-3.112,1.993),(x,-3.111,2.891),.021,BRASS,2)
        # Fire bucket shelf and work gloves beside the gate.
        self.b(-10.671,-2.898,1.432,1.941,.571,.106,OLD,1)
        for j in [-1,1]:
            x=-10.669+j*.563
            self.l((x,-3.118,.874),(x,-2.684,1.409),.036,STEEL,6,True)
            self.c(x,-2.89,1.645,.161,.329,RUST,6)
            self.c(x,-2.89,1.829,.169,.041,IRON,6)
            self.arc((x,-2.893,1.841),.161,.016,BRASS,2,YAX,12,0,pi)
        self.b(-10.621,-2.846,1.512,.278,.193,.056,'bc9b7c',10,zrot(.24))
        # Hauliers' hooks and uneven coils: varying copper and tarred hemp against dark timber.
        for a in [-23.43,-13.86,12.56,28.23]:
            y=4.636
            for d in [-1,1]:
                self.b(a+d*.66,y,.271,.182,.622,.54,OLD)
                self.b(a+d*.66,y,.521,.224,.669,.106,STEEL,6)
            for k in range(4):
                self.l((a-.831,y+.044*k,.581+k*.087),(a+.842,y+.037*k,.582+k*.087),.047,'72533e',1)
        for j in range(8):
            x=18.643+j*.321
            self.b(x,-3.704,2.564,.311,.068,.021,OLD,1)
        self.b(19.77,-3.67,2.618,2.669,.051,.054,SAGE)
        # Oblique rain-scored paint on the stall and individual wooden counter rails.
        for x in [21.23,27.43]:
            for k in range(6):
                self.b(x,-6.68+k*.409,.758,.267,.036,1.18,COLD)
            self.b(x,-5.936,1.343,.257,2.582,.094,PLANK)
        for x in [18.938,20.627]:
            self.b(x,-4.568,2.828,.188,.226,.089,BRASS,2)
def fixed(s):
    Yard(s,False).fixed()
@lru_cache(maxsize=1)
def mesh():
    obj=Yard(None,True);obj.fixed()
    return np.asarray(obj.faces,dtype='f4').reshape(-1,10)
def billboards(t):
    out=[]
    for x,y,z,a,rate in [(26.28,-4.674,2.134,.059,1.1),(26.456,-6.031,4.11,.111,.52)]:
        for k in range(11):
            u=(k/11+t*rate)%1.
            out.append([*site(x+.197*u+.051*sin(9*u+t),y+.091*sin(4*u+2*t),z+u*.973),a*(1+1.69*u),.88,.845,.772,.205*(1-u)**.79,1])
    return np.asarray(out,dtype='f4')

