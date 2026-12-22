"""The Wrong Way Round · original score. E–B–C, heard back to front at the close."""
from orchestra import n,perform,midi,cues
from timeline import duration

# Each new shot supplies a downbeat. Keep time in seconds at the edit and in beats in each phrase.
meter=[(0,8,4),(7,8,4),(11,8,4),(16,4,4),(20,4,4),(24,12,3),(30.5,12,3),
       (37.5,12,4),(43.5,10,2),(50.5,8,4),(58,12,4),(65.5,8,4),(70.5,8,4),
       (77.5,2,2),(79,4,4),(82.5,8,4)]
beats={a:(end-a)/k for (a,k,_),end in zip(meter,[m[0] for m in meter[1:]]+[duration])}

def phrase(inst,bar,at,notes,v=.56,gate=1):
    # text events are pitch, duration and optional dynamic. A dash leaves a rest.
    beat=beats[bar]
    for word in notes.split():
        args=word.split('/')
        amount=float(args[1]) if len(args)>1 else 1
        if args[0]!='-':
            vel=float(args[2]) if len(args)>2 else v
            n(inst,bar+beat*at,args[0].replace('+',' '),amount*beat*gate,vel)
        at+=amount

def roll(at,chord,speed,dyn,ring):
    for j,note in enumerate(chord.split()):n('hp',at+j*speed,note,ring,dyn-.021*j)

# Early crossing. Let the roofs breathe before the first note.
n('cb',.31,'E2',5.38,.437,8)
n('vc',.513,'B2',3.09,.503,5)
n('va',.728,'G3',2.881,.476,5)
n('vnt',.408,'F#5',2.714,.343,6)
roll(.816,'E3 B3 G4 F#5',.074,.442,2.674)
phrase('cl',0,1,'E4/1.79 B4/1.21/.574 C5/1.55/.646 B4/.79/.56 G4/.76 F#4/.92/.51',.529,.969)
n('hn',1.862,'B3',1.69,.452,4)
n('hn',3.478,'C4',1.702,.574,-1)
n('vc',3.443,'C3 E3',1.943,.498,-1)
n('va',3.46,'B3',1.863,.436,3.7)
n('vn',3.289,'G4',2.686,.501,-3)
n('gl',3.487,'C6',2.411,.286)
roll(3.445,'C3 G3 E4 B4',.047,.423,1.57)
n('cb',5.189,'B1',1.904,.586,3)
n('vct',5.142,'B2',1.866,.537,4)
n('vat',5.57,'F#3',1.39,.556,6)
n('vnt',5.235,'E4',1.614,.518,4)
n('tir',5.63,'B2',1.349,.377,12)
# Couplings, rollers, loose sheets.
n('ti',6.962,'E2',1.817,.769)
n('tb',6.982,'E2',1.536,.546,-5)
phrase('cb',7,0,'E2/1.89 -/.11 C2/1.96 B1/1.97 F#2/1.95',.54)
phrase('hn',7,0,'B3/1.79 -/.21 C4/1.84 B3/2.28 F#3/1.7',.555)
phrase('vn',7,0,'G4/2 E4/2 F#4/2.4 D#4/1.61',.531)
for j,(a,b) in enumerate([('E2','B2'),('C3','G3'),('B2','F#3'),('F#2','C3')]):
    t=2*j
    phrase('vcs',7,t,f'{a}/.5/.706 {a}/.5/.426 {b}/.75/.565 {a}/.25/.408',gate=1.28)
    phrase('vas',7,t+.019,'-/.48 B3/.52/.478 E4/.5/.435 F#4/.5/.391',gate=1.21)
    n('cbs',7+j,a, .559,.663)
    n('ti',7+j+.749,b if j in (0,1) else 'B2',.601,.429)
phrase('cl',7,4.5,'B3/.66 E4/.84 D#4/1.82',.435)
n('vc',10.938,'E2',2.561,.615,-2)
n('va',11.006,'G3',2.495,.497,1)
phrase('vcp',11,0,'E3/.5/.651 B2/.5/.481 -/.5 G3/.5 B2/.5 E3/.5/.61 F#3/.5 E3/.5 C3/1/.52 G3/.5 B2/1.76/.506',.459,1.22)
phrase('vap',11,0,'-/.5 B3/1/.531 -/.5 E4/.5 C4/.5 B3/.5 G3/.5 E4/.76 B3/.5 C4/1.52 B3/.5',.485,1.04)
phrase('vnp',11,0,'E4/1/.61 -/.5 B4/.51 C5/1/.574 -/.5 B4/.5 G4/1/.496 -/.5 F#4/1.49',.436,1.19)
phrase('cl',11,.49,'E4/1.1 B4/.91 C5/.85 B4/1.14 G4/1.69 F#4/1.68',.486,.944)
n('cb',13.412,'C2',1.624,.427,-3)
n('vc',14.083,'B2',1.746,.511,-6)
n('hp',14.412,'C5',1.519,.459)
n('hp',15.33,'B4',1.756,.409)
# A quiet street, then the porcelain ring near A#5.
n('cb',15.788,'E2',2.776,.413,-4)
n('va',16.15,'B3',3.022,.381,-2)
n('cl',16.953,'E4',1.182,.408,-1)
roll(17.791,'B2 F#3 C4',.099,.432,1.751)
n('vc',18.69,'E3',1.27,.429,1)
n('hp',19.935,'G3',2.23,.403)
n('hp',20.25,'D4',2.07,.367)
n('hp',20.743,'A4',2.016,.388)
n('vc',20.293,'G2',3.581,.431,1)
n('va',21.078,'D4',2.269,.327,5)
n('cl',21.462,'G4',1.108,.357,-1)
n('vn',22.168,'F#4',1.842,.376,3)
n('ob',23.184,'D4',.777,.457,2)
# Queen Borough. The same interval turns into a waltz.
for j,(bass,middle,top) in enumerate([('G2','B3','D4'),('D3','A3','F#4'),('E3','B3','G4'),('C3','G3','E4')]):
    b=3*j
    n('vcp',24+b*beats[24],bass,1.146,.677 if not j else .557)
    n('cbs',24+b*beats[24],bass,.744,.476)
    phrase('vap',24,b+1,f'{middle}/.82/.558 -/.18 {middle}/.88/.424')
    phrase('vnp',24,b+1.02,f'{top}/.84/.496 -/.16 {top}/.85/.394')
    n('va',24+b*beats[24]+.076,middle,1.37,.419,1)
phrase('ob',24,0,'G4/1.5 D5/.5/.551 E5/1.48/.571 D5/.55/.492 B4/.97/.58 A4/1 G4/1.47/.551 B4/.5/.523 E5/1.02/.619 D5/.945 C5/1.839/.483',.512,.923)
phrase('vn',24,0,'D4/3 A4/2.82 G4/1.46 B4/1.52 G4/3.022',.484)
phrase('fl',24,3.51,'F#5/.94 E5/.52 D5/1.01 B4/1 D5/.51 E5/1.523/.516 G5/.883 F#5/.535 E5/1.323',.393,.927)
roll(28.788,'C3 G3 E4 B4 E5 G5',.085,.515,1.582)
n('vct',29.61,'C3',2.342,.417,8)
n('cb',29.81,'C2',3.841,.548,2)
# The cut to the East Borough breaks the dance on a C natural.
phrase('vc',30.5,0,'E3/1.96 B3/1.02/.627 C4/1.53/.708 B3/.5/.576 G3/1.004 F#3/1.891 E3/1.16 D#3/2.792/.623',.582,.99)
n('va',30.412,'G3',1.989,.489,-4)
n('cl',30.508,'E4',1.919,.445,-5)
n('vn',30.401,'C5',1.714,.424,-7.2)
n('vn',32.151,'B4',1.885,.481,2)
n('vnt',32.205,'C5',1.245,.299,2)
n('hn',32.111,'E3',1.751,.437,3)
n('cb',33.939,'A1',1.918,.538,1)
n('va',33.953,'C4',1.955,.53,4)
n('vn',34.01,'E4',1.813,.519,-2)
n('hn',34.708,'A3',1.121,.442,0)
n('cb',35.711,'B1',1.907,.594,3)
n('vat',35.43,'F#3 B3',2.126,.582,5)
n('tir',35.782,'B2',1.787,.49,9)
phrase('vcs',30.5,6,'A2/.5/.445 E3/1/.509 A2/.5/.437 -/.5 E3/.5/.464 B2/.5/.519 B2/.5/.446 F#3/.5/.533 B2/.5/.451 F#3/.5/.581 B2/.51/.533')
# Iron. Deliberately let the engine set the accents between the string figures.
for j,(bass,celli,upper) in enumerate([('E2','E2 B2 G3','E4'),('C2','C3 G3 E3','G4'),('B1','B2 F#3 D#3','F#4')]):
    a,b,c=celli.split()
    sec=37.5+2*j
    n('cb',sec,bass,1.991,.706,2.47)
    n('ti',sec,'E2' if j==0 else 'C3' if j==1 else 'B2',1.71,.797)
    n('tb',sec,bass,1.532,.576,-4)
    n('vnt',sec,upper,1.939,.559,4.59)
    for i,(note,v) in enumerate(zip([a,b,c,a,b,a,c,b],[.827,.49,.589,.74,.46,.546,.682,.481])):
        n('vcs',sec+i*.25,note,.313,v)
        if i in (0,3,6):n('cbs',sec+i*.25,bass,.514,v-.04)
        if i in (1,3,4,6,7):n('vas',sec+i*.25+.008,upper,.263,v-.052)
phrase('hn',37.5,0,'E3/2 B3/1.47 C4/2.27/.66 B3/1.088 G3/1.173 F#3/1.9 D#3/1.312 B2/.852',.604,.928)
n('tir',42.226,'B2',1.165,.571,6)
# Five two-beat bars under the wheels.
for j,(bass,fifth,pair) in enumerate([('E2','B2','G3 B3'),('G2','D3','B3 D4'),('C3','G3','E4 G4'),('A2','E3','C4 E4'),('B2','F#3','D#4 F#4')]):
    sec=43.5+j*1.4
    n('cb',sec,bass,1.241,.618,1.49)
    n('vcs',sec,bass,.507,.744)
    n('vcs',sec+.681,fifth,.468,.692)
    n('va',sec,pair.split()[0],1.363,.537,1)
    for i in [1,3]:n('vas',sec+.35*i,pair.split()[1],.303,.527 if i==1 else .463)
    if j in (0,2,4):n('ti',sec,'E2' if j==0 else 'C3' if j==2 else 'B2',1.261,.623)
phrase('vn',43.5,0,'E4/1 B4/1.59/.644 D5/.49/.625 B4/.92 C5/1.528/.666 B4/.51/.63 A4/.97 E5/1.05/.64 D#5/1.532/.62 B4/.48',.588)
phrase('hn',43.5,0,'E3/2 B3/2 C4/1.62/.631 B3/.88 A3/1.49 F#3/1.719',.534,.971)
phrase('fl',43.5,2.5,'B4/.5 D5/.5 G5/.55 E5/1.46/.518 G5/.48/.465 F#5/1.22 E5/.768 D#5/1.521',.441)
roll(47.712,'A2 E3 C4 A4 E5',.093,.594,1.814)
# The prayer hall. Leave the first footfall exposed.
n('cb',50.974,'E2',3.726,.411,3)
n('vc',50.994,'B2',3.722,.427,2)
n('va',51.081,'E4',3.412,.461,4.2)
n('vn',51.211,'B4',2.135,.439,5)
n('vn',53.331,'C5',.979,.517,0)
n('fl',51.475,'F#5',1.758,.329,3)
n('cl',52.278,'G4',1.851,.395,1.14)
roll(52.965,'E4 B4 F#5',.124,.372,2.671)
n('hp',53.804,'G5',2.789,.422)
n('gl',53.838,'G6',2.921,.292)
n('cb',54.214,'C2',2.724,.504,-2)
n('vc',54.218,'G3',1.915,.469,-1.44)
n('va',54.23,'E4',2.573,.464,1.331)
n('vn',54.263,'B4',1.891,.542,-2)
n('vn',56.091,'A4',1.27,.523,2)
n('hn',55.924,'D3',2.056,.456,7)
n('vct',56.017,'D2 A2',2.115,.523,6.5)
n('tir',56.409,'D3',1.596,.523,8)
# The derrick lifts through a modulation. The vessel's whistle in A supplies the low B-flat and F.
for j,(bass,fig,brass,triad) in enumerate([('G1','G2 D3 Bb3','G3','Bb3 D4'),('Eb2','Eb3 Bb3 G3','Bb3','G3 Eb4'),('F2','F2 C3 A3','C4','A3 F4')]):
    sec=58+2.5*j
    n('cb',sec,bass,2.513,.691,1)
    n('tb',sec,bass if j else 'G2',1.982,.557,2)
    n('ti',sec,'G2' if not j else 'F2',1.922,.784)
    n('hn',sec,brass,2.384,.593+j*.027,2)
    n('va',sec,triad,2.43,.55,2.841)
    x,y,z=fig.split()
    for i,(note,v) in enumerate(zip([x,y,z,y,x,z,y,z],[.749,.526,.661,.488,.697,.49,.62,.511])):
        n('vcs',sec+.3125*i,note,.386,v)
        if i in (0,3,6):n('cbs',sec+.3125*i,bass,.491,v)
    roll(sec+.582,fig+' '+triad,.107,.563,1.32)
phrase('vn',58,0,'G4/1.86 D5/1.07/.649 Eb5/1.64/.69 D5/.519 Bb4/1.011 G4/1.384 Bb4/.522 A4/1.92 C5/.611 D5/.462 Eb5/.979/.681',.611)
phrase('fl',58,2,'Bb4/1.12 D5/.98 G5/2.32/.508 F5/.91 Eb5/.72 A5/1.932/.491 G5/1.81/.438',.44)
n('vnt',63.114,'F5',2.384,.448,5)
n('tir',64.023,'F2',1.578,.643,9)
n('ti',65.504,'G2',2.141,.871)
for inst,pitch in [('cb','G1'),('vc','G2 D3'),('va','Bb3'),('tb','G2'),('hn','D4')]:
    n(inst,65.48,pitch,1.927,.623,1)
phrase('vn',65.5,0,'D5/1.583/.718 C5/.467/.64 Bb4/.97/.641 F5/2.081/.645 Eb5/.949 D5/1.896/.551',.61)
phrase('ob',65.5,0,'G4/1 D5/1.06 Eb5/.929/.592 D5/1.568/.551 C5/.531 Bb4/1.88 A4/1.11/.417',.537,.948)
roll(65.444,'G2 D3 G3 Bb3 D4 G4 Bb4 D5',.064,.657,1.987)
n('cb',67.321,'Bb1',3.184,.601,-4)
n('vc',67.382,'F3',3.162,.529,-2)
n('va',67.419,'D4',2.84,.519,-2)
n('hn',67.428,'Bb3',1.673,.476,-3)
n('vn',69.231,'G4',2.334,.477,-5)
roll(69.214,'Bb2 F3 C4 G4',.146,.443,2.063)
# Taper until the door shuts. Let one clear stroke of the bell complete the dominant.
n('vc',70.613,'D3',1.972,.427,-3)
n('cl',70.745,'G4',1.684,.402,-4)
n('cb',71.086,'G1',2.277,.392,-2)
n('vcp',73.085,'G2',1.286,.454)
n('vcp',74.886,'F#2',1.056,.358)
n('vct',75.531,'B2',2.081,.366,4)
n('cb',76.565,'B1',2.391,.52,6)
n('vat',76.626,'D#4',2.375,.388,5)
n('vnt',77.437,'F#4 B4',1.552,.51,8)
n('tir',77.331,'B2',1.619,.419,8)
n('hn',77.72,'F#3',1.179,.496,6)
n('vn',79.46,'B4',3.458,.457,2)
n('va',79.711,'G4',3.112,.392,3)
n('vc',79.64,'E3',2.91,.456,-2)
n('fl',80.258,'E5',2.46,.407,-1)
# The theme runs backwards. C, B, E. Keep the hesitation of the escapement audible.
n('hp',82.537,'C5',1.241,.5)
n('gl',82.549,'C6',1.917,.322)
n('vnt',82.652,'C5',1.417,.364,-8)
n('hp',83.554,'B4',1.169,.454)
n('va',83.472,'B3',.887,.359,-9)
n('cb',84.997,'E2',3.184,.498,-5)
n('vc',85.02,'B2',2.945,.421,-2)
roll(84.981,'E3 B3 E4 F#4 B4 E5',.113,.545,2.44)
n('hn',85.211,'E3',1.74,.424,-2)
n('vn',85.233,'E5',2.587,.371,-6)
n('gl',85.554,'E6',3.049,.445)
n('vnt',85.586,'F#5',2.525,.32,-6)
n('hp',86.758,'G4',2.074,.361)

if __name__=='__main__':
    midi(meter)
    perform()
