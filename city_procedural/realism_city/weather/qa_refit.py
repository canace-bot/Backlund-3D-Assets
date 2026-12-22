"""CPU only. Front-facing visibility is a geometric upper bound, never a rendered proof."""
from pathlib import Path
import os,sys
for v in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[v]='1'
D=Path(__file__).resolve().parent;R=D.parent
sys.path[:0]=[str(D),str(R),str(R.parent/'edit')]
import numpy as np, json, time
import draught_refit as s
import hashlib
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
def water():
    from occlusion_stage import intersects
    allstat=[np.concatenate([base,extra]) for base,extra in zip(s.kept()[0],s.anchors())]
    surface=s.mesh()
    in_frame=clear=beads=eye_clear=0
    traces=[];dev=[];peak=0.;min_nz=1.
    def visibility(c,pt):
        x=c.project(pt)
        vis=((x>=0.)&(x<=1.)).all() and ((pt-c.eye)@(-c.z)>.08)
        return bool(vis),bool(vis and not intersects(c.eye,pt,allstat,surface))
    for f in range(int(92.5*FR),96*FR):
        c=camera_at(f);t=float(c.t)
        enabled,ok=visibility(c,s.HIT)
        in_frame+=int(enabled);clear+=int(ok)
        this=0;seen=0
        for delay in t-s.events():
            if not 0.<=delay<s.FLIGHT:continue
            pt=s.drop(delay)
            active,visible=visibility(c,pt)
            this+=int(active);seen+=int(visible)
            assert pt[2]>s.PAVE
        beads+=this;eye_clear+=seen
        P=s.rain_puddle(t)
        assert stats(P)[1:]==[0,0]
        min_nz=min(min_nz,float(P[:,5].min()))
        assert (P[:,9]==13.).any() and (P[:,9]==19.).any()
        peak=max(peak,float(P[:,2].max()-s.PAVE))
        dev.append(float(P[:,2].min()))
        traces.append([round(f/FR,4),int(enabled),int(ok),this,seen])
    impacts=[]
    for hit in s.events()+s.FLIGHT+44.15:
        if not 92.5<=hit<96.:continue
        c=camera_at(round(hit*FR))
        x,y=c.project(s.HIT)
        test=visibility(c,s.HIT)
        impacts.append([round(float(hit),4),int(round(x*896)),int(round((1.-y)*504)),*test])
    assert min_nz>.45
    assert min(dev)<.134 and peak<.007
    assert in_frame==clear and sum(x[-1] for x in impacts)==7
    return dict(hit_in_frame_frames=in_frame,hit_clear_east_frames=clear,drop_frustum_samples=beads,
        drop_clear_east_samples=eye_clear,impact_s_x_y_inFrame_clear=impacts,normal_min_z=min_nz,crest_over_pool_m=peak,
        wet_margin_min_z_m=min(dev),fall_origin_m=s.SPILL.tolist(),same_ground_m=s.HIT.tolist(),
        samples_edit_inFrame_clear_beads_clear=traces)
def physical():
    tlist=np.linspace(48.05,51.85,122)
    g=np.array([s.cloth_grid(t)[0] for t in tlist])
    q=g[...,0].reshape(len(tlist),4,12,-1)
    gaps=q[:,:,1:].min(-1)-q[:,:,:-1].max(-1)
    side=min(q.min()-141.85,161.15-q.max())
    weft=np.diff(g,axis=3);pw=np.linalg.norm(weft,axis=-1)
    ratio=np.ptp(pw,axis=0)/pw.mean(0)
    assert weft[...,0].min()>0. and ratio.max()<.01 and gaps.min()>.18
    roots,rest,lat,exposure,*_=s.garden()
    x,y,z=(roots[exposure>.5]-s.H).T
    margin=np.array([.2945-np.abs(abs(x)-4.486),3.88-np.abs(y+17.981),.786-z])
    assert margin.min()>.0095
    r=roots[exposure<.2]-s.H
    pots=.222-np.hypot(abs(r[:,0])-3.431,r[:,1]+1.317)
    assert (pots>.016).all() and (r[:,2]<1.983).all()
    fixed=s.kept()[0][0]
    secured=0
    for k in range(4):
        r=s.ropes(k,np.array([.0,1.]))
        for idx,sign in enumerate((-1.,1.)):
            anchor=np.array([s.E[0]+sign*9.647,r[idx,1],7.181 if k%2 else 6.107])
            A=fixed[:,3:12].reshape(-1,3,3)
            lengths=np.linalg.norm(A,axis=-1)
            delta=np.einsum('nic,nc->ni',A,anchor-fixed[:,:3])/np.maximum(1.e-8,lengths)
            inside=(abs(delta)<=.5*lengths+1.e-4).all(axis=1)
            secured+=int(inside.any())
    assert secured==8
    return dict(samples=len(tlist),anchored_posts=secured,root_inside_boxwood_min_m=float(margin.min()),
        pot_radial_clearance_min_m=float(pots.min()),gap_full_silhouette_min_m=float(gaps.min()),side_rail_min_m=float(side),
        weft_ptp_over_mean_p50_p99_max_pct=(np.percentile(ratio,[50,99,100])*100).tolist(),
        folded_back_edges=int((weft[...,0]<=0.).sum()),static_mesh=stats(s.mesh()),gutter=stats(s.gutter()))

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
    out['source_sha256']=hashlib.sha256(Path(s.__file__).read_bytes()).hexdigest()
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
    out['physical']=physical()
    out['water']=water()
    out['limits']='CPU only: visibility is via frustum and tunnel approximation; ray-tested rain and splash against kept static East geometry + new gutter and static supports only. No cinematic lighting, temporal AA or full-scene occlusion evaluated.'
    out['runtime_s']=round(time.perf_counter()-st,2)
    return out
if __name__=='__main__':
    x=check()
    out=D/'qa_refit.json';out.write_text(json.dumps(x,indent=2),encoding='utf8')
    print(json.dumps({k:{q:r for q,r in v.items() if not q.startswith('samples')} if isinstance(v,dict) else v for k,v in x.items()},indent=1))
