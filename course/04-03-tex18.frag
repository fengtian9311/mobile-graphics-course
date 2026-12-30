#version 450
layout(location=0) in vec2 uv;
layout(set=0,binding=0) uniform sampler2D tex;
layout(location=0) out vec4 color;
layout(push_constant) uniform Params { int mode; float level; } opt;
void main() {
    vec2 gx=dFdx(uv);
    vec2 gy=dFdy(uv);
    vec2 tiled=fract(uv);
    if(opt.mode==0) color=texture(tex,uv);
    else if(opt.mode==1) color=textureLod(tex,tiled,opt.level);
    else color=textureGrad(tex,tiled,gx,gy);
}
