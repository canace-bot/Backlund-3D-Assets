"""CPU kinematic and packed-mesh audit. No GPU context, registration, imports of film runner, or outside writes."""
from pathlib import Path
import sys,os,time,ctypes,json
here=Path(__file__).resolve().parent
root=here.parent
if os.name=='nt':ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
for name in ('MKL_NUM_THREADS','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[name]='1'
sys.path[:0]=[str(p) for p in (root/'planning',root.parent/'edit',root.parent/'transport',here)]
import coal
import bk_bridle as B
import bk_rig_stage as r
import numpy as np

W=np.array(r.WHEELS)
def md(x):return float(np.max(np.abs(x)))
def limits(x):return [float(np.min(x)),float(np.max(x))]
def mm(x):return float(1000.*np.max(np.abs(x)))
def digest():
    import hashlib
    return hashlib.sha256((here/'bk_rig_stage.py').read_bytes()).hexdigest()
def reference():
    old=np.load(root/'review'/'passage.npz')
    t=np.arange(len(old['frame_seconds']))/24.
    ds,sp,arc=map(np.array,zip(*(B.timetable(float(a)) for a in t)))
    p=np.zeros((len(ds),80,2));max_k=(-1,None)
    for L,ix in B.lanes():
        p[:,ix]=L.pose(ds[:,ix])[...,:2]
        k=np.abs(np.interp(ds[:,ix],L.s,L.curv))
        val=float(k.max())
        if val>max_k[0]:
            i,j=np.unravel_index(np.argmax(k),k.shape)
            max_k=(val,(int(ix[j]),int(i),float(L.y),float(L.sign)))
    step=np.linalg.norm(np.diff(p,axis=0),axis=2)
    q=dict(seconds=len(t)/24,vehicles=len(sp[0]),frame_count=len(sp),poses=sp.size,
           centre_max_difference_to_float32_ledger_mm=mm(p.astype('f4')-old['centres']),
           all_moving=int(np.all(step>.001,axis=0).sum()),
           actual_arc_vs_chord_peak_mm=mm(np.diff(arc,axis=0)-step),speed_change=md(sp.astype('f4')-old['speed']),
           sharpest_curve_per_m=max_k[0])
    print('audit centres',q,flush=True)
    return q,max_k[1]
def raw_assembly(t,mid=False):
    cam=B.Cam(t)
    if mid:cam.eye=B.traffic_pose(t)[0][0]+np.array([-9.,38.,5.4])
    a=B.Assembly();r.coaches(a,t,cam);sh,tri,sm=a.finish()
    finite=all(np.all(np.isfinite(k)) for k in sh+[tri,sm])
    return dict(t=float(t),eye_distance_to_cab_m=float(np.linalg.norm(B.traffic_pose(t)[0][0]-cam.eye)),
                triangles=len(tri)//3,packed_primitives=sum(map(len,sh)),low_vertex_z_m=float(tri[:,2].min()),
                finite=bool(finite),min_normal_mag=float(np.linalg.norm(tri[:,3:6],axis=-1).min()))
def joints():
    ans=[]
    for stride in [2.327,5.875]:
        phase=np.arange(1440)/1440.
        skin,toe,planted,air,bounce,tilt,reach=r.landmarks(phase,stride)
        legs=r._loft(skin.reshape(-1,12,3),r._RADII,14)
        hoof=r._hoof(toe,air,14).reshape(len(phase),4,8,14,3)
        bones=skin[:,:,[0,3,6,9],:]
        length=np.linalg.norm(np.diff(bones[:,:,:,[0,2]],axis=2),axis=-1)
        top=(legs[:,-1].mean(axis=1)-hoof[:,:,0,:,:].mean(axis=2).reshape(-1,3))
        r._seam(legs,hoof.reshape(-1,8,14,3))
        seal=mm(legs[:,-1]-hoof[:,:,0,:,:].reshape(-1,14,3))
        def sep(a,b):
            q=(a[:,:,None,:]-b[:,None,:,:])
            return np.linalg.norm(q,axis=-1).min(axis=(1,2))
        leg=skin.reshape(-1,4,12,3)
        report=dict(stride_m=stride,max_reach_ratio=md(reach),sagittal_length_peak_error_mm=mm(length-r.BONES),
             min_skin_z_m=float(legs[:,:, :,2].min()),minimum_shoe_z_m=float(hoof[...,2].min()),
             maximum_swing_height_m=float(toe[...,2].max()),
             same_side_centreline_min_m=float(min(sep(leg[:,0],leg[:,2]).min(),sep(leg[:,1],leg[:,3]).min())),
             ankle_to_hoof_top_centres_mm=mm(np.linalg.norm(top,axis=1)),shared_coronet_seam_peak_mm=seal)
        print('skeleton',report,flush=True)
        ans.append(report)
    return ans
def sequence(ts,idx,hero):
    k=np.asarray([idx])
    state=[];trail=[];all_world=[];all_old=[];shape=[];step=[];touch=[];wheel=[];points=[];cb=[];shoe=[];pitch=[]
    oldclear=[];contact=[];axles=[];yaw_angles=[];spray=[];original=[];endpoints=[];lockmag=[];guard=[];grip=[];balance=[]
    static=np.stack([r._band(radius,2).bake()[1][:,:3] for radius in W[:,2]])
    raw=[B.roadwheel(radius,2).bake()[1][:,:3] for radius in W[:,2]]
    for t in ts:
        P,R,v,arc=B.traffic_pose(float(t));Q=P[k];U=R[k]
        stride=np.where(v>7.,5.875,2.327);phase=(arc/stride+np.arange(80)*.6183)%1.
        a,yaw,station=r.wheel_paths(arc)
        stamp=r.hoof_lock(k,Q,U,phase[k],stride[k],station)
        skin,toe,planted,air,bounce,tilt,reach=r.landmarks(phase[k],stride[k],stamp)
        bare=r.landmarks(phase[k],stride[k])[1]
        base=R[idx];pos=P[idx]
        world=lambda values:values@base.T+pos
        sole=r._hoof(toe,air,14,stamp)
        all_world.append(world(toe[0]));all_old.append(world(bare[0]))
        shoe.append(world(sole[:,-2,:,:]));touch.append(planted[0]);lockmag.append(stamp.max())
        shape.append(reach[0]);step.append(v[idx]);state.append(pos);trail.append(arc[idx])
        wheel.append(a[idx]);points.append(world(W))
        turn=base@r._yaws(yaw[idx])
        rotate=turn@r._spins(a[idx]/W[:,2])
        # Compare old facets to new total rolling surface in carriage space.
        oldclear.append([float(np.min(tire@spin[2])+radius) for tire,spin,radius in zip(raw,rotate,W[:,2])])
        contact.append(np.min(np.einsum('wvi,wi->wv',static,turn[:,2,:]),axis=1)+W[:,2])
        axles.append(rotate[:,:,1]);yaw_angles.append(yaw[idx])
        team=r._team(phase[idx],v[idx]>7.,bounce[0],tilt[0])
        offset,rot,chest,lean,wrists=team
        balance.append(chest+lean@r._SEAT-r._SEAT)
        for side,line,(shift,hand) in zip((-1,1),r._reins(team,phase[idx],2),wrists):
            endpoints.append(np.linalg.norm(line[0]-shift-hand@r._grip(side)))
            endpoints.append(np.linalg.norm(line[-1]-offset-rot@r._bit(side)))
            grip.append(line[0])
            # Glove: ellipsoidal glove radius. Rein must exit it in the first short segment.
            c=np.array([.556,side*.207,2.101])
            local=((line-shift)@hand-c)@B.yrot(-.29)
            el=np.linalg.norm(local/np.array([.088,.070,.067]),axis=-1)
            guard.append([el[0],el[1:].min()])
        if hero:
            a=B.Assembly();b=B.Assembly()
            r._spray(a,float(t),pos,base);B.wheel_spray(b,float(t))
            assert list(map(len,a.raw))==list(map(len,b.raw))
            if len(a.raw):spray.append(np.concatenate(a.raw)[:,2]);original.append(np.concatenate(b.raw)[:,2])

    mask=np.array(touch)[:-1]&np.array(touch)[1:]
    d=lambda x:np.linalg.norm(np.diff(np.array(x),axis=0),axis=-1)
    stats=lambda x:[float(np.median(d(x)[mask])*1000),mm(d(x)[mask])]
    wp=np.array(wheel);world_dist=d(points);actual=np.diff(wp,axis=0)
    old=np.diff(np.array(trail),axis=0)[:,None];grip=np.array(grip).reshape(-1,2,3)
    cp=np.array(state)
    facts=dict(vehicle=int(idx),start=float(ts[0]),through_boundary=float(ts[-1]),frames_before_boundary=len(ts)-1,
        speed_m_s=limits(step),centre_start=cp[0].tolist(),centre_end=cp[-1].tolist(),
        centre_arc_travel_m=trail[-1]-trail[0],peak_relative_steer_deg=float(md(yaw_angles)*180/np.pi),
        wheel_paths_m=(wp[-1]-wp[0]).tolist(),wheel_turns=((wp[-1]-wp[0])/(2*np.pi*W[:,2])).tolist(),
        inner_outer_peak_speed_split_m_s=float(np.max(np.abs(actual[:,::2]-actual[:,1::2]))*24.),
        common_distance_vs_wheel_chord_peak_mm_per_frame=mm(world_dist-old),
        own_distance_vs_wheel_chord_peak_mm_per_frame=mm(world_dist-actual),
        side_axis_vertical_error=md(np.array(axles)[:,:,2]),
        angular_sign_no_reverse=bool(np.all(actual>0)),
        original_facet_max_gap_mm=mm(oldclear),band_max_gap_mm=mm(contact),
        planted_adjacent_pairs=int(mask.sum()),unlocked_pin_median_and_worst_mm=stats(all_old),
        planted_pin_median_and_worst_mm=stats(all_world),
        planted_full_sole_median_and_worst_mm=stats(shoe),
        reach_max=md(shape),rein_endpoint_error_mm=mm(endpoints),driver_seat_shift_mm=mm(balance),
        glove_grip_relative_radii=limits(np.array(guard)[:,0]),next_rein_point_min_glove_radii=float(np.array(guard)[:,1].min()),
        glove_motion_range_mm=(np.ptp(grip,axis=0)*1000).tolist())
    if hero:
        z=np.concatenate(spray);oldz=np.concatenate(original)
        facts.update(spray_old_max_height_m=float(oldz.max()),spray_new_max_height_m=float(z.max()),
                     spray_new_p95_m=float(np.percentile(z,95)),spray_particle_count_unchanged=True)
    print('sequence',facts,flush=True)
    return facts
def main():
    q,corner=reference()
    joints_qa=joints()
    a=sequence(82.+np.arange(193)/24.,0,True)
    idx,f,y,sign=corner
    c=sequence(np.arange(max(f-48,0),min(f+49,4992))/24.,idx,False)
    c.update(lane_nominal_y=y,direction_sign=sign,time_peak=f/24.)
    packed=[raw_assembly(t) for t in (82.,85.,86.,87.125,89.+23/24.)]+[raw_assembly(86.,True)]
    print('packed',packed,flush=True)
    report=dict(source_hash=digest(),context='CPU. Stage isolated; no rendering, no integration. Source 82..90 = cut 152..160 at 24 Hz. Half-open clip, pure end boundary also sampled. Last packed camera is mid-range diagnostic.',
       method='Wheel paths measured against independent 24 Hz centre-offset chords; axle orientation measured independently of tyre phase. Shoe slip uses every sole vertex, measured only over consecutive loaded frames. Unlocked comparison is new rig without curve compensation; original 44-facet tyre measured against full nominal radius. Lane floor equals geometry z=0; shader relief, occlusion and shutter blur not simulated.',
       wheel_order='rear -y, rear +y, front -y, front +y; metres relative to vehicle body',
       radii_and_offsets=W.tolist(),traffic=q,skeleton=joints_qa,straight=a,curve=c,packed=packed,
       limits='One actual chase and the tightest sampled curve; lane-centre ledger checks do not prove clearance from every actor. Far LOD >111 m keeps simple baseline legs. No softened road displacement or tyre deformation test.')
    (here/'rig_contact.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    assert q['centre_max_difference_to_float32_ledger_mm']==q['speed_change']==0 and q['all_moving']==80
    assert all(s['shared_coronet_seam_peak_mm']<1.e-4 and s['ankle_to_hoof_top_centres_mm']<1.e-4 for s in joints_qa)
    for s in (a,c):
        assert s['reach_max']<1 and s['planted_full_sole_median_and_worst_mm'][1]<1.e-4 and s['band_max_gap_mm']<1.e-3
        assert s['angular_sign_no_reverse'] and s['side_axis_vertical_error']<1.e-6
        assert md(np.asarray(s['glove_grip_relative_radii'])-1.)<1.e-6 and s['next_rein_point_min_glove_radii']>1. and s['rein_endpoint_error_mm']<1.e-4
    assert all(s['finite'] and s['low_vertex_z_m']>=-1.e-6 for s in packed)
if __name__=='__main__':main()

