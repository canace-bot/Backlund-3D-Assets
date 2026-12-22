"""Opt-in branch: finer, depth-limited cooking/combustion volumes and physical recesses.
The host owns camera and time mapping. No base modules, geometry caches or scenes are changed.
Only valid against the overlay ABI under review/batch_next. Axes xyz (metres).
"""
import numpy as np
from functools import lru_cache
def layers():return ('home_pass','aperture_r')
def lights():
    from hearth_r import lights as original
    return original()
def billboards(t):
    from hearth_r import billboards as original
    return original(t)
def mesh():
    from hearth_r import mesh as original
    return original()
def fixed(s):
    from hearth_r import fixed as original
    from coal import zrot
    original(s)
    # Low charcoal crust hides a fraction of the original emissive coal. Keep
    # the original iron basket, logs, fireback, source and structural side panels.
    rng=np.random.default_rng(449)
    p=np.array([-409.041,350.759,2.027])
    for k in range(43):
        x=rng.uniform(-.731,.712);y=rng.uniform(-.351,.124)
        pos=p+[x,y,-.111+rng.uniform(-.019,.098)]
        s.sphere(pos,(rng.uniform(.038,.105),.051,.046),rng.choice(['3C3028','312B2A','4B3B31','392E26']),15,zrot(rng.uniform(0.,3.14)),True)
        if k%4==1:s.sphere(pos+[.027,-.018,.036],(.019,.008,.009),'9B441F',7,None,True)
    # Ash flakes on the slate ledge: avoid suspended debris in the air.
    for i in range(57):
        v=p+[rng.uniform(-.814,.819),rng.uniform(-.889,-.519),1.7552-2.027]
        rad=rng.uniform(.004,.021)
        s.box(v,(rad,.68*rad,.004),rng.choice(['473E36','716052','51433A']),15,zrot(rng.uniform(0.,3.14)))
    # Tapered-depth reveal on shaft side of fixed glass, clear of the stair.
    q=np.array([-102.03,402.27,0.])
    for y in (5.863,6.42,8.463,10.981):
        for x in (-.916,.916):
            s.box(q+[x,y,4.031],(.066,.043,1.571),'78654D',34)
        for z in (3.275,4.772):s.box(q+[0.,y,z],(1.876,.042,.054),'978262',34)
    for i in range(24):
        x=rng.uniform(-.774,.744);y=rng.uniform(5.864,6.872)
        s.box(q+[x,y,3.2492],(.023,.017,.006),'6B6050',36,zrot(i))
    for i in range(4):
        s.box(q+[1.519,.809+.227*i,5.805],(.056,.155,.008),'9C8668',34)
    # Small fasteners on iron hinges and the soot collar, inside the existing footprint.
    for x,mid,k in ((5.5774,4.073,.099),(5.9909,4.044,.119)):
        for z in (mid-k,mid+k):
            s.sphere(q+[x,6.469,z],(.008,.007,.008),'88684B',39,None,True)
    for i in range(9):
        a=i*.698132
        s.sphere(q+[6.144+.091*np.cos(a),7.159+.091*np.sin(a),5.245],(.009,.009,.009),'A08562',32,None,True)

# Segment integration uses bounded chords, attenuates the background and stops at actual scene depth.
AIR=r"""
        if(hearth){
            float h=r.z;
            // Shearing sheets rise from the two sides of five uneven split logs.
            float th=h-.886*t;
            float a=eddies(vec3(r.x+.117*r.y,r.y,th)*.493)-.538;
            float b=eddies(vec3(r.xy,th*.826)*1.173+vec3(.17,.35,.061))-.538;
            float sway=.061*h*sin(5.19*t-7.31*h+8.2*r.x);
            float x=r.x+.071*a+.046*b+sway+h*a*.18;
            float y=r.y+.046*sin(8.91*x+5.4*h-t*3.64)-.093*a;
            float fuel=.38*sin(25.57*x+5.17*y-.67)+.26*sin(40.89*x-7.18*y+1.03);
            float veil=1.-smoothstep(.026,.22,abs(y-.01));
            float width=1.-smoothstep(.504,.792,abs(x));
            float envelope=(1.-smoothstep(.116,.857,h))*smoothstep(.001,.067,h);
            float wake=.123*sin(5.93*t-7.22*h+11.34*x)+.096*cos(3.16*t+11.2*y+5.33*x-8.96*h);
            float burn=.838+fuel*.448+(.22*veil-.119)+a*1.529+b*.917+wake-h*1.361;
            float film=(1.-smoothstep(.024,.108,abs(y+.059*sin(17.73*x+5.21*h-t*4.236)-a*.188)));
            float density=width*envelope*veil*smoothstep(.075,.612,burn)*(.346+.893*film);
            float alpha=1.-exp(-density*stepM*9.19);
            vec3 gold=mix(vec3(1.482,.118,.012),vec3(3.103,1.047,.167),smoothstep(.138,.942,burn));
            gold=mix(gold,vec3(3.353,2.362,.966),smoothstep(.803,1.349,burn)*film*envelope);
            float smoke=(1.-smoothstep(.011,.176,abs(y+.037)))*smoothstep(.331,.686,h)*(1.-smoothstep(.618,.915,h))*width;
            float ash=1.-exp(-stepM*smoke*smoothstep(.035,.245,a+b*.48)*.632);
            sum+=trans*(gold*alpha+(1.-alpha)*ash*vec3(.118,.095,.079));
            trans*=(1.-alpha)*(1.-ash);
        }else{
            // Two finite oily plumes. The open sash is south-west, the existing flue goes up on the right.
            float h=r.z;
            float age=h/.412;
            float gust=sin((t-age)*1.728)+.331*cos((t-age)*3.17+.95);
            vec2 shift=vec2(.106,.157)*h*h+vec2(.034,.019)*gust*h;
            vec2 p=r.xy-shift;
            float v=eddies(vec3(p,h-.391*t)*.854)-.538;
            float w=eddies(vec3(p.y+.025*t,p.x,h-.367*t)*1.919)-.538;
            p+=vec2(v,w)*(.086+.143*h);
            vec2 a=p-vec2(-.051,.026)*exp(-2.415*h);
            vec2 b=p-vec2(.041,-.048)*exp(-2.78*h);
            float spread=.036+.147*h;
            float rho=exp(-dot(a,a)/(spread*spread))+.804*exp(-dot(b,b)/(.831*spread*spread));
            float rise=smoothstep(.0,.036,h)*(1.-smoothstep(.134,.696,h));
            float fold=smoothstep(.04,.862,.47+2.18*v+1.13*w);
            float alpha=1.-exp(-stepM*rho*rise*(.088+.982*fold)*6.333);
            sum+=trans*alpha*mix(vec3(.403,.348,.271),vec3(.327,.352,.367),smoothstep(.037,.429,h));
            trans*=1.-alpha;
        }
"""
GLASS=r"""
 if(M>49.5&&M<50.6){
    bool back=M<50.12;
    vec3 q=p-vec3(-102.03,402.27,0.);
    vec2 center=back?vec2(sign(q.x)*.462,4.039):vec2(1.152,5.967);
    vec2 size=back?vec2(.42,.712):vec2(.46,.174);
    vec2 co=vec2(back?q.x:q.y,q.z);
    vec2 rim=size-abs(co-center);
    float border=1.-smoothstep(.0,.071,min(rim.x,rim.y));
    float fog=ns(co*.64),draw=ns(co*vec2(.731,.078));
    vec3 warp=normalize(n+vec3(.036*(draw-.5),.034*(fog-.5),.008*sin(43.12*co.x+draw)));
    float fres=.044+.713*pow(sat(1.-abs(dot(v,warp))),4.216);
    vec3 ray=reflect(-v,warp);
    vec3 tint=back?vec3(.082,.105,.129):vec3(.128,.109,.077);
    vec3 lamp=back?vec3(.133,4.89,5.783):vec3(4.038,1.994,5.716);
    float hot=pow(sat(dot(ray,normalize(lamp-q))),97.);
    vec3 sheen=tint*(.84+.23*fog)+vec3(.594,.378,.17)*hot;
    float deposit=border*sat(.066+.162*draw+.11*fog);
    frag=vec4(sheen,clamp(fres+.046+.128*fog+deposit,.072,.812));return;
 }
"""
LIGHT=r"""
 // Home pass | near-field material cues, bed and ash, optical shadow of the real front grate.
 if(d<10.&&abs(p.x+409.041)<2.03&&abs(p.y-350.759)<1.97&&p.z<3.514){
    vec3 q=p-vec3(-409.041,350.759,2.027);
    vec3 flame=vec3(.041*sin(6.203*t),-.016,.22+.036*cos(7.064*t));
    vec3 l=flame-q;
    float s=sat(dot(n,normalize(l)));
    float v0=dot(l,l);
    float phase=.836+.086*sin(t*6.7)+.059*cos(t*3.17)+.043*cos(t*12.918-1.891*q.x);
    float range=(1.-smoothstep(.861,1.954,length(q)));
    float fade=phase*range*s/(.326+v0);
    float u=(-.437-q.y)/max(.001,l.y);
    float a=q.x+l.x*u;
    float z=q.z+l.z*u;
    float shadow=1.-smoothstep(.006,.045,abs(fract((a+.9295)/.143+.5)-.5)*.143);
    float fall=step(.0,u)*step(u,1.)*step(abs(a),1.)*step(-.206,z)*step(z,.306);
    hdr+=vec3(.816,.219,.044)*fade*(1.-.529*shadow*fall)*(c*c*ao+.021);
    if(m==7 && q.y>-.436 && q.z<.306){
        vec2 w=vec2(q.x+q.y*.339,q.z+q.y*.675);
        float crust=smoothstep(.437,.674,ns(w*2.158)*.723+.277*ns(w*4.99));
        hdr*=.083+.921*crust*phase;
    }
 }
 if(d<7.&&abs(p.x+96.255)<1.46&&abs(p.y-408.989)<1.102&&p.z>3.58&&p.z<6.22){
    vec3 q=p-vec3(-96.255,408.989,4.459);
    float soot=exp(-11.36*pow(abs(q.x-.369),2.))*smoothstep(.09,.331,q.z);
    float fleck=ns(q.xz*vec2(1.971,.551));
    float scratch=ns(vec2(q.x*.88,q.y*5.17));
    if(q.y>.54&&abs(n.y)>.72){
        float scum=.26*soot+.163*exp(-4.1*abs(q.z-.103))*exp(-3.8*abs(q.x));
        hdr*=1.-scum*(.604+.659*fleck);
    }
    if(m==32&&abs(q.z)<.117&&n.z>.327){
        float old=1.-smoothstep(.003,.019,abs(length(q.xy)-.176));
        float halo=(1.-smoothstep(.025,.302,length(q.xy)))*smoothstep(.13,.166,length(q.xy));
        hdr+=vec3(.044,.029,.017)*old*(.18+.821*scratch);
        hdr*=1.-halo*(.126+.167*scratch);
    }
 }
"""
def shading(key,source):
    if key not in ('air','objs') or '// Home pass |' in source:return source
    if key=='air':
        if '// Small object-space media' not in source or '    return back*trans+sum;' not in source:return source
        i=source.find('        if(hearth){',source.find('// Small object-space media'))
        j=source.find('    }\n    return back*trans+sum;',i)
        if i<0 or j<=i:return source
        return source[:i]+'        // Home pass | optical volumes\n'+AIR+source[j:]
    i=source.find(' if(M>49.5&&M<50.6){');j=source.find(' // Tempered, transmissive rolling glass.',i)
    k=source.find(' // Household use is localized',j)
    if min(i,j,k)<0 or not i<j<k:return source
    return source[:i]+GLASS+source[j:k]+LIGHT+source[k:]
