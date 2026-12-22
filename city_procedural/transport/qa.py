"""Full 24Hz traffic, lane and ground-contact audit. Does not modify project scene."""
from bk_transit import *
def boxgap(p,lo,hi):
    return np.linalg.norm(np.maximum(np.maximum(p-hi,lo-p),0),axis=-1)
def main():
    times=np.arange(2880)/24.
    p,d,u,arc=[np.array(v) for v in zip(*(traffic(t) for t in times))]
    assert p.shape==(2880,80,3) and np.isfinite(p).all()
    # Every cab moves between every adjacent sampled pair (wraps measured as laps).
    assert np.all(np.abs(np.diff(p[:,:,0],axis=0))>.001)
    xr=p[:,:,0];yr=p[:,:,1]
    mingap=1e9
    for y in np.unique(yr[0]):
        xx=np.sort(xr[:,yr[0]==y],axis=1)
        if xx.shape[1]>1:mingap=min(mingap,np.diff(xx,axis=1).min())
    assert mingap>8.
    # Reserved streets and office.
    def incursion(y,x0,x1,a,b,skip=False):
        bad=(abs(yr-y)<3.) & (xr>x0)&(xr<x1)&(times[:,None]>=a)&(times[:,None]<=b)
        return int(bad[:,1 if skip else 0:].sum())
    zones=[incursion(247,-547,-372,82,90,True),incursion(247,-440,-352,40,46),incursion(264,70,320,46,54),incursion(330,302,470,62,68)]
    assert not any(zones),zones
    # Nearest distance to conservative cuboids bounding every moving vehicle.
    eyes=np.asarray([Cam(t).eye for t in times]);sign=np.stack((d,d,np.ones_like(d)),axis=-1)
    gaps=boxgap((eyes[:,None]-p)*sign,[-2.8,-1.12,-.01],[4.2,1.12,3.13])
    imn=np.unravel_index(gaps.argmin(),gaps.shape)
    shipgap=[];raildist=[];clear=[];railY=[]
    for t,eye in zip(times,eyes):
        pp,RR=train_pose(t)
        for c,r,lane in zip(pp,RR,[2.55,-2.55,2.55]):
            raildist.append(boxgap((eye-c)@r,[-61,-1.55,-.01],[5.17,1.55,4.58]))
            railY.append(abs(c[1]-rail(c[0])-lane))
        b,M,s,fold=voyage(t)
        shipgap.append(boxgap((eye-b)@M,[-18,-5.,-2.],[21.1,5.,12.91]))
        if min(abs(b[0]-x) for x in BRIDGES)<27.:
            # Folded wheelhouse top z5.74 + allowance for static lamp. Channel y margin at profile edge.
            clear.append(1.75-(b[2]+max(5.75,4.19+8.4*cos(1.51*fold),4.12+5.85*cos(.125+fold*(pi*.5-.132))+.702)))
    # Hero three-beat canter: compare planted hoof positions in world across time, not just elevations.
    use=(times>=82)&(times<90)
    phases=(arc[use,0]/5.875)%1.
    bones,_,mask=pose_legs(u[use,0],phases,np.full(len(phases),.5),2)
    hooves=bones[:,:,-1]+p[use,0,None,:]
    slip=np.linalg.norm(np.diff(hooves,axis=0),axis=-1)[mask[1:]&mask[:-1]]
    assert abs(hooves[:,:,2][mask]).max()<1.e-7 and slip.max()<1.e-6
    samples=[0.,8.,11.9,15.,16.6,17.5,18.63,20.8,21.33,23.9,24.8,26.,28.9,29.9,31.2,40.2,47.,50.,63.9,70.1,74.3,80.4,82.,85.,86.34,89.90,90.,93.,97.4,112.,119.]
    budget=[];bad=0
    for t in samples:
        sh,raw,fog=all_at(t)
        assert np.isfinite(raw).all() and np.isfinite(fog).all() and all(np.isfinite(a).all() for a in sh)
        budget.append([sum(map(len,sh)),len(raw)//3,len(fog)])
        bad+=int((np.linalg.norm(raw[:,3:6],axis=1)<.5).sum())
    stat=dict(duration_s=120,fps=24,positions_checked=2880,carriages_per_frame=80,
              horses_per_frame=80,rail_engines_per_frame=3,packet_steamers=1,
              minimum_same_lane_spacing_m=round(float(mingap),3),
              reserved_lane_center_invasions=zones,
              train_centerline_error_m=max(railY),folded_clearance_to_z1_75_m=round(min(clear),3),
              nearest_camera_to_carriage_box_m=round(float(gaps.min()),3),cab_time=round(float(times[imn[0]]),3),cab_index=int(imn[1]),
              nearest_camera_to_train_box_m=round(float(min(raildist)),3),nearest_camera_to_packet_box_m=round(float(min(shipgap)),3),
              planted_pairs_count=len(slip),plant_error_meter=float(slip.max()),ground_penetration_m=float(max(0.,-hooves[:,:,2].min())),
              fixed_instances=sum(map(len,viaduct()[0])),static_triangles=len(mesh())//3,
              budget_samples=len(samples),sampled_peaks_instances_faces_billboards=np.max(budget,axis=0).tolist(),zero_normal_corners=bad,
              method="Traffic and camera transforms at 24 Hz. Carriage/rail/ship clearance estimates are conservative oriented-box minima. Plant error for hero 82-90s; not a world-wide collision solver.")
    print(json.dumps(stat,indent=2))
    assert min(raildist)>.20 and min(shipgap)>.20 and min(clear)>.20 and gaps.min()>.20
    (TROOT/'transport_QA.json').write_text(json.dumps(stat,indent=2),encoding='utf-8')
    with (TROOT/'fleet.csv').open('w',encoding='utf-8-sig') as f:
        f.write('id,type,direction,paint,x_at_0,y_at_0,x_at_30,x_at_60,x_at_85,x_at_95,x_at_119\n')
        def numstr(v):return ','.join(f'{q:.4f}' for q in v)
        for j in range(80):
            f.write(f'B{j+1:02d},brougham,{"E" if d[0,j]>0 else "W"},{CAB_PAINT[j%7]},'+numstr([*p[0,j,:2],*[p[x*24,j,0] for x in [30,60,85,95,119]]])+'\n')
        for j in range(3):
            f.write(f'L{j+1:02d},locomotive,{"W" if j==1 else "E"},{LIV[j]},'+numstr([*train_pose(0.)[0][j,:2],*[train_pose(float(x))[0][j,0] for x in [30,60,85,95,119]]])+'\n')
        f.write('P01,paddle packet,E,29333b,'+numstr([*voyage(0.)[0][:2],*[voyage(float(x))[0][0] for x in [30,60,85,95,119]]])+'\n')
if __name__=='__main__':main()

