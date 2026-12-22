"""The Soot Meridian | 159 s model-led editorial timeline. Standalone; no edits to historic rushes."""
from visits import *
import bk_station as stn
from bk_quaylife import site as Q
import json
OUT=HERE/'rushes_v2';OUT.mkdir(exist_ok=True)
FR=24;TOTAL=3816;BOUND=[0,10,21,32,43,51,64,78,87,96,105,116,126,135,144,149,159]
# The local clock selects daylight, gesture and emission states, independently of screen time.
def key(a,b,f=.89,r=0):return (a,b,f,r)
def railk(a,b,f=.879,r=0):return key(stn.site(*a),stn.site(*b),f,r)
def dock(a,b,f=.879,r=0):return key(Q(*a),Q(*b),f,r)
# Motion interpolation is explicitly through-space per edit; switches never interpolate across scene cuts.
def section(beat,start,end,clock,until,name,keys=None):
    a=int(round(start*FR));b=int(round(end*FR))
    path=Curve([(t,*k) for t,k in zip(np.linspace(start,end,len(keys)),keys)]) if keys else None
    return dict(beat=beat,name=name,start=start,end=end,first=a,last=b,t0=clock,t1=until,path=path)
L=[
section(1,0,10,0,8,'the red witness'),
section(2,10,21,8,16,'waterline'),
section(3,21,24.25,8.34,11.59,'arrival',[
 railk((224.82,10.622,12.954),(211.13,6.52,13.631),.883,.66),
 railk((222.37,10.41,12.948),(207.3,6.12,13.421),.871,.07),
 railk((220.08,10.22,12.812),(212.64,3.256,13.492),.873,-.69)]),
section(3,24.25,32,16,24,'two whistles'),
section(4,32,36,27.6,31.99,'the broad avenue'),
section(4,36,40.5,25.2,29.7,'a private arrival',[
 key((-404.79,309.57,2.19),(-400.11,324.79,4.311),.842,-1.1),
 key((-401.15,317.477,1.91),(-400.126,334.061,4.762),.906,-.53),
 key((-400.712,325.51,1.843),(-403.032,341.717,5.166),.927,.3)]),
section(4,40.5,43,28.83,31.33,'the side bell',[
 key((-361.371,334.62,1.755),(-361.493,340.07,1.713),.913,.46),
 key((-362.011,336.68,1.817),(-361.811,340.03,1.527),.887,-.441),
 key((-362.293,337.457,1.702),(-361.736,340.07,1.34),.91,.0)]),
section(5,43,51,32,40,'flying buttresses'),
section(6,51,53.75,26.15,28.9,'a letter for the house',[
 key((-268.51,397.5,1.892),(-277.38,386.271,4.312),.876,-.48),
 key((-272.442,393.19,1.78),(-277.31,386.168,3.742),.84,.23),
 key((-275.1,389.94,1.727),(-276.307,385.111,2.02),.883,.0)]),
section(6,53.75,57.25,26,29.50,'the furnished let',[
 key((-189.93,400.66,1.878),(-194.32,410.32,2.89),.879,.61),
 key((-191.57,406.268,1.794),(-194.061,413.92,2.38),.862,-.332),
 key((-191.81,410.363,1.81),(-194.291,413.729,2.161),.912,-.266)]),
section(6,57.25,59.5,29.5,31.75,'vacant chair',[
 key((-196.94,417.276,2.174),(-195.61,414.46,1.951),.872,-.652),
 key((-196.511,416.712,2.108),(-195.56,414.655,1.669),.884,.0),
 key((-195.971,416.342,1.961),(-195.271,414.732,1.579),.936,.266)]),
section(6,59.5,64,41.5,46,'unmarked threshold'),
section(7,64,69,47.05,52.05,'across the East'),
section(7,69,72,48.05,51.05,'borrowed daylight',[
 key((151.09,267.87,1.802),(152.01,279.833,2.134),.837,1.51),
 key((151.361,275.55,1.815),(151.761,289.97,2.752),.891,.61),
 key((151.739,283.779,1.827),(150.571,295.249,3.003),.894,-1.02)]),
section(7,72,75.5,48.35,51.85,'shared water',[
 key((152.474,292.593,1.807),(148.395,295.911,1.437),.846,1.68),
 key((152.197,294.12,1.802),(148.461,296.737,1.237),.903,-.27),
 key((151.609,295.342,1.784),(148.318,297.718,1.111),.875,-.66)]),
section(7,75.5,78,49.16,51.66,'the red selvedge',[
 key((158.66,294.32,1.89),(154.101,296.222,1.551),.89,-1.01),
 key((157.917,295.399,1.778),(154.758,296.277,1.24),.863,-.12),
 key((157.891,295.87,1.657),(155.95,296.701,1.082),.864,.434)]),
section(8,78,87,54,62,'foundry'),
section(9,87,89,49.01,51.01,'the fuel merchant',[
 key((130.11,391.813,1.78),(112.937,395.783,2.779),.903,-.96),
 key((126.037,392.149,1.692),(111.852,395.661,2.982),.909,.313),
 key((122.819,392.588,1.767),(111.066,395.391,3.032),.889,.746)]),
section(9,89,96,62,68,'gas and black wings'),
section(10,96,102,68,74.25,'an arch overhead'),
section(10,102,105,71.046,74.046,'two ways across',[
 key((187.51,22.292,10.01),(147.266,46.396,1.619),.853,1.816),
 key((175.17,22.816,7.916),(149.863,48.282,1.465),.866,.33),
 key((165.347,23.878,5.031),(152.429,48.661,1.659),.799,-.49)]),
section(11,105,108,77.27,81.56,'cranes'),
section(11,108,111,77.16,80.16,'end of shift',[
 dock((35.81,.127,1.692),(8.381,.788,1.651),.923,.77),
 dock((30.64,-.345,1.689),(21.341,-1.111,1.625),.868,.22),
 dock((26.811,-.67,1.675),(24.419,-4.408,1.469),.857,-.68)]),
section(11,111,114,77.61,80.61,'freight trolley',[
 dock((3.38,-.429,1.675),(8.101,2.321,1.427),.824,.88),
 dock((5.383,.111,1.724),(7.59,2.414,1.148),.851,.36),
 dock((6.655,.225,1.654),(7.892,2.521,1.107),.925,-.66)]),
section(11,114,116,28.69,30.69,'under the tea',[
 key((-412.629,344.373,3.081),(-413.617,345.759,2.484),.928,.416),
 key((-413.011,344.432,3.006),(-413.674,345.78,2.549),.911,-.092),
 key((-413.381,344.468,2.898),(-413.709,345.886,2.566),.901,-.23)]),
section(12,116,118,9.03,11.03,'under hire',[
 key((208.512,-211.759,1.978),(203.55,-215.592,1.774),.91,.761),
 key((207.661,-212.34,1.719),(202.82,-215.729,1.662),.852,.222),
 key((206.461,-212.76,1.464),(202.274,-215.614,1.41),.829,-.58)]),
section(12,118,126,82,90,'wet road'),
section(13,126,135,90,98,'north spires'),
section(14,135,144,98,106,'clockwise'),
section(15,144,149,106,113,'pressure in cloud'),
section(16,149,159,113,120,'city beneath the moon')]
assert L[0]['first']==0 and L[-1]['last']==TOTAL and all(q['last']==r['first'] for q,r in zip(L,L[1:]))
def camera_at(f):
    k=next(q for q in L if q['first']<=f<q['last'])
    t=k['t0']+(f-k['first'])/(k['last']-k['first'])*(k['t1']-k['t0'])
    if not k['path']:return Cam(t)
    a=k['path'].at(f/FR)
    env={3:3,4:4,6:4,7:7,9:7,10:10,11:11 if f<114*24 else 4,12:3}[k['beat']]
    c=Visit(a[:3],a[3:6],t,a[6],env)
    r=a[7]*pi/180;c.r,c.u=c.r*cos(r)+c.u*sin(r),c.u*cos(r)-c.r*sin(r)
    return c
def keys():
    data=dict(seconds=TOTAL/FR,frames=TOTAL,fps=FR,boundaries=BOUND,design='16 movements; intercut neighbourhood inserts. Source-clock IDs are world animation, not footage.',pieces=[{k:v for k,v in p.items() if k!='path'} for p in L])
    (OUT/'sheet.json').write_text(json.dumps(data,indent=2),encoding='utf8')
def frame_test():
    from fieldcheck import test,groups
    routes={}
    for i,p in enumerate(L):
        track=np.array([camera_at(f).eye for f in range(p['first'],p['last'])])
        assert np.isfinite(track).all()
        routes[p['name']]=track-V((0.,0.,1.195))
    # Rig clearances are intentionally conservative for upper bodies, flag for human review.
    _,bad,_,_=test(routes,groups())
    print('Review',list(bad),flush=True)
    (OUT/'camera-review.json').write_text(json.dumps(bad,indent=2),encoding='utf8')
if __name__=='__main__':
    keys()
    if 'test' in sys.argv:frame_test()

