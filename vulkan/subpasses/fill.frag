#version 450
layout(location=0) out uvec4 a;
layout(location=1) out uvec4 b;
void main(){
    uvec2 p=uvec2(gl_FragCoord.xy);
    a=uvec4(p,17,255);
    b=uvec4(p.x+p.y,p.x^p.y,53,255);
}
