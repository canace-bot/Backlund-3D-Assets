"""Diagnostic only: no changes to Cam, no scene hooks or rendering. Source shot 34."""
from rig_evidence import *
from math import sin,cos,pi
from copy import copy
from itertools import product
from PIL import Image, ImageDraw
FIT=np.array([.49,0.,1.558]);HALF=np.array([3.619,1.17,1.562])
angles=np.array(list(product([-1.,0.,1.],[-1.,0.,1.])))
edges=np.array([(x,y) for a in np.linspace(-1.,1.,41) for x,y in ((a,-1),(-1,a),(a,1),(1,a))])
# Windows on the original clock, not cut seconds.
OPTIONS={
    'whole':(3.53,1.06,.445,.0,1.416,.605),
    'tread':(3.46,.535,-.374,.0,.934,.867),
    'high':(3.54,2.46,.45,.0,1.323,.594)}
def smooth(q):
    u=max(0.,min(1.,q));return u*u*u*(10.+u*(-15.+6.*u))
def candidate(t,source,P,mode):
    cam=copy(source)
    if mode=='old':return cam
    w=smooth((t-83.4)/1.86)*smooth((89.6-t)/1.86)
    y,z,x1,y1,z1,f=OPTIONS[mode]
    dest=P+np.array([source.eye[0]-P[0],y,z])
    cam.eye=source.eye*(1-w)+w*dest
    cam.eye[1]=P[1]+y
    cam.eye[0]-=.28*w*(source.eye[0]-P[0])
    cam.focus=source.focus*(1-w)+w*(P+np.array([x1,y1,z1]))
    cam.fl=source.fl*(1-w)+w*f
    # Retain the existing roll, update the local basis after the eye move.
    right=B.norm(np.cross([0.,0.,1.],source.z))
    roll=np.arctan2(source.r@np.cross(source.z,right),source.r@right)
    cam.z=B.norm(cam.eye-cam.focus)
    R=B.norm(np.cross([0.,0.,1.],cam.z));U=np.cross(cam.z,R)
    cam.r=R*cos(roll)+U*sin(roll);cam.u=U*cos(roll)-R*sin(roll)
    return cam
def rays(cam,xy):
    return -cam.z+xy[:,0:1]*cam.r*(8./9./cam.fl)+xy[:,1:2]*cam.u*(.5/cam.fl)
def signed(q):
    s=np.abs(q)-HALF
    return np.linalg.norm(np.maximum(s,0.),axis=-1)+np.minimum(s.max(axis=-1),0.)
def occ(origin,directions,near,far):
    # Test another vehicle in front of the eye. Projections behind the lens cannot trip this.
    dirs=np.where(np.abs(directions)>1e-11,directions,1e-11)
    u=(-HALF-origin[:,None,:])/dirs;v=(HALF-origin[:,None,:])/dirs
    start=np.maximum(np.min([u,v],axis=0).max(axis=-1),near)
    end=np.minimum(np.max([u,v],axis=0).min(axis=-1),far)
    return np.where(start<=end,start,np.inf)
def probes(rig):
    # Corners of cabin roof / side steps, driver, wrist, hat, toe, contacting tyres.
    skin,toe,stance,air,b,t,_=r.landmarks(np.array([rig]),5.875)
    q=r._hoof(toe,air,14).reshape(4,8,14,3)
    team=r._team(rig,True,b[0],t[0]);off,rot,h,lean,wrists=team
    pts=np.array([[-2.62,.73,.9],[-2.62,.73,2.61],[-2.62,-.73,2.61],[-.63,.6,3.046],
        [-.63,-.6,3.046],[.01,.82,2.66],[.01,-.82,2.66],[.5,.8,.72],[.5,-.8,.72],
        h+lean@[.133,0,2.801],off+rot@[3.321,.147,2.256],off+rot@[3.75,0.,1.559],
        *(a+b@r._grip(side) for (a,b),side in zip(wrists,(-1,1)))])
    tire=np.stack((W[:,0],W[:,1],W[:,0]*0.),axis=-1)
    return np.vstack((tire,pts,q[:,-2,:,:].reshape(-1,3),skin.reshape(-1,3)))
def run():
    data={k:[] for k in ['old',*OPTIONS]}
    for f in range(192):
        t=82+f/24.
        base=B.Cam(t)
        P,R,v,arc=B.traffic_pose(t)
        body=probes((arc[0]/5.875)%1.)@R[0].T+P[0]
        for mode,dump in data.items():
            cam=candidate(t,base,P[0],mode)
            eye_loc=np.einsum('ni,nij->nj',cam.eye-P,R)-FIT
            dist=signed(eye_loc);j=int(np.argmin(dist))
            dirs=rays(cam,angles)*cam.near
            q=eye_loc[:,None,:]+np.einsum('ki,nij->nkj',dirs,R)
            near=signed(q)
            # A ball about the optical centre bounds every point on the entire near plane.
            bound=dist.min()-np.linalg.norm(dirs,axis=1).max()
            inrange=np.where((dist<14.)&(np.arange(80)!=0))[0]
            e0=e1=0
            if len(inrange):
                side=occ(eye_loc[inrange],np.einsum('ki,nij->nkj',rays(cam,edges),R[inrange]),cam.near,9.)
                e0=int(np.isfinite(side).any(axis=0).sum())
                targets=np.einsum('ki,nij->nkj',body-cam.eye,R[inrange])
                blocked=occ(eye_loc[inrange],targets,.0001,1.)
                e1=int(np.isfinite(blocked).any(axis=0).sum())
            uv=cam.project(body);inside=(uv.min(axis=1)>.015)&(uv.max(axis=1)<.985)
            dump.append(dict(f=f,t=t+70.,slot=j,eye_gap=float(dist.min()),near_gap=float(near.min()),
                             conservative_gap=float(bound),edge_rays=e0,blocked=e1,contact_count=int(inside[:4].sum()),
                             in_view=int(inside.sum()),n=len(inside),eye=cam.eye.tolist(),focus=cam.focus.tolist(),
                             fl=float(cam.fl),v4_local=(eye_loc[4]+FIT).tolist(),
                             contacts=uv[:4].round(4).tolist(),bounds=[uv.min(axis=0).tolist(),uv.max(axis=0).tolist()]))
    return data
def report(data):
    summary={}
    for mode,v in data.items():
        cross=[a for a in v if abs(a['t']-156.5)<=.8]
        values=lambda key,u=v:np.array([q[key] for q in u])
        summary[mode]=dict(n=len(v),min_eye_gap_m=float(values('eye_gap').min()),min_near_gap_m=float(values('near_gap').min()),
                continuous_nearplane_lower_bound_m=float(values('conservative_gap').min()),
                inside_any_obb_source_frames=values('f')[values('eye_gap')<0].tolist(),
                interior_frametimes=values('t')[values('eye_gap')<0].tolist(),
                through_vehicle_any_hero_ray_frames=values('f')[values('blocked')>0].tolist(),
                through_vehicle_any_edge_ray_frames=values('f')[values('edge_rays')>0].tolist(),
                cross_min_in_field=int(values('in_view',cross).min()),samples_per_pose=v[0]['n'],
                cross_min_contacts_in_field=int(values('contact_count',cross).min()),
                cross_partial_edge_frames=int((values('edge_rays',cross)>0).sum()),
                cross_blocked_frames=int((values('blocked',cross)>0).sum()),at_frame108=v[108])
        print(mode,{k:v for k,v in summary[mode].items() if k not in ('at_frame108','interior_frametimes')},flush=True)
        print('first crossing',v[15]['slot'],v[15]['eye_gap'],v[15]['eye'])
    return summary
if __name__=='__main__':
    data=run();s=report(data)
    out=dict(method='CPU only. Carry the original roll and reduce central x advance by 28 percent. Against all 80 vehicle padded OBBs: x[-3.129,4.109], y +/-1.170, z[-.004,3.120], incl. lamp/driver/wrist and folded hoof allowances. Entire near-plane enclosed by sphere; edge probes 41 per side out to depth 9 m plus 122 targeted hero rays per frame. Static/pedestrian geometry not covered. Frame offsets local to p34, times editorial. Fallback options ONLY, never installed.',
             proposed=OPTIONS,summary=s,rows=data)
    (here/'wet_cameras.json').write_text(json.dumps(out,indent=1),encoding='utf8')

