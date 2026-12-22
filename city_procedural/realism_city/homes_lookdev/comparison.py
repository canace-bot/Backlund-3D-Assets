"""Camera and branch comparison of held-out pictures; never touches production outputs."""
from pathlib import Path
import sys,json,hashlib
from PIL import Image,ImageDraw
import numpy as np
F=Path(__file__).resolve().parent
c=sys.argv[1] if len(sys.argv)>1 else 'candidate'
meta=[json.loads((F/(a+'.json')).read_text()) for a in ('draft',c)]
assert meta[0]==meta[1]
# Exact 1:1 regions at a 928px diagnostic width. No extra exposure or LUT.
regions=[(245,182),(437,173),(314,0),(282,123),(242,113),(277,115),(198,81),(247,151)]
titles=['Fire 41.50','Fire 43.17','Transom 70.00','Stove 74.79','Frying 75.96','Frying 76.17','Landing, off-axis','Fire dogs, close']
result=[]
for group,indices in [('fire',[0,1,7]),('shared',[2,3,4,5,6])]:
    out=Image.new('RGB',(934,len(indices)*291),'#131a1f')
    brush=ImageDraw.Draw(out)
    for j,i in enumerate(indices):
        region=regions[i];imgs=[];row=[]
        for k,tag in enumerate(('draft',c)):
            f=F/(tag+'-%02d.jpg'%i)
            with Image.open(f) as im:
                assert im.size==(928,522)
                x=min(region[0],im.width-464);y=min(region[1],im.height-261)
                crop=im.crop((x,y,x+464,y+261))
                out.paste(crop,(470*k,j*291));brush.text((470*k+7,j*291+264),titles[i]+'   /   '+tag,fill='#e6cfaf')
                raw=np.array(crop).astype(float)
                row.append(dict(sha256=hashlib.sha256(f.read_bytes()).hexdigest(),min=int(raw.min()),max=int(raw.max()),mean=raw.mean(),
                    over250=int((raw[:,:,0]>=250).sum()),neutral_clip=int((raw.min(axis=2)>=247).sum())))
                imgs.append(raw)
        err=abs(imgs[0]-imgs[1]).mean(axis=2)
        result.append(dict(name=titles[i],xywh=(x,y,464,261),sources=row,delta_mae=err.mean(),count_over3=int((err>3.).sum())))
    out.save(F/(group+'-'+c+'.png'))
for a in result:
    print(a['name'],'delta',round(a['delta_mae'],2),'changed',a['count_over3'],'R>=250',[s['over250'] for s in a['sources']])
(F/('comparison-'+c+'.json')).write_text(json.dumps({'camera_identical':True,'pictures':result},indent=1))
