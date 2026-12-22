"""Preserve 392 merchant rows. New servants' hall has its own passage and receiving rack."""
from coal import *
import importlib.util,bk_parishes as old
def fixed(s):
    a=Shapes();old.fixed(a)
    for dst,src in zip(s.parts,a.freeze()):
        if not len(src):continue
        x,y=src[:,0],src[:,1]
        ok=np.ones(len(x),bool)
        if importlib.util.find_spec('bk_hall_r'):
            ok&=~((x>-459.)&(x<-347.)&(y>318.)&(y<387.))
        if importlib.util.find_spec('bk_shared_r'):
            ok&=~((x>-99.781)&(x<-94.)&(y>397.)&(y<401.))
        dst.extend(src[ok])
def mesh():return old.mesh()
