"""04-05 前向、延迟与后处理，Python 3.10+ 标准库。"""
# %% 1 容量与假定一次写回和读回
def budget(w,h,b,s,fps):
    size=w*h*b*s
    return [size,size/2**20,2*size*fps/1e9,w*h*4*s/2**20]
for b in (16,12,8):
    print(b,budget(1920,1080,b,1,60))
assert budget(1920,1080,16,1,60)[1]==31.640625

# %% 2 遮挡时的光照次数
def workcount(p,o,n,k):
    # p 个可见位置，平均 o 次深度通过，n 盏灯，列表平均 k 盏
    return [p*o*n,p*n,p*o*k,p*k]
print(workcount(1000,3,64,6))
assert workcount(1000,1,64,6)[0]==64000

# %% 3 分块光源列表
def assigned(x,y,r,n):
    ids=[]
    for j in range(n):
        for i in range(n):
            u=max(i-x,0,x-i-1);v=max(j-y,0,y-j-1)
            if u*u+v*v<=r*r:ids.append(j*n+i)
    return ids
print(assigned(1.5,1.5,.6,4))
assert assigned(1.5,1.5,.6,4)==[1,4,5,6,9]
assert assigned(2,2,0,4)==[5,6,9,10]

# %% 4 从设备深度还原视空间
def rebuild(x,y,d):
    z=5/(5-4*d)
    return [((x+.5)/48-1)*z,((y+.5)/48-1)*z,z]
for x,y in [(0,0),(47,48),(95,95)]:
    for d in (0,.25,.5,.75,1):
        X,Y,Z=rebuild(x,y,d)
        assert abs(48*(1+X/Z)-x-.5)<1e-10
        assert abs(1.25*(1-1/Z)-d)<1e-10
print(rebuild(47,48,.5))

# %% 5 八面体法线编码与量化
from math import sqrt,acos,degrees
def sign(t):return 1 if t>=0 else -1
def unit(p):
    s=sqrt(sum(t*t for t in p))
    return tuple(t/s for t in p)
def roundtrip(p,bits):
    x,y,z=unit(p);d=abs(x)+abs(y)+abs(z)
    u,v=x/d,y/d
    if z<0:u,v=(1-abs(v))*sign(u),(1-abs(u))*sign(v)
    m=(1<<bits)-1
    u,v=[2*int((a+1)*.5*m+.5)/m-1 for a in (u,v)]
    w=1-abs(u)-abs(v)
    if w<0:u,v=(1-abs(v))*sign(u),(1-abs(u))*sign(v)
    a=unit((u,v,w))
    return degrees(acos(max(-1,min(1,x*a[0]+y*a[1]+z*a[2]))))
for b in (8,10,16):
    err=max(roundtrip((x,y,z),b) for x in range(-6,7)
            for y in range(-6,7) for z in range(-6,7) if x or y or z)
    print(b,'max deg on grid',err)
    assert err<1

# %% 6 资源末次读取与复用
def peak(intervals):
    return [sum(size for a,b,size in intervals if a<=t<=b)
            for t in range(5)]
# 按逻辑生命周期，MiB 为人为设定
a=[(0,1,16),(0,2,4),(1,4,8),(2,3,2),(3,4,2)]
print(peak(a))
assert peak(a)==[20,28,14,12,10]
assert max(peak(a))==28 and sum(x[-1] for x in a)==32

# %% 7 共享边与半透明
def seam(n,rule,a):
    owners=[]
    for j in range(n):
        for i in range(n):
            e=n-i-j-1
            left=e>0 or (e==0 and rule==1)
            right=e<0 or (e==0 and rule!=2)
            owners.append(int(left)+int(right))
    return [owners.count(0),owners.count(1),owners.count(2),1-(1-a)**owners[n-1]]
for r in range(3):print(r,seam(8,r,.5))
assert seam(8,0,.5)==[0,64,0,.5]
assert seam(8,1,.5)[3]==.75

# %% 8 两层预乘透明合成
def over(front,back):
    return tuple(a+b*(1-front[-1]) for a,b in zip(front,back))
red=(.5,0,0,.5);blue=(0,0,.5,.5)
print(over(red,blue),over(blue,red))
assert over(red,blue)==(.5,0,.25,.75)
assert over(red,blue)!=over(blue,red)

# %% 9 曝光、色调映射和显示编码
def display(x,ev):
    y=x*2**ev;t=y/(1+y)
    e=12.92*t if t<=.0031308 else 1.055*t**(1/2.4)-.055
    return [y,t,e,int(255*e+.5)]
for x in (0,.18,1,4,16):print(x,display(x,0))
assert display(1,0)[3]==188
assert display(2,-1)==display(1,0)

# %% 10 先混合还是先压缩
def compare(a,b,t):
    def tm(x):return x/(1+x)
    return [tm((1-t)*a+t*b),(1-t)*tm(a)+t*tm(b)]
print(compare(0,4,.5))
assert compare(0,4,.5)==[2/3,.4]

# %% 11 高亮提取和可分离模糊
def blur(signal):
    return [sum(w*signal[min(len(signal)-1,max(0,i+j))]
        for w,j in zip((1,4,6,4,1),range(-2,3)))/16 for i in range(len(signal))]
x=[0,0,0,5,0,0,0]
b=blur([max(t-1,0) for t in x])
print(b,blur(b))
assert sum(b)==4 and blur([2]*7)==[2]*7

# %% 12 双三角形离线对照渲染器
import sys
from math import pi,sqrt
N=96
# 屏幕 x、y，设备深度。两面在交叠区交换前后关系。
faces=[[(6,12,.13),(91,27,.87),(36,91,.38)],
       [(20,7,.82),(89,74,.12),(4,66,.75)]]
def E(a,b,p):return (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])
def fragments(k):
    a,b,c=faces[k];s=E(a,b,c);assert s>0
    edges=((b,c),(c,a),(a,b))
    for y in range(N):
        for x in range(N):
            p=(x+.5,y+.5)
            e=[E(i,j,p) for i,j in edges]
            if any(v<0 or (v==0 and not (j[1]<i[1] or
                (j[1]==i[1] and j[0]>i[0]))) for v,(i,j) in zip(e,edges)):continue
            yield y*N+x,sum(v*q[2] for v,q in zip(e,(a,b,c)))/s
def unit(p):
    n=sqrt(sum(x*x for x in p))
    return tuple(x/n for x in p)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
L=unit((-.6,.45,1));H=unit((L[0],L[1],L[2]+1))
def surface(i,k):
    x=(i%N-48)/48;y=(48-i//N)/48
    n=unit((x*.85,y*.85,1))
    if k==0:return (n,(.72,.25,.075),.32,1.)
    return (n,(.04,.34,.65),.65,0.)
def shade(g):
    n,base,r,m=g;v=n[2];l=dot(n,L);h=max(0,dot(n,H));c=H[2]
    if min(l,v)<=0:return (0.,)*3
    a2=r**4
    D=a2/(pi*(1-h*h+a2*h*h)**2)
    vis=.5/(l*sqrt(v*v*(1-a2)+a2)+v*sqrt(l*l*(1-a2)+a2))
    def channel(b):
        f0=.04*(1-m)+b*m
        F=f0+(1-f0)*(1-c)**5
        return 4*l*((1-m)*(1-F)*b/pi+D*vis*F)
    return tuple(map(channel,base))
def render(order,deferred,depth_test):
    z=[1.]*(N*N);rgb=[(.016,.024,.04)]*(N*N)
    g=[None]*(N*N);calls=0
    for k in order:
        for i,d in fragments(k):
            if depth_test and d>=z[i]:continue
            if depth_test:z[i]=d
            data=surface(i,k)
            if deferred:g[i]=data
            else:rgb[i]=shade(data);calls+=1
    if deferred:
        for i,data in enumerate(g):
            if data is not None:rgb[i]=shade(data);calls+=1
    return rgb,z,calls
A=render([0,1],False,True);B=render([1,0],False,True)
C=render([0,1],True,True);D=render([1,0],True,True)
F=render([0,1],False,False);G=render([1,0],False,False)
print('calls',*[p[2] for p in (A,B,C,D,F,G)])
print('different with depth off',sum(a!=b for a,b in zip(F[0],G[0])))
assert A[:2]==B[:2]==C[:2]==D[:2] and F[0]!=G[0]
assert C[2]==sum(v<1 for v in A[1]) and C[2]<min(A[2],B[2])
def pass1(img,vertical):
    def neighbor(i,j):
        if vertical:return min(95,max(0,i//96+j))*96+i%96
        return (i//96)*96+min(95,max(0,i%96+j))
    return [tuple(sum(w*img[neighbor(i,j)][c] for w,j in
        zip((1,4,6,4,1),range(-2,3)))/16 for c in range(3)) for i in range(N*N)]
bright=[tuple(max(x-1,0) for x in rgb) for rgb in C[0]]
glow=pass1(pass1(bright,False),True)
final=[tuple(x+.35*y for x,y in zip(a,b)) for a,b in zip(C[0],glow)]
def encode(x):
    t=x/(1+x)
    return int(.5+255*(12.92*t if t<=.0031308 else 1.055*t**(1/2.4)-.055))
images20={key:[tuple(map(encode,rgb)) for rgb in pixels] for key,pixels in
    [('forward',A[0]),('deferred',C[0]),('ab',F[0]),('ba',G[0]),
     ('bright',bright),('bloom',glow),('final',final)]}
images20['depth']=[(round(255*(1-x)),)*3 for x in C[1]]
assert images20['forward']!=images20['final']
if '--export' in sys.argv:
    for key,img in images20.items():
        with open(key+'.ppm','xb') as f:
            f.write(b'P6\n96 96\n255\n'+bytes(c for p in img for c in p))
