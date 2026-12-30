"""04-04 PBR、光照与阴影。Python 3.10+ 标准库。"""
# %% 1 点光源与投影面积
from math import cos,radians,pi
def light(i,d,angle,rho):
    e=i*max(0,cos(radians(angle)))/d**2
    return [e,rho*e/pi]
print(light(8,2,60,.5))
assert abs(light(8,2,60,.5)[0]-1)<1e-12

# %% 2 介质与 Schlick
def schlick(f0,c):
    return f0+(1-f0)*(1-c)**5
def fresnel(eta,c):
    f0=((eta-1)/(eta+1))**2
    return [f0,schlick(f0,c)]
print(fresnel(1.5,.5))
assert abs(fresnel(1.5,.5)[1]-.07)<1e-12

# %% 3 GGX 法线分布的投影归一化
from math import pi
def ndf(r,h):
    a=r*r
    return a*a/(pi*((1-h*h)+a*a*h*h)**2)
for r in (.25,.5,.75,1.):
    n=40000
    mass=sum(ndf(r,(i+.5)/n)*(i+.5)/n for i in range(n))*2*pi/n
    print(r,ndf(r,1),mass)
    assert abs(mass-1)<.0001

# %% 4 高度相关 Smith 可见性
from math import sqrt
def smith(r,v,l):
    a2=r**4
    gv=sqrt(v*v*(1-a2)+a2)
    gl=sqrt(l*l*(1-a2)+a2)
    vis=.5/(l*gv+v*gl)
    return [vis,4*v*l*vis]
for r in (.1,.4,1):
    print(r,smith(r,.2,.7))
    assert smith(r,.2,.7)==smith(r,.7,.2)
assert smith(1,1,1)==[.25,1.]

# %% 5 正视下的 BRDF 分解
from math import pi,sqrt
def lobe(r,m,l):
    base=.6;h=sqrt((1+l)/2)
    f0=.04*(1-m)+base*m
    f=f0+(1-f0)*(1-h)**5
    a2=r**4
    d=a2/(pi*(1-h*h+a2*h*h)**2)
    vis=.5/(l+sqrt(l*l*(1-a2)+a2))
    diffuse=(1-m)*(1-f)*base/pi
    spec=d*vis*f
    return [diffuse,spec,(diffuse+spec)*l]
print(lobe(.5,0,1),lobe(.5,1,1))
assert lobe(.5,1,1)[0]==0 and lobe(.5,1,0)[2]==0

# %% 6 白炉积分
from math import pi,sqrt
def furnace(r,m,n):
    total=0.
    for i in range(n):
        l=(i+.5)/n;h=sqrt((1+l)/2)
        f0=.04*(1-m)+.6*m
        f=f0+(1-f0)*(1-h)**5
        d=r**4/(pi*(1-h*h+r**4*h*h)**2)
        vis=.5/(l+sqrt(l*l*(1-r**4)+r**4))
        total+=l*((1-m)*(1-f)*.6/pi+d*vis*f)
    return 2*pi*total/n
for r in (.25,.5,1):
    for m in (0,1):
        a=furnace(r,m,8192);b=furnace(r,m,16384)
        print(r,m,round(b,6),abs(a-b))
        assert 0<b<=1 and abs(a-b)<.0001

# %% 7 光源坐标和比较方向
def visibility(z,w,s,b):
    if w<=0 or not 0<=z<=w:return None
    return int(z/w-b<=s)
assert visibility(.84,2,.4,0)==0
assert visibility(.84,2,.4,.03)==1
assert visibility(-.1,1,.4,0) is None
print(visibility(.84,2,.4,.03))

# %% 8 PCF 比较以后再过滤
def pcf(z,bias):
    depths=[.32,.4,.55,.73]
    flags=[int(z-bias<=t) for t in depths]
    return [*flags,sum(flags)/4,int(z-bias<=sum(depths)/4)]
for z in (.35,.48,.6):print(z,pcf(z,0))
assert pcf(.48,0)[4:]==[.5,1]

# %% 9 偏移的两个约束
def biascase(b):
    return [int(.402-b<=.4),int(.415-b<=.4)]
for b in (0,.005,.02):print(b,biascase(b))
assert biascase(.005)==[1,0]

# %% 10 级联分区
def splits(n,f,count,t):
    return [(1-t)*(n+(f-n)*i/count)+t*n*(f/n)**(i/count)
            for i in range(count+1)]
for t in (0,.5,1):
    d=splits(1,256,4,t);print(t,d)
    assert all(a<b for a,b in zip(d,d[1:]))
assert splits(1,256,4,1)==[1,4,16,64,256]

# %% 11 倾斜网格上的正反面与纹理
from math import sqrt,pi
# 第 1 讲绕序法线朝 +Z。相机在原点，取双面材质朝相机的一侧。
N=(.6,0,-.8)
L=(.6,0,-.8)
def panel19(x,y):
    a=x/48-1;b=y/48-1;z=1.5/(1-.75*a)
    X=a*z;Y=b*z
    nv=(.8-.6*a)/sqrt(a*a+b*b+1)
    return [(X+1)/2,(Y+1)/2,nv]
for x in (20.5,48.5,68.5):
    u,v,nv=panel19(x,48.5)
    print(x,u,v,nv)
    assert 0<nv<=1
nl=sum(a*b for a,b in zip(N,L))
assert abs(nl-1)<1e-12

# %% 12 单次散射材质球和正交阴影图
from math import sqrt,pi
import sys
def unit(p):
    n=sqrt(sum(x*x for x in p))
    return tuple(x/n for x in p)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
V=(0.,0.,1.)
L=unit((-.6,.45,1))
H=unit(tuple(a+b for a,b in zip(V,L)))
def shade(n,r,m):
    v,l,h,c=dot(n,V),dot(n,L),max(0,dot(n,H)),dot(V,H)
    if min(l,v)<=0:return (0.,)*3
    a2=r**4
    D=a2/(pi*(1-h*h+a2*h*h)**2)
    vis=.5/(l*sqrt(v*v*(1-a2)+a2)+v*sqrt(l*l*(1-a2)+a2))
    rgb=[]
    for base in (.72,.25,.075):
        f0=.04*(1-m)+base*m
        F=f0+(1-f0)*(1-c)**5
        rgb.append(4*l*((1-m)*(1-F)*base/pi+D*vis*F))
    return rgb
def encode(x):
    t=x/(1+x)
    return round(255*(12.92*t if t<=.0031308 else 1.055*t**(1/2.4)-.055))
def sphere(r,m):
    image=[]
    for j in range(96):
        for i in range(96):
            x=(i-47.5)/44;y=(47.5-j)/44;q=x*x+y*y
            if q>=1:image.append((16,25,44));continue
            image.append(tuple(map(encode,shade((x,y,sqrt(1-q)),r,m))))
    return image
# 光源视口下的两个正交深度层。中间圆盘在接收面之前。
def shadow(bias,radius):
    def floor_z(x,y):return .45+.15*x
    atlas=[]
    for j in range(32):
        for i in range(32):
            x,y=(i+.5)/32,(j+.5)/32
            gap=max(0,.2-((x-.5)**2+(y-.5)**2)**.5)
            atlas.append(floor_z(x,y)-gap*.5)
    out=[]
    for j in range(96):
        for i in range(96):
            z=floor_z((i+.5)/96,(j+.5)/96)
            lit=0
            for dy in range(-radius,radius+1):
                for dx in range(-radius,radius+1):
                    u=max(0,min(31,i//3+dx));v=max(0,min(31,j//3+dy))
                    lit+=int(z-bias<=atlas[v*32+u])
            out.append(lit/(2*radius+1)**2)
    return out
spheres=[sphere(r,m) for m in (0,1) for r in (.25,.5,.9)]
maps=[shadow(b,k) for b,k in [(0,0),(.002,0),(.007,1),(.05,1)]]
print('shadow area', [round(sum(1-v for v in img),3) for img in maps])
assert all(len(p)==9216 for p in spheres+maps)
assert sum(maps[0])<sum(maps[1]) and sum(maps[2])<sum(maps[3])
assert len({tuple(im) for im in spheres})==6
if '--export' in sys.argv:
    for i,img in enumerate(spheres):
        with open(f'brdf{i}.ppm','xb') as fp:
            fp.write(b'P6\n96 96\n255\n'+bytes(c for p in img for c in p))
    for i,img in enumerate(maps):
        with open(f'visibility{i}.pgm','xb') as fp:
            fp.write(b'P5\n96 96\n255\n'+bytes(round(x*255) for x in img))
