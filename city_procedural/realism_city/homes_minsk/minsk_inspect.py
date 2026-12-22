from pathlib import Path
import sys
F=Path(__file__).resolve().parent;sys.path.insert(0,str(F.parent))
from cinema import *
import minsk_stage as m
name=sys.argv[1];n=int(sys.argv[2]);keys=[int(a) for a in sys.argv[3:]] or list(range(len(m.viewpoints())))
mods=(['bk_cherwood'] if name.startswith('old') else ['minsk_rest','minsk_stage'])+['bk_sodela','bk_parishes','bk_arch']
steps=[]
for k in keys:
    label,(x,y,z),p,fl=m.viewpoints()[k];cam=walk(m.X+x,m.Y+y,z,V(p)+m.WORLD,t=27.3,fl=fl)
    steps.append((label,cam))
proof(name,steps,n=n,modules=mods,folder=F,quality=1 if n>=2400 else 0)
