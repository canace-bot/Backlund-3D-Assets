from mix import *
from PIL import Image,ImageDraw,ImageFont
import sys
windows=[(0,53,'01    高空、江面到霍尔宅',[(.69,'E–B–C'),(14.875,'汽笛'),(21.,'车头掠过'),(25.60,'两次笛鸣'),(27.63,'第二次'),(35.08,'湿石马车'),(41.25,'壁炉'),(45.9,'门铃'),(47.2,'石转木'),(51.,'餐桌反切')]),
(53,99,'02    教堂、明斯克与合租房',[(53.,'长堂'),(61.55,'檐滴'),(64.2,'楼梯'),(68.1,'杯盏'),(70.18,'门闩'),(71.514,'门止'),(72.60,'炉火'),(75.9,'纸页预叠'),(83.2,'锁舌'),(87.2,'积水'),(92.7,'搓板'),(96.9,'晾绳')]),
(99,151,'03    阀门、鸟群、桥下与入棚',[(104.33,'阀门'),(111.29,'煤袋'),(115.65,'煤气渐熄'),(116.5,'近远翼群'),(122.2,'拱下'),(125.,'出拱'),(128.22,'绳结受力'),(133.338,'平移'),(134.5,'换班'),(138.50,'回原箱'),(139.45,'刹速'),(142.65,'木坡'),(146.1,'越坎'),(147.17,'棚内'),(150.96,'停稳')]),
(151,194,'04    马车、钟楼与月下城景',[(152.,'湿路车轮'),(160.,'屋顶'),(169.,'配乐全退'),(172.25,'单次撞钟'),(177.4,'反射回转'),(183.,'主题回归'),(192.79,'尾声淡出')])]
def cuechart(folder):
    p=P/folder; scale=2;W=2350;H=1810
    bg='#101219';light='#dce1ed';muted='#9aa7ba';edge='#383e4c';amber='#eda759'
    color=['#78d9ca','#ffb865','#84a9ee','#dc88a4']
    im=Image.new('RGB',(W*scale,H*scale),bg);draw=ImageDraw.Draw(im)
    fonts={}
    base=Path(os.environ['WINDIR'])/'Fonts'
    def label(x,y,t,c=light,n=18,anchor='lm',bold=False):
        key=(n,bold)
        if key not in fonts:fonts[key]=ImageFont.truetype(str(base/('msyhbd.ttc' if bold else 'msyh.ttc')),n*scale)
        draw.text((int(x*scale),int(y*scale)),t,c,font=fonts[key],anchor=anchor)
    def line(x,y,q,r,fill=edge,width=1):
        draw.line(tuple(int(a*scale) for a in [x,y,q,r]),fill,width=max(1,int(scale*width)))
    def rec(x,y,q,r,fill):
        draw.rectangle(tuple(int(a*scale) for a in [x,y,q,r]),fill)
    levels0=json.loads((p/'levels.json').read_text())['master']
    label(49,67,'雾都余烬    /    声音对位表',light,39,bold=True)
    label(51,126,'贝克兰德    ·    194 秒剪辑候选    /    24 fps    /    48 kHz    /    PCM 24 bit    /    仅作声音审查，非锁版',muted,21)
    label(W-51,66,str(levels0['input_i'])+' LUFS      '+str(levels0['input_tp'])+' dBTP      '+str(levels0['input_lra'])+' LU',light,26,'rm',True)
    label(W-51,124,'横轴为绝对秒数，标线对应声音起点；各轨按同一刻度显示峰值，非单独归一化。',muted,18,'rm')
    line(47,165,W-51,165)
    X=185;right=W-58
    for i,(a,b,name,cues) in enumerate(windows):
        y=199+i*394
        label(52,y,name,light,23,bold=True)
        label(W-51,y,'%03d–%03d s      /      f %04d–%04d'%(a,b,24*a,24*b-1),muted,19,'rm')
        for q in range(a,b+1):
            x=X+(right-X)*(q-a)/(b-a)
            line(x,y+138,x,y+340,edge if q%5==0 else '#252932')
            if q%5==0:label(x,y+352,str(q),muted,16,'mm')
        rows=[X-5]*3
        for q,s in cues:
            x=X+(right-X)*(q-a)/(b-a);s=('%0.3f'%q).rstrip('0').rstrip('.')+'   '+s
            tw=22*len(s.split()[-1])+10*len(s.split()[0])+42
            left=min(right-tw+19,x+3)
            k=next((n for n,v in enumerate(rows) if v<left),np.argmin(rows))
            rows[k]=left+tw
            label(left,y+43+k*31,s,amber,16)
            line(x,y+58+k*31,x,y+132,'#7b5943',.6)
            line(x-2,y+130,x+2,y+130,amber,3)
        for j,(name,tag) in enumerate(zip(['环境','拟音','音乐','特殊音效'],TAGS)):
            q=y+162+50*j
            label(55,q,name,color[j],19,bold=True)
            line(X,q,right,q,edge)
        line(49,y+372,W-51,y+372)
    for j,tag in enumerate(TAGS):
        x=read(p/(tag+'.wav'))
        for i,(a,b,_,cues) in enumerate(windows):
            y=199+i*394
            z=np.max(np.abs(x[round(a*S):round(b*S)]),axis=1)
            r=np.linspace(0,len(z),int(right-X)+1).astype('i')
            pk=np.maximum.reduceat(z,r[:-1])
            h=np.clip((20*np.log10(pk+1e-9)+56)/56,.0,1.)**1.62*22.
            cy=y+162+50*j
            for dx,v in enumerate(h):
                if v>.31:line(dx+X,cy-v,dx+X,cy+v,color[j],1.03)
            for q,s in cues:
                x0=X+(right-X)*(q-a)/(b-a)
                line(x0,y+140,x0,y+333,'#af8159',.61)
    label(54,1781,'四轨同起点相加；精确帧与采样见 cue-sheet.csv。',muted,17)
    label(W-51,1781,'CANDIDATE    /    '+folder.upper(),muted,17,'rm')
    im.resize((W,H),Image.Resampling.LANCZOS).save(p/'cue-map.png')
if __name__=='__main__':cuechart(sys.argv[1])
