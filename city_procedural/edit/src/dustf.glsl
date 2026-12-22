#version 330
in vec2 uv;in vec3 color;in float a,d,r;
flat in float style;
uniform sampler2D depth,grain;
uniform float t,zNear,zFar;
uniform vec2 res;
out vec4 frag;
void main(){
    float rho=length(uv);if(rho>1.)discard;
    float z=texture(depth,gl_FragCoord.xy/res).r;
    float b=zNear*zFar/(zFar-z*(zFar-zNear));
    float fade=1.-smoothstep(-.3,.6,(d-b)/max(.01,r));
    if(style==2.){
        float glow=2.*pow(1.-rho,4.)+.16*(1.-rho*rho)*(1.-rho);
        if(d>b+min(r*.42,.43))discard;
        frag=vec4(color*color*vec3(2.49,2.07,1.57),clamp(a*glow*exp(-.0025*d),0.,1.));return;
    }
    float q=texture(grain,uv*.29+vec2(-.053*t,.023*t)).r;
    float j=texture(grain,uv*.72+vec2(-.026*t,.019*t)).r;
    float f=1.-smoothstep(.04,.93,rho+.65*(q-.5)+.226*(j-.5));
    vec3 c=mix(color*color*(.64+.61*q),vec3(.071,.081,.098),1.-exp(-d*.0015));
    frag=vec4(c,clamp(f*fade*a*exp(-.0013*d),0.,1.));
}
