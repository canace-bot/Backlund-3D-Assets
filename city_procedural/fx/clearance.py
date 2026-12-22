from bk_fx import *
from camera import Cam
from math import hypot
import json
closest=(1e4,);in_view=[];lifts=[];intersection=[]
for frame in range(64*24,68*24):
    t=frame/24;cam=Cam(t);birds=np.array([avian(t,r) for r in FLOCK])
    d=birds-cam.eye
    dist=np.linalg.norm(d,axis=1);near=np.argmin(dist);closest=min(closest,(float(dist[near]),t,int(near)))
    xy=cam.project(birds)
    visible=(np.max(abs(xy-.5),axis=1)<.48)&(d@cam.z<-.2)
    if frame%6==0:in_view.append((t,int(visible.sum())))
    for i,(x,y,z) in enumerate(birds):
        if x<424 and (y>337. or y<322.82) and z<17.41:intersection.append((t,i))
    if frame>1557:
        pair=np.linalg.norm(birds[None,:,:]-birds[:,None,:],axis=2)+99*np.eye(len(FLOCK))
        if pair.min()<.36:lifts.append((t,tuple(int(i) for i in np.unravel_index(np.argmin(pair),pair.shape))))
print('Nearest',closest,'visibility',in_view,'wall',intersection[:10],'pairs',lifts[:12])
l=np.load('../layout/lots.npz')['lamps'];blocked=[]
for shot in (4,7,9,12):
    y=264 if shot==7 else 330 if shot==9 else 247
    lp=l[(abs(l[:,1]-y)<12)]
    for frame in range(-96,96):
        t=frame/24+START[shot]
        for i,rec in enumerate(casting(shot)):
            x0,y0,a,v,k,shape,coat,hat,skin,scarf,item,phase,j,still=rec
            x=x0+(t-START[shot])*v*(1 if cos(a)>0 else -1)
            if np.any((lp[:,0]-x)**2+(lp[:,1]-y0)**2<(.62 if item=='umbrella' else .34)**2):
                blocked.append((shot,i))
print('Lamp issues',sorted(set(blocked)))
print('East street actors',len(casting(7)))
