"""Rain ledger. Editorial decisions independent of the previous movie. Source seconds are model clocks."""
from cinema import *
import cargo,turn
import bk_station as stn
from bk_quaylife import site as Q
from bk_wharf_r import station as W
import json
OUT=PROJECT/'review'/'cut';OUT.mkdir(exist_ok=True)
FR=24;TOTAL=4656;BOUND=[0,10,20,33,53,61,84,99,108,119,128,151,160,169,178,183,194]
def key(a,b,f=.89,r=0):return (a,b,f,r)
def railk(a,b,f=.879,r=0):return key(stn.site(*a),stn.site(*b),f,r)
def dock(a,b,f=.879,r=0):return key(Q(*a),Q(*b),f,r)
# Motion interpolation is explicitly through-space per edit; switches never interpolate across scene cuts.
def section(beat,start,end,clock,until,name,keys=None):
    a=int(round(start*FR));b=int(round(end*FR))
    path=Curve([(t,*k) for t,k in zip(np.linspace(start,end,len(keys)),keys)]) if keys else None
    return dict(beat=beat,name=name,start=start,end=end,first=a,last=b,t0=clock,t1=until,path=path)
def room(origin):
    def relative(a,b,f=.891,r=0):
        return key(V(a)+origin,V(b)+origin,f,r)
    return relative
H=room(V((-401.,343.,0.)));M=room(V((-194.,414.,0.)));A=room(V((-102.03,402.27,.0)))
L=[
section(1,0,10,0,8,'the red witness'),
section(2,10,20,8,16,'waterline'),
section(3,20,22.5,8.01,10.51,'pass the head',[
 railk((382.91,7.115,12.962),(374.77,2.932,13.136),.891,.49),
 railk((382.116,6.944,12.953),(377.346,2.561,12.881),.856,-.47),
 railk((381.4,6.381,13.004),(378.901,1.741,13.116),.844,-.16)]),
section(3,22.5,25,8.341,10.841,'high platform',[
 railk((224.82,10.622,12.954),(211.13,6.52,13.631),.883,.66),
 railk((222.37,10.41,12.948),(207.3,6.12,13.421),.871,.07),
 railk((220.08,10.22,12.812),(212.64,3.256,13.492),.873,-.69)]),
section(3,25,33,16,24,'two whistles'),
section(4,33,38,26.99,31.99,'the broad avenue'),
section(4,38,41.25,25.225,28.475,'Hall family gate',[
 H((2.176,-28.71,1.92),(-.41,.218,6.257),1.019,-.66),
 H((.0,-23.37,1.853),(-.452,-.376,6.611),.978,.0),
 H((-.97,-16.88,1.858),(-.21,1.16,5.581),.944,.21)]),
section(4,41.25,45,26.15,29.9,'fire and paint',[
 H((-5.771,3.911,3.161),(-8.071,8.049,3.581),.875,-.48),
 H((-6.67,3.36,3.079),(-9.432,6.248,3.112),.92,.0),
 H((-8.271,3.194,3.119),(-10.717,4.21,2.789),.996,-.271)]),
section(4,45,47.25,27.15,29.4,'trades bell',[
 H((40.189,-9.72,1.753),(40.835,-3.073,1.885),.892,.713),
 H((39.746,-6.217,1.775),(40.37,-3.23,1.618),.94,.026),
 H((39.817,-4.884,1.771),(40.287,-3.18,1.576),1.,-.306)]),
section(4,47.25,49,27.71,29.46,'delivery steps',[
 H((31.117,6.559,2.073),(23.961,6.37,2.681),.946,.326),
 H((29.147,6.559,2.083),(23.01,6.459,2.744),.913,-.23),
 H((27.753,6.559,2.91),(22.057,6.41,2.816),.899,.0)]),
section(4,49,51,27.8,29.8,'same table family',[
 H((4.814,4.581,3.092),(9.157,5.128,2.788),.916,-.17),
 H((6.074,4.481,3.133),(8.949,5.141,2.526),.947,.1),
 H((7.061,4.396,3.075),(8.849,5.126,2.427),.973,.0)]),
section(4,51,53,29.8,31.8,'same table service',[
 H((10.934,5.401,3.075),(8.849,5.126,2.427),.973,.0),
 H((11.769,5.61,3.103),(8.873,5.126,2.531),.937,.1),
 H((12.872,5.951,3.092),(8.603,5.112,2.628),.883,.21)]),
section(5,53,61,32,40,'flying buttresses'),
section(6,61,64,26.,29.,'Minsk iron gate',[
 M((1.095,-9.678,1.82),(-.178,.40,3.711),.941,.41),
 M((1.773,-6.064,1.801),(.443,.203,2.718),.927,.03),
 M((1.375,-3.173,1.814),(1.59,.08,2.191),.957,-.311)]),
section(6,64,66.5,27.,29.5,'Minsk stair',[
 M((2.08,-1.666,1.829),(2.043,3.567,2.516),.871,-.37),
 M((2.08,-.467,2.193),(2.001,4.211,2.451),.886,.0),
 M((2.08,.833,2.231),(1.821,5.11,2.317),.903,.178)]),
section(6,66.5,70,28.,31.5,'Minsk still warm',[
 M((.479,2.621,2.274),(-1.671,1.233,1.635),.839,-.368),
 M((-.249,2.077,2.131),(-1.522,.518,1.613),.892,-.109),
 M((-.486,1.52,2.071),(-1.384,.286,1.499),1.043,.0)]),
section(6,70,73,26.,29.,'two lodgers landing',[
 A((-.764,1.788,5.202),(1.371,1.702,4.866),.799,-.243),
 A((-.121,1.532,5.183),(1.914,1.589,4.813),.801,-.09),
 A((.709,1.219,5.173),(3.511,1.632,4.533),.802,.0),
 A((1.383,1.162,5.198),(4.131,1.939,4.451),.795,.034),
 A((1.883,1.203,5.188),(4.438,3.627,4.620),.776,.03)]),
section(6,73,76.25,27.56,30.81,'two lodgers pan',[
 A((3.413,2.894,5.188),(5.543,5.717,4.691),.897,.3),A((4.578,4.834,5.133),(5.386,6.712,4.644),.894,.01),A((5.47,5.832,5.107),(5.757,6.744,4.48),1.044,-.177)]),
section(6,76.25,79,28.96,31.71,'two lodgers papers',[
 A((3.47,2.926,5.164),(2.282,2.872,4.518),.841,-.07),A((2.911,2.877,5.072),(1.888,2.809,4.512),.897,.043),A((2.567,2.642,4.956),(1.766,2.742,4.561),.891,.0)]),
section(6,79,84,41.,46.,'unmarked threshold'),
section(7,84,89,47.05,52.05,'across the East'),
section(7,89,92.5,48.05,51.05,'borrowed daylight',[
 key((151.09,267.87,1.802),(152.01,279.833,2.134),.837,1.51),
 key((151.361,275.55,1.815),(151.761,289.97,2.752),.891,.61),
 key((151.739,283.779,1.827),(150.571,295.249,3.003),.894,-1.02)]),
section(7,92.5,96,48.35,51.85,'shared water',[
 key((152.474,292.593,1.807),(148.395,295.911,1.437),.846,1.68),
 key((152.197,294.12,1.802),(148.461,296.737,1.237),.903,-.27),
 key((151.609,295.342,1.784),(148.318,297.718,1.111),.875,-.66)]),
section(7,96,99,49.16,51.66,'the red selvedge',[
 key((158.66,294.32,1.89),(154.101,296.222,1.551),.89,-1.01),
 key((157.917,295.399,1.778),(154.758,296.277,1.24),.863,-.12),
 key((157.891,295.87,1.657),(155.95,296.701,1.082),.864,.434)]),
section(8,99,108,54,62,'foundry'),
section(9,108,111,49.2,52.2,'street bend'),
section(9,111,113,49.82,51.82,'the fuel merchant',[
 key((130.11,391.813,1.78),(112.937,395.783,2.779),.903,-.96),
 key((126.037,392.149,1.692),(111.852,395.661,2.982),.909,.313),
 key((122.819,392.588,1.767),(111.066,395.391,3.032),.889,.746)]),
section(9,113,119,62,68,'gas and black wings'),
section(10,119,125,68,74.25,'an arch overhead'),
section(10,125,128,71.046,74.046,'two ways across',[
 key((187.51,22.292,10.01),(147.266,46.396,1.619),.853,1.816),
 key((175.17,22.816,7.916),(149.863,48.282,1.465),.866,.33),
 key((165.347,23.878,5.031),(152.429,48.661,1.659),.799,-.49)]),
section(11,128,134.5,50.75,57.25,'lift the marked crate'),
section(11,134.5,138.5,70.,74.,'one shift',[
 key(W(2.654,-.88,2.14),W(-4.81,-1.959,1.267),.852,.512),
 key(W(2.231,-1.971,1.922),W(-4.25,.01,1.30),.871,.095),
 key(W(1.411,-2.873,1.716),W(-4.341,1.201,1.262),.861,-.277)]),
section(11,138.5,151,73.25,85.75,'inside the shed'),
section(12,151,152,10.03,11.03,'under hire',[
 key((208.512,-211.759,1.978),(203.55,-215.592,1.774),.91,.761),
 key((207.661,-212.34,1.719),(202.82,-215.729,1.662),.852,.222),
 key((206.461,-212.76,1.464),(202.274,-215.614,1.41),.829,-.58)]),
section(12,152,160,82,90,'wet road'),
section(13,160,169,90,98,'north spires'),
section(14,169,178,98,106,'clockwise'),
section(15,178,183,106,113,'pressure in cloud'),
section(16,183,194,113,120,'city beneath the moon')]
assert L[0]['first']==0 and L[-1]['last']==TOTAL and all(q['last']==r['first'] for q,r in zip(L,L[1:]))
def camera_at(f):
    k=next(q for q in L if q['first']<=f<q['last'])
    t=k['t0']+(f-k['first'])/(k['last']-k['first'])*(k['t1']-k['t0'])
    if k['name']=='street bend':return turn.take(f-k['first'])
    if k['name'] in ('lift the marked crate','inside the shed'):return cargo.take(t)
    if not k['path']:return Cam(t)
    a=k['path'].at(f/FR)
    env={3:3,4:4,6:4,7:7,9:7,10:10,11:11,12:3}[k['beat']]
    c=Visit(a[:3],a[3:6],t,a[6],env)
    r=a[7]*pi/180;c.r,c.u=c.r*cos(r)+c.u*sin(r),c.u*cos(r)-c.r*sin(r)
    return c
def metadata():
    data=dict(seconds=TOTAL/FR,frames=TOTAL,fps=FR,boundaries=BOUND,design='Lighting and editorial trial, not final. Seconds t0..t1 refer to simulation, not footage.',pieces=[{k:v for k,v in p.items() if k!='path'} for p in L])
    (OUT/'sheet.json').write_text(json.dumps(data,indent=2),encoding='utf8')
    return data
def calibrate():
    if importlib.util.find_spec('bk_shared_r'):
        import bk_shared_r
        if hasattr(bk_shared_r,'set_arrival'):bk_shared_r.set_arrival(26.18)
def contact(tag,idx,w=720,mids=False):
    calibrate()
    views=[]
    for k in idx:
        s=L[k];a=s['first'];b=s['last']
        for i in ([(a+b)//2] if mids else [a+2,(a+b)//2,b-3]):
            views.append((f'{i/FR:.2f} '+s['name'],camera_at(i)))
    proof(tag,views,w,3 if not mids else 4,folder=OUT)
if __name__=='__main__':
    metadata()
    if len(sys.argv)==1:
        print(len(L),[(j,q['start'],q['name']) for j,q in enumerate(L)])
    elif sys.argv[1]=='mids':contact(sys.argv[1],range(len(L)),int(sys.argv[2]),True)
    else:contact(sys.argv[1],[int(a) for a in sys.argv[3:]],int(sys.argv[2]))

