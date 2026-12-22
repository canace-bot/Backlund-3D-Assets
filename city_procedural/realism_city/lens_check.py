"""Track review. Never include still-photo file inserts. Tests actual model at each frame."""
from cut import *
from check import groups,test
import sys,contextlib,io
def inspect(tag):
    calibrate()
    scope={}
    trace={};micro={}
    for i,p in enumerate(L):
        cameras=[camera_at(f) for f in range(p['first'],p['last'])]
        XYZ=np.asarray([c.eye for c in cameras]);dirs=np.asarray([c.z for c in cameras])
        assert np.isfinite(XYZ).all()
        trace[p['name']]=XYZ-V([.0,.0,1.02])
        vel=np.linalg.norm(np.diff(XYZ,axis=0),axis=1)*24
        turns=np.degrees(2*np.arcsin(np.linalg.norm(np.diff(dirs,axis=0),axis=1)*.5))*24.
        scope[p['name']]=dict(start=p['first'],end=p['last'],eyefirst=XYZ[0].tolist(),eyelast=XYZ[-1].tolist(),max_mps=round(float(vel.max()),3),peak_turn_deg_per_sec=round(float(turns.max()),3))
        micro[p['name']]=[round(float(vel.sum()/24.),2),round(float(turns.max()),2)]
    with contextlib.redirect_stdout(io.StringIO()):
        totals,issues,_,_=test(trace,groups())
    print('camera probes',sum(map(len,trace.values())),len(L),'shots: static suspects',list(issues.keys()),'extreme pans',[(k,micro[k][1]) for k in micro if micro[k][1]>42.],flush=True)
    data=dict(test='Significant occupied volume near eye level over all frames; conservative basic clearance checks. Near contact requires inspection. Does not count actors, moving door, trains or cast.',intervals=scope,suspects=issues,scene=totals)
    (OUT/(tag+'.json')).write_text(json.dumps(data,indent=2),encoding='utf8')
if __name__=='__main__':inspect(sys.argv[1])
