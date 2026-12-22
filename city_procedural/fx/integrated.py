import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'edit'))
from studio import Stage
from PIL import Image, ImageDraw
W=int(sys.argv[1]);stage=Stage(W,W*9//16,None,0);label=sys.argv[2]
ts=list(map(float,sys.argv[3:]))
w=496;h=w*9//16
o=Image.new('RGB',(w*2,(h+20)*((len(ts)+1)//2)),(13,15,17));caption=ImageDraw.Draw(o)
for i,t in enumerate(ts):
    im=stage.draw(t);x=i%2*w;y=i//2*(h+20)
    im.save(f'{label}-{t:06.2f}.jpg',quality=96)
    o.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y));caption.text((x+3,y+h+3),f'{t:.2f}s',fill='white')
    print(t,flush=True)
o.save(label+'.jpg',quality=96)
