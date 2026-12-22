"""Carnegie Mellon ASF/AMC. Express each Vicon take in the show axes and SI units."""
from pathlib import Path
import re,sys
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'.support'))
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.interpolate import CubicSpline, CubicHermiteSpline
from scipy.ndimage import gaussian_filter1d

data=base/'assets'/'motion'
to_m=.0254/.45
def rotation(x):
    return Rotation.from_euler('xyz',x,degrees=True).as_matrix()

def read(take):
    asf=(data/(take[:2]+'.asf')).read_text('ascii')
    raw,hierarchy=asf.split(':hierarchy')
    parents={}
    for line in hierarchy.splitlines():
        names=line.split()
        if names:
            for child in names[1:]:parents[child]=names[0]
    motion={}
    for row in (data/(take+'.amc')).read_text('ascii').splitlines():
        if not row or not row[0].isalpha():continue
        name,*angles=row.split()
        motion.setdefault(name,[]).append([float(x) for x in angles])
    root=np.asarray(motion['root'])
    coordinates={'root':root[:,:3]*to_m}
    frames={'root':rotation(root[:,3:])}
    for chunk in re.findall(r'\bbegin\b(.*?)\bend\b',raw.split(':bonedata')[1],re.S):
        d={s[0]:s[1:] for line in chunk.splitlines() if (s:=line.split())}
        name=d['name'][0]
        axis=rotation(np.asarray(d['axis'][:3],float))
        pose=np.zeros((len(root),3))
        if 'dof' in d:pose[:,[['rx','ry','rz'].index(q) for q in d['dof']]]=motion[name]
        parent=parents[name]
        frames[name]=frames[parent]@axis@rotation(pose)@axis.T
        offset=to_m*float(d['length'][0])*np.array(d['direction'],float)
        coordinates[name]=coordinates[parent]+frames[name]@offset
    up=np.array([0,1.,0])
    course=root[-1,:3]-root[0,:3]
    course[1]=0
    course/=np.linalg.norm(course)
    stage=np.stack([course,np.cross(up,course),up],axis=1)
    return {k:gaussian_filter1d(v@stage,1.77,axis=0) for k,v in coordinates.items()}

# Capture windows were selected after inspecting the sagittal ankle trajectories.
# R heel strike, following R heel strike, L heel strike, following L heel strike.
windows={'07_01':(126,255,60,191),'07_04':(145,318,53,231),'08_01':(23,143,84,205),
         '35_01':(80,215,149,284),'81_05':(580,995,783,1180)}
N=240
u=np.linspace(0,1,N,endpoint=False)
def extract(take):
    xyz=read(take)
    start,stop,left,right=windows[take]
    H=(xyz['lhipjoint']+xyz['rhipjoint'])*.5
    L=xyz['lclavicle']
    R=xyz['rclavicle']
    shoulder=(L+R)*.5
    thorax=shoulder-H
    neck=xyz['head']-shoulder
    view=xyz['rhipjoint']-xyz['lhipjoint']
    def cycle(v,lo=start,hi=stop):
        segment=v[lo:hi+1].copy()
        segment-=np.linspace(0,segment[-1]-segment[0],len(segment))
        signal=CubicSpline(np.linspace(0,1,len(segment)),segment,bc_type='periodic')(u)
        signal=gaussian_filter1d(signal,4.41,mode='wrap')
        return signal-signal.mean()
    def angle(y,x):
        v=np.arctan2(y,x)
        return cycle(np.unwrap(v))
    tracks=[cycle(H[:,0]),cycle(H[:,1]),cycle(H[:,2]),
            angle(L[:,2]-R[:,2],L[:,1]-R[:,1]),angle(thorax[:,0],thorax[:,2]),
            angle(R[:,0]-L[:,0],L[:,1]-R[:,1]),angle(neck[:,0],neck[:,2]),
            angle(view[:,0],-view[:,1]),angle(-view[:,2],-view[:,1])]
    for side in ('r','l'):
        arm=xyz[side+'radius']-xyz[side+'clavicle']
        tracks.extend([cycle(arm[:,j]) for j in range(3)])
    result={'body':np.stack(tracks,axis=1),'phase':((left if left>start else right)-start)/(stop-start)}
    if take!='81_05':
        # In support the sole is constrained to the set. Swing height and toe rotation come
        # from the take. Express horizontal progress in units of the recorded stride.
        for side,lo,hi in [('r',start,stop),('l',left,right)]:
            idx=lo+(hi-lo)*u
            ankle=CubicSpline(np.arange(len(H)),xyz[side+'tibia'])(idx)
            foot=CubicSpline(np.arange(len(H)),xyz[side+'foot'])(idx)-ankle
            pitch=-np.arctan2(foot[:,2],np.linalg.norm(foot[:,:2],axis=1))
            pitch-=np.mean(pitch[32:73])
            pitch=np.clip(np.where(pitch>0,.771*pitch,.517*pitch),-.3,.958)
            pitch[27:82]*=.24
            pitch=gaussian_filter1d(pitch,3.7,mode='wrap')
            toe=np.where(pitch>=0,.184,-.077)
            base=.091*np.sin(pitch)+toe*(1-np.cos(pitch))
            x=ankle[:,0]-base
            begin=.586 if take!='07_04' else .619
            adv=(x-np.interp(begin,u,x))/(x[-1]-np.interp(begin,u,x))
            adv[u<begin]=0
            adv=np.clip(np.maximum.accumulate(adv),0,1)
            adv=gaussian_filter1d(adv,3.83,mode='nearest')
            clear=ankle[:,2]-np.mean(ankle[30:77,2])-toe*np.sin(pitch)-.091*(np.cos(pitch)-1)
            progress=np.clip((u-begin)/(1-begin),0,1)
            # Match the speed at both ends of the captured swing to a stationary contact.
            # Smooth the swing only. Filtering across a planted sole would introduce drift.
            a=begin+.091
            b=.901
            spl=CubicSpline(u,adv)
            launch=CubicHermiteSpline([begin,a],[0,spl(a)],[0,spl(a,1)])
            stop_at=CubicHermiteSpline([b,1],[spl(b),1],[spl(b,1),0])
            adv=np.where(u<a,launch(np.maximum(begin,u)),np.where(u>b,stop_at(u),adv))
            clearance=np.maximum(.036,clear)*np.sin(np.pi*progress)**1.44
            lat=cycle(xyz[side+'tibia'][:,1]-H[:,1],lo,hi)
            lat=(lat+.024*(1 if side=='l' else -1))*np.sin(np.pi*progress)**2
            result[side]=np.stack([adv,clearance,pitch,lat],axis=1)
    print(take,round(float(result['phase']),4),np.ptp(result['body'],axis=0).round(3))
    np.savez_compressed(data/(take+'.npz'),**result)
if __name__=='__main__':
    for name in windows:extract(name)
