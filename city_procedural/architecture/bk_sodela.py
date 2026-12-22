"""Sodela: court on the ridge | optional asset, independent of the locked Backlund blocks.

Source context only: Lord of Mysteries 452, official English, accessible opening.
https://www.webnovel.com/book/11022733006234505/38371185846704232
High royal district, many great halls, tall Gothic towers; Townshend Street is between
West and Empress boroughs; Bell of Order in sight. The massing and ornament are our
fan-film art direction, not a diagram, a claim about canon sizes, or a real building.
Coordinates are the approved art map, north = +Y. One module. No external assets.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'edit'))
import numpy as np
from math import pi,tau,sin,cos,atan2,sqrt
from functools import lru_cache
from random import Random
from coal import Shapes
from bk_arch import Face,Mesh,box,bar,pipe,cyl,ball,pt,rz,rx,ry,V,Z,dial
GOLD=('CC9853',2);PATIN=('8A6439',2);BELL=('9A5B30',2);GLINT=('FFDB95',2)
CROWN=('C39E6B',3);INSET=('6F5E56',0);STONE=('917E6A',3);COLONNADE=('B9A488',3)
LIGHT=('D5C1A2',3);SHADOW=('504849',0);PORTLAND=('786659',3)
ROOF=('3F3942',9);COPPER=('9F6B43',2);COPSE=('604637',2);BRASS=('BD8647',2)
DARK=('29242C',17);MULLION=('45342D',1);GILT=('E7B66B',2)
WINDOW=('EAAB60',4);PALE=('CBD6DA',12);HONEY=('D0914E',4);GAS=('FFC470',5)
IRON=('38303A',6);VELVET=('702C34',10);RED=('8E4B42',1)
P=V((-230.,322.,0.))
def slab(s,p,w,d,z,h,C):
    box(s,V(p)+Z*z,(w,d,h),C)
def fin(s,m,p,h,r):
    # Panelled shaft with stepped terminal, hollow-looking gold finial.
    m.lathe(p,[(0.,r*1.09,None),(.12*h,1.04*r,COLONNADE),(.42*h,.82*r,STONE),
           (.468*h,1.01*r,LIGHT),(.51*h,.886*r,CROWN),(.82*h,.237*r,PORTLAND),
           (.875*h,.17*r,GOLD),(.943*h,.321*r,GILT),(h,.02*r,GOLD)],6,pi/6)
def pointed(f,x,z,d,w,h,C,hi=False):
    # Two-centred traceried fenestration. Glazed opening is set behind dressed projecting mouldings.
    r=w*.5;z0=z+h-w*.79
    f.B(x,z+.5*(h-w*.79),d,w,h-w*.79,.14,C)
    f.B(x,z-.08,d+.041,w+.34,.2,.389,COLONNADE)
    f.B(x,z+(h-w*.79)*.59,d+.115,w,.127,.14,MULLION)
    f.B(x,z+(h-w*.7)*.5,d+.111,.117,h-w*.71,.144,MULLION)
    for sg in (-1.,1.):
        f.B(x+sg*(r+.094),.5*(z+z0),d+.071,.217,z0-z,.32,COLONNADE)
        x0=x+sg*r;zz=z0
        steps=6 if hi else 3
        for k in range(1,steps+1):
            a=pi*k/(3*steps);u=x+sg*r*(2*cos(a)-1.);v=z0+r*1.82*sin(a)
            f.m.q(f.P(x,zz,d+.071),f.P(x0,zz,d+.071),f.P(u,v,d+.071),f.P(x,v,d+.071),C)
            f.L((x0,zz,d+.18),(u,v,d+.18),.181,LIGHT if hi else COLONNADE)
            x0,zz=u,v
    if hi:
        f.ring(x,z0+.3*r,d+.152,r*.42,.084,PORTLAND,12)
        for sg in (-1,1):
            f.band(x+sg*r*.5,z0,d+.17,r*.447,.092,MULLION,8,0.,pi,.093)
def crest(s,m,p,h=6,w=2.4):
    # Strong silhouettes remain legible from the shallow street lens.
    m.lathe(p,[(0,w*.57,None),(.08*h,w*.639,LIGHT),(.119*h,w*.618,PORTLAND),
        (.56*h,w*.54,STONE),(.601*h,w*.62,LIGHT),(.66*h,w*.46,CROWN),
        (.896*h,w*.14,ROOF),(.94*h,w*.119,GOLD),(h,.017,GILT)],8,pi/8)
    ball(s,V(p)+Z*.963*h,w*.097,GOLD)
def mansion(s,m,x,y,w,d,z,H,seed,tiers=2,roof='hip'):
    # Perpendicular tracery along both royal fronts, unifying the otherwise staggered wings.
    p=V((x,y,z));rng=Random(seed)
    slab(s,p,w,d,H*.495,H,PORTLAND)
    for v,b,t,M in ((.052,1.14,1.12,INSET),(.112,.86,.51,COLONNADE),
            (.927,.64,.69,STONE),(.969,1.32,.56,LIGHT),(.994,.86,.38,CROWN)):
        slab(s,p,w+b,d+b,H*v,t,M)
    for j in range(4):
        a=j*pi*.5
        L,D=(w,d) if j%2==0 else (d,w)
        f=Face(s,m,p-rz(a)[:,1]*D*.5,a)
        count=max(3,int(round(L/5.82)));dx=L/count
        if j in (0,3):
            for row in range(tiers):
                deep=H*.756/tiers
                z0=H*.14+row*deep
                f.B(0,z0-.36,.282,L+.69,.412,.794,STONE)
                for n in range(count):
                    u=dx*(n+.5)-L*.5;col=rng.choices([DARK,HONEY,WINDOW],[.43,.43,.14])[0]
                    pointed(f,u,z0+.13,.07,min(dx*.58,deep*.54),deep*.884,col)
            for q in range(count+1):
                u=q*dx-L*.5
                if x==-281. and j==3 and abs(u)<3.2:continue
                f.B(u,H*.51,.41,.859,H*.87,1.027,STONE)
                f.B(u,H*.54,.89,.372,H*.79,.349,COLONNADE)
                if not q%2:fin(s,m,f.P(u,H*.97,.37),5.42,.648)
        else:
            for n in range(count):
                u=dx*(n+.5)-L*.5
                f.B(u,H*.56,.134,dx*.536,H*.68,.16,DARK if n%3 else HONEY)
                f.B(u,H*.56,.25,.211,H*.678,.197,INSET)
        for q in range(count*2):
            u=-L*.5+L*(q+.5)/(2*count)
            f.B(u,H*1.013,.27,dx*.314,1.31,.79,STONE)
    if roof=='hip':
        for j in range(4):
            r=j*pi*.5
            W,D=(w,d) if j%2==0 else (d,w)
            f=Face(s,m,p,r)
            ridge=min(10.,min(w,d)*.36)
            def Q(k,q):
                return f.P((W*.5-.66-k*min(W,D)*.287)*q,H+k*ridge,D*.5-.66-k*min(W,D)*.287)
            m.q(Q(0,-1.),Q(0,1.),Q(1.,1.),Q(1.,-1.),ROOF)
            for sg in (-1,1):
                bar(s,Q(0,sg),Q(1,sg),.51,COPPER)
        slab(s,p,w-1.31-min(w,d)*.57,d-1.31-min(w,d)*.57,H+ridge,.53,COPSE)
def dome(s,m,p,r,h,C=COPPER,lantern=True):
    """A ribbed tawny copper dome with lead rolls. Deliberately distinct from high church spires."""
    p=V(p)
    m.lathe(p,[(-.1,r*.94,None),(.027*h,r*1.032,STONE),(.064*h,r*1.044,LIGHT),
               (.097*h,r,CROWN),(.217*h,r*.997,PORTLAND),(.25*h,r*1.04,STONE),
               (.286*h,r*1.046,GOLD),(.31*h,r,COPSE)],24,pi/24)
    for n in range(12):
        a=tau*n/12;f=Face(s,m,pt(p,r*.994,a),a+pi/2)
        f.B(0,h*.152,.01,r*.266,.119*h,.168,HONEY if n%3 else DARK)
        f.B(0,h*.153,.152,.123,.12*h,.167,MULLION)
        f.B(.233*r,h*.155,.078,r*.066,.147*h,.3,COLONNADE)
    prof=[(.295*h,r,None)]
    for k in range(1,9):
        v=k*pi/16
        prof.append((h*(.295+.541*sin(v)),r*(.182+.825*cos(v)),C))
    m.lathe(p,prof,24,pi/24)
    for i in range(12):
        a=(i+.25)*pi/6
        for (u,l,_),(v,j,_) in zip(prof,prof[1:]):
            bar(s,pt(p,l+.024,a,u),pt(p,j+.024,a,v),max(.119,r*.022),GOLD)
    if lantern:
        m.lathe(p,[(.817*h,r*.24,None),(.848*h,r*.241,BRASS),(.908*h,.18*r,WINDOW),
            (.927*h,.202*r,COPSE),(.949*h,.094*r,GOLD),(.995*h,.01*r,BRASS)],12)
        for i in range(6):
            a=i*pi/3;bar(s,pt(p,r*.19,a,.85*h),pt(p,r*.19,a,.914*h),r*.04,PATIN)
        ball(s,p+Z*h,.061*r,GLINT)
def palace_foundation(s,m):
    # Raised stone ridge, ashlar cap, terrace-front arched service entrances.
    for x,y,w,d,h in [(-230.,321.7,144.,105.8,6.8),(-230.,321.7,141.4,102.,12.2),
                         (-229.7,321.,136.2,99.,18.31),(-230.2,321.,129.05,95.7,25.15),
                         (-220.,333.,98.,69.,33.7)]:
        p=(x,y,0.)
        slab(s,p,w,d,(h-.64)*.5,h+.66,INSET if h<17 else PORTLAND)
        slab(s,p,w+.67,d+.61,h-.37,.76,COLONNADE)
        slab(s,p,w+.71,d+.67,h,.2,STONE)
    rng=Random(191)
    for j in (0,3):
        A=j*pi/2;L,D=(136.8,99.) if j==0 else (99.,136.8)
        F=Face(s,m,P-rz(A)[:,1]*D*.5,A)
        for k in range(11):
            u=(k-5)*L/11.9
            if j==3 and abs(u)<19:continue
            F.B(u,10.68,.92,3.31,13.64,2.94,PORTLAND)
            F.B(u,17.12,1.12,3.72,.75,3.36,STONE)
            if k<10:
                q=u+L/23.8
                pointed(F,q,12.38,.694,3.37,5.18,WINDOW if k%3==1 else DARK)
        # Crescent of low gas standards, no floating illumination.
        for k in range(9):
            q=F.P((k-4)*L/9.68,25.32,-3.31)
            if j==3 and abs(q[1]-318.5)<19:continue
            cyl(s,q+Z*1.57,.141,3.37,IRON);cyl(s,q+Z*3.26,.39,.316,GOLD)
            ball(s,q+Z*3.73,(.357,.357,.573),WINDOW)
            cyl(s,q+Z*4.21,.419,.159,IRON)

# The western royal entrance is scaled to feet rather than long-lens architecture.
# Eight banks of 34 x .32m treads, a 14-step approach, and true landings.
# Two opposed ceremonial paths share the same entry and the same arrival.
STAIR_X=(-306.55,-303.35,-300.15,-296.95)
WEST_Y=318.5
def court_walk(branch=1):
    """Visitor trace on top surfaces; branch=+1 or -1. Add 1.65m to each z for standing eyes."""
    y=WEST_Y;X=STAIR_X
    out=[(-314.84,y,0.)]
    for i in range(14):out.append((-314.62+.36*(i+.5),y,(i+1)*.165))
    out.extend([(-309.,y,2.31),(X[0],y,2.31)])
    rise=(25.25-2.31)/136
    for j,x in enumerate(X):
        forward=(j%2==0)
        for i in range(34):
            yy=1.8+.32*(i+.5 if forward else 33.5-i)
            out.append((x,y+branch*yy,2.31+rise*(j*34+i+1)))
        landing=y+(13.72*branch if forward else 0)
        out.append((x,landing,2.31+rise*34*(j+1)))
        if j<3:out.append((X[j+1],landing,2.31+rise*34*(j+1)))
    out.extend([(-294.86,y,25.25),(-293.47,y,25.25)])
    return out
def balustrade(s,p,q):
    p=V(p);q=V(q)
    for h,r,M in ((.18,.105,INSET),(.96,.102,PATIN),(1.12,.094,LIGHT)):
        bar(s,p+Z*h,q+Z*h,r,M)
    n=max(2,round(np.linalg.norm(p-q)/.54))
    for j in range(n+1):
        v=p+(q-p)*j/n
        if j in (0,n):
            box(s,v+.54*Z,(.224,.224,1.2),STONE)
            box(s,v+1.152*Z,(.284,.284,.091),COLONNADE)
            ball(s,v+1.257*Z,.117,GOLD)
        else:
            cyl(s,v+.574*Z,.057,.97,INSET)
            ball(s,v+.55*Z,(.098,.098,.153),STONE)
def approach(s,m):
    y=WEST_Y;X=STAIR_X
    for i in range(14):
        z=.165*(i+1);x=-314.62+(i+.5)*.36
        slab(s,(x,y,0.),.36,5.69,z*.5,z,PORTLAND)
        slab(s,(x-.021,y,0.),.405,5.74,z-.027,.054,COLONNADE)
    slab(s,(-307.235,y,0.),4.69,6.57,1.155,2.31,STONE)
    # Tall lamp piers and the open ornamental gates, a balanced-set relief on each shoulder.
    for side in (-1.,1.):
        balustrade(s,(-314.48,y+side*2.776,.165),(-309.68,y+side*2.776,2.31))
        p=V((-308.92,y+side*2.464,2.31))
        for z,w,h,C in ((.33,1.22,.651,INSET),(.77,1.14,.251,LIGHT),(2.71,.968,3.72,STONE),
                (4.29,1.13,.22,CROWN),(4.52,1.31,.23,COLONNADE),(4.75,1.37,.24,SHADOW)):
            slab(s,p,w,w,z,h,C)
        f=Face(s,m,p+V((-.49,0.,0.)),-pi*.5)
        f.B(0,2.56,.041,.686,2.65,.139,INSET)
        f.B(0,2.56,.113,.573,2.54,.043,IRON)
        f.B(0,2.59,.14,.047,1.48,.061,GOLD)
        f.B(0,2.94,.15,.528,.058,.088,GOLD)
        for u in (-1,1):
            for k in (-1,1):f.L((u*.179,2.94,.17),(u*.179+k*.091,2.64,.168),.022,GOLD)
            f.band(u*.179,2.64,.17,.099,.036,GILT,12,pi,tau,.041)
        f.C(0,3.35,.167,.124,.11,GOLD)
        fin(s,m,p+Z*4.76,3.04,.51)
        q=V((-309.64,y+side*2.06,2.31))
        for d in (.25,.74,2.93,3.32):
            bar(s,q+Z*d,q+V((-1.97,side*.58,d)),.094,IRON)
        for i in range(10):
            v=q+V((-1.97*i/9.,side*.58*i/9.,0.))
            z=3.42+.53*(i/9.)**2
            cyl(s,v+Z*(.5*z),.042,z,IRON)
            ball(s,v+Z*z,(.081,.081,.171),GOLD)
        # Gaslight column on the outer string, actual lantern frame and crown.
        pos=V((-313.94,y+side*2.56,.426))
        m.lathe(pos,[(0,.247,None),(.12,.298,INSET),(.53,.219,IRON),(.79,.119,GOLD),
            (2.86,.074,IRON),(3.04,.174,PATIN),(3.16,.34,IRON),(3.71,.416,WINDOW),
            (3.83,.466,IRON),(4.,.128,IRON),(4.15,.024,GOLD)],8)
        ball(s,pos+Z*3.43,.298,GAS)
        for j in range(4):pipe(s,pt(pos,.335,j*pi*.5,3.12),pt(pos,.431,j*pi*.5,3.75),.026,IRON)
    rise=(25.25-2.31)/136
    for j,x in enumerate(X):
        up=(1 if j%2==0 else -1)
        z0=2.31+34*rise*j
        for sg in (-1,1):
            for k in range(34):
                yy=y+sg*(1.8+.32*((k if up>0 else 33-k)+.5))
                z=z0+rise*(k+1)
                slab(s,(x,yy,0.),3.185,.32,(z-.022)*.5,z-.022,STONE)
                slab(s,(x,yy-.017*up*sg,0.),3.21,.354,z-.035,.07,COLONNADE if k%3 else CROWN)
            for q in (-1.,1.):
                a=(x+q*1.495,y+sg*(1.96 if up>0 else 12.52),z0+rise)
                b=(x+q*1.495,y+sg*(12.52 if up>0 else 1.96),z0+34*rise)
                balustrade(s,a,b)
            if up>0:
                z=z0+34*rise;yy=y+sg*13.861
                slab(s,(x+1.60,yy,0.),6.394,2.366,z*.5,z,PORTLAND)
                slab(s,(x+1.60,yy,0.),6.41,2.38,z-.039,.078,STONE)
                balustrade(s,(x-1.49,y+sg*14.96,z),(x+4.694,y+sg*14.96,z))
        if j==1:
            z=z0+34*rise
            slab(s,(x+1.60,y,0.),6.394,3.61,z*.5,z,STONE)
            for a in (-1.48,4.69):balustrade(s,(x+a,y-1.73,z),(x+a,y+1.73,z))
    slab(s,(-295.33,y,0.),6.45,3.608,25.25*.5,25.25,STONE)
    f=Face(s,m,(-291.996,y,25.25),-pi/2)
    f.B(0,3.1,.117,6.98,6.31,.678,INSET)
    f.B(0,2.87,.546,4.43,5.81,.184,MULLION)
    for i in (-1.,1.):
        f.B(1.138*i,2.78,.647,2.15,5.62,.127,RED)
        for h in (1.5,4.05):
            f.B(1.138*i,h,.791,1.64,2.17,.221,MULLION)
            f.B(1.138*i,h,.899,1.32,1.88,.081,RED)
        f.B(.35*i,1.55,.904,.142,.926,.194,GOLD)
        f.C(1.138*i,3.97,.931,.41,.132,GOLD)
        f.B(2.61*i,3.14,.486,.66,6.65,1.13,COLONNADE)
    f.B(0,6.36,.614,7.48,.547,1.36,LIGHT)
    f.m.tri(f.P(-3.61,6.64,.935),f.P(3.61,6.64,.935),f.P(0.,9.16,.935),INSET)
    for i in (-1,1):f.L((3.78*i,6.68,1.),(0,9.28,1.),.338,CROWN)
    f.C(0,7.53,1.,.658,.22,BRASS)
    for q in (-1.,1.):
        for i in range(9):
            for u in (1.93,.27):f.C(q*u,.42+i*.592,.949,.039,.11,PATIN)
        f.C(1.138*q,3.97,1.01,.271,.178,INSET)
        f.C(1.138*q,3.97,1.141,.136,.127,BRASS)
        f.ring(1.138*q,3.64,1.229,.337,.069,GILT,24)
        f.B(q*.306,1.55,.895,.333,1.32,.147,INSET)
        for h in (1.21,1.91):f.C(q*.32,h,1.033,.112,.36,BRASS)
        f.T(q*.32,1.543,1.19,.079,.758,GILT)
    # Sunk ashlar grille on the lower landing wall, tactile moulding and two corner lamps.
    F=Face(s,m,(-304.969,y,2.31),-pi/2)
    F.B(0,4.3,.119,3.431,8.594,.36,INSET)
    F.B(0,4.3,.35,3.07,8.237,.16,SHADOW)
    for q in (-1.,1.):
        F.B(q*1.53,4.29,.438,.173,8.263,.16,COLONNADE)
        F.B(0,4.3+q*3.957,.438,3.102,.249,.16,STONE)
    F.C(0,5.14,.514,1.27,.18,IRON)
    F.ring(0,5.14,.641,1.17,.082,CROWN)
    for i in range(12):
        a=tau*i/12
        F.L((.38*cos(a),5.14+.38*sin(a),.661),(.93*cos(a+.22),5.14+.93*sin(a+.22),.661),.076,GOLD)
    F.C(0,5.14,.65,.342,.139,GOLD)
    for i in range(9):
        F.B((i-4)*.302,2.05,.474,.085,2.76,.129,IRON)
        F.C((i-4)*.302,3.52,.52,.084,.131,BRASS)
    for q in (-1.,1.):
        for h0 in (2.47,9.25):
            F.B(q*1.213,h0,.734,.161,.182,.782,IRON)
            F.T(q*1.213,h0+.127,1.026,.316,.178,CROWN)
            F.T(q*1.213,h0+.53,1.026,.257,.656,HONEY)
            F.T(q*1.213,h0+.876,1.026,.356,.123,IRON)
            F.T(q*1.213,h0+.976,1.026,.215,.099,BRASS)


def bell_tower(s,m):
    """The bell hangs in a genuine void. Shallow cusps and sky gaps keep the crown readable."""
    p=V((-259.1,284.63,0.))
    for w,h,v,M in [(25.2,33.83,38.25,STONE),(23.84,41.92,50.41,PORTLAND),(23.26,17.39,71.,STONE),
                      (25.71,2.28,81.19,LIGHT),(26.08,1.39,82.43,PORTLAND),
                      (23.9,2.61,84.32,SHADOW),(24.72,1.21,86.16,COLONNADE),
                      (25.88,1.57,105.31,INSET),(26.8,1.47,106.54,CROWN),
                      (24.72,1.21,107.85,PORTLAND)]:
        slab(s,p,w,w,v,h,M)
    for j in range(4):
        a=j*pi/2;f=Face(s,m,p-rz(a)[:,1]*11.76,a)
        for u in (-7.2,-3.6,0.,3.6,7.2):
            pointed(f,u,56.8,.5,2.72,18.77,HONEY if abs(u)==3.6 else DARK,True)
            f.B(u,78.3,.56,2.1,2.62,.37,INSET)
        for h in (55.3,62.72,76.,81.08,86.11,106.91):f.B(0,h,.718,24.42,.53,.94,LIGHT)
        u=-10.12
        f.B(u,65.41,.611,2.37,49.,2.09,STONE)
        f.B(u,72.31,1.7,1.37,38.71,.72,COLONNADE)
        f.B(u,96.,-.54,4.06,23.,3.57,STONE)
        for h in (88.83,101.33):
            f.B(u,h,-.61,4.68,.61,3.98,LIGHT)
        for q in (-1.,1.):
            f.B(q*9.17,95.53,1.,.771,17.82,1.19,COLONNADE)
            # Tudor arch of the belfry, no closed backing.
            for k in range(8):
                a0=k*pi/16;a1=(k+1)*pi/16
                u0=8.9*cos(a0)*q;u1=8.9*cos(a1)*q;z0=98.64+5.97*sin(a0);z1=98.64+5.97*sin(a1)
                m.q(f.P(u0,z0,.5),f.P(u1,z1,.5),f.P(u1,105.,.5),f.P(u0,105.,.5),PORTLAND)
                bar(s,f.P(u0,z0,.654),f.P(u1,z1,.654),.647,LIGHT)
            bar(s,f.P(q*11.42,87.,-.86),f.P(q*11.42,105.,-.86),.638,COLONNADE)
        crest(s,m,f.P(-10.76,107.84,-.91),15.4,3.13)
        for q in range(9):f.B((q-4)*2.18,108.82,.32,1.03,2.67,1.12,STONE)
    # Bell and clapper, large enough to discern at the vanishing point.
    cyl(s,p+Z*89.43,.46,5.51,BELL)
    ball(s,p+Z*88.3,1.07,GLINT)
    m.lathe(p,[(89.39,5.61,None),(89.87,6.01,GLINT),(90.64,5.89,BELL),(91.17,5.47,GOLD),
               (91.96,4.91,COPSE),(93.21,4.14,COPPER),(96.62,3.58,BELL),(98.15,3.57,GOLD),
               (99.29,2.89,BELL),(99.86,1.17,BRASS),(101.55,.99,PATIN),(102.01,.11,GOLD)],32)
    bar(s,p+Z*101.49+V((-11.,0.,0.)),p+Z*101.49+V((11.,0.,0.)),1.62,IRON,1.56)
    bar(s,p+Z*101.49,p+Z*105.03,.82,BRASS)
    for k in range(12):
        a=k*pi/6;ball(s,pt(p,4.18,a,92.99),.282,GILT)
    # The royal crown is openwork flying iron arches, not the paired spires of the cathedral.
    for j in range(8):
        a=pi/8+j*pi/4
        for k in range(7):
            def Q(i):
                u=i*pi/14
                return pt(p,11.84*cos(u),a,108.45+12.86*sin(u))
            bar(s,Q(k),Q(k+1),.97,PORTLAND,.82)
            bar(s,V(Q(k))+Z*.445,V(Q(k+1))+Z*.445,.4,GOLD)
    dome(s,m,p+Z*108.,8.79,12.21,COPSE,False)
    fin(s,m,p+Z*120.21,8.7,1.65)
def chancellery(s,m):
    # Northern tariff tower: four luminous enamel faces, below an octagonal lookout.
    p=V((-188.42,351.6,0.))
    for z,w,h,C in ((47.,19.8,38.,PORTLAND),(65.,20.4,1.8,COLONNADE),(75.,17.84,20.,STONE),
                     (85.41,19.06,1.4,LIGHT),(86.59,19.73,1.16,INSET),(88.,17.89,1.96,PORTLAND)):
        slab(s,p,w,w,z,h,C)
    for j in range(4):
        r=j*pi/2;f=Face(s,m,p-rz(r)[:,1]*8.95,r)
        dial(f.sub(0.,75.41,.044),5.927)
        for u in (-7.71,7.71):
            f.B(u,72.83,.61,1.127,22.4,1.17,COLONNADE)
            for zz in (65.51,84.61):f.B(u,zz,.41,1.694,.67,1.88,STONE)
        crest(s,m,f.P(-7.52,87.84,-.91),8.54,2.16)
    dome(s,m,p+Z*89.,7.23,14.9,COPPER)
def staterooms(s,m):
    # Staggered quadrangles with elevated royal apartments, paired late Gothic bays and a hall.
    for rec in [(-281.,318.,21.91,72.,24.42,20.94,10),(-228.,285.14,103.,18.4,24.62,23.68,21),
                (-214.1,355.5,82.,18.,33.,22.71,3),(-174.7,319.,17.,68.74,25.,25.,42),
                (-236.,318.6,64.07,35.29,32.38,35.61,51),(-283.,286.,20.95,20.16,24.81,32.76,29),
                (-284.,351.,21.86,22.,25.,36.49,71),(-183.,284.,20.94,19.4,26.,33.58,16)]:
        mansion(s,m,*rec)
    # Drum and weathered cupola of the Audience Hall.
    p=V((-221.93,311.16,0.))
    m.lathe(p,[(38.,20.16,None),(62.,20.33,PORTLAND),(65.69,21.01,COLONNADE),
           (73.,18.94,STONE),(74.1,19.82,LIGHT),(75.,18.8,INSET)],16,pi/16)
    for k in range(16):
        a=k*pi/8;f=Face(s,m,pt(p,19.43,a),a+pi/2)
        pointed(f,0,66.11,.188,4.161,6.78,HONEY if k%3 else DARK)
        fin(s,m,pt(p,19.63,a+pi/16,74.12),6.42,.87)
    dome(s,m,p+Z*74.7,18.54,31.91,COPPER)
    # Shallow corner belvederes; rotating the scene reveals individual brass lanterns.
    for x,y,z,rad,hh in ((-283.,286.,61.,8.5,17.8),(-284.,351.,66.7,8.64,17.67),
            (-183.,284.,64.15,8.47,21.91),(-250.,351.,58.13,7.62,14.49)):
        c=V((x,y,0.))
        m.lathe(c,[(z-13.,rad*.96,None),(z,rad*1.06,STONE),(z+.32,rad*1.109,GOLD)],16)
        dome(s,m,c+Z*z,rad,hh,COPSE if x<-270 else COPPER)
    for x in (-248.,-199.):
        p=V((x,345.,0.));w=10.3
        for z,b,h,M in [(64.,w,27.,STONE),(76.91,w+.85,1.07,LIGHT),(78.11,w+1.43,.79,PORTLAND)]:
            slab(s,p,b,b,z,h,M)
        for j in range(4):
            a=j*pi/2;f=Face(s,m,p-rz(a)[:,1]*5.16,a)
            for q in (-2.,2.):pointed(f,q,57.,.23,2.93,18.,DARK)
            fin(s,m,f.P(-4.33,78.38,-.51),8.42,.788)
        fin(s,m,p+Z*78.02,14.11,3.94)
@lru_cache(1)
def _precinct():
    s=Shapes();m=Mesh()
    for fn in (palace_foundation,staterooms,bell_tower,chancellery,approach):fn(s,m)
    return s,m.pack()
def fixed(s):
    aux=_precinct()[0]
    for a,b in zip(s.parts,aux.parts):a.extend(b)
def mesh():return _precinct()[1]
if __name__=='__main__':
    s,m=_precinct()
    print('Civic terrace instances',sum(map(len,s.parts)),', triangles',len(m)//3)
    assert np.isfinite(m).all() and all(np.isfinite(a).all() for a in s.freeze())
    print('Mesh bounds',m[:,:3].min(0),m[:,:3].max(0))
