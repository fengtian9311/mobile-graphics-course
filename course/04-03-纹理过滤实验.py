"""04-03 纹理过滤、LOD 与抗锯齿。Python 3.10+。"""
# %% 1 纹素中心和寻址
from math import floor
def taps(u,n,repeat):
    s=u*n-.5;i=floor(s)
    def index(j):return j%n if repeat else min(n-1,max(0,j))
    return [index(i),index(i+1),s-i]
for u in (-.125,0,.125,.5,1):print(u,taps(u,4,1),taps(u,4,0))
assert taps(0,4,1)==[3,0,.5] and taps(0,4,0)==[0,0,.5]

# %% 2 双线性四个权重
def bilinear(x,y):
    w=[(1-x)*(1-y),x*(1-y),(1-x)*y,x*y]
    return [*w,sum(a*b for a,b in zip(w,[0.,1.,.5,.25]))]
for x,y in [(0,0),(.25,.75),(.5,.5),(1,1)]:
    r=bilinear(x,y);print(r)
    assert abs(sum(r[:4])-1)<1e-12
assert bilinear(.5,.5)[-1]==.4375

# %% 3 非二次幂和压缩块预算
def chain(w,h,block,size):
    levels=[]
    while True:
        levels.append((w,h,((w+block-1)//block)*((h+block-1)//block)*size))
        if w==h==1:return levels
        w=max(1,w//2);h=max(1,h//2)
for arg in [(7,5,1,4),(7,5,4,16),(1024,1024,1,4)]:
    r=chain(*arg);print(arg,r,sum(x[2] for x in r))
assert sum(x[2] for x in chain(7,5,4,16))==96

# %% 4 线性光和预乘
def enc(x):return 12.92*x if x<=.0031308 else 1.055*x**(1/2.4)-.055
print('linear average encoded',enc(.5))
# 不透明红和全透明蓝，各占一半，黑底
straight=[.5*.5,0.,.5*.5];premul=[.5,0.,0.]
print(straight,premul)
assert round(255*enc(.5))==188 and premul[2]==0

# %% 5 两个方向与各向同性 LOD
from math import hypot,log2,floor
def lod(a,b,bias):
    rho=max(a,b)
    m=min(8,max(0,log2(max(1e-12,rho))+bias))
    k=floor(m)
    return [rho,m,k,min(k+1,8),m-k]
print(lod(8,1,0),lod(6,2,0))
assert lod(8,1,0)[1]==3
assert lod(0,0,0)[1]==0

# %% 6 斜切矩阵的主轴
from math import sqrt,hypot
def axes(a,b,h):
    # J 的两列为 (a,0)、(h,b)
    t=a*a+h*h+b*b
    d=(a*b)**2
    p=sqrt(.5*(t+sqrt(max(0,t*t-4*d))))
    q=abs(a*b)/p if p else 0.
    return [p,q,max(abs(a),hypot(h,b))]
for h in (0,1,4,8):
    p,q,w=axes(4,1,h);print(h,p,q,w)
    assert abs(p*q-4)<1e-9 and p+1e-10>=w

# %% 7 导数跨越环绕边界
from math import log2
u0,u1=.99,1.01
for d in (u1-u0,u1%1-u0%1):
    print('du',d,'LOD',log2(abs(d)*256))
assert abs((u1-u0)*256-5.12)<1e-9

# %% 8 透视商的解析梯度
def surface(x,y):
    a=x/48-1;b=y/48-1
    z=1.5/(1-.75*a)
    return ((a*z+1)/2,(b*z+1)/2)
for x,y in [(20,48),(48,48),(60,40),(68,48)]:
    a=x/48-1;b=y/48-1
    u,v=surface(x,y);s=1-.75*a
    du=1.5/(96*s*s);dv=b*.75*du
    h=1e-4
    t,r=surface(x+h,y)
    print(x,u,v,256*du,256*dv)
    assert max(abs((t-u)/h-du),abs((r-v)/h-dv))<1e-6

# %% 9 MSAA 覆盖与着色频率
def coverage(c,f):
    pos=[(.375,.125),(.875,.375),(.125,.625),(.625,.875)]
    mask=[int(x+y<c) for x,y in pos]
    shared=int((f*.5)%1<.5)
    per=sum(m*int((x*f)%1<.5) for m,(x,y) in zip(mask,pos))
    return [sum(mask)/4,shared*sum(mask)/4,per/4]
for f in (1,2,4,8):print(f,coverage(2,f))
assert coverage(2,2)==[1,1,.5]

# %% 10 时间累积与历史拒绝
def temporal(alpha,age):
    x=1.
    for _ in range(age):x=(1-alpha)*x
    return [x,1-x]
for a in (.05,.1,.5,1):
    print(a,temporal(a,8))
assert abs(temporal(.1,8)[0]-.9**8)<1e-12

# %% 11 对窄轴保留细节的代价
from math import ceil,log2
for limit in (1,2,4,8,16):
    major,minor=16,2
    width=max(minor,major/limit)
    count=ceil(major/width)
    print(limit,width,log2(width),count)
    assert count<=limit

# %% 12 倾斜网格的纹理渲染与独立积分基准
import sys
from math import floor,log2,hypot
# 灰度纹理，偶数幂边长；每格 4×4 纹素
pyramid=[[[float((x//4+y//4)%2) for x in range(256)] for y in range(256)]]
while len(pyramid[-1])>1:
    src=pyramid[-1];n=len(src)//2
    pyramid.append([[sum(src[2*j+b][2*i+a] for a in range(2)
                     for b in range(2))/4 for i in range(n)] for j in range(n)])
def sample(k,u,v,linear=True):
    tex=pyramid[k];n=len(tex)
    if not linear:return tex[floor(n*v)%n][floor(n*u)%n]
    s,t=n*u-.5,n*v-.5;i,j=floor(s),floor(t)
    a,b=s-i,t-j
    return sum(wx*wy*tex[(j+y)%n][(i+x)%n] for x,wx in enumerate((1-a,a))
               for y,wy in enumerate((1-b,b)))
def uv(x,y):
    a=x/48-1;b=y/48-1;z=1.5/(1-.75*a)
    return (1+a*z)*.5,(1+b*z)*.5
def texel(x,y,phase,mode):
    u,v=uv(x,y);u+=phase/256
    if mode<2:return sample(0,u,v,mode==1)
    a=x/48-1;b=y/48-1;s=1-.75*a
    rho=max(hypot(4/s**2,3*b/s**2),4/s)
    level=max(0,min(8,log2(rho)));k=floor(level);t=level-k
    return (1-t)*sample(k,u,v)+t*sample(min(8,k+1),u,v)
def reference(x,y):
    # 在原像素上重新投影 16×16 个子样本，边界外延拓同一平面
    total=0
    for j in range(16):
        for i in range(16):
            u,v=uv(x+(i+.5)/16-.5,y+(j+.5)/16-.5)
            total+=(floor(u*64)+floor(v*64))%2
    return total/256
mask18=[16<=x+.5<208/3 and .5*(x+.5)-8<=y+.5<104-.5*(x+.5)
        for y in range(96) for x in range(96)]
assert sum(mask18)==3684
points=[(i%96+.5,i//96+.5) for i,b in enumerate(mask18) if b]
ref=[reference(x,y) for x,y in points]
images18=[]
for mode in range(3):
    row=[texel(x,y,0,mode) for x,y in points]
    moved=[texel(x,y,.5,mode) for x,y in points]
    mae=sum(abs(a-b) for a,b in zip(row,ref))/len(row)
    change=sum(abs(a-b) for a,b in zip(row,moved))/len(row)
    print(mode,'MAE',round(mae,6),'phase change',round(change,6))
    it=iter(row)
    images18.append([round(255*next(it)) if b else 24 for b in mask18])
assert pyramid[-1]==[[.5]]
if '--export' in sys.argv:
    for name,pixels in zip(('point','bilinear','trilinear'),images18):
        with open(name+'.pgm','xb') as out:out.write(b'P5\n96 96\n255\n'+bytes(pixels))
