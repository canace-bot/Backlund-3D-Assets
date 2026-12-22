"""Regional coverage and pairwise check, all 4,992 24fps epochs."""
from pathlib import Path
import numpy as np,json
R=Path(__file__).parent/'review'
p=np.load(R/'passage.npz')['centres']
# Worst sliding periods are included: not just the midpoint or first and last frames.
x,y=np.transpose(p,(2,0,1))
def region(mask):
    n=mask.sum(axis=1)
    return dict(min=int(n.min()),max=int(n.max()),mean=round(float(n.mean()),3),sample_20s=n[::480].tolist())
stats=dict(all=region(x*0==0),inner_streets=region((y<455)&(abs(x)<460)),west=region(x< -142),far_east=region(x>800),centre_meridian=region(abs(x)<375))
vel=np.gradient(p,axis=0)
dg=vel/np.maximum(1e-8,np.linalg.norm(vel,axis=2)[:,:,None]);ng=dg[:,:,::-1]*np.array([1.,-1.])[None,None]
a,b=np.triu_indices(80,k=1)
best=1.e6;worst=None;test=0
for start in range(0,len(p),64):
    q=slice(start,start+64)
    d=p[q][:,a]-p[q][:,b]
    close=np.where((np.abs(d[:,:,0])<9.)&(np.abs(d[:,:,1])<9.))
    if not len(close[0]):continue
    t=close[0]+start;A=a[close[1]];B=b[close[1]]
    test+=len(t)
    u=dg[t,A];v=dg[t,B];s=ng[t,A];r=ng[t,B]
    delta=p[t,A]-p[t,B]+.49*(u-v)
    dot=lambda x,y:np.abs((x*y).sum(axis=1))
    separation=[]
    for axis in [u,v,s,r]:
        gap=dot(axis,delta)-3.619*(dot(axis,u)+dot(axis,v))-1.135*(dot(axis,r)+dot(axis,s))
        separation.append(gap)
    boundary=np.maximum.reduce(separation);idx=np.argmin(boundary)
    if float(boundary[idx])<best:
        best=float(boundary[idx]);worst=[int(t[idx]),int(A[idx]),int(B[idx])]
out={'fields':'All frames, metres; inner streets |X|<460 Y<455. Nearest dynamic pair tested against expanded full boxes derived from trajectory radial direction. Includes vehicles only, not cast or pedestrians.','regions':stats,'simultaneous_pairs':int(len(p)*len(a)),'narrow_tests':test,'lowest_separation_by_SAT_m':best,'frame_and_vehicles':worst}
(R/'density.json').write_text(json.dumps(out,indent=2),encoding='utf8')
print(out)
