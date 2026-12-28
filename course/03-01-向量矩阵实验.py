"""03-01 向量、矩阵与几何。Python 3.10+，标准库。"""
# %% 1 点、方向与齐次平移
def translate(x,y,w,dx,dy):
    return [x+w*dx,y+w*dy,w]
p=translate(1,2,1,4,-3)
q=translate(3,5,1,4,-3)
v=translate(2,3,0,4,-3)
print(p,q,v)
assert [b-a for a,b in zip(p,q)]==v
assert translate(2,4,2,4,-3)==[10,-2,2]

# %% 2 有向投影与最近点
def closest(x,y):
    # 线段起点 (0,0)，终点 (4,2)
    u=(4*x+2*y)/20
    t=min(1,max(0,u))
    return [u,t,4*t,2*t,(x-4*t)**2+(y-2*t)**2]
for point in [(1,3),(-1,-1),(6,3)]:
    print(point,closest(*point))
assert closest(1,3)==[0.5,0.5,2,1,5]

# %% 3 二维有向面积与重心坐标
def bary(x,y):
    # 三角形 (0,0),(4,0),(1,3)，有向面积的两倍为 12
    b=(3*x-y)/12
    c=y/3
    a=1-b-c
    return [a,b,c,min(a,b,c)>=-1e-10]
for x,y in [(0,0),(2,0),(1,1),(4,3)]:
    a,b,c,inside=bary(x,y)
    assert abs(4*b+c-x)<1e-10 and abs(3*c-y)<1e-10
    print(x,y,round(a,5),round(b,5),round(c,5),inside)
assert not bary(4,3)[3]

# %% 4 组合次序与旋转中心
from math import cos,sin,radians
def chain(deg,dx,dy):
    c,s=cos(radians(deg)),sin(radians(deg))
    return [c+dx,s+dy,c*(1+dx)-s*dy,s*(1+dx)+c*dy]
print([round(k,6) for k in chain(90,3,1)])
assert all(abs(a-b)<1e-9 for a,b in zip(chain(90,3,1),[3,2,-1,4]))
def pivot(p,c):
    x,y=p[0]-c[0],p[1]-c[1]
    return [c[0]-y,c[1]+x]
assert pivot([2,1],[2,1])==[2,1]

# %% 5 同一张斜面，直接变换与逆转置
from math import hypot
def normals(a,b,c):
    # A = [[a,c],[0,b]], t=(1,1), n=(-1,1)
    det=a*b
    if abs(det)<=1e-6:return None
    def unit(x,y):
        length=hypot(x,y)
        return x/length,y/length
    x,y=unit(a+c,b)
    u,v=unit(-1/a,(a+c)/det)
    j,k=unit(c-a,b)
    return [u,v,x*u+y*v,j,k,x*j+y*k]
for p in [(2,1,0),(1,1,0),(2,1,1),(-2,1,0),(0,1,0)]:
    out=normals(*p)
    print(p,None if out is None else [round(z,5) for z in out])
    if out:assert abs(out[2])<1e-10
assert abs(normals(2,1,0)[5]+.6)<1e-10

# %% 6 叉积与镜像
def cross(a,b):
    x,y,z=a
    u,v,w=b
    return [y*w-z*v,z*u-x*w,x*v-y*u]
for sx in (2,-2,0):
    n=cross((sx,0,0),(0,1,0))
    print(sx,n)
    assert n==[0,0,sx]
assert cross([0,2,0],[0,0,3])==[6,0,0]

# %% 7 用相机基投影世界点
from math import sqrt
def camera(p):
    eye=(4,2,4)
    right=(.8,0,-.6)
    up=(0,1,0)
    back=(.6,0,.8)
    q=[x-c for x,c in zip(p,eye)]
    return [sum(a*b for a,b in zip(row,q)) for row in (right,up,back)]
for p in [(4,2,4),(1,2,0),(1,3,0)]:
    print(p,[round(x,7) for x in camera(p)])
assert camera((4,2,4))==[0,0,0]
assert sum(abs(x-y) for x,y in zip(camera((1,2,0)),(0,0,-5)))<1e-9

# %% 8 触点逆变换与半开边界
def hit(x,y):
    # 已采用屏幕坐标；变换后中心为 (150,80)
    u=40+(y-80)/2
    v=20-(x-150)
    return [u,v,0<=u<80 and 0<=v<40]
for q in [(160,110),(170,0),(130,80),(150,160)]:
    print(q,hit(*q))
assert hit(160,110)==[55,10,True]
assert not hit(130,80)[2]

# %% 9 非正交基的坐标不能直接点乘
def solve(x,y):
    # 两列分别是 (2,0)、(1,1)
    return [(x-y)/2,y]
for p in [(3,1),(1,1),(-1,2)]:
    u,v=solve(*p)
    assert [2*u+v,v]==list(p)
    print(p,[u,v],'dot only',[2*p[0],sum(p)])
assert solve(3,1)==[1,1]

# %% 10 三个顶点与仿射组合
def affine(x,y):
    return 2*x+y+3,y+1
def blend(points,weights):
    return [sum(p[j]*w for p,w in zip(points,weights)) for j in (0,1)]
points=[(0,0),(4,0),(1,3)]
weights=[.25,.5,.25]
lhs=affine(*blend(points,weights))
rhs=blend([affine(*p) for p in points],weights)
print(lhs,rhs)
assert list(lhs)==rhs and sum(weights)==1
