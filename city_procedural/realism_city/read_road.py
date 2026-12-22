"""Decoded temporal continuity on the actual files. World-plane tracking only on surveyed road surfaces.
Clip out both coach tracks, sidewalks, grade and non-road planes. Water or aerial is not assessed by this check.
"""
import subprocess,numpy as np,hashlib,math,json
from pathlib import Path
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parent/'review'/'bend'
survey=np.load(P.parent/'field.npy')
def norm(v):return v/np.linalg.norm(v)
def bend():
    x=np.arange(108.,187.,.15)
    ij=(np.column_stack([x,np.full_like(x,392.)])+[1650,1150])/4.
    u,v=ij.astype(int).T;i,j=(ij-ij.astype(int)).T
    q=survey[v,u]*(1.-i[:,None])+survey[v,u+1]*i[:,None]
    r=survey[v+1,u]*(1.-i[:,None])+survey[v+1,u+1]*i[:,None]
    q=q*(1.-j[:,None])+r*j[:,None]
    return x+q[:,0],392.+q[:,1]
def mat(rec):
    p=np.array(rec['eye']);f=np.array(rec['aim']);B=norm(p-f)
    R=norm(np.cross([0.,0.,1.],B));U=np.cross(B,R)
    return p,R,U,B,2160*rec['fl']
xc,yc=bend()
roi=(1320,1500,1040,652)
X,Y,W,H=roi
xx,yy=np.meshgrid(np.arange(0,W,3)+.5,np.arange(0,H,3)+.5)
def measure(old,new,m,c):
    A,R,U,B,F=c;X0=(xx+X-1920)/F;Y0=(1080-yy-Y)/F
    ray=X0[:,:,None]*R+Y0[:,:,None]*U-B
    pts=A+ray*(-A[2]/ray[:,:,2,None])
    rel=pts[:,:,1]-np.interp(pts[:,:,0],xc,yc)
    mask=(np.abs(rel)<1.324)&(pts[:,:,0]>118.)&(pts[:,:,0]<187.)
    P=pts[mask];a=xx[mask].astype(int);b=yy[mask].astype(int)
    A,R,U,B,F=m
    off=P-A;d=-off@B;u=(off@R)*F/d+1920-X-.5;v=1080-(off@U)*F/d-Y-.5
    keep=(u>.0)&(v>.0)&(u<W-1.01)&(v<H-1.01)
    u=u[keep];v=v[keep];ix=u.astype(int);iy=v.astype(int);rx=u-ix;ry=v-iy
    col=new[b[keep],a[keep]].astype(float)
    before=old[iy,ix]*(1-rx)*(1-ry)+old[iy,ix+1]*rx*(1-ry)+old[iy+1,ix]*(1-rx)*ry+old[iy+1,ix+1]*rx*ry
    err=abs(before-col)
    return np.column_stack([col,before,err,P[keep,0]])
def report(g):
    return dict(n=len(g),mean=float(g[:,0].mean()),p95=float(np.percentile(g[:,2],95)),p99=float(np.percentile(g[:,2],99)),high=float((g[:,2]>11).mean()*1000))
out={};ref=None
board=Image.new('L',(W,166*6));indices=[7,15,25,38,58,68]
for j,name in enumerate(('run2','run3')):
    blob=(P/(name+'-curve.json')).read_bytes()
    if ref is not None:assert ref==blob
    ref=blob;cams=[mat(x) for x in json.loads(blob)]
    args=['ffmpeg','-loglevel','error','-xerror','-nostdin','-threads','3','-i',str(P/(name+'.mp4')),'-vf',f'crop={W}:{H}:{X}:{Y}','-pix_fmt','gray','-f','rawvideo','pipe:1']
    proc=subprocess.Popen(args,stdout=subprocess.PIPE)
    vals=[];frames=[]
    for i in range(72):
        raw=proc.stdout.read(W*H);assert len(raw)==W*H
        a=np.frombuffer(raw,np.uint8).reshape(H,W)
        if i:
            q=measure(prev,a,cams[i-1],cams[i]);vals.append(q);frames.append(report(q) if len(q) else None)
        prev=a
        if i in indices:board.paste(Image.fromarray(a[389:555,520:1040]),(520*j,166*indices.index(i)))
    assert len(proc.stdout.read())==0 and proc.wait()==0
    allz=np.vstack(vals)
    early=allz[allz[:,3]<142.];turn=allz[allz[:,3]>=142.]
    stat=dict(decoded=72,file_sha256=hashlib.sha256((P/(name+'.mp4')).read_bytes()).hexdigest(),full=report(allz),before=report(early) if len(early) else None,bend=report(turn) if len(turn) else None)
    out[name]=dict(stat=stat,frames=frames);print(name,stat,flush=True)
(P/'roadRead.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
board.save(P/'roadRead.png')
