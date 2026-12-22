from engine import *
def handles(folder=P/'handles'):
    return [json.loads(x.read_text(encoding='utf8')) for x in sorted(folder.glob('*.json'))]
def seconds(p,a,d):
    x=wavfile.read(p)[1] if isinstance(p,Path) else p
    x=x[round(a*S):round((a+d)*S)]
    return x.astype('f')/2147483648. if x.dtype==np.int32 else x
def source(op,ed,no_music=True):
    i=round(op*S);j=round(ed*S)
    z=np.zeros((j-i,2),'f')
    for r in handles():
        s=r['start_sample'];e=s+r['frames']
        if e<=i or j<=s or no_music and r['bus']=='Music':continue
        y=read(P/'handles'/(r['clip']+'.wav'))
        u=max(i,s);v=min(e,j)
        z[u-i:v-i]+=y[u-s:v-s]*r['gain']
    return z
cuetest=[
    ('River',14.,14.,4.),('Locomotive',21.,20.,2.5),('Whistles',24.25,25.,5.6),
    ('Trades',40.5,45.,2.5),('Minsk',57.25,66.75,2.25),('Wash',72.,92.5,3.5),
    ('Bridge',96.,119.,6.6),('Freight',105.,132.,9.),
    ('Bell',135.,169.,9.)]
def equal(file,old,new,meta,head=-2.85):
    d=len(old)/S;out=[];caps=[];scores=[]
    for j,x in enumerate([old,new]):
        assert len(x)==len(old)
        m=file.parent/'measure.wav';x=x*taper(ts(d),.052,.112)[:,None]
        wavfile.write(m,S,x.astype('f'));stats=metrics(m)
        assert np.isfinite(stats['input_i'])
        caps.append(head+stats['input_i']-stats['input_tp'])
        scores.append(stats)
        out.append(x)
    target=round(min([-18.]*1+caps),2)
    acc=[]
    for j,x in enumerate(out):
        y=x*10**((target-scores[j]['input_i'])/20)
        wavfile.write(m,S,y.astype('f'));acc.append(metrics(m));out[j]=y
    q=np.zeros((round(S*.38),2),'f')
    w24(file,np.vstack((out[0],q,out[1])))
    m.unlink()
    info=dict(file=file.name,method='A then .38s gap then B, fixed gains only',length_each=d,source=meta,before=scores,LUFS_target=target,matched=acc)
    print(file.name,acc,flush=True)
    return info
def cuecheck():
    early=P/'first-review';early.mkdir(exist_ok=True)
    # Archived premix ambience + Foley only for the left half of these references, never inside the candidate.
    old=P/'../../sound_v2/final'
    prev=np.zeros((159*S,2),'f')
    for j in [1,2,3,4,5,6,7,11,12]:
        prev+=read(next(old.glob('%02d-*.wav'%j)))
    report=[equal(early/(name+'.wav'),seconds(prev,a,d),source(b,b+d),dict(A159=a,B194=b)) for name,a,b,d in cuetest]
    (early/'pairs.json').write_text(json.dumps(report,indent=2))
    for name,a,b in [('Cargo',127.87,151.87),('Lodgers',69.92,79.),('Dining',44.76,53.16),('Ambience',118.79,129.18)]:
        x=source(a,b);w24(early/(name+'-new.wav'),.76*x/np.max(np.abs(x)))
if __name__=='__main__':cuecheck()
