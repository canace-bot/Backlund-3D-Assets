"""Rapid before/after camera-matched proofs for selective new finish."""
from studio import *
import studio
def compare(ts,prefix):
    base=studio.read;orig={}
    for j in (0,1):
        def fresh(name):
            candidate=HERE/'trial'/(name+'.glsl')
            return candidate.read_text(encoding='utf-8-sig') if j and candidate.is_file() else base(name)
        studio.read=fresh
        mods=['bk_arch','bk_transit','bk_fx']+(['bk_sodela'] if j else [])
        st=Stage(896,504,modules=mods)
        for t in ts:
            im=st.draw(t)
            im.save(HERE/'test'/('%s-%s-%05.2f.jpg'%(prefix,'B' if j else 'A',t)),quality=94)
            orig[(t,j)]=im
        del st
    montage(prefix,[(t,orig[t,j]) for t in ts for j in (0,1)],cols=2,w=532)
if __name__=='__main__':compare(list(map(float,sys.argv[2:])),sys.argv[1])
