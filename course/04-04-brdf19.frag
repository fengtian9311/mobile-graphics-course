#version 450
layout(location=0) in vec3 worldN;
layout(location=1) in vec3 toEye;
layout(location=2) in vec4 lightClip;
layout(set=0,binding=0) uniform sampler2DShadow shadowMap;
layout(location=0) out vec4 color;
layout(push_constant) uniform Params {
    vec4 directionAndBias;
    vec4 baseAndMetal;
    vec4 intensityAndRoughness;
} pc;
float visibility(vec4 p) {
    if(p.w<=0.0) return 1.0;
    vec3 q=p.xyz/p.w;
    vec2 st=q.xy*0.5+0.5;
    if(any(lessThan(st,vec2(0))) || any(greaterThanEqual(st,vec2(1)))
        || q.z<0.0 || q.z>1.0) return 1.0;
    return textureLod(shadowMap,vec3(st,q.z-pc.directionAndBias.w),0.0);
}
void main(){
    vec3 n=normalize(worldN),v=normalize(toEye),l=normalize(pc.directionAndBias.xyz);
    float nv=clamp(dot(n,v),0.0,1.0),nl=clamp(dot(n,l),0.0,1.0);
    if(nv<=0.0 || nl<=0.0) {color=vec4(0,0,0,1);return;}
    vec3 h=normalize(l+v);
    float nh=clamp(dot(n,h),0.0,1.0),vh=clamp(dot(v,h),0.0,1.0);
    float m=clamp(pc.baseAndMetal.a,0.0,1.0);
    vec3 base=pc.baseAndMetal.rgb;
    vec3 f0=mix(vec3(.04),base,m);
    vec3 F=f0+(1.0-f0)*pow(1.0-vh,5.0);
    float a=clamp(pc.intensityAndRoughness.a,.08,1.0);
    a*=a;
    float a2=a*a,k=(1.0-nh*nh)+a2*nh*nh;
    float D=a2/(3.14159265*k*k);
    float den=nl*sqrt(nv*nv*(1.0-a2)+a2)+nv*sqrt(nl*nl*(1.0-a2)+a2);
    float vis=.5/max(den,1e-7);
    vec3 fd=(1.0-m)*(1.0-F)*base/3.14159265;
    vec3 outgoing=(fd+F*D*vis)*nl*pc.intensityAndRoughness.rgb;
    color=vec4(outgoing*visibility(lightClip),1.0);
}
