"""Independent occupancy checks. Deliberately overbound; record uncertain boxes before calling pass."""
from check import *
import bk_bridle as move
import collections
def sample_ground():
    # 6.93m long conservative box: nose to tail + pads. 2.30m across. Trot depth: ground+0.028..2.89.
    output=[]
    for name,inst,tr in groups():
        for it,a in enumerate(inst+[tr]):
            if not len(a):continue
            if it==5:
                q=a[:,:3].reshape(-1,3,3);lo=q.min(axis=1);hi=q.max(axis=1)
                origin=.5*(lo+hi);span=.5*(hi-lo)
                axes=None
            else:
                origin=a[:,:3];axes=a[:,3:12].reshape(-1,3,3)*V([[.5,.5,.5],[1.,1.,1.],[1.,1.,.5],[1.,1.,.5],[1.,1.,1.]])[it][:,None]
                span=np.abs(axes).sum(axis=1);lo=origin-span;hi=origin+span
            ok=(hi[:,2]>.049)&(lo[:,2]<2.924)&(hi[:,1]>126.)&(lo[:,1]<890.)
            idx=np.where(ok)[0]
            if not len(idx):continue
            if axes is None:ax=span[idx,:,None]*np.eye(3)[None]
            else:ax=axes[idx]
            output.append((name,it,idx,origin[idx,:2].astype(float),ax[:,:,:2].astype(float),span[idx,:2].astype(float),q[idx,:,:2].astype(float) if it==5 else None))
    return output
def eval_lanes(ss):
    report=[]
    for L,K in move.lanes():
        u=np.column_stack([np.cos(L.psi),np.sin(L.psi)])*L.sign
        v=np.column_stack([-u[:,1],u[:,0]])
        P=L.pos+u*.49
        # local tangential padding and within-lane width include the 0.25 m interpolation step.
        forward=3.619;radius=1.135
        assert not np.any(np.diff(P[:,0])<0.)
        # Group using projected roadway samples, then test exact running-frame overlap + projected static primitive axes.
        flagged=[];count=0
        for name,it,idx,origin,ax,span,tri in ss:
            dx0,dy0=(origin-span).T;dx1,dy1=(origin+span).T
            miny=P[:,1].min();maxy=P[:,1].max()
            take=np.where((dy1>miny-4.25)&(dy0<maxy+4.25)&(dx1>P[0,0]-4.25)&(dx0<P[-1,0]+4.25))[0]
            if not len(take):continue
            begin=np.searchsorted(P[:,0],dx0[take]-4.11);end=np.searchsorted(P[:,0],dx1[take]+4.11)
            n=end-begin;j=take.repeat(n);i=np.arange(len(j))+(begin-n.cumsum()+n).repeat(n)
            sy=P[i,1];ok=(sy>dy0[j]-3.28)&(sy<dy1[j]+3.28)
            j=j[ok];i=i[ok]
            delta=origin[j]-P[i];a=ax[j]
            for D,H in ((v[i],radius),(u[i],forward)):
                h=np.abs((D*delta).sum(axis=1))-np.abs((a*D[:,None,:]).sum(axis=2)).sum(axis=1)
                ok=h<H
                if D.shape[0] and H==radius:permit=ok
                elif H==radius:permit=ok
                else:permit&=ok
            if not np.any(permit):continue
            ii,jj=i[permit],j[permit]
            for d in (0,1,2):
                if not len(ii):break
                axis=ax[jj,d];D=np.column_stack([axis[:,1],-axis[:,0]])
                h=np.abs((D*(origin[jj]-P[ii])).sum(axis=1))-np.abs((ax[jj]*D[:,None,:]).sum(axis=2)).sum(axis=1)
                limit=radius*np.abs((D*v[ii]).sum(axis=1))+forward*np.abs((D*u[ii]).sum(axis=1))
                keep=h<limit+.000001
                ii=ii[keep];jj=jj[keep]
            if not len(ii):continue
            if it==5:
                # Narrow phase against actual triangle XY, not the AABB of a diagonal curb stone.
                triAxis=tri[jj]-P[ii,None,:];edge=np.roll(triAxis,-1,axis=1)-triAxis
                normal=edge[:,:,[1,0]]*np.array([1.,-1.])
                tests=np.concatenate([normal,u[ii,None,:],v[ii,None,:]],axis=1)
                project=triAxis@tests.swapaxes(1,2)
                hull=radius*np.abs((v[ii,None,:]*tests).sum(axis=2))+forward*np.abs((u[ii,None,:]*tests).sum(axis=2))
                ok=np.all((project.min(axis=1)<=hull+.0000001)&(project.max(axis=1)>=-hull-.0000001),axis=1)
                ii=ii[ok];jj=jj[ok]
                if not len(jj):continue
            unique,k0=np.unique(jj,return_index=True);count+=len(unique)
            for k,z in zip(unique[:8],k0[:8]):
                flagged.append([name,it,int(idx[k]),origin[k].round(3).tolist(),span[k].round(3).tolist(),P[ii[z]].round(3).tolist()])
        report.append(dict(reference_row=float(L.y),direction=int(L.sign),count=len(K),length_m=round(L.length,3),min_nominal_kerb=round(float(L.clear),3),peak_angular_rate=round(float(np.max(np.abs(L.curv))),4),samples=len(P),candidate_bounds=count,examples=flagged))
        if count:print(L.y,L.sign,count,flagged[:2],flush=True)
    return report
def phases(secs=208):
    N=24*secs
    ts=np.arange(N)/24.
    dist,speed,allS=(np.array(q) for q in zip(*(move.timetable(float(t)) for t in ts)))
    border=np.full(80,np.inf)
    xy=np.zeros((N,80,2));cross=[]
    smallest=np.inf
    for line,indices in move.lanes():
        xy[:,indices]=line.pose(dist[:,indices])[...,:2]
        local=dist[:,indices]
        border[indices]=np.minimum(local,line.length-local).min(axis=0)
        nearest=np.sort(local,axis=1)
        smallest=min(smallest,float(np.diff(nearest,axis=1).min()))
    dxy=np.linalg.norm(np.diff(xy,axis=0),axis=2);wraps=dxy>40.
    uv=np.diff(allS,axis=0)
    resid=np.abs(dxy[~wraps]-uv[~wraps])
    calls=[]
    for t in (0.,49.2,82.,86.,89.96,179.958,207.958):
        p,d,v,s=move.traffic(t)
        calls.append(dict(t=t,xy_m=p[:,:2].round(4).tolist()))
    np.savez_compressed(PROJECT/'review'/'passage.npz',centres=xy.astype('f4'),frame_seconds=ts.astype('f4'),stations=dist.astype('f4'),speed=speed.astype('f4'))
    return dict(entry_clear_m=border.round(3).tolist(),worst_end_clear_m=float(border.min()),witnesses=calls,interval='0..'+str(secs)+' at 24 fps',frame_count=N,vehicle_count=80,poses=N*80,vehicles_moving_every_tick=int(np.all(dxy>.001,axis=0).sum()),wraps=int(wraps.sum()),nearest_same_lane_by_arc_m=smallest,maximum_step_error_mm_excluding_wrap=float(np.max(resid)*1000),rms_step_error_mm_excluding_wrap=float(np.sqrt((resid**2).mean())*1000))
if __name__=='__main__':
    stats=phases();print({k:v for k,v in stats.items() if k not in ("entry_clear_m","witnesses")},flush=True)
    data=eval_lanes(sample_ground());r=dict(phase=stats,scope='Coach body conservative 7.238 x 2.270 pad at +.49m, z=.049..2.924m, static OBB and triangle XY SAT checks only. No full physics, no pedestrians or other moving assets used as obstacles. No clip re-entry: linear timetable sampled from 0 to 208 seconds, step length error against integrated timetable within the finite session.',paths=data)
    (PROJECT/'review'/'traffic.json').write_text(json.dumps(r,indent=2),encoding='utf-8')
    print('Tested',sum(q['samples'] for q in data),sum(q['candidate_bounds'] for q in data),'flagged')
