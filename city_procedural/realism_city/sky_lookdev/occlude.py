"""Optical visibility of deck at fixed camera timing, near obstructions + all retained roof triangles.
No texture / fog / opacity / moving traffic; deck hardware itself is not a blocker here."""
from framing import *
D=np.load(F/'volume.npz');occ=D['occs'];T=D['surfaces']
C=occ[:,:3];A0=occ[:,3:12].reshape(-1,3,3);W=np.linalg.norm(A0,axis=-1)
R=A0/np.maximum(W,1.e-9)[:,:,None]
a,b,c=T[:,0],T[:,1],T[:,2];e=b-a;f=c-a;n=np.cross(e,f);q=np.maximum(np.sum(n*n,axis=-1),1.e-13)
u=np.cross(f,n)/q[:,None];v=np.cross(n,e)/q[:,None]
endXYZ=np.array([[x,yy+y,4.16] for y in np.linspace(-56.,56.,17) for x in (-249.,-245.,-241.)])
def clear(eye):
    B=endXYZ-eye
    ro=np.einsum('ij,ikj->ik',eye-C,R)
    rd=np.einsum('ij,lkj->ilk',B,R)
    tstart=(-ro-W)/np.where(abs(rd)<1e-10,1e-10,rd)
    tend=(-ro+W)/np.where(abs(rd)<1e-10,1e-10,rd)
    x=np.maximum(np.min((tstart,tend),axis=0).max(-1),0.)
    y=np.minimum(np.max((tstart,tend),axis=0).min(-1),1.)
    mask=np.any(y>x,axis=1)
    to=np.sum((a-eye)*n,axis=1);d=B@n.T
    t=to/np.where(abs(d)<1e-10,1.e-10,d)
    pts=eye+B[:,None,:]*t[:,:,None]-a
    x=np.einsum('ijk,jk->ij',pts,u);y=np.einsum('ijk,jk->ij',pts,v)
    return ~(mask|np.any((x>=0)&(y>=0)&(x+y<=1.)&(t>0.)&(t<1.),axis=1))
def exposure(cam):
    p=cam.project(endXYZ)
    inframe=np.all((p>=0.)&(p<=1.),axis=1)
    sight=clear(cam.eye)
    return np.array([inframe.mean(),sight.mean(),np.mean(inframe&sight),np.mean((inframe&sight)[:9]),np.mean((inframe&sight)[-9:])])
if __name__=='__main__':
    for j,(z,f) in enumerate([(108.,1.488),(108.,.86),(98.,.918),(85.,.961),(81.,1.001),(92.,.912)]):
        ids=[0,30,60,90,132,165,198,232,263]
        paths=[base(k+4392) if j==0 else retime(base(k+4392),k,z,f) for k in ids]
        rows=np.array([exposure(c) for c in paths])
        print(z,f,'\\n',rows.T.round(2))
