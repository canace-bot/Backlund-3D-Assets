"""Screen and freight clearance windows. Ground contact pertains to the dolly not suspension above the river."""
from cargo import *
from check import groups,test
import bk_handoffs as h
import bk_wharf_r as wh
import bk_arch as arch
import bk_quaylife as work
from nearpass import Qworkers
from coal import quay
def gaps(delta,rot):
    d=np.abs((delta@rot))
    return np.linalg.norm(np.maximum(.0,d-V([.727,.714,.816])),axis=-1)
def run():
    rec=survey();traces={};sets={};gaps_d={}
    targets=[];rail=[];heel=[];dates=[];heading=[];poses=[]
    for j,frame in enumerate(rec):
        t=frame['t'];s,p,a,R,ground=r.pose(t)
        center=p.copy();center[2]=ground;targets.append(center)
        poses.append((t,s,p,a,R,ground))
        rail.append(s);dates.append(t);heading.append(a)
        axle=[]
        if t>77.4:
            for sign in (-1,1):
                d=center+R@V([.0,.423*sign,.168])
                axle.append(abs(float(d[2]-.166-r.shoe(s-sign*.423))))
        heel.extend(axle)
    dates=np.asarray(dates);targets=np.asarray(targets);heading=np.unwrap(heading)
    eyes=np.array([f['eye'] for f in rec]);aims=np.array([f['target'] for f in rec]);directions=aims-eyes;directions/=np.linalg.norm(directions,axis=1,keepdims=True)
    def deriv(A):return np.linalg.norm(np.diff(A,axis=0),axis=1)*24.
    camTurn=np.degrees(2.*np.arcsin(np.linalg.norm(np.diff(directions,axis=0),axis=1)/2.))*24.
    q=Qworkers();dist=defaultdict(list)
    for j,(t,s,p,a,R,z) in enumerate(poses):
        above=targets[j]+.816*R[:,2]
        dist['route-acteurs'].append(float(gaps(np.array([h.center(t,k)[0] for k in (1,2)])+[0.,0.,.96]-above,R).min()-.784))
        dist['stationary cast'].append(float(gaps(q+[0.,0.,.94]-above,R).min()-.819))
        dist['railman'].append(float(gaps(np.asarray(wh.actor(t))+[.0,.0,.964]-above,R)-.821))
        dist['loaded trolley'].append(float(gaps(np.asarray(wh.station(wh.deck(t)[0],0.,.996))-above,R)-2.128))
        dist['sensor/load'].append(float(gaps(eyes[j]-above,R)-.18))
        for label,xx in [('eye-actors',np.asarray([h.center(t,k)[0] for k in (1,2)]+[V(wh.actor(t))])),('eye-cast',q)]:
            dist[label].append(float(np.linalg.norm(xx+V([.0,.0,.95])-eyes[j],axis=-1).min()-.97))
        dist['eye-trolley'].append(float(np.linalg.norm(np.asarray(wh.station(wh.deck(t)[0],0.,.991))-eyes[j])-2.277))
    for key,a in dist.items():gaps_d[key]=(round(float(min(a)),4),round(float(dates[np.argmin(a)]),4))
    # Use one row of the field check per accepted point. Make an optical proxy with no false body below sensor.
    traces['eye']=eyes-V([.0,.0,.94])
    for x in (-.538,-.267,.0,.267,.538):
        for y in (-.50,.0,.50):
            traces[f'crate {x:.3f}/{y:.3f}']=np.array([targets[i]+R@V([x,y,.0]) for i,(_,_,_,_,R,_) in enumerate(poses)])
    print('approx static poses',sum(len(q) for q in traces.values()),gaps_d,flush=True)
    def lowgroups():
        for name,ss,raw in groups():
            if name not in ('core','detail','bk_arch','bk_quaylife','bk_wharf_r'):continue
            shapes=[]
            for a in ss:
                x,y,z=a[:,:3].T
                shapes.append(a[(x>730)&(x<823)&(y>-255)&(y< -150)&(z<22.)])
            tr=raw.reshape(-1,3,10);x,y,z=tr[:,:,:3].mean(axis=1).T
            tr=tr[(x>730)&(x<823)&(y>-255)&(y< -150)&(z<22.)]
            yield name,shapes,tr.reshape(-1,10)
    import contextlib,io
    with contextlib.redirect_stdout(io.StringIO()):counts,conflicts,_,_=test(traces,lowgroups())
    issues={};seen=set()
    for k,b in conflicts.items():
        for g in b:
            name=tuple(g['id'])
            if name not in seen:
                idx=np.linalg.norm(traces[k]-g['foot'],axis=1).argmin()
                seen.add(name);issues[k+'/'+str(name)]=dict(f=g,time=rec[idx]['t'])
    out=dict(scope='optical centre plus conservative 1.65m vertical capsule; suspended cargo approximate 15 strips x 6 spheres. Hook and rope excluded as coupled mechanism; no full physics claim',frames=len(rec),criteria=counts,
        guide_length_m=round(float(max(rail)),4),ramp_start_m=round(float(r.beam()[0][-1]),4),max_contact_mm=max(heel)*1000.,max_yaw_speed=float(np.degrees(abs(np.diff(heading))).max()*24),max_camera_mps=float(deriv(eyes).max()),max_turn_deg_s=float(camTurn.max()),worst_turn_t=round(float(dates[np.argmax(camTurn)]),4),min_clearance=gaps_d,obstacles=issues)
    print('obstacles',len(issues),'max turn',out['max_turn_deg_s'],'heel',out['max_contact_mm'],flush=True)
    (PROJECT/'review'/(sys.argv[1]+'.json')).write_text(json.dumps(out,indent=2),encoding='utf8')
if __name__=='__main__':
    from collections import defaultdict
    run()
