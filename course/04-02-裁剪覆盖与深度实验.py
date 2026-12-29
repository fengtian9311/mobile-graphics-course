"""04-02 裁剪、覆盖与深度。执行 python 文件名 --ppm 可输出 PPM。"""
# %% 1 齐次线段裁剪
def cut(a,b):
    assert a<=0<b
    t=-a/(b-a)
    return [t, -1+2*t,a+(b-a)*t]
print(cut(-.3125,1.5625))
assert abs(cut(-.3125,1.5625)[0]-1/6)<1e-12

# %% 2 单平面多边形
def near(poly):
    out=[]
    for i,b in enumerate(poly):
        a=poly[i-1];da=a[2];db=b[2]
        if da*db<0:
            t=da/(da-db)
            out.append(tuple(x+t*(y-x) for x,y in zip(a,b)))
        if db>=0:out.append(b)
    return out
p=[(-1,-1,-1,1),(1,-1,1,2),(0,1,1,2)]
q=near(p);print(q)
assert len(q)==4 and len(near(q))==4
assert near([(-1,-1,-1,1)]*3)==[]

# %% 3 视口与半开剪刀框
def window(x,y,w,h):
    a=(1+x)*w/2;b=(1+y)*h/2
    return [a,b,int(0<=a<w and 0<=b<h)]
print(window(1,1,8,6))
assert window(-1,-1,8,6)==[0,0,1]
assert window(1,1,8,6)==[8,6,0]

# %% 4 重心与覆盖
def weights(x,y):
    # A=(0,0), B=(8,0), C=(0,8)
    return [1-(x+y)/8,x/8,y/8]
for x,y in [(1.5,1.5),(4.5,3.5),(6.5,5.5)]:
    a,b,c=weights(x,y);print(a,b,c)
    assert a+b+c==1 and 8*b==x and 8*c==y

# %% 5 共享边唯一归属
def cover(n,mode):
    # 正面积，屏幕 y 向下。对角边从右上到左下。
    a=b=both=hole=0
    for i in range(n):
        for j in range(n):
            e=n-i-j-1
            p=e>0 or (e==0 and mode==1)
            q=e<0 or (e==0 and mode!=2)
            a+=p;b+=q;both+=p and q;hole+=not (p or q)
    return [a,b,both,hole]
for m in range(3):print(m,cover(8,m))
assert cover(8,0)==[28,36,0,0] and cover(8,2)[3]==8

# %% 6 透视校正
def interp(t,w):
    den=1-t+t/w
    return [t,(t/w)/den,1/den]
for w in (1,2,4,8):print(interp(.5,w))
assert abs(interp(.5,2)[1]-1/3)<1e-12

# %% 7 深度的第二次除法陷阱
def depth(t,w):
    # 两端 clip.z 为 0 与 w*0.8，clip.w 为 1 与 w
    den=1-t+t/w
    a=t*.8
    return [a,a/den,.8*t/w/den]
print(depth(.5,2))
assert abs(depth(.5,2)[0]-.4)<1e-12

# %% 8 覆盖、深度写与绘制顺序
def test(order,write):
    z=1.;color='clear'
    for d,c in order:
        if d<z:
            color=c
            if write:z=d
    return color,z
a=[(.2,'near'),(.7,'far')]
for flag in (False,True):print(test(a,flag),test(a[::-1],flag))
assert test(a,1)==test(a[::-1],1) and test(a,0)!=test(a[::-1],0)

# %% 9 定点深度量化
def quant(z,n,bits):
    f=100.
    d=f/(f-n)*(1-n/z)
    m=2**bits-1
    k=int(d*m+.5)
    return [d,k,n*f/(f-(f-n)*k/m)]
for n in (.1,1.):
    for z in (1.,10.,90.):
        print(z,n,quant(z,n,16))
assert quant(90,.1,16)[1]==quant(90.01,.1,16)[1]

# %% 10 四个子样本
def mask(c):
    pts=[(.375,.125),(.875,.375),(.125,.625),(.625,.875)]
    return [int(x+y<c) for x,y in pts]
print(mask(1))
assert mask(1)==[1,0,1,0]

# %% 11 整块边函数的上下界
def bounds(a,b,c,x,y,n):
    s=a*(x+.5)+b*(y+.5)+c
    u=a*(n-1);v=b*(n-1)
    return [s+min(0,u)+min(0,v),s+max(0,u)+max(0,v)]
for x in (0,4,8):
    f=[8-(x+i+.5)-(j+.5) for i in range(4) for j in range(4)]
    assert bounds(-1,-1,8,x,0,4)==[min(f),max(f)]
    print(x,min(f),max(f))

# %% 12 六平面裁剪与逐像素光栅器
from math import floor,ceil
def clip(poly):
    for i,s,b in [(2,1,0),(2,-1,1),(0,1,1),(0,-1,1),(1,1,1),(1,-1,1)]:
        out=[]
        for k,q in enumerate(poly):
            p=poly[k-1]
            a=s*p[i]+b*p[3];d=s*q[i]+b*q[3]
            if (a<0<d) or (d<0<a):
                t=a/(a-d)
                out.append(tuple(x+(y-x)*t for x,y in zip(p,q)))
            if d>=0:out.append(q)
        poly=out
    return poly

def edge(a,b,p):
    return (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])
def inside(e,a,b):
    dx=b[0]-a[0];dy=b[1]-a[1]
    return e>0 or (e==0 and (dy<0 or (dy==0 and dx>0)))

def render(mesh,indices,N=96,correct=True):
    fb=[(16,25,44)]*(N*N);zb=[1.]*(N*N);hits=[0]*(N*N)
    def screen(p):
        x,y,z,w,u,v=p
        if w<=0:raise ValueError('投影奇点')
        return (round((1+x/w)*N*128),round((1+y/w)*N*128),z/w,1/w,u,v)
    for ids in indices:
        poly=list(map(screen,clip([mesh[i] for i in ids])))
        for j in range(1,len(poly)-1):
            a,b,c=poly[0],poly[j],poly[j+1]
            area=edge(a,b,c)
            if area==0:continue
            if area<0:b,c=c,b;area=-area
            V=[a,b,c];E=[(b,c),(c,a),(a,b)]
            def span(k):
                q=[p[k]/256 for p in V]
                return range(max(0,floor(min(q))),min(N,ceil(max(q))))
            for y in span(1):
                for x in span(0):
                    P=(256*x+128,256*y+128)
                    e=[edge(i,k,P) for i,k in E]
                    if not all(inside(t,*pair) for t,pair in zip(e,E)):continue
                    h=y*N+x;hits[h]+=1
                    l=[t/area for t in e]
                    z=sum(t*p[2] for t,p in zip(l,V))
                    if z>=zb[h]:continue
                    zb[h]=z
                    r=[t*p[3] if correct else t for t,p in zip(l,V)]
                    u,v=[sum(t*p[k] for t,p in zip(r,V))/sum(r) for k in (4,5)]
                    fb[h]=(246,173,63) if (floor(8*u)+floor(8*v))%2 else (31,174,164)
    return fb,zb,hits
mesh=[(-1,-1,-.3125,.75,0,0),(1,-1,1.5625,2.25,1,0),
      (1,1,1.5625,2.25,1,1),(-1,1,-.3125,.75,0,1)]
triangles=[(0,1,2),(0,2,3)]
p,z,hits=render(mesh,triangles)
q=render(mesh,triangles,correct=False)[0]
print('covered',sum(hits),'max owners',max(hits),'changed',sum(a!=b for a,b in zip(p,q)))
assert max(hits)==1 and p!=q and p==render(mesh,triangles[::-1])[0]
assert all(0<=d<=1 for d in z)
quad=[(x,y,.5,1,u,v) for x,y,_,_,u,v in mesh]
assert render(quad,triangles)[2]==[1]*(96*96)
# 从投影平面的解析方程检查整个网格，不依赖三角形边函数
oracle=[int(16<=x+.5<208/3 and .5*(x+.5)-8<=y+.5<104-.5*(x+.5))
        for y in range(96) for x in range(96)]
assert hits==oracle
err=max(abs(d-(5/12+.625*((i%96+.5)/48-1)))
        for i,d in enumerate(z) if oracle[i])
print('analytic mask PASS, max depth error',err)
assert err<2e-5
import sys
if '--ppm' in sys.argv:
    for name,pixels in [('correct.ppm',p),('affine.ppm',q)]:
        with open(name,'xb') as f:
            f.write(b'P6\n96 96\n255\n'+bytes(c for pixel in pixels for c in pixel))
