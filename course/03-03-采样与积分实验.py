"""03-03 采样与蒙特卡洛积分。Python 3.10+ 标准库。"""
# %% 1 一像素中斜边的覆盖率
def coverage(n,k):
    # 单位方形内 x+y<k，取各小格中心；k=m/100
    m=round(k*100)
    hits=sum(100*(i+j+1)<m*n for i in range(n) for j in range(n))
    exact=k*k/2 if k<=1 else 1-(2-k)**2/2
    return [hits,hits/(n*n),exact]
for n in (1,2,4,16,64):print(n,coverage(n,1))
assert coverage(4,1)==[6,.375,.5]

# %% 2 同一条纬带，三种抽法
from math import acos,pi
def band(lo,hi):
    assert 0<=lo<hi<=1
    return [(acos(lo)-acos(hi))*2/pi,hi-lo,hi*hi-lo*lo]
for j in range(5):print(j,band(j/5,(j+1)/5))
for k in range(3):
    assert abs(sum(band(j/5,(j+1)/5)[k] for j in range(5))-1)<1e-12

# %% 3 圆盘到半球，独立检查半径和高度
from math import sqrt,sin,cos,pi
def lift(u,v):
    assert 0<=u<=1 and 0<=v<=1
    r=sqrt(u)
    return [r*cos(2*pi*v),r*sin(2*pi*v),sqrt(1-u)]
for u in (0,.25,.5,.99,1):
    x,y,z=lift(u,.125)
    print(u,round(x,4),round(y,4),round(z,4))
    assert abs(x*x+y*y+z*z-1)<1e-12

# %% 4 归一化积分与错配的密度
from math import sqrt
def estimate(n,slope):
    a=b=bad=0.
    for i in range(n):
        u=(i+.5)/n
        a+=2*u*(1+slope*u)
        b+=1+slope*sqrt(u)
        bad+=1+slope*u
    return [a/n,b/n,bad/n,1+2*slope/3]
for n in (1,4,64,4096):print(n,estimate(n,1))
assert estimate(4,0)==[1,1,1,1]
assert abs(estimate(4096,1)[2]-1.5)<1e-12

# %% 5 随机重复，测量标准差而非单次误差
from statistics import mean,stdev
from math import sqrt
from random import Random
for n in (4,16,64,256):
    r=Random(371)
    values=[sum(2*r.random() for _ in range(n))/n for _ in range(1024)]
    print(n,round(mean(values),5),round(stdev(values),5),round(1/sqrt(3*n),5))
    assert abs(stdev(values)*sqrt(3*n)-1)<.12

# %% 6 分层与独立抽样的对照
from statistics import stdev
from random import Random
r=Random(413)
for n in (4,16,64):
    plain=[]; strat=[]
    for _ in range(512):
        u=[r.random() for i in range(n)]
        plain.append(2*sum(u)/n)
        strat.append(2*sum((i+x)/n for i,x in enumerate(u))/n)
    print(n,round(stdev(plain),6),round(stdev(strat),6))
    assert abs(stdev(plain)-n*stdev(strat))<1e-12

# %% 7 亮斑漏采与零命中
def miss(c,n):
    assert 0<=c<=1 and n>=1
    return [1-c,1-c*c,c**n,c**(2*n)]
for n in (1,16,64,256):print(n,miss(.99,n))
assert abs(miss(.99,16)[3]-.72498033596)<1e-8

# %% 8 对同一方向计算完整混合密度
from math import pi
def mixture(z,c,alpha):
    assert 0<z<=1 and 0<c<1 and 0<=alpha<1
    q0=z/pi
    q1=1/(2*pi*(1-c)) if z>=c else 0
    q=(1-alpha)*q0+alpha*q1
    L=1+15*int(z>=c)
    return [q0,q1,q,L*z/(pi*q)]
for z in (.2,.98,.99,.999):print(z,mixture(z,.99,.5))
for a in (0,.25,.5,.9):
    n=10000
    total=0
    for i in range(n):
        z=(i+.5)/n
        _,_,q,w=mixture(z,.99,a)
        total+=q*w*2*pi/n
    assert abs(total-(1+15*(1-.99**2)))<1e-10

# %% 9 直接光的测度与两种权重
def weights(select,area,d,light_cos,p_bsdf):
    assert min(select,area,d,light_cos)>0 and p_bsdf>=0
    p=select*d*d/(area*light_cos)
    a=p*p/(p*p+p_bsdf*p_bsdf)
    return [p,a,1-a]
print(weights(.25,4,2,.5,.25))
assert weights(.25,4,2,.5,.25)[:2]==[.5,.8]

# %% 10 二进制反转与二维点集
def radical(i):
    y,b=0.,.5
    while i:
        y+=b*(i&1)
        i>>=1
        b*=.5
    return y
print([radical(i) for i in range(8)])
for n in (4,8,16,64):
    assert sorted(int(n*radical(i)) for i in range(n))==list(range(n))

# %% 11 复算 GPU 的两个方向估计
from math import pi,sqrt,cos
def reference(n):
    a=b=0.
    for i in range(n):
        u=(i+.5)/n
        j=i;bit=.5;v=0
        while j:
            v+=(j&1)*bit
            j>>=1
            bit*=.5
        c=cos(2*pi*v)
        a+=2*u*(1+u+.5*sqrt(1-u*u)*c)
        b+=1+sqrt(u)+.5*sqrt(1-u)*c
    return [a/n,b/n]
for n in (1,16,63,64,65,128,256,512):
    print(n,[round(x,7) for x in reference(n)])
assert max(abs(v-5/3) for v in reference(512))<.001
