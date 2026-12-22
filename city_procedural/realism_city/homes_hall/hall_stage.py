"""Empress Borough | Earl Hall's residence.
Two independently traversable approaches share a dining room. Text references:
WebNovel / Lord of Mysteries, chapters 449 and 254, first public paragraphs.
Address, dimensions, household circulation, furniture and art are imagined.
Independent geometry. No character, named sign, stock image or game assets.
"""
from pathlib import Path
import sys
BASE=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(BASE/'edit'));sys.path.insert(0,str(BASE/'realism_city'/'homes_minsk'))
from coal import Shapes,np,pi,tau,cos,sin,V,atan2,sqrt,lru_cache,random
from bk_arch import Face,Mesh,box,bar,pipe,ball,cyl,pt,rz,rx,ry,Z
from bk_minsk_r import (B,F,oval,inset,pad,loop,arc,tube,ribbon,tone,shrub,smooth,window,pane,
    weather_wall,downpipe,glass,IRON,COAL,DARK,INK,PINE,CREAM,TILE,BRICK,CLAY,SLAB,SETTS,
    MUD,WOOD,WALNUT,LIME,OAK,VELVET,GOLD,BRIGHT,DULLGOLD,BONE,PAPER,ZINC)
import bk_queen as prior
X,Y=-401.,343.;WORLD=V((X,Y,0.))
FAMILY=1.445;TRADES=.401;APRON=.095;YARD=.097
SHELL=('B7A993',37);IVORY=('D1C1A6',37);BUFF=('AB987B',37);ASH=('8A7B6D',37)
FREESTONE=('887765',0);MALT=('87614E',35);SAND=('A98269',35);HONEY=('795C49',35)
SLATE=('3D444B',9);BRONZE=('85654A',39);SILVER=('A4A69F',32);COBALT=('455967',14)
CYPRESS=('283930',34);SATIN=('482929',34);GILT=('C69F5A',39);ANTIQUE=('8C703F',39)
PANEL=('62402C',34);LAKE=('4F615D',31);SILK=('AD9B7E',31);GARNET=('593336',31)
RED=('722635',31);OYSTER=('D4C5A2',31);WAX=('DECBA1',14);INKBLUE=('304850',34)
LIGHT=('B58C55',4);LIT=('EAB365',4);VERDANT=('4D543D',31);FELT=('45604D',31)
PAVING=('9D9482',24);PATH=('978873',37);CINDER=('6F6558',19)
def panel(f,u,z,d,w,h,c=PANEL,k=.051):
    f.B(u,z,d,w,h,.076,tone(c,.731))
    inset(f,u,z,d+.061,w-.071,h-.066,c,.038,.033)
    for s in (-1,1):
        f.B(u+s*(w*.5-.054),z,d+.061,k,h-.09,.066,tone(c,1.19))
        f.B(u,z+s*(h*.5-.051),d+.061,w-.089,k,.069,tone(c,1.16))
def torch(s,m,p,k=1.,c=LIGHT):
    # Octagonal carriage light on stone posts and wrought brackets.
    p=V(p)
    m.lathe(p,[(h*k,r*k,C) for h,r,C in [(0.,.197,None),(.118,.159,BRONZE),(.164,.251,IRON),(.22,.223,BRONZE),
          (.662,.267,c),(.711,.308,IRON),(.764,.268,IRON),(.907,.081,IRON),(.953,.06,GILT)]],8,pi/8)
    for i in range(8):
        a=i*pi/4+pi/8;pipe(s,pt(p,.22*k,a,.21*k),pt(p,.277*k,a,.669*k),.012*k,IRON)
    ball(s,p+.995*k*Z,.053*k,GILT)
def pendant(s,m,p,top,r=.672,count=6):
    x,y,z=p
    pipe(s,(x,y,z),(x,y,top),.027,BRONZE)
    for h in (z+.15,z+.24,top-.117):cyl(s,(x,y,h),.079,.066,GOLD)
    cyl(s,(x,y,top-.079),.252,.053,BRONZE)
    cyl(s,(x,y,top-.019),.336,.051,WOOD)
    m.lathe(p,[(-.208,.012,None),(-.129,.108,GOLD),(.04,.112,BRONZE),(.128,.06,GILT)],14)
    for j in range(count):
        a=j*tau/count;pts=[]
        for v in np.linspace(0,1,9):
            q=pt(p,r*(.053+.94*v),a,-.215*sin(pi*v)+.107*v)
            pts.append(q)
        tube(s,pts,.021,GOLD)
        q=V(pts[-1]);cyl(s,q,.123,.036,BRONZE)
        m.lathe(q,[(.013,.066,None),(.058,.093,GILT),(.073,.161,BRONZE),
                   (.231,.097,LIGHT),(.236,.089,GOLD),(.237,.012,LIT)],14)
        oval(s,V(pts[5])-.113*Z,(.036,.035,.116),('97794D',38))
def hedges(s,m,x,y,w,d,h,seed):
    # Slightly uneven clipped boxwood, with a bare margin retained around the path.
    rng=random.Random(seed)
    B(s,x,y,.119,w+.209,d+.228,.231,ASH)
    B(s,x,y,.217,w+.044,d+.087,.098,MUD)
    B(s,x,y,(h+.051)*.5,w-.15,d-.15,h-.153,VERDANT)
    for sg in (-1,1):
        for j in range(int(w*4.1)):
            u=x+rng.uniform(-.494,.494)*w
            p=(u,y+sg*(d*.461+rng.uniform(-.096,.059)),h+rng.uniform(-.138,-.057))
            oval(s,p,(.27,.221,.156),rng.choice([VERDANT,FELT,('3D4833',31),('46503A',31)]),u)
    for j in range(int(w*7.2)):
        u=x+rng.uniform(-w*.499,w*.499)
        p=V((u,y+rng.uniform(-d*.48,d*.486),h+rng.uniform(-.03,.033)))
        a=rng.uniform(0,tau);k=V((cos(a),sin(a),0))*rng.uniform(.026,.101)
        m.tri(p-k,p+V((0,.018,.046)),p+k,rng.choice([VERDANT,('727044',31),('38482C',31)]))
def drytree(s,m,p,h,seed):
    rng=random.Random(seed)
    def grow(p,h,u,level):
        mid=p+u*h*.467+V((rng.uniform(-.047,.056)*h,0.,h*.034))
        q=p+u*h
        r=.012+.047*h
        pipe(s,p,mid,r,PANEL);pipe(s,mid,q,r*.66,TWIG)
        if level<=0:return
        for j in range(3 if level>1 else 2):
            a=rng.uniform(-.346,.417)+j*2.391+level*1.57
            v=u*.28+V((cos(a)*.579,sin(a)*.579,rng.uniform(.276,.991)))
            grow(mid if j==0 else q,h*rng.uniform(.532,.728),v/np.linalg.norm(v),level-1)
    grow(V(p),h*.374,V((.086,.044,.99)),4)
TWIG=('473932',33)
def grounds(s,m):
    # Frost-dulled winter lawn, wide gravel sweep, screened delivery path.
    B(s,-1.902,9.349,.021,111.281,67.998,.054,('53614E',31))
    B(s,0,-15.826,.067,10.641,18.23,.056,PAVING)
    B(s,5.93,-11.274,.063,45.121,8.933,.052,PAVING)
    B(s,0,-23.168,.051,7.673,3.643,.088,PATH)
    B(s,41.02,-13.591,.06,4.033,22.68,.074,CINDER)
    B(s,39.668,-6.671,.063,15.863,6.394,.064,CINDER)
    B(s,49.633,11.174,.044,6.972,46.655,.072,CINDER)
    B(s,25.42,31.22,.041,49.92,8.764,.076,CINDER)
    B(s,-23.43,29.063,.067,45.061,4.958,.077,PATH)
    B(s,-41.01,2.054,.045,21.19,3.17,.076,PATH)
    for i,(x,y,w,d,h) in enumerate([(-27.312,-19.579,39.,2.636,.933),(-27.01,-9.084,18.236,2.832,.716),
            (-39.072,-4.81,22.743,1.468,.643),(16.106,-19.73,17.387,1.754,.984),(17.627,-6.153,12.041,1.372,.629)]):
        hedges(s,m,x,y,w,d,h,8102+i*219)
    for i,(x,y,h) in enumerate(((-42.572,-15.571,11.17),(-24.47,-19.006,9.84),(-9.21,-18.977,6.352),
        (20.449,-19.856,11.662),(30.682,-7.188,11.47),(-48.05,10.482,12.541),(-18.531,36.411,13.739),
        (36.826,37.842,8.926),(44.416,-21.244,8.161))):
        drytree(s,m,(x,y,.111),h,i*349+441)
    for sg in (-1,1):
        x=sg*4.486
        B(s,x,-18.176,.198,.451,8.743,.215,ASH)
        for j in range(17):B(s,x,-22.14+.486*j,.316,.452,.473,.076,EDGE)
        hedges(s,m,x,-17.981,.739,7.91,.837,921+sg)
    # Turning radius is legible in the apron, the grooves stop before the formal steps.
    for r in (4.688,4.727,6.584,6.629):
        for j in range(17):
            a=pi*.981-j*.079;b=a-.079
            bar(s,pt((7.989,-14.339,.098),r,a),pt((7.989,-14.339,.098),r,b),.027,('796B5C',24),.006)
    for x in (35.129,46.186):
        B(s,x,-15.02,.801,.322,17.239,1.602,HONEY)
        B(s,x,-15.02,1.654,.469,17.364,.143,SHELL)
    for x in (37.897,44.413):
        for j in range(12):B(s,x,-22.332+1.251*j,.094,.257,1.226,.058,SLAB)
    for x in (37.862,44.286):
        for j in range(5):
            u=x+.129*sin(j*2.397)
            B(s,u,-20.826+j*1.707,.101,.348,.281,.031,DARK)
            for k in range(6):B(s,u+(k-2.5)*.054,-20.826+j*1.707,.121,.021,.294,.027,IRON)
EDGE=('C5B292',37)
def approach(s,m):
    # Nine cut-stone risers, broad terrace and paired turning rails.
    for i in range(9):
        h=APRON+.15*(i+1);y=-6.988+.349*(i+.5)
        B(s,0,y,h*.5,6.613,.351,h,ASH)
        pad(m,(0,y-.009,h-.039),6.749,.371,.078,SHELL,.013)
    B(s,-.38,-1.742,.675,46.501,4.22,1.351,BUFF)
    B(s,-.38,-1.751,1.37,46.548,4.199,.15,SHELL)
    for sg in (-1,1):
        x=sg*3.138
        prior.ballustrade(s,(x,-6.794,.257),(x,-3.827,FAMILY))
        prior.ballustrade(s,(x,-3.731,FAMILY),(sg*20.834,-3.731,FAMILY))
        torch(s,m,(x,-6.818,1.565),.693)
        x=sg*2.852
        for u in (0.,-.741*sg):
            p=V((x+u,-2.264,FAMILY))
            m.lathe(p,[(0.,.357,None),(.116,.39,ASH),(.209,.344,LIME),(.276,.299,SHELL),
                (.348,.271,IVORY),(.431,.254,SHELL),(4.383,.214,IVORY),(4.461,.269,SHELL),
                (4.524,.307,IVORY),(4.647,.327,ASH),(4.72,.392,LIME)],22)
            for i in range(10):
                a=tau*i/10
                pipe(s,pt(p,.247,a,.418),pt(p,.214,a,4.387),.014,SHELL)
            B(s,x+u,-2.264,6.201,.858,.827,.17,IVORY)
    B(s,0,-1.119,6.437,7.347,3.761,.34,SHELL)
    B(s,0,-1.163,6.682,7.713,3.743,.152,EDGE)
    B(s,0,-1.197,6.831,7.792,3.863,.12,SLATE)
    pendant(s,m,(0,-1.692,5.269),6.261,.368,4)
    # The open entrance has bronze plates and worn rails; no literal family crest.
    f=F(s,m,0,0,0,FAMILY)
    for side in (-1,1):
        f.B(side*1.493,1.889,.018,.319,3.847,.666,SHELL)
        f.B(side*1.369,1.845,.204,.137,3.771,.371,PANEL)
        f.B(side*1.576,1.998,.367,.091,3.871,.111,IVORY)
        f.B(side*1.443,.296,.182,.471,.626,.599,ASH)
        q=V((1.316*side,.062,FAMILY));a=-side*1.291
        leaf=Face(s,m,q+rz(a)@V((-.649*side,0,0)),a)
        leaf.B(0,1.744,.002,1.283,3.456,.097,CYPRESS)
        for sign in (-1,1):
            g=Face(s,m,leaf.p,a+pi*(sign<0))
            for z,h in ((.683,.957),(1.544,.521),(2.617,1.336)):
                panel(g,0,z,.069,1.118,h,CYPRESS,.036)
            u=-side*sign*.441
            g.B(u,1.168,.15,.164,.588,.023,BRONZE)
            g.C(u,1.299,.207,.061,.131,GOLD)
            g.B(u*.816,1.31,.275,.24,.041,.036,BRIGHT)
            g.C(0,2.701,.182,.101,.138,DULLGOLD)
            g.ring(0,2.539,.264,.163,.038,GOLD,18)
        for h in (.364,1.196,2.417,3.211):
            f.T(side*1.311,h,-.054,.031,.184,GILT)
    f.B(0,3.536,.103,2.774,.134,.318,PANEL)
    f.B(0,3.881,.017,2.834,.556,.241,LIGHT)
    f.B(0,4.243,.19,3.529,.213,.721,ASH)
    for i in range(-5,6):f.B(i*.24,3.882,.203,.024,.544,.032,DULLGOLD)
def attic(s,m,x,y,w,d,z,r):
    top=.249*min(w,d)
    for j in range(4):
        a,b=(w,d) if not j%2 else (d,w)
        f=F(s,m,x,y,j*pi*.5)
        def P(u,t):return f.P((a*.5-top*t)*u,z+t*r,b*.5-top*t)
        m.q(P(-1,0),P(1,0),P(1,1),P(-1,1),SLATE)
        count=max(5,round(a/1.661))
        for k in range(count+1):
            u=2*k/count-1
            bar(s,P(u,0),P(u,1),.061,ZINC)
        for k in range(max(1,int(a/6.431))):
            if min(w,d)<11.:continue
            u=(k-(int(a/6.431)-1)*.5)*5.639
            g=f.sub(u,z+.169,b*.5-.54)
            g.B(0,1.037,-1.338,1.931,2.063,2.917,SLATE)
            pane(g,0,1.003,1.294,1.657,0,k+j,k==1,False,CYPRESS)
            g.B(0,2.199,-1.237,2.278,.219,3.553,ZINC)
            for sign in (-1,1):g.B(sign*.823,1.117,.193,.267,1.972,.314,SLATE)
    B(s,x,y,z+r,w-1.974*top,d-1.974*top,.164,SLATE)
def columns(s,m):
    # The ground floor is a wall-and-opening system, not a solid with a room mural.
    windows=[(-20.173,3.157),(-15.845,3.033),(-10.811,2.973),(-6.377,3.298),
             (0,2.938),(5.464,2.877),(9.681,3.183),(14.112,3.188),(19.416,3.023)]
    prev=-23.42
    for i,(x,w) in enumerate(windows):
        a=x-w*.5;b=x+w*.5
        B(s,(a+prev)*.5,.18,3.152,a-prev,.687,6.303,SHELL)
        if i!=4:
            B(s,x,.168,1.124,w+.019,.734,2.247,SHELL)
            B(s,x,.162,5.901,w+.029,.754,.836,SHELL)
            f=F(s,m,x,-.238)
            pane(f,0,3.902,w-.051,3.369,0,12+i,i in (0,6,8),True,INKBLUE)
            for sign in (-1,1):
                f.B(sign*(w*.5+.096),3.902,.051,.234,3.651,.494,IVORY)
                f.B(sign*w*.451,3.911,-.404,.179,3.461,.799,IVORY)
                f.B(sign*w*.431,3.916,-.791,.097,3.423,.087,PANEL)
            for z,h,c in [(2.143,.206,ASH),(2.256,.043,EDGE),(5.634,.214,ASH),(5.817,.126,IVORY)]:
                f.B(0,z,-.289,w+.673,h,1.203,c)
            # Interior velvet: deeper return shadow in the warm, sealed rooms.
            if i not in (0,1,8):
                for sign in (-1.,1.):
                    prevrow=[]
                    for k in range(18):
                        r=k/17;row=[]
                        for q in range(21):
                            v=q/20
                            u=w*.511-v*(.34+.576*(2*r-1)**2)
                            row.append(f.P(sign*u,5.986-r*4.374+.019*sin(q)*r,-.941-.083*cos(6*pi*v)-.046*r))
                        if prevrow:ribbon(m,prevrow,row,GILT if k in (10,16) else GARNET)
                        prevrow=row
        else:
            B(s,0,.056,6.094,3.316,.654,.495,BUFF)
        prev=b
    B(s,(prev+22.531)*.5,.174,3.151,22.53-prev,.701,6.31,SHELL)
    # North returns, long side walls, principal floor, second storey and roof.
    B(s,-.444,11.075,.691,45.952,22.32,1.378,ASH)
    B(s,-.444,11.151,1.402,45.952,22.219,.086,PANEL)
    B(s,-.444,11.163,6.392,45.952,22.343,.331,('C1B597',31))
    B(s,-.444,11.101,11.283,45.952,22.317,9.638,('B69977',3))
    B(s,-.444,21.983,3.739,45.946,.539,5.122,HONEY)
    B(s,-23.209,11.114,3.718,.433,22.29,5.15,SHELL)
    for a,b in ((0.,5.346),(7.917,22.259)):
        B(s,22.183,(a+b)*.5,3.708,.519,b-a,5.217,BUFF)
    B(s,22.183,6.631,5.299,.52,2.719,2.214,BUFF)
    for j in range(4):
        a,b=(45.952,22.318) if j%2==0 else (22.318,45.952)
        f=F(s,m,-.444,11.101,j*pi*.5)
        f=f.sub(0,0,b*.5)
        cnt=11 if j%2==0 else 5
        for i in range(cnt):
            q=a*((i+.5)/cnt-.5)
            for k in range(2):
                window(f,q,8.934+k*4.569,1.911 if not k else 1.561,2.873 if not k else 2.081,i*9+j+k,(i+j*3+k)%5==2,False,CYPRESS)
            if j in (2,3):window(f,q,3.911,1.93,2.911,i+6,False)
        for z,h,w,c in [(6.363,.311,.774,BUFF),(6.641,.129,.983,IVORY),
                          (11.302,.153,.416,ASH),(15.702,.314,.883,ASH),(16.001,.219,1.171,IVORY)]:
            f.B(0,z,.142,a+.534,h,w,c)
        for i in range(cnt*4):f.B((i-cnt*2+.5)*a/(4*cnt),15.417,.334,.277,.328,.399,BUFF)
        for k in (-1,1):
            for i in range(22):
                f.B(k*(a*.5-.418),1.673+i*.644,.156,1.028 if i%2 else .784,.617,.494,IVORY if i%5==0 else BUFF)
    attic(s,m,-.444,11.101,46.894,23.163,16.14,5.149)
    for x,y in ((-18.823,7.852),(-8.094,9.362),(10.278,16.464),(18.029,10.72)):
        B(s,x,y,19.811,1.979,1.352,6.147,MALT)
        B(s,x,y,22.819,2.263,1.627,.31,BUFF)
        for u in (-.547,0,.547):
            cyl(s,(x+u,y,23.519),.166,1.24,CLAY)
            cyl(s,(x+u,y,24.121),.222,.137,HONEY)
    for x in (-18.064,17.068):
        # A pair of restrained shallow garden projections. No turret or domed finials.
        B(s,x,-.264,11.136,7.679,.96,9.192,BUFF)
        for z in (8.796,13.216):
            f=F(s,m,x,-.772)
            for d in (-2.352,0,2.352):window(f,d,z,1.314,2.392,17,False)
        for v in (-1,1):B(s,x+v*3.618,-.521,8.636,.481,1.274,13.772,SHELL)
        B(s,x,-.777,15.849,8.206,1.18,.613,IVORY)
    # Recessed central pediment with a shut blind oculus.
    f=F(s,m,0,-.659)
    f.B(0,6.841,.938,7.973,.163,3.466,SLATE)
    f.m.tri(f.P(-4.038,6.882,2.385),f.P(4.038,6.882,2.385),f.P(0,8.832,2.385),BUFF)
    for sg in (-1,1):
        f.L((sg*4.149,6.849,2.381),(0.,8.892,2.381),.234,IVORY)
        f.m.q(f.P(sg*4.054,6.919,2.331),f.P(0,8.831,2.331),f.P(0,8.831,-.518),f.P(sg*4.054,6.919,-.518),SLATE)
        f.L((sg*3.579,7.083,2.453),(0,8.721,2.453),.071,ASH)
    f.C(0,7.623,2.425,.403,.193,INKBLUE)
    f.ring(0,7.623,2.534,.414,.067,SHELL,24)
    for k in range(8):
        a=tau*k/8;f.L((0,7.621,2.568),(.36*cos(a),7.62+.36*sin(a),2.568),.019,GILT)
def portal(f,x,width,z=FAMILY,h=3.45,rich=True):
    # Thick turned jambs stop at the floor and leave the centre actually passable.
    w=width*.5
    for sg in (-1,1):
        for u,b,H,c in ((.0,.206,h+.23,PANEL),(.137,.149,h+.13,BUFF if rich else WOOD),
                       (.193,.049,h+.17,BRONZE)):
            f.B(x+sg*(w+u),z+H*.5,.051,b,H,.477 if u==0 else .38,c)
        f.B(x+sg*(w+.052),z+.184,.071,.356,.368,.521,ASH)
        f.B(x+sg*(w+.079),z+h-.084,.091,.317,.127,.501,OAK)
    f.B(x,z+h+.107,.077,width+.841,.24,.573,WALNUT)
    f.B(x,z+h+.253,.084,width+1.006,.071,.619,GILT if rich else OAK)
def trim(f,w,y0,y1,c=LAKE):
    mid=.5*(y0+y1);a=y1-y0
    f.B(mid,3.827,.013,a,4.764,.214,c)
    f.B(mid,2.048,.127,a,1.198,.123,WALNUT)
    for z,h,base in ((1.527,.173,WOOD),(2.561,.059,BRONZE),(2.641,.082,OAK),(5.961,.147,IVORY),(6.123,.184,SHELL)):
        f.B(mid,z,.216,a+.017,h,.134,base)
    for i in range(max(1,round(a/w))):
        N=max(1,round(a/w));q=y0+a*(i+.5)/N
        panel(f,q,2.089,.193,a/N-.104,.81,PANEL,.034)
        for s in (-1.,1.):f.B(q+s*(a/N*.5-.083),4.31,.148,.014,3.158,.019,tone(c,1.34))
def lobby(s,m):
    # The same main door reaches the studio and dining room through two open portals.
    for sg in (-1,1):
        f=F(s,m,sg*3.216,0,sg*-pi*.5)
        for a,b in ((.433,3.133),(5.973,13.776)):
            lo,hi=sorted((-sg*a,-sg*b))
            trim(f,1.476,lo,hi,('796352',31))
        f.B(-sg*4.553,5.591,.0,3.046,1.366,.257,BUFF)
        portal(f,-sg*4.553,2.828)
    trim(F(s,m,0,13.583),1.729,-3.371,3.416,('856F54',31))
    # Honed limestone checker in the receiving hall, softening under the rug.
    for i in range(8):
        for j in range(17):
            B(s,(i-3.5)*.798,.395+j*.789,1.447,.794,.785,.018,(ASH if (i+j)%2 else IVORY))
    B(s,0,6.55,1.467,2.187,11.781,.029,RED)
    for sign in (-1.,1.):
        for t in (.903,1.017):B(s,sign*t,6.55,1.483,.026,11.616,.008,('C59B61',31))
    for j in range(18):
        p=V((0,1.066+j*.642,1.488))
        m.ring(p,.193,.018,('B98856',31),8,pi/8)
        for sg in (-1,1):m.ring(p+V((sg*.634,0,0)),.121,.016,('BD976D',31),4)
    for y in (3.141,9.244):pendant(s,m,(0,y,4.771),6.238,.739,8)
    for side in (-1,1):
        # Narrow consoles with a flower urn, not blocking the turning circle.
        x=side*2.564;y=8.148
        pad(m,(x,y,2.414),.732,2.173,.119,PANEL,.019)
        for a in (-1,1):
            for b in (-1,1):cyl(s,(x+a*.27,y+b*.95,1.896),.041,.918,PANEL)
        p=V((x,y,2.478))
        m.lathe(p,[(0,.12,None),(.074,.16,GILT),(.158,.083,COBALT),(.301,.18,COBALT),
                  (.413,.169,COBALT),(.551,.099,GOLD),(.589,.13,COBALT),(.603,.099,GILT)],19)
        flowers(s,m,p+.55*Z,.721,32+side)
    f=F(s,m,0,13.244)
    f.B(0,3.731,.001,2.967,4.598,.145,PANEL)
    for side in (-1,1):
        for z,H in ((2.266,1.091),(4.379,2.653)):panel(f,.657*side,z,.108,1.206,H,SATIN,.053)
        f.C(.179*side,2.684,.209,.082,.124,GOLD)
def flowers(s,m,p,h,n):
    rng=random.Random(n)
    for j in range(12):
        a=tau*j/12.;q=V(pt(p,h*rng.uniform(.14,.586),a,h*rng.uniform(.311,.886)))
        pipe(s,p,q,.006,VERDANT)
        for k in range(6):
            u=V(pt(q,h*.041,k*tau/6,rng.uniform(0.,h*.043)))
            oval(s,u,(h*.053,h*.047,h*.032),rng.choice([RED,OYSTER,GARNET]),k)
        oval(s,q-.118*Z,(h*.12,h*.063,h*.041),VERDANT,a)
def grate(s,m,x,y):
    # Deep projecting veined stone chimneypiece with fluted columns,
    # egg moulding and a soot-dark fire chamber open to the joinery.
    f=F(s,m,x,y,0,FAMILY)
    f.B(0,1.432,.268,4.192,2.861,.529,ASH)
    f.B(0,1.17,.582,2.354,2.242,.147,COAL)
    f.B(0,.131,1.308,3.747,.253,1.713,FLINT)
    f.B(0,.278,1.292,3.89,.061,1.813,SLAB)
    for side in (-1,1):
        f.B(side*1.649,1.456,.912,1.022,2.87,.857,BUFF)
        f.B(side*1.096,1.031,.974,.123,1.813,.781,IRON)
        for j in range(10):
            f.B(side*1.006,.412+.147*j,.966,.083,.131,.607,tone(CLAY,.41+.04*(j%4)))
        for dx in (1.39,1.908):
            p=f.P(side*dx,.274,1.388)
            m.lathe(p,[(0.,.204,None),(.131,.241,ASH),(.211,.213,IVORY),(.274,.162,LIME),(.352,.181,IVORY),
                     (.404,.151,GOLD),(1.882,.137,SHELL),(1.92,.165,BRONZE),(2.063,.171,IVORY),(2.155,.243,LIME)],24,pi/24,.027)
            for j in range(10):
                a=tau*j/10;pipe(s,pt(p,.146,a,.412),pt(p,.134,a,1.882),.011,IVORY)
            f.B(side*dx,2.488,1.374,.511,.139,.476,IVORY)
        f.B(1.643*side,.177,1.216,1.016,.349,.919,LIME)
        for k in range(7):
            f.B(side*1.155,.451+.198*k,1.364,.127,.184,.073,('39574C' if k%2 else '6E734D',14))
    f.B(0,2.461,.956,2.613,.877,.831,ASH)
    f.band(0,1.071,1.43,1.026,.119,BRONZE,39,0,pi,.526,IRON)
    f.band(0,1.071,1.457,1.094,.046,GILT,39,0,pi,.058,BRONZE)
    for j in range(27):
        a=j*pi/27;b=(j+1)*pi/27
        f.m.q(f.P(1.104*cos(a),1.071+1.111*sin(a),1.389),f.P(1.104*cos(b),1.071+1.111*sin(b),1.389),
              f.P(1.104*cos(b),2.381,1.389),f.P(1.104*cos(a),2.381,1.389),BUFF)
    for z,w,h,d,c in [(2.391,4.329,.128,1.434,LIME),(2.629,4.238,.369,1.449,SHELL),(2.842,4.378,.092,1.477,ASH),
               (2.914,4.526,.093,1.588,IVORY),(2.991,4.672,.063,1.609,BUFF)]:
        f.B(0,z,d*.5,w,h,d,c)
    # Period restraint: stone frieze, no real heraldry or invented text.
    for j in range(-7,8):
        f.ring(j*.251,2.645,1.471,.092,.016,ASH,13)
        f.C(j*.251,2.645,1.481,.051,.021,GOLD)
    for side in (-1,1):
        p=f.P(1.566*side,3.024,1.027)
        m.lathe(p,[(.0,.112,None),(.061,.14,BRONZE),(.153,.057,GOLD),(.352,.043,DULLGOLD),(.438,.096,GOLD),(.454,.086,BRIGHT)],14)
        for j in (-1,0,1):
            a=p+V((j*.176,0,.478-.089*abs(j)))
            pipe(s,p+.218*Z,a,.016,GOLD);cyl(s,a,.063,.037,BRONZE)
            cyl(s,a+.126*Z,.028,.269,WAX);oval(s,a+.293*Z,(.017,.017,.041),LIT)
    # Upright overmantel. A coastal motif carries from the unvarnished canvas.
    f.B(0,3.814,.746,2.303,1.413,.226,PANEL)
    inset(f,0,3.814,.903,2.182,1.291,GILT,.055,.083)
    f.B(0,3.814,.931,2.019,1.133,.073,INKBLUE)
    evening(f.sub(0,3.814,.971))
    # Iron fire basket, solid split logs, ember bed, darker vertical lining.
    for j in range(11):
        f.L((-.928+j*.188,.368,1.135),(-.928+j*.188,.41,1.742),.033,IRON)
    for j in range(14):f.B((j-6.5)*.143,.626,1.669,.023,.499,.036,DARK)
    for z in (.424,.776):f.B(0,z,1.678,1.997,.035,.039,IRON)
    for side in (-1,1):
        f.T(side*.918,.608,1.728,.044,.619,BRONZE)
        ball(s,f.P(side*.918,.957,1.728),.069,GOLD)
    rng=random.Random(38)
    for k in range(24):
        p=f.P(rng.uniform(-.741,.741),rng.uniform(.467,.641),rng.uniform(.93,1.561))
        oval(s,p,(.103,.067,.081),COAL if k%4==0 else ('A94917',7),k)
    for k in range(5):
        a=f.P(-.544+.221*k,.626+sin(k*2.9)*.065,1.067)
        b=f.P(-.382+.256*k,.746+.063*cos(k),1.486)
        pipe(s,a,b,.079,tone(WOOD,.436))
        pipe(s,a-.033*Z,b-.041*Z,.044,('CA5A1E',7))
FLINT=('534D43',0)
def canvas(f):
    """Unfinished portrait still life. Dry wash, untouched canvas,
    underdrawing and palette notes. No frames or imagery from outside."""
    w=.854;h=1.172
    f.B(0,0,.007,w,h,.015,('C5B697',36))
    rng=random.Random(224)
    def P(x,y,z=.019):return f.P(x,y,z)
    # Dry brush underpainting leaves stretched cloth visible in torn strips.
    for i in range(42):
        x=-.406+i*.0196
        y=-.008+.085*sin(4.3*i)+rng.uniform(-.127,.162)
        topo=.531+rng.uniform(-.028,.028)
        U=.017+rng.uniform(.001,.007)
        c=tone(('54635C' if i<22 else '918364',36),rng.uniform(.914,1.061))
        f.m.q(P(x+.011,y),P(x+U,y+.016),P(x+U-.008,topo),P(x-.009,topo+.011),c)
        for j in range(4):
            a=x+rng.uniform(0,.018)
            f.m.tri(P(a,y,.0201),P(a+.0023,topo,.021),P(a+.007,y-.026,.021),tone(c,rng.uniform(.922,1.042)))
    for i in range(19):
        y=-.091-.013*i;d=.357-i*.011
        f.m.tri(P(-d,y,.024),P(d-.026*cos(i*2.73),y+.021,.024),P(.18-d*.9,y-.056,.025),('86715A',36))
    # A dark blue bottle: paint on the lit shoulder, graphite still visible down the side.
    points=[(-.133,.321),(-.054,.318),(-.057,.178),(.017,.098),(.032,-.118),(-.174,-.121),(-.187,.107),(-.124,.181),(-.133,.321)]
    for j,(u,v) in enumerate(zip(points,points[1:])):
        f.L((*u,.034),(*v,.034),.003,('514E3C',36))
        f.m.tri(P(*u,.031),P(*v,.031),P(-.084,.078,.032),('2D484A' if j in (2,3,4) else '466261',36))
    for i in range(7):
        a=-.174+i*.006
        f.L((a,.078,.036),(a+.009,.137-.006*i,.036),.004,('9DAB91',36))
    # Two fruits. Only the first is blocked in with colour.
    for x,z,r,c in ((.088,-.127,.085,'B06A35'),(.243,-.097,.071,None)):
        for j in range(22):
            a=j*tau/22;b=(j+1)*tau/22
            def Q(t):return P(x+r*cos(t),z+r*sin(t)*(.828+.059*cos(t*4)),.041)
            if c:f.m.tri(Q(a),Q(b),P(x-.014,z+.019,.046),tone((c,36),.82+.22*sin(a)))
            else:bar(f.s,Q(a),Q(b),.003,('5F5444',36))
        f.L((x,z+r*.76,.047),(x+.027,z+r*1.19,.047),.005,('553A2F',36))
    for j in range(5):
        y=-.309-.017*j
        for a,b in [((-.368,y),(-.12,y+.039)),((-.12,y+.039),(.135,y-.062)),((.135,y-.062),(.324,y-.027))]:
            f.L((*a,.028),(*b,.028),.0019,('897661',36))
    # Four tiny isolated colour studies along the unfinished lower edge.
    for j,c in enumerate(['284043','894632','B58B46','F1D9AD']):
        f.B(-.318+j*.076,-.476,.031,.046,.027,.007,(c,36))
def easel(s,m):
    # A loose sheet, pencil study, brushes in two jars, pigmented mixing surface.
    x=-11.185;y=4.427;a=.792
    f=F(s,m,x,y,a,FAMILY)
    for sign in (-1,1):
        f.L((.587*sign,.012,.067),(.109*sign,2.807,-.234),.073,OAK)
        f.B(sign*.474,.74,.041,.119,.127,.132,BRONZE)
    f.L((0,2.634,-.226),(0,.014,-1.023),.091,WALNUT)
    f.L((0,.433,-.016),(0,2.903,-.257),.097,WOOD)
    f.B(0,.769,.051,1.183,.082,.251,WOOD)
    f.B(0,1.454,-.019,.922,1.286,.081,OYSTER)
    f.B(0,2.116,.016,.517,.077,.163,WOOD)
    f.C(0,2.117,.123,.049,.073,GOLD)
    canvas(f.sub(0,1.453,.026))
    # Painting table towards the open portal and movable palette.
    p=V((-9.649,3.505,2.311));a=.174;R=rz(a)
    def Q(x,y,z=0):return p+R@V((x,y,z))
    pad(m,p,1.493,.829,.085,PANEL,.013,a)
    for i in (-1.,1.):
        for k in (-1.,1.):
            q=Q(.569*i,.289*k,-.857)
            m.lathe(q,[(0,.044,None),(.079,.063,OAK),(.127,.046,WALNUT),(.573,.027,OAK),(.61,.047,PANEL),(.747,.054,PANEL),(.851,.051,WOOD)],10)
    for j in range(3):pad(m,Q(.324,.032,.048+j*.004),.532,.411,.003,PAPER,.0006,.071*j-.18)
    # A real hole in an asymmetric mixing board rather than an oval silhouette.
    c=Q(-.192,-.067,.054);outline=[]
    for j in range(33):
        a=j*tau/32;u=.169+.012*cos(3*a);v=.117+.008*sin(2*a)
        outline.append((c+V((u*cos(a),v*sin(a),0.)),c+V((.082+.016*cos(a),-.039+.0125*sin(a),0.))))
    for (p1,p2),(p3,p4) in zip(outline,outline[1:]):
        m.q(p1,p3,p4,p2,OAK)
        m.q(p3,p1,p1-.011*Z,p3-.011*Z,WALNUT)
        m.q(p2,p4,p4-.011*Z,p2-.011*Z,PANEL)
    for k,col in enumerate(['88402A','D6B65F','663C2F','CEBD9F','385951','3F5164','3F3941','935548']):
        a=1.119+.505*k
        oval(s,c+V((.122*cos(a),.084*sin(a),.006)),(.017,.011,.007),(col,14),a)
    for j in (0,1):
        q=Q(-.524+.181*j,.192,.043)
        m.lathe(q,[(0,.068,None),(.017,.07,GOLD),(.117,.079,COBALT if j else BONE),(.145,.073,COBALT),(.164,.079,GOLD),(.165,.052,DARK)],17)
        for i in range(6):
            a=i*pi/3;u=V(pt(q,.069,a,.237+.039*cos(i*4.81+j)))
            pipe(s,q+Z*.058,u,.0057,OAK)
            pipe(s,u,u+.043*Z,.007,GOLD)
            oval(s,u+.067*Z,(.008,.011,.034),WALNUT,i)
    for k in range(2):
        t=Q(.11,-.104+k*.081,.071);q=t+V((.233,.073,.0))
        pipe(s,t,q,.006,PANEL);pipe(s,q,q+V((.041,.012,0)),.009,GOLD)
        oval(s,q+V((.072,.021,0)),(.035,.011,.009),INK,.33)
def studio(s,m):
    # Full-width double return to open study, winter hearth and a used easel.
    trim(F(s,m,-8.098,9.141),1.81,-5.009,4.986)
    trim(F(s,m,-13.097,4.656,pi*.5),1.383,-4.319,4.589)
    for a,b in ((.604,3.102),(5.982,9.163)):
        f=F(s,m,-3.438,0,-pi*.5)
        trim(f,1.42,-b,-a)
    B(s,-8.275,5.483,1.458,7.266,5.494,.031,GARNET)
    for side in (-1.,1.):
        for k in range(3):
            d=k*.107
            B(s,-8.275+(3.46-d)*side,5.483,1.476,.031,5.173-2*d,.008,('B69462',31))
            B(s,-8.275,5.483+side*(2.581-d),1.476,6.94-2*d,.032,.008,('B69462',31))
    for i in range(29):
        u=tau*i/29;p=V((-8.279+1.367*cos(u),5.48+.916*sin(u),1.481))
        m.ring(p,.123,.029,('A3845C',31),6,u)
    grate(s,m,-8.041,8.991)
    easel(s,m)
    # Soft upholstered low visitor seat and carved footstool.
    for x,y,a in [(-5.572,2.475,-2.912),(-11.684,6.817,1.863)]:
        p=V((x,y,1.467));R=rz(a)
        def Q(x,y,z):return p+R@V((x,y,z))
        for sg in (-1,1):
            for kk in (-1,1):
                q=Q(sg*.416,kk*.376,.006)
                pipe(s,q,q+Z*.288,.046,WOOD)
                ball(s,q+.046*Z,.061,GOLD)
            oval(s,Q(sg*.477,.015,.609),(.107,.534,.194),VELVET,a)
            oval(s,Q(sg*.478,-.064,.779),(.118,.534,.071),GARNET,a)
        box(s,Q(0,0,.31),(1.011,.966,.172),WALNUT,a)
        oval(s,Q(0,-.073,.449),(.556,.513,.152),VELVET,a)
        oval(s,Q(0,.342,.826),(.571,.189,.623),GARNET,a)
        for j in range(3):
            for i in range(-1,2):ball(s,Q(i*.196,.176,.697+j*.19),.019,DULLGOLD)
    pendant(s,m,(-8.145,4.919,5.119),6.236,.739,7)
def breakfast_service(s,m,p,sg):
    # Two uneven eggs, a waved rasher and small grilled mushrooms in brown sauce.
    # Vary silhouettes, highlights, spacing. The serving side carries unused silverware.
    if sg==1:
        m.lathe(p+Z*.024,[(.0,.134,None),(.012,.14,SILVER),(.027,.138,SILVER),(.067,.127,SILVER),
             (.103,.084,SILVER),(.119,.035,SILVER),(.125,.023,BRONZE),(.151,.016,GOLD),(.149,.001,GOLD)],32)
        return
    for i,(x,y,a) in enumerate(((-.049,-.057,.617),(.023,-.022,.985))):
        c=p+V((x,y,.012*i+.023));R=rz(a)
        def Q(v,h=0.):
            r=1.+.072*cos(3*v+i)+.043*sin(7*v-2*i)+.058*cos(5*v+3*i)
            return c+R@V((.071*r*cos(v),.039*r*sin(v),h))
        for j in range(22):
            a0=tau*j/22;v=tau*(j+1)/22
            m.tri(c+Z*.008,Q(a0),Q(v),('E4D6A7',14))
            m.q(Q(a0),Q(v),Q(v,-.003),Q(a0,-.003),('A27339',14))
        oval(s,c+V((-.013+.024*i,.002,.009)),(.021,.019,.009),('CC8728',14),a)
    for i in range(4):
        a=p+V((-.092+.017*cos(5.217*i),-.016+.032*i,.035))
        oval(s,a,(.022,.021,.014),('805437',31),i)
        oval(s,a+.014*Z,(.012,.007,.009),('B18463',31),i)
        oval(s,a-.01*Z,(.032,.027,.003),('895130',14),i)
    q=p+V((.047,.059,.024));R=rz(-.361)
    for v,c in ((-.021,'7B352B'),(-.012,'BD7746'),(-.007,'8B4535'),(.003,'A54A32'),(.009,'CE9667')):
        row=[]
        for j in range(16):
            u=(j-7.5)*.0097
            a=q+R@V((u,v+.008*sin(.541*j),.003*cos(5.291*j)+.01))
            b=a+R@V((.0,.0097,.0005))
            if row:m.q(row[0],a,b,row[1],(c,31))
            row=(a,b)

def table(s,m):
    # Dining and household linen. One place being served rather than a banquet display.
    x=8.994;y=4.903
    f=F(s,m,x,y)
    pad(m,(x,y,2.263),2.341,5.696,.119,PANEL,.024)
    for a in (-1.,1.):
        for b in (-1.,1.):
            p=V((x+a*.923,y+b*2.526,FAMILY))
            m.lathe(p,[(0.,.089,None),(.1,.101,WALNUT),(.178,.067,GOLD),(.316,.049,PANEL),
               (.469,.108,PANEL),(.615,.064,WOOD),(.699,.112,GOLD),(.822,.139,PANEL)],14)
        for j in (0,2):
            p=V((x+a*1.43,y+(j-1)*1.951,FAMILY));R=rz(-a*pi*.5)
            def Q(u,v,h):return p+R@V((u,v,h))
            for t in (-1.,1.):
                for k in (-1,1):
                    pipe(s,Q(t*.244,k*.241,0),Q(t*.217,k*.201,.486),.029,WOOD)
                pipe(s,Q(t*.221,.21,.471),Q(t*.241,.266,1.298),.034,PANEL)
            box(s,Q(0,0,.428),(.531,.494,.094),PANEL,-a*pi*.5)
            oval(s,Q(0,-.02,.496),(.291,.253,.082),GARNET)
            oval(s,Q(0,.25,1.011),(.244,.064,.34),GARNET,-a*pi*.5)
            oval(s,Q(0,.251,1.313),(.238,.063,.051),WALNUT,-a*pi*.5)
    B(s,x,y,2.333,2.352,5.697,.016,OYSTER)
    for sg in (-1,1):
        # The linen falls by gravity and curls on the long edge.
        prev=[]
        for j in range(74):
            v=(j/73-.5)*5.685;row=[]
            for u in np.linspace(0.,1.,8):
                dx=.078*u+.026*sin(13*v+u*1.367)*u
                row.append(V((x+sg*(1.166+dx),y+v,2.343-u*.344+.019*sin(13*v)*u*u)))
            if prev:ribbon(m,prev,row,('BFAE8F',31))
            prev=row
        B(s,x+sg*.326,y,2.351,.019,5.644,.005,('92694A',31))
    B(s,x,y,2.344,.492,5.674,.008,GARNET)
    p=V((x,y+.38,2.35))
    m.lathe(p,[(0.,.122,None),(.032,.113,SILVER),(.147,.056,SILVER),(.317,.116,BONE),(.363,.126,GILT)],14)
    flowers(s,m,p+.339*Z,.326,55)
    for j in (-1.,1.):
        p=V((x,y+j*1.881,2.35))
        m.lathe(p,[(0.,.12,None),(.017,.128,SILVER),(.083,.048,SILVER),(.399,.033,SILVER),
                  (.418,.082,SILVER),(.464,.081,SILVER),(.466,.03,WAX),(.673,.023,WAX),(.677,.001,DARK)],17)
    def place(sg,rich):
        p=V((x+sg*.746,y+.058,2.346))
        q=p+V((.041*sg,-.387,.012))
        m.lathe(p,[(0.,.112,None),(.014,.164,IVORY),(.03,.187,BONE),(.041,.183,GOLD),(.043,.171,BONE),(.019,.14,BONE),(.018,.001,BONE)],32)
        m.lathe(q,[(0,.07,None),(.014,.097,BONE),(.017,.088,GILT),(.01,.002,BONE)],24)
        m.lathe(q+Z*.009,[(.0,.026,None),(.013,.029,GOLD),(.029,.038,BONE),(.071,.054,BONE),(.083,.06,GOLD),(.083,.056,BONE),(.065,.053,BONE),(.065,.001,('7F4227',14))],28)
        arc(s,q+V((.055,0,.059)),.024,-1.451,1.452,.005,GOLD,rx(pi*.5),17)
        for sign in (-1,1):
            h=p+V((-.112,.251*sign,.014))
            pipe(s,h,h+V((.183,0,0)),.005,SILVER);oval(s,h,(.046,.011,.005),SILVER)
            if sign<0:
                for i in range(4):
                    b=h+V((.177,.0035*(i-1.5),0));pipe(s,b,b+V((.049,0,0)),.0013,SILVER)
            else:oval(s,h+V((.204,0,0)),(.057,.011,.004),SILVER)
        breakfast_service(s,m,p,sg)
        # Bread, preserve and a folded napkin.
        p1=p+V((-.139*sg,.382,.014))
        cyl(s,p1,.128,.011,BONE)
        pad(m,p1+Z*.027,.141,.128,.034,('B88349',31),.006,.121)
        oval(s,p1+.046*Z,(.06,.051,.005),('8C3834',14))
        for k in range(4):pad(m,p+V((.143*sg,.433,.011+.006*k)),.158,.211,.006,OYSTER,.002,.028*k)
    place(-1,True);place(1,False)
    pendant(s,m,(x,y,4.851),6.224,.834,9)
def dining(s,m):
    for lo,hi in ((.536,3.084),(5.997,9.47)):
        trim(F(s,m,3.429,0,pi*.5),1.56,lo,hi,('9A7B59',31))
    trim(F(s,m,16.796,0,-pi*.5),1.47,-9.554,-.49,('977858',31))
    f=F(s,m,0,9.581)
    for lo,hi in ((3.309,11.572),(14.219,16.923)):trim(f,1.47,lo,hi,('957055',31))
    f.B(12.896,5.431,0,2.732,1.74,.193,BUFF);portal(f,12.896,2.587,h=3.158)
    table(s,m)
    # A serving console away from the family side, with stacked plates and a silver cover.
    p=V((15.86,5.563,2.401))
    B(s,15.86,5.563,1.883,.763,3.692,.878,PANEL)
    pad(m,p,.981,3.784,.145,IVORY,.027)
    for i in range(4):
        y=4.422+.583*i
        for k in range(2+2*(i%2)):
            cyl(s,(15.752,y,2.493+.017*k),.152,.017,BONE)
        if i==2:
            oval(s,(15.753,y,2.53),(.147,.147,.099),SILVER)
            ball(s,(15.753,y,2.653),.022,DULLGOLD)
def access(s,m):
    # Each domestic path and each stair is separate until food reaches the dining room.
    x=41.02;y=-3.057
    for a,b in ((22.457,40.211),(41.829,46.69)):
        B(s,(a+b)*.5,y+.103,4.319,b-a,.451,8.584,HONEY)
    B(s,41.02,y+.103,5.731,1.621,.444,5.696,HONEY)
    B(s,46.429,9.431,4.31,.54,24.77,8.61,CLAY)
    B(s,34.491,21.681,4.315,24.121,.478,8.62,CLAY)
    B(s,34.509,9.261,6.551,24.356,24.64,4.234,HONEY)
    B(s,34.501,9.36,8.789,24.535,25.293,.284,SLATE)
    attic(s,m,34.511,9.302,24.723,25.27,8.934,2.589)
    for X0 in (28.381,41.474):
        B(s,X0,11.03,11.893,1.696,.877,4.157,HONEY)
        B(s,X0,11.03,13.849,1.854,1.048,.221,ASH)
        for q in (-.42,.0,.42):cyl(s,(X0+q,11.03,14.361),.186,.919,CLAY)
    f=F(s,m,0,y-.148)
    for zz in (4.461,8.436):f.B(34.41,zz,.079,24.429,.192,.493,BUFF)
    for j,Q in enumerate((24.373,27.239,30.811,34.51,37.494,41.141,44.839)):
        if abs(Q-x)>1.:window(f,Q,2.301,1.51,1.941,41+j,j in (3,4))
        window(f,Q,6.496,1.463,1.944,74+j,j in (0,3))
    for a in (23.001,38.751,45.963):downpipe(f,a,8.389)
    f=F(s,m,x,y-.168)
    for sg in (-1.,1.):
        f.B(sg*.836,1.732,.05,.182,2.612,.416,ASH)
        f.B(sg*.797,1.69,.267,.06,2.489,.098,TWIG)
    f.B(0,2.973,.184,2.086,.21,.808,ASH)
    f.B(0,3.234,.441,2.404,.124,1.355,SLATE)
    f.L((-.962,2.31,.055),(-.962,3.191,.996),.046,IRON)
    f.L((.962,2.31,.055),(.962,3.191,.996),.046,IRON)
    # Working leaf is open inward at a shoulder's distance. Matte oak grip worn by use.
    q=V((x+.752,y+.082,TRADES));a=-1.462
    g=Face(s,m,q+rz(a)@V((-.739,0,0)),a)
    g.B(0,1.242,0,1.496,2.484,.081,TWIG)
    for j in range(9):g.B((j-4)*.151,.804,.052,.147,1.418,.039,tone(CYPRESS,.892+.035*j))
    for h in (.206,1.371,2.328):g.B(0,h,.106,1.384,.077,.063,IRON)
    g.B(0,1.929,.092,1.141,.609,.051,('394742',38))
    for j in range(5):g.B((j-2)*.226,1.924,.14,.022,.616,.029,IRON)
    g.B(-.563,1.13,.117,.167,.309,.047,BRONZE)
    g.C(-.563,1.146,.163,.048,.094,BRIGHT)
    g.B(-.481,1.159,.233,.199,.033,.026,ANTIQUE)
    # Bell pull, grease-edged parcel at the tradesmen's step. Same red selvage as the quay.
    f.B(-1.267,1.69,.14,.173,.491,.142,OAK)
    f.L((-1.287,2.319,.055),(-1.287,2.319,.393),.039,BRONZE)
    m.lathe(f.P(-1.287,2.059,.374),[(0,.131,None),(.021,.128,GOLD),(.131,.083,BRONZE),(.181,.036,ANTIQUE),(.278,.023,IRON)],16)
    f.L((-1.287,2.051,.374),(-1.287,1.501,.374),.014,DULLGOLD)
    f.ring(-1.287,1.428,.377,.068,.016,GOLD,14)
    torch(s,m,f.P(1.211,1.951,.39),.701)
    f.L((1.211,1.936,.0),(1.211,1.936,.408),.051,IRON)
    from linen import bale
    B(s,x-2.983,-3.914,.394,.859,.67,.596,WOOD)
    bale(s,(x-2.984,-3.914,.692),1.014,.036)
    bale(s,(x-2.979,-3.931,.977),.934,-.065)
    for j in range(2):
        x1=x+2.275+.758*j
        B(s,x1,-3.887,.399,.64,.551,.611,WOOD)
        for k in range(3):
            m.lathe((x1+(k-1)*.168,-3.897,.694),[(0,.071,None),(.197,.072,BONE),(.224,.051,BONE),(.278,.037,WAX),(.324,.039,SILVER)],14)
    for j in range(2):
        h=YARD+.152*(j+1)
        B(s,x,-4.145+.351*j,h*.5,2.113,.361,h,SLAB)
    B(s,x,-3.414,TRADES*.5,2.139,.561,TRADES,SLAB)
    B(s,37.61,9.512,TRADES*.5,17.911,25.071,TRADES,SETTS)
    # Screen the functional areas from the formal hall. Narrow, washable walls.
    for u in (39.141,42.891):
        B(s,u,1.021,2.374,.171,8.163,4.164,HONEY)
        B(s,u,1.021,.919,.238,8.169,1.074,ASH)
    for yy in (5.083,8.111):
        if yy<6.:
            B(s,30.747,yy,2.519,16.733,.19,3.916,HONEY)
        else:B(s,34.239,yy,2.442,24.039,.205,4.121,HONEY)
    # Single turn leads to six risers and the butler's door.
    B(s,24.731,6.596,FAMILY*.5,4.691,3.026,FAMILY,WOOD)
    for j in range(6):
        h=TRADES+.174*(j+1);u=28.959-.338*j
        B(s,u,6.56,h*.5,.348,2.369,h,WOOD)
        B(s,u+.132,6.56,h-.029,.061,2.416,.057,ASH)
    for sg in (-1,1):
        y=6.608+sg*1.177
        pipe(s,(29.017,y,1.393),(27.202,y,2.293),.026,PANEL)
        for j in range(4):
            z=.53+.342*j
            B(s,29.017-.605*j,y,z+.33,.04,.04,.953,IRON)
    for u in (30.119,33.179,36.247,39.418,43.594):
        f=F(s,m,u,7.974)
        f.B(0,1.636,.045,1.474,2.404,.167,CYPRESS)
        f.B(0,2.272,.176,1.147,.695,.118,LIGHT if u>36 else ('484945',38))
        for j in range(4):f.B((j-1.5)*.258,2.265,.249,.033,.67,.041,IRON)
        f.B(0,2.919,.116,1.712,.141,.418,ASH)
        f.C(-.479,1.466,.217,.064,.129,BRONZE)
        for a in (-1,1):f.B(.741*a,1.621,.141,.108,2.473,.277,WOOD)
    # Belt of numbered duties rendered as distinct bells, not fake writing.
    f=F(s,m,39.283,1.31,pi*.5)
    f.B(0,2.033,.073,2.074,.494,.151,WALNUT)
    for i in range(6):
        u=(i-2.5)*.319
        f.L((u,3.93,.038),(u,2.139,.157),.009,BRONZE)
        f.C(u,2.046,.212,.116,.115,DULLGOLD)
        f.C(u,2.046,.282,.052,.058,BRIGHT)
        f.L((u,2.044,.313),(u+.026*sin(i*3.77),1.866,.311),.013,IRON)
    for x,y in ((41.08,1.79),(32.78,6.47),(25.052,6.63)):
        dz=.527 if x<28 else .0
        pipe(s,(x,y,3.326+dz),(x,y,4.629),.018,IRON)
        m.lathe((x,y,3.301+dz),[(0.,.051,None),(.076,.124,LIGHT),(.162,.087,LIT),(.179,.207,IRON),(.248,.103,ZINC),(.271,.01,IRON)],13)
    # The pantry corridor is continuous; the serving door opens in the rear dining wall.
    B(s,20.28,4.632,3.801,6.892,.238,4.869,BUFF)
    B(s,17.682,13.951,3.703,9.871,.243,4.909,BUFF)
    B(s,12.144,11.262,3.66,.227,4.741,4.965,PANEL)
    f=F(s,m,17.879,13.761)
    for i in range(6):
        u=(i-2.5)*1.389
        f.B(u,3.447,.113,1.297,3.961,.361,WALNUT)
        for h in (2.489,3.371,4.269):
            f.B(u,h,.421,1.336,.073,.668,OAK)
            for j in range(4):f.T(u+(j-1.5)*.261,h+.113,.514,.105,.148,IVORY)
def evening(f):
    # Different subject and medium from the canvas on the easel:
    # a dark gilt-framed chromolithograph of hills at dusk.
    f.B(0,0,.009,1.985,1.104,.041,('73674C',36))
    rng=random.Random(445)
    for k in range(7):
        f.B(0,.491-.091*k,.039,1.954,.092,.012,
                (['4D605F','68716B','717466','8F7C61','A7895E','B38862','B98C66'][k],36))
    f.C(.357,.142,.058,.115,.019,('D39D65',36))
    for j in range(5):
        prev=None
        for k in range(43):
            x=-.977+1.954*k/42;d=.069+j*.008
            z=.137-.128*j+.079*sin(x*4.93+1.319*j)+.061*cos(x*8.715+3.132*j)+rng.uniform(-.009,.012)
            q=(f.P(x,-.54,d),f.P(x,z,d))
            if prev:f.m.q(prev[0],q[0],q[1],prev[1],(['827053','635A42','544E3C','393B32','2B332B'][j],36))
            prev=q
    for k in range(7):
        x=-.88+.041*k
        f.L((x,-.469,.145),(x,.24+.15*cos(2.04*k),.145),.012,('242C20',36))
        for i in range(5):
            a=.055*i-.011
            f.L((x,a,.145),(x+.066*(-1)**(i+k),a+.103,.145),.006,('252A20',36))
def hallfinish(s,m):
    # A meander border on the breakfast cloth, cut glass and silverware.
    for sign in (-1,1):
        x=8.994+.168*sign
        for j in range(34):
            y=2.171+j*.161
            B(s,x,y,2.353,.079,.071,.005,('AA8C5D',31),pi*.25)
    # Tall water bottle and two unfilled stemmed glasses on the serving console.
    for k in range(3):
        p=V((15.793+.083*(k%2),4.086+.189*k,2.478))
        if k==0:
            m.lathe(p,[(0,.076,None),(.021,.089,SILVER),(.103,.097,COBALT),(.168,.083,COBALT),(.217,.039,COBALT),(.293,.029,COBALT),(.309,.044,GILT),(.337,.028,DULLGOLD),(.388,.051,SILVER),(.416,.021,SILVER)],20)
        else:
            m.lathe(p,[(0,.053,None),(.011,.047,SILVER),(.029,.006,SILVER),(.114,.006,SILVER),(.147,.046,SILVER),(.204,.041,COBALT),(.219,.055,SILVER),(.223,.051,IRON)],16)
    # Opened kitchen swing door, recessed iron rubbing plates, scraped sill.
    f=F(s,m,22.003,6.631,-pi*.5,FAMILY)
    portal(f,0,2.331,h=2.399,rich=False)
    for sg in (-1,1):
        p=V((22.123,6.626+1.156*sg,FAMILY))
        a=-.147*sg
        g=Face(s,m,p+rz(a)@V((-.548,0,0)),a)
        g.B(0,1.127,0,1.108,2.272,.092,CYPRESS)
        for other in (1,-1):
            f1=Face(s,m,g.p,a+pi*(other<0))
            panel(f1,0,.633,.072,.918,.819,CYPRESS,.039)
            f1.B(0,.14,.07,1.052,.214,.054,BRONZE)
            f1.C(0,1.68,.091,.271,.078,DULLGOLD)
            f1.C(0,1.68,.133,.224,.078,('515548',38))
            f1.B(-other*.364,1.214,.152,.12,.502,.032,GOLD)
            f1.B(-other*.364,1.217,.175,.069,.271,.019,BRIGHT)
    # Pantry edge receives crates, trays and keys; wall halfway up is washable.
    for side in (1,-1):
        y=6.59+1.341*side
        f=F(s,m,27.519,y,0 if side>0 else pi)
        for j in range(12):
            u=(j-5.5)*.741
            x=f.P(u,0,0)[0]
            h=1.311+min(1.,max(.0,(29.169-x)/2.047))*1.039
            f.B(u,h*.5+.013,-.04,.724,h,.105,('685743',34))
            f.B(u,h,.032,.734,.086,.123,WOOD)
            for k in (1,-1):f.B(u+k*.279,h*.718,.031,.014,.431,.017,('98744B',34))
    f=F(s,m,18.422,4.768,pi)
    f.B(0,3.057,.07,2.322,2.34,.21,WALNUT)
    for i in (-1,1):
        panel(f,i*.534,2.633,.195,.98,1.091,PANEL)
        f.B(i*.518,3.649,.167,1.016,.869,.092,CYPRESS)
        for j in range(4):f.B(i*.524,3.317+.175*j,.256,.928,.091,.111,('695A3D',34))
    # Counterweighted bells on labelled hook plates: displaced clappers resolve in close view.
    f=F(s,m,39.283,1.31,pi*.5)
    for i in range(6):
        u=(i-2.5)*.319
        f.B(u,1.679,.166,.206,.091,.064,BRONZE)
        for q in (-1.,1.):f.C(u+.075*q,1.679,.202,.011,.014,GILT)
        f.C(u,2.267,.136,.028,.093,IRON)
        f.T(u,2.329,.165,.019,.139,GOLD)
    f.B(0,3.968,.099,2.014,.055,.216,IRON)
    # Additional service visual cues: bell pull housing, brass buffer, bent milk carrier.
    f=F(s,m,41.02,-3.228)
    for k in (0,1):
        u=2.279+.749*k
        for a in (-1.,1.):f.B(u+.316*a,.793,.673,.031,.211,.583,OAK)
        for h in (.304,.649,.753):f.B(u,h,.964,.71,.059,.071,OAK)
        f.L((u-.33,.836,.711),(u-.28,1.131,.695),.019,IRON)
        f.L((u+.33,.836,.711),(u+.28,1.131,.695),.019,IRON)
        f.L((u-.288,1.131,.695),(u+.288,1.131,.695),.024,WOOD)
    # A real hand-painted studies board behind the working easel.
    f=F(s,m,-12.782,4.878,pi*.5)
    f.B(0,3.868,.136,3.206,1.91,.118,WALNUT)
    f.B(0,3.868,.217,3.079,1.795,.083,SILK)
    for j in range(5):
        x=(j-2)*.562;z=3.839+.099*sin(j*2.74)
        f.B(x,z,.273,.513,.607+.062*cos(j),.017,PAPER)
        f.C(x,z+.248,.293,.016,.012,BRONZE)
        for k in range(4):
            f.L((x-.198,z-.039*k,.286),(x+.069+.037*(k%3),z+.064-.038*k,.286),.005,('6C695A',36))
    # Light fixtures are anchored to the room. Soft highlights on fluted brass.
    for y in (1.416,7.691):
        q=V((-12.633,y,4.176))
        pipe(s,q,q+V((.233,0,.083)),.019,GOLD)
        torch(s,m,q+V((.238,0,.081)),.481,LIGHT)
    # Backing returns eliminate straight light leaks behind the side tiles.
    f=F(s,m,-8.041,8.991,0,FAMILY)
    for side in (-1.,1.):
        f.B(1.183*side,1.039,1.382,.173,1.489,.126,IRON)
        for j in range(6):
            f.B(1.183*side,.453+.218*j,1.459,.138,.191,.049,tone(IVORY,.66+.17*cos(j*5)))
    # A restrained warm thread left by an infrequently lifted rug.
    for j in range(33):
        B(s,-5.015,2.963+.149*j,1.477,.099,.024,.004,('A58356',31),pi*.25)

def lights():
    return [(X+x,Y+y,z,r,g,b,k) for x,y,z,r,g,b,k in [
         (0,-1.723,4.863,.796,.515,.274,5.77),(0.,3.379,4.773,.917,.558,.286,7.766),
         (-8.053,6.921,2.98,1.,.581,.306,6.591),(-9.674,3.911,4.106,.893,.679,.422,6.951),
         (8.839,4.923,3.931,.996,.764,.496,7.938),(42.189,-3.688,2.442,.672,.373,.177,4.113),
         (40.706,1.626,3.497,.688,.516,.312,5.178),(32.733,6.567,3.315,.763,.514,.322,5.834),(25.052,6.631,3.843,.851,.537,.377,5.216)]]
def moving(s,t):
    for j in range(14):
        p=V((X-8.041+.57*cos(j*1.329),Y+7.759+.173*sin(j*7.171),2.07))
        a=t*(6.271+(j%5)*.74)+1.72*j
        h=.122+.077*sin(a)+.025*sin(a*1.73)
        oval(s,p+h*.504*Z,(.073,.057,h),('A94A15',7),a*.4)
        oval(s,p+h*.921*Z+V((.046*sin(a),0,0)),(.042,.033,h*.71),('C77D29',7),a)
def billboards(t):
    rows=[]
    for j in range(4):
        rows.append([X-8.041+.32*cos(1.37*j),Y+7.429,2.202,.679+.037*sin(j+t*4.23),1.,.417,.118,.036,2])
    for i in range(6):
        v=(.582*t+i/6.)%1.
        rows.append((X+8.287+.026*sin(v*4.81+t),Y+4.569+.038*v,2.456+.214*v,.023+.046*v,.748,.696,.665,.086*(1.-v),1.))
    return np.array(rows,'f4').reshape(-1,9)
@lru_cache(1)
def make():
    s=Shapes();m=Mesh()
    grounds(s,m);approach(s,m);columns(s,m);lobby(s,m);studio(s,m);dining(s,m);access(s,m);hallfinish(s,m)
    p=s.freeze()
    for a in p:a[:,:3]+=WORLD
    t=smooth(m.pack());t[:,:3]+=WORLD
    # Only reuse older iron boundary, orangery and carriage; never the previous house shell.
    u=Shapes();h=Mesh();prior.gate(u,h);prior.orangery(u,h)
    raw=prior.clarence(u,h)
    pieces=[]
    for a,b in zip(p,u.freeze()):
        b=b[b[:,1]>=318.]
        pieces.append(np.concatenate((a,b)))
    return pieces,np.concatenate((t,h.pack(),raw))
def fixed(s):
    for a,b in zip(s.parts,make()[0]):a.extend(b)
def mesh():return make()[1]
def walks():
    def road(x):return [(x,-35.,0.),(x,-29.172,0.),(x,-28.983,.134),(x,-26.334,.134),(x,-26.12,0.),(x,-25.008,0.)]
    def P(x,y):return (x,y,FAMILY)
    family=road(0.)+[(0,-24.915,APRON),(0,-22.29,APRON),(0,-13.626,APRON),(0,-7.13,APRON)]+[
        (0,-6.988+.349*(j+.5),APRON+.15*(j+1)) for j in range(9)]+[P(0,-3.511),P(0,-1.194),P(0,.291),(0,1.276,1.482),(0,4.511,1.482)]
    studio=family+[(v,4.511,1.46) for v in (-1.187,-2.064,-3.358,-4.136)]+[(-6.977,4.561,1.473)]
    hearth=studio+[(-7.581,5.763,1.473),(-7.78,6.366,1.473)]
    art=studio+[(-8.716,4.32,1.473),(-9.295,4.738,1.473),(-10.031,4.879,1.473)]
    dining=family+[P(3.187,4.511),P(6.015,4.451),P(7.061,4.396)]
    staff=road(41.02)+[(41.02,-24.87,.097),(41.02,-20.07,.097),(41.02,-9.107,.097),(41.02,-4.423,.097),
        (41.02,-4.145,.249),(41.02,-3.794,.401),(41.02,-3.421,.401),(41.02,-1.141,.401),
        (41.02,1.576,.401),(41.02,6.559,.401),(32.016,6.559,.401),(29.236,6.559,.401)]+[
        (28.959-.338*j,6.559,TRADES+.174*(j+1)) for j in range(6)]+[
        P(26.802,6.559),P(22.164,6.559),P(18.578,6.559),P(18.578,11.48),P(12.935,11.48),
        P(12.935,9.545),P(12.935,5.791),P(10.934,5.401)]
    return {name:[(X+x,Y+y,z) for x,y,z in pts] for name,pts in [
        ('family-hearth',hearth),('family-art',art),('family-dining',dining),('staff-dining',staff)]}
def viewpoints():
    return [
        ('Street',(4.928,-34.855,0.),(-.134,.523,7.447),1.143),
        ('Court',(-.361,-16.526,APRON),(-.492,-1.151,6.011),.921),
        ('Private threshold',(1.147,-4.719,1.145),(-.18,2.768,3.245),.887),
        ('Foyer',(.919,2.633,1.483),(-4.983,5.388,3.497),.843),
        ('Hearth',(-5.793,3.944,FAMILY),(-8.081,8.187,3.607),.858),
        ('Image maker',(-8.214,3.171,1.469),(-10.71,4.186,2.803),1.034),
        ('Easel',(-9.274,4.313,1.472),(-10.041,3.721,2.634),.902),
        ('Dining',(4.471,4.587,FAMILY),(9.728,4.878,2.991),.899),
        ('Breakfast',(7.139,4.615,FAMILY),(8.375,4.869,2.41),1.18),
        ('Service wicket',(41.067,-27.027,.134),(41.282,-6.874,3.933),.988),
        ('Trades bell',(39.764,-6.269,YARD),(40.362,-3.256,1.619),.898),
        ('Household duties',(40.841,-.508,TRADES),(39.218,2.188,1.936),.969),
        ('Delivery stairs',(30.551,6.376,TRADES),(23.934,6.719,2.707),.94),
        ('Shared dining threshold',(12.943,9.096,FAMILY),(10.411,5.632,2.745),.851),
        ('Serving side',(10.934,5.401,FAMILY),(8.849,5.126,2.427),.886),
        ('Family side',(7.061,4.396,FAMILY),(8.849,5.126,2.427),.886)]
if __name__=='__main__':
    p,t=make();print('Earl Hall',sum(map(len,p)),len(t)//3)
    assert all(np.isfinite(a).all() for a in list(p)+[t])
