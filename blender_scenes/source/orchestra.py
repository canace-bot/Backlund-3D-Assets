"""A small offline player for the CC0 VSCO 2 Community Edition acoustic library."""
from acoustics import *
from timeline import start,places
import re, csv, mido, warnings
from fractions import Fraction
from collections import defaultdict
warnings.filterwarnings('ignore',category=wavfile.WavFileWarning)
library=base/'assets/VSCO'
# Instrument, sample family, seating, general MIDI program for the editable reduction.
seats={
 'vn':('Strings/Violin Section',-.45,48),'va':('Strings/Viola Section',.197,48),
 'vc':('Strings/Cello Section',.368,42),'cb':('Strings/Solo Contrabass',.187,43),
 'hn':('Brass/F Horn',-.229,60),'tb':('Brass/Tenor Trombone',.238,57),
 'cl':('Woodwinds/Clarinet',-.146,71),'ob':('Woodwinds/Oboe',.073,68),
 'fl':('Woodwinds/Flute',-.33,73),'hp':('Strings/Harp',-.397,46),
 'gl':('Percussion/Glock',.407,10),'ti':('Percussion/Timpani',-.145,47)}
# Calibrated pitches. Harp files use C4 for middle C, most other folders use C3.
def number(note):
    if not isinstance(note,str):return note
    return 12*(int(note[-1])+1)+{'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}[note[0]]+('#' in note)-('b' in note)

@lru_cache(None)
def index(inst):
    family=inst[:2]
    samples=[]
    art={'p':'pizz','s':'spic','t':'trem','r':'roll'}.get(inst[2:],'sus')
    for path in (library/seats[family][0]).rglob('*.wav'):
        name=path.stem
        if family=='ti':
            if ('Roll' in name)!=(art=='roll'):continue
            root=[41.8,46.9,49.5,52.4,54.6][int(name[7])-1]
        else:
            if family in ('vn','va','vc','cb') and art not in path.parent.name.lower():continue
            note=re.search(r'_([A-G]#?\d)(?:_|$)',name)[1]
            root=number(note)+(0 if family=='hp' else 12)
        match=re.search(r'_v(\d+)',name)
        layer=int(match[1]) if match else 1
        rr=re.search(r'_rr(\d+)',name,re.I)
        samples.append((root,layer,int(rr[1]) if rr else 1,path))
    return samples

@lru_cache(36)
def sample(path):
    sr,x=wavfile.read(path)
    y=x.astype('f')/np.float32(np.iinfo(x.dtype).max)
    return sr,y

cues=[]
def n(inst,t,key,hold,dyn=.5,contour=0):
    for note in key.split() if isinstance(key,str) else (key,):
        cues.append((t,inst,number(note),hold,dyn,contour))

def perform():
    groups={part:blank() for part in ['Strings','Winds','Brass','Plucked','Drums']}
    rng=np.random.default_rng(1349)
    takes=[]
    strikes=defaultdict(int)
    for t,inst,key,dur,dyn,swell in sorted(cues):
        family=inst[:2]
        pan=seats[family][1]
        section='Plucked' if family in ['hp','gl'] else 'Drums' if family=='ti' else 'Winds' if family in ['cl','ob','fl'] else 'Brass' if family in ['hn','tb'] else 'Strings'
        options=index(inst)
        wanted=2 if inst=='ti' and dyn<.82 else max(x[1] for x in options)
        if dyn<.597:wanted=min(x[1] for x in options)
        elif .597<=dyn<.794:wanted=min(2,max(x[1] for x in options))
        rr=strikes[inst,key]%2+1
        strikes[inst,key]+=1
        pitch,layer,variant,path=min(options,key=lambda e:(abs(key-e[0])+.579*abs(wanted-e[1]),abs(rr-e[2])))
        sr,orig=sample(path)
        long=inst in ('vn','va','vc','cb','vnt','vat','vct','hn','tb','fl','cl','ob','tir')
        # Preserve natural bow changes, stagger note starts within each section.
        semis=key-pitch+rng.normal(0,.025 if long else .051)
        factor=2**(semis/12)
        source=orig[:int(sr*factor*(dur+1.871))]
        y=eq(source,27 if family in ('cb','tb','ti') else 61,0)
        block=220
        env=np.sqrt(np.mean(y[:len(y)//block*block].reshape(-1,block*2)**2,axis=1))
        if long:
            first=np.flatnonzero(env>np.percentile(env,82)*.38)[0]
            head=max(0,first-27)*block
            lead=min(27,first)*block/(sr*factor)*.712
            attack=min(.224,dur*.246)
            tail=min(.36,dur*.33+.058)
        else:
            first=np.flatnonzero(env>env.max()*.142)[0]
            head=max(0,first-4)*block
            lead=min(4,first)*block/(sr*factor)
            attack=.0034
            tail=.093 if inst.endswith('s') else min(.92,dur*.44)
        y=y[head:head+int((dur+lead+tail)*sr*factor)]
        ratio=Fraction(rate/(sr*factor)).limit_denominator(698)
        y=signal.resample_poly(y,ratio.numerator,ratio.denominator,axis=0).astype('f')
        # Match the strong portion of each sample, retaining the recorded transients.
        w=1440
        rms=np.sqrt(np.mean(y[:len(y)//w*w].reshape(-1,w*2)**2,axis=1))
        natural=np.max(rms) if not long else np.percentile(rms,84)
        strength=-49+24*dyn+rng.normal(0,.56)
        if family in ['cb','ti']:strength+=1.76
        if family in ['gl','fl','ob','vn']:strength-=1.43
        if not long:strength+=1.31
        y*=db(strength)/natural
        if long:
            phase=np.linspace(0,1,len(y),dtype='f')
            y*=db(np.sin(np.pi*phase)*1.87+swell*(phase-.594))[:,None]
        edge(y,attack,min(tail,len(y)/rate*.49))
        width=.72 if section=='Strings' else .501
        y=width*y+(1-width)*np.mean(y,axis=1)[:,None]
        y=balance(y,pan+rng.uniform(-.098,.098))
        on=t+rng.normal(0,.017 if long else .0081)-lead
        place(groups[section],on,y)
        takes.append([round(t,5),inst,key,dur,round(dyn,3),swell,str(path.relative_to(library)).replace(chr(92),'/'),round(semis,4),round(on,6)])
    with (base/'edit/parts.csv').open('w',encoding='utf-8-sig',newline='') as fd:
        out=csv.writer(fd)
        out.writerow(['time','part','note','hold','dynamic','swell_dB','sample','transpose','audio_in'])
        out.writerows(takes)
    room=blank()
    for part,y in groups.items():
        room+=y*db({'Strings':-10.1,'Winds':-10.5,'Brass':-9.1,'Plucked':-8.2,'Drums':-10.88}[part])
        save(part,y)
    room=reflect(room,'stage')[:len(room)]
    save('Hall',room)
    music=sum(groups.values())+room
    save('Score',edge(music,.317,.985))
    print(len(takes),'cues',len({r[6] for r in takes}),'different takes')

def midi(meter):
    song=mido.MidiFile(ticks_per_beat=960,charset='utf8')
    cond=song.add_track('Backlund / The Wrong Way Round')
    offsets=np.cumsum([0]+[k[1] for k in meter])
    seconds=[k[0] for k in meter]+[duration]
    def pos(t):return round(960*np.interp(t,seconds,offsets))
    last=0
    for j,(a,beats,numer) in enumerate(meter):
        tick=int(960*offsets[j])
        cond.append(mido.MetaMessage('set_tempo',tempo=round(1e6*(seconds[j+1]-a)/beats),time=tick-last))
        last=tick
        cond.append(mido.MetaMessage('time_signature',numerator=numer,denominator=4))
        cond.append(mido.MetaMessage('marker',text=next((places[k] for k,t in start.items() if t==a),'The bell')))
    cond.append(mido.MetaMessage('end_of_track',time=pos(duration)-last))
    for inst in sorted(set(x[1] for x in cues)):
        track=song.add_track(inst)
        family=inst[:2]
        channel=list(seats).index(family)
        if channel>=9:channel+=1
        if len(inst)==3 and inst[-1] in 'pt':channel=13 if inst[-1]=='p' else 14
        program=45 if inst.endswith('p') and inst!='hp' else 44 if inst.endswith('t') else seats[family][2]
        track.append(mido.Message('program_change',program=program,channel=channel))
        events=[]
        for at,part,key,d,dyn,_ in cues:
            if part!=inst:continue
            events.append((pos(at),key,round(22+dyn*98)))
            events.append((pos(at+d),key,0))
        last=0
        for tick,key,vel in sorted(events):
            track.append(mido.Message('note_on' if vel else 'note_off',channel=channel,note=key,velocity=vel,time=tick-last))
            last=tick
    song.save(base/'edit/Backlund.mid')
