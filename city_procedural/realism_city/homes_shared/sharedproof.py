"""Private technical proof only. No changes to locked projects."""
from pathlib import Path
import sys,os,importlib
F=Path(__file__).resolve().parent;sys.path.insert(0,str(F.parent))
os.environ['BK_SHARED_PREVIEW']='1'
from cinema import *
import bk_minsk_r as mm
name=sys.argv[1];n=int(sys.argv[2]);mod=sys.argv[3]
m=importlib.import_module(mod)
def step(key):
    if key==14:return ('Landing lens',walk(m.X-.609,m.Y+4.338,m.G+8*m.H,m.WORLD+V((.041,5.691,3.591)),fl=.851))
    if key==15:return ('Minsk',walk(mm.X+2.08,mm.Y-10.27,0.,mm.WORLD+V((2.08,.251,3.17)),fl=.886))
    if key==16:return ('Shared',walk(m.X,m.Y-10.27,0.,m.WORLD+V((.0,.251,3.17)),fl=.886))
    if key==17:return ('Minsk interior',walk(mm.X+.416,mm.Y+2.599,mm.FLOOR,mm.WORLD+V((-1.672,.422,mm.FLOOR+1.291)),fl=.886))
    if key==18:return ('Kitchen in sight',walk(m.X+1.565,m.Y+1.163,m.L,m.WORLD+V((4.629,4.844,m.L+1.096)),fl=.716))
    label,(x,y,z),p,fl=m.viewpoints()[key]
    return (label,walk(m.X+x,m.Y+y,z,m.WORLD+V(p),fl=fl))
keys=[int(x) for x in sys.argv[4:]] or [0,1,2,14,3,4,5,6,7,8,9,10,11,12]
steps=[step(k) for k in keys]
proof(name,steps,n=n,folder=F,cols=3 if len(keys)>6 else 2,modules=[mod,'bk_minsk_r','minsk_rest','bk_arch','bk_sodela'],quality=1 if n>=2400 else 0)
for i in range(len(steps)):
    with Image.open(F/(name+'-%02d.jpg'%i)) as im: assert im.size==(n,n*9//16)
print('Checked',len(steps),n,n*9//16)
