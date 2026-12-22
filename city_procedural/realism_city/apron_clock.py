"""Gate intervals: landing to receiving stair. Not all routes are continuously available.
A cart and two hands can use the lane, but cannot traverse each other or an occupied ramp.
Record both missed and safe windows; this is a body probe, not an extra on-set actor.
"""
from nearpass import *
import ratchet as r
def run():
    P=V(wharf.bridge_walk())
    W=np.vstack([P[0],*[p for e1,e,e2 in zip(P[:-2],P[1:-1],P[2:]) for p in [e]],P[-1]])
    length=np.linalg.norm(np.diff(W,axis=0),axis=1)
    m=np.r_[0.,length.cumsum()]
    def at(v):return np.stack([np.interp(v,m,w) for w in W.T],axis=-1)
    # Slow on the slope and on the 90-degree turn; natural speed on the level apron.
    speed=np.full(len(m),1.325)
    speed[:7]=[.08,1.04,1.02,.96,1.135,1.254,1.074]
    speed[7:]=.923;speed[-2]=.766;speed[-1]=.08
    S=np.r_[0.,np.cumsum(2.*length/(speed[1:]+speed[:-1]))]
    frames=np.arange(0,int(np.ceil(24*S[-1]))+1)
    tf=np.minimum(S[-1],frames/24.)
    base=np.maximum(0,np.searchsorted(S,tf)-1)
    h=tf-S[base];amp=(speed[base+1]-speed[base])/(S[base+1]-S[base])
    offset=m[base]+speed[base]*h+.5*amp*h*h
    feet=at(offset)
    # Actor trajectory from the same module as the photographed motion.
    dates=np.arange(T)/24.
    Qs=np.asarray([Qworkers()])[:,:,:2]
    P1=np.array([[join.center(float(t),j)[0] for j in (1,2)] for t in dates])[:,:,:2]
    P2=np.array([wharf.actor(float(t)) for t in dates])[:,:2]
    W1=np.array([wharf.station(wharf.deck(float(t))[0],0.,.0) for t in dates])[:,:2]
    h=wharf.pitch(814.);u=V((cos(h),sin(h)));v=V((-sin(h),cos(h)))
    l=[];A=[]
    for t in dates:
        _,p,a,R,gg=r.pose(float(t));l.append(p[:2]);A.append((cos(a),sin(a)))
    front=np.array(A);side=front[:,::-1]*V([-1.,1.])
    delta=feet[:,:2]
    Y=delta[None,:,:]
    quay=np.min(np.linalg.norm(delta[:,None]-Qs,axis=-1),axis=-1)-.939
    def interval(t):
        j=t+frames
        rec={}
        def low(k,B):
            i=int(np.argmin(B));rec[k]=[round(float(B[i]),4),int(j[i])]
        low('clerk',magnitude(delta-P1[j,0])-.958)
        low('sack porter',magnitude(delta-P1[j,1])-1.008)
        low('rail pusher',magnitude(delta-P2[j])-.965)
        low('shift workers',quay)
        low('loaded trolley',gap(delta-W1[j],u,v,1.936,.958)-.505)
        low('carrier (horizontal overhead exclusion)',gap(delta-L[j],front[j],side[j],.805,.807)-.51)
        least=min(rec,key=lambda k:rec[k][0])
        return dict(departure=t,arrive=int(j[-1]),min_m=rec[least][0],nearest=least,closest=rec)
    L=np.array(l)
    windows=[interval(k) for k in range(24*22,24*74,6)]
    safe=[w for w in windows if w['min_m']>.13]
    fav=max(safe,key=lambda q:q['min_m']-.002*abs(q['arrive']/24.-86.)) if safe else None
    doors={}
    print('distance / duration',round(m[-1],3),round(S[-1],3),'windows',len(safe),'of',len(windows),'best',fav,flush=True)
    for a in [22,30,35,40,44,50,52,61]:
        q=interval(a*24)
        print('depart',a,'at',round(q['arrive']/24.,3),q['min_m'],q['nearest'],flush=True)
    (home/'ramp-times.json').write_text(json.dumps(dict(scope='A scheduled body, same modules as film: all 24fps frames on backing apron to warehouse entry; no lateral running. Moving freight horizontal bounds disallow walking beneath. No full city simulation.',distance=m[-1],duration=S[-1],count=len(frames),windows=windows,fav=fav,feet=feet[::6].round(4).tolist()),indent=2))
if __name__=='__main__':run()
