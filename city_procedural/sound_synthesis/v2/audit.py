"""Decode, compare each stem, and build 16 kHz mono-band evidence for listening."""
from make import *
from zipfile import ZipFile,ZIP_DEFLATED
import sys
from collections import defaultdict
def read(p,s):
    with wave.open(str(p)) as w:
        assert w.getnchannels()==2 and w.getsampwidth()==3 and w.getframerate()==48000 and w.getnframes()==size(s.seconds)
    sr,z=wavfile.read(p)
    assert sr==FS and z.shape==(size(s.seconds),2) and z.dtype==np.int32
    return z.astype(np.float64)/2**31
def take(picks,path):
    out=ROOT/path
    assert path.isidentifier() and out.exists()
    data=[];parts=defaultdict(list);fingerprints={}
    for s in slips:
        if picks and s.name[:2] not in picks:continue
        files=[out/sub/(s.name+'.wav') for sub in ['direct','return','spot']]
        a,b,y=(read(f,s) for f in files)
        for f in files:fingerprints[str(f.relative_to(out).as_posix())]=dict(sha256=sha(f),bytes=f.stat().st_size)
        m=y.mean(axis=1);phone=filt(m,205,6150,3)
        diff=db(rms(a+b-y));loss=db(rms(m)/rms(y));loss2=db(rms(phone)/rms(y))
        peak=db(tp(y));dbfs=db(rms(y))
        corr=float(np.corrcoef(y.T)[0,1])
        q=s.frame*2000
        anchor=db(rms(y[q:q+4800]))
        tail=db(rms(y[-4800:]))
        head=db(rms(y[:3600]))
        err=np.max(abs(y-a-b))
        assert (err<=2.**-23+1e-10 and diff< -136 and abs(peak-s.peak)<.03 and loss>-3.6 and loss2>-12 and anchor> -63), (s.name,locals().get('anchor'),diff,err,loss,loss2,peak)
        data.append(dict(name=s.name,seconds=s.seconds,dbtp=peak,rms_dbfs=dbfs,fold_loss_db=loss,band_change_db=loss2,correlation=corr,combination_error_dbfs=diff,max_error_lsb=err*2**23,anchor_dbfs=anchor,last_100ms_dbfs=tail,first_75ms_dbfs=head))
        print(f'{s.name:12} peak {peak:5.1f} RMS {dbfs:5.1f}  mono {loss:4.1f} phone {loss2:4.1f}  corr {corr:.2f}  mark {anchor:5.1f}  end {tail:5.1f} sum {diff:.1f}',flush=True)
        # Listening only: normalise each sample for audition (not the production files).
        probe=sg.resample_poly(phone,1,3)
        parts[s.name[0]].append(probe*(.78/np.max(abs(probe))))
    for key,group in parts.items():
        x=np.concatenate(group)
        wavfile.write(out/('listen-'+key+'.wav'),16000,(32767*x).clip(-32767,32767).astype('<i2'))
    if picks:return
    report=dict(measures=data,files=fingerprints,bytes=sum(x['bytes'] for x in fingerprints.values()),duration_catalog=sum(s.seconds for s in slips),comments='phone = mono fold with 205-6150 Hz bandpass. L/R is not separately normalised. No voice or music in inserts.')
    (out/'readback.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    with ZipFile(out/'source.zip','w',ZIP_DEFLATED) as z:
        for name in ['grain.py','district.py','make.py','audit.py','NOTES.txt']:
            if (ROOT/name).exists():z.write(ROOT/name,name)
        for n in ['geographic-cues.csv','geographic-cues.json','readback.json']:z.write(out/n,'reference/'+n)
    print(report['bytes'],report['duration_catalog'],sha(out/'source.zip'))
if __name__=='__main__':take(set(sys.argv[2:]),sys.argv[1] if len(sys.argv)>1 else 'replay')
