"""Human-height visitor camera. All reference elevations eye 1.65m + traversable surface."""
from studio import *
class Visit:
    def __init__(self,eye,focus,t=27.3,fl=.886,id=None):
        self.t=t;self.id=id if id else shot_id(t);self.si=self.id-1
        self.eye=V(eye,dtype=float);self.focus=V(focus,dtype=float);self.fl=fl
        self.near=.043;self.far=5200.
        self.z=norm(self.eye-self.focus)
        self.r=norm(np.cross([0.,0.,1.],self.z));self.u=np.cross(self.z,self.r)
    project=Cam.project
def walk(x,y,z0,target,t=27.3,fl=.886,id=None):
    return Visit((x,y,z0+1.65),target,t,fl,id)
def survey_proof(title,steps,n=960,cols=2,modules=None,st=None):
    st=st or Stage(n,n*9//16,modules=modules)
    views=[]
    for k,v in enumerate(steps):
        label,cam=v
        im=st.view(cam);views.append((label,im))
        im.save(HERE/'test'/f'{title}-{k:02}.jpg',quality=96)
    ww=544;hh=ww*9//16
    board=Image.new('RGB',(cols*ww,(hh+22)*math.ceil(len(views)/cols)),(19,21,23))
    brush=ImageDraw.Draw(board)
    for i,(s,im) in enumerate(views):
        a=i%cols*ww;b=i//cols*(hh+22)
        board.paste(im.resize((ww,hh),Image.Resampling.LANCZOS),(a,b))
        brush.text((a+8,b+hh+3),s,fill=(239,220,181))
    board.save(HERE/'test'/f'{title}.jpg',quality=95)
    return st
