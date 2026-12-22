"""Tussock Street Players | bespoke walking rigs, pegged cloth, handcart set pieces, roost and raven burst.
All coordinates in the same right-handed Z-up city as the camera. The hero light, haze,
chimney smoke and high-altitude apparition are handled by the main stage, not duplicated.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'edit'))
from coal import Shapes,shot_id,zrot,yrot,xrot,rgb,EMPTY
import numpy as np
from math import pi,tau,sin,cos,sqrt,atan2,exp
from functools import lru_cache
from random import Random
V=np.array;Z=V((0.,0.,1.))
IRON='302F32';BLACK='1B2027';OAK='513729';WOOD='74523A';BRASS='916537';COAL='27252C';HEMP='796B53'
def bar(s,p,q,r,c,m=6,b=None,tube=False):
    x,y,z=V(q)-p;w=sqrt(x*x+y*y);L=sqrt(w*w+z*z)
    if L<.0001:return
    if w<.00001:R=None
    else:
        u=x/w;v=y/w;h=z/L;d=w/L
        R=V([[-v,-u*h,u*d],[u,-v*h,v*d],[0,d,h]])
    s.put(3 if tube else 0,(V(p)+q)*.5,(r,b or r,L+.003),c,m,R)
def orb(s,p,r,c,m=11,R=None):s.sphere(p,r,c,m,R,True)
def rod(s,p,q,r,c,m=6):bar(s,p,q,r,c,m,tube=True)
@lru_cache(None)
def color(c,m=10):return (*rgb(c),m)
class Mesh:
    def __init__(self):self.tris=[];self.cols=[]
    def q(self,a,b,c,d,col,M=10):
        self.tris.extend(((a,b,c),(a,c,d)));self.cols.extend((color(col,M),)*2)
    def tri(self,a,b,c,col,M=10):
        self.tris.append((a,b,c));self.cols.append(color(col,M))
    def packed(self):
        return pack(self.tris,self.cols)
def pack(t,c):
    a=np.asarray(t,'f4').reshape(-1,3,3)
    if not len(a):return EMPTY
    d=a[:,1:]-a[:,:1];n=np.cross(d[:,0],d[:,1])
    l=np.linalg.norm(n,axis=1)
    r=np.empty((len(a),3,10),'f4');r[:,:,:3]=a
    r[:,:,3:6]=(n/np.maximum(l,1e-9)[:,None])[:,None,:]
    r[:,:,6:]=np.asarray(c,'f4').reshape(-1,1,4)
    return r.reshape(-1,10)
def saturate(x):return max(0.,min(1.,x))
def smooth(x):
    y=saturate(x);return y*y*(3.-2.*y)
# True party-wall positions on both sides of the East tenement lane.
LINES=[(122.68,124.19,8.22,8.75,.89),(132.98,134.67,10.2,10.39,1.35),
       (140.18,141.72,7.89,8.67,1.14),(148.97,150.68,9.33,10.12,1.29),
       (157.71,155.89,8.22,7.86,.82),(164.31,166.81,11.61,11.89,1.45),
       (174.91,174.19,8.09,7.65,.91),(183.21,181.37,9.49,9.69,.83),
       (202.14,200.61,7.59,7.83,.97),(214.81,215.44,8.88,8.56,1.23),
       (222.26,225.31,10.61,10.76,1.31),(231.12,229.74,7.52,7.66,1.17),
       (241.44,239.27,8.81,9.62,1.18),(249.63,250.94,9.37,9.88,1.24)]
def point(line,u):
    x,q,h,k,d=line
    return V((x*(1-u)+q*u,257.61+12.78*u,h*(1-u)+k*u-4*d*u*(1-u)))
def wetline(s,line):
    for j in range(20):rod(s,point(line,j/20),point(line,(j+1)/20),.016,HEMP,1)
    for u in (0,1):
        p=point(line,u)
        sgn=(-1 if not u else 1)
        d=V((0,sgn,0.))
        s.box(p+.66*d,(.225,.19,.892),IRON,6)
        bar(s,p,p+.96*d,.084,IRON)
        bar(s,p,p+.67*d-.39*Z,.054,IRON)
        orb(s,p,.087,BRASS,2)
WEAVE=['9F8971','D7C8AE','807461','C9C1AA','685F56','98938D','535C60','B9AD9B','6D4E4B','716959','565951','B6AC9A','B5B1A3']
def dryline():
    """Unbent garment vertices, topology, precomputed hooks and motion weights."""
    rng=Random(861);vertices=[];faces=[];C=[];pins=[]
    for li,line in enumerate(LINES):
        j=0;y=.49+rng.random()*.65
        while y<11.5:
            kind=rng.choice(('towel','shirt','smock','sheet','trouser','sheet','sheet'))
            w,h=({'towel':(.61,.91),'shirt':(1.47,1.11),'smock':(1.27,1.68),
                  'sheet':(1.79,1.91),'trouser':(.78,1.32)})[kind]
            h*=rng.uniform(.86,1.21);w*=rng.uniform(.9,1.17)
            if y+w>12.64:break
            c=rng.choice(WEAVE);stripe=rng.choice(('6D4843','776049','57636B'))
            phase=rng.uniform(0,tau);nu=10;nv=9;start=len(vertices)
            for i in range(nu+1):
                u=i/nu;top=point(line,(y+u*w)/12.78)
                if i in (1,9):pins.append(top)
                for k in range(nv+1):
                    v=k/nv;uu=u-.5
                    x,y0,z=top
                    if kind=='smock':y0+=.18*w*uu*v
                    if kind=='trouser' and k>3:y0+=uu*.12*v
                    y0+=.063*v*sin(phase+.81*v+2.4*u)
                    x+=.055*sin(5*pi*u+phase)*(.44+v*.87)+.113*v*sin(11*u+phase+v*.78)
                    z+=.04*sin(u*pi*5+phase)*v
                    z-=v*h*(1.+.027*sin(phase+pi*u))
                    vertices.append((x,y0,z,phase+u*.82,v,h))
            for i in range(nu):
                for k in range(nv):
                    if kind in ('shirt','smock') and ((k>3 and (i<2 or i>7)) or (k==0 and i in (4,5))):continue
                    if kind=='trouser' and k>2 and i in (4,5):continue
                    a=start+(nv+1)*i+k;b=a+1;d=a+nv+1;cc=d+1
                    faces.extend(((a,b,cc),(a,cc,d),(a,cc,b),(a,d,cc)))
                    col=stripe if (kind in ('sheet','towel') and (li+j)%2 and k in (1,7)) else c
                    C.extend([color(col,10)]*4)
            y+=w+rng.uniform(.22,.88);j+=1
    return V(vertices,'f4'),V(faces,'i4'),V(C,'f4'),pins
WASH,FACES,SHADES,PINS=dryline()
def cloth(t):
    a=WASH[:,:3].copy();q,v,h=WASH[:,3:].T
    phi=t*2.43+q-v*1.52
    # Top row stays pegged. Weight of damp linen suppresses the snap of dry flags.
    disp=v*(.205+.119*np.sin(phi)+.066*np.sin(2.24*phi+q-.76*v)+.068*np.sin(t*1.08+.11*a[:,0]))*h
    a[:,0]+=disp+.069*v**1.6*np.sin(3.8*phi+.82*a[:,1]);a[:,1]+=.072*np.sin(phi*1.43)*v
    a[:,2]+=.43*disp**2/np.maximum(.12,h*v)+.069*np.sin(1.24*phi+q)*v**1.5
    return pack(a[FACES],SHADES)
def barrow(s,x,y,seed):
    rng=Random(seed);cx,cy=x,y
    s.box((x,y,.819),(2.28,1.03,.13),WOOD,1)
    for sg in (-1,1):
        rad=.485
        q=y+sg*.629
        for j in range(18):
            a=j*pi/9;b=(j+1)*pi/9
            P=(x+rad*cos(a),q,.625+rad*sin(a))
            Q=(x+rad*cos(b),q,.625+rad*sin(b))
            bar(s,P,Q,.087,OAK,1,.115)
            if j%2==0:bar(s,P,(x,q,.625),.054,WOOD,1)
        s.cyl((x,q,.625),.133,.25,IRON,6,xrot(pi*.5))
        for j in range(2):
            s.box((x,y+sg*.481,.946+j*.15),(2.32,.067,.12),WOOD if j else OAK,1)
            s.box((x+sg*1.092,y,.947+j*.15),(.09,1.03,.126),OAK,1)
        bar(s,(x+1.033,y+.43*sg,.81),(x+2.12,y+.38*sg,1.04),.077,WOOD,1)
        bar(s,(x-.87,y+.41*sg,.82),(x-.9,y+.39*sg,.134),.092,OAK,1)
    for i in range(47):
        q=(x+rng.uniform(-.96,.96),y+rng.uniform(-.398,.398),rng.uniform(.997,1.16))
        col=rng.choice(('8B542B','B57335','71513D','9C7C46','54532E'))
        orb(s,q,(.136,.121,.124),col,11)
def boxpile(s,x,y,seed):
    rng=Random(seed)
    for j in range(rng.randint(1,3)):
        p=V((x,y,.138+j*.53))
        s.box(p+Z*.261,(.941,.696,.527),WOOD if j%2 else OAK,1)
        for sg in (-1,1):
            for z in (.066,.457):s.box(p+V((0,sg*.348,z)),(1.01,.064,.088),IRON,6)
            bar(s,p+V((-.422,.361*sg,.045)),p+V((.422,.361*sg,.486)),.063,WOOD,1)
def signs(s):
    # Purpose-built brackets, drain collars and a few empty enamel shop boards.
    for j,line in enumerate(LINES):
        for sg in (-1,1):
            x=line[int(sg>0)]-.8
            y=264+sg*6.81;h=min(line[2],line[3])-.83
            rod(s,(x,y,.416),(x,y,h),.089,IRON)
            for q in range(1,int(h),2):s.cyl((x,y,q),.127,.159,BLACK,6)
            rod(s,(x,y,.542),(x,y-.316*sg,.281),.101,IRON)
            if (j+int(sg>0))%3==0:
                x+=1.66
                bar(s,(x,y+.32*sg,4.36),(x,y-1.42*sg,4.36),.072,BLACK)
                bar(s,(x,y+.28*sg,4.93),(x,y-.73*sg,4.34),.058,IRON)
                s.box((x,y-.713*sg,3.69),(.136,1.18,.81),OAK,1)
                for q in (.21,1.17):
                    bar(s,(x,y-q*sg,3.97),(x,y-q*sg,4.38),.039,IRON)
                for z in (3.29,4.116):s.box((x,y-.72*sg,z),(.16,1.237,.087),BRASS,2)
                s.cyl((x,y-.711*sg,3.69),.241,.184,BRASS,2,yrot(pi/2))
    for i,(x,y) in enumerate(((127.,257.73),(147.,270.42),(181.,258.02),(204.,270.31),(223.,257.92),(241.,270.04),
               (-728.,237.61),(-659.,256.38),(-489.,256.31),(385.,336.19),(410.,323.84))):
        barrow(s,x,y,49+i)
    for i,(x,y) in enumerate(((150.,257.66),(174.,270.46),(128.,270.47),(213.,270.45),(225.,270.48),(165.,257.89),
                (137.,270.34),(182.,270.37),(225.,258.19),(389.,336.23),(-510.,256.49),(-474.,237.57))):
        boxpile(s,x,y,331+i);boxpile(s,x+1.14,y,883+i)


# ---- Players: hand-authored silhouettes, heel strike, contact interval, sliding coat tails
COATS=['30333A','423B35','544439','322E30','45484A','48423D','443A32','393138','3B4040','463B3B','493B36']
PATTERN=['70483B','343F48','405346','64414A','584E42','523C39','2F3F41','56534B']
SKIN=['AD8065','98745E','B49378','835D49','A8785D','AC856B'];HATS=['30272A','2B2C30','202128','3F3939']
@lru_cache(None)
def casting(shot):
    players=[];rng=Random(1414+shot)
    if shot==4:rows=[(-803,-574,247.,8.13,8.12)]
    elif shot==6:rows=[(-431,-400,247.,8.18,6.6),(-368,-326,247.,8.4,6.8)]
    elif shot==7:rows=[(110,267,264.,5.067,6.13)]
    elif shot==9:rows=[(348,387,330.,5.08,10.41),(407,464,330.,5.08,12.89)]
    elif shot==11:rows=[]
    elif shot in (12,13):rows=[(-550,-334,247.,8.11,7.92)]
    else:return players
    def choose(j,x,y,sg,head,station=False):
        east=shot in (7,9,11)
        shape=rng.choices(('clerk','porter','dress','cape','foreman'),(7,34,22,18,19) if east else (38,9,28,17,8))[0]
        hat=rng.choice(HATS);coat=rng.choice(PATTERN if shape in ('dress','cape') else COATS)
        scarf=rng.choice(('734B39','825349','716862','555962','42453E','463434','595F57'))
        accessory='none'
        if shape=='clerk':accessory=rng.choice(('satchel','cane','umbrella','none'))
        if shape=='dress':accessory=rng.choice(('basket','umbrella','none','none'))
        if shape=='porter':accessory=rng.choice(('sack','none','satchel','cap'))
        if station:accessory='none'
        if east and accessory=='umbrella':accessory='basket'
        if y<300 and shot in (7,9) and accessory=='basket':accessory='none'
        speed=rng.uniform(.89,1.57) if not station else 0.
        size=rng.uniform(.89,1.067)*(1.04 if shape=='foreman' else 1.)
        yaw=head+rng.uniform(-.077,.077)
        players.append((x,y,yaw,speed,size,shape,coat,hat,rng.choice(SKIN),scarf,accessory,rng.random()*tau,j,station))
    alt=Random(6322+shot)
    for l,r,y,edge,step in rows:
        for sg in (-1.,1.):
            j=0;x=l+rng.uniform(.17,4.)
            while x<r:
                side=(sg*edge+sg*rng.uniform(-.08,.12) if shot in (7,9) else sg*(edge+rng.uniform(-.61,.62)))
                if shot in (7,9):direction=0. if sg>0 else pi
                else:direction=0. if (side/sg)>edge else pi
                if shot in (4,6,12,13):
                    # Walk either side of the iron lamp line, never through it.
                    side=sg*(7.98+(.828 if direction<.1 else -.833)+alt.uniform(-.081,.081))
                choose(j,x,y+side,sg,direction)
                x+=step*rng.uniform(.67,1.48);j+=1
    if shot==7:
        for j,(x,y) in enumerate(((124.8,257.84),(146.3,270.22),(182.6,257.86),(206.86,270.04),(221.55,257.75))):
            choose(j,x,y,1.,pi*.5 if y<264 else -pi*.5,True)
    if shot==11:
        for j,x in enumerate((682.,695.,702.,724.,748.,749.1,756.,794.,811.,818.,836.,843.,862.,881.)):
            choose(j,x,-.18*x+52*sin(x/270)-59.5,1.,pi*.49,True)
    return players
@lru_cache(None)
def circle(n):return [(cos(j*tau/n),sin(j*tau/n)) for j in range(n)]
def performer(s,m,t,rec,zero):
    x0,y0,a,v,k,shape,coat,hat,skin,scarf,item,phase,j,still=rec
    lady=shape in ('dress','cape');boss=shape=='clerk'
    # A planted shoe stands still for half a stride; the opposite knee swings forward.
    headsign=1 if cos(a)>0 else -1
    x=x0+(t-zero)*v*headsign
    beat=phase/tau+t*(.76+.144*v)
    nod=.011*sin(t*2.4+phase)+(.024*sin(beat*tau*2) if v else 0.)
    leaf=.022*sin(beat*tau+.1) if v else .002
    C=V((x,y0,.137));U=V((cos(a)*k,sin(a)*k,0.));W=V((-sin(a)*k,cos(a)*k,0.));Zk=Z*k
    def p(u,w,h):return C+u*U+w*W+h*Zk
    def torso(u,w,h):return p(u+.065*(h-.7),w+leaf,h+nod)
    R=zrot(a)
    def wrapped(rows,n=9):
        prev=None
        for z,wd,dp,bias,material in rows:
            This=[torso(dp*u+bias,wd*w,z) for u,w in circle(n)]
            if prev:
                for i in range(n):m.q(prev[i-1],prev[i],This[i],This[i-1],material)
            prev=This
    if lady:
        wrapped([(.094,.344,.311,-.093-.053*sin(beat*tau),coat),(.153,.359,.335,-.1,hat),(.739,.247,.236,-.041,coat),(1.012,.16,.124,0.,coat),
                (1.044,.166,.132,0.,scarf),(1.287,.197,.139,.019,coat),(1.402,.24,.142,-.009,coat),(1.467,.082,.081,0.,scarf)])
    else:
        tail=.461 if boss else .687 if shape=='foreman' else .814
        wrapped([(tail,.231,.165,-.041-.032*cos(beat*tau),coat),(.872,.196,.146,0.,coat),(1.04,.178,.123,0.,coat),
                (1.076,.184,.133,0.,OAK if shape=='porter' else coat),(1.36,.23,.157,.001,coat),(1.426,.247,.137,.0,coat),(1.469,.087,.083,.001,scarf)])
    # Collar, lapels and shifted folds.
    for sg in (-1,1):
        m.tri(torso(.142,.124*sg,1.394),torso(.108,.066*sg,1.472),torso(.158,0.,1.19),scarf if lady else hat)
        # Shoes: same stride arc in world and in the clothing envelope.
        tauleg=(beat+(sg<0)*.5)%1.
        stride=v/((.76+.144*v)*k*abs(cos(a))) if v else 0.
        if tauleg<.5:xx=stride*(.25-tauleg);h=0.
        else:
            f=(tauleg-.5)*2
            xx=stride*(-.25-.5*f+smooth(f))
            h=.106*sin(pi*f)
        if still:xx=.091*sg
        ankle=p(xx,sg*.093,h+.102);knee=p(xx*.41+.047+.461*h,sg*.098,.456+.48*h)
        hip=torso(0.,.094*sg,.841)
        if not lady:
            rod(s,hip,knee,.092*k,'363339',11);rod(s,knee,ankle,.069*k,COAL,11)
        orb(s,p(xx+.053,.092*sg,.069+h),(.134*k,.077*k,.068*k),BLACK,11,R)
        # Swing is opposite the forward leg; occupied arm locks to a suitable pose.
        pump=-(xx*.73)+.021*sin(t+phase)
        shoulder=torso(.0,.201*sg,1.364)
        elbow=torso(-.033+pump*.44,.244*sg,1.107)
        hand=torso(.067+pump,.229*sg,.862+abs(pump)*.37)
        if sg>0 and item!='none':
            if item=='umbrella':hand=torso(.247,.112,1.29);elbow=torso(.039,.237,1.129)
            elif item=='cane':hand=torso(.218+xx*.39,.276,.829)
            elif item=='sack':hand=torso(-.05,.213,1.63);elbow=torso(.223,.28,1.444)
            else:hand=torso(.041,.316,.872)
        rod(s,elbow,shoulder,.084*k,coat,10);rod(s,hand,elbow,.065*k,coat,10)
        orb(s,elbow,.075*k,coat,10);orb(s,hand,(.048*k,.043*k,.067*k),skin,11)
        if sg==1:
            if item=='satchel':
                q=hand-.199*Zk
                s.box(q,(.34*k,.139*k,.218*k),OAK,1,R)
                bar(s,hand,q,.039*k,IRON)
                s.box(q+.019*Zk,(.357*k,.147*k,.047*k),WOOD,1,R)
            elif item=='basket':
                orb(s,hand-Zk*.196,(.19*k,.122*k,.132*k),WOOD,1,R)
                for b in (-1,1):rod(s,hand,hand+U*b*.17-Zk*.16,.011*k,OAK,1)
            elif item=='cane':rod(s,hand,p(.216+xx*.72,.29,.018+h*.46),.018*k,OAK,1)
            elif item=='umbrella':
                top=torso(.067,.058,2.127)
                rod(s,hand,top,.013*k,BLACK)
                outer=[top+U*.612*u+W*.612*w-Zk*.201 for u,w in circle(12)]
                mid=[top+U*.36*u+W*.36*w-Zk*.066 for u,w in circle(12)]
                for i in range(12):
                    m.tri(top,mid[i-1],mid[i],hat);m.q(mid[i-1],outer[i-1],outer[i],mid[i],hat)
                    rod(s,mid[i],outer[i],.006*k,COAL,6)
                orb(s,top+.023*Zk,.026*k,IRON)
            elif item=='sack':
                orb(s,torso(-.11,.189,1.517),(.251*k,.146*k,.157*k),HEMP,10,R)
    orb(s,torso(.026,0,1.569),(.107*k,.098*k,.148*k),skin,11,R)
    orb(s,torso(-.027,0.,1.631),(.104*k,.106*k,.128*k),hat,10,R)
    orb(s,torso(.117,0.,1.563),(.032*k,.025*k,.046*k),skin,11,R)
    s.cyl(torso(.014,0,1.47),.113*k,.078*k,scarf,10)
    if lady or boss:
        s.cyl(torso(.008,0.,1.677),(.187 if lady else .154)*k,.027*k,hat,10)
        s.cyl(torso(0.,0.,1.732 if lady else 1.77),.11*k,(.11 if lady else .185)*k,hat,10)
        s.cyl(torso(0.,0.,1.716),.112*k,.035*k,scarf,10)
        if lady:orb(s,torso(-.136,0.,1.567),.079*k,hat,10)
    else:
        orb(s,torso(.031,0.,1.687),(.141*k,.119*k,.082*k),hat,10,R)
        orb(s,torso(.121,0.,1.661),(.08*k,.099*k,.018*k),hat,10,R)


# ---- Iron landing bars are mounted on surveyed parapets. No tether crossing the camera path.
ROOSTS=[(397.4,406.1,336.13,10.61,8),(409.1,423.4,323.74,9.16,14),
        (410.1,423.43,336.09,12.51,13),(439.3,454.2,336.16,13.31,12)]
def hardware(s):
    for x0,x1,y,z,count in ROOSTS:
        sg=1. if y>330 else -1.
        rod(s,(x0-.17,y,z),(x1+.17,y,z),.052,IRON)
        for k in range(6):
            x=x0+(x1-x0)*k/5
            bar(s,(x,y,z),(x,y+sg*1.29,z),.104,IRON)
            bar(s,(x,y,z),(x,y+sg*1.21,z-.91),.074,IRON)
            s.box((x,y+sg*.99,z-.46),(.154,.18,1.17),BLACK,6)
            orb(s,(x,y,z),.089,BRASS,2)
def flock_def():
    r=Random(183);birds=[]
    for j,(x0,x1,y,z,n) in enumerate(ROOSTS):
        for i in range(n):
            x=x0+(x1-x0)*(i+.46+r.uniform(-.16,.16))/n
            sg=1. if y<330 else -1.
            fire=64.654+(x-397.)*.012+r.uniform(.0,.241)
            ph=r.uniform(0,tau);hz=r.uniform(3.38,4.56)
            mag=r.uniform(.879,1.168)
            speed=r.uniform(8.46,14.25)
            drift=r.uniform(-6.43,8.54)
            rise=r.uniform(6.28,10.77)
            if j==0:speed=5.41+r.random()*4.9
            birds.append((x,y,z+.171,sg,fire,ph,hz,mag,speed,drift,rise))
    return birds
FLOCK=flock_def()
OFFSETS={405.5059114473936: (0.0, 1.0), 412.6032701296967: (-1.0, 0.0), 413.63862237896893: (0.5, 0.0), 411.49155970901114: (-1.5, 1.0), 414.62384436863925: (-1.0, 0.0), 415.77150474133464: (-0.5, 0.5), 417.73280835919877: (-0.5, 0.0), 443.57531324456465: (-0.5, 0.5)}
def avian(t,rec):
    x,y,z,sg,fire,ph,hz,mag,speed,drift,rise=rec
    d=max(0.,t-fire)
    # Powerful push from the parapet, then bank into two loose divergent eddies.
    forward=speed*(d-.471*(1.-exp(-2.122*d)))
    lateral=sg*((1.-exp(-1.84*d))*(4.85+1.2*sin(ph)))+drift*max(0.,d-.97)**1.17
    bank=ph+1.8*d
    z+=rise*(d-.218*(1.-exp(-4.591*d)))+1.35*(1.-exp(-5.84*d))+.26*sin(bank)*smooth(d)
    y+=lateral+.55*(sin(bank)-sin(ph))*smooth(d*.91)
    steer=smooth((d-.039)/.786)
    l,r=OFFSETS.get(x,(0.,0.));y+=steer*l;z+=steer*r
    x+=forward
    return V((x,y,z))
def raven(s,m,t,rec):
    x,y,z,sg,fire,ph,hz,k,speed,drift,rise=rec
    P=avian(t,rec)
    d=t-fire
    lift=smooth((d+.033)*4.2)
    vel=avian(t+.014,rec)-avian(t-.014,rec)
    travel=atan2(vel[1],vel[0]);a=(1.-lift)*sg*pi*.5+travel*lift
    pitch=(1-lift)*.67+lift*(.28+.16*sin(d*1.41+ph))
    roll=.37*sin(d*2.16+ph)*lift
    R=zrot(a)@yrot(-pitch)@xrot(roll)
    U,W,H=R.T*k
    def B(x,y,z):return P+U*x+W*y+H*z
    orb(s,P,(.224*k,.094*k,.102*k),'16191E',11,R)
    orb(s,B(.172,0,.058),(.102*k,.077*k,.086*k),'171B20',11,R)
    # Pointed bill, tapered tail and two-tier primary feather fans.
    for side in (-1.,1.):
        m.tri(B(.219,.046*side,.094),B(.219,.043*side,.029),B(.369,0,.057),'2F3036',11)
        m.tri(B(.219,.046*side,.094),B(.244,0,.123),B(.369,0,.057),'393842',11)
        if d<.129:
            rod(s,B(-.056,side*.039,-.05),V((x,y+side*.033,z-.17)),.011*k,BLACK,11)
    m.q(B(-.117,-.051,.012),B(-.398,-.118,-.018),B(-.431,0.,-.021),B(-.187,0,.012),'202228',11)
    m.q(B(-.187,0,.012),B(-.431,0.,-.021),B(-.398,.118,-.018),B(-.117,.051,.012),'1A1D22',11)
    phase=tau*hz*max(0.,d)+ph*.27
    glide=1.-.83*smooth((d-1.1)*3.)*(.5+.5*cos(2.96*d+ph))
    sweep=(.212+1.055*sin(phase)*glide)*lift
    hand=(.268+.86*sin(phase-.78)*glide)*lift
    for side in (-1.,1.):
        shoulder=B(.042,side*.069,.018)
        inner=shoulder+(.281*cos(sweep)*W*side+.281*sin(sweep)*H+.049*U)*lift+(.047*W*side-.13*U)*(1.-lift)
        elbow=inner-U*(.184*lift+.075)-.026*H
        wrist=inner+(.291*cos(hand)*W*side+.33*sin(hand)*H-.103*U)*lift+(-.185*U-.018*H)*(1.-lift)
        trailing=B(-.154,side*.061,-.02)
        m.q(shoulder,inner,elbow,trailing,'21242A',11)
        m.q(inner,wrist,wrist-U*.131,elbow,'161B21',11)
        for i in range(6):
            f=i*.164
            a0=inner*(1.-f)+elbow*f
            a1=inner*(.84-f)+elbow*(f+.16)
            Q=wrist-U*(.293*f)+(.114-.215*f**2)*lift*(W*side*cos(hand)+H*sin(hand))-.034*H
            m.q(a0,Q,Q-U*(.014+.021*lift),a1,'171A20' if i%2 else '21252C',11)
        for i in range(4):
            f=i/4
            A=trailing*(1-f)+elbow*f
            B0=trailing*(.75-f)+elbow*(f+.25)
            m.q(A,A-U*.067,B0-.087*U,B0,'1B1F23',11)


# Hanging wool trade pennants in the West quarter. No modern logo or type.
FLAGS=[(-801.7,257.4,7.6),(-773.4,236.5,8.62),(-749.,257.48,8.24),(-723.4,236.5,7.7),
       (-709.4,257.45,7.9),(-665.,257.47,6.87),(-640.,236.63,8.5),(-624.8,257.45,7.14),
       (-610.,236.56,6.81),(-587.63,257.51,8.56)]
def flag_p(a,u):
    x,y,z=a;q=1 if y<247 else -1
    return V((x+.25*u,y+q*u*2.34,z+.262*u))
def flags(m,t):
    for i,a in enumerate(FLAGS):
        prev=None
        for j in range(8):
            u=j/7;P=flag_p(a,.27+.61*u)
            row=[]
            for n in range(10):
                v=n/9;w=t*2.52+i*.67+2*u-2.78*v
                row.append(P+V((.26*v*(1.43+sin(w)+.38*cos(1.65*w+2.61*u)),v*.07*sin(w),-v*(2.106-.39*abs(2*u-1.))+.054*v*sin(w))))
            if prev:
                for k in range(9):
                    c=['714735','244444','542527','394044'][i%4]
                    if j in (1,7) or k in (0,7):c='A67841'
                    m.q(prev[k],prev[k+1],row[k+1],row[k],c)
            prev=row
def fixed(s):
    for line in LINES:wetline(s,line)
    for p in PINS:s.box(p+Z*.024,(.045,.076,.193),WOOD,1)
    signs(s);hardware(s)
    for a in FLAGS:
        rod(s,flag_p(a,-.09),flag_p(a,1.),.041,BLACK)
        rod(s,flag_p(a,0)-.87*Z,flag_p(a,.72),.027,IRON)
        orb(s,flag_p(a,1.),.091,BRASS,2)
START={4:28.,6:43.,7:50.,9:65.,11:78.,12:86.,13:94.}
@lru_cache(1)
def cast(t):
    si=shot_id(t)
    sh=Shapes();m=Mesh()
    if si not in START:return sh,EMPTY
    for rec in casting(si):performer(sh,m,t,rec,START[si])
    if si==9:
        for bird in FLOCK:raven(sh,m,t,bird)
    if si==4:flags(m,t)
    a=m.packed()
    if si==7:a=np.concatenate((a,cloth(t)))
    return sh,a
def moving(s,t):
    sh,_=cast(t)
    for a,b in zip(s.parts,sh.parts):a.extend(b)
def move_mesh(t):return cast(t)[1]
if __name__=='__main__':
    import time
    s=Shapes();fixed(s)
    print('fixed',sum(map(len,s.parts)))
    print('peg pairs',len(PINS)//2,len(LINES),'ropes',len(WASH),'vertices')
    for t in (28.,43.,50.,64.,65.2,66.6,78.,86.,91.,119.):
        a=time.perf_counter();sh,tri=cast(t)
        print('t',t,'actors',len(casting(shot_id(t))),'instances',sum(map(len,sh.parts)),'tris',len(tri)//3,round(1000*(time.perf_counter()-a),1),'ms')
        assert np.isfinite(tri).all() and all(np.isfinite(k).all() for k in sh.freeze())
