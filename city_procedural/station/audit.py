"""Station-only and city-parcel checks: no changes to any transport file or terrain."""
from bk_station import *
import city
def ceiling_clearance(route,groups):
    a=route[0];p=[a]
    for b in route[1:]:
        n=math.ceil(np.linalg.norm(b-a)/.18)
        p.extend(np.linspace(a,b,n+1)[1:]);a=b
    p=np.array(p)
    c=[]
    for k,x in enumerate(groups):
        if not len(x):continue
        xyz=x[:,:3]
        s=x[:,3:12].reshape(-1,3,3);r=np.abs(s).transpose(0,2,1)@np.array([.5,.5,.5] if k==0 else ([1,1,.5] if k in (2,3) else [1,1,1]))
        q=(xyz[:,0]+r[:,0]>=p[:,0].min()-1.1)&(xyz[:,0]-r[:,0]<=p[:,0].max()+1.1)&(xyz[:,1]+r[:,1]>=p[:,1].min()-1.1)&(xyz[:,1]-r[:,1]<=p[:,1].max()+1.1)
        xyz=xyz[q];r=r[q]
        for i,v in enumerate(p):
            offset=np.abs(v[:2]-xyz[:,:2])-r[:,:2]
            d=np.sqrt((np.maximum(offset,0)**2).sum(axis=1))
            for j in np.where((d<.245)&(v[2]+.31<xyz[:,2]+r[:,2])&(v[2]+1.866>xyz[:,2]-r[:,2]))[0]:
                c.append((k,i,v,xyz[j],r[j]))
    return p,c
def test():
    path=through_route()
    f=Works();f.undercroft();f.stairs();f.canopy();f.inhabitants()
    if hasattr(f,'booth'):f.booth()
    g=f.freeze()
    for a in g:assert np.isfinite(a).all()
    assert np.isfinite(mesh()).all()
    p,c=ceiling_clearance(unsite(path),g)
    print('Station shapes',sum(map(len,g)),'raw',len(mesh())//3,'route contacts',len(c),'at',len(p),'interpolated footfall samples')
    if c:print(c[:2],c[-1])
    roads=[]
    for k,a in enumerate(baked()[0]):
        h=np.abs(a[:,3:12].reshape(-1,3,3)).transpose(0,2,1)@np.array([.5,.5,.5] if k==0 else ([1,1,.5] if k in (2,3) else [1.,1.,1.]))
        # Only station solid objects below head-clearance of a typical high carriage.
        ground=(a[:,2]-h[:,2]<4.50)&(a[:,2]+h[:,2]>.19)
        for x,w in [(110.,9.),(243.,6.55),(388.,6.55)]:
            overlap=ground&(abs(a[:,0]-x)-h[:,0]<w)
            roads.extend(a[overlap,:3].tolist())
        for y in [-300.,-210.]:
            overlap=ground&(abs(a[:,1]-y)-h[:,1]<6.61)
            roads.extend(a[overlap,:3].tolist())
    print('New station solids in roadways at 0.19..4.50 m:',len(roads),roads[:2]);assert not roads
    p=tr.world(ORIGIN,R,p)
    intruded=[]
    for x,y,w,h,z,*_ in city.H:
        if np.any((abs(p[:,0]-x)<w*.5+.26)&(abs(p[:,1]-y)<h*.5+.26)&(p[:,2]<z)):intruded.append((x,y,w,h,z))
    print('H lot intrusions on path',intruded)
    inter=[]
    for x,y,w,h,z,*_ in city.H:
        if not (x+w*.5>80 and x-w*.5<392 and y+h*.5>-311 and y-h*.5<-215):continue
        p=unsite(np.array([[x+sx*w/2,y+sy*h/2,0] for sx in [-1,1] for sy in [-1,1]]))
        for a,b,d,e in [(A,B,4.4,15.94),(180.7,224.9,15.4,24.6),(181.2,190.6,23.5,45.6)]:
            if p[:,0].max()>a and p[:,0].min()<b and p[:,1].max()>d and p[:,1].min()<e:inter.append((x,y,a,b,d,e))
    print('Conservative H envelope test:',inter)
    for t in [8.,9.19,9.25,16.,23.958,66.,80.,119.958,154.]:
        X=unsite(expect(t))
        assert X.shape==(22,3) and np.allclose(np.diff(X[:,0]),-12.43) and np.allclose(X[:,1],2.55/SCALE)
        if t==9.19:
            print('Coach fronts #1..22',X[0,0]+5.875,X[-1,0]+5.875,'rear end',X[-1,0]-5.875,'loco center',unsite(tr.train_pose(t)[0][0]))
            print('nominal party widths, rail to platform from center',NEAR-2.55/SCALE,'coach roof 1.479, body 1.372')
            assert X[-1,0]-5.875>A and X[0,0]+5.875<B
        frozen,_raw,_=trailing(t)
        assert all(np.isfinite(b).all() for b in frozen)
        print(t,'tail instances',sum(map(len,frozen)))
    print('Stair rise max',np.abs(np.diff(path[:,2])).max(),'m')
    assert not c and not intruded and not inter
if __name__=='__main__':test()

