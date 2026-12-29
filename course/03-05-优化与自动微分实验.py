"""03-05 Python 3.10+。前 12 节仅使用标准库。第 13 节可选 PyTorch。"""
# %% 1 标量梯度下降
def descent(rate,k):
    x=4.
    for _ in range(k): x-=rate*(x-1)
    return [x,.5*(x-1)**2]
for a in (.25,1,1.5,2,2.1):
    print(a,[round(descent(a,k)[0],5) for k in range(6)])
assert descent(2,2)==[4,4.5] and descent(1,1)==[1,0]

# %% 2 针孔相机与步长扫描
def diff(z,e):
    h=10.**e
    assert z>h
    a=-320/z**2
    b=(320/(z+h)-320/(z-h))/(2*h)
    return [a,b,abs(b-a)]
for e in (-1,-3,-5,-7,-9,-11,-13,-15,-17):
    print(e,diff(2,e))
assert diff(2,-5)[2]<1e-7 and diff(2,-17)[1]==0

# %% 3 手写反向传播与共享节点
def back(x,z):
    # u=x/z, v=2x/z, 两个观测分别是 .1 和 .3
    q=1/z
    u=x*q;v=2*x*q
    du=u-.1;dv=v-.3
    dx=q*du+2*q*dv
    dq=x*du+2*x*dv
    return [.5*(du**2+dv**2),dx,-dq*q*q]
for x,z in [(.4,2),(.2,1),(-.2,3)]:
    f,gx,gz=back(x,z);h=1e-5
    print(x,z,f,gx,gz)
    for a,b in [(1,0),(0,1),(.3,-.7)]:
        fd=(back(x+h*a,z+h*b)[0]-back(x-h*a,z-h*b)[0])/(2*h)
        assert abs(fd-gx*a-gz*b)<1e-8
    assert abs(x*gx+z*gz)<1e-12

# %% 4 线性层的独立梯度
X=[[1,2],[3,-1]];W=[[2,0],[-1,1],[.5,2]];b=[1,0,-1]
G=[[1,2,-1],[0,1,3]]
Y=[[sum(a*c for a,c in zip(x,w))+v for w,v in zip(W,b)] for x in X]
dX=[[sum(g[j]*W[j][k] for j in range(3)) for k in range(2)] for g in G]
dW=[[sum(G[i][j]*X[i][k] for i in range(2)) for k in range(2)] for j in range(3)]
db=[sum(col) for col in zip(*G)]
print(Y,dX,dW,db)
assert db==[1,3,2] and dW[2]==[8,-5] and dX[0]==[-.5,0]

# %% 5 两个视角的绝对尺度
def scale(s,base):
    X,Z=.4*s,2*s
    u=800*X/Z;v=800*(X-base)/Z
    return [u,v,u-v,abs(base-.2)]
for s in (.5,1,2,4):
    print(s,scale(s,.2*s),scale(s,.2))
    assert abs(scale(s,.2*s)[1]-80)<1e-10
    assert abs(scale(s,.2)[2]-80/s)<1e-10

# %% 6 单步高斯牛顿与阻尼
def step(z,d):
    r=320/z-160
    j=-320/z**2
    delta=-j*r/(j*j+d)
    return [r,j,delta,z+delta]
for z in (.5,1,2,3,4,5):
    print(z,step(z,0),step(z,400))
assert step(4,0)[3]==0 and step(4,400)[3]==2

# %% 7 接受、拒绝、重试与收敛
def solve(z):
    damping=1.
    rejected=0
    for i in range(60):
        r=320/z-160;j=-320/z**2
        if abs(r)<1e-8:return z,rejected
        p=-j*r/(j*j+damping)
        pred=.5*(r*r-(r+j*p)**2)
        new=z+p
        if new<=.01 or pred<=0:
            ratio=-1
        else:
            ratio=.5*(r*r-(320/new-160)**2)/pred
        ok=ratio>.1
        print(i,round(z,6),round(new,6),round(ratio,5),ok)
        if ok:
            z=new
            if ratio>.75:damping*=.5
        else:
            rejected+=1;damping*=4
    raise RuntimeError("未收敛")
z,bad=solve(5.)
assert abs(z-2)<1e-8 and bad>0

# %% 8 Huber 权重与误匹配
def robust(outlier,t):
    x=[79.,80.,81.,float(outlier)]
    m=sum(x)/4
    u=m
    for _ in range(60):
        w=[min(1.,t/abs(a-u)) if a!=u else 1. for a in x]
        u=sum(a*b for a,b in zip(x,w))/sum(w)
    return [m,u]
for v in (80,90,120,240):print(v,robust(v,3))
assert abs(robust(240,3)[1]-81)<1e-8

# %% 9 两列近相关时的消去误差
from math import hypot
for e in (1e-2,1e-6,1e-9):
    # A=[[1,1],[0,e]], b=[3,2e]，上三角可直接回代
    det=(1+e*e)-1
    x2=2*e/e;x1=3-x2
    # 施加固定数据扰动 1e-6
    y2=(2*e+1e-6)/e
    print(e,det,(x1,x2),y2,hypot(3-y2-x1,y2-x2))
    assert abs(y2-2-1e-6/e)<1e-10
assert det==0

# %% 10 旋转后的两轴与最小二乘
from math import hypot
# Givens 旋转把第一列 (3,4) 变成 (5,0)
a=[[3.,1.],[4.,3.],[0.,4.]]
b=[5.,10.,8.]
for i,j,k in [(0,1,0),(1,2,1)]:
    h=hypot(a[i][k],a[j][k])
    c,s=a[i][k]/h,a[j][k]/h
    def rotate(x,y):return c*x+s*y,-s*x+c*y
    for col in range(2):a[i][col],a[j][col]=rotate(a[i][col],a[j][col])
    b[i],b[j]=rotate(b[i],b[j])
v=b[1]/a[1][1];u=(b[0]-a[0][1]*v)/a[0][0]
print(a,b,u,v)
assert abs(u-1)+abs(v-2)+abs(b[2])<1e-12

# %% 11 二维高斯的屏幕投影
from math import sqrt
def ellipse(z,x):
    # X、Y、Z 独立，标准差分别为 2、1、5 厘米，Y=0
    a=(800*.02/z)**2+(800*x*.05/z**2)**2
    b=(800*.01/z)**2
    return [sqrt(a),sqrt(b)]
for z in (1,2,4):
    print(z,ellipse(z,0),ellipse(z,.4))
assert ellipse(2,0)==[8,4] and ellipse(2,.4)[0]>8

# %% 12 用已知基线恢复平移与深度
def recover(u,v,b):
    if b<=0 or u<=v:raise ValueError("基线或视差无效")
    z=800*b/(u-v)
    return [z*u/800,z]
for v in (79,80,81,158,159):
    x,z=recover(160,v,.2)
    print(v,x,z,800*(x-.4)/z)
    assert abs(800*(x-.2)/z-v)<1e-10
assert recover(160,80,.2)==[.4,2]

# %% 13 PyTorch 自动微分独立交叉验证
try:
    import torch
except ModuleNotFoundError:
    print("跳过可选 PyTorch 实验")
else:
    D=torch.float64
    X=torch.tensor([[1,2],[3,-1]],dtype=D,requires_grad=True)
    L=torch.nn.Linear(2,3,dtype=D)
    with torch.no_grad():
        L.weight.copy_(torch.tensor([[2,0],[-1,1],[.5,2]],dtype=D))
        L.bias.copy_(torch.tensor([1,0,-1],dtype=D))
    G=torch.tensor([[1,2,-1],[0,1,3]],dtype=D)
    L(X).backward(G)
    print(torch.__version__,X.device,X.grad,L.weight.grad,L.bias.grad)
    assert X.grad.tolist()==[[-.5,0],[.5,7]]
    assert L.weight.grad.tolist()==[[1,2],[5,3],[8,-5]]
    assert L.bias.grad.tolist()==[1,3,2]
    def loss(p):
        x,z=p.unbind()
        return .5*((x/z-.1)**2+(2*x/z-.3)**2)
    p=torch.tensor([.4,2.],dtype=D,requires_grad=True)
    assert torch.autograd.gradcheck(loss,(p,))
    g,=torch.autograd.grad(loss(p),p)
    print("gradcheck PASS",g.tolist())
    assert torch.allclose(g,torch.tensor([.15,-.03],dtype=D))
