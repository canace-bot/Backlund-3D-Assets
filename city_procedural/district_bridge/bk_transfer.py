"""The Tussock stairs. A working transfer rather than a monumental jetty.
Original fabric inspired by Ch 214's paired river crossings; no canonical parcel,
fare or named protagonist implied. Scene ABI is shared with the city in edit/.
References (history only, no traced or imported geometry):
 https://www.webnovel.com/book/lord-of-mysteries_11022733006234505/land-of-hope_35957778476495941
 https://historicengland.org.uk/listing/the-list/list-entry/1476460
 https://www.ucl.ac.uk/bartlett/sites/bartlett/files/sol-woolwich3-ch1.pdf
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'edit'))
from coal import *
import bk_fx as cast

IRON='343434'; TAR='26272A'; GILT='AE854D'; OAK='74533B'; GRAIN='997855'
SALT='ADA18D'; BONE='E0C9A1'; GREY='776F63'; BRICK='835644'
VERD='36554D'; FOREST='263E39'; RED='63362B'; STONE='8C857C'
X=156.; HIGH=.094; LOW=HIGH-22*.17
LIP=51.34; TREAD=.325; MID=LIP-TREAD*11; TURN=MID-1.45; FOOT=TURN-TREAD*11; EDGE=FOOT-3.72
def Y(side,y):return y if side>0 else -y+.60
def path_z(y):
    if y>LIP:return HIGH
    if y>MID:return HIGH-.17*min(11,1+int((LIP-y)/TREAD))
    if y>TURN:return HIGH-1.87
    if y>FOOT:return HIGH-1.87-.17*min(11,1+int((TURN-y)/TREAD))
    return LOW

@lru_cache(1)
def build():
    s=Shapes(); m=cast.Mesh(); r=random.Random(1724)
    def B(x,y,z,w,d,h,c,k=0,R=None):s.box((x,y,z),(w,d,h),c,k,R)
    def C(x,y,z,r,h,c=IRON,k=6,R=None):s.cyl((x,y,z),r,h,c,k,R)
    def E(x,y,z,a,c,k=11,R=None):s.sphere((x,y,z),a,c,k,R,low=True)
    def L(a,b,h=.025,c=IRON,k=6,tube=False):s.line(a,b,h,c,k,not tube)
    def arc(x,y,z,r,h,c=IRON,k=6,n=18,a=0,b=tau):s.loop((x,y,z),r,h,c,k,xrot(pi/2),n,a,b)
    def lamp(x,y,z,base=None):
        if base is not None:
            C(x,y,(base+z-.19)/2,.047,z-.19-base)
            for dz,rad,h in [(.20,.105,.40),(.456,.085,.078),(.543,.067,.091)]:
                C(x,y,base+dz,rad,h,TAR,13)
            C(x,y,z-.34,.089,.226,GILT,32)
        C(x,y,z,.136,.348,'FDE2AF',5)
        for i in [-1,1]:
            C(x,y,z+i*.182,.178,.058,TAR,13)
            for j in [-1,1]:B(x+i*.111,y+j*.111,z,.021,.021,.365,TAR,13)
        C(x,y,z+.235,.123,.069,GILT,32)
        E(x,y,z+.278,(.053,.053,.071),IRON,13)
    def rail(a,b,n,web=False,stout=.98):
        a,b=V(a),V(b);v=b-a;u=V((0,0,1.))
        for h,e,k in [(.116,.026,IRON),(.524,.018,IRON),(stout,.039,OAK)]:
            L(a+h*u,b+h*u,e,k,33 if k==OAK else 13)
        for i in range(n+1):
            x,y,z=a+v*(i/n)
            C(x,y,z+.5*stout,.046,stout,IRON,13)
            C(x,y,z+.067,.083,.134,'4A4840',13)
            C(x,y,z+stout-.068,.057,.054,GILT,32)
            if web and i:
                for j in (-1,1):L(a+v*((i-1)/n)+u*(.5+.326*j),a+v*(i/n)+u*(.5-.326*j),.015,IRON,13)
    def bench(cx,y,z,w,sg=1):
        for i in [-1,1]:
            x=cx+i*w*.38
            B(x,y,z+.207,.081,.348,.414,IRON,13)
            L((x,y-sg*.19,z+.395),(x,y-sg*.31,z+.91),.045)
            B(x,y,z+.04,.14,.465,.08,IRON,13)
        for i in range(4):B(cx,y+sg*(i-1.5)*.124,z+.443,w,.112,.069,GRAIN if i%2 else OAK,33)
        for i in range(3):B(cx,y-sg*(.235+.029*i),z+.621+.113*i,w,.056,.098,OAK,33,xrot(sg*.219))
    def pier(side):
        north=side>0
        def q(y):return Y(side,y)
        def A(x,y,z,w,d,h,c,k=0,R=None):B(x,q(y),z,w,d,h,c,k,R)
        def H(x,y,z,x1,y1,z1,n,web=False):rail((x,q(y),z),(x1,q(y1),z1),n,web)
        def T(x,y,z,x1,y1,z1,k=.068,c=IRON,mat=13):L((x,q(y),z),(x1,q(y1),z1),k,c,mat)
        # Sloping retaining edge is never punched through: both flights start on the river side.
        for sign in (-1,1):
            start=156+sign*1.77;end=156+sign*16.84
            v=V((start,float(quay(start,side))+side*.24,HIGH))
            w=V((end,float(quay(end,side))+side*.24,HIGH))
            rail(v,w,11)
            B(*((v+w)*.5-V([0,0,.081])),np.linalg.norm(w-v),.44,.205,STONE,3,zrot(atan2(*(w-v)[1::-1])))
            H(start,51.34,HIGH,start,side*(v[1]-(.6 if side<0 else 0)),HIGH,1)
        A(156,(LIP+53.3)/2,HIGH-.134,3.68,53.3-LIP,.268,'887E6D',3)
        for v in range(8):
            A(154.48+v*.431,52.16,HIGH-.032,.41,1.51,.072,r.choice([STONE,'948E85','80776B']),3)
        for y,z in [(LIP,HIGH),(TURN,HIGH-1.87)]:
            for i in range(11):
                yy=y-TREAD*(i+.5);zz=z-.17*(i+1)
                A(156,yy,zz-.105,3.58,TREAD,.21,r.choice(['847C6B','948A79','988F80','8B867E']),3)
                A(156,yy-.15,zz-.03,3.61,.056,.061,'B9A993',3)
                A(156,yy-.09,zz+.003,3.54,.034,.006,'615B4F',32)
            for sg in (-1,1):
                x=156+sg*1.76
                T(x,y,z-.275,x,y-11*TREAD,z-2.145,.129,'393B39')
                T(x,y,z-.37,x,y-11*TREAD,z-2.24,.039,'8A7353',32)
                H(x,y,z-.09,x,y-11*TREAD,z-1.96,5,True)
        A(156,(MID+TURN)/2,HIGH-2.,3.67,MID-TURN,.26,'7E766B',3)
        for sg in (-1,1):
            x=156+sg*1.76
            H(x,MID,HIGH-1.87,x,TURN,HIGH-1.87,1,True)
            for y in (MID,TURN):
                C(x,q(y),-3.77,.135,3.84,IRON,13)
                C(x,q(y),-2.12,.22,.18,'555348',13)
            T(x,TURN,-2.08,x,MID,-4.37);T(x,MID,-2.08,x,TURN,-4.37)
            T(x,TURN,-2.62,x,TURN-1.11,-2.88)
            T(x,MID,-2.62,x,MID+.85,-1.76)
        # Splayed iron trestles, replaceable timber deck, guide piles and tide gauges.
        w=18 if north else 13.2
        A(156,EDGE+1.86,LOW-.098,w,3.72,.121,'403B37',33)
        for k in range(20):
            A(156,EDGE+(k+.5)*.186,LOW-.062,w,.179,.124,r.choice([OAK,GRAIN,'89694C','69503C']),33)
        for y in [EDGE+.22,FOOT-.15]:
            A(156,y,LOW-.235,w+.04,.268,.222,TAR,13)
            for dx in np.linspace(-w/2+.18,w/2-.18,7):
                x=156+dx
                C(x,q(y),-4.61,.154,1.787,'493C33',33)
                if abs(dx)>1.8:
                    C(x,q(y),LOW+.17,.121,.39,TAR,13);C(x,q(y),LOW+.376,.163,.045,'776B55',32)
            for dx in [-w/2+.27,w/2-.27]:
                x=156+dx;C(x,q(y),-3.73,.129,3.276,'534336',33)
                for h in (-3.10,-2.68,-2.21):C(x,q(y),h,.142,.069,IRON,13)
        for sg in (-1,1):
            dx=w/2-.27;x=156+sg*dx
            H(156+sg*1.76,FOOT-.08,LOW,x,FOOT-.08,LOW,5)
            H(x,FOOT-.08,LOW,x,EDGE+.16,LOW,3,True)
            H(x,EDGE+.16,LOW,156+sg*1.07,EDGE+.16,LOW,5)
            lamp(x,q(EDGE+.16),LOW+2.36,LOW)
            # Rings and heaving line hang on land-side guard, leaving boarding clear.
            ex=156+sg*3.43
            arc(ex,q(FOOT-.17),LOW+.633,.298,.062,'AE5236',31,24)
            for i in range(4):arc(ex,q(FOOT-.17),LOW+.633,.298,.067,'D3C8AB',31,2,i*pi/2-.16,i*pi/2+.16)
            for k in range(5):
                z=LOW+.028+.037*k
                s.loop((156+sg*(dx-1.03),q(EDGE+.74),z),.233+.012*sin(k),.024,'9C8663',31,n=13)
            if north:bench(156+sg*5.42,q(FOOT-.57),LOW,2.17,-1)
        if not north:
            # The quieter industrial bank has a shorter shelter and a single covered waiting bench.
            A(156,55.91,HIGH-.09,13.6,5.22,.18,'817D76',24)
            for x in (151.5,154,158,160.5):
                C(x,q(54.6),1.58,.091,3.05,IRON,13)
                for i in (-1,1):T(x,54.6,2.24,x,54.6+i*1.55,3.02,.048)
            for i in (-1,1):
                A(156,54.6+i*.898,3.25,9.83,1.875,.115,'47625A',32,xrot(i*.25))
            for x in (152.75,159.25):bench(x,q(54.67),HIGH,2.03,1)
            for x in (154,158):lamp(x,q(54.6),2.66)
    pier(1);pier(-1)
    # A small shallow-draught commuter launch. Planked sheer and hull built section by section.
    bx=157.6; by=EDGE-.32-2.34
    def Vb(u,v,z):return (bx+u,by+v,LOW+z)
    def F(x,y,z,w,d,h,c,k=0,R=None):B(*Vb(x,y,z),w,d,h,c,k,R)
    def R(a,b,h=.025,c=IRON,k=13):L(Vb(*a),Vb(*b),h,c,k)
    def W(x,y,z,r,h,c=IRON,k=13):C(*Vb(x,y,z),r,h,c,k)
    def hull(u):
        if u< -5.7:return max(.015,1-((-5.7-u)/5)**1.95)
        if u>6.05:return max(.025,1-((u-6.05)/3.4)**2.45)
        return 1.
    xx=np.r_[np.linspace(-10.7,-5.7,11)[:-1],np.linspace(-5.7,6.05,12),np.linspace(6.05,9.45,8)[1:]]
    for u,v in zip(xx,xx[1:]):
        w,t=hull(u),hull(v)
        m.q(Vb(u,-w*2.34,0),Vb(v,-t*2.34,0),Vb(v,t*2.34,0),Vb(u,w*2.34,0),'896950',33)
        for sg in (-1,1):
            p=[(0,2.34,'A58558'),(-.096,2.33,TAR),(-.217,2.305,'DDD2B3'),(-.253,2.29,FOREST),(-.829,2.219,RED),(-1.215,2.114,RED),(-1.65,1.62,TAR),(-1.74,.1,TAR)]
            for (g,k,c),(h,l,_) in zip(p,p[1:]):
                pts=(Vb(u,sg*w*k,g),Vb(v,sg*t*k,g),Vb(v,sg*t*l,h),Vb(u,sg*w*l,h))
                m.q(*(pts if sg>0 else pts[::-1]),c,33 if g==0 else 13)
            R((u,2.34*w*sg,-.11),(v,2.34*t*sg,-.11),.054,TAR)
            if sg>0 and -3.5<(u+v)/2<.0:continue
            R((u,2.3*w*sg,.91),(v,2.3*t*sg,.91),.036,OAK,33)
            R((u,2.3*w*sg,.47),(v,2.3*t*sg,.47),.021,'C3B28A',31)
            R((u,2.3*w*sg,.0),(u,2.3*w*sg,.91),.026)
    for u in (-10.7,9.45):
        R((u,0,-1.19),(u,0,1.04),.072,OAK,33)
        W(u,0,1.06,.086,.061,GILT,32)
    for i in range(9):
        B(156+(i-4)*.212,EDGE-.12,LOW+.028,.204,.86,.072,GRAIN if i%2 else OAK,33)
    for sg in (-1,1):
        rail((156+sg*.954,EDGE-.54,LOW),(156+sg*.954,EDGE+.21,LOW),1)
        for dx in (-6.27,4.92):
            for k in range(3):
                x=bx+dx+.027*k; z=LOW+.068*k
                rope=[(x,by+sg*2.12,z),(x+sg*.067,by+sg*2.466,z-.188),(x-.019,by+sg*2.437,z-.662)]
                for a,b in zip(rope,rope[1:]):L(a,b,.033,'BA9A69',31,True)
            E(x,by+sg*2.47,LOW-.51,(.081,.083,.237),'8C7350',31)
        for j in (-1,1):
            u=-4.79 if j<0 else 5.58
            W(u,2.06*sg,.125,.061,.25)
            W(u,2.06*sg,.263,.09,.032,GILT,32)
        # Canvas saloon, three open bays. The middle gate is clear all the way to the stairs.
        for u in (-7.47,-5.16,-2.85):
            h=hull(u)*1.858
            W(u,sg*h,1.148,.044,2.296,'9F875E',32)
            R((u,sg*h,1.862),(u+.31,sg*h,2.29),.029)
        for i in range(6):
            y=sg*i*.323;yy=sg*(i+1)*.323
            h=2.63-.392*(y/1.938)**2;t=2.63-.392*(yy/1.938)**2
            pts=[Vb(-7.77,y,h),Vb(-2.63,y,h),Vb(-2.63,yy,t),Vb(-7.77,yy,t)]
            m.q(*(pts if sg>0 else pts[::-1]),'A49377' if i%2 else '8E8068',31)
            for u in (-7.77,-5.17,-2.63):R((u,y,h-.032),(u,yy,t-.032),.029,IRON,13)
        F(-5.2,1.936*sg,2.206,5.19,.063,.161,FOREST,31)
        F(-5.2,1.939*sg,2.146,5.16,.071,.016,'D5AD67',32)
        bench(bx-4.91,by+sg*1.505,LOW,3.53,-sg)
        F(2.97,sg*1.139,1.02,5.74,.151,2.04,FOREST,33)
        for j in range(7):
            x=.618+j*.789
            F(x,sg*1.224,1.406,.653,.044,.844,'926049' if j in (0,1,5) else '4F524D',4 if j in (0,1,5) else 12)
            F(x,sg*1.253,1.397,.039,.042,.847,GRAIN,33)
            F(x,sg*1.24,.533,.667,.082,.535,'304B46',33)
        for h in (.061,.944,1.872):F(2.97,sg*1.224,h,5.83,.155,.072,OAK,33)
        for i in (-1,1):
            W(3.+i*1.645,sg*1.459,1.12,.051,2.24,'7D6A4D',32)
        # Ember-powered machinery sits behind the port door.
        if sg>0:
            F(.066,sg*.833,1.003,.126,.548,2.006,FOREST,33)
        else:F(.066,-.833,1.003,.126,.548,2.006,FOREST,33)
        F(.043,sg*.845,1.506,.195,.394,.746,'7F6546',4)
    F(3.,0,2.163,6.46,3.074,.214,'404543',13)
    F(3.,0,2.283,6.57,3.119,.038,'565956',13)
    F(5.87,0,1.017,.143,2.28,2.034,FOREST,33)
    F(3.2,0,1.019,.143,2.28,2.038,IRON,13)
    for y in [-.67,.0,.67]:F(5.95,y,1.475,.039,.56,.762,'B4824B',4)
    for u in (-10.7,9.45):
        k=hull(u)
        m.q(Vb(u,-2.34*k,0),Vb(u,2.34*k,0),Vb(u,2.114*k,-1.215),Vb(u,-2.114*k,-1.215),FOREST,13)
    for xx,xx1 in [(154.03636,155.046),(156.954,157.24091)]:
        rail((xx,by+2.298,LOW),(xx1,by+2.298,LOW),1,False,.91)
    for xx in [148.1,150.1,159.1,161.1,163.1]:
        F(xx-bx,-1.699,.047,.257,.53,.093,'503E2F',33)
        for i in (-1,1):
            C(xx,by-1.699+.167*i,LOW+.088,.033,.027,'B19258',32)
    for j in range(8):
        F(.196+j*.797,0,2.298,.034,3.064,.053,'626761',13)
    for i in (-1,1):
        F(3.,1.546*i,2.256,6.577,.047,.072,'BF9D60',32)
    F(4.875,0,2.368,1.287,1.316,.182,OAK,33)
    F(4.875,0,2.466,1.182,1.206,.038,'7A7F69',12)
    for i in (-1,0,1):
        F(4.875+i*.297,0,2.492,.03,1.226,.044,'876E47',32)
    W(3.612,0,3.605,.443,2.813,'60453B',13)
    for z,rad,h,c in [(2.39,.572,.17,IRON),(2.884,.48,.066,IRON),(4.43,.454,.222,'B38A52'),(4.81,.501,.095,IRON),(4.992,.507,.123,TAR)]:
        W(3.612,0,z,rad,h,c,32 if c not in (IRON,TAR) else 13)
    W(3.612,0,5.06,.394,.018,'191717',15)
    W(1.94,0,2.811,.207,1.061,'9B8163',32)
    for j in [-1,1]:
        R((3.612,0,4.19),(3.612+j*2.,1.224*j,2.36),.013,'907761',31)
        C(156+j*5.88,EDGE+.215,LOW+.164,.082,.338)
        L((156+j*5.88,EDGE+.215,LOW+.203),Vb(-4.79 if j==-1 else 5.58,2.06,.174),.028,'AA8454',31,True)
    lamp(*Vb(-3.2,0,1.955));W(-3.2,0,2.349,.019,.504)
    # A modest triangular boat company pennant is not an on-screen label.
    W(7.679,0,1.865,.036,3.73,GRAIN,33)
    for j in range(8):
        v=j/8;w=v+.125
        def flag(x,h):return Vb(7.679+.979*x,.146*sin(7*x),3.631-.225*x-h*(1.014-x)*.54)
        m.q(flag(v,0),flag(w,0),flag(w,1),flag(v,1),'823D30',31)
    # Public entrance overhead; two independent stone arches hold modest lodging rooms.
    # The opening remains clear under a barrel vault. No facade polygon spans the eye line.
    B(156.9,64.28,HIGH-.056,35.47,22.26,.112,'595853',24)
    B(156.9,75.986,.073,35.47,1.162,.146,'786F66',24)
    for x in [152.5,159.5]:
        B(x,63.57,HIGH+.001,.27,17.18,.013,'4E524E',13)
        for y in (58.93,62.8,69.4):
            B(x,y,HIGH+.011,.365,.81,.018,'242829',13)
            for i in range(9):B(x,y+.083*(i-4),HIGH+.026,.337,.025,.025,'70665B',32)
    def sash(x,y,z,w,h,lit,sg=-1):
        def p(dx,d,dz,b,g,k,c,mat):
            B(x+dx,y+sg*d,z+dz,b,g,k,c,mat)
        p(0,.021,0,w+.12,.078,h+.19,TAR,13)
        p(0,.056,.0,w,.027,h,lit or '344041',4 if lit else 17)
        for i in [-1,1]:
            p(w*.507*i,.131,0,.077,.196,h+.15,'877B66',33)
            p(0,.133,i*h*.512,w+.18,.171,.078,STONE,3)
            p(0,.099,i*h*.245,w,.044,.032,'BAAA8F',33)
            p(i*w*.176,.106,0,.038,.044,h,'B2A084',33)
        p(0,.118,.021,w,.077,.067,'AEA18C',33)
        p(0,.124,-h*.5-.112,w+.344,.372,.137,STONE,3)
        p(0,.063,h*.5+.153,w+.352,.158,.197,'87614A',8)
        if lit:
            for i in [-1,1]:
                e=r.uniform(.067,.21);p((w-e)*i*.5,.079,.04,e,.014,h-.077,'85775E',31)
        else:
            dr=r.choice([.03,.19,.35,.56])
            p(0,.079,(.5-.5*dr)*h,w,.021,dr*h,'63564D',31)
    def tower(a,b,front,back,base,floors,bays,col,peak,flue):
        w=b-a;d=back-front;x=(a+b)/2;y=(front+back)/2;z=base+floors*2.934
        B(x,y,(z+base)/2,w,d,z-base,col,8)
        for sg,face in ((-1,front),(1,back)):
            for i in range(bays):
                xx=a+w*(.5+i)/bays
                for j in range(floors):
                    cc=r.choice([None,None,None,'9C6D3B','644125','9F7347',None])
                    sash(xx,face,base+1.42+j*2.934,1.129 if bays>2 else 1.294,1.649 if j==0 else 1.487,cc,sg)
            B(x,face,z-.221,w+.04,.311,.264,'968674',3)
            B(x,face,base+.077,w+.03,.302,.18,'857769',3)
            px=a+.332 if flue<0 else b-.303
            C(px,face+sg*.281,(z-.52)/2,.073,z-.59,'474242',13)
            for zz in np.arange(.88,z-.22,2.111):
                C(px,face+sg*.281,zz,.095,.098,'876E4F',32)
                B(px,face+sg*.138,zz,.17,.29,.041,TAR,6)
            B(x,face+sg*.258,z-.08,w+.35,.212,.18,TAR,13)
            hh=peak
            B(x,y+sg*(d+.45)*.25,z+hh*.5,w+.305,math.hypot(hh,(d+.45)/2)+.075,.145,'454749',9,xrot(-sg*atan2(hh,(d+.45)/2)))
        for sg in (-1,1):
            xx=x+w*.5*sg
            pts=[(xx,front,z-.05),(xx,back,z-.05),(xx,y,z+peak)]
            m.tri(*(pts if sg>0 else pts[::-1]),col,8)
            for edge in (front,back):L((xx,edge,z-.04),(xx,y,z+peak+.096),.093,'857363',3)
        B(x,y,z+peak+.07,w+.375,.185,.156,BRICK,8)
        px=x+flue*w*.287;tz=z+peak+1.228
        B(px,y-.393,tz-1.277,1.23,.734,2.559,'704336',8)
        B(px,y-.393,tz,1.389,.865,.228,'998473',3)
        for j in range(3):
            cx=px+.357*(j-1)
            C(cx,y-.393,tz+.351,.136,.573,'835844',8)
            C(cx,y-.393,tz+.661,.153,.089,'95715B',8)
            C(cx,y-.393,tz+.708,.108,.019,TAR,15)
    tower(139.63,147.34,65.52,74.73,3.423,2,3,'895340',2.07,-1)
    tower(147.34,153.,65.,74.75,6.357,2,2,'72443B',2.54,1)
    tower(153.,159.,65.,74.75,6.26,2,2,'78493B',1.96,-1)
    tower(159.,168.,65.1,74.75,3.423,2,3,'8E624A',2.43,1)
    tower(168.,174.92,65.56,74.75,3.423,1,3,'785949',2.12,1)
    # True brick arch intrados and ring of individual whitestone voussoirs.
    for j in range(32):
        a=pi*j/32;b=pi*(j+1)/32
        def arch(a,y,r=3.,h=2.46):return (156+r*cos(a),y,3.417+h*sin(a))
        m.q(arch(a,65.),arch(a,74.75),arch(b,74.75),arch(b,65.),'684538',8)
        for k,y in [(-1,65.),(1,74.75)]:
            p,q=arch(a,y),arch(b,y)
            pts=(p,q,(q[0],y,6.26),(p[0],y,6.26))
            m.q(*(pts if k<0 else pts[::-1]),BRICK,8)
            dy=y+.138*k
            pts=(arch(a+.002,dy),arch(b-.002,dy),arch(b-.002,dy,3.368,2.809),arch(a+.002,dy,3.368,2.809))
            m.q(*(pts if k<0 else pts[::-1]),r.choice([SALT,'AE9679','887561','937960']),3)
            m.q(arch(a,dy),arch(a,y),arch(b,y),arch(b,dy),GREY,3)
        for yy in (65.,69.83,74.75):L(arch(a,yy,2.928,2.403),arch(b,yy,2.928,2.403),.068,'7C6851',3)
    for yy in [65.,69.83,74.75]:
        for xx in (153,159):
            B(xx,yy,1.721,.433,.571,3.433,STONE,3)
            B(xx,yy,3.279,.594,.729,.285,SALT,3)
        C(156,yy,5.153,.021,1.282)
        lamp(156,yy,4.256)
    for xx in (153.,159.):
        B(xx,69.875,1.723,.246,9.75,3.449,'754D3A',8)
        B(xx,69.875,.368,.301,9.75,.735,STONE,3)
        for yy in (66.625,68.371,71.228,73.006):
            B(xx,yy,1.879,.29,1.097,1.107,TAR,13)
            B(xx,yy,1.896,.295,.929,.925,'805135' if yy>68 else '49392A',4)
            for k in range(3):B(xx,yy+(k-1)*.27,1.879,.342,.026,1.101,IRON,6)
            B(xx,yy,1.882,.346,.984,.047,IRON,6)
            B(xx,yy,1.236,.468,1.192,.158,STONE,3)
    # Three places to spend a few coppers. Counter openings are cut right through to a stocked room.
    def shop(a,b,f,col,kind):
        w=b-a;c=(a+b)/2;rear=74.715;zz=3.414
        B(c,(rear+f)*.5,.09,w,rear-f,.18,GRAIN,33)
        if kind!=3:B(c,(rear+f)*.5,3.4,w,rear-f,.16,OAK,33)
        B(c,rear,1.772,w,.168,3.312,'80553D',8)
        for xx in (a+.122,b-.122):B(xx,(rear+f)*.5,1.754,.244,rear-f,3.327,'764534',8)
        for xx in [c-w*.287,c+w*.287]:
            sash(xx,rear+.089,1.848,1.29,1.664,r.choice(['6D4E3A','573627',None]),1)
        B(c,rear+.092,3.194,w,.26,.289,STONE,3)
        B(c,f,3.061,w,.442,.74,col,33)
        for h in [2.756,3.3]:
            B(c,f-.204,h,w+.084,.199,.066,'BC9965',32)
            B(c,f-.153,h+.055,w+.103,.16,.068,GRAIN,33)
        for x in [a+.275,b-.275]:
            B(x,f,1.437,.542,.477,2.817,col,33)
            B(x,f-.24,1.522,.225,.022,1.926,FOREST if kind==1 else RED,33)
            B(x,f,.31,.64,.589,.468,GREY,3)
            B(x,f,2.62,.686,.644,.189,GRAIN,33)
        if kind==3:
            # Open stair from the waiting place into the lodging-house. No glossy grand portico.
            xx=151.24
            B(148.623,65.,1.574,2.49,.24,3.144,col,33)
            B(149.878,66.927,1.786,.171,4.01,3.322,BRICK,8)
            sash(148.773,64.851,1.683,1.33,1.544,'704326')
            for h in [.124,.184]:
                B(xx,64.979+(h-.124)*5,h-.061,2.33,.361,.122,SALT,3)
            # The stair turns at a true half landing, returning to the upper street room.
            B(150.17,69.882,2.023,5.4,2.055,.214,OAK,33)
            for i in range(8):
                B(148.674,68.81-i*.25,2.185+.164*i,2.271,.252,.214,'7C553E' if i%2 else GRAIN,33)
            B(148.651,65.959,3.346,2.49,1.978,.188,GRAIN,33)
            B(151.238,65.847,3.346,2.686,1.73,.188,GRAIN,33)
            B(150.17,70.832,1.173,5.3,.122,2.344,BRICK,8)
            B(150.17,70.832,4.186,5.3,.122,3.712,BRICK,8)
            B(150.17,72.741,3.346,5.42,3.823,.188,GRAIN,33)
            for xxw in (147.466,152.878):
                B(xxw,69.875,4.881,.249,9.75,2.97,BRICK,8)
            for face,sign in [(65.,-1),(74.75,1)]:
                B(150.17,face,4.881,5.66,.178,2.97,'72443B',8)
                for xw in [148.755,151.585]:sash(xw,face+sign*.091,4.843,1.294,1.649,'835433',sign)
            rail((149.912,66.616,3.44),(152.784,66.616,3.44),2)
            rail((149.863,66.569,3.44),(149.863,68.938,2.08),2)
            lamp(151.333,69.222,4.652);C(151.333,69.222,5.611,.024,1.446)
            for i in range(12):
                B(xx,66.+i*.25,.177+i*.167,2.261,.251,.216,'86603D' if i%2 else OAK,33)
            L((150.239,65.921,1.207),(150.239,68.75,3.109),.046,'B18F6B',33)
            for y in (65.945,66.72,67.47,68.22):
                C(150.24,y,.681+(y-65.93)*.667,.047,.991)
            B(150.069,65.8,1.323,.134,1.606,2.414,FOREST,33)
            B(150.126,65.829,1.299,.064,1.208,1.833,OAK,33)
            lamp(150.631,66.04,2.838);C(150.631,66.04,3.161,.019,.33)
            return
        B(c,f+.042,.539,w-.71,.476,.919,col,33)
        B(c,f-.104,1.026,w-.576,.791,.093,'AE895D',33)
        for xx in np.linspace(a+.937,b-.937,5):
            B(xx,f-.215,.538,(w-1.421)/5,.049,.639,FOREST if kind==1 else OAK,33)
            B(xx,f-.249,.542,(w-1.781)/5,.025,.529,col,33)
        rear=f+3.73
        B(c,rear,1.777,w-.32,.159,3.343,'5C4435',8)
        for xx in np.linspace(a+1.467,b-1.467,3):
            B(xx,rear-.126,1.768,1.354,.053,1.336,'9B653E' if kind!=2 else 'AA7549',4)
            for d in (-.31,0,.31):B(xx+d,rear-.173,1.768,.034,.083,1.366,OAK,33)
            B(xx,rear-.178,1.584,1.475,.081,.078,OAK,33)
        for h in (1.252,1.88):
            B(c,rear-.297,h,w-.653,.502,.074,GRAIN,33)
            for i in range(12):
                xx=a+.889+(w-1.778)*i/11
                height=r.uniform(.129,.341);lx=r.uniform(.087,.129)
                C(xx,rear-.39,h+.035+height*.5,lx,height,r.choice((OAK,'906049','786744','564537')),33)
                C(xx,rear-.39,h+.039+height,lx+.012,.031,'BF995A',32)
        for xx in (a+.868,b-.868):
            lamp(xx,f+.667,2.416)
            C(xx,f+.667,2.98,.019,.79)
        if kind==1:
            # Flour-scored loaves on two wooden boards; a rebated shutter folds up by the hatch.
            for tx in [c-1.77,c+.729]:
                B(tx,f-.148,1.102,1.821,.559,.051,'C69D6B',33)
                for j in range(5):
                    x=tx+(j-2)*.342
                    H=r.uniform(1.2,1.227)
                    E(x,f-.158,H,(.151,.217,.116),r.choice(['C98E4F','BD7940','CE9F5C']),31)
                    for k in (-1,0,1):
                        L((x-.067,f-.194+.088*k,H+.097-.012*abs(k)),(x+.067,f-.12+.088*k,H+.097-.012*abs(k)),.012,'DFC79E',31)
            for i in range(9):
                B(a+.664+i*.225,f+.024,2.128,.208,.169,1.163,'594238',33)
            for h in [1.709,2.436]:B(a+1.543,f-.091,h,2.046,.11,.127,OAK,33)
            # A cut wooden wheat emblem, recognisable even when the passer-by cannot read.
            ex=146.779;ey=f-2.29;ez=2.284
            L((ex,f,3.187),(ex,ey,3.118),.041,IRON,13)
            L((ex,f-.154,2.693),(ex,ey+.306,3.122),.029,IRON,13)
            C(ex,ey,2.865,.013,.582,IRON,13)
            C(ex,ey,ez,.373,.062,'452F24',33,xrot(pi/2))
            arc(ex,ey-.034,ez,.354,.022,'C5A269',32,25)
            L((ex,ey-.054,ez-.272),(ex,ey-.054,ez+.239),.014,'C5A269',32)
            for i in (-1,1):
                for j in range(4):
                    E(ex+.068*i,ey-.057,ez-.123+.086*j,(.026,.012,.073),'D6AE67',32,yrot(i*.795))
            # A flour sack and scoop, leaving the ledge open to serving hands.
            E(145.857,f+.105,1.272,(.25,.19,.223),'BBAB89',31)
            C(145.857,f+.105,1.459,.117,.092,'94876A',31)
            C(145.857,f+.105,1.494,.126,.022,'4F3B2D',33)
            E(145.857,f+.105,1.54,(.138,.138,.072),'BBAB89',31)
        elif kind==2:
            # Brass tea urn with a curved spout, cup handles and saucers.
            for zz,rad,h,cc in [(1.116,.237,.102,IRON),(1.232,.147,.227,GILT),(1.376,.279,.092,'70583B'),(1.659,.26,.512,'AB7F49'),(1.932,.29,.071,'BE9A68'),(1.996,.193,.079,'695338'),(2.046,.057,.074,'AE8459')]:
                C(162.18,f-.16,zz,rad,h,cc,32)
            L((162.41,f-.16,1.49),(162.665,f-.16,1.49),.036,GILT,32,True)
            L((162.655,f-.16,1.49),(162.655,f-.16,1.398),.028,GILT,32,True)
            for j in range(6):
                x=162.645+j*.309
                C(x,f-.258,1.083,.132,.026,BONE,14)
                C(x,f-.258,1.167,.078,.156,'CABB9A',14)
                C(x,f-.258,1.248,.07,.006,OAK,33)
                arc(x+.091,f-.258,1.165,.041,.01,BONE,14,9)
            # Soldered bands, paired grips, a ceramic-tipped spigot and a little saucer of coins.
            C(162.18,f-.16,1.629,.264,.244,'B8904E',32)
            for h in (1.46,1.75,1.827,1.878):
                C(162.18,f-.16,h,.276,.015,'D2AF6E',32)
            for i in (-1,1):
                arc(162.18+i*.283,f-.16,1.728,.124,.021,'B99560',32,13)
                C(162.18+i*.283,f-.16,1.72,.127,.034,'573F2C',33)
            L((162.18,f-.387,1.49),(162.18,f-.552,1.49),.037,GILT,32,True)
            L((162.18,f-.55,1.49),(162.18,f-.55,1.401),.028,'D2AC65',32,True)
            C(162.18,f-.485,1.552,.019,.14,'BC9952',32)
            E(162.18,f-.485,1.632,(.069,.029,.033),'F4DAB1',14)
            for j in range(11):
                angle=j*pi/6
                E(162.18+.271*sin(angle),f-.16-.271*cos(angle),1.50,.019,'C6A361',32)
            for j in range(3):
                x=160.291+.33*j
                C(x,f-.091,1.237,.142,.332,['5E3A36','3C5850','715541'][j],14)
                for p in (1.099,1.329,1.405):C(x,f-.091,p,.147,.022,'B79458',32)
                C(x,f-.091,1.421,.07,.037,'C99B4F',32)
                C(x,f-.091,1.453,.028,.034,'4F3831',33)
                E(x,f-.231,1.225,(.079,.016,.067),'C6A86E',32)
            C(161.513,f-.17,1.097,.216,.051,'AE8B5C',32)
            for j in range(8):
                C(161.513+.108*cos(3.42*j),f-.17+.09*sin(3.42*j),1.125+.009*(j//4),.041,.009,'D3B679',32)
            # Trays of sugar cakes next to the nearer visibly occupied counter.
            B(165.234,f-.131,1.096,1.028,.478,.065,GRAIN,33)
            for j in range(5):
                for k in range(2):
                    x=164.854+j*.191;yy=f-.232+k*.204
                    E(x,yy,1.173,(.091,.089,.074),'BA7941',31)
                    E(x-.016,yy-.016,1.229,(.067,.061,.029),'E1C38C',31)
            for xx in [160.12,166.68]:
                B(xx,f+.078,1.88,.117,.157,1.777,'A28959',33)
                L((xx,f+.078,2.116),(xx+(.53 if xx<162 else -.53),f+.078,2.706),.046,GRAIN,33)
        else:
            # Day papers folded over a timber rack alongside the tea room.
            for i in range(7):
                x=c+.572*(i-3)
                for k in range(r.randint(3,6)):
                    B(x,f-.104,1.079+k*.02,.474,.382,.021,r.choice([SALT,'AF9C7C','BDB09C']),31,zrot(.061*sin(k+i)))
        # Scalloped oiled canvas projects out from the hatch; tearlines dip between seams.
        count=17 if kind==1 else 15
        deep=2.108 if kind!=0 else 1.49
        for j in range(count):
            l=a+.143+(w-.286)*j/count; rr=l+(w-.286)/count
            cc=col if j%2 else ('A09073' if kind else '816D54')
            for i in range(4):
                def P(x,t):return (x,f-.108-deep*t,3.345-.674*t-.123*sin(pi*t))
                m.q(P(l,i/4),P(l,(i+1)/4),P(rr,(i+1)/4),P(rr,i/4),cc,31)
            for k in range(4):
                def Vv(j,z):return (l+(rr-l)*j,f-.108-deep,z)
                def zz(t):return 2.537-.102*sin(pi*t)
                p=k*.25;q=p+.25
                m.q(Vv(p,zz(p)),Vv(q,zz(q)),Vv(q,2.675),Vv(p,2.675),cc,31)
        for x in [a+.261,b-.261]:
            L((x,f-.12,2.267),(x,f-deep,2.586),.039)
            L((x,f-.12,3.277),(x,f-deep,2.586),.033)
        B(c,f-deep-.054,2.617,w-.061,.066,.081,IRON,13)
    shop(139.63,147.34,65.52,'683C32',1)
    shop(147.34,153.,65.,'484942',3)
    shop(159.,168.,65.1,'34544C',2)
    shop(168.,174.92,65.56,'6E5033',0)
    # Cantilevered waiting canopy, paired cast-iron ribs, clock, fare hatch and queue.
    for yy in (52.861,55.19,57.52):
        for i in (-1,1):
            x=156+i*2.54
            C(x,yy,1.636,.073,3.16,'39423D',13)
            for z,rad,h,c in [(.284,.131,.382,TAR),(.517,.109,.079,'A07846'),(2.846,.114,.112,GILT),(3.006,.156,.139,'343934')]:
                C(x,yy,z,rad,h,c,32 if c==GILT else 13)
            L((x,yy,2.227),(x-i*1.331,yy,3.728),.045,IRON,13)
            arc(x-i*.61,yy,3.107,.227,.029,GILT,32,16)
            L((x-i*.62,yy,3.324),(x-i*.62,yy,3.597),.024)
        for j in range(18):
            def frame(t,y):return (156-2.747+5.494*t,y,3.133+.926*sin(pi*t))
            u=j/18;v=(j+1)/18
            L(frame(u,yy),frame(v,yy),.051,'4B5046',13)
            if yy==52.861:
                m.q(frame(u,52.66),frame(v,52.66),frame(v,57.72),frame(u,57.72),'53615B' if j%2 else '456059',32)
                if j%2==0:L(frame(u,52.58),frame(u,57.78),.029,'7F7756',32)
    for yy in [52.808,57.577]:
        B(156,yy,3.024,5.66,.142,.128,'45483F',13)
        C(156,yy,3.538,.714,.252,IRON,13,xrot(pi/2))
        sg=1 if yy>55 else -1; yf=yy+sg*.158
        C(156,yf,3.538,.647,.088,'CDB781',4,xrot(pi/2))
        arc(156,yf+sg*.041,3.538,.654,.04,GILT,32,30)
        yf+=sg*.072
        for j in range(12):
            a=j*pi/6
            L((156+.497*cos(a),yf,3.538+.497*sin(a)),(156+.583*cos(a),yf,3.538+.583*sin(a)),.027,TAR,13)
        for a,d in [(.77,.36),(-2.618,.501)]:
            L((156,yf,3.538),(156+sg*d*cos(a),yf,3.538+d*sin(a)),.031,TAR,13)
        C(156,yf,3.538,.069,.056,TAR,13,xrot(pi/2))
        for xx in (154.538,157.462):
            C(xx,yy,2.89,.018,.349)
            lamp(xx,yy,2.493)
    for sg in (-1,1):rail((156+sg*1.888,53.338,HIGH),(156+sg*1.888,57.534,HIGH),3,True,.87)
    # Toll booth with a single screened hatch and a ledge to count coins on.
    B(151.166,55.367,.601,3.37,3.47,1.024,VERD,33)
    B(151.166,55.367,2.664,3.37,3.47,.54,VERD,33)
    B(151.166,55.367,2.99,3.807,3.881,.166,FOREST,13)
    B(151.166,55.367,3.142,3.523,3.644,.211,'51605C',32)
    B(151.166,55.367,3.264,2.613,2.701,.101,IRON,13)
    B(151.166,53.736,1.739,3.348,.195,1.529,'725140',4)
    for i in (-1,1):
        x=151.166+i*1.588
        B(x,55.367,1.725,.199,3.41,1.466,FOREST,33)
        for j in (-1,1):
            B(x,55.367+j*.797,1.771,.213,1.116,1.063,'784D31',4)
            B(x,55.367+j*.797,1.771,.258,.045,1.068,IRON,6)
        B(x,57.069,1.754,.244,.252,2.33,GRAIN,33)
        B(151.166+i*1.141,57.019,1.74,.603,.118,1.406,'875A36',4)
    B(151.166,57.201,1.135,3.624,.459,.129,'A5855F',33)
    for i in range(-7,8):
        x=151.166+.114*i;base=1.28 if abs(i)>2 else 1.57
        B(x,57.094,(2.421+base)/2,.021,.054,2.421-base,IRON,13)
    B(151.166,57.1,1.584,1.73,.081,.043,GILT,32)
    for j in range(6):C(151.466+j*.064,57.265,1.206,.027,.011,GILT,32)
    for j in range(3):B(150.763,57.262,1.206+j*.012,.183,.101,.01,BONE,31,zrot(.06*j))
    lamp(151.166,56.516,2.14)
    for i in (-1,1):rail((151.166+i*.922,57.412,HIGH),(151.166+i*.922,60.394,HIGH),2)
    # Dripping tearoom tables and a barrow stall with two rows of late fruit.
    for x,y in ((163.43,59.52),(169.106,56.19)):
        C(x,y,.93,.761,.099,OAK,33)
        C(x,y,.466,.119,.91,IRON,13)
        C(x,y,.161,.527,.084,IRON,13)
        for u in (-1,1):
            bench(x,y+u*1.17,HIGH,1.88,-u)
            C(x+.166*u,y-.292,.996,.134,.036,SALT,3)
            C(x+.166*u,y-.292,1.07,.072,.122,BONE,14)
    def market(x,y,sg):
        for sgn in [-1,1]:
            arc(x+sgn*1.256,y,.53,.431,.048,TAR,13,22)
            C(x+sgn*1.256,y,.53,.095,.176,IRON,13,xrot(pi/2))
            for j in range(6):
                d=j*pi/6
                L((x+sgn*1.256+.394*cos(d),y,.53+.394*sin(d)),(x+sgn*1.256-.394*cos(d),y,.53-.394*sin(d)),.018,GRAIN,33)
        B(x,y+.088,.686,2.27,1.165,.288,OAK,33)
        for i in [-1,1]:
            B(x+i*.914,y+.078,.408,.097,.736,.626,GRAIN,33)
            B(x+i*1.046,y+.081,1.633,.081,.096,1.829,GRAIN,33)
            L((x+i*1.046,y+.081,1.863),(x+i*1.046,y-.745,2.231),.044,GRAIN,33)
            B(x,y+.088+i*.477,2.42,2.74,1.048,.065,'735443' if sg>0 else '435751',31,xrot(-i*.35))
            B(x,y+.088+i*.951,2.169,2.74,.052,.196,'AB905E',31)
        for i in range(3):
            xx=x+(i-1)*.708
            B(xx,y+.072,.877,.688,.893,.191,'B88B54',33)
            for v in (-1,1):
                B(xx,y+.072+v*.421,.996,.683,.032,.121,'A1774D',33)
            for j in range(4):
                for k in range(5):
                    E(xx+.142*(j-1.5),y+.072+.155*(k-2),1.034+r.uniform(0,.042),(.078,.077,.074),r.choice([['B57537','A56E31'],['90412B','AA5439'],['7C7E45','938544']][i]),31)
    market(143.117,58.72,-1);market(172.128,60.27,1)
    return s,m.packed()
def mesh():return build()[1]
def fixed(s):
    for x,y in zip(s.parts,build()[0].parts):x.extend(y)
# Reuse the original city's clothing and gait, not imported figures.
# Coordinates describe foot positions. Non-centred groups leave an unobstructed axis.
PEOPLE=[
 (151.12,56.473,.13,1.57,'clerk','none'),
 (151.007,57.963,HIGH,-1.38,'dress','basket'),(151.327,59.02,HIGH,-1.76,'porter','none'),
 (151.313,60.17,HIGH,-1.71,'clerk','satchel'),(150.912,61.046,HIGH,-1.03,'foreman','cane'),
 (145.573,64.347,HIGH,1.755,'dress','basket'),(143.592,66.146,.18,-1.26,'porter','none'),
 (163.2,64.25,HIGH,1.668,'porter','none'),(165.078,65.789,.18,-1.97,'foreman','none'),
 (159.924,60.81,HIGH,.11,'cape','umbrella'),(161.416,60.912,HIGH,3.15,'dress','none'),
 (144.52,60.105,HIGH,-1.95,'foreman','satchel'),(142.542,57.784,HIGH,1.31,'porter','none'),
 (169.627,61.291,HIGH,1.548,'cape','basket'),
 (154.764,55.307,HIGH,-1.6,'foreman','none'),
 (157.093,LIP-4.5*TREAD,HIGH-.85,-1.48,'clerk','cane'),
 (154.896,TURN-7.5*TREAD,HIGH-.17*19,1.415,'porter','satchel'),
 (152.733,40.447,LOW,-2.11,'foreman','none'),(151.835,40.143,LOW,.7,'cape','none'),
 (158.43,41.708,LOW,1.327,'porter','sack'),(159.549,41.196,LOW,2.268,'foreman','none'),
 (149.236,36.31,LOW,.06,'clerk','satchel'),(155.023,34.831,LOW,1.324,'porter','none'),
 (158.845,-54.98,HIGH,-.481,'clerk','satchel'),(160.576,-40.11,LOW,1.688,'porter','none')]
@lru_cache(2)
def crowd(t):
    r=random.Random(688);s=Shapes();out=[]
    for i,(x,y,z,yaw,kind,item) in enumerate(PEOPLE):
        coat=r.choice(('594338','384342','5C423C','353640','49443B','535054','403841'))
        if i in (6,8):coat='B4A58B'
        scarf=r.choice(('826049','857C68','745940','653C29','8B7055'))
        rec=(x,y,yaw,0.,r.uniform(.906,1.047),kind,coat,r.choice(cast.HATS),r.choice(cast.SKIN),scarf,item,r.random()*tau,i,True)
        piece=Shapes();mm=cast.Mesh()
        cast.performer(piece,mm,t,rec,0.)
        for a,b in zip(s.parts,piece.parts):a.extend([(*p[:2],p[2]+z-.137,*p[3:]) for p in b])
        verts=mm.packed();verts[:,2]+=z-.137;out.append(verts)
    return s,np.concatenate(out)
# Idle cloth animation is needed only during the launch approach. Stable silhouettes otherwise.
def stamp(t):return t if 65<t<76 else 72.2
def moving(s,t):
    for x,y in zip(s.parts,crowd(stamp(t))[0].parts):x.extend(y)
def move_mesh(t):return crowd(stamp(t))[1]
def billboards(t):
    p=[]
    for x,y,z,n,mul,kind in [(161.212,EDGE-2.66,LOW+5.17,24,1.,0),(162.18,64.94,2.078,13,.23,1),(141.27,69.73,13.34,24,1.2,0)]:
        for i in range(n):
            k=(i/n+t*.24)%1.
            g=(t*.24+i/n)//1.
            a=(2*i+71*g)
            col=(.246,.22,.21) if kind==0 else (.72,.704,.647)
            p.append([x+mul*k*(3.31*k+.331*sin(11*k+a)),y-mul*k*(1.21+.473*cos(a)),z+mul*k*5.24,mul*(.427+2.22*k),*col,.293*(1-k)**1.8,kind])
    return np.array(p,'f4')
def walks():
    def stair(side):
        pts=[(156.,Y(side,40.61),LOW)]
        for y in (TURN,LIP):
            for j in range(10,-1,-1):
                yi=y-(j+.5)*TREAD;pts.append((156.,Y(side,yi),path_z(yi)))
            if y==TURN:pts.append((156.,Y(side,(TURN+MID)/2),HIGH-1.87))
        pts.append((156.,Y(side,51.81),HIGH))
        return pts
    return {
      'Launch to East road':[(156.,35.91,LOW),(156.,38.337,LOW),(156.,38.914,LOW+.064),(156.,39.521,LOW)]+stair(1)+[(156.,58.91,HIGH),(156.,75.33,HIGH),(156.,75.69,.146),(156.,76.39,.146),(156.,77.,0.),(156.,82.,0.)],
      'South landing to shelter':stair(-1)+[(156.,-55.35,HIGH),(156.,-57.802,HIGH),(156.,-58.535,0.),(156.,-83.,0.)],
      'Bread stall':[(156.,61.972,HIGH),(148.,62.013,HIGH),(143.759,62.57,HIGH),(143.74,64.39,HIGH)],
      'Tea counter':[(156.,62.98,HIGH),(161.031,63.121,HIGH),(161.249,64.111,HIGH)],
      'Lodging stair':[(156.,63.,HIGH),(151.269,63.229,HIGH),(151.269,64.73,HIGH),(151.269,65.479,.18)]+[(151.274,66.+i*.25,.285+i*.167) for i in range(12)]+[(151.274,69.816,2.13),(148.693,69.816,2.13)]+[(148.693,68.81-i*.25,2.292+.164*i) for i in range(8)]+[(148.693,65.755,3.44),(151.053,65.755,3.44)]}

def audit(city=False):
    """Body, conservative AABB test incl. raw triangle bounds; no native frame rendering."""
    s=Shapes();fixed(s);moving(s,72.2);counts=list(map(len,s.parts))
    print('Structure:',counts,'all:',sum(counts),'mesh tris:',len(mesh())//3,'cast tris:',len(move_mesh(72.2))//3)
    bounds=[]
    def append(parts,label):
        def box(k,g):
            if len(g):
                rad=V([[.5,.5,.5],[1.,1.,1.],[1.,1.,.5],[1.,1.,.5],[1.,1.,1.]])[k]
                ext=(np.abs(g[:,3:12].reshape(-1,3,3))*rad[None,:,None]).sum(1)
                return np.column_stack([g[:,:3]-ext,g[:,:3]+ext])
            return np.empty((0,6))
        group=np.vstack([box(i,g) for i,g in enumerate(parts)])
        assert np.isfinite(group).all()
        if label=='unit':
            assert group[:,0].min()>=139 and group[:,3].max()<=176
            print('bounds:',group[:,:3].min(0),group[:,3:].max(0))
        group=group[(group[:,0]<175.8)&(group[:,3]>138.5)&(group[:,1]<83.)&(group[:,4]>-83.7)]
        if len(group):bounds.append(group)
    append(s.freeze(),'unit')
    raw=np.concatenate((mesh(),move_mesh(72.2)))
    assert np.isfinite(raw).all() and np.all((raw[:,6:9]<=1.)&(raw[:,6:9]>=0.))
    assert raw[:,0].min()>=139 and raw[:,0].max()<=176
    print('zero normals:',(np.abs(raw[:,3:6]).sum(1)<.001).sum())
    ra=raw[:,:3].reshape(-1,3,3)
    bounds.append(np.column_stack([ra.min(1),ra.max(1)]))
    if city:
        import bk_city as ct, bk_arch
        p,q,a=Shapes(),Shapes(),Shapes()
        ct.build(p,q);bk_arch.fixed(a)
        for k in (p,q,a):append(k.freeze(),'city')
    boxes=np.vstack(bounds)
    ok=True
    for name,line in walks().items():
        path=V(line)
        points=[]
        for p,q in zip(path,path[1:]):
            points.extend(np.linspace(p,q,1+math.ceil(np.linalg.norm(q-p)/.049)))
        points=V(points);lim=V([.36,.36,1.95])
        near=(boxes[:,:3]<path.max(0)+lim).all(1)&(boxes[:,3:]>path.min(0)-lim).all(1)
        bb=boxes[near]
        print(name,len(points), 'samples over',round(float(np.linalg.norm(np.diff(path,axis=0),axis=1).sum()),2),'m')
        for r,z,top in [(.118,.225,.43),(.338,.43,1.86)]:
            lo=bb[:,:3]-[r,r,top];hi=bb[:,3:]+[r,r,-z]
            found=set()
            for a in points:
                hits=np.nonzero((a[0]>lo[:,0])&(a[0]<hi[:,0])&(a[1]>lo[:,1])&(a[1]<hi[:,1])&(a[2]>lo[:,2])&(a[2]<hi[:,2]))[0]
                for i in hits:
                    if i not in found:
                        if len(found)<4: print('  ',r, np.round(a,2),'vs',np.round(bb[i],2))
                        found.add(i)
            if found:print('  overlaps',len(found));ok=False
    print('Body clear:',ok)
    return ok

def proof(prefix='ferryVisit'):
    from visits import walk,survey_proof
    def v(x,y,z,tgt,fl=.886):return walk(x,y,z,tgt,t=72.2,fl=fl)
    return survey_proof(prefix,[
      ('01   /   The passenger bank, looking upstream',v(177.34,21.39,6.75,(150.71,48.664,1.055),.767)),
      ('02   /   Boat to toll clock, boarding gap',v(156.00,38.87,LOW+.064,(156.115,54.23,1.788),.868)),
      ('03   /   Breadhouse and day rooms',v(149.842,61.514,HIGH,(145.51,65.279,1.949),.859)),
      ('04   /   Tea hatch and late callers',v(160.142,62.568,HIGH,(162.782,65.021,1.477),.869)),

      ('05   /   Out to Backlund Bridge',v(148.519,35.933,LOW,(110.,6.,1.638),.922))
    ],n=720,cols=2,modules=['bk_arch','bk_transfer'])
if __name__=='__main__':
    if 'proof' in sys.argv:proof(sys.argv[-1] if sys.argv[-1]!='proof' else 'ferryVisit')
    else:audit('city' in sys.argv)
