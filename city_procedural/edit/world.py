"""One authorised local entry point. No network, files outside this project are not modified.
    py -B edit/world.py check           validates geometry and rebuilds the walking ledger + map
    py -B edit/world.py board           renders twelve views from one model
    py -B edit/world.py all             both phases; no movie or encoded audio
    py -B edit/world.py visit 863.5     views a selected distance along the surveyed route
"""
from visits import *
from walkbook import ROOT,font,sha,write,inventory,itinerary
import fieldcheck,csv
def passes():
    from social import matched
    from seam import choices
    from seamb import more
    extras=more()
    three=[q for k,q in matched()[:3]]
    above=[Visit((-394,147,141),(-324,351,39),27.38,1.0),choices()[5][1],Visit((120,246,49),(151,294,7),49.35,1.0)]
    crosses=[walk(208.319,-204.332,0.,(206.905,-217.472,2.517),t=9.19,fl=.899,id=3),walk(-270.14,397.,.0,(-278.12,386.2,4.89)),extras[0][1]]
    river=[extras[10][1],extras[7][1],extras[9][1]]
    return [*three,*above,*crosses,*river]
def saveboard():
    cams=passes()
    labels=['皇后区｜宅邸正门与私人车道','明斯克街｜铁栏杆和临街书房','东区｜通往共用院落的砖拱洞',
            '高台宫苑、钟楼与私人花园','出租屋后侧的煤棚和窄巷','连成一圈的外廊与后屋',
            '出站口｜马车候客，搬运工接货','两类街区之间｜邮务柜台与抄写铺','街口｜煤行、货车和旧住宅',
            '南岸高架站台｜明窗与煤气灯','两岸之间｜渡船、台阶和拱桥','货站｜轨道旁的茶摊和吊臂']
    stages=Stage(736,414,modules=fieldcheck.MODULES)
    known={m.__name__ for m in stages.modules};assert known==set(fieldcheck.MODULES)
    samples=[];info=[]
    for j,cam in enumerate(cams):
        t=cam.t;im=stages.view(cam)
        im.save(HERE/'test'/f'world-{j:02d}.jpg',quality=96,subsampling=0)
        samples.append(im);info.append(dict(label=labels[j],shot_style=int(cam.id),pose_time_s=t,eye=cam.eye.tolist(),aim=cam.focus.tolist(),fl=cam.fl))
    for v in cams[1:3]:
        assert np.allclose(v.focus-v.eye,cams[0].focus-cams[0].eye)
        assert v.fl==cams[0].fl
    (ROOT/'viewpoints.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf8')
    w,h=624,351;b=47;g=13;hh=52
    W=2*b+w*3+2*g;H=168+4*(h+hh+10)+68
    board=Image.new('RGB',(W,H),'#11191e');d=ImageDraw.Draw(board)
    def t(x,y,s,f=25,bold=False,c='#efebdf',a='lm'):d.text((x,y),s,font=font(f,bold),fill=c,anchor=a)
    t(b,58,'贝克兰德   /   从一扇门到另一扇门',43,True)
    t(W-b,54,'B A C K L U N D     ·     F I E L D   N O T E S     /     0 2',19,False,'#edc47c','rm')
    d.line([b,100,W-b,100],fill='#515958')
    t(b,129,'第一排用相同视角、相同距离和 1.65 米眼高比较入口。第二排俯看街坊，第三、四排沿街寻找人和货物的去处。',23,False,'#b0bdbd')
    for j,im in enumerate(samples):
        x=b+j%3*(w+g);y=168+j//3*(h+hh+10)
        board.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        t(x+2,y+h+24,f'{j+1:02d}',19,True,'#edc47c');t(x+49,y+h+24,labels[j],22)
    d.line([b,H-60,W-b,H-60],fill='#515958')
    t(b,H-32,'依据原著城市设定创作的非商业概念模型。十二个视点来自同一座三维城市，建筑立面、室内陈设与相对位置为美术设计。',20,False,'#aebdbc')
    board.save(ROOT/'neighborhoods.jpg',quality=95,subsampling=0)
    board.resize((1080,round(H*1080/W)),Image.Resampling.LANCZOS).save(HERE/'test'/'world-mini.jpg',quality=92)
    print('Views',len(cams),'ready',ROOT/'neighborhoods.jpg')
def inspect_walk(s):
    a=np.genfromtxt(ROOT/'walk.csv',delimiter=',',skip_header=1,encoding='utf-8-sig',usecols=range(5))
    i=int(np.argmin(np.abs(a[:,0]-s)))
    target=a[i+min(45,len(a)-i-1),1:4].copy()
    if len(a)-i<7:target=a[max(0,i-20),1:4].copy()
    if np.linalg.norm(target[:2]-a[i,1:3])<.17:target=a[max(0,i-14),1:4].copy()
    target[2]+=1.54
    st=Stage(1280,720)
    cam=walk(*a[i,1:4],target,t=27.3,fl=.886,id=4)
    im=st.view(cam);out=HERE/'test'/f'walk-{a[i,0]:09.2f}.jpg'
    im.save(out,quality=96)
    print(out,'metres',a[i,0])
def rebuild():
    # The route test imports the same scene modules as the viewer. No geometry comes from a movie.
    a=fieldcheck.run()
    if a['conflicts'] or a['unsustained']:raise RuntimeError('Flagged clearance or footing samples: see layout/clearance.json')
    write()
if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else 'check'
    if mode not in ('check','all','board','visit'):raise SystemExit(__doc__)
    if mode in ('check','all'):rebuild()
    if mode in ('board','all'):saveboard()
    if mode=='visit':inspect_walk(float(sys.argv[2]))

