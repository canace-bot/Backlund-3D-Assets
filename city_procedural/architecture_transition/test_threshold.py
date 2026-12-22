from bk_threshold import *
import bk_threshold as post
from visits import walk,Stage
import json
from PIL import Image
from pathlib import Path
DIR=Path(__file__).resolve().parent
steps=[
("Court", -270.14,397.,0.,(-278.12,386.2,4.89)),
("Letter box",-273.05,389.811,.134,(-272.351,387.253,1.288)),
("Counter",-276.117,386.036,.14,(-276.19,384.64,1.599)),
("Binder",-292.389,388.991,BASE,(-291.745,386.102,1.781)),
("Passage",-285.38,388.667,BASE,(-285.17,380.201,1.69)),
("Staff",-281.832,377.739,BASE,(-280.548,379.745,1.656))]
def inspect():
    s,m=build()
    loc=[];ext=[];rots=[]
    for i,g in enumerate(s.freeze()):
        A=g[:,3:12].reshape((-1,3,3));ell=np.linalg.norm(A,axis=2)
        loc.extend(g[:,:3]);ext.extend(ell*np.asarray([[.5]*3,[1.]*3,[1.,1.,.5],[1.,1.,.5],[1.]*3])[i]);rots.extend(A/ell[:,:,None])
    loc=np.asarray(loc);ext=np.asarray(ext);rots=np.asarray(rots)
    ww=np.einsum('ni,nij->nj',ext,np.abs(rots))
    report=dict(instance_count=len(loc),triangles=len(m)//3,
      bounds=[np.minimum((loc-ww).min(axis=0),m[:,:3].min(axis=0)).tolist(),np.maximum((loc+ww).max(axis=0),m[:,:3].max(axis=0)).tolist()],
      walks=post.walks(),views=steps,clearance={})
    for name,path in walks().items():
        P=[]
        for a,b in zip(path,path[1:]):
            P.extend(np.linspace(a,b,max(2,int(np.ceil(np.linalg.norm(V(a)-b)/.088))+1)))
        best=[1e4,(),()]
        for h in (.385,.724,1.225,1.65):
            mask=(loc[:,2]-ww[:,2]<h+.454)&(loc[:,2]+ww[:,2]>h-.355)
            for j in range(0,len(P),40):
                pts=V(P[j:j+40])+V((0,0,h))
                delta=pts[:,None,:]-loc[None,mask,:]
                D=np.maximum(0,np.abs(np.einsum('ijk,jlk->ijl',delta,rots[mask]))-ext[None,mask,:])
                gap=np.linalg.norm(D,axis=2)
                i,k=np.unravel_index(gap.argmin(),gap.shape)
                if gap[i,k]<best[0]:best=[float(gap[i,k]),pts[i].tolist(),loc[mask][k].tolist()]
        report['clearance'][name]=dict(samples=len(P),closest=best)
    print(report['clearance'],report['bounds'],flush=True)
    (DIR/'routes.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':
    inspect()
    if len(sys.argv)<2:raise SystemExit
    label=sys.argv[1];n=560
    st=Stage(n,n*9//16,modules=['bk_sodela','bk_threshold'])
    plate=Image.new('RGB',(n*2,n*9//16*3))
    for j,(name,x,y,z,target) in enumerate(steps):
        cam=walk(x,y,z,target)
        im=st.view(cam)
        plate.paste(im,((j%2)*n,(j//2)*(n*9//16)))
        im.save(DIR/(label+'-%s.jpg'%j),quality=95)
    plate.save(DIR/(label+'.jpg'),quality=96)
