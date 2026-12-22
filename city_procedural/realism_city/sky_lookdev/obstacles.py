"""CPU-only export of a few collision/visibility proxies for the end shot. No GL context."""
from framing import *
sys.path.insert(0,str(A/'source'/'planning'));sys.path.insert(0,str(F.parent/'homes_shared'))
from anatomy import Factory,Shapes,Skin,plan
from service import service
import fittings
stock=plan(True)
s=Shapes();b=Shapes();m=Skin();fire=[]
fittings.gashouse(s,fire)
service(s,b,m,stock)
picked=[]
for lot in stock:
    x,y=lot.p[:2]
    if -955.<x<415. and -303.<y<762.:
        Factory(s,b,m,lot,fire).build()
        picked.append([x,y,lot.w,lot.h,lot.top,lot.angle,lot.floors,lot.seed])
c=np.array(picked)
tri=m.packed().reshape(-1,3,10)
# Occluders over the road/bridge: use full close detail out to visibility range.
allp=[np.concatenate([a,t]) for a,t in zip(s.freeze(),b.freeze())]
occs=[];allshape=[]
for i,g in enumerate(allp):
    a=g[:,3:12].reshape((-1,3,3)).astype(float)
    h=a*np.array([[.5]*3,[1.]*3,[1.,1.,.5],[1.,1.,.5],[1.]*3])[i][:,None]
    support=np.abs(h).sum(1)
    p=g[:,:3];top=p+support
    include=((top>[-253,-187,4.5]).all(axis=1))&((p-support<[-60,81,109]).all(axis=1))
    h=h.reshape(-1,9)
    occs.append(np.c_[p[include],h[include],np.full(include.sum(),i)])
    big=(2.*np.linalg.norm(support,axis=1)>5.)&(top[:,2]>6.)&(np.abs(p[:,0])<928.)&(p[:,1]>-210)&(p[:,1]<781.)
    allshape.append(np.c_[p[big],h[big],np.full(big.sum(),i)])
T=tri[:,:,:3].astype(float)
T=T[((T.max(1)>[-253,-187,4.5]).all(1)) & ((T.min(1)<[-60,81,109]).all(1))]
print('obstacle volumes',sum(map(len,occs)),'roof faces',len(T),'large masks',sum(map(len,allshape)),'lots',len(c))
np.savez_compressed(F/'volume.npz',occs=np.concatenate(occs),surfaces=T,shell=np.concatenate(allshape),lots=c)
