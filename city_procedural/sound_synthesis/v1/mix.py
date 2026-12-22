from parts import *
opt=argparse.ArgumentParser()
opt.add_argument('--out',default='beta')
opt.add_argument('--rebuild',action='store_true')
opt.add_argument('--stems',action='store_true')
opt.add_argument('--lossless',action='store_true')
opt=opt.parse_args()
out=P/opt.out;out.mkdir(exist_ok=True)
cuts=[0,8,16,24,32,40,46,54,62,68,75,82,90,98,106,113,120]
cue=[*zip(cuts[:-1],cuts[1:]),(11.90,13.20),(16.60,18.63),(44.2,45.24),(64.67,64.96),(65.32,66.54),(71.20,71.85),(100.9,103.7),(109.3,110.16),(111.11,112.66),(113.3,116.5),(118.44,119.96),(0,120)]
labels=[p[2] for p in parts]
if opt.rebuild:
    for k in range(1,11):make(k)
seed(77777)
u=T(120)
def limit(data,ceiling=.7):
    peak=ndi.maximum_filter1d(np.max(abs(data),axis=1),round(.064*SR))
    v=np.minimum(1.,ceiling/(peak+1e-11))
    for d in (.033,.013,.007): v=ndi.uniform_filter1d(v,round(SR*d))
    return v
def curve(k):
    # Frame-accurate acoustic perspective at cuts plus acoustic bridges.
    mult=[1.16,.76,.78,.78,.68,.94,.73,.95,.85,.69][k-1]
    if k==1:return mult*env(u,0,1.21,6.91,1,8.16,.75,15.91,.53,23.89,.64,26.21,.87,31.53,.79,32.17,.64,39.77,.69,40.41,.91,45.67,.74,46.41,.84,53.06,.81,54.32,.64,62,.92,63.77,.87,64.68,.46,66.84,.94,68,.66,74.52,.75,81.38,.81,83.48,.67,89.65,.8,92.49,.96,98.06,.81,104.73,.7,110.2,.69,113,.84,120,.72)
    if k==4:return mult*env(u,0,.96,32,.92,40,1.09,45,1.02,52,.97,62,.91,81.25,.85,82.31,1,89.42,1.01,91,.44)
    if k==7:return mult*env(u,0,.73,7,.73,30,.97,32,.99,39.7,.93,41,.67,75,.91,98,.98,101,.98,105,.81,112,.86)
    if k in (8,9,10):
        w=env(u,0,1.12,6.75,.99,11.73,.89,16,.92,22,.98,24,1,31.67,.89,32.33,.85,36,.84,39,.93,40,1,44.32,.84,45.75,.78,46.64,.99,53,.91,58,.85,61.77,1.08,64.45,.81,65.21,.55,67.76,.86,70.34,.93,72.41,.81,74,.94,79,.88,81,.93,82,.92,86,.94,89,.96,90.2,1.03,94.1,.96,98,.89,101,.83,105,.87,108,.88,113,.92,117,.82,120,.45)
        return mult*w*env(u,0,.90,1.04,.91,2.64,1.,7.2,.92,8.5,.87,11.85,.83,16.68,.88,22,.92,24.,.87,30.21,.85,31.88,.80,32.11,.57,33.41,.75,38.91,.86,40.8,.92,43.41,.97,46.51,.85,52.39,.85,54.66,.86,60.65,.87,62.49,1.,64.7,.75,67.8,.74,68.3,.88,70.75,.74,71.28,.43,71.85,.56,72.53,.87,74.8,.86,81.23,.77,84.32,.88,89.51,.88,90.84,1.01,95.34,.91,98.76,.86,100.81,.62,101.48,.50,102.75,.72,105.83,.89,108.65,.68,112.,.78,113.33,.96,120,.94)
    return np.full(len(u),mult,dtype=F)
factor=s(u,0,.086)*(1-s(u,117.94,119.941))
for at,b,c,d,amount in [(39.75,40.17,40.32,40.72,.13),(44.37,44.93,45.12,45.24,.62),(64.62,64.73,64.94,65.24,.74),(70.96,71.26,71.72,71.95,.09),(89.53,89.95,89.989,90.31,.18),(108.87,109.33,109.46,109.79,.61),(109.83,110.83,112.31,113.26,.88)]:
    factor*=1-amount*s(u,at,b)*(1-s(u,c,d))
def slice_(a,b):return slice(round(a*SR),round(b*SR))
raw=stereo()
for k in range(1,11):
    y=np.load(cache(k),mmap_mode='r')
    raw+=y*(factor*curve(k))[:,None]
def master(raw):
    file=P/'cache'/'working.wav'
    wavfile.write(file,SR,raw)
    info=report(file)
    print('Input',info,flush=True)
    pre=10**((-15.43-info['input_i'])/20)
    vol=limit(raw*pre,10**(-2.96/20))
    print('Gain dB',db(pre),'Max reduction dB',db(vol.min()),'99th',db(np.quantile(vol,.01)),flush=True)
    return pre*vol
gain=master(raw)
mix=raw*gain[:,None]
masterfile=out/'Backlund.wav'
wav(masterfile,mix)
m=report(masterfile)
print('Master',m,flush=True)
if opt.lossless:
    ff('-i',masterfile,'-c:a','flac','-compression_level','8','-metadata','title=雾都余烬',out/'Embers.flac')
ff('-i',masterfile,'-c:a','aac','-b:a','192k',out/'transport.m4a')
aac=report(out/'transport.m4a')
print('AAC',aac,flush=True)
mono=np.mean(mix,axis=1)
phone=bp(mono,205,6150,3)
checks={'out':opt.out,'master':m,'aac':aac,'stems':labels,'sha256':sha(masterfile),'rate':SR,'samples':N,'duration':LEN,'intervals':[]}
for a,b in cue:
    j=slice_(a,b)
    level=db(rms(mix[j]))
    checks['intervals'].append(dict(seconds=f'{a}-{b}',rms=round(level,2),peak=round(db(abs(mix[j]).max()),2),mono_db=round(db(rms(mono[j]))-level,2),phone_rms=round(db(rms(phone[j])),2),stem_rms=[]))
for k in range(1,11):
    y=np.load(cache(k),mmap_mode='r')*(factor*curve(k)*gain)[:,None]
    if opt.stems:
        wav(out/('%02d-%s.wav'%(k,labels[k-1])),y)
    for (a,b),line in zip(cue,checks['intervals']):
        ysub=y[slice_(a,b)]
        line['stem_rms'].append(round(db(rms(ysub)),1))
for item in checks['intervals']:print(*item.values())
(out/'mix.json').write_text(json.dumps(checks,indent=2),encoding='utf8')

