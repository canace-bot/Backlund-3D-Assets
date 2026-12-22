#version 330
in vec3 pos, normal;
in vec3 color;
in float mat;
#ifndef RAW
in vec3 origin,xx,yy,zz;
#endif
uniform vec3 eye,R,U,B;
uniform float fl,zNear,zFar;
uniform mat4 lightMat;
out vec3 P, N, C, L, D;
flat out float M;
flat out float AXIAL;
void main(){
#ifdef RAW
AXIAL=0.;P=pos;N=normal;D=vec3(1.0);L=P;
#else
AXIAL=abs(normal.y);P=origin+mat3(xx,yy,zz)*pos;
D=max(vec3(.00001),vec3(length(xx),length(yy),length(zz)));
N=normalize(mat3(xx,yy,zz)*(normal/(D*D)));L=pos*D;
#endif
C=color;M=mat;
#ifdef SHADOW
gl_Position=lightMat*vec4(P,1.);
#else
vec3 p=P-eye;
float z=-dot(B,p);
gl_Position=vec4(dot(p,R)*fl*1.125,dot(p,U)*fl*2.,z*(zFar+zNear)/(zFar-zNear)-2.*zFar*zNear/(zFar-zNear),z);
#endif
}
