"""Letter court: a human-scale civic threshold at the high terrace.
An independent imagined precinct, not a canonical address. Public side faces
north; the first arch is a passage to the clerks' rear entrance.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'edit'))
from coal import Shapes,np,pi,tau,cos,sin,V,atan2,sqrt,lru_cache,random
from bk_arch import Face,Mesh,box,bar,pipe,ball,cyl,pt,rz,rx,ry,Z
IRON=('393B3E',32);SLATE=('424D57',9);LEAD=('595B58',32);DARK=('292B32',13)
BATH=('C1AB8C',3);SILL=('AE9370',3);STONE=('8A7A67',3);SHOE=('756A5C',0)
RUBY=('914835',8);RUSSET=('855C4B',8);BRICK=('755143',8);GOLD=('B89053',2)
INLAY=('C8A86C',2);BRONZE=('83603A',2);INK=('312A2A',33);WALNUT=('6F422D',33)
OAK=('8E6040',33);PLUM=('683534',14);GREEN=('2D4B44',14);COPPER=('AA4932',32)
PALE=('DCBA81',4);TEA=('987243',4);LIT=('DBA764',5);GLASS=('4A565F',12)
DULL=('2B323C',17);PAPER=('E4D2B2',31);WAX=('9B3930',14);BLOTTER=('425F58',31)
BLUESTONE=('867F73',24);SETTS=('67574D',19)
BASE=.134
BAYS=[-285.2,-280.6,-276.,-271.4,-266.8]
def B(s,x,y,z,w,d,h,c,a=0):box(s,(x,y,z),(w,d,h),c,a)
def F(s,m,x,y,a=pi):return Face(s,m,(x,y,0.),a)
def line(f,u,v,r,c):pipe(f.s,f.P(*u),f.P(*v),r,c)
def bell(s,m,p,h,k=.34):
    # Bell-shaped brass shade and warm globe on a small chain.
    x,y,z=p
    m.lathe(p,[(0,.91*k,None),(.056*k,.97*k,GOLD),(.12*k,.941*k,BRONZE),
                (.73*k,.332*k,GREEN),(.82*k,.33*k,GOLD),(.91*k,.236*k,IRON)],14)
    ball(s,(x,y,z-k*.152),(k*.362,k*.362,k*.551),LIT)
    cyl(s,(x,y,z-.021*k),k*.892,.033*k,PALE)
    pipe(s,(x,y,z+.87*k),(x,y,h),.017,IRON)
    cyl(s,(x,y,h-.039),.109,.081,BRONZE)
def sash(f,x,z,w,h,bright,k=0):
    # Double-hung clerks' windows; offset blinds and a few unlit rooms.
    f.B(x,z,.051,w,h,.122,TEA if bright else GLASS if k%3 else DULL)
    for sg in (-1,1):
        f.B(x+.5*sg*w,z,.1,.104,h+.14,.214,INK)
        f.B(x,z+.51*sg*h,.11,w+.34,.151,.28,SILL)
        f.B(x+.162*sg*w,z,.165,.03,h,.056,WALNUT)
        f.B(x,z+.24*sg*h,.164,w,.039,.071,INK)
    f.B(x,z,.173,w+.041,.066,.092,INK)
    f.B(x,z-h*.5-.126,.192,w+.49,.116,.427,BATH)
    v=h*(.122+.047*(k%4))
    f.B(x,z+h*.485-v*.5,.119,w-.08,v,.036,('968060',31))
    for j in range(3):f.B(x,z+h*.482-v+.036*j,.133,w-.087,.017,.019,BRONZE)
def door(f,x,z,w,c,brass=True):
    f.B(x,z+1.259,.059,w,2.518,.127,c)
    for side in (-1,1):
        f.B(x+side*w*.521,z+1.368,.102,.145,2.733,.355,STONE)
        for h,v in ((.54,.731),(1.329,.487)):
            f.B(x+side*w*.222,z+h,.167,w*.378,v,.104,INK)
            f.B(x+side*w*.222,z+h,.222,w*.314,v-.094,.038,c)
        f.B(x+side*w*.331,z+2.026,.238,.05,.63,.051,INK)
    f.B(x,z+2.027,.146,w*.843,.653,.062,TEA if brass else GLASS)
    for j in (-2,-1,0,1,2):f.B(x+j*w*.148,z+2.027,.201,.026,.662,.048,INK)
    f.B(x,z+2.641,.141,w+.367,.233,.49,SILL)
    f.B(x,z+2.79,.202,w+.481,.097,.64,BATH)
    f.B(x,z+.061,.227,w+.141,.126,.446,SHOE)
    f.C(x-w*.333,z+1.052,.238,.076,.076,BRONZE)
    f.C(x-w*.333,z+1.052,.308,.046,.109,INLAY)
    f.B(x,z+1.064,.19,w*.37,.081,.054,GOLD if brass else IRON)
    f.B(x,z+1.064,.221,w*.324,.046,.027,INK)
    if brass:
        f.B(x+w*.644,z+1.241,.333,.105,.204,.057,BRONZE)
        f.C(x+w*.644,z+1.265,.379,.032,.051,INLAY)
def roof(s,m,x,a,b,w,z,h,c,chimney):
    # Slate slopes, soffits, ridge weathering and paired chimney pots.
    y=(a+b)*.5;d=(b-a)*.5;angle=atan2(h,d);L=sqrt(h*h+d*d)
    for sg in (-1,1):
        s.box((x,y+sg*d*.5,z+h*.5),(w+.252,L+.337,.204),*SLATE,rx(-angle*sg))
        B(s,x,y+sg*(d+.117),z-.072,w+.344,.159,.147,LEAD)
        m.tri((x+sg*w*.5,a,z),(x+sg*w*.5,b,z),(x+sg*w*.5,y,z+h),c)
        for v in (-1,1):
            bar(s,(x+sg*w*.5,y,z+h+.086),(x+sg*w*.5,y+v*d,z+.086),.125,LEAD)
    B(s,x,y,z+h+.11,w+.402,.189,.182,LEAD)
    for j,t in enumerate(chimney):
        k=z+h+.74+j*.347
        B(s,t,y,(k+z)*.5,1.019,.695,k-z,c)
        for q in (-.25,.167):B(s,t,y,k+q,1.125,.798,.159,STONE)
        for q in (-.224,.224):
            cyl(s,(t+q,y,k+.477),.141,.565,RUBY)
            cyl(s,(t+q,y,k+.753),.17,.093,BRICK)
            cyl(s,(t+q,y,k+.803),.121,.017,DARK)
def spandrel(f,z,rx0,h,d,w,c):
    # An actual elliptical stone arch with exposed staggered voussoirs,
    # intrados and rectangular spandrel, not a dark painted opening.
    def p(t,k,v):return f.P((rx0+k)*cos(t),z+(h+k)*sin(t),v)
    n=23
    for j in range(n):
        a=pi*j/n;b=a+pi/n
        lo,hi=p(a,0,0),p(b,0,0)
        for v in (0,-d):
            f.m.q(p(a,0,v),p(b,0,v),f.P(rx0*cos(b),4.432,v),f.P(rx0*cos(a),4.432,v),c)
        f.m.q(lo,p(a,0,-d),p(b,0,-d),hi,SILL if j%3 else STONE)
        key=j==n//2
        L=a+.004;R=b-.004;w1=w+.134*key;dd=.094+.073*key
        f.m.q(p(L,0,dd),p(R,0,dd),p(R,w1,dd),p(L,w1,dd),BATH if j%3!=1 or key else SILL)
        for a1,b1 in [(L,L),(R,R)]:
            f.m.q(p(a1,0,0),p(a1,w1,0),p(a1,w1,dd),p(a1,0,dd),STONE)
        for q in (0,w1):f.m.q(p(L,q,0),p(R,q,0),p(R,q,dd),p(L,q,dd),SILL)
def arcade(s,m):
    # Front spans are shallow, the first barrel continues through to a rear lane.
    B(s,-277.5,382.865,.064,44.93,10.69,.14,SETTS)
    B(s,-276,386.249,.107,23.36,3.915,.066,BLUESTONE)
    for i in range(6):
        x=-287.5+i*4.6
        B(s,x,387.313,2.23,.652,.694,4.424,RUSSET)
        for z,h,w,c in [(.302,.332,.949,SHOE),(.504,.134,.862,SILL),(1.417,1.778,.704,SILL),
                      (2.318,.141,.832,BATH),(2.44,.071,.94,STONE),(2.52,.121,.903,BATH)]:
            B(s,x,387.32,z,w,w,h,c)
        for j in range(1,6):B(s,x,387.32,.513+.31*j,.726,.726,.034,STONE)
    for j,x in enumerate(BAYS):
        f=F(s,m,x,387.66)
        spandrel(f,2.565,1.974,1.396,.701,.269,RUSSET)
        bell(s,m,(x,386.055,3.437),4.316,.364 if j==2 else .292)
        if j==0:
            for yy in (383.98,380.58):spandrel(F(s,m,x,yy),2.565,1.974,1.396,.567,.217,RUSSET)
            for side in (-1,1):
                xx=x+2.123*side
                B(s,xx,383.53,2.219,.297,7.222,4.439,RUSSET)
                B(s,xx,383.529,.48,.378,7.246,.727,SHOE)
                for yy in (383.69,380.291):
                    B(s,xx,yy,1.273,.378,.614,2.559,SILL)
                    B(s,xx,yy,2.504,.565,.768,.123,BATH)
                for yy in (382.25,385.21,380.635):
                    B(s,xx,yy,.409,.46,.523,.557,LEAD)
            bell(s,m,(x,382.271,3.346),4.315,.264)
    B(s,-276.,383.803,4.414,23.25,7.911,.216,STONE)
    B(s,-276.,383.775,6.373,23.,7.684,3.823,RUSSET)
    for sign in (-1,1):
        y=383.775+sign*3.842
        f=F(s,m,-276.,y,pi if sign>0 else 0)
        for k in range(-4,5):
            sash(f,k*2.481,6.308,1.237,2.117,k%4 in (1,2),k+7*sign)
        f.B(0,4.415,.115,23.389,.139,.479,SILL)
        f.B(0,4.658,.103,23.272,.111,.359,BATH)
        f.B(0,8.136,.133,23.393,.27,.546,SILL)
        for i in range(29):f.B((i-14)*.78,7.937,.185,.217,.23,.298,BATH)
    roof(s,m,-276.,379.93,387.62,23.,8.302,2.063,RUSSET,[-284.77,-269.27])
    # Sorting hall: two open counter bays, a shared room behind. Three solid returns.
    B(s,-278.23,380.126,2.232,9.388,.348,4.424,BRICK)
    B(s,-273.756,382.216,2.202,.326,4.773,4.359,OAK)
    B(s,-269.154,382.165,2.204,9.271,4.391,4.407,BRICK)
    for j in range(5):
        i=-274.642+j*4.106
        if i<-265.:sash(F(s,m,i,379.959,0),0,2.109,1.349,1.95,j%2==0,j)
    door(F(s,m,-280.6,379.918,0),0,BASE,1.347,GREEN,False)
    door(F(s,m,-266.8,384.42),0,BASE,1.63,GREEN)
    f=F(s,m,-271.4,384.42)
    sash(f,0,2.103,2.47,2.23,True,3)
    for j in range(-5,6):f.B(j*.218,1.91,.287,.033,1.758,.04,IRON)
    f.B(0,1.027,.32,2.84,.119,.478,OAK)
    # Timber joinery and an over-counter ledge sized for a standing customer.
    for x in (-280.6,-276.):
        f=F(s,m,x,384.375)
        f.B(0,.583,0,4.59,.891,.31,GREEN)
        f.B(0,1.084,.055,4.616,.117,.806,WALNUT)
        f.B(0,1.146,.055,4.614,.022,.809,OAK)
        f.B(0,.278,.188,4.6,.083,.104,INK)
        for n in (-2,-1,0,1,2):
            f.B(n*.867,.665,.181,.753,.566,.058,INK)
            f.B(n*.867,.663,.213,.681,.491,.033,GREEN)
        for n in (-1,1):
            f.B(n*2.195,2.743,.052,.232,3.168,.309,WALNUT)
            f.B(n*1.182,2.159,.019,.104,1.978,.113,INK)
        f.B(0,3.048,.025,4.57,.142,.212,OAK)
        f.B(0,3.72,.028,4.605,1.231,.203,GREEN)
        for j in range(-7,8):
            f.B(j*.278,3.573,.151,.219,.632,.091,TEA if (j+int(x))%4 else GLASS)
        # Sections of grille open around the weighing/delivery space.
        for sign in (-1.,1.):
            for j in range(6):f.B(sign*(1.19+.158*j),2.091,.154,.028,1.852,.05,BRONZE)
            f.B(sign*1.65,1.68,.138,.973,.042,.076,GOLD)
        f.B(0,2.78,.116,2.275,.044,.041,GOLD)
        for j in range(-6,7):
            f.B(j*.163,2.909,.11,.025,.225,.044,BRONZE)
    B(s,-278.3,381.927,.138,8.73,3.68,.019,WALNUT)
def envelope(f,x,z,d,w,c):
    h=w*.617
    f.B(x,z,d,w,h,w*.031,c)
    for a in (-1.,1.):
        f.L((x+a*w*.49,z+h*.484,d+w*.021),(x,z-h*.088,d+w*.021),.027*w,BRONZE)
        f.L((x+a*w*.49,z-h*.476,d+w*.021),(x+a*w*.121,z-h*.018,d+w*.021),.017*w,BRONZE)
    f.C(x,z-h*.119,d+w*.047,.069*w,w*.061,WAX)
def mail(s,m):
    p=(-272.676,387.493,.14)
    m.lathe(p,[(0,.348,None),(.077,.348,DARK),(.127,.315,IRON),(.366,.315,DARK),
                  (.393,.328,BRONZE),(.482,.292,COPPER),(1.257,.292,COPPER),
                  (1.325,.318,COPPER),(1.356,.371,PLUM),(1.414,.372,COPPER),
                  (1.45,.31,BRONZE),(1.481,.328,COPPER),(1.536,.272,COPPER),
                  (1.562,.055,COPPER),(1.577,.001,PLUM)],26,pi/26)
    f=F(s,m,p[0],p[1])
    f.B(0,.926,.255,.393,.958,.108,PLUM)
    f.B(0,.892,.313,.356,.811,.042,COPPER)
    f.B(0,1.23,.337,.39,.099,.059,DARK)
    f.B(0,1.293,.351,.429,.036,.132,BRONZE)
    f.B(0,1.178,.365,.392,.018,.097,IRON)
    envelope(f,0,.947,.348,.252,INLAY)
    f.C(.116,.701,.349,.029,.031,BRONZE)
    for sign in (-1,1):
        for j in (.589,1.109):f.C(.144*sign,j,.34,.012,.015,IRON)
    # A shuttered enamel post pictogram over the open counter bay.
    f=F(s,m,-276.,387.789)
    for x in (-.529,.529):
        f.L((x,3.989,-.135),(x,3.209,-.147),.031,IRON)
    f.B(0.,3.195,-.188,1.47,.718,.094,BRONZE)
    f.B(0.,3.195,-.13,1.398,.646,.054,GREEN)
    envelope(f,0,3.203,-.079,.862,PAPER)
    rng=random.Random(9148)
    for x in (-276.,-280.6):
        f=F(s,m,x,380.298)
        f.B(0,1.561,.068,4.13,2.837,.151,GREEN)
        f.B(0,1.654,.195,3.579,2.473,.103,INK)
        for i in range(8):f.B(0,.531+i*.324,.376,3.6,.046,.392,OAK)
        for j in range(10):f.B((j-4.5)*.394,1.66,.383,.031,2.37,.4,WALNUT)
        for j in range(9):
            for i in range(7):
                y=.55+i*.324
                for k in range(rng.randrange(4)):
                    f.B((j-4)*.394+rng.uniform(-.017,.016),y+.026+k*.051,.398+rng.uniform(.0,.081),
                        rng.uniform(.234,.315),.051,.321,rng.choice((PAPER,('B09875',31),('A78D73',31))))
                f.B((j-4)*.394,y-.015,.585,.089,.022,.013,BRONZE)
        bell(s,m,(x-.528,382.218,2.798),4.306,.31)
        # A broad wooden return desk separates staff and public counters.
        B(s,x,381.842,.987,3.24,.85,.126,OAK)
        for a in (-1,1):B(s,x+a*1.341,381.843,.548,.367,.791,.876,WALNUT)
        for n in range(7):
            B(s,x+(n-3)*.333,381.852,1.08,.23,.352,.057,(PAPER,GREEN,BRONZE)[n%3],.42*n)
        for dx in (-1.57,1.426):
            B(s,x+dx,384.434,1.226,.639,.437,.137,WALNUT)
            for i in range(5):B(s,x+dx-.041,384.42,1.305+.033*i,.427,.241,.031,(PAPER,BATH)[i%2],i*.216)
    # Cloth blotter, folded wax-sealed letter, inkwell and pen.
    B(s,-275.731,384.567,1.165,.721,.494,.01,BLOTTER)
    z=1.176
    p=V((-275.723,384.596,z));a=-.129
    def Q(x,y,h=.006):return p+rz(a)@V((x,y,h))
    box(s,p,(.387,.231,.009),PAPER,a)
    for sg in (-1,1):
        bar(s,Q(sg*.19,-.109),Q(0,.035),.0035,BRONZE)
        bar(s,Q(sg*.19,.11),Q(sg*.075,-.021),.0023,BRONZE)
    cyl(s,Q(0,.024,.011),.028,.009,WAX)
    p=V((-275.19,384.56,1.166))
    box(s,p+.036*Z,(.176,.18,.071),GREEN)
    cyl(s,p+.083*Z,.074,.041,BRONZE)
    cyl(s,p+.101*Z,.053,.016,INK)
    pipe(s,p+.086*Z,p+V((.14,-.02,.428)),.012,WALNUT)
    # A tabletop two-pan letter balance with opposing yokes, real vanes and a set of weights.
    for x in (-276.594,-280.6):
        p=V((x,384.465,1.168))
        m.lathe(p,[(0,.184,None),(.046,.173,BRONZE),(.067,.109,GOLD),(.108,.053,BRONZE),
              (.539,.028,GOLD),(.553,.052,GOLD),(.584,.015,INLAY)],16)
        beam=p+Z*.501
        f=F(s,m,x,p[1])
        f.ring(0,1.67,.047,.079,.018,BRONZE,14)
        f.C(0,1.67,.056,.027,.061,INLAY)
        for side in (-1,1):
            r=beam+V((side*.307,0,.017*side))
            bar(s,beam,r,.028,BRONZE)
            ball(s,r,.027,INLAY)
            pan=r-Z*.346
            m.lathe(pan,[(0,.001,None),(.031,.104,GOLD),(.046,.154,BRONZE),(.068,.159,INLAY)],17)
            for i in range(3):pipe(s,r,pt(pan,.148,i*tau/3,.056),.004,INLAY)
            if side==1:
                cyl(s,pan+.08*Z,.044,.091,BRONZE)
                ball(s,pan+.141*Z,.017,GOLD)
        for i in range(3):
            q=p+V((.129*i-.126,.205,.0))
            e=.036+.014*i
            cyl(s,q+Z*e,e*.82,e*2,BRONZE)
            ball(s,q+2.106*e*Z,e*.358,GOLD)
    # Three parcels waiting under the arch, off the clear public path.
    for j in (0,1,2):
        x=-286.55;y=381.278+(j%2)*.664;z=BASE+j//2*.361
        B(s,x,y,z+.181,.634,.48,.362,('A78967',31))
        for sign in (-1.,1.):
            B(s,x+sign*.159,y,z+.366,.015,.494,.009,BRONZE)
            B(s,x+.32,y+sign*.117,z+.181,.011,.016,.357,BRONZE)
            B(s,x,y+sign*.117,z+.364,.633,.016,.01,BRONZE)
def rented(s,m):
    # The east end is undistinguished rented brick accommodation.
    x=-260.194;w=8.438
    B(s,x,383.046,5.583,w,7.174,11.166,BRICK)
    roof(s,m,x,379.459,386.633,w,11.165,2.92,BRICK,[-263.116,-257.961])
    for y,sg in [(386.633,1),(379.459,-1)]:
        f=F(s,m,x,y,pi if sg==1 else 0)
        for z in (.473,3.957,10.911):f.B(0,z,.035,w+.114,.209,.275,SILL)
        for i in (-1,0,1):
            for j in range(3):
                if j==0 and i==0:continue
                sash(f,i*2.595,2.202+j*3.497,1.248,2.102,(j-i*sg)%3==1,i+j)
        door(f,0,.454,1.276,GREEN,False)
        for i in range(2):
            h=.294+.16*i;f.B(0,h*.5,.642-.34*i,1.869,h,.388,SHOE)
        for side in (-1.,1.):
            f.L((side*.95,.3,.797),(side*.95,1.165,.797),.042,IRON)
            f.L((side*.95,1.165,.797),(side*.95,1.388,.108),.041,IRON)
        for i in range(2):
            dx=-3.752+i*7.473
            f.T(dx,5.635,.21,.068,10.991,IRON)
            for k in range(4):f.T(dx,1.6+2.65*k,.21,.086,.113,LEAD)
    f=F(s,m,-255.968,383.046,pi*.5)
    for side in (-1,1):
        for k in range(3):sash(f,side*1.71,2.22+k*3.497,1.409,2.171,k==1 and side>0,side+k)
def printer(s,m):
    # Neighboring stationer: bookbinder's screw press, stitched folios and paper stock.
    x=-293.421;y=386.304;w=11.324
    B(s,x,382.746,5.706,w,7.128,4.489,BRICK)
    B(s,x,379.453,1.802,w,.541,3.604,BRICK)
    B(s,x-3.967,383.031,1.82,3.389,6.766,3.648,BRICK)
    B(s,x+5.448,382.765,1.829,.427,6.982,3.677,BRICK)
    roof(s,m,x,379.182,386.31,w,7.947,2.177,BRICK,[-297.14])
    for Y,A in [(y,pi),(379.181,0)]:
        f=F(s,m,x,Y,A)
        f.B(0,3.722,.133,11.493,.328,.464,OAK if A else STONE)
        f.B(0,7.764,.107,11.538,.218,.387,SILL)
        for i in range(4):
            u=(i-1.5)*2.824
            sash(f,u,5.794,1.451,2.166,i%3==2,i)
            if A==0:sash(f,u,2.079,1.334,1.921,i%3==0 and i!=3,i)
    door(F(s,m,-297.261,y),0,.145,1.432,PLUM)
    for i in range(3):
        X=-294.286+2.487*i
        f=F(s,m,X,y)
        f.B(0,.534,.111,2.518,.864,.381,PLUM)
        f.B(0,.543,.301,2.187,.572,.065,INK)
        f.B(0,.543,.351,2.066,.491,.057,PLUM)
        f.B(0,1.014,-.471,2.496,.109,1.678,WALNUT)
        f.B(0,3.259,.132,2.491,.604,.217,GREEN)
        for sg in (-1.,1.):
            f.B(sg*1.194,1.856,.185,.131,3.42,.253,INK)
            f.B(sg*1.195,1.854,.329,.051,3.42,.059,BRONZE)
            f.B(sg*.491,2.633,.193,.038,.677,.094,WALNUT)
        f.B(0,2.279,.191,2.427,.054,.099,INK)
        bell(s,m,(X,384.926,2.633),3.509,.214)
        B(s,X,381.414,1.373,2.165,.49,2.478,INK)
        for k in range(4):
            B(s,X,381.694,.394+k*.534,2.318,.592,.083,OAK)
            for q in range(10):
                B(s,X+(q-4.5)*.211,381.724,.622+k*.534,.185,.512,.364,(PAPER,PLUM,BRONZE,GREEN)[(q+k)%4])
        if i!=1:
            for j in range(7):
                h=.228+.258*(1+sin(5*j))/2
                Q=X+(j-3)*.262
                c=(PLUM,GREEN,BRONZE)[j%3]
                B(s,Q,385.816,1.062+h*.5,.196,.471,h,c)
                for z in (.061,.12,h-.047):B(s,Q,386.056,1.065+z,.205,.019,.014,INLAY)
                B(s,Q,385.789,1.068+h,.17,.421,.012,PAPER)
            for j in range(5):
                xx=X+(j-2)*.206
                s.cyl((xx,385.234,1.15),.078,.397,*PAPER,rx(pi/2))
        else:
            B(s,X,385.713,1.119,1.326,.691,.114,IRON)
            for sg in (-1,1):
                B(s,X+sg*.501,385.73,1.535,.087,.161,.801,IRON)
                B(s,X+sg*.5,385.73,1.916,.114,.213,.066,GOLD)
                ball(s,(X+sg*.312,385.73,2.122),.051,WALNUT)
            B(s,X,385.73,1.855,1.134,.154,.111,IRON)
            B(s,X,385.73,1.385,.837,.569,.09,BRONZE)
            B(s,X,385.73,1.258,.652,.421,.14,PAPER)
            cyl(s,(X,385.73,1.769),.049,.718,IRON)
            for q in range(11):cyl(s,(X,385.73,1.462+q*.052),.06,.013,BRONZE)
            B(s,X,385.73,2.122,.62,.037,.046,INLAY)
    # Stripe-by-stripe awning, curved drop cloth over the windows.
    for j in range(23):
        xx=-295.476+(j+.5)*.327
        c=PLUM if j%3 else ('AB9071',31)
        s.box((xx,387.094,3.314),(.329,1.751,.061),*c,rx(-.276))
        B(s,xx,387.936,2.964,.327,.041,.212,c)
        for k in range(7):
            a=pi*k/7;b=pi*(k+1)/7
            m.tri((xx,387.937,2.86),(xx+.163*cos(a),387.937,2.86-.123*sin(a)),
                  (xx+.163*cos(b),387.937,2.86-.123*sin(b)),c)
    for X in (-295.404,-291.832,-288.039):
        bar(s,(X,y,2.477),(X,387.941,3.015),.036,IRON)
    B(s,-291.727,387.91,3.017,7.52,.051,.059,IRON)
    # Plain staff-side iron tie and yard pump.
    p=(-287.117,378.88,BASE)
    m.lathe(p,[(0,.188,None),(.069,.21,IRON),(.116,.166,DARK),(.633,.098,GREEN),
                (.735,.113,BRONZE),(1.106,.124,GREEN),(1.186,.135,BRONZE),(1.233,.036,DARK)],12)
    pipe(s,pt(p,0,0,.798),pt(p,.33,0,.798),.048,BRONZE)
    pipe(s,pt(p,.33,0,.798),pt(p,.337,0,.695),.047,IRON)
    pipe(s,pt(p,0,0,1.11),pt(p,.34,pi,1.37),.033,IRON)
    pipe(s,pt(p,.34,pi,1.37),pt(p,.623,pi,1.089),.029,IRON)
    ball(s,pt(p,.624,pi,1.071),.059,WALNUT)
    m.lathe(pt(p,.357,0,.0),[(0,.152,None),(.294,.194,WALNUT),(.328,.199,IRON),(.29,.159,INK),(.284,.002,DARK)],13)

def returns(s,m):
    # A retired panel for the collection time, return bin, old shutter, and small rain hood
    # are wholly on the service side. A public traverse still threads the arcade.
    f=F(s,m,-280.6,379.938,0)
    f.B(0,3.257,.577,2.549,.133,1.21,LEAD)
    for side in (-1.,1.):
        f.B(1.19*side,3.259,.52,.063,.114,1.05,IRON)
        f.L((side*1.179,2.475,.017),(side*1.179,3.233,1.061),.049,IRON)
        f.B(side*.746,1.22,.26,.061,.271,.052,BRONZE)
    bell(s,m,(-280.44,379.085,2.798),3.238,.24)
    f.B(-1.451,1.637,.019,.671,.916,.138,WALNUT)
    f.B(-1.451,1.637,.099,.599,.881,.079,GREEN)
    envelope(f,-1.451,1.748,.145,.39,PAPER)
    f.B(-1.451,1.426,.15,.402,.073,.037,IRON)
    for j in range(4):f.C(-1.451+.227*(1-2*(j%2)),1.637+.34*(1-2*(j//2)),.161,.022,.046,GOLD)
    for h in (.329,.875,1.063):f.B(1.96,h,.326,1.357,.086,.652,WALNUT)
    for u in (1.361,2.559):
        f.B(u,.599,.069,.078,.984,.136,IRON)
        f.B(u,.599,.577,.078,.984,.136,IRON)
    for u in (1.439,1.881,2.245):
        f.B(u,1.207,.311,.212,.219,.32,('AE936E',31))
        f.B(u,1.321,.311,.267,.014,.034,BRONZE)
        f.B(u,1.207,.479,.014,.219,.031,BRONZE)
    for u in (2.847,-2.046):
        f.T(u,3.943,.107,.067,7.681,IRON)
        for z in (1.168,3.027,4.731,6.011):f.T(u,z,.11,.089,.109,BRONZE)
    for j in (-2,-1,0,1,2):f.B(j*.082,.148,.562,.032,.033,.227,IRON)
    # A worked bronze foot rail and a narrow writing ledge at the collecting slot.
    f=F(s,m,-271.4,384.42)
    f.L((-1.322,.394,.41),(1.322,.394,.41),.05,BRONZE)
    for k in (-1.24,.0,1.24):f.L((k,.396,.411),(k,.14,.18),.064,IRON)
    f.B(.47,1.099,.384,.784,.058,.36,INK)
    for j in range(4):
        f.B(.47,1.131+.011*j,.411,.531,.01,.26,PAPER)
    B(s,-295.582,386.261,1.879,.387,.312,3.596,OAK)
    B(s,-287.686,386.283,1.872,.355,.372,3.684,BRICK)
    # The display shelf has visible supports beneath its outer edge.
    for X in (-295.25,-293.22,-290.581,-288.327):
        B(s,X,385.142,.575,.113,.117,.965,WALNUT)
        B(s,X,385.54,.906,.124,.866,.161,WALNUT)
    # A narrow timber seam covers the junction of the front curb with paving.
    B(s,-277.5,388.155,.128,44.88,.104,.018,SHOE)

@lru_cache(1)
def build():
    s=Shapes();m=Mesh()
    arcade(s,m);mail(s,m);rented(s,m);printer(s,m);returns(s,m)
    return s,m.pack()
def fixed(s):
    for a,b in zip(s.parts,build()[0].parts):a.extend(b)
def mesh():return build()[1]
def walks():
    def curb(x):return [(x,397.,0.),(x,391.132,.0),(x,390.98,BASE),(x,388.27,BASE)]
    return {
      'mail':curb(-276.)+[(-276.,387.67,.14),(-276.,386.59,.14),(-276.,385.48,.14)],
      'letterbox':curb(-272.676)+[(-272.676,388.37,BASE)],
      'passage':curb(-285.2)+[(-285.2,387.36,.14),(-285.2,384.46,.14),(-285.2,383.933,BASE),
           (-285.2,380.343,BASE),(-285.2,378.514,BASE),(-280.6,378.514,BASE),(-280.6,378.942,BASE)],
      'stationer':curb(-293.41)+[(-293.41,387.257,BASE),(-294.77,387.32,BASE),(-297.261,387.345,BASE)]}
if __name__=='__main__':
    s,t=build()
    print('Letter court',sum(map(len,s.parts)),len(t)//3,'triangles')
    assert np.isfinite(t).all() and all(np.isfinite(p).all() for p in s.freeze())
