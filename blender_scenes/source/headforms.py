"""Fit the head and upper neck of the CC0 MPFB hm08 mesh to the Iron Gate and Exchange casts."""
from pathlib import Path
import numpy as np
folder=Path(__file__).resolve().parents[1]/'assets/hm08'
points=[]
groups={}
for line in (folder/'base.obj').read_text().splitlines():
    if line.startswith('v '):points.append(line.split()[1:4])
    if line.startswith('g '):key=line[2:]
    if line.startswith('f '):groups.setdefault(key,[]).append([int(i.split('/')[0])-1 for i in line.split()[1:]])
points=np.array(points,float)
body=np.array(groups['body'])
# Age blend, width, depth, nose bridge, cheek folds.
portraits={'Door attendant':(.41,1.056,1.,.62,.83),'Hansom driver':(.53,.989,1.031,.43,.84),
    'Tally clerk':(.31,1.012,.998,.89,.64),'Newsboy':(.054,.992,.968,.191,.21),
    'Iron Gate customer':(.365,.974,1.01,.63,.44),'Barman':(.46,1.09,.972,.15,.86),
    'On her way home':(0,.992,.985,.119,.04),
    'Cabman':(.43,.978,1.015,.719,.78),'Solicitor':(.182,1.038,.973,.427,.69),
    'Partner':(.49,1.019,1.024,.38,.78),'Broker':(.39,.995,1.045,.591,.43),
    'Accountant':(.24,1.02,.968,.541,.49),'Clerk':(.117,.976,1.007,.34,.32),
    'Client':(0,1.032,.972,.35,.17),'Mistress':(0,.981,1.013,.191,.345),
    'Ladies maid':(0,1.046,.932,.238,.03),'Leaving client':(0,.962,.947,.322,.31),
    'Entering bank':(.522,1.014,.984,.665,.48),'Commissionaire':(.478,1.028,1.,.851,.28)}
for person,(age,width,depth,nose,laugh) in portraits.items():
    v=points.copy()
    sex='female' if person in ('On her way home','Client','Mistress','Ladies maid','Leaving client') else 'male'
    for target,w in [(f'caucasian-{sex}-young',1-age),('caucasian-male-old',age),('head-age-incr',age),
                     ('nose-curve-convex',nose),('mouth-laugh-lines-in',laugh)]:
        delta=np.loadtxt(folder/(target+'.target.gz'))
        v[delta[:,0].astype(int)]+=w*delta[:,1:]
    x,y,z=v[np.unique(groups['joint-l-eye'])].mean(0)
    xyz=(v[:,[2,0,1]]-(z,0,y))*(depth*.1,width*.1,.1)+(.078,0,.117)
    faces=body[(xyz[body,2]>-.038).all(axis=1)]
    ids,index=np.unique(faces.ravel(),return_inverse=True)
    xyz=xyz[ids]
    xyz[:,1]*=1-.51*np.clip((.007-xyz[:,2])/.044,0,1)
    print(person,len(xyz),xyz.min(0).round(4),xyz.max(0).round(4))
    np.savez_compressed(folder/(person+'.npz'),v=xyz,f=index.reshape(-1,4),eye=x*.1*width)
