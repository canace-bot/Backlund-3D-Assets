#version 330
in vec3 pos;
in float radius;
in vec3 tint;
in float opacity, kind;
uniform vec3 eye,R,U,B;
uniform float fl,zNear,zFar;
out vec2 uv;out vec3 color;out float a,d,r;
flat out float style;
void main(){
    vec2 coords[6]=vec2[6](vec2(-1,-1),vec2(1,-1),vec2(1,1),vec2(-1,-1),vec2(1,1),vec2(-1,1));
    uv=coords[gl_VertexID];vec3 p=pos-eye;float z=-dot(p,B);
    gl_Position=vec4((dot(p,R)+uv.x*radius)*fl*1.125,(dot(p,U)+uv.y*radius)*fl*2.,z*(zFar+zNear)/(zFar-zNear)-2.*zFar*zNear/(zFar-zNear),z);
    color=tint; a=opacity;style=kind;d=z;r=radius;
}
