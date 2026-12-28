"""03.02 透视相机、投影与旋转。Python 3.10+，标准库。"""
# %% 1 从眼点和相机朝向恢复外参
# 相机到世界的旋转，局部 -Z 对应世界 -X
R=((0,0,1),(0,1,0),(-1,0,0))
C=(3,2,1)
def view(p):
    return tuple(sum(R[i][j]*(p[i]-C[i]) for i in range(3)) for j in range(3))
print('C',view(C),'target',view((-1,2,1)),'origin',view((0,0,0)))
assert view(C)==(0,0,0) and view((-1,2,1))==(0,0,-4)
assert view((0,0,0))!=(tuple(-x for x in C))

# %% 2 针孔投影与距离
def project(x,y,d,f):
    assert d>0 and f>0
    return [320+f*x/d,240-f*y/d]
for d in (2,4,8):
    print(d,project(1,.5,d,800))
assert project(1,.5,4,800)==[520,140]
assert project(2,1,8,800)==project(1,.5,4,800)

# %% 3 从计算机视觉坐标到图形坐标
def convert(cv):
    x,y,z=cv
    return x,-y,-z
def image(g):
    x,y,z=g
    assert z<0
    return 300+600*x/(-z),210-500*y/(-z)
q=(.4,.2,2)
print(convert(q),image(convert(q)))
assert image(convert(q))==(420,260)
assert convert(convert(q))==q

# %% 4 适配预览窗口并检验反变换
def fit(w,h):
    s=min(w/640,h/480)
    return [s,(w-640*s)/2,(h-480*s)/2]
for w,h in [(1080,2400),(1920,1080),(640,480)]:
    s,a,b=fit(w,h)
    u,v=520*s+a,140*s+b
    print(w,h,s,a,b,u,v)
    assert abs((u-a)/s-520)<1e-9 and abs((v-b)/s-140)<1e-9

# %% 5 从像素内参构造离轴裁剪坐标
def clip_pos(x,y,d,n,F):
    assert 0<n<F
    W,H=640,480
    fx,fy,cx,cy=600,500,300,210
    return (2*fx*x/W+(2*cx/W-1)*d,
            -2*fy*y/H+(2*cy/H-1)*d,
            F*(d-n)/(F-n),d)
x,y,z,w=clip_pos(.4,-.2,2,1,9)
print('clip',x,y,z,w,'ndc',x/w,y/w,z/w)
assert abs(320*(x/w+1)-420)<1e-8
assert abs(240*(y/w+1)-260)<1e-8
assert 0<=z<=w

# %% 6 裁剪与插值
def clip(a,b,n):
    # 端点的 (x,d) 分别是 (-0.2,a)、(0.6,b)
    assert 0<a<n<b
    t=(n-a)/(b-a)
    x=-.2+.8*t
    return [t,x,x/n]
t,x,q=clip(.5,2,1)
bad=(1-t)*(-.2/.5)+t*(.6/2)
print(t,x,q,bad)
assert abs(q-1/15)<1e-9 and abs(q-bad)>.2

# %% 7 深度映射与恢复
def depth(d,n,F):
    assert 0<n<=d<=F and F>n
    return [F*(d-n)/(d*(F-n)),n*(F-d)/(d*(F-n))]
for d in [1,2,5,9]:
    z,r=depth(d,1,9)
    back=9/(9-z*8)
    print(d,z,r,back)
    assert abs(z+r-1)<1e-9 and abs(back-d)<1e-9

# %% 8 四元数最短弧的单轴参照
import math
def spin(angle,t):
    # 约定恰为 180° 时选正方向
    a=(angle if angle<=180 else angle-360)*t
    x=math.radians(a)
    return [a,math.cos(x),math.sin(x)]
print('350° halfway',spin(350,.5))
assert spin(350,.5)[0]==-5
assert spin(180,.5)[0]==90

# %% 9 任意两单位四元数之间的球面插值
import math
def unit(q):
    size=math.sqrt(sum(x*x for x in q))
    assert size>0
    return tuple(x/size for x in q)
def slerp(a,b,t):
    a,b=unit(a),unit(b)
    dot=sum(x*y for x,y in zip(a,b))
    if dot<0:b=tuple(-y for y in b);dot=-dot
    dot=max(-1.,min(1.,dot))
    if dot>.9995:
        return unit([(1-t)*x+t*y for x,y in zip(a,b)])
    theta=math.acos(dot)
    p=math.sin((1-t)*theta)/math.sin(theta)
    q=math.sin(t*theta)/math.sin(theta)
    return unit([p*x+q*y for x,y in zip(a,b)])
# 使用 (w,x,y,z)
a=(1,0,0,0);b=(.5,.5,.5,.5)
for t in [0,.25,.5,.75,1]:
    r=slerp(a,b,t)
    print(t,tuple(round(x,6) for x in r))
    assert r==slerp(a,tuple(-y for y in b),t)
assert slerp(a,(-1,0,0,0),.4)==a

# %% 10 从屏幕坐标重建视空间射线
def ray(u,v):
    return ((u-320)/800,(240-v)/800,-1.)
def hit(u,v,d):
    return tuple(x*d for x in ray(u,v))
for u,v in [(320,240),(520,140),(120,340)]:
    p=hit(u,v,4)
    print((u,v),p)
    x,y,z=p
    assert (320-800*x/z,240+800*y/z)==(u,v)
assert hit(520,140,4)==(1,.5,-4)
