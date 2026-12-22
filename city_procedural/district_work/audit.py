from baseline import *
import bk_arch as A, bk_city as C,bk_quaylife as B
def ext(seq):
    r=[]
    for i,g in enumerate(seq):
        if len(g):
            h=.5*np.array([[1,1,1],[2,2,2],[2,2,1],[2,2,1],[2,2,2]][i]); d=(np.abs(g[:,3:12].reshape(-1,3,3) @ B.R)*h[None,:,None]).sum(axis=1)
            p=(g[:,:3].astype(float)-B.BASE) @ B.R
            r.append(np.column_stack((p-d,p+d,p)))
    return np.vstack(r)
a=Shapes();A.fixed(a)
c=Shapes();k=Shapes();C.build(c,k)
b=Shapes();B.fixed(b)
v=ext(b.freeze());lo=v[:,:3];hi=v[:,3:6]
print('Self span',lo.min(axis=0),hi.max(axis=0))
def to_local(p): return [round(float(x),3) for x in p]
for s in [a,c,k]:
    q=ext(s.freeze());mask=np.all((q[:,:3]<hi.max(axis=0)) & (q[:,3:6]>lo.min(axis=0)),axis=1)
    num=0
    for j in np.where(mask)[0]:
        intersects=np.all((q[j,:3]<hi-.009)&(q[j,3:6]>lo+.009),axis=1)
        n=intersects.sum()
        if n:
            print('As site',to_local(q[j,6:]),n,'quay',to_local(v[np.where(intersects)[0][0],6:]))
            num+=n
    print('Potential overlaps',num)
T=B.mesh();raw=((T[:,:3]-B.BASE) @ B.R).reshape(-1,3,3)
assert np.isfinite(T).all() and T.shape[1]==10 and len(T)//3<50000
lo=np.vstack([lo,raw.min(axis=1)])
hi=np.vstack([hi,raw.max(axis=1)])
print('Walking corridor: including raw triangles')
f=np.array([(x,-.5,.956) for x in np.linspace(-29,44,400)])
for x in f:
    d=[.48,.48,.9]
    ix=np.where(np.all((lo<x+d)&(hi>x-d),axis=1))[0]
    if len(ix): print(to_local(x),to_local((lo[ix[0]]+hi[ix[0]])*.5));break
else:print('0.96m x 1.80m straight path clear')

