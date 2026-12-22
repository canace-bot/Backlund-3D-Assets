import sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'edit'))
from coal import *
from camera import Cam
import bk_arch as arch
ctx=gl.create_standalone_context(require=330)
ctx.enable(gl.DEPTH_TEST)
WIDTH=int(os.environ.get('TESTWIDTH','1152'))
HEIGHT=WIDTH*9//16
fbo=ctx.simple_framebuffer((WIDTH,HEIGHT));fbo.use()
vs="""
#version 330
in vec3 p,n,color; in float mat;
#ifdef INST
in vec3 center,a,b,c;
#endif
out vec3 C,N,P;flat out int M;
uniform vec3 eye,R,U,Z;uniform float fl,t;
void main(){
#ifdef INST
  P=mat3(a,b,c)*p+center;N=normalize(mat3(normalize(a),normalize(b),normalize(c))*n);
#else
  P=p;N=n;
#endif
  C=color;M=int(mat+.5);
  P.z+=t*.00000001;
  vec3 d=P-eye; float w=-dot(Z,d);
  gl_Position=vec4(fl*vec2(dot(R,d)*1.125,dot(U,d)*2.),w*1.0001-.2,w);
}"""
fs="""
#version 330
in vec3 C,N,P;flat in int M;
uniform vec3 eye;
out vec4 frag;
void main(){
 vec3 n=normalize(N),l=normalize(vec3(-.58,-.41,.74));
 vec3 v=normalize(eye-P);
 float occ=.3+.2*max(n.z,0.)+.53*max(dot(n,l),0.);
 vec3 c=C*(vec3(.1,.14,.2)+vec3(1.03,.97,.89)*occ);
 if(M==2)c+=.49*pow(max(dot(normalize(v+l),n),0.),28.)*vec3(1.,.86,.67);
 if(M==4 || M==5 || M==7 || M==16)c=C*(M==5?1.2:1.);
 
 c=mix(c,vec3(.4,.38,.34),smoothstep(90.,1130.,distance(P,eye))*.84);
 frag=vec4(c,1);
}"""
progs=[ctx.program(vertex_shader=(vs.replace('#version 330','#version 330\n#define INST') if i else vs),fragment_shader=fs) for i in range(2)]
s=Shapes();arch.fixed(s)
s.box((0.,0.,-5.6),(3100,2400,1.97),'586066',9)
slot=[]
def mesh(a):
    return ctx.vertex_array(progs[0],[(ctx.buffer(a.astype('f4').tobytes()),'3f 3f 3f 1f','p','n','color','mat')])
slot.append((mesh(arch.mesh()),1))
base=[ctx.buffer(p.tobytes()) for p in primitives()]
def inst(S):
    l=[]
    for v,arr in zip(base,S.freeze()):
        if arr.size:
            b=ctx.buffer(arr.tobytes())
            vao=ctx.vertex_array(progs[1],[(v,'3f 3f','p','n'),(b,'3f 3f 3f 3f 3f 1f /i','center','a','b','c','color','mat')])
            l.append((vao,len(arr)))
    return l
slot+=inst(s)
def render(t):
    cam=Cam(t);fbo.clear(.4,.38,.34)
    for pg in progs:
        for name,q in (('eye',cam.eye),('R',cam.r),('U',cam.u),('Z',cam.z),('fl',cam.fl),('t',t)):
            pg[name].value=tuple(q) if isinstance(q,np.ndarray) else q
    S=Shapes();arch.moving(S,t)
    for vao,k in slot+inst(S):vao.render(instances=k)
    im=Image.frombytes('RGB',(WIDTH,HEIGHT),fbo.read(components=3)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    im.save(f'arch-{t:.2f}.jpg',quality=96)
    return im
times=list(map(float,sys.argv[1:])) or [23.,25.,27.,28.92,30.,31.47,33.7,34.9,36.,37.64,38.5,39.25,40.53,43.,61.15,68.0]
w=496;h=w*9//16
sheet=Image.new('RGB',(w*2,(h+20)*((len(times)+1)//2)),(12,14,16));draw=ImageDraw.Draw(sheet)
for i,t in enumerate(times):
    im=render(t)
    x=i%2*w;y=i//2*(h+20)
    sheet.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y))
    draw.text((x+4,y+h+2),f'{t:05.2f}',fill='white')
sheet.save('render.jpg',quality=95)
