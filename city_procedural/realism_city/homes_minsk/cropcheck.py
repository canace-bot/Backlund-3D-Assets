from PIL import Image
from pathlib import Path
import hashlib,json
F=Path(__file__).resolve().parent
out=Image.new('RGB',(1220,1470))
points=[(2102,1208),(1570,991),(1234,1351),(2342,1366),(1540,1267),(2184,1620)]
report={}
for k in range(4):
    p=F/f'native-{k:02}.jpg'
    a=Image.open(p)
    assert a.size==(3840,2160)
    report[p.name]=dict(size=a.size,bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
    for j in ([0],[1],[2,3],[4,5])[k]:
        u,v=points[j]
        out.paste(a.crop((u-305,v-245,u+305,v+245)),((j%2)*610,(j//2)*490))
out.save(F/'native-pixels.png')
report['crop-centres']=points
(F/'native.json').write_text(json.dumps(report,indent=2))
print(report)
