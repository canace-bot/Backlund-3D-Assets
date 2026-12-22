"""River / bond: timber lighters, quayside rail, cartage ramps and sawtooth customs yards.
Warehouse sizes are stage art. Heights in m; 0 is flagstone grade, water at -4.6.
"""
from anatomy import *
from functools import lru_cache
from coal import quay
import bk_fx as crew
BLACK='292B29';IRON='454740';OXIDE='633D2F';OAK='745337';WORN='82664A';DARK='47372C'
MASON='74594B';MILL='794537';BRASS='A77744';EDGE='B4966E';SLATE='404849';PALE='A27F56'
def pitch(x):return atan2(-.18+52/270*cos(x/270),1.)
def bank(x,d,z=0.):return V([x,quay(x)-d,z])
class Bay:
    def __init__(self,s,m,x,d,a=None):
        self.s=s;self.m=m;self.origin=bank(x,d)
        self.R=zrot(pitch(x) if a is None else a)
    def p(self,x,y,z):return self.origin+self.R[:,0]*x+self.R[:,1]*y+V((.0,.0,z))
    def block(self,x,y,z,w,d,h,c=OAK,k=34,R=None):self.s.box(self.p(x,y,z),(w,d,h),c,k,self.R if R is None else self.R@R)
    def line(self,p,q,r,c=IRON,k=6,box=True):self.s.line(self.p(*p),self.p(*q),r,c,k,box)
    def rod(self,x,y,z,r,h,c=IRON,k=6,R=None):self.s.cyl(self.p(x,y,z),r,h,c,k,self.R if R is None else self.R@R)
    def panel(self,q,c,k=34):self.m.face([self.p(*v) for v in q],c,k)
    def crate(self,x,y,z,seed=0,w=1.463,d=1.154,h=1.117):
        b=self.block;col=(DARK,'8A623E','66462E','6A5541','7E5840')[seed%5]
        b(x,y,z+h*.5,w,d,h,col)
        for u in (-1,1):
            for v in (-1,1):
                b(x+u*w*.43,y+d*v*.504,z+h*.5,.098,.065,h+.018,'4B4237')
                b(x+u*w*.501,y,z+h*(.5+.401*v),.081,d+.031,.084,OAK)
            b(x+u*w*.381,y,z+h+.019,.057,d+.017,.039,IRON,32)
        if not seed%3:
            b(x+.16*w,y+.511*d,z+h*.557,w*.213,.028,.163,'A38A68',36)
            self.line((x-w*.46,y+d*.534,z+.096),(x+w*.463,y+d*.534,z+h-.112),.064,DARK,34)
    def shed(self,w,d,h,n,seed,full=True):
        b=self.block;r=self.rod;l=self.line;p=self.panel
        rng=random.Random(seed+2981);wall=rng.choice(('683C2E','5E4433','704938','604B41','704B35'))
        trim=rng.choice(('665246','84705B','847057','685043'));y=.5*d
        base=.784 if full else .461
        # Masonry plinth and trussed brick screen, with true shadow below each cantilever.
        b(0.,.0,base*.5,w,d,base,'685E4E',37)
        if seed==14:
            b(0.,-y+.17,(h+base)*.5,w-.129,.339,h-base,wall,35)
            b(0.,.0,h-.081,w-.148,d,.124,SLATE,9)
            for side in (-1,1):
                b(side*(w*.5-.19),.0,(h+base)*.5,.266,d,h-base,wall,35)
                b(side*4.678,.0,3.017,.214,d-.232,4.53,OXIDE,35)
                for yy in (-4.741,-2.382,.157,2.094,4.673):
                    b(side*3.951,yy,3.786,.244,.271,6.018,IRON,32)
                    for row in (1.052,2.491,3.921):b(side*3.057,yy,row,1.94,2.742,.168,DARK)
                    for row in (1.135,2.585):
                        from depot import reserve
                        reserve(self,side*2.973,yy,row,seed+int(yy*3.)+int(row)+int(side))
                for j in (-1,0,1):
                    x=side*(1.645+j*.974)
                    b(x,-y+.419,3.111,.811,.16,2.156,'775936' if j else '554333',4)
                    b(x,-y+.554,3.216,.892,.039,.077,IRON,6)
            for yy in (-4.617,-1.819,1.13,4.83):
                b(.0,yy,5.764,8.381,.255,.361,DARK)
                for side in (-1,1):l((side*3.81,yy,3.934),(side*2.131,yy,5.781),.103,IRON)
            for side in (-1,1):
                l((side*1.749,-1.316,5.761),(side*1.749,-1.316,3.512),.024,BLACK)
                r(side*1.749,-1.316,3.398,.181,.418,'DB9449',5)
                r(side*1.749,-1.316,3.644,.309,.155,IRON)
                b(side*1.899,5.536,2.245,.136,.163,2.798,'524031',34)
            b(.0,.05,.795,3.653,d-.111,.044,'5D4B38')
            for j in np.arange(-5.81,6.24,.356):b(.0,j,.821,3.624,.015,.009,BLACK,6)
            for sign in (-1.,1.):
                b(sign*.571,1.404,.846,.091,9.511,.063,'706657',32)
        else:
            b(0.,-.48,h*.5+.5,w-.13,d-.87,h-1.,wall,35)
        step=w/n
        for i in range(n):
            x=(i+.5)*step-.5*w
            # One of every three bays is open. Rolled doors are slatted individually.
            open_=full and (i+seed)%3==0
            if i==0:b(-w*.5+.11,y-.28,h*.5,.49,.941,h+.42,wall,35)
            b(x+.5*step-.18,y-.28,h*.5,.51,1.123,h+.31,wall,35)
            ww=step-.76
            b(x,y-.476,(h+4.17)*.5,step-.411,.941,h-4.17+.117,wall,35)
            if seed==14 and i==2:
                b(.0,y-.274,4.009,ww+.24,.242,.204,DARK)
                for side in (-1.,1.):
                    b(side*2.038,y-.224,2.44,.116,.383,3.323,BLACK,6)
                    b(side*2.042,y-.07,2.932,.221,.214,.362,'B77D44',4)
                for j in range(3):b(.0,y+.021,4.927+j*.148,ww,.264,.109,BLACK,6)
            elif open_:
                b(x,y-1.01,2.524,ww,.144,3.56,BLACK,6)
                self.crate(x-.711,y-.405,base,seed+i,w=1.119,d=.883,h=.994)
                self.crate(x+.483,y-.483,base,seed+i+2,w=1.015,d=.913,h=1.408)
            else:
                b(x,y-.318,(base+4.16)*.5,ww+.146,.198,4.183-base,DARK if seed%2 else '463F33',34)
                for j in (-1,0,1):b(x+j*ww*.47,y-.186,(base+4.16)*.5,.106,.101,4.151-base,BLACK,32)
                for j in (1.118,3.881):b(x,y-.129,j,ww,.086,.089,IRON,32)
            if h>6.:
                b(x,y+.085,h-1.233,ww,.135,1.639,'86552E' if (i+seed)%5==2 else '202A2B',4 if (i+seed)%5==2 else 38)
                b(x,y+.203,h-1.219,ww,.083,.068,BLACK,6)
                for j in range(1,6):b(x+ww*(j/6.-.5),y+.189,h-1.198,.054,.098,1.619,IRON,6)
                b(x,y+.198,h-2.114,ww+.419,.407,.156,trim,37)
            b(x,y+.07,4.275,step,.414,.255,IRON,6)
            l((x-.479*step,y+.611,3.012),(x-.479*step,y+2.337,4.469),.118,IRON)
        b(.0,y+1.021,base*.5,w+1.,2.06,base,'62513D',34)
        b(.0,y+1.224,4.673,w+.541,2.997,.145,SLATE,9,xrot(-.096))
        b(.0,y+2.623,4.45,w+.778,.263,.364,IRON,32)
        for sign in (-1.,1.):
            x=sign*w*.498
            r(x,y+.446,2.327,.096,4.531,IRON,32)
            for zz in (.511,1.927,4.101):r(x,y+.446,zz,.143,.068,BRASS,39)
            b(x,y+.613,3.201,.316,.379,.481,'C98748',4)
            b(x,y+.613,3.482,.464,.429,.093,IRON,6)
            b(x+.086*sign,.0,h*.63,.204,d*.931,.168,trim,37)
            for u in (-.426,-.1,.228,.449):
                b(x+.019*sign,d*u,h*.496,.354,.342,h+.013,wall,35)
        # North light clerestories with separate ridge, window and flashing.
        teeth=3 if d>12. else 2 if d>8.6 else 1
        for j in range(teeth):
            ah=min(3.75,d/teeth*.297)
            v0=-y+j*d/teeth;v1=-y+(j+1)*d/teeth
            X=w*.506
            p([(-X,v0,h),(X,v0,h),(X,v1,h+ah),(-X,v1,h+ah)],SLATE,9)
            b(0,v1-.047,h+.5*ah,w,.122,ah,'303838' if (seed+j)%4 else '957049',38 if (seed+j)%4 else 4)
            for sign in (-1,1):
                xx=sign*X
                p([(xx,v0,h-.071),(xx,v1,h-.071),(xx,v1,h+ah)],wall,35)
                l((xx,v0,h),(xx,v1,h+ah),.14,trim,37)
            b(0,v1,h+ah,w+.532,.371,.152,'625E53',32)
            for xx in np.arange(-w*.5+.31,w*.5,1.986):b(xx,v1+.053,h+.481*ah,.093,.186,ah,IRON,6)
        if seed%3:
            xx=w*.314*(1 if seed%2 else -1.)
            r(xx,-y*.472,h+2.11,.371,6.61,'663E32',35)
            r(xx,-y*.472,h+5.277,.479,.271,IRON)
        return base
    def ramp(self,x,y,w,z,length,right=1):
        # Smooth carriage gradient; a separate stepped running board follows the outer edge.
        q=self.block
        a=atan2(z,length)
        q(x,y+length*.5,z*.5-.043,w,math.hypot(z,length),.126,'6D5441',34,xrot(-a))
        for sg in (-1.,1.):
            dx=x+(w*.498+.034)*sg
            self.line((dx,y,z-.011),(dx,y+length,.0),.147,IRON)
            if right==sg:
                self.line((dx,y,z+.962),(dx,y+length,.967),.043,'554736',32)
                for u in np.linspace(.0,1.,5):
                    self.rod(dx,y+length*u,z*(1-u)+.478,.039,1.013,IRON,6)
        for j in range(1,int(length/.491)):
            u=j*.491/length
            q(x,y+length*u,z*(1-u)+.029,w-.066,.071,.027,'534638',34,xrot(-a))
    def coal(self,w,d):
        b=self.block;L=self.line
        for j in range(4):
            u=w*(j/4.-.5)
            b(u,0.,1.24,.241,d,2.579,'574B3A')
            L((u,d*.41,.0),(u,d*.527,2.52),.157)
        b(0.,d*.483,1.016,w,.271,2.113,'564638')
        b(.5*w,.0,1.111,.218,d,2.241,'574B3A')
        rng=random.Random(981)
        for i in range(4):
            x=((i+.5)*.25-.5)*w
            for j in range(6):
                p=self.p(x+rng.uniform(-.32,.32)*w/4.,rng.uniform(-.281,.317)*d,1.318+rng.uniform(-.15,1.17))
                self.s.sphere(p,(w*.092,d*.128,rng.uniform(.741,1.236)),rng.choice(('292930','333234','414043')),8,self.R@zrot(j*1.627),low=True)
    def timber(self,k):
        for h in range(4-k%3):
            for j in range(6-h):
                self.rod(.0,(j-2.5+h*.5)*.569,.319+h*.503,.284,8.611+.41*cos(j*.914+k),('73583B','745E49','58402E')[(h+j)%3],34,yrot(.5*pi))
        for x in (-2.832,2.863):self.block(x,0.,.07,.474,4.672,.145,DARK)
    def lighter(self,w,d,seq):
        b=self.block;L=self.line;M=self.panel;r=self.rod
        # Waterline is -4.6. Inset stern, thick belting, raked bow, iron guide cleats.
        h=-3.473
        n=19;X=w*.5
        for i in range(-1,2,2):
            for j in range(n):
                def p(k,height):
                    v=k/n*2.-1.;factor=(1.-.259*abs(v)**5)
                    shrink=.84+.159*(height+5.21)/2.
                    return (X*v*shrink,d*i*.5*factor*shrink,height)
                M([p(j,-5.33),p(j+1,-5.33),p(j+1,h),p(j,h)],'49392D',34)
                L(p(j,h),p(j+1,h),.161,'664836',34)
                if j%2==0:L(p(j,h-.817),p(j,h+.071),.081,BLACK)
            b(X*i*.983,0.,h-.667,.136,d*.779,1.491,'503932')
        b(.0,.0,h-.395,w*.903,d*.819,.179,DARK)
        for q in (-1.,1.):
            x=X*.61*q
            for y in (-1.74,.0,1.74):
                self.crate(x,y,h-.308,seq*3+int(y),w=2.541,d=1.553,h=1.662 if q==1 else 1.018)
            L((X*.728*q,-d*.375,h+.2),(X*.93*q,-11.751,.216),.061,'624833',34,False)
            r(X*.923*q,-11.716,.257,.151,.557,IRON)
            r(X*.728*q,-d*.375,h-.131,.103,.681,IRON)
        b(-X*.774,.0,h+.971,3.461,4.59,1.867,'724734')
        b(-X*.774,.0,h+1.997,3.868,5.021,.213,IRON,32)
        b(-X*.774,2.293,h+1.156,2.317,.147,.731,'A4824B',4)
        r(-X*.814,-.416,h+2.734,.14,1.564,BLACK)
        r(X*.808,1.56,h+1.219,.049,2.777,BRASS,39)
        r(X*.808,1.56,h+2.602,.142,.282,'F6C57F',4)

# COASTAL INVENTORY. A little displacement in the shipyard grid comes from river tangent, not from random rotation.
SHEDS=[(566.,20.,31.,11.,7.41,6,2),(602.,17.,32.,8.,6.65,6,4),(632.,18.,19.,8.,8.74,4,7),
       (672.,13.68,23.,7.1,6.88,5,8),(705.,24.,21.14,13.,9.41,4,11),(735.,23.,28.11,10.,9.16,6,12),
       (791.,49.05,24.,12.55,9.61,5,14),(817.,49.05,21.,11.78,10.17,4,17),(840.,48.55,18.,12.,7.803,4,19),
       (871.,25.,29.,10.28,7.641,6,21),(907.,17.201,19.,10.01,8.751,5,24),
       (881.,52.,45.807,17.814,9.761,10,27)]
def freight(s,m):
    for x,d,w,dd,h,n,k in SHEDS:
        q=Bay(s,m,x,d);hi=q.shed(w,dd,h,n,k)
        if k not in (8,14,17,19,21,24):q.ramp(-.26*w,.5*dd+2.047,2.911,hi,4.921)
        if k in (14,17,19):
            q.ramp(.0 if k==14 else .115*w,.5*dd+2.047,2.452,hi,4.111)
            for u in range(3):
                q.crate(-w*.362+u*1.731,dd*.5+1.054,hi,k+u,h=.988)
            q.block(0.,-dd*.55,h*.49,w*.96,.33,.421,IRON,6)
            q.rod(0.,-dd*.62,h*.56,.66,h*1.12,'703F2F',35)
            q.rod(0.,-dd*.62,h*1.18,.829,.431,IRON)
    for x,d in [(563.,34.),(591.,30.),(623.,31.),(703.,40.),(760.,56.),(795.,66.),(910.,40.)]:
        Bay(s,m,x,d).coal(14.1,6.723)
    for i,(x,d) in enumerate([(551.,9.1),(585.,5.7),(619.,6.2),(635.,6.1),(646.,10.31),(695.,11.),(713.,8.),(763.,6.),(901.,7.385),(892.,24.)]):
        Bay(s,m,x,d).timber(i)
    # Lighters sit at tide level and meet the free end of each animated hoist, not the steamer fairway.
    for j,x in enumerate((735.,805.,878.)):
        Bay(s,m,x,-12.).lighter((25.881,27.01,21.6)[j],7.056,j)
    Bay(s,m,772.5,-8.2).lighter(16.881,5.467,0)
    for x in (692.,901.):
        Bay(s,m,x,-7.6).lighter(16.161,5.198,1)
    # Drained aprons follow the retaining wall; exclude the existing ledger hut and porter lane.
    for x0,x1,left,right in [(541.,720.,.51,8.05),(720.,925.,.532,10.198),(692.,762.,8.06,29.),(766.,904.,29.11,45.59),(850.,917.,10.207,29.01)]:
        for a in np.arange(x0,x1-.02,5.91):
            b=min(x1,a+5.91)
            m.face([bank(a,right,.026),bank(b,right,.026),bank(b,left,.026),bank(a,left,.026)],'514537',44)
    # Freight rail: light timber tie and cast freight rail on the continuous paved approach.
    q=Bay(s,m,814.,33.841)
    for sign in (-1,1):
        q.block(0.,sign*.659,.057,74.,.083,.096,IRON,6)
        q.block(0.,sign*.659,.12,74.,.112,.039,'786F61',32)
        for u in (-36.8,36.8):q.block(u,sign*.656,.334,.29,.19,.563,DARK)
    for k in range(111):
        xx=-36.22+k*.659
        q.block(xx,0,.043,.18,1.833,.046,DARK)
        for sign in (-1.,1.):q.block(xx,sign*.641,.096,.213,.273,.082,BLACK,32)
    # Yard entry gantry. Segment lengths deliberately end before the apron corner and main stairs.
    for x,h in [(26.88,5.321)]:
        for sign in [-1.,1.]:
            q.block(x,sign*2.184,h*.5,.258,.287,h,IRON,6)
            q.block(x,sign*2.184,.391,.611,.645,.782,OXIDE,35)
            q.line((x,sign*2.184,h-1.277),(x,sign*.88,h),.093,IRON)
            q.block(x,sign*2.184,h-.612,.485,.381,.597,'AA7941',4)
        q.block(x,0.,h,.422,5.023,.307,IRON,6)
        q.block(x,0.,h+.237,.519,5.069,.113,'695040',34)
    from depot import yard
    yard(s,m)
    from ratchet import tower
    tower(s,m)
    # Continuous timber wharf underface, utility scuppers and approach lights.
    for i,x in enumerate(np.arange(530.,922.,5.61)):
        k=Bay(s,m,x,.0)
        k.rod(.0,.112,-1.902,.211,4.912,'43362B',34)
        k.block(.0,.177,-2.696,5.894,.234,.422,'40332C',34)
        for z in (-.116,-.676,-2.464):k.rod(0.,.112,z,.251,.144,BLACK)
        if i%4==1:
            k.rod(.0,-.211,2.621,.087,5.22,'392E2F',32)
            k.block(.0,-.214,5.311,.419,.413,.618,'F5C786',5)
            k.block(.0,-.214,5.713,.596,.541,.155,BLACK,6)
            k.rod(.0,-.211,.86,.176,1.72,IRON,32)
        if i%3==1:
            k.rod(-2.661,.136,-1.009,.401,.443,'524334',8,xrot(.5*pi))
            k.rod(-2.661,.383,-1.009,.275,.104,'191B1B',6,xrot(.5*pi))
@lru_cache(1)
def data():
    s=Shapes();m=Skin();freight(s,m)
    return s.freeze(),m.packed()
def lights():
    q=Bay(None,None,791.,49.05)
    return [(*q.p(sign*1.705,-1.327,3.344),1.795,1.038,.581,6.564) for sign in (-1.,1.)]+[(*q.p(sign*2.271,7.911,3.351),1.494,.853,.396,5.412) for sign in (-1.,1.)]
def fixed(s):
    for a,b in zip(s.parts,data()[0]):a.extend(b)
def mesh():return data()[1]
def station(u,v,z=0.):return tuple(Bay(None,None,814.,33.841).p(u,v,z))
def bridge_walk():
    # Connect to the established shift lane behind the weighing room. 1.31 m circulation south of trolley rails.
    q=Bay(None,None,791.,49.05);depth=12.55
    y=.5*depth+2.047;start=.0
    pts=[bank(777.63,19.44,0.),bank(772.65,19.46,.0),bank(772.17,30.25,.026),bank(772.18,38.,.026),
         V(station(-40.,-3.077,.026)),V(station(-28.16,-3.088,.026)),q.p(start-1.328,y+4.778,.026),q.p(start-.133,y+4.687,.026),q.p(start,y+4.212,.026)]
    for h in np.linspace(1.,0.,12):pts.append(q.p(start,y+4.111*h,.784*(1.-h)+.022))
    pts.append(q.p(start,y-.854,.784))
    return pts
def walks():return {'wharf backing ramp':bridge_walk()}
def deck(t):
    # Loaded hand trolley slows at the bonded loading bay and remains between buffers.
    a=min(1.,max(0.,(t-57.)/45.))
    return -22.+43.*a*a*(3.-2.*a),43.*6.*a*(1.-a)/45.
def actor(t):
    x,v=deck(t)
    return station(x-2.242,.0,.063)
@lru_cache(1)
def active(t):
    s=Shapes();m=Skin();q=Bay(s,m,814.,33.841)
    b=q.block;L=q.line
    from ratchet import hook
    hook(s,m,t)
    x,speed=deck(t)
    b(x,0,.793,3.264,1.745,.144,OAK)
    for y in (-.67,.67):
        b(x,y,.671,3.473,.115,.228,BLACK,6)
    for u in (-1.18,1.18):
        q.rod(x+u,0,.421,.068,1.679,IRON,32,xrot(.5*pi))
        for y in (-.659,.659):
            q.rod(x+u,y,.421,.281,.113,IRON,32,xrot(.5*pi))
            for sgn in (-.053,.053):q.rod(x+u,y+sgn,.421,.310,.029,BLACK,6,xrot(.5*pi))
            for angle in np.arange(4)*pi*.25-x/.281:
                w=.206*cos(angle);z=.206*sin(angle)
                L((x+u-w,y+np.sign(y)*.081,.421-z),(x+u+w,y+np.sign(y)*.081,.421+z),.037,'7F5F3D',39)
    for v in (-.274,.274):L((x-1.501,v,.874),(x-1.872,v,1.347),.038,IRON)
    L((x-1.872,-.52,1.347),(x-1.872,.52,1.347),.047,OAK,34)
    for j in (-1.,1.):q.crate(x+j*.727,.0,.882,3+int(j),1.244,1.31,.881)
    # The barrowman leans into the tow rail; hands constrain to the horizontal bar.
    origin=V([x-2.242,.0,.063]);coat='5F4832';cap='42382C';clog='272824';cloth='4D4336';skin='996D54'
    def T(u,v,z):return origin+V([u,v,z])
    step=(x+20.)/1.365
    f=step%1.;swing=.023*math.cos(2*pi*f)*min(1.,speed)
    def oval(p,r,c,mat=11):
        s.sphere(q.p(*p),r,c,mat,q.R,low=False)
    tor=T(.063,0,1.195+swing)
    oval(tor,(.144,.225,.251),coat)
    oval(T(.032,0,.977+swing),(.132,.213,.178),cloth)
    oval(T(.176,0,1.531+swing),(.129,.109,.137),skin)
    oval(T(.156,0,1.631+swing),(.128,.118,.084),cap)
    oval(T(.236,0,1.653+swing),(.15,.124,.031),cap)
    for v in (-1.,1.):
        a=T(.119,.185*v,1.324+swing);k=T(.182,.239*v,1.091+swing);h=V([x-1.871,.219*v,1.347])
        L(a,k,.081,coat,11,False);L(k,h,.066,coat,11,False)
        oval(a,(.096,.089,.085),coat);oval(k,(.084,.078,.077),coat);oval(h,(.052,.051,.059),skin)
        f=(step+.5*(v<0))%1.
        xi=1.365*(.25-f if f<.5 else .25-f+(.5-.5*cos(tau*(f-.5))))
        dz=.134*max(0.,sin((f-.5)*tau))
        toe=T(xi,.102*v,.082+dz);knee=T(.072+.39*xi+.77*dz,.116*v,.481+.48*dz);hip=T(.0,.094*v,.901+swing)
        L(hip,knee,.096,cloth,11,False);L(knee,toe,.078,cloth,11,False)
        oval(knee,(.108,.087,.108),cloth);oval(toe,(.149,.092,.079),clog)
    return s.freeze(),m.packed()
def moving(s,t):
    for a,b in zip(s.parts,active(t)[0]):a.extend(b)
def move_mesh(t):return active(t)[1]

