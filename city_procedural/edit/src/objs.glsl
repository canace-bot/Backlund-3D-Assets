#version 330
in vec3 P,N,C,L,D;
flat in float M;
out vec4 frag;
uniform int isReflect,shadowed;
uniform float t;
uniform vec3 eye,lightDir;
uniform vec3 lamps[12];
uniform vec2 res;
uniform mat4 lightMat;
uniform sampler2DShadow shadowMap;
uniform sampler2D grain,mirror;
uniform vec2 wake,coach;
float H(vec2 p){vec3 p3=fract(vec3(p.xyx)*.1031);p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);}
float ns(vec2 p){return texture(grain,p).r;}
float sat(float a){return clamp(a,0.,1.);}
float edge(float x,float w,float aa){return 1.-smoothstep(w-aa,w+aa,x);}
float shad(vec3 p,float bias) {
    vec3 v=(lightMat*vec4(p,1.)).xyz*.5+.5;
    if (shadowed==0||max(abs(v.x-.5),abs(v.y-.5))>.498||v.z<0.||v.z>1.) return 1.;
    return texture(shadowMap,v-vec3(0.,0.,bias));
}
void main(){
 if(isReflect==1 && P.z< -4.58)discard;
 vec3 p=P,n=normalize(N),c=C,v=eye-p;
 float d=max(.001,length(v));v/=d;
 vec3 Ld=lightDir;
 int m=int(M+.0001);
 float top=abs(n.z);
 float diff=max(0.,dot(n,Ld)), shine=.025;
 float shadow=shad(p,.00029+.00027*(1.-diff));
 float ao=1.;vec3 emit=vec3(0.);
 bool facade=(m>=21 && m<=23);
 bool wall=(m==0||m==3||m==8||m==25||facade);
 vec2 u=top>.6?p.xy:vec2(abs(n.y)>.6?p.x:p.y,p.z);
 float weather=(d<700.?ns(u*.024):.5);
 if(wall){
   c*=.88+.22*weather;
   // Years of rain and soot collect on mortar and under projecting stone.
   if(top<.54 && d<279.){
      float close=1.-smoothstep(96.,279.,d);
      float damp=ns(u*vec2(.053,.014)+.05);
      float drips=ns(u*vec2(.213,.013)+.29);
      float oxid=ns(u*vec2(.037,.039)+.497);
      float repair=ns(u*vec2(.096,.078)+.29);
      float splash=(1.-smoothstep(.0,1.7+2.28*damp,P.z));
      float capillary=smoothstep(.37,.74,drips)*smoothstep(.25,.6,damp);
      float area=(m==22?1.:m==23?.91:m==21?.33:.57)*close;
      c*=1.-area*(.21*splash+.214*capillary+.074*(1.-damp));
      c*=mix(vec3(1.),vec3(1.036,.897,.8),smoothstep(.576,.724,oxid)*area);
      if(m==22) {
          vec3 red=vec3(1.26,.904,.81);
          c*=mix(vec3(1.),red,(.37+.63*oxid)*close);
          float damaged=smoothstep(.61,.682,damp+.47*(repair-.5));
          c=mix(c,vec3(.264,.232,.201)*(.67+.57*repair),damaged*.68*close);
      }
   }
   if(d<175.){
     vec2 brick=u*(m==3||m==21?vec2(.98,2.36):vec2(2.85,6.15));
     vec2 bw=max(fwidth(brick),vec2(.001));
     brick.x+=mod(floor(brick.y),2.)*.5;
     vec2 ab=abs(fract(brick)-.5);
     float mortar=edge(ab.x,.475,bw.x)*edge(ab.y,.45,bw.y);
     float dense=(m==22||m==8||m==23)?1.:.36;
     float blockH=H(floor(brick));
     float mixBrick=1.-smoothstep(.38,1.33,max(bw.x,bw.y));
     c*=1.+mixBrick*(dense*(.34*(blockH-.5)-.259*(1.-mortar))-.037*(1.-mortar));
     c+=mixBrick*vec3(.085,.062,.05)*dense*(1.-mortar)*smoothstep(.18,.63,blockH);
     c*=.89+.16*ns(u*vec2(.063,.0081));
   }
 }
 if(facade && top<.25){
    float floors=round(fract(M)*100.);
    float w=abs(n.y)>.5?D.x:D.y;
    float x=abs(n.y)>.5?L.x:L.y;
    float nX=max(2.,round(w/(m==21?3.28:m==22?2.67:4.2)));
    vec2 uv=vec2((x/w+.5)*nX,(L.z/D.z+.5)*floors);
    vec2 q=abs(fract(uv)-vec2(.5,.52)),aa=min(vec2(.33),fwidth(uv)*.63);
    vec2 id=floor(uv);
    float b=H(id+floor(vec2(D.x,D.y)*23.));
    float winx=m==23?.342:m==22?.194:.214;
    float arch=(m==21?.082:m==23?.127:0.)*smoothstep(.54,.775,fract(uv.y))*(q.x*q.x)/(winx*winx);
    float outer=edge(q.x,winx+.045,aa.x)*edge(q.y+arch,.32,aa.y);
    float glass=edge(q.x,winx,aa.x)*edge(q.y+arch,.282,aa.y);
    float sash=edge(q.x,.012,aa.x)+edge(q.y,.012,aa.y);
    if(m==23)sash+=edge(abs(q.x-.176),.012,aa.x);
    float g=glass*(1.-.90*sat(sash));
    float lamp=smoothstep(m==21?.54:m==22?.756:.68,m==21?.61:m==22?.793:.733,b);
    vec3 windowTint=mix(vec3(.111,.147,.165),vec3(.48,.334,.20),lamp);
    float recess=(.55+.47*smoothstep(.17,.312,fract(uv.y)));
    c=mix(c,c*(m==21?1.18:.83),outer);
    c=mix(c,windowTint*recess,glass);
    c*=1.-sat(sash*.59)*glass;
    float blind=.53+.33*H(id+vec2(34.2,D.y))+.121*cos(floor(uv.y*36.4)*1.19);
    float closed=H(id+vec2(D.y*13.,23.));
    if(closed<.34)blind*=.24+.76*smoothstep(.21+closed,.25+closed,fract(uv.y));
    emit+=vec3(1.,.526,.19)*g*lamp*blind*recess*(.31+.68*b);
    float band=edge(abs(fract(uv.y)-.128),.028,aa.y);
    c*=1.+(m==21?.21:.08)*band;
    c*=.57+.43*smoothstep(0.,4.1,P.z);
    ao=.50+.50*smoothstep(.0,D.z*.65,P.z);
    float soffit=1.-smoothstep(.0,.44,fract(uv.y));
    c*=1.-soffit*(m==22?.24:.116);
 }
 if(m==9){
    c*=.75+.45*weather;
    vec2 tile=u*vec2(2.6,4.8);
    c*=1.-.17*edge(abs(fract(tile.y)-.48),.045,min(.23,fwidth(tile.y)));
    shine=.21;
 }
 if(m==31){
    float warp=ns(u*vec2(.32,3.74));float weft=ns(u*vec2(3.01,.346));
    c*=.873+.154*warp+.108*weft;
    shine=.014;
 }
 if(m==33){
    vec2 woodUv=top>.6?p.xy:vec2(abs(n.y)>.5?p.x:p.y,p.z);
    float fiber=ns(woodUv*vec2(.109,1.711)+.018*weather);
    float damp=ns(woodUv*.146);
    c*=.69+.243*damp+.246*fiber+.064*sin(woodUv.y*224.+fiber*5.);
    shine=.12+.094*damp;
 }
 if(m==32){
    float patina=ns(u*.39);float pock=ns(u*1.29);
    c*=mix(vec3(.724,.672,.537),vec3(.974,1.047,.921),patina)*(.85+.24*pock);
    shine=.297+.26*pock;
 }
 if(m==6||m==13||m==2||m==12||m==14||m==17)shine=m==2?.73:.43;
 if(m==1||m==10)c*=.91+.16*weather;
 if(m==4)emit+=c*vec3(1.19,.86,.54);
 if(m==5||m==30){
    float power=(m!=30||t<62.||t>70.?1.:(t>64.65?0.:t<64.1?1.:.5+.5*sin(t*67.)*cos(t*42.)));
    emit+=vec3(5.1,2.75,1.)*power;
    c*=.11+.64*power;
 }
 if(m==7)emit+=c*vec3(1.74,.28,.08);
 if(m==16)emit+=c*1.63;
 vec3 pool=vec3(0.);
 if(m==19||m==24){
    vec2 cobble=p.xy*(m==19?vec2(3.9,6.9):vec2(1.9,2.35));
    cobble.x+=mod(floor(cobble.y),2.)*.5;
    vec2 q=fract(cobble)-.5;vec2 a=min(.29*fwidth(cobble),vec2(.24));
    float raised=edge(abs(q.x),.46,a.x)*edge(abs(q.y),.452,a.y);
    float grainv=H(floor(cobble));
    float near=1.-smoothstep(30.,90.,d);
    c*=.77+.24*weather+.24*near*(-.76+raised+grainv*.5);
    n=normalize(n+near*vec3(q*(.089+.097*grainv)*raised,0.));
    shine=.23+.36*weather;
    float stain=ns(p.xy*.061+vec2(.15,.4));
    float wet=smoothstep(.433,.718,.74*weather+.26*stain);
    float deposit=1.-smoothstep(.28,.43,stain+.12*(grainv-.5)*near);
    c*=1.-.31*deposit;
    n=normalize(n+vec3(.007*vec2(stain-.5,weather-.5),.0));
    float rivulet=1.-smoothstep(.09,.25,abs(stain-.271));
    c*=.94+.061*raised*near-.121*rivulet;
    pool+=vec3(.044,.061,.081)*pow(1.-sat(dot(n,v)),3.)*(.29+.83*wet);
    if(d<65.){
      for(int i=0;i<12;i++){
        vec3 l=lamps[i]-p;float decay=1./(1.+dot(l,l)*.109);l=normalize(l);
        float r=pow(max(0.,dot(l,reflect(-v,n))),69.);
        pool+=vec3(.55,.244,.081)*decay*(.78*max(0.,dot(l,n))+16.*r*(.23+.81*wet+.11*grainv*near));
      }
      pool*=1.-smoothstep(37.,65.,d);
    }
 }
 vec3 halfV=normalize(Ld+v);
 float spec=pow(max(0.,dot(n,halfV)),m==2?63.:39.)*shine;
 vec3 ambient=mix(vec3(.081,.107,.138),vec3(.274,.364,.459),.38+.62*n.z);
 vec3 direct=vec3(.92,.727,.545)*(.50*diff+spec)*shadow;
 vec3 hdr=(c*c*(ambient+direct)*ao+emit+pool+spec*shadow*vec3(.52,.47,.44));
 if(m==20){
    vec2 w=p.xy;
    vec2 shift=(p.xy-wake)*mat2(.964,.269,-.269,.964);
    float trail=exp(-abs(abs(shift.y)-.24*abs(shift.x)-2.)*.51)*smoothstep(.0,9.,-shift.x)*smoothstep(63.,14.,-shift.x);
    vec2 noise=vec2(ns(w*vec2(.013,.054)-vec2(t*.021,-t*.007)),ns(w*vec2(.02,.113)+vec2(t*.015,.01)))-.5;
    vec2 slope=noise*vec2(.21,.26)+.028*vec2(sin(w.x*.85-t*3.5),sin(w.y*5.26+w.x*1.12+t*2.41));
    vec2 screen=gl_FragCoord.xy/res;
    vec3 refl=texture(mirror,clamp(screen+slope*vec2(.05,.2),vec2(.006),vec2(.994))).rgb;
    float fres=.071+.92*pow(1.-sat(v.z),3.7);
    hdr=mix(vec3(.023,.042,.049),refl,.31+.59*fres)*(.82+.31*shadow)+trail*(.09+.16*noise.y);
    hdr+=.014*pow(.64+abs(noise.y),5.);
 }
 if(m==19 && abs(P.x-coach.x)<7.&& abs(P.y-coach.y)<3.){
    vec2 q=p.xy-coach;
    float carpet=exp(-dot(q*vec2(.428,.974),q*vec2(.428,.974)));
    float wheel=exp(-4.2*pow(abs(q.y)-.761,2.)-1.28*pow(abs(q.x+.63)-1.154,2.));
    float horse=exp(-dot((q-vec2(2.72,.0))*vec2(.79,1.78),(q-vec2(2.72,.0))*vec2(.79,1.78)));
    hdr*=1.-sat(.46*carpet+.52*wheel+.57*horse)*.81;
 }
 if(m==19&&p.x>144.&&p.x<160.&&p.y>287.&&p.y<305.){
    vec2 h=p.xy-vec2(151.5,271.);
    float occ=.0;
    vec2 tubs[6]=vec2[6](vec2(-4.16,25.14),vec2(-4.17,27.57),vec2(-1.35,25.38),vec2(-4.158,24.31),vec2(2.151,24.23),vec2(-4.06,28.384));
    for(int i=0;i<6;i++){
      float a=length(h-tubs[i]);
      occ=max(occ,1.-smoothstep(i<3?.355:.119,i<3?.87:.597,a));
    }
    float bar=length((h-vec2(2.371,25.31))*vec2(.63,1.25));
    occ=max(occ,.58*(1.-smoothstep(.21,1.316,bar)));
    hdr*=1.-.723*occ;
 }
 if(P.x>154.44 && P.x<158.84 && P.y>309.07 && P.y<314.5 && P.z<3.25){
   vec3 w=vec3(156.5,312.01,2.64)-P;
   hdr+=vec3(.83,.391,.127)*c*c*(.44+1.35*max(0.,dot(n,normalize(w))))/(1.+.79*dot(w,w));
 }
 if(P.x> -198.87 && P.x< -189.10 && P.y>412.82 && P.y<425.5 && P.z<3.84){
    vec3 deskL=vec3(-196.17,414.484,1.908)-P;
    float fall=1./(1.+3.2*dot(deskL,deskL));
    vec3 sdir=normalize(deskL);
    float wob=.96+.023*sin(t*8.2)+.015*cos(t*17.29);
    float intensity=fall*(.31+1.25*max(0.,dot(n,sdir)));
    hdr+=vec3(1.,.547,.199)*c*c*intensity*4.1*wob;
    hdr+=vec3(.14,.085,.048)*smoothstep(.0,1.,max(0.,-n.y))*.22;
    if(m==4 || m==16)hdr+=vec3(1.7,.71,.21)*fall;
 }
 if(P.x< -361.&&P.x> -402.&&P.y>267.&&P.y<295.){
    hdr=(hdr-.54*emit)*(.80+.25*smoothstep(.0,8.,abs(P.x+381.)));
 }
 frag=vec4(max(hdr,vec3(.0)),1.);
}
