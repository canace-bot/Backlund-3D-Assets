"""Public itinerary from the filmed world, not a standalone game or a canonical map."""
from coal import *
from fieldcheck import MODULES,trace
from collections import Counter
import importlib.util,hashlib,csv, platform
import numpy, PIL, moderngl
from city import H,L,R,ORIGINAL,tissue
ROOT=TEAM/'layout'
def itinerary(a):
    assert not a['conflicts'] and not a['unsustained'], 'Re-check the flagged body/foot samples before certifying a walk.'
    p={n:np.array(v['feet_xyz']) for n,v in a['routes'].items()}
    chunks=[];records=[];xyz=[]
    def add(name,r):
        q=trace(r)
        if len(xyz):
            assert np.linalg.norm(xyz[-1]-q[0])<.00002,(name,xyz[-1],q[0])
            q=q[1:]
        xyz.extend(q)
        records.append([name,len(xyz)-1])
    add('煤气灯下的站台',p['Station public stair'][::-1])
    add('南岸出站口',p['Station to south crossing'][:5])
    add('铁路高架桥下',p['Southern cross street'])
    add('西岸引桥',p['Bridge 3'])
    add('沿街转向皇后区',p['West bank to chambers'])
    front=p['Civic walk'][2:]
    add('私人车道',front);add('正门台阶',p['Queen family']);add('折回街面',p['Queen family'][::-1])
    add('杂役通道',front[::-1][:2]);add('门铃与收货处',p['Queen trades']);add('退回辅门',p['Queen trades'][::-1])
    add('西侧转角',p['Civic walk'][3::-1])
    add('明斯克街的出租屋',p['Minsk foyer to desk']);add('沿原门退出',p['Minsk foyer to desk'][::-1])
    add('穿过两类街区',p['North middle seam'][::-1])
    add('红砖拱洞前',p['North crossing to households'][-2:])
    add('共用院落到后屋',p['Household street to hearth']);add('从后屋折回',p['Household street to hearth'][::-1])
    add('北岸桥头',p['North crossing to households'][::-1]);add('公共渡口街面',p['North ferry street'])
    add('渡船踏板',p['Ferry Launch to East road'][::-1]);add('踏阶上岸',p['Ferry Launch to East road'])
    add('回到桥面',p['North ferry street'][::-1]);add('河面中跨',p['Bridge 4'][::-1])
    add('前往货栈',p['Station to south crossing'][:2:-1])
    add('行李线与货栈',p['Station to freight gate']);add('装卸班组下工处',p['Wharf tally line'])
    xyz=np.asarray(xyz);s=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(xyz,axis=0),axis=-1))]
    gaps=np.diff(s);assert gaps.max()<.14001
    with (ROOT/'walk.csv').open('w',newline='',encoding='utf-8-sig') as f:
        out=csv.writer(f);out.writerow(['metres','east_m','north_m','foot_z_m','eye_z_m','leg_end'])
        tags={i:tag for tag,i in records}
        for i,(l,pt) in enumerate(zip(s,xyz)):
            out.writerow([round(l,4),*np.round(pt,5),round(pt[2]+1.65,5),tags.get(i,'')])
    return {'length_m':round(float(s[-1]),2),'poses':len(xyz),'max_3d_step_m':round(float(gaps.max()),6),'legs':[[label,round(float(s[j]),2)] for label,j in records],
        'notes':'An out-and-back eye survey; total includes repeated stretches. Not a playback duration. Exterior roads and selected interior visits; public entry, side gates and the boat landing turn back at closed thresholds.'},xyz
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def inventory(a,trip):
    base=[Path(importlib.util.find_spec(f).origin) for f in MODULES if importlib.util.find_spec(f)]
    paths=base+sorted((TEAM/'layout').glob('*.py'))+sorted((HERE/'src').glob('*.glsl'))+[HERE/(n+'.py') for n in ['world','walkbook','fieldcheck','coal','studio','camera','visits','seam','seamb','social']]
    src={str(p.relative_to(TEAM)).replace(chr(92),'/'):sha(p) for p in sorted(set(paths)) if p.exists()}
    ms=a['modules'];assert all(k in ms for k in MODULES), 'Some world modules missing'
    return dict(title='贝克兰德｜连续世界 · 美术设定模型',status='original noncommercial scene study; design coordinates, not a reproduction of a canonical map or filming footage',metres='east +X; north +Y; up +Z; street = 0.000; river = -4.600; eye = local surface +1.650',base_parcels=len(H),parcel_bands=dict(Counter(q[-1] for q in H)),facade_families=dict(Counter(tissue(q) for q in ORIGINAL)),avenue_axes_520m_extent=sum(1 for d,y,x,X,w in R if X-x>=520),survey_lamps=len(L),bridges_x=BRIDGES,rail='3 active consists: lead 22 passenger coaches, companions 4 each. Engine and tender excluded from coach count.',traffic='80 moving horse vehicles; parked specimens excluded. 1 steam packet and 1 ferry landing.',counts_scope='Ordinary buildings = one placed mass for each surveyed parcel. Excludes custom hero structures, rear sheds, occupants and distant uncounted silhouettes. Axial extents do not promise uninterrupted paving.',mesh_totals={'instances':sum(x['instances'] for x in ms.values()),'raw_triangles':sum(x['triangles'] for x in ms.values())},modules=ms,inspection={'checks':a['probe'],'supports':a['ground_test'],'paths':a['route_count'],'samples':a['sample_count'],'sum_of_distinct_path_lengths_m':a['component_length_m'],'obstacles':a['conflicts'],'no_support':a['unsustained']},walk=trip,versions={'Python':platform.python_version(),'numpy':numpy.__version__,'Pillow':PIL.__version__,'moderngl':moderngl.__version__},sources=src)
def font(n,bold=False):
    for f in (('msyhbd.ttc' if bold else 'msyh.ttc'),'msyh.ttc','simhei.ttf'):
        p=Path(r'C:\Windows\Fonts')/f
        if p.is_file():return ImageFont.truetype(str(p),n)
    return ImageFont.load_default(size=n)
def atlas(a,line,g):
    # A survey diagram generated from the actual ground coordinates. The parcel layer is full-sized;
    # high-detail role buildings are drawn as simplified footprints, not replaced in the 3D scene.
    W,Ht=2048,1440
    base=Image.new('RGB',(W,Ht),'#11191e');D=ImageDraw.Draw(base)
    gold='#edc47c';white='#f3edde';dim='#aebabb';sea='#254658';mut='#5b666b'
    def text(x,y,s,f=22,c=white,b=False,align='lm'):
        D.text((x,y),s,fill=c,font=font(f,b),anchor=align)
    text(57,58,'贝克兰德   /   沿街走过两座桥',41,white,True)
    text(W-56,54,'B A C K L U N D      ·      F I E L D    N O T E S      /      0 1',19,gold,False,'rm')
    D.line([56,105,W-56,105],fill='#5e635f')
    text(58,138,'原著启发的城市概念模型     ·     总平面按项目坐标绘制，地标轮廓简化。方位、距离和六座桥均为本片的空间设计。',21,dim)
    xx=75;yy=178;ww=1898;hh=1038
    pic=Image.new('RGB',(ww*2,hh*2),'#1f2528');d=ImageDraw.Draw(pic)
    scale=.603
    def point(x,y):return ((x+1570)*scale*2,(825-y)*scale*2)
    def poly(pts,col):d.polygon([point(x,y) for x,y in pts],fill=col)
    def plane(x,y,X,Y,c):d.rectangle([point(x,Y),point(X,y)],fill=c)
    # Water and rail.
    seq=list(range(-1580,1581,4));poly([(x,river(x)+52) for x in seq]+[(x,river(x)-52) for x in seq[::-1]],sea)
    for side in [-1,1]:d.line([point(x,river(x)+52*side) for x in seq],fill='#7f9da1',width=2)
    for (x,y,w,h,z,sg,f,t,k,band),orig in zip(H,ORIGINAL):
        col={'west':'#918577','east':'#676465','port':'#795d52'}[band]
        col={'garden':'#9b9873','rental':'#8c8680','sharing':'#925e53'}.get(tissue(orig),col)
        color=tuple(min(255,round(u*255*(.78+.23*(k%9)/8))) for u in rgb(col[1:]))
        plane(x-w*.5,y-h*.5,x+w*.5,y+h*.5,color)
    for x in BRIDGES:
        plane(x-6.98,river(x)-82,x+6.98,river(x)+82,'#b9aa8c')
        plane(x-4.1,river(x)-82,x+4.1,river(x)+82,'#746e63')
    for y in (-2.1,2.1):d.line([point(k,rail(k)+y) for k in [-1580,1580]],fill='#959795',width=2)
    for u in range(-1570,1570,8):d.line([point(u-1,rail(u)-4.9),point(u+1,rail(u)+4.9)],fill='#959795',width=2)
    for x,y,X,Y in [(-663,321,-576,402),(-409,404,-352,458),(-399,270,-363,290),(-302,269,-158,375),(-300,378,-255,388),(-429,342,-359,369),
                    (-451,328,-430,357),(-229,414,-159,426),(-229,458,-159,470),(117,271,186,280),(117,280,140,322),(163,280,186,322),(140,309,163,322),
                    (139,62,176,76),(152,35,159,64),(152,-63,159,-40),(778,-210,835,-206),(898,-464,970,-424)]:
        plane(x,y,X,Y,'#b89b73')
    poly([(90.,-242.),(377.,-294.),(379.,-282.),(92.,-230.)],'#b89b73')
    for x in [735,805,878]:
        a0=river(x)-51;plane(x-4,a0-9,x+4,a0+9,'#b89b73')
    # Public path (draw a single traced line with no synthetic shortcuts).
    path=[point(*v[:2]) for v in line]
    d.line(path,fill='#252120',width=14,joint='curve')
    d.line(path,fill='#ffcf7e',width=6,joint='curve')
    base.paste(pic.resize((ww,hh),Image.Resampling.LANCZOS),(xx,yy));D.rectangle([xx,yy,xx+ww,yy+hh],outline='#515754')
    def place(x,y):
        a1,b1=point(x,y);return xx+a1*.5,yy+b1*.5
    def mark(number,x,y,tx,ty,label):
        px,py=place(x,y);v=1 if tx>=px else -1
        D.line([(px,py),(px+(tx-px)*.35,ty),(tx,ty)],fill=gold,width=2)
        D.ellipse((px-6,py-6,px+6,py+6),gold,outline='#25221e',width=2)
        mark=f'{number:02d}    {label}';w=int(D.textlength(mark,font=font(22,True)))+33
        a=min(tx,tx+w*v);b=max(tx,tx+w*v)
        D.rectangle((a,ty-21,b,ty+21),fill='#11191e',outline='#a68d64')
        text(a+16,ty,mark,22,white,True)
    for v in [(1,216,-263,975,973,'站台与候车处'),(2,-245,30,577,690,'西侧过河'),(3,-401,340,533,374,'正门与杂役侧门'),
               (4,-193,416,830,268,'明斯克街 15 号'),(5,110,392,1278,321,'煤行街角'),(6,152,297,1441,476,'东区共用院'),
               (7,156,37,1476,581,'公共渡口'),(8,110,-17,1192,746,'拱桥返程'),(9,814,-210,1704,922,'货站与茶摊')]:mark(*v)
    for x in [-972,-565,507,939]:
        u,v=place(x,river(x));D.ellipse([u-5,v-5,u+5,v+5],fill=white)
    D.rectangle((99,1129,383,1196),fill='#12181a')
    D.line([120,1173,120+300*scale,1173],width=3,fill=white)
    for j in range(4):D.line([120+j*100*scale,1165,120+j*100*scale,1181],fill=white,width=2)
    text(120,1148,'0',16);text(299,1148,'300 m',16,white,False,'mm')
    text(353,1150,'北',18);D.polygon([(362,1164),(355,1183),(362,1178),(369,1183)],fill=white)
    D.rectangle([xx,yy,xx+ww,yy+hh],outline='#636a67')
    text(72,1268,'从站台下楼，穿过西岸宅院和出租屋，经过东区洗衣院，到渡口折返，再过拱桥到货站。',28,white,True)
    info=g['walk']
    text(72,1320,'金线含进门和原路返回的路程，共 %.2f 公里。站立眼高 1.65 米；相邻采样点不超过 14 厘米。'%(info['length_m']/1000),22,dim)
    text(72,1362,'仅校验所选步行线、固定物体与落脚面；未模拟行人避让或马车会车。图中展示的是模型中心区。',21,dim)
    text(1972,1261,'步行样点    {:,}'.format(info['poses']),26,gold,True,'rm')
    text(1972,1322,'按实际模型投影',19,dim,False,'rm')
    base.save(ROOT/'streets.jpg',quality=95,subsampling=0)
    base.resize((1100,773),Image.Resampling.LANCZOS).save(HERE/'test'/'streets-mini.jpg',quality=92)
def write():
    a=json.loads((ROOT/'clearance.json').read_text(encoding='utf8'))
    trip,line=itinerary(a)
    g=inventory(a,trip)
    atlas(a,line,g)
    (ROOT/'inventory.json').write_text(json.dumps(g,indent=2,ensure_ascii=False),encoding='utf8')
    print('Trip metres',trip['length_m'],'poses',trip['poses'])
    return g
if __name__=='__main__':write()

