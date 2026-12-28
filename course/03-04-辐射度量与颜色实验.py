"""03-04 | Python 3.9+ | 每个单元独立可运行。"""
# %% 1 距离衰减与投影
import math
def pointLight(I,d,deg):
    if d<=0 or I<0: raise ValueError("需要正距离和非负强度")
    c=max(0,math.cos(math.radians(deg)))
    return [I/d**2,c,I*c/d**2]
for d in [1,2,4]:
    print(d,pointLight(16,d,60))
assert math.isclose(pointLight(16,2,60)[2],2)

# %% 2 轴向圆锥光源
import math
def capLight(L,deg,rho):
    if not (0<=deg<=90 and L>=0 and 0<=rho<=1): raise ValueError()
    theta=math.radians(deg)
    E=math.pi*L*math.sin(theta)**2
    return [2*math.pi*(1-math.cos(theta)),E,E*rho/math.pi]
for angle in [0,30,45,90]:
    print(angle,capLight(4,angle,.6))
assert math.isclose(capLight(4,30,.6)[2],.6)

# %% 3 数值积分找出遗漏的雅可比
from math import pi,cos,sin
for n in [4,16,64,256]:
    h=pi/(2*n)
    T=[(j+.5)*h for j in range(n)]
    E=2*pi*h*sum(cos(t)*sin(t) for t in T)
    wrong=2*pi*h*sum(cos(t) for t in T)
    print(n,round(E,7),round(wrong,7))
assert abs(E-pi)<.00003 and abs(wrong-2*pi)<.00003

# %% 4 白炉测试与方向抽样
from math import pi,sqrt
from random import Random
from statistics import mean,pstdev
rng=Random(31)
rho=.72
for kind in ['uniform','cosine']:
    samples=[]
    for i in range(4096):
        u=rng.random()
        z=u if kind=='uniform' else sqrt(1-u)
        pdf=1/(2*pi) if kind=='uniform' else z/pi
        samples.append((rho/pi)*z/pdf)
    print(kind,round(mean(samples),6),round(pstdev(samples),6))
assert abs(mean(samples)-rho)<1e-10

# %% 5 三刺激值与等色异谱的简化模型
# 教学响应矩阵，不是 CIE 标准观察者数据
A=[[1,0,0,.2],[0,1,0,.3],[0,0,1,.5]]
def observe(s):
    return [sum(x*y for x,y in zip(row,s)) for row in A]
u,v=[.2,.3,.5,0],[0,0,0,1]
print(observe(u),observe(v))
assert observe(u)==observe(v)
print("第四波段截止",observe(u[:3]+[0]),observe(v[:3]+[0]))

# %% 6 sRGB 双向传递与 8 位往返
def encodePair(x):
    y=12.92*x if x<=.0031308 else 1.055*x**(1/2.4)-.055
    return [y,int(255*y+.5),int(255*x+.5)]
def decode(v):
    return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
for x in [0,.003,.018,.18,.5,1]:
    print(x,encodePair(x))
assert all(encodePair(decode(k/255))[1]==k for k in range(256))

# %% 7 两个不透明灰阶的插值
def blend(a,b,t):
    def D(v): return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
    def F(v): return 12.92*v if v<=.0031308 else 1.055*v**(1/2.4)-.055
    y=(1-t)*a+t*b
    x=(1-t)*D(a)+t*D(b)
    return [F(x),y,x,D(y)]
for t in [.25,.5,.75]:
    print(t,blend(0,1,t))
assert abs(blend(0,1,.5)[3]-.21404114)<1e-7

# %% 8 预乘与透明边缘
# 线性 RGBA，左红实，右蓝全透明
a,b=(1,0,0,1),(0,0,1,0)
def pre(c):
    return tuple(x*c[3] for x in c[:3])+(c[3],)
def avg(a,b):
    return tuple((x+y)/2 for x,y in zip(a,b))
correct=avg(pre(a),pre(b))
bad=pre(avg(a,b))
print(correct,bad)
assert correct==(.5,0,0,.5) and bad[2]==.25

# %% 9 Display P3 线性分量转换
def gamut(r,g,b):
    return [1.224940176*r-.224940176*g,
            -.042056955*r+1.042056955*g,
            -.019637555*r-.078636046*g+1.098273601*b]
for p in [(1,0,0),(0,1,0),(.4,.6,.5),(1,1,1)]:
    s=gamut(*p)
    print(p,s,[max(0,min(x,1)) for x in s])
assert max(abs(x-1) for x in gamut(1,1,1))<1e-9

# %% 10 合成一个可查看的灰阶 PPM 测试卡
from pathlib import Path
from tempfile import TemporaryDirectory
def byte(x):
    return int(255*(12.92*x if x<=.0031308 else 1.055*x**(1/2.4)-.055)+.5)
with TemporaryDirectory() as folder:
    path=Path(folder)/'ramp.ppm'
    data=bytes((byte(x/256) if y<32 else int(255*x/256+.5))
               for y in range(64) for x in range(257) for c in range(3))
    path.write_bytes(b'P6\n257 64\n255\n'+data)
    print(len(path.read_bytes()),data[384],data[32*257*3+384])
    assert data[384]==188 and data[32*257*3+384]==128
    # 在此行前复制 path 到持久目录即可保留图像。

