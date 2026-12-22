"""The Soot Meridian | independent native-resolution cinematography in OpenGL 3.3."""
from camera import *
import importlib,importlib.util,copy
import bk_city as city
def read(name):return (HERE/'src'/(name+'.glsl')).read_text(encoding='utf-8-sig')
def variants(shader,*args):
    return shader.replace('#version 330','#version 330\n'+'\n'.join('#define '+i for i in args))
def uniform(prog,**fields):
    for k,v in fields.items():
        if k not in prog:continue
        if isinstance(v,np.ndarray):
            prog[k].write(np.ascontiguousarray(v,dtype='f4').tobytes())
        else:prog[k].value=v
def camera_to(shader,c):
    uniform(shader,eye=c.eye,R=c.r,U=c.u,B=c.z,fl=c.fl,zNear=c.near,zFar=c.far,t=float(c.t),shot=c.id)
def visible(a,c,maxdist=3300.,extra=6.,pad=False):
    d=a[:,:3]-c.eye.astype('f4')
    x,y,z=d.T
    def dot(v):return x*float(v[0])+y*float(v[1])+z*float(v[2])
    dep=dot(-c.z);half=dep*(.5/c.fl)
    return (dep>-extra)&(dep<maxdist)&(np.abs(dot(c.r))<half*1.78+extra)&(np.abs(dot(c.u))<half+extra)
def texture(c,size,comp=4,dtype='f2'):
    a=c.texture(size,comp,dtype=dtype)
    a.filter=(gl.LINEAR,gl.LINEAR);a.repeat_x=a.repeat_y=False;return a
def cloudmap(c):
    # Seamless multi-octave field from independent stationary noise.
    path=HERE/'temp'/'fractal.bin';n=1024
    if not path.exists():
        from PIL import Image
        rng=np.random.default_rng(8871);f=np.zeros((n,n),'f4')
        for k,h in zip([6,12,24,48,96,192,384,768],[.30,.256,.172,.106,.073,.049,.029,.015]):
            a=rng.integers(0,256,(k,k),'u1')
            q=Image.fromarray(np.tile(a,(3,3))).resize((n*3,n*3),Image.Resampling.BICUBIC)
            f+=np.asarray(q.crop((n,n,2*n,2*n)),dtype='f4')*h
        path.write_bytes(np.clip((f-127)*1.52+127,0,255).astype('u1').tobytes())
    tex=c.texture((n,n),1,path.read_bytes());tex.build_mipmaps();return tex
class Bag:
    def __init__(self,studio,raw=False,primitive=None):
        self.n=0;self.raw=raw;ctx=studio.c
        self.v=ctx.buffer(reserve=4096,dynamic=True)
        if raw:
            self.va=ctx.vertex_array(studio.raw,[(self.v,'3f 3f 3f 1f','pos','normal','color','mat')])
            self.sh=ctx.vertex_array(studio.raw_shadow,[(self.v,'3f 28x','pos')])
        else:
            self.va=ctx.vertex_array(studio.geom,[(primitive,'3f 3f','pos','normal'),(self.v,'3f 3f 3f 3f 3f 1f /i','origin','xx','yy','zz','color','mat')])
            self.sh=ctx.vertex_array(studio.unit_shadow,[(primitive,'3f 12x','pos'),(self.v,'3f 3f 3f 3f 16x /i','origin','xx','yy','zz')])
    def upload(self,data):
        self.n=len(data)
        if self.n:
            a=np.ascontiguousarray(data,'f4')
            if self.v.size<a.nbytes:self.v.orphan(a.nbytes+4096)
            self.v.write(a)
    def draw(self,sh=False):
        if self.n:
            vao=self.sh if sh else self.va
            if self.raw:vao.render(vertices=self.n)
            else:vao.render(instances=self.n)
class Stage:
    def __init__(self,width=960,height=540,modules=None,quality=0):
        self.w,self.h,self.quality=width,height,quality
        c=self.c=gl.create_standalone_context(require=330)
        print('OpenGL',c.info['GL_RENDERER'],width,height,'Q',quality,flush=True)
        vert=read('vertex');obj=read('objs');plain='#version 330\nvoid main(){}'
        self.geom=c.program(vertex_shader=vert,fragment_shader=obj)
        self.raw=c.program(vertex_shader=variants(vert,'RAW'),fragment_shader=obj)
        self.raw_shadow=c.program(vertex_shader=variants(vert,'RAW','SHADOW'),fragment_shader=plain)
        self.unit_shadow=c.program(vertex_shader=variants(vert,'SHADOW'),fragment_shader=plain)
        self.particles=c.program(vertex_shader=read('dustv'),fragment_shader=read('dustf'))
        self.pbuf=c.buffer(reserve=2048*9*4,dynamic=True)
        self.pva=c.vertex_array(self.particles,[(self.pbuf,'3f 1f 3f 1f 1f /i','pos','radius','tint','opacity','kind')])
        self.fx={}
        for name in ('air','bloom','final'):
            program=c.program(vertex_shader=read('quad'),fragment_shader=read(name))
            self.fx[name]=program,c.vertex_array(program,[])
        self.lightDir=norm(V([-.58,-.52,.64]));self.noise=cloudmap(c)
        self.images=[]
        for r in [1.,.47 if quality else .38]:
            size=(int(width*r),int(height*r))
            raw=texture(c,size);lit=texture(c,size);dep=c.depth_texture(size);dep.compare_func='';dep.repeat_x=dep.repeat_y=False
            dep.filter=(gl.NEAREST,gl.NEAREST)
            self.images.append((size,raw,lit,dep,c.framebuffer([raw],dep),c.framebuffer([lit])))
        self.temp=texture(c,(4,4));self.post=[]
        for i in range(2):
            a=texture(c,(width//4,height//4));self.post.append((a,c.framebuffer([a])))
        self.out=c.framebuffer([texture(c,(width,height),4,'f1')])
        self.depth=c.depth_texture((3072,3072) if quality else (1536,1536));self.depth.compare_func='<='
        self.depth.repeat_x=self.depth.repeat_y=False
        self.shadow=c.framebuffer([],self.depth)
        self.modules=[]
        for k in (['bk_arch','bk_transit','bk_fx','bk_sodela','bk_queen','bk_cherwood','bk_eastyard','bk_parishes','bk_quaylife','bk_station','bk_transfer','bk_station_link','bk_threshold'] if modules is None else modules):
            if importlib.util.find_spec(k):self.modules.append(importlib.import_module(k))
        if not city.SHELL:
            core,detail=Shapes(),Shapes();city.build(core,detail)
            city.core=core.freeze();city.detail=detail.freeze();city.raw=city.city_mesh()
        self.batches=[];self.slights=[];self.scene=[]
        self.dynamic=[Bag(self,True)]
        self.fixed=Bag(self,True);rawparts=[city.raw]
        self.prims=[c.buffer(i.tobytes()) for i in primitives()]
        self.pipe=[Bag(self,False,p) for p in self.prims]
        self.scene=[(city.core,3400.,38.),(city.detail,126.,5.)]
        for m in self.modules:
            if hasattr(m,'fixed'):
                s=Shapes();m.fixed(s);group=s.freeze()
                self.scene.append((group,2250.,36.))
                print(m.__name__,'fixed',sum(len(i) for i in group),flush=True)
                for a in group:
                    b=a[a[:,15]==5.,:3]
                    if len(b):self.slights.append(b)
            if hasattr(m,'mesh'):
                a=m.mesh()
                if a is not None and len(a):rawparts.append(a);print(m.__name__,'tris',len(a)//3,flush=True)
        self.fixed.upload(np.concatenate(rawparts))
        self.cores=[np.concatenate([city.core[i]]+[a[i] for a,_,_ in self.scene[2:]],axis=0) for i in range(5)]
        self.slights=np.concatenate([city.CITY_LIGHTS]+self.slights)
        self.stacks=np.asarray(city.HEARTH,dtype='f4')
        self.total=sum(len(a) for a in self.cores)
        print('City survey',len(city.H),len(city.L),'static',self.total,'near',sum(len(a) for a in city.detail),'raw',self.fixed.n//3,flush=True)
    def prepare(self,cam):
        t=cam.t
        self.cam=cam
        self.riverpass=cam.id in (1,2,10,11,13,14,16)
        self.shadowOn=cam.id not in (15,)
        self.ambient=[]
        trans=Shapes();raw=[];dust=[]
        for m in self.modules:
            if m.__name__=='bk_transit' and not isinstance(cam,Cam):
                m.all_at.cache_clear()
                m.Cam=lambda v:cam
            if hasattr(m,'moving'):m.moving(trans,t)
            if hasattr(m,'move_mesh'):
                a=m.move_mesh(t)
                if a is not None and len(a):raw.append(a)
            if hasattr(m,'billboards'):
                a=m.billboards(t)
                if a is not None and len(a):dust.append(np.asarray(a,'f4').reshape(-1,9))
            if m.__name__=='bk_transit' and not isinstance(cam,Cam):
                m.Cam=Cam
                m.all_at.cache_clear()
        self.dynamic[0].upload(np.concatenate(raw) if raw else EMPTY)
        moving=trans.freeze()
        self.lighting=city.CITY_LIGHTS.copy()
        if cam.id==9 and t>64.65:self.lighting[0,2]=-500.
        ds=np.sum((self.lighting[:,:2]-(cam.eye-cam.z*10.)[:2])**2,axis=1)
        if cam.id==9 and t>64.65:ds[0]=99999.
        self.nearby=self.lighting[np.argpartition(ds,12)[:12]]
        for i,(buf,dyn) in enumerate(zip(self.pipe,moving)):
            core=self.cores[i];detail=city.detail[i]
            a=core[visible(core,cam,3300.,68.)];b=detail[visible(detail,cam,124.,13.)]
            buf.upload(np.concatenate([a,b,dyn]))
            add=dyn[dyn[:,15]==5.,:3]
            if len(add):self.ambient.append(add)
        lamps=np.concatenate([self.slights]+self.ambient)
        lightvis=visible(lamps,cam,1100.,6.)
        if cam.id==9 and t>64.65:lightvis[0]=False
        lights=lamps[lightvis].astype('f4')
        if len(lights):
            radius=np.clip(np.linalg.norm((lights-cam.eye),axis=1)*.0047,1.35,7.8)
            radius[lights[:,2]<3.35]*=.41
            dust.append(np.column_stack([lights,radius,np.tile((1.,.719,.4,.35,2.),(len(lights),1))]))
        puff=self.smokestacks(cam)
        if len(puff):dust.append(puff)
        self.puffs=np.concatenate(dust).astype('f4') if dust else np.empty((0,9),'f4')
        # Frustum plus depth sort before drawing transparent sprites.
        if len(self.puffs):
            self.puffs=self.puffs[visible(self.puffs,cam,2980.,53.)]
            d=(self.puffs[:,:3]-cam.eye)@cam.z
            self.puffs=np.ascontiguousarray(self.puffs[np.argsort(d)],dtype='f4')
            if self.puffs.nbytes>self.pbuf.size:self.pbuf.orphan(self.puffs.nbytes+4096)
            self.pbuf.write(self.puffs)
    def smokestacks(self,cam):
        a=self.stacks
        allow=visible(a,cam,1700.,64.)&((a[:,3]>.65)|(np.abs(a[:,0]-cam.eye[0])<90))
        a=a[allow]
        if not len(a):return []
        x,y,z,k=np.split(a,4,axis=1);n=16
        base=np.arange(n,dtype='f4')[None,:]
        t=((cam.t*1.32+x*.77)%1.+base)/n
        px=x+k*(45.*t*t+2.7*np.sin(t*6.2+x*1.26+cam.t*.62)*t)
        py=y+k*(-12.*t+3.66*np.sin(t*7.7+x*.65+cam.t*.51)*t)
        pz=z+k*(32.*t+2.1*np.cos(t*10.+x+cam.t*.82)*t)
        size=(2.4+9.*np.sqrt(t)+7.*t)*k
        alpha=(.62-.21*np.sqrt(t))*(1.-t**1.39)*np.minimum(1.,t*n)*np.minimum(1.,k)
        return np.stack([px,py,pz,size,.211+.14*t,.213+.14*t,.227+.14*t,alpha,0*t],axis=-1).reshape(-1,9)
    def shadowpass(self):
        c=self.c;cam=self.cam
        span=1820. if cam.id in (16,15) else max(138.,min(1720.,(cam.eye[2]+17.)*3.5))
        center=cam.eye-cam.z*min(1.3*span,max(34.,np.linalg.norm(cam.focus-cam.eye)*.68))
        if span>480:center[2]=35.
        b=self.lightDir;r=norm(np.cross([0.,0.,1.],b));u=np.cross(b,r)
        M=np.eye(4);M[:3,:3]=np.array([r/span,u/span,-b/max(320.,span*1.65)])
        M[:3,3]=-M[:3,:3]@center
        M[:2,3]=np.round(M[:2,3]*self.depth.width*.5)*2./self.depth.width
        self.lightMat=M.T.copy()
        if not self.shadowOn:return
        c.enable_only(gl.DEPTH_TEST);self.shadow.use();self.shadow.clear(depth=1.)
        for p in (self.raw_shadow,self.unit_shadow):uniform(p,lightMat=self.lightMat)
        for q in self.pipe+self.dynamic+[self.fixed]:q.draw(True)
    def render(self,mirror):
        c=self.c
        size,raw,lit,dep,geo,air=self.images[int(mirror)]
        cam=copy.copy(self.cam);t=cam.t
        if mirror:
            sign=np.array([1.,1.,-1.]);cam.eye=cam.eye*sign-V([0.,0.,9.2])
            cam.r=cam.r*sign;cam.u=cam.u*sign;cam.z=cam.z*sign
        geo.use();c.enable_only(gl.DEPTH_TEST);geo.clear(.0,.0,.0,1.,depth=1.)
        mirrorTexture=self.images[1][2] if self.riverpass and not mirror else self.temp
        self.noise.use(0);self.depth.use(1);mirrorTexture.use(2)
        for p in (self.raw,self.geom):
            camera_to(p,cam)
            uniform(p,isReflect=int(mirror),shadowed=int(self.shadowOn),lightDir=self.lightDir,lightMat=self.lightMat,grain=0,shadowMap=1,mirror=2,
                    lamps=self.nearby,res=size,coach=chase(t)[:2],wake=ship(t)[:2] if 8<=t<16 else np.array([3000.,3000.]))
        for q in self.pipe+self.dynamic+[self.fixed]:q.draw()
        air.use();c.enable_only(0)
        raw.use(0);dep.use(1);self.noise.use(2)
        a,va=self.fx['air'];camera_to(a,cam)
        uniform(a,raw=0,depth=1,grain=2,skyK=1.)
        va.render(vertices=3)
        if len(self.puffs):
            c.enable_only(gl.BLEND);c.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
            camera_to(self.particles,cam);uniform(self.particles,depth=1,grain=2,res=size)
            self.pva.render(vertices=6,instances=len(self.puffs))
            c.enable_only(0)
    def finish(self):
        img=self.images[0][2];a,v=self.fx['bloom']
        post=self.post
        for i,vv in enumerate([(1/self.w,1/self.h),(4/self.w,0.),(0.,4/self.h)]):
            post[i%2][1].use();(img if i==0 else post[1-i%2][0]).use(0);uniform(a,img=0,stepUV=vv,firstPass=int(i==0));v.render(vertices=3)
        self.out.use();img.use(0);post[0][0].use(1)
        a,v=self.fx['final']
        ev=[1.03,1.05,1.13,1.21,1.14,1.27,1.23,1.11,1.17,1.13,1.15,1.17,1.12,1.09,1.03,1.03][self.cam.si]
        uniform(a,img=0,bloom=1,exposure=ev,t=float(self.cam.t))
        v.render(vertices=3)
    def draw(self,t,bytes_out=False):
        return self.view(Cam(t),bytes_out)
    def view(self,cam,bytes_out=False):
        self.prepare(cam);self.shadowpass()
        if self.riverpass:self.render(True)
        self.render(False);self.finish();data=self.out.read(components=3,alignment=1)
        if bytes_out:return data
        return Image.frombytes('RGB',(self.w,self.h),data).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
if __name__=='__main__':
    a=sys.argv
    name=a[1];sz=int(os.getenv('BK_WIDTH','960'));fps=24
    st=Stage(sz,sz*9//16,[] if os.getenv('BK_SOLO') else None,int(os.getenv('BK_Q','0')))
    frames=[]
    for v in a[2:]:
        t=float(v);start=time.time();im=st.draw(t);print(t,round(time.time()-start,3),len(st.puffs),flush=True)
        im.save(Q0+(name+'-%06.2f.jpg'%t),quality=95)
        frames.append((t,im))
    montage(name+'-mini',frames,cols=min(3,len(frames)),w=480)

