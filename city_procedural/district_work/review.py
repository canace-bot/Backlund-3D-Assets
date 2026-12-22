from proof import *
import json, hashlib
selected=[('Ledger office | second bell',eye(-3.18,.50,-6.96,-3.063,2.82,.70)),VIEWS[13],VIEWS[19],VIEWS[20],VIEWS[21],VIEWS[10]]
fname=Path(__file__).with_name('bk_quaylife.py')
data=dict(module_sha256=hashlib.sha256(fname.read_bytes()).hexdigest(),t=78.35,ground='z = 0 m; add 1.65 m exactly once for eye-height',ground_line=[list(map(float,site(l,-.5,0))) for l in [-29,-9,4,11,22,36,44]],views=[])
for i,(label,cam) in enumerate(selected):
    rec=dict(name=label,eye=[round(a,5) for a in cam.eye.tolist()],focus=[round(a,5) for a in cam.focus.tolist()],fl=cam.fl,file='shift_final-%02d.jpg'%i)
    data['views'].append(rec)
    print(rec)
Path(__file__).with_name('shift-views.json').write_text(json.dumps(data,indent=2),encoding='utf8')
survey_proof('shift_final',selected,n=1280,cols=2)

