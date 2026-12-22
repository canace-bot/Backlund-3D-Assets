"""QA against actual, read-only road triangles and paved ribbons; no renderer or film startup."""
from rig_evidence import *
import ground,bk_city,anatomy
from itertools import product
def surfaces():
    street=bk_city.city_mesh().reshape(-1,3,10)
    road=street[street[:,0,9]==19,:,:3].astype(float)
    depot=anatomy.Skin()
    class EndPave(Exception):pass
    class Stop:
        def box(self,*args):raise EndPave
    try:ground.pave(Stop(),None,depot)
    except EndPave:pass
    q=depot.packed().reshape(-1,3,10)
    kerb=q[q[:,0,9]==24,:,:3].astype(float)
    lamps=ground.remap(np.array([q[:2] for q in ground.old.L]))
    return road,kerb,lamps

def inside(c,t):
    lo=c.min(axis=0);hi=c.max(axis=0)
    q=t[np.all((t.max(axis=1)>=lo)&(t.min(axis=1)<=hi),axis=1)]
    hit=np.zeros(len(c),bool)
    for a,b,d in q:
        mat=np.linalg.inv(np.stack((b-a,d-a),axis=0))
        f=(c-a)@mat
        hit|=(f[:,0]>=-1e-9)&(f[:,1]>=-1e-9)&(f.sum(axis=1)<=1.+1e-9)
    return hit

def kerb_gap(c,t):
    lo=c.min(axis=0)-6;hi=c.max(axis=0)+6
    q=t[np.all((t.max(axis=1)>=lo)&(t.min(axis=1)<=hi),axis=1)]
    best=np.inf
    for i in range(3):
        for a,b in zip(q[:,i],q[:,(i+1)%3]):
            d=b-a
            if np.dot(d,d)<1.e-8:continue
            u=np.clip((c-a)@d/(d@d),0.,1.)
            best=min(best,np.linalg.norm(c-(a+u[:,None]*d),axis=1).min())
    return float(best)
def intersections(curves,tri):
    """Exact finite segment / triangle intersections, excluding the shared endpoint."""
    p=tri[:,0];a=tri[:,1]-p;b=tri[:,2]-p
    count=0
    for line in curves:
        # Restrict to segment bounding overlaps, then barycentric solve.
        start=line[:-1];stop=line[1:]
        lo=tri.min(axis=1);hi=tri.max(axis=1)
        pairs=np.all((np.maximum(start,stop)[:,None,:]>=lo)&(np.minimum(start,stop)[:,None,:]<=hi),axis=2)
        i,j=np.where(pairs)
        if not len(i):continue
        origin=start[i]-p[j];direction=stop[i]-start[i]
        h=np.cross(direction,b[j]);t=np.cross(origin,a[j])
        det=(h*a[j]).sum(axis=1)
        inv=np.divide(1.,det,out=np.zeros_like(det),where=np.abs(det)>1e-11)
        u=np.sum(origin*h,axis=1)*inv;v=np.sum(direction*t,axis=1)*inv
        advance=np.sum(b[j]*t,axis=1)*inv
        count+=int(((advance>1.e-7)&(advance<1.-1.e-7)&(u>=0.)&(v>=0.)&(u+v<=1.)).sum())
    return count
def verify(ts,index,road,curb,lamps):
    stances=[];wheels=[];footprint=[];ang=[];heights=[];ankle=[];sel=[];elbow=[];slack=[];touch=[]
    pitch=[];steer=[];watch=[];body_tests={}
    raw=[]
    for lod in (1,2):
        animal=B.horse(index*3%7,lod)
        raw.append(np.concatenate(animal.raw)[:,:3].reshape(-1,3,3).astype(float))
        body_tests[lod]=0
    for t in ts:
        P,R,speed,arc=B.traffic_pose(float(t))
        k=np.array([index]);pose=P[index];axis=R[index]
        path,yaw,station=r.wheel_paths(arc)
        stride=np.where(speed>7.,5.875,2.327);phase=(arc/stride+np.arange(80)*.6183)%1.
        lock=r.hoof_lock(k,P[k],R[k],phase[k],stride[k],station)
        skin,toe,planted,air,h,tilt,reach=r.landmarks(phase[k],stride[k],lock)
        q=r._hoof(toe,air,14,lock)
        floor=q[:,-2]@axis.T+pose
        stances.append(floor[planted[0]].reshape(-1,3));touch.append(planted[0])
        footprint.append(floor)
        team=r._team(phase[index],speed[index]>7.,h[0],tilt[0])
        off,rot,chest,turn,wrists=team
        for lod in (1,2):
            lines=r._reins(team,phase[index],lod)
            body_tests[lod]+=intersections([(line-off)@rot for line in lines],raw[lod-1])
        for side,(delta,wrist),line in zip((-1,1),wrists,lines):
            pivot=r._elbow(side)
            elbow.append(np.linalg.norm(delta+wrist@pivot-(chest+turn@pivot)))
            span=np.linalg.norm(np.diff(line,axis=0),axis=1).sum()
            slack.append(span-np.linalg.norm(line[-1]-line[0]))
            # Compare to exact visible ring, not its centre.
            pt=(line[-1]-off)@rot-np.array([3.58,side*.149,1.633])
            ankle.append(abs(np.linalg.norm(pt)-.052))
        zshaft=np.array([1.037,1.101])
        rel=(q[:,:, :,1]*np.array([-1,1,-1,1])[:,None,None])
        sel.append(float(np.min(.435-rel)))
        heights.append(np.array([q[:,:,:,2].min(axis=(1,2)),toe[0,:,2],q[:,:,:,2].max(axis=(1,2))]))
        rot=axis@r._yaws(yaw[index])
        center=W@axis.T+pose
        # Both edges and centre of all four tread bands. z = 0.
        patch=np.array([[0.,y,0.] for y in (-.024,0.,.024)])
        contact=patch@rot.transpose(0,2,1)+center[:,None,:]-np.array([0,0,1])[None,None,:]*W[:,None,2:3]
        wheels.append(contact.reshape(-1,3))
        ang.append(path[index]/W[:,2]);steer.append(yaw[index])
        if index==0:watch.append(B.Cam(t).eye)
    shoes=np.concatenate(stances)
    wheels=np.concatenate(wheels);footprint=np.array(footprint)
    swing=np.array(heights)
    def summary(p):
        xy=p[:,:2];hit=inside(xy,road[:,:,:2]);curb_hit=inside(xy,curb[:,:,:2])
        return dict(points=len(p),road_count=int(hit.sum()),curb_count=int(curb_hit.sum()),worst_abs_z_mm=mm(p[:,2]),kerb_min_m=kerb_gap(xy,curb[:,:,:2]))
    omega=np.diff(np.array(ang),axis=0)*24
    a=np.array(touch)
    hold=a[1:]&a[:-1]
    drift=np.linalg.norm(np.diff(footprint.astype('f4'),axis=0)[hold],axis=-1)
    fswing=swing[:,0,2:]
    maxf=np.unravel_index(fswing.argmax(),fswing.shape)
    f=int(maxf[0]);j=int(maxf[1])+2
    q=dict(index=index,
       gait_seconds=limits(ts),frames=len(ts),rolling_rad_s_per_wheel=[limits(x) for x in omega.T],
       complete_wheel_patch=summary(wheels),loaded_shoe_sole=summary(shoes),
       hoof_projected_over_street=summary(footprint.reshape(-1,3)*[1.,1.,0.]),
       stance_peak_over_float32_vertices_mm=mm(drift),
       max_fore_sole_minimum_m=float(np.max(swing[:,0,2:])),max_fore_sole_centre_m=float(np.max(swing[:,1,2:])),
       max_fore_coronet_m=float(np.max(swing[:,2,2:])),max_hind_sole_minimum_m=float(np.max(swing[:,0,:2])),
       highest_fore_lower_edge=dict(model_seconds=float(ts[f]),leg=j,sole_xyz_mean=footprint[f,j].mean(axis=0).tolist()),
       elbow_pivot_peak_error_mm=mm(elbow),rein_slack_m=limits(slack),bit_centreline_peak_error_mm=mm(ankle),
       bit_hoop_cross_section_radius_mm=9.,reins_vs_horse_body_centreline_intersections=body_tests,
       min_lateral_hoof_to_narrowest_shaft_center_m=float(min(sel)))
    if watch:
        E=np.array(watch)
        q['original_camera_to_nearest_lamp_xy_m']=float(np.linalg.norm(E[:,None,:2]-lamps,axis=2).min())
    print(q,flush=True)
    return q

def main():
    road,curb,lamps=surfaces()
    print('road',road.shape,limits(road[:,:,2]),'pavement',curb.shape,limits(curb[:,:,2]),flush=True)
    assert md(road[:,:,2])==0.
    a=verify(82.+np.arange(192)/24.,0,road,curb,lamps)
    b=verify((2944.+np.arange(96))/24.,55,road,curb,lamps)
    data=dict(source_hash=digest(),context='Road triangles from bk_city.city_mesh m19 with ground.pave raised ribbons m24, supplied by cadastre.mount. Comparing against generated positions in CPU memory. Existing wet shader changes normals and reflection; no vertex displacement for wet cobbles. Contact check uses original rendered frame centres only, not interval end. No GPU. Reins test against horse sweep shells, not every bridle strap or cloth.',
              road_height=limits(road[:,:,2]),kerb_height=limits(curb[:,:,2]),straight=a,bend=b)
    (here/'street_audit.json').write_text(json.dumps(data,indent=2),encoding='utf8')
    for seg in (a,b):
        assert seg['stance_peak_over_float32_vertices_mm']<.001
        assert max(seg['reins_vs_horse_body_centreline_intersections'].values())==0
        for key in ['complete_wheel_patch','loaded_shoe_sole','hoof_projected_over_street']:
            stat=seg[key]
            assert stat['points']==stat['road_count'] and stat['curb_count']==0 and stat['worst_abs_z_mm']<.001
if __name__=='__main__':main()

