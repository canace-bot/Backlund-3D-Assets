from bk_fx import *
from camera import Cam
from pathlib import Path
base=Path('fx_stage.py').read_text('utf-8-sig')
ts=np.arange(64.62,68,1/48)
eye=np.array([Cam(t).eye for t in ts]);av=[];offset={}
for i,rec in enumerate(FLOCK):
    birds=np.array([avian(t,rec) for t in ts]);factor=np.clip((ts-rec[4]-.039)/.786,0,1);factor=factor**2*(3.-2.*factor)
    cand=sorted([(a*.5,b*.5) for a in range(-5,6) for b in range(10)],key=lambda pair:pair[0]**2+pair[1]**2)
    best=-1e6
    for u,v in cand:
        trial=birds+factor[:,None]*V((0.,u,v))
        if np.any((trial[:,2]<17.75)&((trial[:,1]>336.74)|(trial[:,1]<323.22))):continue
        near=np.linalg.norm(trial-eye,axis=1).min()
        close=np.linalg.norm(np.array(av)-trial[None,:,:],axis=2).min() if av else 99.
        merit=min(near/2.55,close/.57)
        if merit>best:chosen=trial;cor=(u,v);best=merit
        if merit>=1.:break
    if cor!=(0.,0.):offset[rec[0]]=cor
    av.append(chosen)
print('Raven refinements',len(offset),'min distance',np.linalg.norm(np.stack(av)-eye[None,:,:],axis=2).min())
base=base.replace('def avian(t,rec):','OFFSETS='+repr(offset)+'\ndef avian(t,rec):')
base=base.replace('    x+=forward','    steer=smooth((d-.039)/.786)\n    l,r=OFFSETS.get(x,(0.,0.));y+=steer*l;z+=steer*r\n    x+=forward')
L=np.load('../layout/lots.npz')['lamps']
ys=np.unique(np.round(abs(L[(L[:,0]<-326)&(L[:,0]>-846)&(abs(L[:,1]-247.)<11.),1]-247.),3))
print('Surveyed West lamp offsets',ys[:10])
t=float(np.median(ys))
base=base.replace('    for l,r,y,edge,step in rows:', '    for l,r,y,edge,step in rows:')
base=base.replace('                choose(j,x,y+side,sg,direction)','''                if shot in (4,6,12,13):
                    # Walk either side of the iron lamp line, never through it.
                    side=sg*(WEST_GAS+(.828 if direction<.1 else -.833)+rng.uniform(-.081,.081))
                choose(j,x,y+side,sg,direction)'''.replace('WEST_GAS',str(t)))
base=base.replace('    for l,r,y,edge,step in rows:','    alt=Random(6322+shot)\n    for l,r,y,edge,step in rows:').replace('-.833)+rng.uniform(-.081,.081)','-.833)+alt.uniform(-.081,.081)')
base=base.replace('            xx=stride*(.25-.5*tauleg-.25+smooth(f)*.5)\n','')
base=base.replace('x+=.046*sin(5*pi*u+phase)*(.86+v*.56)+.074*v*sin(11*u+phase+v*.78)','x+=.055*sin(5*pi*u+phase)*(.44+v*.87)+.113*v*sin(11*u+phase+v*.78)')
base=base.replace('a[:,0]+=disp;a[:,1]+=.034*np.sin(phi*1.43)*v','a[:,0]+=disp+.069*v**1.6*np.sin(3.8*phi+.82*a[:,1]);a[:,1]+=.072*np.sin(phi*1.43)*v')
base=base.replace('a[:,2]+=.43*disp**2/np.maximum(.12,h*v)','a[:,2]+=.43*disp**2/np.maximum(.12,h*v)+.069*np.sin(1.24*phi+q)*v**1.5')
base=base.replace('tauleg=(beat+(sg<0)*.5)%1.','tauleg=(beat+(sg<0)*.5)%1.').replace('stride=v/(.76+.144*v)','stride=v/((.76+.144*v)*k*abs(cos(a))) if v else 0.')
compile(base,'bk_fx.py','exec')
Path('bk_fx.py').write_text(base,encoding='utf8')

