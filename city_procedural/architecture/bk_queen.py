"""Private West/Empress estate. Additive, unlettered and original.
Site x=-459..-347, y=318..387. Public road y=308. Floor heights in metres, Z up.
The family staircase and discreet tradesmen's path enter separately. The big salon
windows have genuine recesses and furnished volume; no cards, photos, billboards or text.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'edit'))
from math import pi,tau,sin,cos,atan2,sqrt
from random import Random
from functools import lru_cache
import numpy as np
from coal import Shapes
from bk_arch import Face,Mesh,box,bar,pipe,cyl,ball,pt,rz,rx,ry,V,Z
LIME=('C8B597',3);BATH=('AE9A7F',3);MILK=('D7C9AF',3);STONE=('84786B',3)
PLINTH=('786C61',0);PITCH=('3A3735',0);CLAY=('85584B',8);TERRA=('8C5641',8);HARTH=('693F32',8)
BLUE=('42474F',9);TILE=('48454C',9);LEAD=('4B4D50',6)
FOREST=('1C302D',14);INK=('1F2225',13);WROUGHT=('323235',6);BRONZE=('84613F',2)
BRASS=('B78648',2);GOLD=('CEAE6F',2);PATINA=('5E674F',2)
OAK=('523623',1);POLISH=('633621',1);EBONY=('281C19',1);MAHOGANY=('4B231E',1)
SILK=('E0CBA9',10);GARNET=('722F34',10);VELVET=('593134',10);GREEN=('274539',10)
PAPER=('BDA985',14);GLASS=('596474',12);REFLECT=('6F7B88',12);DARK=('29292B',17)
GAS=('E5A564',5);WARM=('A87643',4);LIT=('F4BA7D',4);DIMGLOW=('715030',4)
MOSS=('434F39',1);LAWN=('485744',10);GRAVEL=('908577',24);COURT=('887A69',19)
MANOR=-401.;GROUND=.095;NOBLE=1.445
def pl(s,x,y,z,w,d,h,col):box(s,(x,y,z),(w,d,h),col)
def spot(s,p,k,col):ball(s,p,k,col)
def ell(s,p,r,c,ang=0):s.sphere(p,r,*c,rz(ang) if ang else None,low=True)
def ballustrade(s,p,q):
    p=V(p);q=V(q);L=np.linalg.norm(q-p);N=max(2,round(L/.37))
    for h,w,C in ((.09,.178,STONE),(.8,.108,BATH),(.929,.18,LIME)):
        bar(s,p+h*Z,q+h*Z,w,C,.143)
    for j in range(N+1):
        v=p+(q-p)*j/N
        if j in (0,N):
            box(s,v+.51*Z,(.298,.298,1.02),BATH);box(s,v+1.02*Z,(.371,.371,.09),MILK)
            ball(s,v+1.17*Z,.155,BATH)
        else:
            cyl(s,v+.456*Z,.042,.712,STONE)
            ball(s,v+.378*Z,(.104,.104,.213),LIME)
            cyl(s,v+.677*Z,.089,.09,BATH)
def lantern(s,m,p,r=.58):
    # Bracket lamp with a hexagonal chimney, closed cap, and bronze wick holder.
    m.lathe(p,[(0,.137*r,None),(.113*r,.149*r,BRONZE),(.177*r,.279*r,INK),
           (.67*r,.316*r,WARM),(.714*r,.361*r,WROUGHT),(.795*r,.312*r,INK),
           (.928*r,.115*r,WROUGHT),(.974*r,.163*r,BRASS),(1.121*r,.029*r,GOLD)],6,pi/6)
    for k in range(6):
        a=k*pi/3+pi/6
        bar(s,pt(p,.28*r,a,.177*r),pt(p,.324*r,a,.683*r),r*.039,WROUGHT)
    ball(s,V(p)+.425*r*Z,(.113*r,.113*r,.205*r),GAS)
def rail(s,m,x0,x1,y,high=1.87,solid=.384,accent=False):
    L=x1-x0
    pl(s,(x0+x1)*.5,y,solid*.5,L,.42,solid,BATH)
    pl(s,(x0+x1)*.5,y,solid+.043,L,.513,.105,STONE)
    for z,w in ((solid+.143,.062),(high-.446,.052),(high-.277,.061)):
        pl(s,(x0+x1)*.5,y,z,L,.072,w,WROUGHT)
    n=int(round(L/.203))
    for i in range(n+1):
        x=x0+L*i/n
        if i%20==0:
            box(s,(x,y,.5*high),(.12,.12,high),INK)
            ball(s,(x,y,high+.076),.094,BRONZE)
        else:
            p=(x,y,solid+.091)
            bar(s,p,(x,y,high-.076),.033,WROUGHT)
            if accent:
                m.lathe((x,y,high-.269),[(0,.029,None),(.058,.066,BRASS),(.134,.039,WROUGHT),(.174,.062,INK),(.297,.003,INK)],4)
            else:ball(s,(x,y,high-.115),(.037,.037,.089),INK)
def gate(s,m):
    pl(s,-401.,317.91,.0475,8.161,2.318,.095,COURT)
    pl(s,-359.98,317.91,.0485,3.391,2.318,.097,GRAVEL)
    # Public face: quiet fluted stone posts, iron leaves swung back into the grounds.
    for a,b in [(-458.7,-405.7),(-396.3,-362.1),(-357.86,-347.31)]:rail(s,m,a,b,319.37,2.21,.551,True)
    for sg in (-1,1):
        x=MANOR+4.68*sg;p=V((x,319.37,0.))
        for z,w,h,C in ((.24,1.53,.52,PLINTH),(.549,1.37,.21,BATH),(1.757,1.07,2.227,BATH),
              (2.387,1.21,.17,LIME),(2.894,1.284,.226,STONE),(3.06,1.423,.167,MILK),(3.217,1.059,.18,PLINTH)):
            box(s,p+z*Z,(w,w,h),C)
        f=Face(s,m,p+V((0.,-.538,0.)))
        f.B(0,1.52,.071,.68,1.174,.137,STONE)
        f.B(0,1.52,.143,.522,.977,.051,FOREST)
        f.ring(0,1.55,.19,.21,.027,BRASS,22)
        for j in range(4):
            a=j*pi/2;f.ring(.087*cos(a),1.55+.087*sin(a),.197,.067,.023,GOLD,12)
        lantern(s,m,p+3.316*Z,1.123)
        hinge=V((MANOR+sg*4.118,319.97,.105))
        along=V((-sg*.216,.9764,0.))
        for z in (.11,.24,.694,1.773,1.878):
            bar(s,hinge+z*Z,hinge+z*Z+3.92*along,.092 if z==.24 else .061,INK)
        prev=None
        for j in range(21):
            h=2.14+.551*(j/20.)**1.68
            b=hinge+along*(.196*j)
            bar(s,b,b+Z*h,.037 if j%5 else .074,WROUGHT)
            ball(s,b+Z*(h+.062),(.058,.058,.124),BRASS)
            if prev is not None:bar(s,prev,b+Z*(h-.107),.087,INK)
            prev=b+Z*(h-.107)
        for j in range(5):
            center=hinge+along*(.781*j+.389)+Z*1.125
            for k in range(10):
                def Q(i):
                    a=i*pi/5
                    return center+along*(.249*cos(a))+.399*sin(a)*Z
                pipe(s,Q(k),Q(k+1),.018,BRONZE)
    # Beside the grand sweep, a pedestrian service gate opens independently.
    for sg in (-1,1):
        p=V((-359.98+2.05*sg,319.32,0.))
        box(s,p+.98*Z,(.58,.58,1.96),HARTH)
        box(s,p+Z*2.036,(.789,.79,.187),BATH)
        if sg>0:lantern(s,m,p+2.138*Z,.731)
    for x in (-458.73,-347.38):
        pl(s,x,352.4,.738,.39,66.12,1.483,HARTH)
        pl(s,x,352.4,1.54,.471,66.12,.136,LIME)
    for x,w in [(-410.2,96.8),(-353.61,12.18)]:
        pl(s,x,385.48,.784,w,.41,1.568,HARTH)
        pl(s,x,385.48,1.62,w,.49,.131,STONE)
def plant(s,m,p,h,seed):
    rng=Random(seed);P=V(p);r=h*.073
    m.lathe(p,[(0,r*.79,None),(.09*h,.45*r,OAK),(.39*h,.371*r,EBONY),(.664*h,.11*r,OAK)],7)
    colors=['344038','465140','424739','544F33','656142','484735','37443E','656341']
    for j in range(9):
        t=j*2.392+seed
        a=P+Z*h*rng.uniform(.243,.61)
        b=a+Z*h*.14+h*.117*V((cos(t),sin(t),0.))
        c=b+Z*h*.148+h*.079*V((cos(t+.318),sin(t+.318),0.))
        pipe(s,a,b,r*.154,EBONY);pipe(s,b,c,r*.09,OAK)
        for side in (-1,1):
            q=c+Z*rng.uniform(.022,.16)*h+h*V((-.077*sin(t),.068*cos(t),0.))*side
            pipe(s,b,q,.068*r,OAK)
            ell(s,q,(.15*h,.126*h,.176*h),(rng.choice(colors),10),rng.random()*pi)
            for _ in range(2):
                v=q+h*V((rng.uniform(-.109,.109),rng.uniform(-.081,.081),rng.uniform(-.13,.12)))
                ell(s,v,(.091*h,.094*h,.133*h),(rng.choice(colors),10),rng.random()*pi)
def garden(s,m):
    # Clipped yew, stone edging, curving gravel beds and long forecourt.
    rng=Random(3606)
    pl(s,-403.,352.,.027,111.2,67.6,.054,LAWN)
    pl(s,-400.,329.84,.07,12.4,22.66,.05,COURT)
    pl(s,-393.24,332.31,.067,49.18,8.34,.05,COURT)
    # Tactile court drainage and edging.
    for e in (-1,1):
        for z in (.124,.226):pl(s,-401.+e*4.86,323.07,z,.264,6.81,.107,STONE)
    pl(s,-359.93,351.54,.072,4.13,67.5,.05,GRAVEL)
    pl(s,-366.32,337.44,.068,21.07,9.97,.061,GRAVEL)
    pl(s,-441.0,345.37,.057,32.,4.17,.028,GRAVEL)
    pl(s,-400.32,373.41,.062,89.5,4.25,.03,GRAVEL)
    for j,(x,y,w,b) in enumerate([(-430.,325.46,40.,4.4),(-381.3,324.76,22.91,4.52),
                (-436.8,333.23,32.5,5.71),(-446.32,349.65,8.36,16.68),(-380.13,378.,17.,6.28)]):
        pl(s,x,y,.181,w,b,.278,PLINTH)
        pl(s,x,y,.432,w-.18,b-.16,.332,MOSS)
        count=max(7,int(w/.83))
        for k in range(count):
            h=rng.uniform(.43,.56)
            ell(s,(x+(k/(count-1)-.5)*(w-.87),y,.586),(.895,b*.499,h),('364136' if k%2 else '3B493C',10))
        for k in range(count*3):
            X=x+rng.uniform(-.487,.487)*w;Y=y+rng.uniform(-.419,.419)*b
            ell(s,(X,Y,rng.uniform(.678,1.037)),(.33,.31,.251),(rng.choice(['5C5536','485038','424D3B','4E522E']),10))
            if k%2==0:ell(s,(X,Y,1.118),(.147,.151,.091),(rng.choice(['8A4739','BD8467','844B50','94745D']),10))
    for i,(x,y,h) in enumerate([(-448.,326.,10.64),(-437.,330.,8.63),(-423.,323.89,7.19),(-378.,324.,7.46),
                  (-451.,358.,12.82),(-354.,364.,10.92),(-423.,380.,13.95),(-390.,380.,11.28)]):
        plant(s,m,(x,y,.069),h,i*53+221)
    for j in range(5):
        x=-443.53+j*4.84
        if x>-429:continue
        for h in (.477,.601):pl(s,x,341.04,h,3.42,.591,.087,OAK)
        for sg in (-1,1):
            bar(s,(x+1.31*sg,341.08,.11),(x+1.31*sg,341.08,.688),.082,WROUGHT)
            bar(s,(x+1.34*sg,341.14,.487),(x+1.34*sg,341.33,1.322),.061,INK)
        for k in range(3):pl(s,x,341.31,.79+.166*k,3.43,.12,.138,OAK)


def sash(f,u,z,w,h,d,openroom=False,lit=False):
    # Framed depth: the occupied salon panes are openings, not patches painted on a solid wall.
    if not openroom:f.B(u,z+h*.5,d-.092,w,h,.102,WARM if lit else DARK)
    f.B(u,z-.121,d+.109,w+.68,.191,.669,LIME)
    f.B(u,z+h+.17,d+.082,w+.642,.311,.514,BATH)
    f.B(u,z+h+.388,d+.23,w+.884,.126,.619,MILK)
    for sg in (-1.,1.):
        f.B(u+sg*(w*.5+.123),z+.5*h,d+.109,.268,h+.244,.441,LIME)
        f.B(u+sg*(w*.5+.038),z+.5*h,d+.344,.078,h+.074,.132,STONE)
        f.B(u+sg*(w*.5-.072),z+.5*h,d-.043,.141,h+.096,.268,FOREST)
        f.B(u,z+h*(.5+sg*.488),d-.016,w,.106,.143,FOREST)
    for q in (.276,.704):
        f.B(u,z+q*h,d+.012,w,.058,.084,FOREST)
    f.B(u,z+h*.5,d-.022,.086,h,.121,FOREST)
    for sg in (-1,1):f.B(u+sg*w*.277,z+h*.849,d+.011,.044,h*.271,.092,FOREST)
def drapes(f,x,w,c):
    # Held back below the casement, pleats deepen toward each embroidered hem.
    for side in (-1,1):
        prev=None
        for j in range(14):
            t=j/13
            row=[]
            for q in range(15):
                u=q/14;h=5.976-4.334*t;spread=.181+.329*(2.*t-1.)**2
                X=x+side*(w*.532-u*spread*1.8-.07*cos(5.4*t))
                row.append(f.P(X,h+.058*sin(17*u)*t,-.43+.097*cos(6*pi*u)-.052*t))
            if prev:
                for q in range(1,len(row)):
                    f.m.q(prev[q-1],row[q-1],row[q],prev[q],BRASS if j in (7,13) else c)
            prev=row
    f.B(x,5.904,-.372,w+.381,.24,.219,c)
    for i in range(16):f.T(x+(i/15-.5)*w,5.741,-.301,.023,.142,BRASS)
def seat(s,m,p,theta):
    c=V(p);R=rz(theta)
    def Q(a,b,h):return c+R@V((a,b,h))
    for dx in (-1,1):
        for dy in (-1,1):
            pipe(s,Q(dx*.409,dy*.342,.009),Q(dx*.358,dy*.314,.436),.053,MAHOGANY)
            ball(s,Q(dx*.411,dy*.343,.068),.074,BRASS)
        box(s,Q(dx*.393,.048,.702),(.169,.903,.41),VELVET,theta)
        ell(s,Q(dx*.391,.001,.907),(.134,.486,.099),GARNET,theta)
    box(s,Q(0,0,.439),(.913,.827,.141),MAHOGANY,theta)
    ell(s,Q(0,0,.568),(.494,.477,.118),GARNET,theta)
    ell(s,Q(0,.362,1.114),(.539,.168,.648),VELVET,theta)
    for z in (1.,1.249):
        for i in (-1,0,1):ball(s,Q(i*.198,.209,z),.028,BRASS)
    ball(s,Q(0,.362,1.74),(.198,.094,.084),MAHOGANY)
def readinglamp(s,m,p):
    m.lathe(p,[(0,.144,None),(.064,.116,GOLD),(.149,.052,BRONZE),(.54,.034,BRASS),
               (.63,.118,GOLD),(.683,.323,BRONZE),(1.011,.182,('D9A259',4)),(1.04,.19,BRONZE),
               (1.173,.043,PATINA)],14)
    ell(s,V(p)+Z*.78,(.118,.12,.19),WARM)
def interior(s,m):
    z=NOBLE
    pl(s,-403.,347.57,z-.073,43.53,8.55,.153,('61382A',1))
    pl(s,-403.,347.37,6.194,43.53,8.55,.117,PAPER)
    wall=Face(s,m,(-403.,351.428,z))
    wall.B(0.,2.29,.02,44.,4.8,.224,('667063',10))
    wall.B(0.,.66,.23,43.81,1.26,.31,POLISH)
    for h in (1.37,4.32):wall.B(0,h,.39,43.82,.187,.265,MAHOGANY)
    for x in (-424.,-416.91,-404.63,-397.84,-390.79,-382.18):
        pl(s,x,347.25,3.8,.219,8.38,4.84,('6D5848',1))
    for j in range(23):wall.B(-21.+j*1.92,.719,.413,.116,1.07,.17,EBONY)
    # Books bound in staggered sets; a table, chairs, mantel, ceramic pot and tea cups.
    rng=Random(31842)
    for x in (-419.68,-415.75,-407.62,-394.7):
        pl(s,x,350.167,3.069,2.77,.58,3.27,EBONY)
        for j in range(6):
            h=z+.365+j*.49
            pl(s,x,349.873,h,2.814,.463,.079,POLISH)
            for i in range(16):
                L=rng.uniform(.289,.417)
                col=rng.choice([MAHOGANY,GREEN,GARNET,('734B2F',1),EBONY,('68664A',1)])
                q=x+(i-7.5)*.157
                pl(s,q,349.785,h+.044+L*.5,.145,.191,L,col)
                if i%3:pl(s,q,349.677,h+L*.81,.141,.022,.034,BRASS)
    for x in (-413.62,-392.91):
        for sg in (-1,1):
            seat(s,m,(x+sg*1.278,346.38,z),sg*(-.83))
        p=V((x,346.,z))
        m.lathe(p,[(0.,.42,None),(.088,.47,MAHOGANY),(.169,.187,POLISH),(.49,.12,MAHOGANY),
             (.68,.291,POLISH),(.768,.843,MAHOGANY),(.844,.842,BRASS),(.854,.001,POLISH)],16)
        readinglamp(s,m,p+V((.284,.164,.867)))
        pot=p+V((-.23,-.054,.862))
        ell(s,pot+Z*.173,(.188,.142,.158),PAPER)
        cyl(s,pot+Z*.337,.113,.027,BRASS)
        pipe(s,pot+V((-.151,0.,.162)),pot+V((-.309,0.,.299)),.048,PAPER)
        for dx in (-.24,.29):
            a=p+V((dx,-.422,.869));cyl(s,a,.117,.016,LIME);cyl(s,a+.056*Z,.079,.093,PAPER)
        # Mantel and glowing inset fire, gesso-framed domestic still life.
        pl(s,x,350.208,z+.788,2.576,.89,1.57,PLINTH)
        pl(s,x,349.695,z+.593,1.69,.19,1.174,EBONY)
        pl(s,x,350.,z+1.63,2.939,1.11,.19,OAK)
        for h in (.232,.488):pl(s,x,349.518,z+h,1.92,.09,.046,INK)
        for i in range(11):
            a=V((x+.139*(i-5),349.57,z+.266))
            ell(s,a,(.096,.082,.297+.12*sin(i*4.)),('D36418',7))
        for w,h,D,M in ((2.33,1.57,350.745,BRONZE),(2.17,1.441,350.615,EBONY),(1.994,1.262,350.527,('42555B',14))):
            pl(s,x,D,z+2.964,w,.136,h,M)
        ell(s,(x+.34,350.431,z+3.184),(.25,.044,.249),('BDA575',14))
        for i in range(9):
            ell(s,(x+(i-4)*.181,350.387,z+2.682),(.213,.021,.275+sin(i*2.6)*.129),('48523F',1))
        pl(s,x,346.12,z+.015,4.41,3.91,.024,VELVET)
    # Slim writing desk near side window and brass-framed terrestrial globe.
    for x in (-408.09,-387.66,-420.2):
        for sg in (-1,1):
            p=V((x+sg*.89,345.34,z));box(s,p+Z*.422,(.306,.72,.851),MAHOGANY)
        pl(s,x,345.34,z+.87,2.443,.98,.144,OAK)
        pl(s,x-.217,345.07,z+.959,.663,.421,.021,PAPER)
        readinglamp(s,m,(x+.68,345.12,z+.944))
        p=V((x-.721,345.28,z+1.436))
        pipe(s,p-Z*.478,p,.041,BRONZE)
        ball(s,p,.291,('587678',14))
        s.loop(p,.359,.022,*BRASS,rx(pi*.5)@ry(.312),n=18)
def stepped(s,m):
    for i in range(9):
        z=GROUND+(i+1)*.15;y=336.013+(i+.5)*.349
        pl(s,MANOR,y,z*.5,6.718,.353,z,PLINTH)
        pl(s,MANOR,y-.019,z-.029,6.832,.388,.058,MILK)
    pl(s,-403.,341.28,NOBLE*.5,43.84,4.26,NOBLE,BATH)
    pl(s,-403.,341.26,NOBLE-.076,43.94,4.278,.152,LIME)
    for sg in (-1,1):
        x=MANOR+sg*3.207
        ballustrade(s,(x,336.17,.244),(x,339.21,NOBLE))
        ballustrade(s,(x,339.33,NOBLE),(-424.69 if sg<0 else -381.39,339.33,NOBLE))
        lantern(s,m,(x,336.163,1.498),.76)
        for u in (2.697,1.998):
            p=V((MANOR+u*sg,340.909,NOBLE))
            m.lathe(p,[(0.,.358,None),(.163,.393,BATH),(.281,.351,LIME),(.333,.274,BATH),
                (4.379,.238,MILK),(4.478,.307,BATH),(4.548,.339,LIME),(4.744,.409,STONE)],16)
            box(s,p+Z*4.786,(.866,.87,.213),LIME)
    pl(s,MANOR,342.,6.477,7.94,3.76,.517,BATH)
    pl(s,MANOR,342.,6.82,8.083,3.856,.218,MILK)
    f=Face(s,m,(MANOR,340.038,NOBLE))
    f.m.tri(f.P(-4.,5.437),f.P(4.,5.437),f.P(0.,7.016),BATH)
    for u in (-1.,1.):f.L((4.144*u,5.453,.129),(0.,7.113,.129),.259,MILK)
    f.C(0.,6.049,.078,.511,.267,STONE)
    f.ring(0.,6.049,.232,.449,.056,GOLD,24)
    for i in range(6):
        a=i*pi/3;f.ring(.22*cos(a),6.049+.22*sin(a),.236,.136,.043,LIME,12)
    lantern(s,m,(MANOR,341.614,4.778),1.093)
    pipe(s,(MANOR,341.614,5.896),(MANOR,341.614,6.341),.041,INK)
    f=Face(s,m,(MANOR,343.046,NOBLE))
    f.B(0,2.228,.167,4.661,4.456,.42,FOREST)
    for sg in (-1,1):
        u=sg*.842
        f.B(u,1.819,.411,1.642,3.638,.149,FOREST)
        for h,H in ((.615,.76),(1.471,.47),(2.644,1.517)):
            f.B(u,h,.51,1.413,H,.119,FOREST)
            f.B(u,h,.594,1.238,H-.167,.09,EBONY)
            f.B(u,h,.639,1.091,H-.241,.056,FOREST)
        f.B(2.048*sg,2.423,.396,.417,2.123,.096,WARM)
        for i in range(8):f.B(2.048*sg,1.524+i*.283,.491,.419,.034,.104,FOREST)
        f.B(.253*sg,1.353,.676,.194,.783,.049,BRONZE)
        f.C(.242*sg,1.37,.753,.081,.159,BRASS)
        f.B(.346*sg,1.373,.836,.258,.046,.072,GOLD)
        f.C(u,2.897,.646,.123,.26,BRASS);f.ring(u,2.698,.832,.197,.038,GOLD,21)
        if sg<0:f.B(u,1.48,.68,.667,.134,.088,BRASS)
        else:
            f.C(u,1.48,.702,.157,.077,BRONZE);f.C(u,1.48,.77,.095,.092,GOLD)
        for k in (-1.,1.):
            for zh in (.399,1.962,3.206):f.C(u+.58*k,zh,.708,.024,.027,BRASS)
    f.B(0,3.969,.491,3.471,.465,.087,WARM)
    for j in range(-5,6):f.B(j*.299,3.969,.55,.044,.47,.068,INK)


def residence(s,m):
    x=-403.;y=343.;w=44.;d=22.31
    # The salon is a hollow 8.4m deep band. Upper reception and attic floors are opaque.
    pl(s,x,358.32,3.182,w,13.97,6.371,CLAY)
    pl(s,x,y+d*.5,10.836,w,d,9.524,CLAY)
    for sg in (-1,1):
        pl(s,x+sg*21.783,347.28,3.18,.437,8.594,6.412,BATH)
    pl(s,x,343.064,1.018,w,.554,2.071,BATH)
    pl(s,x,347.409,.661,w,8.404,1.329,PLINTH)
    f=Face(s,m,(x,y,0.))
    f.B(0.,6.065,.25,44.27,.33,.821,BATH)
    f.B(0.,6.268,.32,44.68,.317,.849,MILK)
    cells=[(-420.6,4.296),(-413.48,4.634),(-407.845,3.882),(-401.,4.912),(-394.21,4.512),(-387.69,4.286)]
    prev=-425.
    for j,(cx,W) in enumerate(cells):
        u=cx-x
        a=cx-.5*W;b=cx+.5*W
        f.B(.5*(a+prev)-x,3.986,-.163,a-prev,4.037,.665,BATH)
        if j!=3:
            sash(f,u,2.146,W,3.72,.145,True)
            drapes(f,u,W,VELVET if j%2 else GREEN)
        for z,H in ((7.447,2.971),(11.91,2.331)):
            for side in (-1,1):
                sash(f,u+side*1.244,z,1.538,H,.078,False,((j*2+int(z)+side)%5 in (0,2)))
        prev=b
    f.B((prev-381.)*.5-x,3.963,-.163,-381.-prev,4.097,.667,BATH)
    for z,w0,h,D,M in ((6.716,44.7,.468,.66,STONE),(6.93,45.26,.181,.826,LIME),
                  (11.19,44.65,.208,.51,STONE),(14.846,44.66,.201,.665,LIME),
                  (15.26,45.19,.38,.8,BATH),(15.661,45.64,.31,1.023,MILK)):
        f.B(0,z,D*.37,w0,h,D,M)
    for n in range(43):f.B(n*1.026-21.546,15.489,.82,.406,.395,.411,STONE)
    for sg in (-1,1):
        side=Face(s,m,(x+sg*22.,354.23,0.),sg*pi/2)
        for i in range(5):
            for z,H in ((2.468,2.961),(7.41,2.881),(11.92,2.28)):
                sash(side,(i-2)*4.13,z,1.94,H,.032,False,i%3==0)
        for zz in (1.,6.44,11.1,15.51):side.B(0,zz,.249,22.53,.346,.612,LIME)
        for j in range(16):f.B(sg*21.62,1.5+j*.89,.209,1.37 if j%2 else .83,.855,.478,BATH)
    back=Face(s,m,(x,365.41,0.),pi)
    for z in (2.023,7.363,11.888):
        for k in range(10):
            sash(back,(k-4.5)*4.13,z,2.16,2.54,.093,False,(k+int(z))%4==0)
    # Tall asymmetrical bay and full hipped slate roof. Flashings cast a fine shadow line.
    for k in range(4):
        axis=k*pi/2;w0,d0=(44.99,23.65) if k%2==0 else (23.65,44.99)
        F=Face(s,m,(x,354.19,0.),axis)
        def P(u,t):return F.P((w0*.5-4.91*t)*u,15.71+4.9*t,d0*.5-4.91*t)
        m.q(P(-1,0),P(1,0),P(1,1),P(-1,1),TILE)
        for j in range(13):bar(s,P(j/6.-1,0),P(j/6.-1,1),.097,LEAD)
    pl(s,x,354.19,20.66,35.17,13.81,.17,BLUE)
    for i in range(-2,3):
        u=i*7.85
        f.B(u,17.04,-1.317,2.614,2.807,3.39,BLUE)
        f.B(u,17.13,.449,2.082,1.961,.238,DARK)
        f.B(u,17.18,.602,.094,1.944,.14,STONE)
        f.B(u,17.19,.602,2.082,.084,.14,STONE)
        m.tri(f.P(u-1.57,18.39,.61),f.P(u+1.57,18.39,.61),f.P(u,19.831,.61),BATH)
        for sg in (-1,1):
            f.L((u+sg*1.662,18.367,.642),(u,19.816,.642),.264,MILK)
            m.q(f.P(u+sg*1.567,18.377,.51),f.P(u,19.788,.51),f.P(u,19.788,-4.917),f.P(u+sg*1.567,18.377,-4.917),TILE)
    for X,Y in ((-420.6,351.74),(-406.37,359.26),(-385.41,352.74)):
        pl(s,X,Y,20.751,2.14,1.12,5.81,HARTH)
        for z in (21.71,23.35):pl(s,X,Y,z,2.411,1.233,.21,BATH)
        for dx in (-.66,0,.66):
            cyl(s,(X+dx,Y,24.11),.213,1.29,TERRA)
            cyl(s,(X+dx,Y,24.64),.276,.219,HARTH)
    stepped(s,m);interior(s,m);parlour(s,m)
def orangery(s,m):
    # Cast-iron conservatory. A filigree frame, open and planted rather than an opaque skybox.
    x=-434.;y=353.74;w=15.1;d=11.6
    pl(s,x,y,.414,w,d,.784,BATH)
    for j in range(4):
        L,D=(w,d) if not j%2 else (d,w)
        f=Face(s,m,(x,y,0.),j*pi*.5)
        for n in range(14):
            u=L*(n/13-.5)
            f.B(u,2.647,D*.5,.078,4.318,.122,FOREST)
            f.L((u,4.806,D*.5),(u*.61,6.972,D*.226),.094,LEAD)
        for z in (1.187,3.739,4.781):f.B(0,z,D*.5,L,.069,.141,FOREST)
        for q in (-1,1):
            f.L((q*L*.5,4.81,D*.5),(q*L*.305,6.973,D*.226),.179,BRASS)
    pl(s,x,y,7.037,w*.628,d*.473,.177,FOREST)
    for j in range(6):
        q=-439.42+j*2.176;c=V((q,y-.353,.812))
        m.lathe(c,[(0,.417,None),(.27,.454,HARTH),(.78,.714,TERRA),(.94,.739,HARTH),(.97,.142,OAK)],10)
        for k in range(9):
            a=k*tau/9.;b=c+V((1.08*cos(a),sin(a),2.231+.451*sin(q*k)))
            pipe(s,c+Z*.824,b,.034,FOREST)
            ell(s,b,(.711,.413,.681),('475335' if j%2 else '385141',10),a)
def parlour(s,m):
    # Lit ivory brocade, contrasting low parquet. Small objects are physical, not symbols.
    rng=Random(957)
    for X in (-413.62,-392.91):
        for u in (-1.,1.):
            for w in (1.87,2.031):
                pl(s,X+w*u,346.12,NOBLE+.035,.053,3.64,.013,BRONZE)
                pl(s,X,346.12+u*(w-.24),NOBLE+.036,4.083,.047,.014,BRONZE)
        for k in range(23):
            a=k*pi/11.5
            pl(s,X+1.53*cos(a),346.12+1.05*sin(a),NOBLE+.033,.181,.131,.015,('97724F',10))
        for u in (-1.,1.):
            # Reflection painted into the rear cabinet aperture.
            a=V((X+u*1.373,349.312,NOBLE+1.131))
            bar(s,a,a-Z*1.026,.048,BRASS)
            lantern(s,m,a,.581)
        for j in range(9):
            u=(j-4)*.201
            pl(s,X+u,349.459,NOBLE+.36,.025,.067,.586,INK)
        p=V((X-1.886,347.9,NOBLE))
        m.lathe(p,[(0,.204,None),(.286,.234,('285456',14)),(.334,.248,PAPER),(.418,.301,('2D454C',14)),(.477,.313,GOLD)],12)
        for j in range(16):
            a=tau*j/16.
            q=V(pt(p,rng.uniform(.233,.557),a,rng.uniform(.73,1.253)))
            pipe(s,p+Z*.39,q,.017,MOSS)
            ell(s,q,(.239,.095,.074),(rng.choice(('475D39','677444','535A36')),10),a)
        a=V((X+1.953,347.764,NOBLE))
        pl(s,a[0],a[1],a[2]+.62,.771,.571,.075,MAHOGANY)
        for k in range(4):
            if k<4:pl(s,a[0]+.32*(2*(k%2)-1),a[1]+.23*(2*(k//2)-1),a[2]+.31,.042,.046,.61,EBONY)
            if k<3:
                box(s,a+Z*(.701+k*.102),(.376,.273,.082),(('8B7752','425446','862F28')[k],1),.216*k)
        # Gasoliers seen obliquely from the private terrace.
        c=V((X,347.02,5.17))
        pipe(s,c,c+Z*1.04,.036,BRONZE)
        ball(s,c,.136,BRASS)
        for j in range(5):
            v=V(pt(c,.611,j*tau/5,-.15))
            pipe(s,c,v,.032,GOLD);cyl(s,v,.094,.105,BRONZE)
            ell(s,v+.122*Z,(.113,.113,.151),('AC8149',4))
def service(s,m):
    # Tradesmen turn into a screened brick yard. Modest separate stair, goods hatch and copper call bell.
    for X in (-366.41,-353.64):
        pl(s,X,327.29,.812,.51,15.87,1.611,HARTH)
        pl(s,X,327.29,1.678,.662,15.981,.134,BATH)
    pl(s,-369.21,350.7,4.32,23.78,20.32,8.67,TERRA)
    pl(s,-369.21,350.7,8.788,24.21,20.684,.376,PLINTH)
    g=Face(s,m,(-369.21,340.46,0.))
    g.B(0,4.542,.19,23.93,.25,.57,STONE);g.B(0,8.43,.247,24.172,.29,.69,BATH)
    for u in (-9.51,-6.1,-2.66,1.08,4.32,8.97):
        sash(g,u,5.36,1.527,2.234,.053,False,u<0.)
        if u<7:sash(g,u,1.63,1.691,2.067,.067,False,False)
    # Lower kitchen window with safety guard, boot scraper and service door.
    u=9.22
    g.B(u,1.749,.224,1.798,2.936,.312,OAK)
    g.B(u,2.381,.392,1.349,.813,.094,WARM)
    for k in range(6):g.B(u-.587+.231*k,2.377,.47,.039,.826,.051,INK)
    for k in range(7):g.B(u-.625+k*.206,1.14,.423,.192,1.354,.061,('38443F',1))
    for h in (.68,1.674):g.B(u,h,.501,1.431,.082,.098,INK)
    g.C(u+.53,1.559,.591,.074,.134,BRONZE)
    for sg in (-1.,1.):g.B(u+sg*.89,1.81,.32,.216,2.79,.421,PLINTH)
    g.B(u,3.307,.47,2.382,.216,1.212,STONE)
    g.B(u,3.484,.512,2.537,.159,1.428,LEAD)
    for i in range(2):pl(s,-359.99,339.331+i*.34,.175+i*.152,2.429,.352,.152,BATH)
    pl(s,-359.99,340.023,.207,2.54,.399,.393,STONE)
    x=-361.442
    bar(s,(x,340.47,2.273),(x,339.947,2.273),.072,BRASS)
    m.lathe((x,339.992,1.919),[(0.,.181,None),(.056,.184,GOLD),(.184,.109,BRONZE),(.279,.096,GOLD),(.321,.028,PATINA)],12)
    pipe(s,(x,339.996,1.876),(x,339.996,1.296),.014,BRONZE);ball(s,(x,339.992,1.273),.051,BRASS)
    for X in (-366.081,-358.474):
        pipe(s,(X,340.041,.234),(X,340.041,8.91),.088,WROUGHT)
        for h in (1.,3.,5.,7.):cyl(s,(X,340.041,h),.138,.173,INK)
    for i in range(3):
        A=-364.85+i*.826
        for j in range(2 if i==0 else 1):
            p=V((A,339.69,.101+.601*j));box(s,p+Z*.287,(.763,.591,.581),OAK)
            for z in (.066,.49):box(s,p+Z*z,(.807,.631,.098),POLISH)
            for k in range(3):
                c=p+V((-.222+.199*k,-.079,.625))
                m.lathe(c,[(0,.075,None),(.212,.078,MILK),(.26,.046,MILK),(.308,.039,STONE)],9)
    for i in range(2):
        p=V((-355.782,330.61+2.144*i,.129))
        m.lathe(p,[(0.,.388,None),(.193,.462,OAK),(.24,.47,INK),(.777,.49,POLISH),(.851,.486,INK),
            (1.122,.422,OAK),(1.26,.449,INK),(1.27,.036,EBONY)],14)
    for j in range(2):
        x=-376.05+j*12.43
        pl(s,x,351.982,11.46,1.48,1.389,6.29,HARTH)
        pl(s,x,351.982,14.57,1.82,1.67,.24,STONE)
        for dx in (-.37,.37):cyl(s,(x+dx,351.982,14.972),.264,.641,CLAY)


def clarence(s,m):
    """A private liveried brougham. Locally reuses the city's own horse/rim library;
    individual stationary stance, shafts, pair coupling and coach body are built here."""
    from bk_transit import Assembly,horse,roadwheel,promote
    A=Assembly()
    P=V((-391.6,331.48,GROUND))
    def p(x,y,z):return P+V((x,y,z))
    def B(x,y,z,w,d,h,C):box(s,p(x,y,z),(w,d,h),C)
    for j,dx in enumerate((-1.75,.472)):
        r=.742 if not j else .592
        pipe(s,p(dx,-1.048,r),p(dx,1.048,r),.097,WROUGHT)
        for side in (-1,1):A.place(roadwheel(r,2),p(dx,side*.984,r),ry(.61*j))
    for zz,w,d,h,C in ((.813,3.4,1.53,.238,INK),(.986,3.1,1.638,.19,POLISH),
                (1.312,2.89,1.59,.568,FOREST),(1.598,2.96,1.644,.047,GOLD),
                (2.387,2.964,1.659,.137,FOREST),(2.507,3.157,1.748,.142,EBONY)):
        B(-.826,0,zz,w,d,h,C)
    ell(s,p(-.826,0,2.578),(1.548,.829,.173),INK)
    B(-2.16,0,1.976,.12,1.428,.884,FOREST);B(.545,0,1.941,.127,1.422,.893,FOREST)
    for sg in (-1,1):
        for x in (-2.124,-1.462,-.367,.472):
            B(x,.766*sg,1.957,.094,.101,.947,EBONY)
            B(x,.832*sg,1.951,.027,.041,.828,BRASS)
        for x in (-1.928,.226):
            B(x,.731*sg,1.968,.379,.063,.741,VELVET)
        B(-.876,.831*sg,1.265,1.114,.074,.521,FOREST)
        B(-.88,.936*sg,.593,.975,.426,.103,INK)
        B(-.88,1.139*sg,.635,.944,.047,.063,BRASS)
        B(-.524,.892*sg,1.47,.189,.049,.049,GOLD)
        for h in (1.079,1.512):
            B(-.869,.892*sg,h,1.086,.041,.029,GOLD)
        s.cyl(p(-.866,.894*sg,1.301),.152,.044,*BRONZE,rx(pi/2))
        s.cyl(p(-.866,.931*sg,1.301),.101,.046,*INK,rx(pi/2))
        for j in range(4):
            ball(s,p(-.866+.051*cos(j*pi/2),.953*sg,1.301+.051*sin(j*pi/2)),.035,GOLD)
        ell(s,p(-.827+sg*.828,0.,1.512),(.281,.678,.25),VELVET)
        B(-.827+sg*1.126,0.,1.799,.164,1.396,.619,GARNET)
        for i in (-2,-1,0,1,2):ball(s,p(-.827+sg*1.031,.241*i,1.819),.027,BRASS)
        B(.359,.872*sg,1.744,.211,.179,.098,WROUGHT)
        lantern(s,m,p(.368,.873*sg,1.796),.503)
        bar(s,p(-2.427,sg*.784,.668),p(-1.281,sg*.784,.881),.071,BRONZE)
        bar(s,p(-1.281,sg*.784,.881),p(.885,sg*.784,.633),.081,WROUGHT)
    B(.926,0,1.294,.896,1.21,.154,FOREST)
    B(.911,0,1.423,.867,1.27,.189,EBONY)
    B(1.3,0,.788,.559,1.163,.113,INK)
    # Coachman's cutaway coat, folded gloved hands, top hat and livery band.
    ell(s,p(.908,0.,1.829),(.21,.255,.41),('2C3340',10))
    ell(s,p(.965,.0,2.272),(.121,.113,.159),('AD8063',11))
    cyl(s,p(.958,0,2.396),.201,.031,INK);cyl(s,p(.942,0,2.503),.143,.222,INK)
    cyl(s,p(.942,0,2.439),.149,.034,BRONZE)
    for side in (-1,1):
        pipe(s,p(.933,.107*side,1.564),p(1.304,.149*side,1.369),.11,('29292B',10))
        pipe(s,p(1.304,.149*side,1.369),p(1.368,.159*side,.904),.084,EBONY)
        ell(s,p(1.457,.161*side,.879),(.167,.094,.081),INK)
        pipe(s,p(.961,.198*side,2.063),p(1.051,.227*side,1.826),.086,('2C3340',10))
        pipe(s,p(1.051,.227*side,1.826),p(1.323,.107*side,1.883),.069,('2C3340',10))
        ball(s,p(1.329,.107*side,1.882),.064,EBONY)
    for j,q in enumerate((-.559,.559)):
        kind=(1,3)[j];h=P+V((.93,q,0))
        A.place(horse(kind,2),h)
        from bk_transit import HORSE_PAINT
        C=(HORSE_PAINT[kind],11)
        for k in (-1.,1.):
            for fr in (-1.,1.):
                a=2.846 if fr>0 else 1.79
                b=a+(.028 if fr>0 else -.219)
                b+=.067*k
                c=b+(.019 if fr>0 else .064)+k*.12
                q0=h+V((a,.213*k,1.29))
                q1=h+V((b,.214*k,.626));q2=h+V((c,.236*k,.179))
                pipe(s,q0,q1,.086,C)
                ell(s,q1,(.083,.081,.124),C)
                pipe(s,q1,q2,.056,('3B2C28',11))
                ell(s,q2,(.074,.07,.096),('493529',11))
                ell(s,h+V((c+.028,.236*k,.084)),(.117,.081,.084),INK)
            pipe(s,p(1.247,.169*k,1.875),h+V((1.687,.318*k,1.521)),.012,EBONY)
            pipe(s,h+V((1.687,.318*k,1.521)),h+V((3.576,.149*k,1.63)),.012,EBONY)
        pipe(s,p(1.223,.618*(2*j-1),.814),h+V((2.713,.376*(2*j-1),1.238)),.024,OAK)
    pipe(s,p(.52,.0,.873),p(3.85,0.,1.111),.056,EBONY)
    pipe(s,p(3.83,-.982,1.109),p(3.83,.982,1.109),.053,BRONZE)
    instances,tri,_=A.finish();promote(s,instances)
    return tri
@lru_cache(1)
def build():
    s=Shapes();m=Mesh();garden(s,m);gate(s,m);residence(s,m);orangery(s,m);service(s,m)
    horses=clarence(s,m)
    return s,np.concatenate([m.pack(),horses])
def fixed(s):
    pieces,_=build()
    for a,b in zip(s.parts,pieces.parts):a.extend(b)
def mesh():return build()[1]
def private_walk():
    return [(MANOR,308.,0.),(MANOR,313.79,0.),(MANOR,314.,.134),(MANOR,316.74,.134),(MANOR,317.72,GROUND),(MANOR,318.82,GROUND),
        (MANOR,324.6,GROUND),(MANOR,332.,GROUND),(MANOR,335.926,GROUND)]+[
        (MANOR,336.013+(i+.5)*.349,GROUND+(i+1)*.15) for i in range(9)]+[
        (MANOR,339.38,NOBLE),(MANOR,340.36,NOBLE),(MANOR,341.47,NOBLE)]
def service_walk():
    return [(-359.98,308.,0.),(-359.98,313.79,.0),(-359.98,314.,.134),(-359.98,316.72,.134),(-359.98,317.72,.097),(-359.98,318.83,.097),
      (-359.98,327.68,.097),(-359.98,337.67,.099),(-359.98,339.112,.099),
      (-359.98,339.331,.251),(-359.98,339.671,.403),(-359.98,339.725,.403)]
if __name__=='__main__':
    s,t=build()
    print('Queen house',sum(map(len,s.parts)),'instances',len(t)//3,'triangles')
    assert np.isfinite(t).all() and all(np.isfinite(a).all() for a in s.freeze())
