from cinema import *
import fieldcheck as fc
from fieldcheck import test,trace
import json
def groups():
    supply()
    fc.MODULES=default_cast()
    yield from fc.groups()
def paths():
    r=fc.paths()
    for k in ('bk_minsk_r','bk_hall_r','bk_shared_r','bk_wharf_r'):
        if not importlib.util.find_spec(k):continue
        m=importlib.import_module(k)
        if not hasattr(m,'walks'):continue
        if k=='bk_minsk_r':r.pop('Minsk foyer to desk',None)
        if k=='bk_hall_r':
            r.pop('Queen family',None);r.pop('Queen trades',None)
        for name,path in m.walks().items():r[k+' '+name]=np.array(path,float)
    return r
def run():
    p=paths();traces={key:trace(q) for key,q in p.items()}
    summary,conflicts,errors,supply=test(traces,groups())
    metrics={name:dict(length_m=round(float(np.linalg.norm(np.diff(q,axis=0),axis=1).sum()),3),samples=len(traces[name]),feet_xyz=q.round(6).tolist()) for name,q in p.items()}
    report=dict(unit='metres; z up; add 1.65 m for eye',mode='sampled static solids only; moving traffic and crowd excluded; no live pathfinding or guaranteed walkability',probe='six sphere samples between +0.322 and +1.65 m at intervals <= 14 cm; oriented bounds for instances, nearest triangle for raw mesh',modules=summary,route_count=len(p),sample_count=sum(len(q) for q in traces.values()),component_length_m=round(sum(v['length_m'] for v in metrics.values()),2),conflicts=conflicts,unsustained=errors,ground_test='each centreline point within 0.157 m of a box top or triangle at its feet, including interpolated stair treads',routes=metrics)
    (PROJECT/'review'/'clearance.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
    print(len(p),'routes',report['sample_count'],'poses',report['component_length_m'],'m',len(conflicts),'flagged')
    return report
if __name__=='__main__':run()

