#version 330
in vec3 P,N,C,L,D;
flat in float M;
flat in float AXIAL;
out vec4 frag;
uniform int isReflect,shadowed;
uniform float t;
uniform int wetTest,canyon;
uniform sampler2D shelterMap;
uniform vec3 eye,lightDir;
uniform vec4 hpos[8],hcol[8];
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

// Tangential relief in metres. The surface gradient is evaluated in world units, not screen UV length.
vec3 relief(vec3 n,vec3 p,float h){
    vec3 dx=dFdx(p),dy=dFdy(p);
    vec3 u=cross(dy,n),v=cross(n,dx);
    float det=dot(dx,u);
    vec3 grad=dFdx(h)*u+dFdy(h)*v;
    return normalize(n-clamp(grad*sign(det)/max(1.e-9,abs(det)),vec3(-.37),vec3(.37)));
}
vec2 masonry(vec2 uv,vec2 module,float unit){
    vec2 q=uv/module; vec2 aa=min(vec2(.23),max(vec2(.0001),fwidth(q)*.56));
    q.x+=.5*mod(floor(q.y),2.);
    vec2 id=floor(q); vec2 d=.5-abs(fract(q)-.5);
    float r=H(id*3.2974+23.495);
    vec2 width=unit*(.67+.53*r)/module;
    float bed=smoothstep(width.x-aa.x,width.x+aa.x+.006,d.x)*smoothstep(width.y-aa.y,width.y+aa.y+.01,d.y);
    float mask=1.-smoothstep(.18,.36,max(aa.x,aa.y));
    return vec2(mix(1.,bed,mask),(r-.5)*mask);
}

void main(){
 if(isReflect==1 && P.z< -4.58)discard;
 vec3 p=P,n=normalize(N),c=C,v=eye-p;
 float d=max(.001,length(v));v/=d;
 // The camera cannot change rain direction. A roof 10 m upwind cuts fresh wetting at low sills.
 float shade=.0,blocked=.0,wallD=.0;
 if(canyon!=0){
    vec2 mapUV=p.xy/vec2(3200.,2400.)+.5;
    vec4 x=texture(shelterMap,mapUV+n.xy*vec2(.000233,.000311));
    float z=max(.0,p.z);
    float low=1.-smoothstep(.09,3.329,z);
    float mid=1.-smoothstep(.416,13.01,z);
    float broad=1.-smoothstep(.6,28.,z);
    float above=smoothstep(1.311,5.416,x.r*70.364-z);
    wallD=.48*x.g*low+.311*x.b*mid+.211*x.a*broad;
    shade=clamp(.53*x.g*low+.663*x.b*mid+.445*x.a*broad+.177*above,.0,.811);
    shade*=smoothstep(-5.81,-2.23,p.z);
    if(d<148.){
        float upwind=texture(shelterMap,mapUV+vec2(-.00244,.001523)).r*70.36;
        blocked=.67*smoothstep(z+1.2,z+6.84,upwind)+.19*mid*x.b;
    }
 }
 vec3 Ld=lightDir;
 int m=int(M+.0001);
 if(m==38 && dot(n,v)<0.)n=-n;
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
          vec3 red=vec3(1.118,.918,.844);
          c*=mix(vec3(1.),red,(.37+.63*oxid)*close);
          float damaged=smoothstep(.61,.682,damp+.47*(repair-.5));
          c=mix(c,vec3(.264,.232,.201)*(.67+.57*repair),damaged*.68*close);
      }
   }
 }
 if(facade && top<.25){
    float floors=round(fract(M)*100.);
    float w=AXIAL>.5?D.x:D.y;
    float x=AXIAL>.5?L.x:L.y;
    float nX=max(2.,round(w/(m==21?3.28:m==22?2.67:4.2)));
    vec2 uv=vec2((x/w+.5)*nX,(L.z/D.z+.5)*floors);
    vec2 q=abs(fract(uv)-vec2(.5,.52)),aa=min(vec2(.33),fwidth(uv)*.63);
    vec2 id=floor(uv);
    vec2 home=floor(vec2(D.x,D.y)*23.);
    float b=H(id+home);
    float owner=H(floor(vec2(id.x*.5+.252*home.y,id.y))+home);
    b=sat(.731*owner+.269*b+.069);
    float winx=m==23?.342:m==22?.194:.214;
    float arch=(m==21?.082:m==23?.127:0.)*smoothstep(.54,.775,fract(uv.y))*(q.x*q.x)/(winx*winx);
    float outer=edge(q.x,winx+.045,aa.x)*edge(q.y+arch,.32,aa.y);
    float glass=edge(q.x,winx,aa.x)*edge(q.y+arch,.282,aa.y);
    float sash=edge(q.x,.012,aa.x)+edge(q.y,.012,aa.y);
    if(m==23)sash+=edge(abs(q.x-.176),.012,aa.x);
    float g=glass*(1.-.90*sat(sash));
    float lamp=smoothstep(m==21?.628:m==22?.792:.741,m==21?.673:m==22?.842:.782,b);
    vec3 windowTint=mix(vec3(.111,.147,.165),vec3(.48,.334,.20),lamp);
    float recess=(.55+.47*smoothstep(.17,.312,fract(uv.y)));
    c=mix(c,c*(m==21?1.18:.83),outer);
    c=mix(c,windowTint*recess,glass);
    c*=1.-sat(sash*.59)*glass;
    float blind=.53+.33*H(id+vec2(34.2,D.y))+.121*cos(floor(uv.y*36.4)*1.19);
    float closed=H(id+vec2(D.y*13.,23.));
    if(closed<.34)blind*=.24+.76*smoothstep(.21+closed,.25+closed,fract(uv.y));
    vec2 obstruction=fract(uv)-.5;
    float veil=1.-.431*smoothstep(.06,.25,abs(obstruction.x+.051*closed))-.37*pow(abs(obstruction.y)*2.,3.);
    float furniture=.53+.47*smoothstep(-.21,-.14,obstruction.y-.04*sin(67.*obstruction.x+b*12.)*closed);
    vec3 temp=mix(vec3(.691,.38,.208),vec3(.95,.563,.259),H(vec2(owner,closed)));
    emit+=temp*g*lamp*blind*recess*veil*furniture*(.23+.466*b);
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
 if(m==4)emit+=c*vec3(.76,.57,.415);
 if(m==5||m==30){
    float power=(m!=30||t<62.||t>70.?1.:(t>64.65?0.:t<64.1?1.:.5+.5*sin(t*67.)*cos(t*42.)));
    emit+=vec3(3.22,1.98,.882)*power;
    c*=.11+.64*power;
 }
 if(m==7)emit+=c*vec3(1.74,.28,.08);
 if(m==16)emit+=c*1.63;
 vec3 pool=vec3(0.);
 float apron=0.;
 if((m==19||m==44)&&p.x>485.&&p.x<955.){
    float gate=smoothstep(485.,541.,p.x)*(1.-smoothstep(917.,955.,p.x));
    float ySouth=-.18*p.x+52.*sin(p.x/270.)-52.-p.y;
    apron=gate*smoothstep(-.3,.8,ySouth)*(1.-smoothstep(33.5,55.,ySouth));
    vec3 dampStone=mix(vec3(.256,.221,.184),vec3(.397,.355,.307),weather);
    c=mix(c,dampStone,apron*(m==44?.67:.94));
 }
 if(m==19||m==24){
    vec2 cobble=p.xy*(m==19?vec2(3.9,6.9):vec2(1.9,2.35));
    vec2 pitch=fwidth(cobble);
    float resolvable=(wetTest==2?1.-smoothstep(.126,.684,max(pitch.x,pitch.y)):1.);
    cobble.x+=mod(floor(cobble.y),2.)*.5;
    vec2 q=fract(cobble)-.5;vec2 a=min(.29*fwidth(cobble),vec2(.24));
    float raised=edge(abs(q.x),.46,a.x)*edge(abs(q.y),.452,a.y);
    if(wetTest==2){
        a=min(.61*pitch,vec2(.27));
        raised=mix(.822,edge(abs(q.x),.46,a.x)*edge(abs(q.y),.452,a.y),resolvable);
    }
    float grainv=mix(.5,H(floor(cobble)),resolvable);
    float near=1.-smoothstep(30.,90.,d);
    c*=.77+.24*weather+.24*near*(-.76+raised+grainv*.5);
    n=normalize(n+near*vec3(q*(.089+.097*grainv)*raised*resolvable*(wetTest==2?.68:1.),0.));
    shine=wetTest==1?.0:.23+.36*weather;
    float stain=ns(p.xy*.061+vec2(.15,.4));
    float wet=smoothstep(.433,.718,.74*weather+.26*stain);
    float deposit=1.-smoothstep(.28,.43,stain+.12*(grainv-.5)*near);
    c*=1.-.31*deposit;
    n=normalize(n+vec3(.007*vec2(stain-.5,weather-.5),.0));
    float rivulet=1.-smoothstep(.09,.25,abs(stain-.271));
    c*=.94+.061*raised*near-.121*rivulet;
    if(wetTest!=1)pool+=vec3(.044,.061,.081)*pow(1.-sat(dot(n,v)),3.)*(.29+.83*wet);
    if(d<65.){
      for(int i=0;i<12;i++){
        vec3 l=lamps[i]-p;float decay=1./(1.+dot(l,l)*.109);l=normalize(l);
        float lobe=wetTest==2?mix(39.,61.,resolvable):69.;
        float r=wetTest==1?0.:pow(max(0.,dot(l,reflect(-v,n))),lobe)*(lobe+2.)/71.;
        pool+=vec3(.55,.244,.081)*decay*(.78*max(0.,dot(l,n))+16.*r*(.23+.81*wet+.11*grainv*near));
      }
      pool*=1.-smoothstep(37.,65.,d);
    }
 }

 // Unlike the old reflection model, weathering participates in roughness, normal and diffuse response.
 vec3 ambientRim=vec3(0.);
 float rough=.79;
 float wetness=.0;
 vec2 workUv=u;
 if(top<.72 && (m==35 || m==37))workUv=vec2(dot(p.xy,normalize(vec2(n.y,-n.x)+vec2(.00001))),p.z);
 if(d<185. && (wall || m>=31 || m==9 || m==2 || m==6 || m==19 || m==24 || m==1)){
    float f=1.-smoothstep(103.,185.,d);
    vec2 a=workUv;
    float grainA=ns(a*vec2(.831,.779));
    float fine=ns(a*vec2(3.272,3.615));
    float stains=ns(a*vec2(.147,.073)+.325);
    float soot=ns(a*vec2(.046,.038));
    float drip=ns(a*vec2(.699,.039)+.81);
    float veil=ns(a*vec2(.26,.017));
    float rain=smoothstep(.467,.717,.34*drip+.31*veil+.19*stains+.16*soot);
    rain*=(1.-.54*blocked)*(.748+.487*sat(dot(n,vec3(-.843,.472,.381))));
    float rising=(1.-smoothstep(.09,.54+1.19*stains,p.z))*.51;
    float wh=f*(.24*rain+.42*rising);
    vec2 footprint=fwidth(a);
    float micro=1.-smoothstep(.007,.068,max(footprint.x,footprint.y));
    float hgt=.0;
    if(m==35 || m==37 || m==8 || m==25 || facade || m==0 || m==3){
        bool lime=m==37 || m==21 || m==3;
        vec2 modL=lime?vec2(.896,.38):vec2(.235,.078);
        vec2 q=(m==35 && fract(M)>.05)?vec2(1.,0.):masonry(a,modL,lime?.0041:.0036);
        float g=1.-q.x;
        float chips=.46*stains+.2*grainA+.34*fine;
        float powder=smoothstep(.679,.783,chips+.064*drip);
        vec3 plaster=mix(vec3(.905,.91,.881),vec3(1.06,.97,.907),stains);
        c*=mix(vec3(1.),plaster,f);
        c*=1.+f*((lime?.091:.216)*q.y+.11*(soot-.5)+.161*(grainA-.5)+.18*micro*(fine-.5));
        c=mix(c,vec3(.213,.191,.162)+.132*stains,g*(lime?.36:.52));
        c=mix(c,vec3(.44,.398,.349),powder*(.08+.17*grainA));
        c*=1.-.41*wh-.26*rain*f-.145*soot*f;
        hgt=f*(.0021*(grainA-.5)+.00122*(fine-.5)*micro+.0047*q.x+.0012*q.y-.00146*powder);
        ao*=1.-.201*g-.15*rising-.084*rain;
        rough=lime?.71:.811; wetness=wh+.127*rain;
        shine=.057+.19*wetness;
    }
    if(m==34 || m==1 || m==33){
        bool along=abs(n.z)>.6 || D.z<.53*max(D.x,D.y);
        vec2 uvw=along?a:a.yx;
        float curl=ns(uvw*vec2(.085,.34)+.17);
        float reed=ns(uvw*vec2(.059,2.81)+.042*curl);
        float curl2=ns(uvw*vec2(.21,3.89)+.26*curl);
        float thread=sin(uvw.y*437.+curl*17.+5.88*reed);
        float abraded=smoothstep(.596,.73,.41*reed+.26*grainA+.33*drip)*smoothstep(.31,.58,stains);
        c*=1.+f*((reed-.5)*.328+.06*micro*thread+.118*(curl2-.5));
        c=mix(c,vec3(.313,.241,.155),abraded*.33);
        c*=1.-.142*soot-.25*wh;
        hgt=f*((reed-.5)*.00113+.00017*thread*micro+.00167*(.33-abraded));
        rough=m==34?.39:.62;wetness=.143*rain+wh;shine=.163+.26*wetness;
    }
    if(m==36||m==31){
        float tooth=.4*grainA+.6*fine;
        float warp=ns(a*vec2(.3,6.41));
        c*=1.+micro*(.16*(tooth-.5)+.106*(warp-.5))+.124*(stains-.5);
        hgt=micro*(tooth*.00051+warp*.00042);shine=.007;rough=.91;
    }
    if(m==32||m==39||m==6||m==2){
        float bloom=smoothstep(.49,.77,.451*grainA+.36*stains+.189*drip);
        bool brass=m==39||m==2;
        c*=1.+micro*.211*(fine-.5);
        c=mix(c,brass?vec3(.207,.263,.211):vec3(.239,.134,.094),bloom*(brass?.568:.353));
        c*=.93+.137*grainA;
        hgt=.00091*micro*pow(fine,2.42)-.00049*bloom;
        rough=brass?.27:.52;shine=(brass?.69:.284)*(1.13-.74*bloom);
        wetness=.24+.41*rain;
    }
    if(m==38){
        c*=vec3(.682,.739,.774);
        hgt=.0018*ns(a*vec2(.077,.62)+.42);
        rough=.139;shine=.589;wetness=.94;
        vec3 sight=reflect(-v,n);
        float glare=.36+.64*smoothstep(-.149,.28,sight.z);
        float split=sin(11.1*sight.x+14.3*sight.y);
        float band=4.3*ns(vec2(sight.x+sight.y,.458)*.472);
        float roof=.086+.043*split+.072*mix(floor(band)+smoothstep(.84,1.,fract(band)),band,.32);
        float skyline=smoothstep(roof-.021,roof+.021,sight.z);
        float panes=pow(max(.0,cos(sight.x*132.)*cos(sight.z*136.)),8.)*(1.-skyline);
        ambientRim+=mix(vec3(.0041,.0052,.006),vec3(.105,.119,.139),skyline)*(.37+.59*glare)*(.36+.52*stains);
        ambientRim+=panes*vec3(.021,.012,.005);
    }
    if(m==19||m==24){
        vec2 q=masonry(a+vec2(.0015*stains,.0037*grainA),m==19?vec2(.2564,.1449):vec2(.5263,.4255),.0047);
        float puddle=smoothstep(.41,.676,.66*weather+.34*stains);
        wetness=clamp(.184+.805*puddle+.114*(grainA-.5),0.,1.);
        hgt=f*(.0062*q.x*(1.-.558*puddle)+.0038*q.y+.00137*(.53*grainA+.47*fine));
        if(wetTest==2)hgt*=mix(.079,.786,1.-smoothstep(.031,.142,max(footprint.x,footprint.y)));
        rough=.68-.36*wetness;
        ao*=.82+.18*q.x;
        c*=1.+.23*(grainA-.5)+.141*(fine-.5)*micro-.13*puddle;
    }
    if(m>=41&&m<=46){
        // Ground is assigned to a specific plot or wet curb. No grid repeats through the owner's yard.
        vec2 itm=m==42?vec2(.245,.12):m==46?vec2(.156,.362):vec2(.348,.24);
        vec2 layer=masonry(a+.011*vec2(stains,grainA),itm,.0056);
        float sootbed=smoothstep(.23,.62,.54*weather+.31*stains+.15*fine);
        float silt=smoothstep(.374,.684,.69*weather+.31*grainA);
        float edgeWear=(m==43?.047:m==41?.294:m==42?.67:m==46?1.:.42)*(.55+.45*sootbed);
        c*=.76+.314*sootbed+.312*(grainA-.5)+.251*(fine-.5)+.21*micro*(drip-.5)+.32*edgeWear*layer.y;
        c*=1.-.37*edgeWear*(1.-layer.x);
        if(m==43) c=mix(c,vec3(.164,.199,.149),smoothstep(.44,.731,stains)*.67);
        if(m==44) c=mix(c,vec3(.123,.113,.103),smoothstep(.40,.605,.641*stains+.359*soot));
        if(m==46) c=mix(c,vec3(.092,.085,.076),silt*.543);
        wetness=clamp(.19+silt*.63+(m==46?.319:.011),.0,1.);
        hgt=f*(.0089*layer.x*edgeWear*(1.-.62*wetness)+.0027*layer.y+.0097*grainA+.00195*fine);
        ao*=.63+.37*layer.x;
        rough=.91-.62*wetness;
        shine=.019+.27*wetness;
    }
    if(abs(hgt)>.00000001)n=relief(n,p,hgt);
    float graze=pow(1.-sat(dot(n,v)),4.92);
    vec3 skyBounce=vec3(.107,.129,.158)*(.43+.57*smoothstep(-.38,.63,reflect(-v,n).z));
    ambientRim+=skyBounce*(.021+.979*graze)*(m==38?.217:(.117+.94*wetness))*(1.-.591*rough);
 }
 if((m==19||m==24)&&wetTest==1)ambientRim=vec3(.0);
 diff=max(0.,dot(n,Ld));

 vec3 halfV=normalize(Ld+v);
 float spec=pow(max(0.,dot(n,halfV)),m==2?63.:39.)*shine;
 vec3 ambient=mix(vec3(.081,.107,.138),vec3(.274,.364,.459),.38+.62*n.z);
 ambient*=1.-shade*vec3(.574,.555,.511);
 ambient+=vec3(.017,.013,.007)*wallD*(.4+.6*shadow);
 ambientRim*=1.-.681*shade;
 if(m==19||m==24)pool*=(1.-.299*shade)*(1.-.811*apron);
 vec3 direct=vec3(.899,.731,.561)*(.458*diff+spec)*shadow;
 // Date-dark harbor wall, tide line and discrete salt-leach marks.
 if(m!=20 && p.z<.76 && abs(n.z)<.69 && abs(abs(p.y-(-.18*p.x+52.*sin(p.x/270.)))-52.)<1.19){
    float age=ns(p.xz*vec2(.073,.25));
    float brine=1.-smoothstep(-4.168+age*.111,-3.748+age*.33,p.z);
    float wetEdge=1.-smoothstep(-4.23,-2.824+age,p.z);
    c*=1.-.48*wetEdge;
    c=mix(c,vec3(.132,.158,.109),.57*brine);
    c+=vec3(.106,.098,.084)*exp(-abs(p.z+3.81-.34*age)*6.21)*(.41+.59*weather);
 }
 
 vec3 hdr=(c*c*(ambient+direct)*ao+emit+pool+spec*shadow*vec3(.52,.47,.44));

 hdr+=ambientRim;
 // Readable practical lamps in rooms. Local probe intensities use a finite support in metres.
 if(d<107.){
  vec3 share=vec3(.0);
  for(int i=0;i<8;i++){
    float radius=hpos[i].w;
    if(radius<.01)continue;
    vec3 toL=hpos[i].xyz-p;
    float a2=dot(toL,toL);
    if(a2>radius*radius)continue;
    vec3 l=toL*inversesqrt(max(.0001,a2));
    float cosL=sat(dot(l,n));
    float fall=pow(1.-a2/(radius*radius),2.)/(.74+1.05*a2);
    float exponent=4.+117.*(1.-rough)*(1.-rough);
    float peak=pow(sat(dot(normalize(l+v),n)),exponent);
    float varnish=(m==39||m==38||m==2)?.48:.059;
    share+=hcol[i].rgb*fall*(c*c*ao*(.24+1.26*cosL)+varnish*peak*cosL);
  }
  hdr+=share*(1.-smoothstep(80.,107.,d));
 }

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
 if(P.x< -361.&&P.x> -402.&&P.y>267.&&P.y<295.){
    hdr=(hdr-.54*emit)*(.80+.25*smoothstep(.0,8.,abs(P.x+381.)));
 }
 frag=vec4(max(hdr,vec3(.0)),1.);
}
