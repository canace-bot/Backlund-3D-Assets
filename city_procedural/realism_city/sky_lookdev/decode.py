from pathlib import Path
import numpy as np,json,hashlib,sys
from PIL import Image,ImageDraw
import imageio_ffmpeg
F=Path(__file__).resolve().parent;R=F.parent/'review';A=R/'cut'/'axis01';P=R/'proofs'
need=[178,179.29166667,180.083333333,180.75,181.7083333333,182.95833,183,185.16667,188.5,191.333333,193.9583333]
keys=[round(t*24) for t in need]
def decode(stem,frame0):
    p=A/(stem+'.mp4');m=json.loads(p.with_suffix('.json').read_text(encoding='utf-8-sig'))
    sig=hashlib.sha256(p.read_bytes()).hexdigest()
    assert sig==m['sha256']
    reader=imageio_ffmpeg.read_frames(str(p),pix_fmt='rgb24',input_params=['-hwaccel','none','-threads','2'])
    h=next(reader);assert tuple(h['size'])==(608,342)
    checks=[];seen={}
    for j,data in enumerate(reader):
        idx=j+frame0
        if idx>=178*24:
            checks.append(hashlib.sha256(data).hexdigest())
            if idx in keys:seen[idx]=Image.frombytes('RGB',tuple(h['size']),data)
    return checks,seen,dict(source=stem,sha=sig,total=j+1,tail_frames=len(checks))
check,pictures,meta=decode('R6_151-194',151*24)
c37,p37,m37=decode('p37',178*24);c38,p38,m38=decode('p38',183*24)
identical=check==c37+c38
report=dict(verified=[meta,m37,m38],tail_pixel_perfect=identical,mismatch_count=sum(a!=b for a,b in zip(check,c37+c38)),sampled=keys)
print(report)
assert len(c37)==120 and len(c38)==264 and len(check)==384
def board(name,pairs,w,columns):
    h=w*9//16
    a=Image.new('RGB',(columns*w,((len(pairs)+columns-1)//columns)*(h+20)),'#0f1418')
    d=ImageDraw.Draw(a)
    for i,(lab,im) in enumerate(pairs):
        x=(i%columns)*w;y=i//columns*(h+20)
        a.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y));d.text((x+7,y+h+2),lab,fill='#e8d6bd')
    a.save(F/(name+'.jpg'),quality=94,subsampling=0)
board('R6-end',[(f'R6 {i/24:.3f} s',pictures[i]) for i in keys],448,3)
board('cloud-pairs',sum(([('R6 %.3f s'%(i/24),pictures[i]),('B %.3f s'%(i/24),Image.open(P/('atlasB-sky-%02d.jpg'%j)))] for j,i in enumerate(keys[1:5])),[]),560,2)
for i in [keys[k] for k in (2,6,8,10)]:pictures[i].save(F/('sample-%04d.png'%i))
(F/'r6.json').write_text(json.dumps(report,indent=1))
