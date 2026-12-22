#version 330
in vec2 uv;out vec4 frag;
uniform sampler2D raw,depth,grain;
uniform vec3 eye,R,U,B;
uniform float t,zNear,zFar,fl,skyK;
uniform int shot;
float ns(vec2 q){return texture(grain,q).r;}
float sat(float a){return clamp(a,0.,1.);}
float occult(vec3 view){
    if(shot!=15)return 1.;
    // A fixed atmospheric layer in world space. The three nested shadows align for an instant.
    vec3 origin=vec3(898.,250.,304.);
    vec3 axis=normalize(vec3(.858,-.498,.146));
    vec3 east=normalize(cross(axis,vec3(0.,0.,1.)));
    vec3 up=cross(east,axis);
    float den=dot(view,axis);if(den<.35)return 1.;
    float z=dot(origin-eye,axis)/den;
    vec3 delta=eye+view*z-origin;
    vec2 h=vec2(dot(east,delta),dot(up,delta))/132.;
    float k=t-109.4;
    float veil=smoothstep(106.55,109.05,t)*(1.-smoothstep(109.78,112.48,t));
    float a=ns(h*.269+vec2(k*.024,.21));
    vec2 p=h+vec2(.071*(a-.5),.10*(ns(h*.19+vec2(.43,-k*.023))-.5));
    float r=length(p);
    float angle=atan(p.y,p.x);
    float shroud=ns(p*.216+vec2(.59-.027*k,.314+k*.011));
    float missing=smoothstep(.421,.74,shroud+.143*sin(3.9*angle+2.3*a+k*.3));
    float outer=(1.-smoothstep(.005,.057,abs(r-1.)))*missing;
    float ticks=1.-smoothstep(.036,.28,abs(sin(angle*12.+k*.41)));
    float disc=(1.-smoothstep(.07,.132,abs(r-.901)))*ticks*.53*missing;
    float rosette=0.;
    for(int i=0;i<3;i++){
        float ph=2.0943951*float(i)+1.57+.16*k;
        vec2 q=p-.285*vec2(cos(ph),sin(ph));
        rosette+=1.-smoothstep(.005,.046,abs(length(q)-.491));
    }
    float core=1.-smoothstep(.14,.49,r);
    float dust=clamp(.45+.69*a+.38*ns(p*.42+vec2(k*.013,.78)),0.,1.);
    float broken=smoothstep(.206,.84,ns(.48*h+vec2(-.013*k,.11)));
    float tears=smoothstep(.232,.61,ns(p*.297+vec2(.046*k,.093*k)));
    float seal=.28*outer+.12*disc+.232*min(1.4,rosette)*tears+.18*core;
    return 1.-veil*seal*dust*(.164+1.06*broken);
}
vec3 sky(vec3 v){
    vec3 moon=normalize(vec3(-.483,.871,.113));
    float a=length(v-moon);
    float y=clamp(v.z,0.,1.);
    vec2 dome=v.xy/(.078+y)*.142;
    vec2 uv0=dome+vec2(t*.00168,-t*.00069);
    float big=ns(uv0*.39);float med=ns(uv0*1.33+vec2(t*.00155,.47));
    float flake=ns(uv0*4.6);
    float c=.52*big+.36*med+.12*flake;
    vec3 zenith=mix(vec3(.22,.24,.29),vec3(.026,.039,.061),pow(y,.57));
    vec3 col=zenith*(.36+.85*smoothstep(.25,.89,c));
    col=mix(col,vec3(.052,.071,.091),smoothstep(.49,.73,c)*.64);
    vec3 warm=vec3(.56,.118,.105);
    col+=warm*(.25*exp(-a*6.)+.124*exp(-a*16.));
    col+=vec3(.14,.091,.038)*exp(-abs(v.z)*12.);
    float rad=shot==16?.056:.045;
    float disc=1.-smoothstep(rad,rad+.00135,a);
    vec2 maria=vec2(dot(v,normalize(cross(moon,vec3(0,0,1)))),v.z-moon.z);
    vec3 red=mix(vec3(.204,.029,.038),vec3(.63,.124,.109),.17+.83*ns(maria*3.68));
    red*=.81+.29*ns(maria*13.)+.18*sat(a*15.);
    float veil=shot==1?(.53+.29*smoothstep(.17,2.16,t)):.963;
    float strand=smoothstep(.46,.78,.69*med+.27*flake+.18*big);
    col=mix(col,red,disc*veil*(1.-(shot==1?.61:.34)*strand));
    col+=vec3(.21,.071,.064)*veil*exp(-abs(a-rad)*176.);
    return col;
}

// Small screen-space contact shadows, reconstructed in metres from scene depth.
vec3 unproject(vec2 q,float z){
    float d=zNear*zFar/(zFar-z*(zFar-zNear));
    return (R*((q.x-.5)*(16./9.))+U*(q.y-.5)-B*fl)*(d/fl);
}
float reachAO(vec2 q,vec3 center){
    vec2 px=1./vec2(textureSize(depth,0));float dd=length(center);
    vec3 left=unproject(q-vec2(px.x,0.),texture(depth,q-vec2(px.x,0.)).r);
    vec3 right=unproject(q+vec2(px.x,0.),texture(depth,q+vec2(px.x,0.)).r);
    vec3 bottom=unproject(q-vec2(0.,px.y),texture(depth,q-vec2(0.,px.y)).r);
    vec3 above=unproject(q+vec2(0.,px.y),texture(depth,q+vec2(0.,px.y)).r);
    vec3 a=length(center-left)<length(center-right)?center-left:right-center;
    vec3 b=length(center-bottom)<length(center-above)?center-bottom:above-center;
    vec3 N=normalize(cross(a,b)+vec3(1e-12));if(dot(N,center)>0.)N=-N;
    float hit=0.;float radius=clamp(.114+.018*dd,.12,1.73);
    float span=clamp(radius*fl/dd,.0028,.087);
    mat2 turn=mat2(-.7373689,.6754903,-.6754903,-.7373689);
    vec2 w=normalize(vec2(.727,.619));
    for(int j=0;j<10;j++){
        float f=(float(j)+1.)*.1;
        vec2 target=q+w*vec2(.5625,1.)*span*f;
        float z=texture(depth,target).r;
        vec3 s=unproject(target,z)-center;
        float r=sqrt(max(.000001,dot(s,s)));
        float facing=max(0.,(dot(s,N)-.0015)/r-.052);
        hit+=facing*(1.-smoothstep(radius*.38,radius*1.72,r));
        w=turn*w;
    }
    return clamp(1.-hit*.188,.45,1.);
}

void main(){
    float z=texture(depth,uv).x;
    vec3 p=(uv.x-.5)*(16./9.)*R+(uv.y-.5)*U-fl*B;
    vec3 v=normalize(p);
    float dun=.44*ns(v.xy*.83+vec2(v.z*1.88+t*.00013,v.z*4.48-t*.00086))+.56*ns(v.xy*1.58+vec2(t*.00126,v.z*1.76-t*.00068));
    vec3 haze=vec3(.142,.157,.186)*(.756+.51*dun)+vec3(.037,.015,.005)*max(0.,dot(v,normalize(vec3(-.48,.87,.1))));
    if(z>=.9999998){
        vec3 c=sky(v);c=mix(haze,c,smoothstep(.014,.083,v.z));
        frag=vec4(c*skyK*occult(v),1);return;
    }
    float dist=zNear*zFar/(zFar-z*(zFar-zNear))*length(p)/fl;
    vec3 wp=eye+v*dist;
    vec3 col=texture(raw,uv).rgb;
    if(dist<105.)col*=mix(reachAO(uv,unproject(uv,z)),1.,smoothstep(57.,105.,dist));
    float yaw=dot(v.xy,vec2(-.482,.876));
    float air=0.;
    vec3 wind=vec3(-2.9*t,.86*t,.11*t);
    float thickness=0.;
    for(int j=0;j<4;j++){
       vec3 w=eye+v*dist*((float(j)+.51)*.25);
       vec3 q=w+wind;
       float height=exp(-max(w.z+2.,0.)*.027);
       float charge=ns(q.xy*.00284+q.zz*vec2(.0018,.0054));
       float mix0=smoothstep(.21,.81,charge);
       air+=.25*(.00021+height*(.00086+.00165*mix0));
       thickness+=height*mix0*mix0;
    }
    if(shot==16)air*=.81;
    // The lamp-lit lower smog is industrial, not a universal orange grade.
    float industrial=shot==3?.91:shot==7?1.:shot==8?1.:shot==9?.74:shot==11?.63:0.;
    float deposit=industrial*(1.-smoothstep(24.,105.,wp.z))*(.61+.13*thickness);
    air*=1.+.61*deposit;
    float opacity=1.-exp(-dist*air*(eye.z>50.?mix(1.,.52,smoothstep(50.,180.,eye.z)):1.));
    float fog=1.-exp(-max(dist-900.,0.)*.000216);
    opacity=mix(opacity,1.,fog);
    vec3 horizon=haze;haze*=.46+.042*thickness;
    haze+=vec3(.022,.009,.005)*pow(max(0.,yaw),8.);
    float glow=exp(-abs(wp.z-14.)*.017)*smoothstep(340.,1600.,dist);
    haze+=glow*vec3(.018,.009,.005);
    haze=mix(haze,vec3(.149,.119,.078)*(.87+.091*thickness),deposit);
    vec3 light=mix(col,haze,opacity);
    float lowFog=deposit*(.079+.129*thickness)*smoothstep(13.,111.,dist);
    light=mix(light,vec3(.149,.12,.087),lowFog);
    light+=vec3(.014,.011,.007)*sat(thickness)*smoothstep(3.,74.,dist);
    light*=1.-.185*smoothstep(81.,230.,eye.z)*(1.-smoothstep(400.,981.,dist));
    float cut=shot==16?.84:(shot>=13&&shot<=15?smoothstep(68.,133.,eye.z):.0);
    light=mix(light,horizon,mix(smoothstep(989.,2360.,dist),smoothstep(521.,1420.,dist),cut));frag=vec4(light*mix(1.,occult(v),smoothstep(470.,1160.,dist)),1.);
}
