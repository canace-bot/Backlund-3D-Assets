"""Near-cast audit at 24 Hz over all 208 s of motion source poses. Not a claim of navmesh or crowd simulation."""
from check import *
from coal import quay
import bk_bridle as move
import bk_arch as arch
import bk_quaylife as work
import bk_wharf_r as wharf
import bk_handoffs as join
from math import *
from pathlib import Path
import json
home=PROJECT/'review'
archive=np.load(home/'passage.npz')
fleet=archive['centres'];times=archive['frame_seconds'].astype(float)
T=len(times)
vel=np.gradient(fleet,axis=0)
dir=vel/np.maximum(.000001,np.linalg.norm(vel,axis=2)[:,:,None])
perp=dir[:,:,::-1]*np.array([1.,-1.])[None,None]
def magnitude(x):return np.linalg.norm(x,axis=-1)
def clip(x,r):return np.maximum(.0,np.abs(x)-r)
def gap(delta,forward,side,half_long,half_wide):
    a=clip(np.sum(delta*forward,axis=-1),half_long)
    b=clip(np.sum(delta*side,axis=-1),half_wide)
    return np.hypot(a,b)
def record(A,r=.0):
    pos=np.unravel_index(A.argmin(),A.shape)
    return dict(min_m=round(float(A[pos]-r),4),at=[int(n) for n in pos],seconds=round(float(times[pos[0]]),3))
def Qworkers():
    class Survey(work.Yard):
        def __init__(self):super().__init__();self.records=[]
        def porter(self,x,y,*args,**kwargs):
            self.records.append(work.site(x,y))
    rec=Survey();rec.fixed()
    return V(rec.records)
def get():
    # Include merchant queue stationary figures and 3 working actors in addition to timetable.
    crew=[(119.885,397.417),(124.304,396.981),(128.746,397.346),(95.824,396.973),(96.812,397.135)]
    C=V(crew)
    P=np.array([[join.center(float(t),j)[0] for j in range(3)] for t in times])
    # Conservative point-capsules: 0.52 m lateral radius, 0.80 for the umbrella. Cab envelope ±3.619m/1.135m.
    shift=fleet+dir*.49
    result={}
    for c in range(len(C)+1):
        Q=C[c] if c<len(C) else P[:,0:1,:2]
        g=gap(shift-Q,dir,perp,3.619,1.135)
        result['merchant_cab_'+str(c)]=record(g,.80 if c==3 else .514)
    qcrew=Qworkers()[:,:2]
    result['merchant_pedestrian_vendors']=record(magnitude(P[:,0:1,:2]-C),1.171)
    result['transfer_people']=record(magnitude(P[:,1,:2]-P[:,2,:2]),1.041)
    for j in (1,2):
        result['quay_crew_'+str(j)]=record(magnitude(P[:,j:j+1,:2]-qcrew),1.031)
    # Trolley is located by the midpoint of the rolling wheelbase. Account for the barrowman on foot behind.
    center=np.array([wharf.deck(t)[0] for t in times])
    x,y=wharf.station(0.,0.)[:2]
    a=wharf.pitch(814.)
    u=np.array([cos(a),sin(a)]);v=np.array([-u[1],u[0]])
    axis=np.array([x,y])+u*center[:,None]
    back=np.array([wharf.actor(float(t)) for t in times])[:,:2]
    result['loaded_wagon_crossing']=record(gap(P[:,1:,:2]-axis[:,None,:],u,v,1.926,.941),.511)
    result['loaded_wagon_crew']=record(gap(qcrew-axis[:,None,:],u,v,1.926,.941),.522)
    result['pusher_passers']=record(magnitude(P[:,1:,:2]-back[:,None,:]),1.01)
    result['pusher_crew']=record(magnitude(qcrew-back[:,None,:]),1.037)
    # Moving freight lifts and shoreline crew: horizontal envelope, much stricter than minimum vertical gap.
    hook=np.stack([np.column_stack((x+.47*np.sin(times*.91+j),float(quay(x))+12.+.39*np.sin(times*.84))) for j,x in enumerate(arch.DOCKX)],axis=1)
    wave=np.concatenate([P[:,1:,:2],np.broadcast_to(qcrew[None],(T,len(qcrew),2)),back[:,None,:]],axis=1)
    result['under_slung_cargo']=record(magnitude(hook[:,None]-wave[:,:,None]),2.69)
    # Cargo rail passage. Check both rails from inside the full load to its outer faces.
    strips={}
    for i in range(3):
        t0,t1=join.crossings[i][:2];l=np.array([join.center(float(t),i)[0] for t in np.arange(t0,t1+.061,.062)])
        strips[f'passer {i+1}']=l
    for sign in np.arange(-.842,.89,.239):
        strips['load %.3f'%sign]=np.array([wharf.station(k,sign,.054) for k in np.arange(-24.24,23.18,.135)])
    from fieldcheck import test
    print('Cast dock',len(qcrew),'market',len(C),flush=True)
    print({k:v for k,v in result.items() if v['min_m']<.23},flush=True)
    counts,conflicts,errors,supply=test(strips,groups())
    out=dict(steps=T,seconds=208.,coach_actors=len(C)+1,quay_anchors=len(qcrew),probes='plan-view capsules, static OBB and raw triangles; audit restricted to merchant and dock paths; does not certify individual hands/fingers or distant crowds',clearances=result,static=conflicts,ground=errors,total_static_samples=sum(len(v) for v in strips.values()))
    (home/'encounter.json').write_text(json.dumps(out,indent=2),encoding='utf8')
    print('static',len(conflicts),len(errors),flush=True)
if __name__=='__main__':get()

