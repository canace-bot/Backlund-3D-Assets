from parts import *
opt=argparse.ArgumentParser()
opt.add_argument('--out',default='beta')
opt.add_argument('--rebuild',action='store_true')
opt.add_argument('--stems',action='store_true')
opt.add_argument('--lossless',action='store_true')
opt=opt.parse_args()
out=P/opt.out;out.mkdir(exist_ok=True)
cuts=[0,10,21,32,43,51,64,78,87,96,105,116,126,135,144,149,159]
beats=[0,10,21,24.25,32,36,40.5,43,51,53.75,57.25,59.5,64,69,72,75.5,78,87,89,96,102,105,108,111,114,116,118,126,135,144,149,159]
cue=[*zip(beats[:-1],beats[1:]),(15.36,17.26),(24.831,27.42),(41.917,42.4),(58.44,58.84),(62.93,63.20),(91.97,92.16),(92.22,92.49),(92.94,93.58),(99.072,99.696),(109.89,110.17),(138.2625,140.47),(146.34,146.71),(147.45,148.6),(149.28,153.06),(157.06,158.8),(0,159)]
labels=[p[2] for p in parts]
if opt.rebuild:
    for k in range(1,13):make(k)
seed(77777)
u=T(LEN)
def limit(data,ceiling=.7):
    peak=ndi.maximum_filter1d(np.max(abs(data),axis=1),round(.064*SR))
    v=np.minimum(1.,ceiling/(peak+1e-11))
    for d in (.033,.013,.007): v=ndi.uniform_filter1d(v,round(SR*d))
    return v
def curve(k):
    m=[1.13,.77,.78,.79,.69,.96,.74,.962,.815,.705,1.,1.][k-1]
    if k==1:return m*env(u,0,1.105,8.63,.872,10.23,.77,20.52,.55,21,.42,24.24,.51,31.9,.64,34.21,.89,39.52,.77,40.6,.59,42.61,.67,43.36,.63,50.77,.68,51.41,.85,56.5,.71,57.28,.28,59.39,.24,59.66,.91,63.77,.73,64.2,.84,70.39,.67,72.22,.48,76.59,.68,78.34,.62,86.34,.68,87.14,.86,89,.91,91.69,.84,92.11,.45,94.65,.92,96,.67,101.51,.76,104.71,.71,107.38,.79,111.4,.61,113.84,.55,114.26,.16,115.85,.18,116.28,.84,119.48,.68,125.65,.79,128.66,.93,135.06,.83,142.53,.72,147.11,.71,149,.8,159,.65)
    if k==2:return m*env(u,0,1.,20.46,.94,21.08,.27,22.61,.03,91,.76,96,1.,101.95,.97,102.31,.42,104.32,.46,105,.79,109,.74,113.73,.49,114.14,.085)
    if k==3:return m*env(u,0,.82,21,.73,23.91,.79,24.48,1.,31.57,1.,32.19,.42)
    if k==4:return m*env(u,0,.96,32,.94,40.2,.84,41.39,.71,51,.74,59.3,1.04,63.4,.99,70.11,.86,87,.96,108,.77,113,.69,116,.8,118.31,.934,125.42,.934,127,.44)
    if k==5:return m*env(u,78,1.,87.3,.91,105,.98,107.763,.95,108.3,.59,109.87,.46,111.5,.42,113.64,.42,114.12,.07)
    if k==6:return m*env(u,0,1.,64,1.,69,.81,71.86,.58,76,1.,96,1.)
    if k==7:return m*env(u,0,.74,8,.73,40,.94,43,.98,50.7,.94,51.21,.67,57.18,.18,59.55,.61,75,.91,100,.86,135,.99,138.28,.98,142.87,.82,149,.89)
    if k in (8,9,10):
        # Allow a handbell, a pen nib, an unseen saucer and rubbed cloth to
        # occupy the foreground without superimposing another sound wall.
        return m*env(u,0,1.,1.3,1.01,3.3,.96,8.99,.92,10.65,.86,15.27,.71,17.54,.81,20.81,.66,21.39,.42,23.61,.46,24.15,.76,30,.88,32,.89,37,.75,39.3,.74,40.52,.57,41.72,.31,42.5,.39,43.1,.52,44.43,.61,49.91,.79,50.89,.85,51.33,.482,53.7,.68,55.17,.736,56.64,.706,57.21,.443,59.28,.39,59.77,.77,61.37,.84,62.88,.77,63.34,.63,64.35,.93,68.39,.84,70.19,.71,71.68,.45,72.31,.455,74.9,.56,75.85,.686,76.72,.769,78.26,.74,82.48,.75,86.43,.92,87.29,.86,89.57,.79,92.17,.52,92.73,.37,95.67,.65,96.24,.81,98.65,.71,99.19,.36,99.71,.45,100.41,.73,101.82,.81,102.52,.45,104.31,.46,105.08,.69,107.49,.72,108.36,.42,110.59,.45,111.786,.494,113.41,.625,114.08,.697,115.69,.746,116.47,.811,118.12,.783,122.34,.78,125.51,.825,126.24,.96,130.63,.87,135.13,.78,138.12,.52,138.91,.43,140.35,.64,143.77,.78,145.83,.59,148.47,.66,149.39,.93,154.71,.82,159,.44)
    return np.full(len(u),m,dtype=F)
factor=s(u,0,.086)*(1-s(u,156.94,158.954))
for at,b,c,d,amount in [(50.74,51.14,51.24,51.55,.13),(62.37,62.93,63.12,63.24,.62),(92.063,92.182,92.436,92.774,.74),(98.84,99.13,99.552,99.88,.082),(125.53,125.95,125.989,126.31,.18),(146.05,146.38,146.48,146.71,.61),(146.735,147.455,148.58,149.36,.88)]:
    factor*=1-amount*s(u,at,b)*(1-s(u,c,d))
def slice_(a,b):return slice(round(a*SR),round(b*SR))
raw=stereo()
for k in range(1,13):
    y=np.load(cache(k),mmap_mode='r')
    raw+=y*(factor*curve(k))[:,None]
def master(raw):
    file=P/'cache'/'working.wav'
    wavfile.write(file,SR,raw)
    info=report(file)
    print('Input',info,flush=True)
    pre=10**((-15.39-info['input_i'])/20)
    vol=limit(raw*pre,10**(-3.24/20))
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
for k in range(1,13):
    y=np.load(cache(k),mmap_mode='r')*(factor*curve(k)*gain)[:,None]
    if opt.stems:
        wav(out/('%02d-%s.wav'%(k,labels[k-1])),y)
    for (a,b),line in zip(cue,checks['intervals']):
        ysub=y[slice_(a,b)]
        line['stem_rms'].append(round(db(rms(ysub)),1))
for item in checks['intervals']:print(*item.values(),flush=True)
(out/'mix.json').write_text(json.dumps(checks,indent=2),encoding='utf8')

