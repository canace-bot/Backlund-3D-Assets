"""Static civilian foot level & clearance survey. The city is in one metric frame.
For diagnostic transparency actors in motion are not solids and are NOT included.
"""
from pathlib import Path
import os,sys,itertools,importlib.util,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parent))
from coal import *
import city,bk_city
from collections import defaultdict, Counter
EPS=.0015
MODULES=['bk_arch','bk_transit','bk_fx','bk_sodela','bk_queen','bk_cherwood','bk_eastyard','bk_parishes','bk_quaylife','bk_station','bk_transfer','bk_station_link','bk_threshold']
def paths():
    from bk_queen import private_walk,service_walk
    from bk_sodela import court_walk
    from bk_quaylife import site
    from bk_station import through_route
    r={}
    def xy(x,y,arr):return [(x+a,y+b,z) for a,b,z in arr]
    r['Minsk foyer to desk']=xy(-194,414,[(2.08,-17.,0.),(2.08,-11.21,0.),(2.08,-10.91,.134),(2.08,-7.04,.134),(2.08,-6.81,.159),(2.08,-1.495,.159),(2.08,-1.258,.182),(2.08,-.843,.363),(2.08,-.432,.545),(2.08,-.087,.545),(2.08,.32,.568),(2.08,2.83,.568),(.331,2.83,.568),(-.011,2.76,.568),(-2.35,2.61,.591),(-2.689,2.17,.568)])
    r['Household street to hearth']=xy(151.5,271,[(.19,-7.,0.),(.19,-1.945,0.),(.19,-1.71,.134),(.19,.1,.134),(.18,9.15,.134),(.237,17.633,.134),(.47,22.,.134),(.4,27.7,.134),(3.1,31.3,.134),(5.1,36.4,.134),(5.1,37.858,.134),(5.1,38.19,.33),(5.1,38.53,.33),(5.,38.77,.204),(4.88,40.43,.204)])
    r['Queen family']=private_walk()
    r['Queen trades']=service_walk()
    r['Palace rampart north']=court_walk(1)
    r['Palace rampart south']=court_walk(-1)
    r['Wharf tally line']=[site(x,-.5,0.) for x in [-29,-9,4,11,22,36,44]]
    r['Station public stair']=list(through_route())
    r['Station to south crossing']=[r['Station public stair'][0],(191.32,-216.79,.134),(191.41,-216.4,0.),(191.41,-210.,0.),(110,-210,0.),(110,float(river(110))-83,0.)]
    for j,x in enumerate(BRIDGES):
        y=float(river(x))
        r['Bridge '+str(j+1)]=[(x,y-83,0.),(x,y-56.,4.),(x,y+56.,4.),(x,y+83.,0.)]
    r['North crossing to households']=[r['Bridge 4'][-1],(110.,136.,0.),(110.,204.,0.),(110.,264.,0.),r['Household street to hearth'][0]]
    r['North middle seam']=[(110.,264.,0.),(110.,392.,0.),(-142.,392.,0.),(-142.,397.,0.),r['Minsk foyer to desk'][0]]
    r['Civic walk']=[r['Minsk foyer to desk'][0],(-336.,397.,0.),(-336.,308.,0.),(-359.98,308.,0.),(-401.,308.,0.)]
    r['Royal approach']=[(-336.,308.,0.),(-336.,318.5,0.),r['Palace rampart north'][0]]
    r['Station to freight gate']=[(191.41,-210.,0.),(243.,-210.,0.),(507.,-210.,0.),(752.,-210.,0.),(764.,-199.,0.),r['Wharf tally line'][0]]
    r['Southern cross street']=[(110.,-210.,0.),(-78.,-210.,0.),(-86.,-205.67,0.),(-95.,-205.67,0.),(-104.,-210.28,0.),(-108.,-216.06,0.),(-119.,-216.06,0.),(-142.,-213.,0.),(-156.,-210.,0.),(-245.,-210.,0.),(-249.,-198.,0.),(-249.,-173.,0.),(-245.,-150.,0.),r['Bridge 3'][0]]
    r['West bank to chambers']=[r['Bridge 3'][-1],(-245.,183.,0.),(-245.,247.,0.),(-336.,247.,0.),(-336.,308.,0.)]
    if importlib.util.find_spec('bk_transfer'):
        import bk_transfer as ferry
        if hasattr(ferry,'walks'):
            for k,v in ferry.walks().items():r['Ferry '+str(k)]=v
            r['North ferry street']=[r['Bridge 4'][-1],(111.,86.,0.),(116.,86.,0.),(120.,82.,0.),(156.,82.,0.)]
            r['South ferry street']=[r['Bridge 4'][0],(111.,-86.,0.),(116.,-86.,0.),(120.,-83.,0.),(156.,-83.,0.)]
    for key,label in [('bk_station_link','Cab rank '),('bk_threshold','Civic arcade ')]:
        if importlib.util.find_spec(key):
            q=importlib.import_module(key)
            if hasattr(q,'walks'):
                for k,v in q.walks().items():r[label+str(k)]=v
    return {k:np.asarray(v,dtype=float) for k,v in r.items()}
def trace(xyz,delta=.14):
    return np.vstack([np.linspace(a,b,1+int(np.linalg.norm(b-a)/delta),endpoint=False) for a,b in zip(xyz,xyz[1:])]+[xyz[-1:]])
def dist_tri(p,t):
    # Squared 3D distance to the closest feature of a triangle: face or any of three line segments.
    a,b,c=t.transpose(1,0,2);ab=b-a;ac=c-a;n=np.cross(ab,ac)
    dot=lambda x,y:np.sum(x*y,axis=-1)
    d=dot(n,p-a);r=np.abs(d)**2/np.maximum(1.e-18,dot(n,n))
    inside=dot(n,n)>1.e-16
    best=np.full(len(n),np.inf)
    for x,y in ((a,b),(b,c),(c,a)):
        u=y-x;v=p-x
        inside&=dot(np.cross(u,v),n)>=-1.e-9
        q=np.clip(dot(v,u)/np.maximum(dot(u,u),1.e-18),0,1)
        v=v-u*q[:,None];best=np.minimum(best,dot(v,v))
    return np.where(inside,r,best)
def support(it,pp,idx,q,supply,lo,hi,tri=None,axis=None,radius=None,pivot=None):
    # Down the camera centreline on exact flat / sloped treads only. Do not count trees, pails or bodies.
    if it not in (0,5):return
    keep=np.all((pp[:,None,:2]>=lo[q,:2]-.002)&(pp[:,None,:2]<=hi[q,:2]+.002),axis=2)
    keep&=(pp[:,None,2]+.26>=lo[q,2])&(pp[:,None,2]-.26<=hi[q,2])
    m,k=np.nonzero(keep)
    if not len(m):return
    p=pp[m];j=q[k]
    if it==0:
        ax=axis[j];h=radius[j]
        local=np.einsum('nj,nij->ni',p-pivot[j],ax)
        zz=ax[:,:,2]
        flat=np.abs(zz)<1e-5
        valid=np.all((~flat)|(np.abs(local)<=h+.002),axis=1)
        zz=np.where(flat,1.,zz)
        d0=(-h-local)/zz;d1=(h-local)/zz
        high=np.min(np.where(flat,1e6,np.maximum(d0,d1)),axis=1)
        low=np.max(np.where(flat,-1e6,np.minimum(d0,d1)),axis=1)
        valid&=(low<=high+.001)
        d=np.abs(high)
    else:
        a,b,c=tri[j].transpose(1,0,2)
        ab=b-a;ac=c-a
        u=p-a
        det=ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0];valid=np.abs(det)>1.e-7
        det=np.where(valid,det,1.)
        x=(u[:,0]*ac[:,1]-u[:,1]*ac[:,0])/det
        y=(u[:,1]*ab[:,0]-u[:,0]*ab[:,1])/det
        valid&=(x>-.0002)&(y>-.0002)&(x+y<=1.0002)
        d=np.abs(u[:,2]-ab[:,2]*x-ac[:,2]*y)
    np.minimum.at(supply,idx[m[valid]],d[valid])
def test(routes,groups,idmap=MODULES):
    totals={}
    pts=np.vstack([v for k,v in routes.items()])
    target=np.hstack([np.full(len(v),j) for j,v in enumerate(routes.values())])
    labels=list(routes.keys())
    # 8m broad-phase bins; only nearby geometry enters the exact tests below.
    cells=(pts[:,:2]//8).astype(np.int32);keys=cells[:,0]+4096*cells[:,1]
    order=np.argsort(keys);starts=np.where(np.diff(keys[order]))[0]+1
    blocks=np.split(order,starts)
    elev=(.322,.638,.932,1.207,1.464,1.65)
    rad=np.asarray([.118,.166,.18,.18,.18,.143])
    rr=float(rad.max())
    corners=np.array([[*np.min(pts[g],axis=0),*np.max(pts[g],axis=0)] for g in blocks])
    supply=np.full(len(pts),np.inf)
    corners[:,:3]+=np.asarray([-rr,-rr,-.26]);corners[:,3:]+=np.asarray([rr,rr,1.8])
    badset=defaultdict(list)
    for name,ns,tt in groups:
        t0=time.time();n=sum(len(q) for q in ns);tn=len(tt)//3
        assert all(np.isfinite(q).all() for q in ns+[tt])
        totals[name]=dict(instances=n,triangles=tn)
        for it,A in enumerate(ns+[tt]):
            if not len(A):continue
            if it==5:
                tr=A[:,:3].reshape(-1,3,3)
                lo=tr.min(axis=1);hi=tr.max(axis=1)
            else:
                pivot=A[:,:3]
                mat=A[:,3:12].reshape(-1,3,3)
                lengths=np.linalg.norm(mat,axis=-1)
                axes=mat/np.maximum(lengths[:,:,None],1e-9)
                half=lengths*np.asarray([[.5,.5,.5],[1.,1.,1.],[1.,1.,.5],[1.,1.,.5],[1.,1.,1.]])[it]
                box=np.sum(np.abs(axes)*half[:,:,None],axis=1)
                lo=pivot-box;hi=pivot+box
            x0,y0,z0=lo.T;x1,y1,z1=hi.T
            close=((x1>pts[:,0].min()-rr)&(y1>pts[:,1].min()-rr)&(z1>-.26+pts[:,2].min())&(x0<pts[:,0].max()+rr)&(y0<pts[:,1].max()+rr)&(z0<pts[:,2].max()+1.82))
            shortlist=np.where(close)[0]
            if not len(shortlist):continue
            x0,y0,z0=lo[shortlist].T;x1,y1,z1=hi[shortlist].T
            for (a,b,c,x,y,z),g in zip(corners,blocks):
                s=shortlist[(x1>=a)&(y1>=b)&(z1>=c)&(x0<=x)&(y0<=y)&(z0<=z)]
                if not len(s):continue
                for i in range(0,len(s),1024):
                    q=s[i:i+1024];pp=pts[g]
                    if it==0:support(it,pp,g,q,supply,lo,hi,axis=axes,radius=half,pivot=pivot)
                    if it==5:support(it,pp,g,q,supply,lo,hi,tri=tr)
                    ok=np.all((pp[:,None,:2]+rr>=lo[q,:2])&(pp[:,None,:2]-rr<=hi[q,:2]),axis=2)
                    ok&=(pp[:,None,2]+1.8>lo[q,2])&(pp[:,None,2]+.19<hi[q,2])
                    m,k=np.nonzero(ok)
                    if not len(m):continue
                    w=q[k];u=g[m]
                    ii,jj=np.where((pts[u,2,None]+np.asarray(elev)+rad>=lo[w,2,None])&(pts[u,2,None]+np.asarray(elev)-rad<=hi[w,2,None]))
                    if not len(ii):continue
                    k=w[ii];n0=u[ii];p=pts[n0].copy();p[:,2]+=np.asarray(elev)[jj]
                    if it==5:d2=dist_tri(p,tr[k])
                    else:
                        delta=p-pivot[k]
                        qlocal=np.abs(np.einsum('nj,nij->ni',delta,axes[k]))
                        gap=np.maximum(qlocal-half[k],0.);d2=np.sum(gap**2,axis=1)
                    hits=np.flatnonzero(d2<(rad[jj]-EPS)**2)
                    for h in hits:
                        m=int(n0[h]);j=int(k[h]);r=labels[target[m]]
                        if len(badset[r])<6:
                            if any(v['id']==[name,it,j] for v in badset[r]):continue
                            info=dict(id=[name,it,j],foot=pts[m].round(3).tolist(),bound=np.array([lo[j],hi[j]]).astype(float).round(3).tolist(),level=elev[jj[h]])
                            badset[r].append(info);print(r,info,flush=True)
        print(name,n,tn,round(time.time()-t0,2),flush=True)
    errors={}
    for j,n0 in enumerate(labels):
        m=np.flatnonzero((target==j)&(supply>.157));worst=supply[target==j].max()
        if len(m):errors[n0]=[len(m),round(float(worst),4) if np.isfinite(worst) else None,pts[m][:3].round(3).tolist()]
    print('Ground holes',errors,flush=True)
    return totals,dict(badset),errors,supply
def groups():
    if not hasattr(bk_city,'raw'):
        a=Shapes();b=Shapes();bk_city.build(a,b)
        bk_city.core=a.freeze();bk_city.detail=b.freeze();bk_city.raw=bk_city.city_mesh()
    yield 'core',bk_city.core,bk_city.raw
    yield 'detail',bk_city.detail,EMPTY
    for key in MODULES:
        if not importlib.util.find_spec(key):continue
        module=importlib.import_module(key);s=Shapes()
        if hasattr(module,'fixed'):module.fixed(s)
        tr=module.mesh() if hasattr(module,'mesh') else EMPTY
        yield key,s.freeze(),tr if tr is not None else EMPTY
def run():
    p=paths();traces={key:trace(q) for key,q in p.items()}
    summary,conflicts,errors,supply=test(traces,groups())
    metrics={name:dict(length_m=round(float(np.linalg.norm(np.diff(q,axis=0),axis=1).sum()),3),samples=len(traces[name]),feet_xyz=q.round(6).tolist()) for name,q in p.items()}
    report=dict(unit='metres; z up; add 1.65 m for eye',mode='sampled static solids only; moving traffic and crowd excluded; no live pathfinding or guaranteed walkability',probe='six sphere samples between +0.322 and +1.65 m at intervals <= 14 cm; oriented bounds for instances, nearest triangle for raw mesh',modules=summary,route_count=len(p),sample_count=sum(len(q) for q in traces.values()),component_length_m=round(sum(v['length_m'] for v in metrics.values()),2),conflicts=conflicts,unsustained=errors,ground_test='each centreline point within 0.157 m of a box top or triangle at its feet, including interpolated stair treads',routes=metrics)
    (TEAM/'layout'/'clearance.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
    print(len(p),'routes',report['sample_count'],'poses',report['component_length_m'],'m',len(conflicts),'flagged')
    return report
if __name__=='__main__':run()

