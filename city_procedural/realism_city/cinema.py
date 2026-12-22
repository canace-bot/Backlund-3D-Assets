"""Independent rebuild. Calls only the legacy geometry ABI; never changes the locked models or workprint."""
from pathlib import Path
import sys, importlib,importlib.util
PROJECT=Path(__file__).resolve().parent;FILM=PROJECT.parent
sys.path.insert(0,str(FILM/'edit'))
from visits import *
import studio
import bk_city as base
for p in [PROJECT/'planning',PROJECT/'render',PROJECT/'homes_minsk',PROJECT/'homes_hall',PROJECT/'homes_shared',PROJECT/'wharf_edge',PROJECT/'weather',PROJECT]:
    sys.path.insert(0,str(p))
SECTORS=['bk_arch','bk_transit','bk_fx','bk_sodela','bk_queen','bk_cherwood','bk_eastyard','bk_parishes','bk_quaylife','bk_station','bk_transfer','bk_station_link','bk_threshold']
def default_cast():
    cast=SECTORS.copy();cast[1]="bk_bridle";cast[cast.index("bk_parishes")]="parishes_rest"
    for key in ['bk_minsk_r','bk_hall_r','bk_shared_r','bk_wharf_r']:
        if not importlib.util.find_spec(key):continue
        if key=='bk_minsk_r':cast[cast.index('bk_cherwood')]='minsk_rest'
        if key=='bk_hall_r':cast.remove('bk_queen')
        cast.append(key)
    if "bk_wharf_r" in cast:cast.append("bk_handoffs")
    if importlib.util.find_spec("bk_draught"):cast[cast.index("bk_eastyard")]="bk_draught"
    return cast
def shader(key):
    p=PROJECT/'render'/(key+'.glsl')
    if p.is_file():return p.read_text(encoding='utf-8-sig')
    return (FILM/'edit'/'src'/(key+'.glsl')).read_text(encoding='utf-8-sig')
def supply():
    if importlib.util.find_spec('cadastre'):
        import cadastre
        cadastre.mount()
    elif not hasattr(base,'raw'):
        a,b=Shapes(),Shapes();base.build(a,b)
        base.core=a.freeze();base.detail=b.freeze();base.raw=base.city_mesh()
class World(Stage):
    def __init__(self,w=960,h=540,quality=0,modules=None):
        supply()
        old=studio.read
        try:
            studio.read=shader
            super().__init__(w,h,modules=default_cast() if modules is None else modules,quality=quality)
        finally:studio.read=old
        import visibility
        self.skyatlas=visibility.sky(self.c,self.scene)
        self.canyon=1
        points=[]
        for m in self.modules:
            if hasattr(m,'lights'):points.extend(m.lights())
        self.local=np.asarray(points,'f4').reshape(-1,7)
    def prepare(self,c):
        import bk_bridle
        bk_bridle.camera(c)
        for m in self.modules:
            if m.__name__ in ("bk_draught","bk_overstory") and hasattr(m,"camera"):m.camera(c)
        c.near=max(c.near,min(6.8,.071+.029*max(.0,c.eye[2]-3.4)))
        super().prepare(c)
        pos=np.zeros((8,4),'f4');color=pos.copy()
        if len(self.local):
            ds=np.linalg.norm(c.eye-self.local[:,:3],axis=1)
            rows=self.local[np.argsort(ds)[:8]]
            pos[:len(rows),:3]=rows[:,:3];pos[:len(rows),3]=rows[:,6]
            color[:len(rows),:3]=rows[:,3:6]
        self.skyatlas.use(4)
        for prog in (self.geom,self.raw):studio.uniform(prog,hpos=pos,hcol=color,wetTest=getattr(self,"wetTest",2),shelterMap=4,canyon=self.canyon)
    def shadowpass(self):
        # Retain coverage for silhouettes at altitude. Close street visits use a tighter stable light frustum.
        cam=self.cam
        if cam.eye[2]>28 or cam.id in (15,16):return super().shadowpass()
        span=max(21.,min(112.,(np.linalg.norm(cam.eye-cam.focus)+1.91)*1.44))
        center=cam.eye-cam.z*min(.87*span,max(7.,np.linalg.norm(cam.focus-cam.eye)*.62))
        b=self.lightDir;r=norm(np.cross([0.,0.,1.],b));u=np.cross(b,r)
        M=np.eye(4);M[:3,:3]=np.array([r/span,u/span,-b/194.])
        M[:3,3]=-M[:3,:3]@center;M[:2,3]=np.round(M[:2,3]*self.depth.width*.5)*2./self.depth.width
        self.lightMat=M.T.copy()
        if not self.shadowOn:return
        self.c.enable_only(gl.DEPTH_TEST);self.shadow.use();self.shadow.clear(depth=1.)
        for p in (self.raw_shadow,self.unit_shadow):studio.uniform(p,lightMat=self.lightMat)
        for q in self.pipe+self.dynamic+[self.fixed]:q.draw(True)
def proof(name,steps,n=960,cols=2,folder=None,st=None,quality=None,modules=None):
    """steps: list of (caption, walk(x,y,ground_z,focus_xyz,t=27.3,fl=.886)) or Visit(eye,focus).
    folder must be inside this independent project."""
    out=Path(folder or PROJECT/'review'/'proofs').resolve()
    assert out.is_relative_to(PROJECT.resolve())
    out.mkdir(parents=True,exist_ok=True)
    st=st or World(n,n*9//16,1 if quality is None and n>=2400 else int(quality or 0),modules)
    w,h=496,279
    sheet=Image.new('RGB',(cols*w,math.ceil(len(steps)/cols)*(h+24)),'#111819');d=ImageDraw.Draw(sheet)
    for i,(label,cam) in enumerate(steps):
        a=st.view(cam);p=out/(name+f'-{i:02d}.jpg');a.save(p,quality=96,subsampling=0)
        x=i%cols*w;y=i//cols*(h+24)
        sheet.paste(a.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        d.text((x+7,y+h+3),label,fill='#efd6a9')
    sheet.save(out/(name+'.jpg'),quality=93)
    return st

