#version 450
layout(input_attachment_index=0,set=0,binding=1) uniform usubpassInput first;
layout(input_attachment_index=1,set=0,binding=0) uniform usubpassInput second;
layout(location=0) out uvec4 result;
void main(){
    uvec4 b=subpassLoad(first);
    uvec4 a=subpassLoad(second);
    result=uvec4(a.x,b.x,a.y+b.y,a.z+2u*b.z);
}
