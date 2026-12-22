"""Synchronous 24p comparison, with the unbroken revised mix. The film has no labels."""
from PIL import Image,ImageDraw,ImageFont
import subprocess
from timeline import *
from assemble import master,delivery,encode,avc_meta,tags

notes={
    'FD':('晨雾与站台','蒸汽从右下方升起，','雾散时，列车已经进站。'),
    'DG':('两只转轮','沿着车轮的转动，','视线移向印刷机的飞轮。'),
    'GB':('明斯克街 15 号','报纸上的「15」，','对准了雨中的门牌。'),
    'BC':('黄铜与珐琅','门牌的铜边接上表盘，','雨声隔在窗外。'),
    'CH':('从餐桌到花园','茶汽遮住杯沿，','铜狮在雾里渐渐清晰。'),
    'HI':('两处水声','皇后区的喷泉，','接上东区檐下的滴水。'),
    'IJ':('街巷的倒影','手推车的倒影','在压力表的玻璃上消退。'),
    'JK':('蒸汽与阵雨','工厂的蒸汽散开，','街上响起马蹄声。'),
    'KL':('穿过街口','行人从镜头前走过，','再抬眼，已在教堂里。'),
    'LM':('花窗与晚霞','红色花窗融入晚霞，','脚步声还在教堂里回响。'),
    'MA':('塔索克河入夜','桅杆掠过镜头，','船灯和红月从后方露出。'),
    'AN':('沿河的灯火','船上的暖光化成光斑，','再聚成酒吧外的一盏灯。'),
    'NE':('从酒吧到钟楼','招牌的金字接上钟铭，','雨声让位给高处的风。'),
    'EO':('表镜里的红月','钟声还没停，','天上的月亮已落入怀表。')
}

def panel(k):
    idx=list(joins).index(k)+1
    s=start[k[1]]
    title,line1,line2=notes[k]
    page=Image.new('RGB',(640,1080),'#101014')
    d=ImageDraw.Draw(page)
    def label(x,y,text,size,color,weight=475,font='NotoSerifSC'):
        face=ImageFont.truetype(str(home/f'assets/fonts/{font}.ttf'),size)
        face.set_variation_by_axes([weight])
        d.text((x,y),text,font=face,fill=color,anchor='lm')
        assert d.textlength(text,font=face)+x<616,text
    brass='#d4af81'
    ivory='#f3e4ce'
    muted='#b2a797'
    for y,name in [(82,'原剪辑'),(623,'新剪辑')]:
        d.line((40,y,73,y),fill=brass,width=2)
        label(94,y,name,32,ivory,555)
    label(54,278,'贝 克 兰 德    /    转 场 对 照',26,muted)
    label(51,368,title,58,ivory,537)
    label(54,466,f'{idx:02}    /    14',30,brass,495,'Cinzel')
    d.line((224,468,367,468),fill='#715d4b',width=1)
    label(409,466,f'{int(s//60):02}:{s%60:04.1f}',32,brass,490,'Cinzel')
    label(54,778,line1,38,ivory)
    label(54,846,line2,38,ivory)
    label(54,990,'两幅画面同步播放，声音取自新版',25,muted)
    return page

if __name__=='__main__':
    manifest=home/'post/reference.ffconcat'
    manifest.write_text('ffconcat version 1.0\n'+''.join(f"file '{k}.mov'\nduration {n/fps:.6f}\n" for k,n in frames.items()),encoding='ascii')
    folder=home/'checks/joins'
    panels=folder/'panels.mp4'
    writer=subprocess.Popen(['ffmpeg','-v','error','-y','-nostdin','-f','rawvideo','-s','640x1080','-framerate','24',
        '-pix_fmt','rgb24','-i','pipe:0','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
        '-c:v','libx264','-threads','3','-preset','veryfast','-crf','0',*tags,str(panels)],stdin=subprocess.PIPE)
    with (home/'edit/joins.csv').open('w',encoding='utf-8-sig',newline='') as f:
        rows=csv.writer(f)
        rows.writerow(['转场','原切点','合成入点','合成出点（不含）','帧数','主题','画面与声音'])
        for i,(k,(a,b)) in enumerate(joins.items()):
            cut=starts[k[1]]
            title,t1,t2=notes[k]
            rows.writerow([k,tc(cut),tc(cut+a),tc(cut+b),b-a,title,t1+t2])
            page=panel(k)
            first=0 if i==0 else (starts[k[0]]+cut)//2
            end=total if i+1==len(joins) else cut+frames[k[1]]//2
            raw=page.tobytes()
            for frame in range(first,end):
                if i and frame<first+10:
                    writer.stdin.write(Image.blend(prev,page,(frame-first+1)/11).tobytes())
                else:writer.stdin.write(raw)
            prev=page
    writer.stdin.close()
    assert writer.wait()==0
    picture='scale=1248:520:flags=lanczos+accurate_rnd,format=yuv420p,pad=1280:540:16:10:color=0x101014'
    sync='settb=1/24,setpts=N'
    graph=(f'[0:v:0]{picture},{sync}[top];[1:v:0]{picture},{sync}[bottom];[2:v:0]{sync}[panel];'
           '[top][bottom]vstack[left];[left][panel]hstack,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709[v]')
    encode(delivery/'贝克兰德_14处转场对照.mp4',[
        '-filter_complex_threads','3','-f','concat','-safe','1','-threads','3','-i',str(manifest),
        '-threads','3','-i',str(master),'-i',str(panels),'-filter_complex',graph,'-map','[v]','-map','1:a:0',
        '-map_metadata','-1','-write_tmcd','0','-c:v','libx264','-crf','15','-preset','medium','-threads','6',
        '-bsf:v',avc_meta,'-c:a','aac','-b:a','320k'],total)
