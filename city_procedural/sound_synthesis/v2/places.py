from luft import *
from district import slips
# Full-band direct and reflection files are linked; all offsets below are local
# contact marks. Off-camera details may precede the cut, never imply speech.
def cue(B,label,when,g,tail=1.,a=0.,b=None,shadow=None,swap=False):
    s=next(s for s in slips if s.name[:2]==label)
    r=[]
    for sub in ('direct','return'):
        sr,q=wavfile.read(P/'inserts'/sub/(s.name+'.wav'))
        assert q.shape==(round(SR*s.seconds),2) and sr==SR
        r.append(q.astype(F)/2147483648.)
    y=r[0]+tail*r[1]
    if shadow:y=bp(y,54,shadow)
    if swap:y=y[:,::-1].copy()
    b=s.seconds if b is None else b
    v=y[round(SR*a):round(SR*b)]
    e=ease(T(b-a),.051 if a else .004,.141 if b<s.seconds else .018)
    put(B,when-s.frame/24+a,v*e[:,None],g)

def home(B):
    # Service yard; the handbell occupies a gap between two distant carriages.
    cue(B,'F3',40.904,.21,.85,b=1.468)
    cue(B,'F1',1006/24,.73,.94)
    # Pen in the arcade; fade it out before the unoccupied room.
    cue(B,'B2',51.358,.449,1.51,b=2.934,shadow=5930,swap=True)
    # Perspective through the actual open foyer; dim china belongs to another room.
    cue(B,'F2',57.25,.267,1.18,b=2.987)
    cue(B,'B1',57.28,.48,.94,b=2.311)
    cue(B,'B3',58.442,.442,1.67,shadow=3620,swap=True)
    # A sash lets a little of the same street wash follow us in; no artificial
    # digital silence before the hot glow at the shut office door.
    wash(B,56.272,3.993,-.21,.17,122,862,.005,.45,3.6)
    wash(B,56.774,2.876,.36,.12,725,2554,.0018,.38,4.2)
    # Work echo across the East court. Last dry whisk leads away from the washhouse.
    cue(B,'C1',71.65,.58,1.)
    cue(B,'C2',71.637,.52,1.17,b=2.694,shadow=4150)
    cue(B,'C3',72.372,.679,1.06,b=3.985)
    cue(B,'F3',75.988,.494,.84)
    cue(B,'F2',114.065,.39,1.14,a=1.717,b=4.145,shadow=4700)
    cue(B,'F3',114.45,.225,.79,swap=True,b=1.831)
    return B

def trade(B):
    cue(B,'A1',21.421,.596,1.14)
    cue(B,'A2',21.818,.79,1.08,b=3.18)
    # Fender contact is followed by a little paper in the street above the landing.
    cue(B,'D1',102.837,.84,.82,a=.355,b=4.096)
    cue(B,'D2',104.456,.38,1.07,b=1.63,shadow=4130)
    cue(B,'E1',108.483,.64,.92,b=2.184)
    cue(B,'C4',109.894,.76,.85,b=2.03)
    cue(B,'E2',111.856,.691,1.09)
    # A thin line flexing under the clean parcel, heard again on the cut into the salon.
    cue(B,'F3',113.65,.264,1.11,b=1.239,shadow=3980)
    return B
