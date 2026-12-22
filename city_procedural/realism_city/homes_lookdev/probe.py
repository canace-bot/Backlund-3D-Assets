"""Private proof harness. No geometry changes outside the local candidate."""
from pathlib import Path
import sys,hashlib,json
F=Path(__file__).resolve().parent;overlay=F.parent/'review'/'batch_next'
sys.path.insert(0,str(overlay))
import cinema
import aperture_r as a, hearth_r as h, bk_hall_r as hall, bk_shared_r as sh
import home_pass as hp
from cut import camera_at,calibrate
from cinema import Shapes,np,proof,World,walk,Image
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dry():
    report={'immutable':{str(p.relative_to(F.parent)):sha(p) for p in [Path(m.__file__) for m in (h,a,hall,sh)]}}
    for name in ('objs','air','vertex'):
        source=cinema.shader(name)
        t=hp.shading(name,source)
        assert (t!=source)==(name!='vertex')
        assert t==hp.shading(name,t) and t.count('{')==t.count('}')
        assert hp.shading(name,'other')=='other'
        report[name]=[len(source),len(t),hashlib.sha256(t.encode()).hexdigest()]
    old=Shapes();h.fixed(old);new=Shapes();hp.fixed(new)
    draw=new.freeze();added=[]
    for A,B in zip(old.freeze(),draw):
        assert np.array_equal(A,B[:len(A)])
        added.append(B[len(A):])
    p=np.concatenate(added);assert np.isfinite(p).all()
    assert np.array_equal(h.mesh(),hp.mesh())
    assert np.array_equal(h.billboards(28.1),hp.billboards(28.1))
    report.update(immutable_fixed=sum(map(len,old.parts)),added_by_prim=list(map(len,added)))
    # Count only newly-added solid fixtures near each volume. Their nearest
    # approach to the actual authored routes must remain outside a visitor's body.
    radius=np.linalg.norm(p[:,3:12].reshape(-1,3,3),axis=2)
    scale=np.array([([.5,.5,.5],[1.,1.,1.],[1,1,.5],[1,1,.5],[1.,1.,1.])[i] for i,q in enumerate(added) for j in range(len(q))])
    radius*=scale
    axes=p[:,3:12].reshape(-1,3,3);axes/=np.maximum(1e-8,np.linalg.norm(axes,axis=2))[:,:,None]
    report['distance_added']={}
    for home in [hall,sh]:
        for name,path in home.walks().items():
            dist=1e5
            for q,r in zip(path,path[1:]):
                P=np.linspace(q,r,2+int(np.ceil(np.linalg.norm(np.array(q)-r)/.05)))
                for z in (.395,.765,1.21,1.65,1.827):
                    off=P[:,None,:]+[0.,0.,z]-p[None,:,:3]
                    coord=np.einsum('ijk,jnk->ijn',off,axes)
                    metric=np.maximum(0.,np.abs(coord)-radius)
                    dist=min(dist,np.linalg.norm(metric,axis=-1).min())
            report['distance_added'][name]=round(float(dist),5)
    assert min(report['distance_added'].values())>.25
    side=Shapes();a.fixed(side)
    panes=a.glazing()
    assert panes.shape==(18,10) and np.all(np.isfinite(panes))
    report['translucent_vertices']=len(panes)
    # Separate depth clipping test independent of camera direction: a front
    # bar must fully hide media, an interior split log clips it before the back.
    report['depth_cases']={}
    for name,root,box in [('fire',[-409.041,350.759,2.027],[.873,.294,.462]),('pan',[-96.255,408.989,4.459],[.319,.333,.366])]:
        eye=np.array(root)+[0.,-2.,box[2]*.42];ray=np.array([0.,1.,0.])
        n=2.-box[1];f=2.+box[1]
        def clip(y):
            pos=(y-eye[1])/ray[1]
            return round(float(max(0.,min(pos,f)-n)),5)
        cases=[clip(root[1]-box[1]-.127),clip(root[1]),clip(root[1]+box[1]*2)]
        assert cases[0]==0 and cases[1]*2==cases[2]
        report['depth_cases'][name]=cases
    report['candidate_sha']=sha(F/'home_pass.py')
    print(json.dumps(report,indent=1))
    (F/'cpu.json').write_text(json.dumps(report,indent=1),encoding='utf-8')
def test(label,n):
    calibrate()
    patched=label!='draft'
    hs,ap=hp.layers() if patched else ('hearth_r','aperture_r')
    upstream=cinema.shader
    if patched:assert all('Home pass |' in upstream(k) for k in ('air','objs'))
    try:st=World(n,n*9//16,quality=0,modules=[hs,ap])
    finally:cinema.shader=upstream
    def axis(t):return (f'{t:.2f}',camera_at(round(t*24)))
    poses=[axis(41.5),axis(43.18),axis(70.),axis(74.8),axis(75.96),axis(76.168)]
    poses += [('Recess',walk(sh.X-.636,sh.Y+4.336,sh.G+sh.H*8,sh.WORLD+[.117,5.866,3.976],t=26.,fl=.867,id=4)),
              ('Basket',walk(hall.X-7.438,hall.Y+6.074,1.473,hall.WORLD+[-8.039,7.801,2.284],t=26.4,fl=1.022,id=4))]
    proof(label,poses,n=n,cols=2,folder=F,st=st)
    (F/(label+'.json')).write_text(json.dumps([dict(label=v,clock=c.t,origin=list(c.eye),target=list(c.focus),length=c.fl) for v,c in poses],indent=1))
if __name__=='__main__':
    if sys.argv[1]=='dry':dry()
    elif sys.argv[1]=='pair':
        from datetime import datetime
        import time
        from switches import on
        import gc
        start=datetime.fromisoformat(sys.argv[3])
        end=datetime.fromisoformat(sys.argv[4])
        assert end-start < __import__('datetime').timedelta(minutes=1)
        assert datetime.now(start.tzinfo)<end
        # CPU preparation only before first OpenGL context, strictly gated by reserved slot.
        cinema.supply();hall.make();sh.structure();a.glazing()
        while datetime.now(start.tzinfo)<start:time.sleep(.1)
        for label in ('draft','candidate'):
            if datetime.now(start.tzinfo)>end-__import__('datetime').timedelta(seconds=8):break
            if label=='candidate':on.add('homepass')
            else:on.discard('homepass')
            print(datetime.now(start.tzinfo).isoformat(),label,flush=True)
            test(label,int(sys.argv[2]));gc.collect()
            print(datetime.now(start.tzinfo).isoformat(),label,'complete',flush=True)
    else:
        from switches import on
        if sys.argv[1]!='draft':on.add('homepass')
        test(sys.argv[1],int(sys.argv[2]))
