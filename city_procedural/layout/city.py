"""Original city survey. Public layout in metres, X east Y north."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'edit'))
from coal import *
import itertools
HERE=TEAM/'layout'
# Rows are avenue axes. City height follows the river's descending flanks; no buildings sit in the water.
WEST_X=[-1530,-1414,-1289,-1138,-972,-856,-763,-685,-565,-470,-336,-245,-142]
EAST_X=[-142,-28,48,110,193,277,353,431,507,607,714,824,939,1066,1171,1285,1405,1530]
WEST_Y=[-20,49,112,183,247,308,397,486,517,610,706,795,891,1000]
EAST_Y=[-274,-198,-114,-45,19,82,136,204,264,330,392,470,560,645,745,859,972]
SOUTH_X=[-1530,-1395,-1264,-1116,-972,-827,-695,-565,-439,-340,-245,-122,-17,110,243,388,507,651,803,939,1063,1193,1350,1530]
SOUTH_Y=[-1062,-935,-807,-690,-575,-474,-383,-300,-210,-115,-21,60,141,233,318]
# x1,y1,x2,y2. Includes clear approaches, principal façades and atmospheric sculpture.
NO_BUILD=[(-669,305,-570,409),(-413,399,-347,462),(-404,258,-358,300),
          (845,-473,988,-386),(720,-190,750,-142),(788,-223,824,-161),(852,-260,906,-180)]
# Sparse widths on demand, variations form Victorian mews/market streets.
def hw(d,y):
    if d=='west':return 10.35 if y==247 else 8.75
    if d=='east':return 7.00 if y in (264,330) else 6.5
    return 9.
def vert_hw(x):return 9.0 if x in BRIDGES else 6.55
def intersects(box,h):
    return box[0]<h[2] and box[1]<h[3] and box[2]>h[0] and box[3]>h[1]
def valid(box,d):
    if any(intersects(box,q) for q in NO_BUILD):return False
    x,y,X,Y=box
    if d in ('west','east'):
        if y<max(river(x),river(X))+61:return False
    else:
        if Y>min(river(x),river(X))-65:return False
        if Y>rail(X)-9.8 and y<rail(x)+9.8:return False
    return True
def survey():
    rng=random.Random(201206)
    U=rng.uniform
    houses=[];lights=[];walks=[];rows=[]
    for d,X,Y in [('west',WEST_X,WEST_Y),('east',EAST_X,EAST_Y),('port',SOUTH_X,SOUTH_Y)]:
        W=d=='west';E=d=='east';P=d=='port'
        for i,y in enumerate(Y):
            lwidth=hw(d,y)
            lanes=[]
            for x0,x1 in zip(X,X[1:]):
                a=x0+vert_hw(x0);b=x1-vert_hw(x1)
                for sign in [-1,1]:
                    if i==0 and sign<0 or i==len(Y)-1 and sign>0:continue
                    y2=Y[i+sign];limit=(abs(y2-y)-lwidth-hw(d,y2))*.5-.84
                    if limit<5.5:continue
                    curb=y+sign*lwidth;offset=2.83 if W else 1.88 if E else 2.4
                    w1,w2=min(curb,curb-offset*sign),max(curb,curb-offset*sign)
                    sidewalk=[a,w1,b,w2]
                    walkOK=valid(sidewalk,d) or (d=='west' and y==247)
                    if walkOK:
                        walks.append([*sidewalk,d])
                        dx=22. if W else 24. if E else 35.
                        n=max(1,int((b-a)/dx+.47))
                        for j in range(n):
                            x=a+(b-a)*(j+.5)/n
                            ly=curb-sign*(offset-.46)
                            if y==247 and -423<x<-364 and sign==1:continue
                            if y==330 and 369<x<414 and sign==-1:continue
                            if y==247 and 82<x<113:continue
                            lights.append((x,ly,4.62 if W else 4.4 if E else 5.6,d))
                        lanes.append([a,b])
                    target=U(11.6,18.7) if E else U(17.,26.) if W else U(29.,57.)
                    border=(a+b)*.5
                    if abs(border)>1200 or abs(y)>730:target*=1.57
                    n=max(1,int((b-a)/target+.46))
                    pts=np.asarray([a]+[a+(b-a)*j/n+U(-.14,.14)*target for j in range(1,n)]+[b])
                    family=rng.randrange(3)
                    for j in range(n):
                        gap=U(.18,.76) if E else U(.56,1.9) if W else U(2,6)
                        span=pts[j+1]-pts[j]-gap
                        depth=min(limit,U(11.3,21.2) if E else U(14,26) if W else U(28,49))
                        if span<6:continue
                        x=(pts[j]+pts[j+1])*.5;cy=curb+(.5*depth+U(.0,.22))*sign
                        rect=(x-.5*span,cy-.5*depth,x+.5*span,cy+.5*depth)
                        if not valid(rect,d):continue
                        if rng.random() < (.023 if E else .049 if W else .103):continue
                        storeys=rng.choice([3,4,4,5,5,6]) if E else rng.choice([3,4,4,5,6]) if W else rng.choice([2,3,3,4,5])
                        # Skew skylines by district. Every site has its own massing and age.
                        height=(3.17 if E else 4.04 if W else 4.70)*storeys+U(.05,1.13)
                        if P and rng.random()<.11:height+=U(7,17)
                        roof=rng.choice([0,1,1,2,2]) if W else (family+rng.choice([0,0,1]))%3 if E else rng.choice([0,1,2,3])
                        seed=rng.randrange(2**24)
                        houses.append((x,cy,span,depth,height,sign,storeys,roof,seed,d))
            if lanes:rows.append((d,y,min(q[0] for q in lanes),max(q[1] for q in lanes),lwidth*2))
    # Hero extinguishing lamp at coordinate locked to 64.65s.
    lights.insert(0,(394.,325.2,4.4,'east'))
    return houses,lights,walks,rows
# A raised royal terrace replaces ordinary lots; do not reshuffle the rest of the city.
PALACE=(-303.,268.,-158.,376.)
H0,L0,W0,R=survey()
SITES={'palace':PALACE,'processional':(-315.,302.,-302.,335.),'queen':(-459.,318.,-347.,387.),'cherwood':(-235.,406.,-151.,476.),'eastcourt':(117.,271.,186.,323.),'ferry':(139.,51.5,176.,75.53)}
def palace_lot(x,y,w,h):return any(intersects((x-.5*w,y-.5*h,x+.5*w,y+.5*h),q) for q in SITES.values())
H=[b for b in H0 if not palace_lot(*b[:4])]
L=[b for b in L0 if not any(p[0]<b[0]<p[2] and p[1]<b[1]<p[3] for p in SITES.values())]
W=[b for b in W0 if not any(intersects(b[:4],p) for p in SITES.values())]
NO_BUILD.extend(SITES.values())
def tissue(q):
    x,y,w,h,z,sg,f,kind,seed,d=q
    if min(w,h)<10.8:return 'unaltered'
    if -328<x<121 and 381<y<743:return 'rental'
    if -867<x<-343 and 335<y<723:return 'garden'
    if 121<x<569 and 378<y<712 and seed%3!=0:return 'sharing'
    return 'unaltered'
def recessed(q):
    x,y,w,h,z,sg,f,kind,seed,d=q
    part=tissue(q)
    if part=='unaltered':return q
    if part=='garden':
        raise_by=.44+1.25*(.5+.5*cos((x+380.)*.0097))*max(.2,1.-abs(y-406.)*.0023)
        floors=2+int(seed%5<3);front=min(h*.352,7.45)
        return x,y+sg*front*.5,w*.842,h-front,raise_by+floors*4.15,sg,floors,kind,seed,d
    if part=='rental':
        floors=2+int(seed%7==0);front=min(h*.271,4.61)
        return x,y+sg*front*.5,w*.978,h-front,.43+floors*3.554,sg,floors,kind,seed,d
    if part=='sharing':
        return x,y,w,h,3.011*(4+seed%2),sg,4+seed%2,kind,seed,d
ORIGINAL=H
H=[recessed(q) for q in ORIGINAL]
def write_map():
    from collections import Counter
    totals=Counter(b[-1] for b in H)
    data={'units':'m','transition_rows':dict(Counter(tissue(q) for q in ORIGINAL)),'parcels':len(H),'building_counts_by_district':dict(totals),'main_avenues_over_520m':sum(1 for d,y,x,X,w in R if X-x>=520),'lamp_count':len(L),'avenues':R,'axes':{'northwest':WEST_X,'northeast':EAST_X,'south':SOUTH_X},'landmark_exclusions':NO_BUILD,'bridges':BRIDGES}
    assert min(totals.values())>90 and len(H)>=600 and len(L)>=2000
    print(data['parcels'],data['lamp_count'],data['building_counts_by_district'],data['main_avenues_over_520m'])
    (HERE/'survey.json').write_text(json.dumps(data,indent=2),encoding='utf8')
    np.savez_compressed(HERE/'lots.npz',buildings=np.array([list(x[:-1])+[('west','east','port').index(x[-1])] for x in H]),lamps=np.array([x[:3] for x in L]))
    scale=.65;im=Image.new('RGB',(2048,1430),'#25292e');dr=ImageDraw.Draw(im)
    def point(x,y):return (1024+scale*x,700-scale*y)
    def poly(a,c): dr.polygon([point(x,y) for x,y in a],fill=c)
    for x,y,w,h,z,s,f,r,i,d in H:
        c={'west':'#d1b795','east':'#8994a0','port':'#a47463'}[d]
        dr.rectangle([point(x-w/2,y+h/2),point(x+w/2,y-h/2)],fill=c)
    pts=[(x,river(x)+52) for x in range(-1600,1601,8)]+[(x,river(x)-52) for x in range(1600,-1601,-8)]
    poly(pts,'#406070')
    for x in BRIDGES:dr.rectangle([point(x-7,river(x)+80),point(x+7,river(x)-80)],fill='#e0b772')
    for x,y,X,Y in NO_BUILD:dr.rectangle([point(x,Y),point(X,y)],outline='#f1d488',width=3)
    dr.line([point(x,rail(x)) for x in [-1550,1550]],fill='#e2c673',width=3)
    for x,y,_,d in L:dr.ellipse([point(x-1.3,y+1.3),point(x+1.3,y-1.3)],fill='#ebca74')
    from camera import Cam, LENS
    for n,k in enumerate(LENS):
        t0=k[0][0];t1=k[-1][0];p=[point(*Cam(t).eye[:2]) for t in np.linspace(t0,t1-.004,48)]
        dr.line(p,fill='#d95265',width=3)
        dr.text(p[0],f'{n+1:02d}',fill='white',stroke_width=2,stroke_fill='#291316')
    im.save(HERE/'blockout.png')
    # Verify all frames against actual footprint and eave height after camera smoothing.
    A=np.array([b[:5] for b in H]);bad=[]
    for n in range(2880):
        cam=Cam(n/24);x,y,z=cam.eye
        low=(np.abs(A[:,0]-x)<.5*A[:,2]+.7)&(np.abs(A[:,1]-y)<.5*A[:,3]+.7)&(A[:,4]+6>z)
        if low.any():bad.append(n)
    print('Possible camera/lot conflicts',len(bad),bad[:30])
if __name__=='__main__':write_map()
