"""Geometry audit without fieldcheck.run: no global exports or renders."""
from bk_station_link import *
import fieldcheck as fc
def run():
    def cases():
        r=walks()
        r['public platform']=st.through_route()
        r['main road']=[(110.,-210.,0.),(191.41,-210.,0.),(243.,-210.,0.),(752.,-210.,0.)]
        return r
    def groups():
        included=False
        for key,s,r in fc.groups():
            if key=='bk_station_link':included=True
            yield key,s,r
        if not included:yield 'bk_station_link',parts()[0],parts()[1]
    paths=cases();q={k:fc.trace(np.asarray(v),delta=.128) for k,v in paths.items()}
    r,b,h,u=fc.test(q,groups())
    print('Route lengths and probes', {k:(round(np.linalg.norm(np.diff(path,axis=0),axis=1).sum(),3),len(q[k])) for k,path in paths.items()})
    print('worst support deviation',u.max(),'hits',b,'unsupported',h)
    p,raw,_=parts()
    bounds=[]
    for k,a in enumerate(p):
        extent=np.abs(a[:,3:12].reshape(-1,3,3)).transpose(0,2,1)@np.array([.5,.5,.5] if k==0 else ([1,1,.5] if k in (2,3) else [1.,1.,1.]))
        bounds.extend([a[:,:3]+extent,a[:,:3]-extent])
    xyz=np.concatenate([*bounds,raw[:,:3]])
    print('rank bounds',xyz.min(0),xyz.max(0))
    mask=raw[:,9]==13
    hoof=raw[mask,:3]
    print('shoe sole min',hoof[:,2].min())
    assert xyz[:,1].max() < -213.5 and xyz[:,0].min()>198. and xyz[:,0].max()<230.
    assert abs(hoof[:,2].min())<.0001
    assert all(len(tr.traffic(t)[0])==80 for t in (0,9.19,16,84,122))
    assert not b and not h
if __name__=='__main__':run()

