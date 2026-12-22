"""CPU only. Front-facing visibility is a geometric upper bound, never a rendered proof."""
from pathlib import Path
import os,sys
for v in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[v]='1'
D=Path(__file__).resolve().parent;R=D.parent
sys.path[:0]=[str(D),str(R),str(R.parent/'edit')]
import numpy as np, json, time
import draught_stage as s
from cut import camera_at,FR
def stats(mesh):
    assert mesh.ndim==2 and mesh.shape[1]==10 and not len(mesh)%3
    assert np.isfinite(mesh).all() and mesh.dtype==np.float32 and mesh.flags.c_contiguous
    a,b,c=mesh[:,:3].reshape(-1,3,3).transpose(1,0,2)
    area=np.linalg.norm(np.cross(b-a,c-a),axis=1)
    normals=np.linalg.norm(mesh[:,3:6],axis=1)
    return [len(a),int(np.count_nonzero(area<1.e-10)),int(np.count_nonzero(normals<.01))]
def visible(cam,p,tunnel=False):
    p=p.reshape(-1,3)
    q=cam.project(p)
    vis=np.all((q>=0.)&(q<=1.),1)&((p-cam.eye)@(-cam.z)>.08)
    if tunnel:
        # Conservative arch envelope: check both entrance and interior lintels.
        for dy in [-.01,4.74,9.51]:
            y=s.E[1]+dy
            if y<=cam.eye[1]:continue
            f=(y-cam.eye[1])/np.maximum(.01,p[:,1]-cam.eye[1])
            x=cam.eye[0]-s.E[0]+(p[:,0]-cam.eye[0])*f
            z=cam.eye[2]+(p[:,2]-cam.eye[2])*f
            height=2.524+1.003*np.sqrt(np.maximum(0.,1.-(x/1.55)**2))
            vis&=(np.abs(x)<1.561)&(z<height)
    return q*[3840.,2160.],vis
def diag(cam,p,p1,tunnel=False):
    x,ok=visible(cam,p,tunnel)
    x1,_=visible(cam,p1,tunnel)
    shift=np.linalg.norm(x-x1,axis=1)
    return [int(ok.sum()),round(float(np.percentile(shift[ok],90)),3) if ok.any() else .0]
def sequence(section,a,b):
    record=[]
    for f in range(round(a*FR),round(b*FR)):
        cam=camera_at(f);s.camera(cam);t=float(cam.t)
        if section=='yard':
            g,_=s.cloth_grid(t);h,_=s.cloth_grid(t+.25)
            mask=[diag(cam,g[k*12:k*12+12,-1],h[k*12:k*12+12,-1],True) for k in range(4)]
        elif section=='gate':
            p,g=s.branch_grid(t);_,h=s.branch_grid(t+.25)
            exposure=s.garden()[3][s.garden()[5]]
            mask=[diag(cam,g[k,-1],h[k,-1]) for k in [exposure>.5,exposure<.2]]
        else:
            pts=np.array([s.SPILL,s.HIT,.5*(s.SPILL+s.HIT)])
            v=visible(cam,pts)[1]
            mask=[[int(k),.0] for k in v]
        record.append([round(f/FR,4),round(t,5),*mask])
    q=np.array([v[2:] for v in record])
    count=(q[:,:,0]>0).sum(0)
    return dict(frames=len(record),visible_frames=count.tolist(),max_same_view_motion_px=q[:,:,1].max(0).tolist(),
        strongest_edit_s=[record[int(i)][0] for i in np.argmax(q[:,:,1],0)],samples=record[::6])
def check():
    st=time.perf_counter();s.camera(None)
    orig,raw=s.old.make();keep,filtered=s.kept()
    inst,surf=s.old_masks()
    assert all(np.array_equal(a,b) for a,b in zip(orig[1:],keep[1:]))
    assert np.array_equal(orig[0][~inst],keep[0])
    assert np.array_equal(raw.reshape(-1,3,10)[~surf].reshape(-1,10),filtered)
    assert np.array_equal(s.billboards(49.7),s.old.billboards(49.7))
    out=dict(fixed_kept=sum(map(len,keep)),fixed_removed=int(inst.sum()),faces_kept=len(filtered)//3,
             faces_removed=int(surf.sum()),steam_preserved=True)
    assert not (D/'bk_draught.py').exists(),'operator is already using live module; stage-only verification is not applicable'
    k,j,w,mass,q,v,P,L,*_=s.cloth_index()
    pins=[];stretch=[];near=[];slip=[];sample=[]
    for t in np.linspace(48.05,51.05,121):
        g,c=s.cloth_grid(t)
        pins.append(np.abs(g[:,:1]-P).max())
        stretch.append(np.max(np.abs(np.linalg.norm(np.diff(g,axis=1),axis=-1)/(np.diff(v,axis=1)*L)-1.)))
        sample.append(g[:,-1,:,1]-P[:,0,:,1])
        gap=g.reshape(4,12,13,13,3)
        near.append(np.min(gap[:,1:,:,0,0]-gap[:,:-1,:,-1,0]))
    sample=np.array(sample)
    excursion=np.ptp(sample,axis=0)
    out['cloth']=dict(anchor_error_m=float(max(pins)),warp_relative_error=float(max(stretch)),min_inter_panel_gap_m=float(min(near)),hem_p50_by_line_m=np.round(np.median(excursion.reshape(4,-1),1),5).tolist(),lag_s=[float(.184+.132*mass.min()),float(.184+.132*mass.max())],peak_sample_step_m=float(abs(np.diff(sample,axis=0)).max()))
    assert max(pins)==0. and max(stretch)<1.e-8 and min(near)>.083
    root,rest,lateral,exposure,phi,index,node,*_=s.garden()
    for t in np.arange(25.225,28.475,1./24.):
        p,G=s.branch_grid(t)
        assert np.array_equal(p[:,0],root)
        attachment=np.max(np.abs(G[:,0].mean(1)-p[index,node]))
        assert attachment<1.e-8
        slip.append(p[:,-1]-root)
    swing=np.ptp(np.array(slip),axis=0)
    out['plants']=dict(root_drift_m=0.,tip_p50_exposed_m=float(np.median(np.linalg.norm(swing[exposure>.5],axis=1))),tip_p50_shelter_m=float(np.median(np.linalg.norm(swing[exposure<.2],axis=1))))
    assert np.linalg.norm(s.drop(s.FLIGHT)-s.HIT)<1.e-8
    assert not np.array_equal(s.rain_puddle(49.1),s.rain_puddle(49.2))
    out['rain']=dict(flight_s=s.FLIGHT,hit_m=s.HIT.tolist(),fall_height_m=s.SPILL[2]-s.PAVE,events=int(((s.events()+s.FLIGHT>=48.35)&(s.events()+s.FLIGHT<51.85)).sum()))
    out['meshes']={}
    for t in [25.226,26.61,27.829,48.37,49.71,50.92,51.07,57.8]:
        m=s.move_mesh(t);n=stats(m)
        s.move_mesh(t+.47)
        assert np.array_equal(s.move_mesh(t),m)
        out['meshes'][str(t)]=n
        assert n[1:]==[0,0],(t,n)
    out['yard_visibility']=sequence('yard',89.,92.5)
    out['gate_visibility']=sequence('gate',38.,41.25)
    out['drop_visibility']=sequence('drop',92.5,96.)
    out['limits']='CPU: frustum and tunnel clearance only. Other occlusion, final lighting, temporal aliasing and artistic quality must be reviewed in renderer.'
    out['runtime_s']=round(time.perf_counter()-st,2)
    return out
if __name__=='__main__':
    x=check()
    out=D/'qa_stage.json';out.write_text(json.dumps(x,indent=2),encoding='utf8')
    print(json.dumps({k:{q:r for q,r in v.items() if q!='samples'} if isinstance(v,dict) else v for k,v in x.items()},indent=1))
