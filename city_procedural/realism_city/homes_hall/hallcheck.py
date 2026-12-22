from pathlib import Path
import sys,importlib
F=Path(__file__).resolve().parent;sys.path.insert(0,str(F.parent))
from cinema import *
m=importlib.import_module('bk_hall_r' if (F/'bk_hall_r.py').is_file() else 'hall_stage')
name=sys.argv[1];n=int(sys.argv[2]);keys=[int(x) for x in sys.argv[3:]] or list(range(len(m.viewpoints())))
mods=(['bk_queen'] if name.startswith('old') else [m.__name__])+['bk_sodela','bk_arch','bk_minsk_r','minsk_rest']
steps=[]
for k in keys:
    label,(x,y,z),p,fl=m.viewpoints()[k]
    steps.append((label,walk(m.X+x,m.Y+y,z,m.WORLD+V(p),fl=fl)))
proof(name,steps,n=n,folder=F,modules=mods,quality=1 if n>=2400 else 0)
for i in range(len(steps)):
    with Image.open(F/(name+'-%02d.jpg'%i)) as im: assert im.size==(n,n*9//16)
print('Checked',len(steps),n,n*9//16)
