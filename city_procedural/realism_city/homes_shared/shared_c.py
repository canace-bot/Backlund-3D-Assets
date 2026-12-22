"""Cherwood shared apartment. North +Y; metres; independent fictional plan.
The public opening of Lord of Mysteries ch.856 gives the neighbourhood, the
two housemates, kitchen, frying and papers. No invented printed title, address,
likeness or map. All furniture, details, working arrangement and scale original.
"""
from pathlib import Path
import sys
BASE=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(BASE/'edit'));sys.path.insert(0,str(BASE/'realism_city'/'homes_minsk'))
from coal import Shapes,np,pi,tau,cos,sin,V,atan2,sqrt,lru_cache,random
from bk_arch import Face,Mesh,box,bar,pipe,ball,cyl,pt,rz,rx,ry,Z
from bk_minsk_r import (B,F,oval,inset,pad,loop,arc,tube,ribbon,tone,shrub,smooth,window,pane,
    weather_wall,downpipe,glass,roof,IRON,COAL,DARK,INK,PINE,CREAM,TILE,BRICK,CLAY,SLAB,SETTS,
    MUD,WOOD,WALNUT,LIME,OAK,VELVET,GOLD,BRIGHT,DULLGOLD,BONE,PAPER,ZINC)
X,Y=-102.03,402.27; WORLD=V((X,Y,0.))
G=.442; H=.172; L=G+18*H; U=L+3.096; T=U+3.096
DEPTH=11.345; WALL=1.431; rise=.284; LOW=2.110; HIGH=LOW+rise*9
CHALK=('A69680',36);BUTTER=('C2A979',36);GROUT=('968877',37);LINEN=('BAAA92',31)
IRONBLUE=('405456',34);CEDAR=('775034',34);SAGE=('697462',34);PUTTY=('A99A7D',34)
RED=('803D32',34);ROSE=('70473F',31);JUTE=('826547',31);JADE=('345556',14)
BURL=('795539',33);WOOD2=('8D6B4C',33);DEEP=('402D21',33);HONEY=('987051',33)
STOCK=('8A5D45',35);RUSK=('936C53',35);AMBER=('A57F5D',35);DUSK=('5F5245',35)
FELT=('3A413B',31);BLUE=('465062',31);SPECK=('283039',31);MAT=('A4987F',31)
SMALT=('486175',14);CROCK=('CBBDA0',14);SHELL=('DED2AF',14);WASH=('607468',14)
POT=('8C4F37',14);BRASS=('AA7B43',39);VARNISH=('825530',34);PATINA=('635130',39)
LIGHT=('B18555',4);BULB=('D09D63',4);SILVER=('9A978B',32);STOVE=('37342D',32)
TAR=('393630',32);SMOKE=('514539',35);SLATE=('67605B',24);BREAK=('655342',19)
CORK=('71593D',33);GLASS=('25403D',38)
def patch(f,a,b,z0,z1,col,d=-.148,breadth=.289):
    if b>a+.001 and z1>z0+.001:f.B((a+b)*.5,(z0+z1)*.5,d,b-a,z1-z0,breadth,col)
def fill(f,a,b,z0,z1,gaps,col,d=-.148,breadth=.289):
    u=a
    for x,w,h,k in sorted(gaps):
        patch(f,u,x-w*.5,z0,z1,col,d,breadth)
        patch(f,x-w*.5,x+w*.5,z0,h,col,d,breadth)
        patch(f,x-w*.5,x+w*.5,k,z1,col,d,breadth)
        u=x+w*.5
    patch(f,u,b,z0,z1,col,d,breadth)
def apron(s,m):
    rng=random.Random(856)
    # Charcoal gutters. Paving ends at, not over, the retained municipal curb.
    B(s,-.059,-1.758,.035,34.69,3.687,.112,SLAB)
    for i in range(44):
        w=.78;x=-16.708+i*.78
        for j in range(6):
            y=-3.360+.623*j
            if abs(x)<2.4:pad(m,(x,y,.103),w-.007,.615,.058,tone(SLATE,rng.uniform(.906,1.096)),.007)
            else:B(s,x,y,.103,w-.008,.613,.058,tone(SLATE,rng.uniform(.887,1.08)))
    for a,b in [(-16.969,-12.96),(-11.383,-1.023),(1.023,6.044),(10.163,11.94),(13.983,16.963)]:
        w=b-a
        B(s,(a+b)*.5,-2.794,.254,w,.198,.252,GROUT)
        B(s,(a+b)*.5,-2.790,.404,w+.052,.246,.066,SLAB)
        for z in (.555,1.059):
            B(s,(a+b)*.5,-2.788,z,w+.037,.044,.037,IRON)
        for u in np.linspace(a+.015,b-.015,1+int(w/.166)):
            B(s,u,-2.788,.778,.024,.023,.771,IRON)
            B(s,u,-2.788,1.183,.065,.028,.067,IRON,pi*.25)
        for u in a,b:
            B(s,u,-2.788,.746,.076,.086,1.052,TAR)
            ball(s,(u,-2.788,1.294),.059,IRON)
        if w>2.:
            B(s,(a+b)*.5,-1.147,.173,w-.12,1.971,.087,MUD)
            for t in range(int(w/.43)):
                x=rng.uniform(a+.269,b-.269)
                y=rng.uniform(-2.321,-.789)
                u=V((x,y,.211));v=u+V((.015,-.09,rng.uniform(.26,.66)))
                pipe(s,u,v,.012,WALNUT)
                for i in range(7):
                    theta=4.17*i
                    p=V(pt(u,.195,theta,.207+i*.028))
                    q=u+(v-u)*.78*i/7
                    bar(s,p,q,.009,WOOD)
                    oval(s,p,(.087,.043,.025),rng.choice([SAGE,FELT,('575436',31)]),theta)
    for i in range(2):
        pad(m,(0.,-.995+.345*i,.212+.154*i),1.765,.356,.151,tone(GROUT,.912+i*.067),.012)
        for edge in (-.835,.835):B(s,edge,-.990+.346*i,.229+i*.154,.142,.354,.189,SLAB)
    pad(m,(0,-.065,.385),1.673,.816,.113,SLAB,.014)
    for x in (-.819,.819):
        bar(s,(x,-1.136,1.128),(x,-.368,1.343),.048,TAR)
        for i in range(3):
            y=-1.126+.358*i
            pipe(s,(x,y,.284+.148*i),(x,y,1.121+i*.1),.024,IRON)
def canopy(s,m,x,y,b):
    # Single working scullery light in a shallow enamel shade.
    p=V((x,y,b));tube(s,[p,p+(0.,-.197,0.),p+(0.,-.224,-.076)],.017,IRON)
    m.lathe(p+(0,-.224,-.089),[(.0,.023,None),(-.045,.072,IRON),(-.117,.192,IRONBLUE),
            (-.131,.19,ZINC),(-.118,.017,PUTTY)],16)
    oval(s,p+(0,-.224,-.238),(.061,.061,.079),LIGHT)
def entry(s,m):
    f=F(s,m)
    # Chipped individually coursed side walls; spring a shallow brick arch
    # above a glazed fanlight, with the damp band tracing the rainwater head.
    for a,b in [(-2.314,-.757),(.757,2.314)]:
        weather_wall(f,a,b,.25,3.484,STOCK,42+int(b*97),[(1.989,3.472)],[(a+.178,2.948)])
        f.B((a+b)*.5,.278,.047,b-a,.181,.211,SLAB)
    downpipe(f,1.989,T+.421,True)
    f.B(0.,3.164,-.152,1.518,.644,.301,STOCK)
    for sg in (-1,1):
        f.B(sg*.707,1.705,-.052,.105,2.556,.328,IRONBLUE)
        f.B(sg*.762,1.732,.116,.086,2.544,.084,PUTTY)
        f.B(sg*.844,.59,.083,.238,.349,.259,GROUT)
        for j in range(9):
            patch(f,sg*.854-.083,sg*.854+.083,.742+j*.244,.978+j*.244,AMBER,.096,.131)
    for seg in range(17):
        a=.904+1.331*seg/17;b=.904+1.331*(seg+1)/17-.006
        f.band(0,1.987,.156,1.246,.264,tone((AMBER[0],35.1),.938+.14*cos(seg*4.13)),2,a,b,.193,STOCK)
    f.B(0.,2.716,-.085,1.368,.083,.204,SAGE)
    f.B(0.,2.873,-.104,1.312,.252,.044,LIGHT)
    for i in range(6):f.B((i-2.5)*.238,2.878,-.06,.023,.307,.072,PINE)
    # Door on its hinge, not a texture. Separate hinge leaf and worn grip.
    door(s,m,-.649,.075,G,1.291,2.225,1.516,IRONBLUE)
    for j in range(4):
        z=1.191+.163*j
        f.B(1.167,z,.122,.419,.151,.132,IRONBLUE)
        f.B(1.167,z+.012,.194,.334,.048,.019,BRASS)
        f.B(1.167,z+.018,.208,.262,.021,.007,DARK)
        for x in (1.021,1.313):f.C(x,z+.018,.211,.007,.007,DULLGOLD)
        if j in (0,2):f.B(1.148,z+.017,.229,.186,.014,.065,PAPER)
    canopy(s,m,-1.202,-.032,2.866)
def door(s,m,x,y,floor,w,h,angle,c=SAGE,knob=True):
    u=F(s,m,x,y,angle,floor)
    u.B(w*.5,h*.5+.019,0,w,h-.032,.049,c)
    for sg in (-1.,1.):
        for j in range(2):
            H=(.295,.492)[j]*h
            z=h*(.233,.697)[j]
            for a in range(2):
                r=(.278+.449*a)*w
                u.B(r,z,sg*.027,w*.395,H,.016,tone(c,.765))
                u.B(r,z,sg*.034,w*.359,H-.034,.016,tone(c,1.074))
                for sd in (-1.,1.):u.B(r+sd*.176*w,z,sg*.043,.016,H-.042,.014,tone(c,1.16))
        if knob:
            u.B(w-.077,.999,sg*.026,.063,.204,.029,PATINA)
            u.C(w-.077,1.031,sg*.045,.026,.034,BRASS)
            oval(s,u.P(w-.077,1.031,sg*.074),(.029,.03,.027),GOLD)
            u.C(w-.077,.969,sg*.049,.009,.017,TAR)
    for z in (.191,.972,h-.131):u.T(.009,z,.038,.013,.116,DULLGOLD)
    u.B(w-.005,1.,.001,.012,.172,.05,BRASS)
    u.B(w+.012,1.021,.002,.032,.033,.021,ZINC)
    for i in range(26):
        a=i*3.31
        u.Q(w-.095+(.063+.004*(i%5))*cos(a),1.02+.104*sin(a),.0265,.008+i%4*.004,.004,tone(CEDAR,.917+.11*cos(a*2.)))
def sidehouse(s,m,x,w,y,d,h,c,doorx,seed):
    # Deeper, lower adjoining plastered terraces, not a copied apartment module.
    B(s,x,y+d*.5,h*.5,w,d,h,c)
    f=F(s,m,x,y)
    roof(s,m,x,w,y,d,h+.104,1.829,c,[x+w*.321,x-w*.332])
    for j in range(3):
        for u in (-w*.323,0,w*.323):
            if abs(u-(doorx-x))<1.09 and j==0:continue
            window(f,u,1.982+j*2.771,1.103,1.585,j*11+int(u)+seed,(j+int(u)+seed)%5==0,False,SAGE)
        f.B(.0,.609+j*2.77,.014,w+.051,.106,.207,GROUT)
    k=doorx-x
    f.B(k,1.489,.065,1.337,2.338,.134,DEEP)
    door(s,m,doorx-.52,y-.166,.321,1.042,2.089,0.,RED)
    f.B(k,2.563,.149,1.444,.242,.422,LIME)
    f.B(k,.248,.309,1.338,.191,.633,SLAB)
    for sg in (-1,1):f.B(k+sg*.608,1.352,.122,.143,2.346,.219,LIME)
    downpipe(f,-w*.461,h-.132)
    r=F(s,m,x,y+d,pi)
    for j in range(3):
        for u in (-w*.298,w*.298):window(r,u,1.943+2.77*j,1.13,1.461,j*5+int(u),j==1,False,SAGE)
def elevations(s,m):
    apron(s,m)
    sidehouse(s,m,-12.348,9.414,.736,10.426,8.952,CLAY,-12.314,46)
    sidehouse(s,m,13.164,8.282,1.063,12.165,9.248,AMBER,13.04,27)
    f=F(s,m)
    gaps=[(-4.46,1.303,.983,2.727),(4.473,1.293,.981,2.734)]
    for a,b,idx in [(-7.411,-2.314,0),(2.314,6.979,1)]:
        fill(f,a,b,.00,L-.069,[gaps[idx]],STOCK)
        x,w,v,k=gaps[idx]
        pane(f,x,(v+k)*.5,w-.086,k-v,0,idx,idx==1,False,SAGE)
        f.B(x,v-.056,.061,w+.291,.118,.357,LIME)
    entry(s,m)
    # Two actual openings at the first-floor table; reveal and sill reach just inside.
    spans=[(-5.404,1.23),(-2.859,1.23),(-.06,1.057),(3.21,1.253),(5.46,1.253)]
    fill(f,-7.411,6.979,L-.079,U-.081,[(x,w,L+.778,L+2.549) for x,w in spans],STOCK)
    for j,(x,w) in enumerate(spans):
        c=CREAM if j>2 else SAGE
        pane(f,x,L+1.663,w-.067,1.777,.278 if j==3 else 0,j,j==0,j>=3,c)
        f.B(x,L+.752,.008,w+.223,.128,.651,LIME)
        f.B(x,L+2.598,.019,w+.317,.119,.298,AMBER)
        for v in (-1,1):
            f.B(x+v*w*.512,L+1.678,-.124,.053,1.81,.371,c)
            f.B(x+v*w*.36,L+.633,.091,.1,.136,.223,GROUT)
    for level in (U,T):
        f.B(-.216,level+1.55,-.152,14.389,3.109,.301,STOCK)
        for i,(x,w) in enumerate(spans):window(f,x,level+1.64,w-.051,1.696,i*4+int(level),(i+int(level))%3==1,False,CREAM if i%2 else SAGE)
    for z in (L-.139,U-.13,T-.13,T+2.953):
        f.B(-.216,z,.05,14.448,.094,.202,GROUT)
        f.B(-.216,z+.084,.05,14.452,.057,.234,PUTTY)
    for sg in (-1,1):
        x=-7.298 if sg<0 else 6.892
        B(s,x,DEPTH*.5,6.409,.226,DEPTH,12.818,STOCK)
        for z in np.arange(.41,12.61,.322):
            f.B(x+sg*.005,z,.044,.272+.077*cos(z*9.85),.301,.163,RUSK)
    fill(F(s,m,0,DEPTH,pi),-6.986,7.411,.0,12.818,[(0.,1.785,3.305,4.761)],RUSK,-.107,.214)
    g=F(s,m,0,DEPTH,pi)
    pane(g,0.,4.033,1.721,1.456,0,13,False,True,IRONBLUE)
    for k in (-1.,1.):
        g.B(k*.944,4.039,.061,.126,1.666,.351,SLAB)
    g.B(0.,3.246,.041,2.123,.136,.479,GROUT)
    g.B(0.,4.835,.044,2.124,.165,.453,AMBER)
    r=F(s,m,-.216,DEPTH,pi)
    for level in (G,L,U,T):
        for j,x in enumerate((-5.703,-2.87,-.046,2.293,5.12)):
            if j==2 and level in (G,L):continue
            window(r,x,level+1.574,1.021,1.543,j*3+int(level),(j+int(level))%4==0,False,IRONBLUE)
    # A paired rear courtyard; the coal range feeds the eastern ridge flue.
    roof(s,m,-.216,14.403,0.,DEPTH,T+3.119,2.549,CLAY,[-6.014,-.224,4.057])
    B(s,-.217,DEPTH*.5,U+3.086,14.075,DEPTH-.406,6.173,CLAY)
    B(s,-.216,DEPTH*.5,.148,14.313,DEPTH-.082,.296,GROUT)
    B(s,6.142,6.998,11.053,.607,.563,8.924,SMOKE)
    B(s,6.142,6.998,15.534,.762,.66,.145,SLAB)
    for x in (5.972,6.295):
        m.lathe((x,6.998,15.59),[(0,.146,None),(.231,.129,CLAY),(.542,.102,CLAY),(.606,.129,CLAY),(.645,.126,DUSK),(.64,.003,TAR)],15)
    # The back court leaves one through-way to the mews for deliveries and shared drying.
    B(s,-.073,24.221,.016,34.288,25.453,.063,BREAK)
    for x,y,w,d in [(-13.326,17.49,7.41,6.45),(-4.152,19.745,5.969,3.833),(13.76,23.432,6.628,10.81),
                    (1.755,31.274,7.673,6.472),(-9.354,32.01,13.339,6.978)]:
        height=3.041+(w>6.2)*2.614
        B(s,x,y,height*.5,w,d,height,CLAY)
        roof(s,m,x,w,y-d*.5,d,height+.066,1.14,CLAY,[x+.317*w])
        r=F(s,m,x,y-d*.5)
        r.B(-.231*w,1.095,.059,1.66,2.206,.127,IRONBLUE)
        for k in range(int(w//.163)):r.B(k*.16-w*.5,.328,.099,.064,.337,.187,SLAB)
        window(r,.196*w,1.648,1.182,1.251,3,False,False,PUTTY)
        if w>6.2:
            for a in (-1,1):window(r,a*.243*w,4.15,1.089,1.233,6,a<0,False,PUTTY)
    for x in (-7.82,7.346):
        B(s,x,22.071,.524,.188,17.826,1.051,DUSK)
        B(s,x,22.071,1.093,.211,17.826,.118,SLATE)
    for x in (-3.514,5.247):
        pipe(s,(x,14.552,.016),(x,14.552,2.315),.038,CEDAR)
    for i in range(20):
        a=i/20;b=(i+1)/20
        pipe(s,(-3.514+8.761*a,14.552,2.153-.29*sin(a*pi)),(-3.514+8.761*b,14.552,2.153-.29*sin(b*pi)),.006,TAR)

def lamp(s,m,x,y,top,drop=.613,glass=True):
    q=top-drop
    pipe(s,(x,y,q),(x,y,top),.008,TAR)
    cyl(s,(x,y,top-.032),.082,.059,IRON)
    m.lathe((x,y,q),[(.094,.021,None),(.028,.042,BRASS),(.0,.078,PUTTY),(-.074,.164,CHALK if glass else SAGE),
           (-.097,.192,CHALK if glass else SAGE),(-.103,.193,BRASS),(-.098,.073,LINEN)],18)
    oval(s,(x,y,q-.097),(.048,.048,.071),LIGHT)
def tiles(s,m,x0,x1,y0,y1,z,p=.268):
    for i,x in enumerate(np.arange(x0,x1-.008,p)):
        w=min(p,x1-x)
        for j,y in enumerate(np.arange(y0,y1-.008,p)):
            d=min(p,y1-y)
            pad(m,(x+w*.5,y+d*.5,z-.012),w-.004,d-.004,.024,tone(SAGE if (i+j)%2==1 else CHALK,.965+.044*cos(i*2.41+j*3.66)),.003)
def boards(s,m,x0,x1,y0,y1,z,seed):
    rng=random.Random(seed)
    for i,x in enumerate(np.arange(x0,x1-.012,.168)):
        w=min(.168,x1-x)
        y=y0
        while y<y1-.003:
            d=min(y1-y,rng.uniform(.85,1.977) if y==y0 else rng.uniform(1.73,3.103))
            if y1-y-d<.147:d=y1-y
            pad(m,(x+w*.5,y+d*.5,z-.021),w-.0017,d-.0019,.042,tone(WOOD2,rng.uniform(.766,1.066)),.0018)
            for b in (-.316,.316):
                cyl(s,(x+w*(.5+b),y+.026,z-.0004),.00234,.0024,IRON)
            y+=d
def dado(f,a,b,z,h=2.845,c=CHALK,lower=SAGE):
    # At the corridor side of the walls. A simple washable lower coat,
    # oak impact strip and a taller skirting board at floor level.
    patch(f,a,b,z+.004,z+h,c,-.005,.014)
    patch(f,a,b,z+.002,z+1.096,lower,.01,.021)
    for v,depth,hh,mat in [(.092,.021,.158,tone(lower,.756)),(.181,.033,.022,tone(lower,.896)),(1.093,.03,.054,CEDAR),(1.122,.044,.018,VARNISH)]:
        f.B((a+b)*.5,z+v,depth,b-a,hh,.041,mat)
def landing(s,m):
    B(s,-.213,5.633,G-.104,14.097,10.919,.159,GROUT)
    B(s,0.,.291,G-.012,1.391,.329,.031,VARNISH)
    tiles(s,m,-1.362,1.362,.179,2.11,G)
    B(s,-.191,3.593,G-.005,1.114,2.814,.004,SLAB)
    B(s,.04,5.227,G-.082,2.641,5.666,.13,SLATE)
    for x in (-4.203,4.164):
        B(s,x,5.646,1.838,5.399,10.762,2.945,DUSK)
    # Two real stair flights plus actual landing, no hidden ceiling in the climb.
    B(s,.0,1.142,L-.122,2.834,1.943,.166,WOOD)
    B(s,.0,8.419,3.162,2.864,5.473,.169,WOOD)
    B(s,.0,8.419,4.864,2.864,5.473,.12,CHALK)
    for k in (-1,1):B(s,.989*k,8.419,4.031,.127,5.471,1.584,CHALK)
    B(s,-4.27,5.622,L-.121,5.721,11.007,.167,WOOD)
    B(s,4.107,5.622,L-.121,5.304,11.007,.167,WOOD)
    B(s,.0,3.276,U-.071,2.838,6.536,.162,BUTTER)
    B(s,-4.24,5.62,L+1.499,5.486,10.778,3.057,CLAY)
    fill(F(s,m,0.,5.691),-1.427,1.427,.289,6.564,[(0.,1.766,3.304,4.767)],BUTTER,-.065,.129)
    B(s,.0,5.672,1.479,2.71,.059,2.598,IRONBLUE)
    B(s,-.067,.303,L+.348,2.708,.03,.695,SAGE)
    fill(F(s,m,0.,.334,pi),-1.302,1.33,L+.586,U-.116,[(.06,1.027,L+.763,L+2.547)],BUTTER,0.,.047)
    B(s,.0,5.671,3.136,2.727,.064,.061,CEDAR)
    for x in (-.462,.462):
        B(s,x,5.631,4.039,.831,.051,1.404,('745736',4))
        for a in (-1,1):
            B(s,x+a*.427,5.587,4.044,.061,.085,1.542,DEEP)
            B(s,x,5.588,4.043+a*.727,.893,.091,.068,DEEP)
        B(s,x,5.609,4.036,.028,.049,1.376,WALNUT)
        B(s,x,5.593,4.133,.825,.063,.034,WALNUT)
    B(s,0,5.567,3.247,2.186,.226,.086,VARNISH)
    for k in (-1.,1.):
        x=k*(WALL+.019)
        g=F(s,m,x,.0,-k*pi*.5)
        if k<0:
            B(s,x,3.124,L+1.418,.166,5.789,3.124,CHALK)
            door(s,m,x+.139,1.638,L,1.047,2.117,-pi*.5,IRONBLUE)
        else:
            B(s,x,.404,L+1.421,.169,.364,3.194,BUTTER)
            B(s,x,3.875,L+1.434,.168,4.321,3.064,BUTTER)
            B(s,x,1.152,L+2.668,.169,1.188,.943,BUTTER)
        B(s,k*1.37,2.956,G+1.518,.127,5.602,3.042,BUTTER)
        f=F(s,m,1.301*k,0,pi*.5 if k<0 else -pi*.5)
        a,b=(.244,5.729) if k<0 else (-5.729,-.244)
        dado(f,a,b,G,2.924,CHALK,IRONBLUE)
        door(s,m,1.202*k,1.674 if k<0 else .529,G,1.095,2.144,pi*.5*k,SAGE)
        f=F(s,m,1.349*k,0,pi*.5 if k<0 else -pi*.5)
        a,b=(1.743,5.705) if k<0 else (-5.705,-1.743)
        dado(f,a,b,L,2.743,BUTTER,IRONBLUE)
    boards(s,m,-1.351,1.348,.208,LOW,L,784)
    B(s,0.,(HIGH+5.719)*.5,G+9*H-.141,2.703,5.719-HIGH,.208,WOOD)
    boards(s,m,-1.307,1.307,HIGH,5.719,G+9*H,113)
    for k in (-1,1):
        x=k*.661;dy=-k;start=LOW if k==-1 else HIGH
        z=G+(k+1)*4.5*H
        for j in range(9):
            y=start+dy*rise*(j+.5);v=z+(j+1)*H
            B(s,x,y-dy*.127,v-.136,1.194,.031,.193,tone(BURL,.776+.106*sin(3.79*j)))
            pad(m,(x,y-dy*.014,v-.022),1.203,.324,.044,tone(CEDAR,.9+.13*cos(j*2.282)),.006)
            # The middle of a frequently used nosing loses the darker stain.
            B(s,x-.042,y-dy*.154,v-.001,.523,.014,.003,tone(HONEY,.894+.067*sin(j)))
            for a in (-.416,.416):cyl(s,(x+a,y,v-.0003),.0031,.0028,IRON)
        for side in (-1,1):
            xx=x+side*.553
            bar(s,(xx,start,z-.081),(xx,start+dy*9*rise,z+9*H-.081),.085,DEEP,.224)
            bar(s,(xx,start+.018*dy,z+1.014),(xx,start+dy*(rise*9+.014),z+9*H+1.014),.066,CEDAR,.051)
            if side==-k:
                for i in range(18):
                    y=start+dy*rise*(i+.465)/2.;q=z+H*(1+i//2)
                    pipe(s,(xx,y,q),(xx,y,z+1.021+H*(i+.465)/2),.015,IRON)
                    cyl(s,(xx,y,q+.158),.023,.066,BRASS)
                for u in (0.,1.):
                    y=start+dy*(.042+u*(9*rise-.087));q=z+u*9*H
                    B(s,xx,y,q+.552,.101,.104,1.101,WOOD)
                    ball(s,(xx,y,q+1.128),.073,CEDAR)
            else:
                for i in (1,4,7):
                    y=start+dy*rise*(i+.5);q=z+H*(i+.5)
                    pipe(s,(xx,y,q+.979),(xx+side*.121,y,q+.956),.014,BRASS)
    lamp(s,m,-.169,1.286,L-.149,.458,False)
    lamp(s,m,.133,4.89,U-.12,.722)
    # Upstairs habitation. Lintel, mortise plate, hinges, keyhole, a slit of warmer reflected floor light.
    f=F(s,m,1.368,1.148,-pi*.5,L)
    for sg in (-1,1):
        f.B(.526*sg,1.09,.001,.081,2.236,.254,PUTTY)
        f.B(.572*sg,1.084,.097,.067,2.225,.044,CREAM)
    f.B(0,2.203,.023,1.211,.111,.236,CREAM)
    f.B(0,2.422,.121,.909,.321,.045,('7D5831',4))
    for i in (-1,0,1):f.B(.216*i,2.422,.158,.029,.327,.057,VARNISH)
    f.B(-.479,1.016,-.048,.011,.173,.071,BRASS)
    f.B(-.476,1.016,.013,.017,.186,.076,BRASS)
    f.B(-.465,1.042,.022,.009,.056,.027,DARK)
    f.B(-.466,1.002,.026,.009,.023,.025,DARK)
    f.B(-.47,1.034,-.048,.004,.044,.03,DARK)
    f.B(0.,.006,-.053,1.011,.012,.263,CEDAR)
    f.B(0.,.014,-.123,.871,.006,.017,BRASS)
    # The actual hinged leaf is instantiated with moving() using set_arrival().
    for u in (-.368,.368):
        f.C(u,.017,-.147,.005,.008,BRASS)
    # Mat woven with alternating darker ends.
    for i in range(17):
        B(s,1.006,.782+i*.044,L+.006,.497,.041,.011,tone(JUTE,.84+.167*cos(i*4.58)))
def room(s,m):
    # Dining/sitting room faces south. The stove can be seen from the open door.
    boards(s,m,1.491,6.805,.287,7.414,L,379)
    B(s,4.14,3.83,U-.096,5.489,7.313,.175,CHALK)
    B(s,4.157,7.424,L+1.437,5.51,.126,3.013,CHALK)
    B(s,2.824,5.621,L+1.453,2.642,.133,3.076,CHALK)
    B(s,1.433,5.165,L+1.423,.147,3.534,3.12,CHALK)
    for x in (2.104,3.246):door(s,m,x-.41,5.506,L,.828,2.031,0.,SAGE)
    # Opening x3.69..5.78 tracks a line from the threshold to stove.
    f=F(s,m,0.,4.482)
    fill(f,1.487,6.818,L,U-.149,[(2.199,1.032,L,L+2.125),(4.739,2.083,L,L+2.204)],CHALK,0.,.162)
    for a,b in [(1.525,1.683),(2.707,3.712),(5.778,6.775)]:dado(F(s,m,0,4.388),a,b,L,2.862,BUTTER,SAGE)
    for x,w,h in [(2.199,1.032,2.125),(4.739,2.083,2.204)]:
        f.B(x,L+h,.022,w+.115,.094,.238,PUTTY)
        for sg in (-1,1):
            f.B(x+sg*w*.5,L+h*.5,.0,.064,h,.232,PUTTY)
            f.B(x+sg*(w*.5+.028),L+h*.5,.134,.057,h,.056,CREAM)
    B(s,3.623,5.936,L+1.466,.116,2.826,2.937,CHALK)
    B(s,3.72,6.632,L+2.228,.273,1.047,.827,CHALK)
    # Continuous skirting, warm shell plaster against painted lower walls.
    dado(F(s,m,1.542,0.,pi*.5),1.744,4.381,L,2.863,BUTTER,SAGE)
    dado(F(s,m,6.779,0.,-pi*.5),-4.382,-.289,L,2.863,BUTTER,SAGE)
    g=F(s,m,0.,.316,pi)
    fill(g,-6.782,-1.514,L,U-.16,[(-3.21,1.224,L+.792,L+2.554),(-5.46,1.224,L+.792,L+2.554)],BUTTER,.0,.045)
    for z,b in [(.063,.121),(.713,.047),(2.712,.074)]:
        g.B(-4.142,L+z,.033,5.232,b,.041,SAGE)
    # Bottle green catches just rubbed bright, wide integral sills.
    for x in (3.21,5.46):
        f=F(s,m,x,.336,pi,L)
        for a in (-1.,1.):
            f.B(a*.627,1.642,.028,.069,1.831,.084,CREAM)
            f.B(.54*a,.816,.059,.049,.018,.048,DULLGOLD)
        f.B(0.,.776,.031,1.374,.043,.149,PUTTY)
        f.B(0.,2.563,.041,1.375,.065,.091,PUTTY)
        pipe(s,(x-.844,.496,L+2.564),(x+.844,.496,L+2.564),.013,WOOD)
        for a in (-1.,1.):
            ball(s,(x+.847*a,.496,L+2.564),.037,BRASS)
    # Hearth side floor tiled to contain cooking water. No step across the door.
    tiles(s,m,3.692,6.767,4.483,7.334,L+.016,.26)
    lamp(s,m,4.038,1.994,U-.169,.657)
    lamp(s,m,5.12,5.809,U-.169,.589,False)
    lamp(s,m,2.726,4.936,U-.149,.454,False)

def writing(m,o,a,k=1.,fold=False):
    # Lifted corners and uneven cropped deckle; no printed title or fake alphabet.
    p=V(o);R=rz(a)
    def P(u,v,h=.0):
        w=max(0.,1-((u-.095)/.063)**2-((v-.124)/.082)**2)
        return p+R@V((u*k,v*k,h+.0075*w*w+(.002 if not fold else .034)*max(0.,(.064-u)/.179)**5))
    for j in range(10):
        v=-.141+j*.0282;w=v+.0282
        for i in range(7):
            x=-.094+i*.02686;q=x+.02686
            m.q(P(x,v),P(q,v),P(q,w),P(x,w),tone(PAPER,1.12))
    for i in range(18):
        y=.106-.0115*i
        for l in range(5):
            if l==4 and i%5==0:continue
            u=-.076+.031*l+.002*(i%3)
            v=u+.022+.005*sin(i*2.147+l*4.21)
            h=.00081
            m.q(P(u,y,h),P(v,y,h),P(v,y+.0018,h),P(u,y+.0018,h),tone(INK,1.068+.23*sin(i*4.2+l)))
def furniture(s,m):
    # A narrow used hall shelf, positioned where a returning lodger can drop her papers.
    f=F(s,m,1.562,2.712,pi*.5,L)
    f.B(0,.831,.184,1.201,.055,.372,BURL)
    f.B(.0,.724,.159,1.103,.151,.328,CEDAR)
    for a in (-1,1):
        for b in (.051,.287):
            f.B(a*.456,.346,b,.051,.646,.061,WOOD)
        f.B(a*.251,.731,.34,.491,.107,.027,WOOD2)
        f.C(a*.247,.737,.372,.018,.046,BRASS)
    for i in range(5):writing(m,(1.764-.009*i,2.588+.002*i,L+.86+i*.002),-1.776+.045*i,.974,i==4)
    # Brass key and bent split-ring; its hook and the other occupant's coat.
    p=V((1.768,2.941,L+.865));loop(s,p,.022,.0021,BRASS)
    for j in range(2):
        q=V(pt(p,.052,-.966+j*.653,.004*j))
        pipe(s,p,q,.003,BRASS)
        B(s,*q,.014,.007,.006,BRASS)
    f.B(-.026,1.684,.046,1.209,.129,.053,WOOD)
    for j in range(4):
        x=(j-1.5)*.283;u=f.P(x,1.691,.09)
        f.C(x,1.686,.088,.029,.028,DULLGOLD)
        tube(s,[u,u+(.087,.0,-.042),u+(.105,.0,-.021),u+(.114,.0,.019)],.008,BRASS)
        ball(s,u+(.113,.0,.027),.013,GOLD)
    # Correspondence bag with strap, modest outer coat folded over the adjacent peg.
    f.B(.383,1.135,.186,.37,.287,.098,('6C412C',34))
    inset(f,.384,1.191,.245,.371,.133,('764B33',34),.008,.011)
    for a in (-1.,1.):
        f.L((.377+.16*a,1.263,.159),(.406+.025*a,1.702,.172),.024,WALNUT,.019)
        f.B(.38+.094*a,1.098,.262,.027,.142,.014,VARNISH)
        f.B(.38+.094*a,1.112,.271,.034,.029,.009,BRASS)
    for j in range(14):
        q=(j-7)*.0151
        f.L((-.423+q*.207,1.716,.171),(-.431+q,1.596,.203+.028*cos(2.33*j)),.022,tone(BLUE,.819+.257*sin(j*3.51)))
        f.L((-.431+q,1.596,.203+.028*cos(2.33*j)),(-.437+q*1.138,.949+.027*cos(j),.219+.023*cos(2.33*j)),.023,tone(BLUE,.888+.19*sin(j*3.51)))
    # A falling collar and sleeves soften the pegged coat instead of a flat fringe.
    for a in (-1,1):
        p=f.P(-.407+.084*a,1.591,.202)
        q=f.P(-.431+.144*a,1.174,.231)
        m.tri(p,f.P(-.402,1.492,.274),f.P(-.439+.042*a,1.707,.234),tone(BLUE,1.331))
        for j in range(8):
            theta=tau*j/8
            delta=V((.056*cos(theta),.042*sin(theta),.014*cos(theta)))
            w=V((.056*cos(theta+.7854),.042*sin(theta+.7854),.014*cos(theta+.7854)))
            m.q(p+delta,p+w,q+w,q+delta,tone(BLUE,.93+.132*cos(3.411*j)))
    # Letter and notebook shelves with a break where a satchel would have rested.
    f=F(s,m,6.759,3.014,-pi*.5,L)
    f.B(0,.736,.052,1.473,1.469,.087,CEDAR)
    for sg in (-1,1):f.B(.698*sg,.755,.164,.048,1.471,.324,BURL)
    rng=random.Random(757)
    for j in range(4):
        v=.083+j*.341
        f.B(.0,v,.171,1.422,.041,.357,WOOD)
        x=-.673
        if j==1:x=-.091
        while x<.57:
            w=rng.uniform(.026,.061);h=rng.uniform(.186,.273)
            c=rng.choice([RED,DEEP,SAGE,IRONBLUE,CEDAR,('8D7456',34)])
            d=.294+rng.uniform(-.019,.016)
            f.B(x+w*.5,v+h*.5+.021,.174,w-.002,h,(d-.174)*2,c)
            for u in (.067,h-.011):f.B(x+w*.5,v+u,d+.002,.78*w,.004,.006,BRASS)
            x+=w
    f.B(0,1.493,.184,1.502,.047,.396,BURL)
    # Hand-me-down loveseat with bulging cushions and worn contrasting welt.
    f=F(s,m,1.949,3.817,pi*.5,L)
    f.B(.0,.29,.066,1.058,.241,.719,DEEP)
    for a in (-1,1):
        f.B(a*.434,.441,.031,.189,.404,.681,ROSE)
        f.B(a*.434,.638,.043,.197,.034,.697,CEDAR)
        for k in (-.216,.293):f.B(a*.361,.128,k,.067,.246,.066,WOOD)
    for j in range(6):
        f.B(0,.428,.312+j*.008,.708,.051,.051,tone(ROSE,.961+.116*sin(j)))
    oval(s,f.P(0,.443,.036),(.329,.446,.096),ROSE)
    oval(s,f.P(0,.638,-.232),(.128,.515,.407),ROSE)
    for u in (-.23,.0,.23):ball(s,f.P(u,.719,-.109),.018,VELVET)
def chair(s,m,x,y,a):
    f=F(s,m,x,y,a,L)
    for u in (-.16,.16):
        for v in (-.153,.153):
            f.L((1.113*u,.018,v*1.079),(u,.421,v),.037,BURL)
        f.L((u,.172,-.164),(u,.172,.164),.017,WOOD)
        f.L((u,.421,-.168),(u*1.113,.857,-.219),.033,CEDAR)
    f.B(0,.153,-.021,.333,.027,.026,WOOD)
    f.B(0,.431,.0,.394,.041,.408,CEDAR)
    f.B(0,.837,-.216,.414,.1,.047,VARNISH)
    for j in (-2,-1,0,1,2):f.L((j*.053,.432,-.172),(j*.058,.791,-.207),.017,BURL)
def mug(s,m,p,c,a=0):
    p=V(p)
    m.lathe(p,[(.0003,.008,None),(.001,.031,c),(.009,.032,c),(.067,.042,c),(.074,.042,c),(.075,.039,SHELL),
              (.065,.039,SHELL),(.064,.0004,('492615',14))],24)
    pts=[]
    for v in np.linspace(-pi*.5,pi*.5,14):
        r=.035+.025*cos(v)+.0035*sin(v)
        pts.append(p+V((cos(a)*r,sin(a)*r,.043+.021*sin(v))))
    for v,w in zip(pts,pts[1:]):s.line(v,w,.00381,*c)
def bowl(s,m,p,r,h,mat=CROCK):
    m.lathe(p,[(.002,.015,None),(.0,.47*r,mat),(.16*h,.51*r,mat),(.513*h,.813*r,mat),
               (.96*h,.993*r,mat),(h,1.012*r,mat),(1.068*h,.951*r,SMALT),(.928*h,.902*r,SHELL),
               (.57*h,.739*r,SHELL),(.247*h,.41*r,SHELL),(.248*h,.001,SHELL)],26)
def sharedtable(s,m):
    x,y,z=4.08,1.843,L+.758
    for a in (-1,1):
        for b in (-1,1):
            p=(x+a*.631,y+b*.309,L)
            m.lathe(p,[(0,.027,None),(.027,.038,CEDAR),(.048,.027,BURL),(.373,.022,BURL),
                    (.498,.035,CEDAR),(.532,.041,BURL),(.582,.031,WOOD),(.739,.035,WOOD)],10)
        B(s,x+a*.625,y,L+.638,.042,.622,.143,WOOD)
        B(s,x,y+a*.311,L+.638,1.275,.042,.143,BURL)
    for j in range(5):
        pad(m,(x,y+(j-2)*.163,z-.021),1.485,.162,.042,tone(HONEY,.91+.079*sin(j*4.1)),.004)
    chair(s,m,3.938,1.169,pi-.031)
    chair(s,m,4.978,1.939,-pi*.483)
    # A single open notebook, simple ink bottle and slender wood pen.
    for a in (-1,1):
        B(s,3.679+a*.077,1.903,z+.013,.154,.216,.021,SAGE,.18)
        writing(m,(3.681+a*.077,1.907+a*.014,z+.025),.179,.765)
    p=V((3.538,1.613,z))
    m.lathe(p,[(.001,.028,None),(.037,.029,GLASS),(.052,.019,GLASS),(.066,.019,GLASS),(.067,.007,CORK)],14)
    pipe(s,(3.816,2.029,z+.04),(3.72,1.897,z+.034),.0031,CEDAR)
    pipe(s,(3.72,1.897,z+.034),(3.71,1.884,z+.034),.002,GOLD)
    mug(s,m,(3.983,1.627,z),SMALT,2.493)
    mug(s,m,(4.571,2.06,z),JADE,-.614)
    bowl(s,m,(4.491,1.743,z),.128,.026)
    bowl(s,m,(4.192,1.982,z),.129,.028)
    for j in range(3):
        p=V((4.157+j*.041,1.945+j*.021,z+.032+j*.015))
        oval(s,p,(.068,.043,.023),('B0814D',33),.314+j*1.86)
        for k in range(7):ball(s,p+V((.036*cos(j+k),.023*sin(k*4.1),.019)),.004,('DCB873',36))
    for x in (4.311,4.669):
        oval(s,(x,1.692,z+.005),(.009,.073,.004),SILVER)
        oval(s,(x,1.765,z+.009),(.017,.033,.006),SILVER)
    # Faint shallow crescents in oil and varnish exactly at the mugs.
    for x,y in [(3.971,1.661),(4.548,2.042)]:
        m.ring((x,y,z+.00081),.036,.0017,tone(WOOD,.917),31)
def chicken(s,m,p,a,size,seed):
    # Ragged batter silhouette with a paler bone joint. No stock asset.
    p=V(p);R=rz(a);rng=random.Random(seed)
    base=('A36B34',33)
    s.sphere(p,(.047*size,.034*size,.025*size),*base,R)
    s.sphere(p+R@V((.033,0,.003))*size,(.031*size,.021*size,.016*size),*base,R)
    for _ in range(44):
        u=rng.uniform(-1,1);b=rng.uniform(0,pi)
        pos=p+R@V((.044*u,.031*sqrt(1-u*u)*cos(b),.023*sqrt(1-u*u)*sin(b)))*size
        r=size*rng.uniform(.004,.0086)
        oval(s,pos,(r*1.413,r,r*.86),tone(('BB7D3B',33),rng.uniform(.71,1.2)),b)
    pipe(s,p+R@V((.044,0,0))*size,p+R@V((.081,0.,.006))*size,.007*size,CROCK)
    for b in (-.005,.005):ball(s,p+R@V((.081,b,.006))*size,.008*size,CROCK)
def range_room(s,m):
    # Pocket range (no fantasy naked flames). Every exterior flue has a resting end.
    z=L+.016
    f=F(s,m,5.986,6.885,0,z)
    for a in (-1,1):
        for b in (.318,-.254):f.B(.391*a,.093,b,.071,.185,.075,TAR)
    f.B(0.,.462,.017,.921,.686,.689,STOVE)
    for v in (.174,.75,.787):f.B(0,v,.014,.938,.026,.706,tone(ZINC,.83))
    f.B(0,.812,.008,.981,.041,.751,TAR)
    for x,w,h,q in [(-.243,.338,.341,.519),(.196,.39,.409,.49),(-.242,.33,.133,.23)]:
        inset(f,x,q,.389,w,h,IRON,.011,.021)
        inset(f,x,q,.393,w-.041,h-.04,TAR,.011,.009)
        f.C(x+w*.337,q+.037,.425,.018,.065,BRASS)
        f.B(x+w*.257,q+.036,.469,.106,.019,.026,VARNISH)
        for a in (-1,1):f.T(x-w*.49,q+a*h*.29,.399,.017,.052,IRON)
    for i in range(6):
        f.B(-.323+i*.033,.487,.398,.013,.056,.006,('AE4B21',4))
    for a in (-1,1):
        for b in (-1,1):
            q=f.P(.214*a,.839,.166*b)
            cyl(s,q,.14,.014,STOVE)
            loop(s,q+.007*Z,.126,.006,IRON,n=28)
    # The stove flue rises against a tiled return, behind the pans.
    p=f.P(.158,.84,-.274);q=f.P(.158,2.959,-.274)
    pipe(s,p,q,.086,TAR)
    for k in (1.101,1.691,2.436):
        f.T(.158,k,-.274,.096,.031,ZINC);f.B(.158,k,-.387,.256,.039,.105,IRON)
    # Plate rack and splashback, chipped, grouted ceramic tile.
    g=F(s,m,0,7.339,0,z)
    for j in range(8):
        for i in range(18):
            g.B(3.932+i*.16,.841+.159*j,.012,.155,.154,.019,
               tone(WASH if j in (0,7) or (i+j)%11==0 else CROCK,.921+.074*sin(i*2.3+j*1.278)))
    for i in range(4):
        x=3.994+i*.358
        g.B(x,.467,.329,.348,.804,.595,SAGE)
        inset(g,x,.431,.642,.32,.594,IRONBLUE,.021,.012)
        inset(g,x,.784,.643,.323,.089,PUTTY,.011,.016)
        g.C(x,.771,.681,.018,.054,DULLGOLD)
    pad(m,(4.582,6.983,z+.885),1.527,.699,.069,WOOD2,.008)
    pad(m,(4.742,6.92,z+.939),.557,.328,.037,tone(HONEY,1.06),.005,.108)
    bowl(s,m,(4.201,6.842,z+.921),.146,.102,JADE)
    bowl(s,m,(5.115,6.952,z+.921),.122,.038,CROCK)
    for j in range(3):
        oval(s,(4.561+.108*j,6.883+.08*cos(j*2.94),z+.981),(.042,.032,.029),tone(('AF8950',33),.85+.135*j),.176*j)
    chicken(s,m,(5.096,6.946,z+.965),.631,1.133,23)
    for j in range(4):
        x=4.061+j*.255
        g.B(4.546,1.966,.184,1.306,.031,.28,CEDAR) if j==0 else None
        mug(s,m,(x,7.188,z+1.984),SMALT if j%2 else JADE,.0)
        pipe(s,(x,7.235,z+1.938),(x,7.235,z+1.704),.006,SILVER)
        tube(s,[(x,7.218,z+1.947),(x,7.218,z+1.914),(x,7.254,z+1.91),(x,7.256,z+1.934)],.005,BRASS)
        oval(s,(x,7.234,z+1.679),(.033,.012,.047),SILVER)
    # Pan centred over the hot plate, pouring lip and dark handle outside the heat.
    p=f.P(-.211,.855,.166)
    m.lathe(p,[(0.,.009,None),(.002,.139,TAR),(.061,.172,IRON),(.064,.171,ZINC),
                (.065,.164,IRON),(.024,.146,IRON),(.021,.002,('74401A',14))],32)
    u=p+(-.152,-.056,.05);v=p+(-.367,-.176,.076)
    bar(s,u,v,.025,TAR,.032)
    bar(s,(u+v)*.5,v,.042,WOOD,.044)
    chicken(s,m,p+(-.054,.026,.042),1.095,1.10,7)
    chicken(s,m,p+(.029,-.042,.043),-.19,1.04,19)
    rng=random.Random(643)
    for j in range(69):
        t=rng.random()*tau;r=.137*sqrt(rng.random())
        q=p+V((r*cos(t),r*sin(t),.023))
        ball(s,q,rng.uniform(.0017,.0041),tone(('D79A50',14),.846+rng.random()*.248))
    # Stoneware pot on the back plate, separate unglazed handles.
    p=f.P(.226,.854,-.035)
    m.lathe(p,[(0,.024,None),(.016,.091,IRONBLUE),(.138,.113,JADE),(.158,.118,JADE),
        (.167,.12,CROCK),(.181,.089,JADE),(.204,.039,JADE),(.21,.006,JADE)],26)
    for a in (-1.,1.):oval(s,p+(.119*a,0,.126),(.042,.029,.014),TAR)
    ball(s,p+(0,0,.223),.024,TAR)
    # Wear near active surfaces: rubbed brass pull, dull stains on ceramic at the flue collar.
    for j in range(40):
        u=6.119+.237*cos(j*3.021); v=1.684+.147*cos(j*1.418)
        g.Q(u,v,.026,.0037+.008*sin(j)**2,.018*(.595+.446*sin(j*3.)),('948675',14))
    for u in (4.091,4.241,4.496):
        m.ring((u,6.912,z+.9201),.028,.0019,tone(HONEY,.78),24)
    # Slim wall rail and one washed cloth, apart from the working flame.
    tube(s,[(3.712,5.108,z+1.318),(3.826,5.108,z+1.317),(3.826,5.657,z+1.317),(3.712,5.657,z+1.317)],.011,ZINC)

def interior_b(s,m):
    # Very faded domestic block-printed paper above a washable paint, not bare masonry.
    f=F(s,m,6.753,0.,-pi*.5,L)
    for j in range(18):
        y=-4.325+j*.228
        f.Q(y,1.965,.009,.003,1.664,('9B8A6A',36))
        for n in range(6):
            z=1.324+n*.266;v=y+.072
            for side in (-1.,1.):
                a=f.P(v,z,.009); b=f.P(v+.012*side,z+.047,.009)
                c=f.P(v+.052*side,z+.086,.009);d=f.P(v+.04*side,z+.026,.009)
                m.q(a,b,c,d,('B29C74',36))
                m.tri(a,f.P(v+.014*side,z-.018,.009),f.P(v+.038*side,z-.037,.009),('978965',36))
    # Local wear and a few household repairs. The solid walls still continue behind the fittings.
    for g,axis in [(F(s,m,1.568,0,pi*.5,L),1),(F(s,m,6.736,0,-pi*.5,L),-1)]:
        g.B(axis*3.08,2.631,.035,2.684,.057,.061,tone(SAGE,.821))
        g.B(axis*3.08,2.671,.035,2.684,.021,.039,tone(SAGE,1.109))
    for z in (L+2.618,L+2.682):
        B(s,4.154,.443,z,5.231,.011,.027,SAGE)
        B(s,4.154,4.361,z,5.231,.032,.034,SAGE)
    # Braided floor mat: offset loops in used earth colours near the hearth and table.
    for cen,rad,h in [((4.138,1.815,L+.003),(1.32,.973),.005)]:
        colors=[('664937',31),('795443',31),('76664F',31),('7A5E48',31),('60493F',31),('706146',31)]
        previous=[]
        for j in range(48):
            q=(j+.01)/47
            row=[V(cen)+V((rad[0]*q*cos(k*tau/80),rad[1]*q*sin(k*tau/80),h*(.951+.104*cos(k*.78+j)))) for k in range(81)]
            if previous:ribbon(m,previous,row,colors[(j//3+j//11)%len(colors)])
            previous=row
    # Soft battered ends match the rail life instead of ending in a flat cut.
    for k in (-1.,1.):
        x=k*.661;start=LOW if k==-1 else HIGH
        z=G+(k+1)*4.5*H
        for j in (-1.,1.):
            xx=x+j*.553
            ball(s,(xx,start-.012*k,z+1.011),.039,HONEY)
            ball(s,(xx,start-k*(9*rise+.01),z+H*9+1.012),.038,CEDAR)
    # One framed print behind the table: original silhouette of the adjacent river bank.
    r=F(s,m,6.711,1.622,-pi*.5,L+1.861)
    r.B(.0,0,.006,.824,.536,.043,DEEP)
    r.B(.0,.0,.033,.761,.475,.022,LINEN)
    r.B(.0,.0,.047,.67,.385,.007,('8F8772',36))
    r.Q(0,-.116,.051,.67,.15,('6F766B',36))
    r.Q(0,-.051,.052,.67,.018,('544B3A',36))
    for j in range(26):
        x=-.316+j*.0253;h=.038+.047*abs(cos(j*1.14))
        r.Q(x,-.048+h*.5,.053,.024,h,('675541',36))
        if j in (2,6,19):r.Q(x,.048,.055,.014,.172,('504C42',36))
    for x,v in [(-.096,-.123),(.174,-.147)]:
        m.tri(r.P(x-.07,v,.056),r.P(x+.077,v+.007,.056),r.P(x+.038,v-.02,.056),DEEP)
        m.tri(r.P(x,v+.008,.057),r.P(x-.046,v+.012,.057),r.P(x,v+.073,.057),LINEN)
def drape(p,u,b,amp=0.,waves=3.,phase=0.,n=15,h=15):
    v,w=np.meshgrid(np.linspace(0,1,n+1),np.linspace(0,1,h+1))
    return np.asarray(p)+v[:,:,None]*u+w[:,:,None]*b,v,w
def textile(m,P,c,edge,selvage=True):
    for j in range(1,len(P)):
        for i in range(1,P.shape[1]):
            mat=edge if (j==len(P)-2 or (selvage and i in (2,P.shape[1]-2))) else c
            m.q(P[j-1,i-1],P[j-1,i],P[j,i],P[j,i-1],mat)
def _cloth(t):
    m=Mesh()
    # Raised sash: the leading curtain billows; fixed rod and seams move together.
    for k,x in enumerate((3.21,5.46)):
        for side in (-1,1):
            p,u,v=drape((x+side*.757,.496,L+2.561),(-side*.412,0.,0.),(0.,0.,-1.707),n=15,h=12)
            phase=t*2.134+.871*k+u*3.52-v*1.15
            p[:,:,0]+=side*v*(.054*sin(t*1.372)*u*v+.128*np.sin(v*pi)*u)
            p[:,:,1]+=.037*np.sin(24.723*u+v*1.12)+v*v*(.022+.043*np.sin(phase)*(1.-.751*k))
            p[:,:,2]+=v*(.016*np.sin(18.074*u+.81)+.013*np.sin(phase*1.031))
            textile(m,p,LINEN,('7A6B58',31),False)
    p,u,v=drape((3.826,5.181,L+1.337),(0.,.397,0.),(0.,0.,-.492),n=11,h=12)
    p[:,:,0]+=.019*np.sin(18.52*u+v*.795)+.021*v*v*np.sin(2.877*t-v*1.42)
    p[:,:,2]+=v*.011*np.sin(13.421*u+v*.795)
    textile(m,p,('B5B19D',31),('6C4534',31))
    for j in range(4):
        x=-2.774+1.218*j
        p,u,v=drape((x,14.552,2.154),(.855,0.,0.),(0,0,-.771-j*.064),n=8,h=7)
        p[:,:,2]-=.29*np.sin(pi*(p[:,:,0]+3.514)/8.761)+.019*np.sin(13.131*u)*v
        p[:,:,1]+=v*(.068*np.sin(t*1.272-v*3.36+u+j)+.045*np.cos(14.11*u+.493))
        textile(m,p,LINEN if j%2 else BLUE,MAT)
    r=m.pack();r[:,:3]+=WORLD;return r
def billboards(t):
    # Wisps originate at the oil, not through the hood. Actual matched chimney pot.
    rows=[]
    for j in range(11):
        u=(j/11.+t*.412)%1.
        rows.append((X+5.775+.066*sin(u*4.21+t*.66),Y+6.719+.058*cos(u*4.49+t),L+.921+.619*u,
              .034+.136*u,.882,.756,.598,.106*(1.-u),1.))
    for j in range(14):
        v=(j/14.+t*.193)%1.
        rows.append((X+5.972-.787*v-.714*v*v+.051*sin(t+v*4.91),Y+6.998+.052*cos(v*5.12+t),
                 16.259+v*3.388,.116+.521*v,.383,.394,.398,.136*(1-v),1.))
    return np.asarray(rows,'f4')
def lights():
    return [(X+x,Y+y,z,r,g,b,d) for x,y,z,r,g,b,d in [
        (-1.202,-.256,2.628,.796,.588,.317,3.447),(-.169,1.286,L-.749,.637,.448,.255,3.712),
        (.133,4.89,U-.964,.636,.446,.237,4.361),(4.038,1.994,U-.924,.791,.548,.347,4.211),
        (5.12,5.809,U-.882,.778,.565,.39,3.662),(2.726,4.936,U-.727,.579,.487,.348,2.541),
        (5.743,6.483,L+.508,.469,.195,.06,1.047)]]
@lru_cache(1)
def structure():
    s=Shapes();m=Mesh()
    elevations(s,m);landing(s,m);room(s,m);furniture(s,m);sharedtable(s,m);range_room(s,m);interior_b(s,m)
    a=s.freeze();t=smooth(m.pack())
    for b in a:b[:,:3]+=WORLD
    t[:,:3]+=WORLD
    return a,t

# Public optional cue. Default unkeyed open so legacy walk and separate editor
# frames cannot be obstructed. Cue begins when feet stop on the landing.
_arrival=None
def set_arrival(t0=None):
    global _arrival
    _arrival=None if t0 is None else float(t0)
def opening(t):
    if _arrival is None:return 1.
    u=min(1.,max(0.,(float(t)-_arrival-.196)/1.138))
    return u*u*(3-2.*u)
def _leaf(t):
    s=Shapes();m=Mesh()
    a=(1.-opening(t))*(pi*.5+.093)-.093
    door(s,m,1.461,.683,L,.935,2.111,a,IRONBLUE,True)
    # The latch on the meeting stile moves with the key turn, followed by the leaf.
    if _arrival is None:u=1.
    else:u=max(0.,min(1.,(t-_arrival)/.18))
    f=F(s,m,1.461,.683,a,L)
    f.B(.948-.029*u,.967,.002,.034,.028,.024,PATINA)
    for sg in (-1.,1.):
        q=f.P(.864,.974,.052*sg)
        end=f.P(.864+.021*cos(1.47*u),.974+.021*sin(1.47*u),.064*sg)
        pipe(s,q,end,.004,BRASS)
    p=s.freeze();raw=m.pack()
    for b in p:b[:,:3]+=WORLD
    raw[:,:3]+=WORLD
    return p,raw
@lru_cache(4)
def _at(t,t0):return _leaf(t)
def moving(s,t):
    for p,q in zip(s.parts,_at(t,_arrival)[0]):p.extend(q)
def move_mesh(t):
    return np.concatenate([_cloth(t),_at(t,_arrival)[1]])
def make():
    # Open state clearance report. The active scene loads only the immutable
    # shell, then the exact same leaf as animated geometry; never double doors.
    p,raw=structure();leaf,r=_at(0.,_arrival)
    return [np.concatenate((a,b)) for a,b in zip(p,leaf)],np.concatenate((raw,r))

def fixed(s):
    for p,q in zip(s.parts,structure()[0]):p.extend(q)
def mesh():return structure()[1]
def walks():
    street=[(0,-10.27,0.),(0,-5.708,0.),(0,-5.621,.134),(0,-3.789,.134),(0,-3.658,.132),
            (0,-2.779,.132),(0,-1.266,.132),(0,-.994,.288),(0,-.651,.442),(0,-.156,G),
            (0,.526,G),(0,1.558,G),(-.628,1.963,G)]
    stairs=street+[(-.641,LOW+(i+.5)*rise,G+H*(i+1)) for i in range(9)]+[
        (-.643,5.153,G+9*H),(.634,5.153,G+9*H)]+[(.645,HIGH-(i+.5)*rise,G+H*(i+10)) for i in range(9)]+[
        (.646,1.816,L),(.646,1.162,L),(1.383,1.162,L+.01),(1.979,1.189,L)]
    hall=stairs+[(2.75,1.662,L),(2.75,2.821,L)]
    paper=hall+[(2.496,2.73,L)]
    table=hall+[(3.969,2.848,L),(4.30,2.701,L)]
    pan=hall+[(4.266,3.315,L),(4.613,4.401,L),(4.754,4.911,L+.016),
            (5.271,5.635,L+.016),(5.666,5.89,L+.016)]
    return {name:[(X+x,Y+y,z) for x,y,z in path] for name,path in [
        ('shared-stair',stairs),('shared-papers',paper),('shared-table',table),('shared-kitchen',pan)]}
def viewpoints():
    return [('Street',(-3.607,-10.27,0.),(.0,.251,3.17),.886),
        ('Common threshold',(.591,-3.621,.132),(-.013,.269,1.768),.886),
        ('At the pins',(-.074,.471,G),(-.513,4.616,G+2.706),.886),
        ('Turn',(-.642,5.154,G+9*H),(.617,3.513,L+1.291),.843),
        ('Front door',(.301,1.215,L),(2.157,1.303,L+1.369),.861),
        ('Returning',(1.899,1.212,L),(4.339,3.571,L+1.193),.836),
        ('Papers',(2.456,2.616,L),(1.727,2.748,L+1.108),.893),
        ('Room',(2.751,3.199,L),(4.257,1.623,L+1.326),.886),
        ('For two',(4.328,2.721,L),(4.084,1.84,L+.818),1.026),
        ('Through the pass',(3.447,2.832,L),(5.526,5.731,L+1.129),.916),
        ('Kitchen',(4.607,4.839,L+.016),(5.377,6.697,L+1.087),.879),
        ('Pan',(5.517,5.838,L+.016),(5.756,6.746,L+.943),1.147),
        ('Return',(5.238,6.134,L+.016),(3.298,2.526,L+1.124),.874),
        ('At the lower sash',(3.142,1.341,L),(3.252,-3.251,L+.741),.842)]
if __name__=='__main__':
    p,t=make();print('Shared',sum(map(len,p)),len(t)//3,'textile',len(move_mesh(3.))//3)
    assert all(np.isfinite(a).all() for a in list(p)+[t])
