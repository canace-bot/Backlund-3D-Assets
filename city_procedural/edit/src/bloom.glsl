#version 330
in vec2 uv;
uniform sampler2D img;
uniform vec2 stepUV;
uniform int firstPass;
out vec4 frag;
void main(){
    if(firstPass==1){
        vec3 c=vec3(0.);
        for(int j=-1;j<=1;++j)for(int i=-1;i<=1;++i){
            vec3 s=texture(img,uv+vec2(i,j)*stepUV*1.36).rgb;
            c+=max(s-vec3(.38),vec3(0.));
        }
        frag=vec4(c/9.,1.);return;
    }
    vec3 c=.227027*texture(img,uv).rgb;
    for(int i=-1;i<=1;i+=2){
        c+=.316216*texture(img,uv+stepUV*1.385*float(i)).rgb;
        c+=.070270*texture(img,uv+stepUV*3.231*float(i)).rgb;
    }
    frag=vec4(c,1.);
}
