"""Off-line A/B proof for a single additive asset, using the lead's actual camera and atmospheric shader."""
import sys, gc
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'edit'))
from studio import Stage,Cam
import numpy as np
from PIL import Image,ImageDraw
times=(25.4,29.81,31.79,116.24,119.91)
w=640;h=360
abc=Image.new('RGB',(w*2,len(times)*(h+19)),(8,8,8))
d=ImageDraw.Draw(abc)
compare=Image.new('RGB',(w*2,len(times)*167),(8,8,8));dc=ImageDraw.Draw(compare)
name=sys.argv[1]
for k in range(2):
    st=Stage(w,h,['bk_arch']+['bk_sodela']*k,0)
    for i,t in enumerate(times):
        c=Cam(t)
        im=st.draw(t)
        pt=c.project([[-259.,284.,93.]])[0]
        a=int(pt[0]*w);b=int((1-pt[1])*h)
        # The current lens in both columns is identical.
        cx=max(160,min(480,a));cy=max(73,min(287,b+22))
        x=k*w;y=i*(h+19)
        abc.paste(im,(x,y));d.text((x+4,y+h+1),f'{t:05.2f}  '+('A' if not k else 'B'),fill='white')
        crop=im.crop((cx-160,cy-73,cx+160,cy+73))
        crop=crop.resize((640,292),Image.Resampling.LANCZOS).crop((0,65,640,211))
        compare.paste(crop,(x,i*167));dc.text((x+4,i*167+147),f'{t:05.2f}s ' +('A' if not k else 'B'),fill='white')
        print(k,t,(a,b),flush=True)
    del st;gc.collect()
abc.save(name+'.jpg',quality=96)
compare.save(name+'-crops.jpg',quality=95)
abc.thumbnail((848,1415),Image.Resampling.LANCZOS);abc.save(name+'-small.jpg',quality=88)
