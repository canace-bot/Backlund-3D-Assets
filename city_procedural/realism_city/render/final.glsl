#version 330
in vec2 uv;
uniform sampler2D img,bloom;
uniform float exposure,t;
out vec4 frag;
float H(vec2 p){vec3 p3=fract(vec3(p.xyx)*.1031);p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);}
vec3 curve(vec3 v){return clamp(v*(2.51*v+.03)/(v*(2.43*v+.59)+.14),0.,1.);}
void main(){
    vec2 q=uv-.5;
    vec3 c=texture(img,uv).rgb+.421*texture(bloom,uv).rgb;
    c*=exposure*(1.-.76*dot(q,q));
    c=curve(c);
    c=pow(c,vec3(.457));
    c=mix(vec3(dot(c,vec3(.23,.66,.11))),c,.913);
    c+=vec3(.004,.009,.012)+.008*(H(gl_FragCoord.xy+vec2(t*49.,-t*27.))-.5);
    frag=vec4(c,1.);
}
