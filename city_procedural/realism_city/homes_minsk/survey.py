"""Locked cameras for comparing legacy vs new residence and checking the continuous route.
The same branch light, district and lens are used within each comparative A/B.
Only independent design-review frames are produced.
"""
from pathlib import Path
import sys,importlib
F=Path(__file__).resolve().parent;sys.path.insert(0,str(F.parent))
from cinema import *
from PIL import Image
key=sys.argv[1];n=int(sys.argv[2]);name=sys.argv[3]
module='bk_minsk_r' if (F/'bk_minsk_r.py').exists() else 'minsk_stage'
m=importlib.import_module(module)
old=key.startswith('old')
mods=(['bk_cherwood'] if old else ['minsk_rest',module])+['bk_sodela','bk_parishes','bk_arch']
def cam(q,p,fl=.91):
    x,y,z=q
    return walk(m.X+x,m.Y+y,z,m.WORLD+V(p),t=27.3,fl=fl)
def pose(k):
    label,q,p,f=m.viewpoints()[k]
    return (label,cam(q,p,f))
if key=='angles':
    steps=[('%.1f m'%x,cam((x,-3.493,.153),(-1.427,-.669,2.377),1.207)) for x in (-3.74,-3.21,-2.614,-1.981,-1.436,-.831,-.226,.353,.991)]
elif key=='route':
    p=m.walks()['15-landing']
    ids=[0,3,6,7,8,9,11,13,14,15,16,19,23,26,30,33,34]
    steps=[]
    for j in ids:
        x,y,z=p[j]
        if j<8:target=(2.08,.016,2.271)
        elif j<13:target=(2.08,3.27,2.04)
        elif j<33:target=(2.134,9.984,4.991)
        elif j==33:target=(1.925,11.197,5.337)
        else:target=(.199,10.317,5.422)
        steps.append((f'route {j:02d}: {z:.3f}+1.65m',walk(x,y,z,m.WORLD+V(target),t=27.3,fl=.886)))
    steps.append(('Return view',pose(9)[1]))
elif key=='angles2':
    steps=[('%.2f m'%x,cam((x,-2.891,.153),(-.479,-.814,2.47),1.236)) for x in (-2.26,-1.86,-1.44,-.84,-.36,.0,.4,.82,1.17)]
elif key=='stress':
    steps=[('Gutter',cam((-3.018,-1.991,.156),(-3.868,-.331,.455),1.043)),
        ('Exposed bay',cam((-3.619,-2.379,.145),(-1.501,-.333,1.94),1.11)),
        ('Landing side',cam((1.693,10.349,3.789),(.684,9.471,5.322),.87)),
        ('Rear',cam((-.323,22.037,.138),(-1.681,12.344,3.889),.942)),
        ('Hinge',cam((1.768,.984,.606),(2.507,.86,1.958),.847)),
        ('Counter angle',cam((-.549,1.38,.608),(-1.259,.498,1.408),1.271))]
else:
    ids=list(map(int,sys.argv[4:])) or list(range(len(m.viewpoints())))
    steps=[pose(i) for i in ids]
q=proof(name,steps,n=n,modules=mods,folder=F,quality=1 if n>=2400 else 0,cols=3 if key in ('angles','angles2','route','stress') else 2)
for i in range(len(steps)):
    with Image.open(F/(name+'-%02d.jpg'%i)) as im: assert im.size==(n,n*9//16)
print('Checked',len(steps),n,n*9//16)
