"""Backlund 194 s / 24 fps: two motion red-flag screens, not a visual signoff.
No rendering, image exports, source imports or changes to the input. See --help.
"""
from __future__ import annotations
import argparse
import ctypes
from fractions import Fraction
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

# Force all numeric pools to one worker before importing NumPy. Run below
# normal priority; ffmpeg and ffprobe each run alone and with software decode.
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS',
            'NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):
    os.environ[key] = '1'
if os.name == 'nt':
    ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import numpy as np

FPS = 24
W,H = 224,126
# [first, stop) in the final zero-based 24p timeline. clip starts at origin.
PARTS = dict(p01=(240,480),p34=(3648,3840),trialD=(3705,3799))
CLIPS = dict(master=(0,4656,('p01','p34')),R1=(0,792,('p01',)),
             R6=(3624,1032,('p34',)),p01=(240,240,('p01',)),
             p34=(3648,192,('p34',)),trialD=(3705,94,('trialD',)))

def need(ok, message):
    if not ok:
        raise ValueError(message)

def run(cmd):
    flags = subprocess.IDLE_PRIORITY_CLASS if os.name == 'nt' else 0
    p = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True,
                       creationflags=flags, check=False)
    if p.returncode:
        raise ValueError(f'{cmd[0]} failed: ' + p.stderr.decode(errors='replace')[-1100:])
    return p.stdout,p.stderr.decode(errors='replace')

def probe(path,kind):
    need(path.is_file(),f'local file required: {path}')
    cols=('width,height,pix_fmt,r_frame_rate,avg_frame_rate,nb_frames,'
          'start_time,duration,color_range,color_transfer,field_order')
    out,_=run(['ffprobe','-v','error','-threads','1','-protocol_whitelist','file',
               '-select_streams','v:0','-show_entries','stream='+cols,
               '-of','json',str(path)])
    streams=json.loads(out)['streams']
    need(len(streams)==1,'no usable first video stream')
    s=streams[0]
    n=CLIPS[kind][1]
    need(Fraction(s['r_frame_rate'])==FPS==Fraction(s['avg_frame_rate']),
         'requires 24/1 fps; do not retime or use 23.976')
    need(int(s['nb_frames'])==n and abs(float(s['duration'])*FPS-n)<.02,
         f'{kind} requires {n} frames; check clip type, intro, tail and offset')
    need(abs(float(s['start_time']))<.0001,'nonzero starting PTS: check timeline alignment')
    w,h=s['width'],s['height']
    need(9*w==16*h and w>=W,'expected 16:9 image without borders')
    if kind=='master':
        need((w,h)==(3840,2160),'master must be 3840x2160, not a proxy')
    need(s.get('field_order','unknown') in ('progressive','unknown'),'not progressive')
    need(s.get('color_transfer') not in ('smpte2084','arib-std-b67'),'HDR is not calibrated')
    need(s.get('color_range')=='tv' and s['pix_fmt'].startswith('yuv'),
         'requires limited-range YUV video; full or untagged range is not calibrated')
    return w,h,n

def decode(path,offset,n):
    """Accurate input seek, no frame duplication. Check sample PTS post seek."""
    vf=f'scale={W}:{H}:flags=area:in_range=tv:out_range=full,format=gray,showinfo=checksum=0'
    cmd=['ffmpeg','-nostdin','-nostats','-hide_banner','-v','info','-xerror',
         '-hwaccel','none','-threads','1','-filter_threads','1','-protocol_whitelist','file']
    if offset:
        need(offset%FPS==0,'non-integral seek: check clip offset')
        cmd += ['-ss',str(offset//FPS)]
    out,log=run(cmd+['-i',str(path),'-map','0:v:0','-an','-sn','-dn','-vf',vf,
                     '-frames:v',str(n),'-fps_mode','passthrough','-threads','1',
                     '-pix_fmt','gray','-f','rawvideo','pipe:1'])
    need(len(out)==n*H*W,f'short decode, expected {n} frames')
    tb=re.findall(r'config in time_base:\s*(\d+/\d+)',log)
    stamps=re.findall(r'Parsed_showinfo[^\n]*?\bn:\s*(\d+)\s+pts:\s*(-?\d+)',log)
    need(len(tb)==1 and len(stamps)>=n,'unable to validate PTS; check ffmpeg showinfo support')
    dt=Fraction(tb[0])
    for i,(seq,pts) in enumerate(stamps[:n]):
        need(int(seq)==i and abs(int(pts)*dt*FPS-i)<Fraction(1,50),
             f'timestamp gap or misalignment near local frame {offset+i}')
    return np.frombuffer(out,np.uint8).reshape(n,H,W)

def delta(a):
    return np.abs(np.diff(a.astype('f4'),axis=0)).mean((1,2))

def detect(part,samples):
    first,stop=PARTS[part]
    need(samples.shape==(stop-first,H,W),'unexpected sample shape')
    a=samples.astype('f4')
    if part=='p01':
        water=a[:,111:124,9:215]
        wm=delta(water)
        sm=delta(a[:,20:99,4:220])
        slow=(wm<.45)&(sm>1.2)
        pulse=np.abs(np.diff(water.mean((1,2),dtype=np.float64)))
        flags={'water_hold':np.flatnonzero(slow[1:]&slow[:-1])+first+2,
               'water_step':np.flatnonzero(pulse>4)+first+1}
        report=f'min water MAD={wm.min():.3f}; peak water brightness step={pulse.max():.3f}'
    else:
        mean=a.mean((1,2));sd=a.std((1,2));md=delta(a)
        flags={'cab_obscured':np.flatnonzero((mean<48)|(sd<24))+first,
               'cab_delta':np.flatnonzero(md>18)+first+1}
        report=f'min mean={mean.min():.2f}; min sigma={sd.min():.2f}; peak MAD={md.max():.2f}'
    return {key:val.tolist() for key,val in flags.items()},report

def timecode(f):
    return f'{f//86400:02d}:{f//1440%60:02d}:{f//24%60:02d}:{f%24:02d}'

def inspect(path,kind,verbose=True):
    path=Path(path).resolve()
    size=probe(path,kind)
    before=path.stat()
    origin,n,parts=CLIPS[kind]
    if verbose:
        print(f'{kind}: {size[0]}x{size[1]} / 24 fps / {n} frames. Indices zero-based on master.')
    hits=set(); chunks={}
    for part in parts:
        first,stop=PARTS[part]
        a=decode(path,first-origin,stop-first)
        flags,values=detect(part,a)
        chunks[part]=a
        if verbose:
            print(f'{part} f{first}..{stop-1}: {values}')
        for name,ids in flags.items():
            hits.update(ids)
            if verbose:
                print('  '+name+': '+(', '.join(f'f{i} ({timecode(i)})' for i in ids) or 'none'))
    after=path.stat()
    need((before.st_size,before.st_mtime_ns)==(after.st_size,after.st_mtime_ns),
         'input changed during inspection; use a sealed copy')
    return sorted(hits),chunks

# Only the optional regression mode reads these pre-existing review clips.
BASES = (
('axis01/p34.mp4','p34','92fb52d844b9848e7d550edbec23acbd2a31dcef7575fd9a7079841f75a0c80a'),
('axis01/p01.mp4','p01','a860bc7cea42dc86efc034d622fe985aaa46f1defce2880487c653be8f3b46dc'),
('passageB-34.mp4','p34','279bc6b9499722a706803e931e2d6d4adba9e4969b949a7f31f243236aa6986f'),
('trialD-34.mp4','trialD','3bb55ef7de88092118e0618b73f93f931222d3c691aa596b79529d422250d1d7'),
('axis02/p01.mp4','p01','e3fb72735e644f74632ace18b15d21b8488e226f506c146f84defa5a5285d33a'),
('axis02/p34.mp4','p34','8380b127dc39cbf859a2cd625b969e5e1306ef94b93a14b5c1f50fc1181f4627'),
('axis02/R1_000-033.mp4','R1','69234f96dc5bcd6b0a12f634747fa244f5629e7510506fad734821a59419773a'),
('axis02/R6_151-194.mp4','R6','8755a444d92bbf5b988226e04e10f377fc214b38b65b2801f6f5baa07c8b5b23'),
)

def self_test(folder):
    old=None
    good={}
    for name,kind,digest in BASES:
        path=folder/name
        with path.open('rb') as fp:
            need(hashlib.file_digest(fp,'sha256').hexdigest()==digest,'unexpected input: '+name)
        hits,parts=inspect(path,kind,verbose=False)
        if name=='axis01/p34.mp4':
            old=parts['p34']
            primary=detect('p34',old)[0]['cab_obscured']
            need(primary==[3663,*range(3752,3761)],'old collisions were missed')
            need(hits==[*range(3663,3667),*range(3752,3763)],'old difference regression')
        else:
            need(not hits,'unexpected flags: '+name+' '+repr(hits))
        if name.startswith('axis02/p'):
            good.update(parts)
        if kind in ('R1','R6'):
            for key,samples in parts.items():
                need(np.array_equal(samples,good[key]),'seek did not align: '+name)
        print(f'{name}: verified, {len(hits)} flagged frames')
    for frame in (3663,3756):
        y=good['p34'].copy();idx=frame-3648
        y[idx]=old[idx]
        flags,_=detect('p34',y)
        need(flags['cab_obscured']==[frame] and flags['cab_delta']==[frame,frame+1],
             'one-frame insert regression')
    y=good['p01'].copy()
    y[93:95,111:124,9:215]=y[92,111:124,9:215]
    need(detect('p01',y)[0]['water_hold']==[334],'missing hold')
    y=good['p01'].copy()
    y[92,111:124,9:215]+=9
    need(detect('p01',y)[0]['water_step']==[332,333],'missing water pulse')
    print('OK: corrected cabs 0/478, river 0/478 intervals; both reel seeks pixel-exact.')
    print('OK: memory-only single-frame inserts f3663/f3756; water hold f334 and pulse f332/f333.')

def main():
    parser=argparse.ArgumentParser(description=__doc__,
        epilog='Exit codes: 0 = no flags or self-test OK; 1 = review hits; 2 = invalid input / error.')
    parser.add_argument('input',type=Path,nargs='?',help='local sealed MP4; defaults to master (4656 frames, UHD)')
    parser.add_argument('--clip',choices=tuple(CLIPS),default='master',help='explicit input layout')
    parser.add_argument('--frames-out',type=Path,help='optional new .txt: unique flagged global frame numbers only')
    parser.add_argument('--self-test',type=Path,metavar='CUT_DIR',help='read-only regression on original review/cut clips')
    args=parser.parse_args()
    if args.self_test:
        need(args.input is None and args.frames_out is None and args.clip=='master',
             'use --self-test CUT_DIR alone')
        self_test(args.self_test)
        return 0
    need(args.input is not None,'supply INPUT.mp4 or --self-test CUT_DIR')
    if args.frames_out:
        need(args.frames_out.suffix.lower()=='.txt' and not args.frames_out.exists(),
             '--frames-out needs a new .txt path; no overwrites')
    hits,parts=inspect(args.input,args.clip)
    if args.frames_out:
        with args.frames_out.open('x',encoding='ascii',newline='\n') as fp:
            fp.writelines(f'{frame}\n' for frame in hits)
    print('REVIEW FLAGS: '+str(len(hits)) if hits else 'NO AUTOMATIC FLAGS; not visual acceptance.')
    if 'p34' in parts:
        print('Always check f3660..3668 and f3750..3762 inclusive, plus +/-2 around alerts.')
    if 'trialD' in parts:
        print('Partial clip: second crossing only. Inspect f3750..3762 inclusive.')
    if 'p01' in parts:
        print('Play f312..359 at 24 fps. Inspect alerts with the two preceding and following frames.')
    return int(bool(hits))

if __name__=='__main__':
    try:
        sys.exit(main())
    except (OSError,ValueError,TypeError,KeyError,ZeroDivisionError) as error:
        print('NOT CHECKED:',error,file=sys.stderr)
        sys.exit(2)
