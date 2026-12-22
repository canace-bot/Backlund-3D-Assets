"""Visibility estimate for 16, 24-fps sampling. Strictly numeric, no GPU or shader."""
from occlude import *
from sky_return import compose
import bk_arch as arch,bk_sodela as palace
from itertools import product
def compact(f):
    s=arch.Shapes();m=arch.Mesh()
    if f!='palace':
        getattr(arch,f)(s,m);extra=m.pack()[:,:3]
    else:
        palace.fixed(s);extra=palace.mesh()[:,:3]
    corners=[];vol=[]
    for i,t in enumerate(s.freeze()):
        r=np.array([[.5]*3,[1.]*3,[1.,1.,.5],[1.,1.,.5],[1.]*3])[i]
        M=t[:,3:12].reshape(-1,3,3)*r[None,:,None]
        o=t[:,:3]
        corners.append((o[:,None,:]+np.array(list(product([-1.,1.],repeat=3)))@M).reshape(-1,3))
        big=np.linalg.norm(M.reshape(-1,9),axis=1)>1.34
        vol.append(np.c_[o[big],M.reshape(-1,9)[big],np.full(big.sum(),i)])
    pts=np.concatenate(corners+[extra])
    return np.concatenate(vol),np.unique(np.round(pts[pts[:,2]>77.],3),axis=0),extra
moon=norm(np.array([-.483,.871,.113]))
RM=2*np.arcsin(.05735/2) # outer edge of the antialiasing band
def lunar(c):
    ex=norm(np.cross(moon,[0.,0.,1.]));ey=np.cross(ex,moon)
    phi=np.arange(128)[:,None]*np.pi/64
    ring=moon*np.cos(RM)+np.sin(RM)*(np.cos(phi)*ex+np.sin(phi)*ey)
    xy=c.project(ring+c.eye)
    return xy
def body(c,spots):
    v=spots-c.eye
    den=np.linalg.norm(v,axis=1)
    co=(v*moon).sum(axis=1)/den
    return (np.arccos(np.clip(co.max(),-1.,1.))-RM)*c.fl*342
def cube(c):return np.array([c.r,c.u,c.z])
def fr(c,spots,idx):
    row=frame(c)
    dome=lunar(c)
    bridge=exposure(c)
    pivot=c.project(landmarks)
    assert np.max(abs(cube(c)@cube(c).T-np.eye(3)))<1.e-8
    return dict(frame=idx,t=idx/24,clock=c.t,eye=c.eye.tolist(),target=c.focus.tolist(),fl=c.fl,
        span_inside=row['deck'],ramp_inside=row['ramps'],span_base_px=342*row['margin'],
        deck51_inframe=bridge[0],deck51_unmasked=bridge[1],deck51_expected=bridge[2],
        south9_expected=bridge[3],north9_expected=bridge[4],
        mouth_centers=pivot[:2].tolist(),moon_radius_diameter_px=(dome[:,1].max()-dome[:,1].min())*342,
        clock_apex_px=body(c,np.array([[-380.,430.,116.34]])),
        clock_min_sampled_px=body(c,spots[0]),
        royal_min_sampled_px=body(c,spots[1]),cathedral_min_sampled_px=body(c,spots[2]))
def summary(rows):
    d={}
    for key in ('span_base_px','deck51_inframe','deck51_unmasked','deck51_expected','south9_expected','north9_expected','span_inside','ramp_inside','moon_radius_diameter_px','clock_apex_px','clock_min_sampled_px','royal_min_sampled_px','cathedral_min_sampled_px'):
        vals=np.array([r[key] for r in rows])
        d[key]={k:float(v) for k,v in zip(('minimum','average','end','min_time'),(vals.min(),np.mean(vals),vals[-1],rows[vals.argmin()]['t']))}
    d['whole_deck']=sum(r['span_inside']==1. for r in rows)
    d['sampled_both_mouths']=sum(min(r['south9_expected'],r['north9_expected'])>0 for r in rows)
    d['both_mouths_atleast_half']=sum(min(r['south9_expected'],r['north9_expected'])>=.5 for r in rows)
    return d
if __name__=='__main__':
    masks={};spots=[]
    for key in ('clockhouse','palace','cathedral'):
        V,S,T0=compact(key);masks[key]=V
        masks[key+'surf']=T0.reshape(-1,3,3)
        spots.append(S)
        print(key,len(V),len(S),S.max(axis=0),flush=True)
    np.savez_compressed(F/'distant.npz',**masks)
    original=[];proposal=[]
    for k in FF:
        k=int(k);c=base(k);b=compose(c,k)
        assert b.t==c.t and tuple(b.eye[:2])==tuple(c.eye[:2]) and np.array_equal(b.focus,c.focus)
        assert abs(np.linalg.norm(b.z)-1)<1e-8
        original.append(fr(c,spots,k));proposal.append(fr(b,spots,k))
    for tag,rows in [('axis01',original),('return',proposal)]:
        s=summary(rows)
        print(tag,json.dumps(s,indent=0,default=int))
        (F/(tag+'-data.json')).write_text(json.dumps({'summary':s,'frames':rows},default=int,separators=(',',':')))
