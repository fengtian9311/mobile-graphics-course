"""04-01 网格与顶点处理。Python 3.10+，标准库。"""
# %% 1 按角点组合去重
def weld(seam,hard):
    table={};idx=[]
    for face,corners in enumerate(((0,1,2),(0,2,3))):
        for p in corners:
            uv=p+4*face*seam
            n=face*hard
            key=(p,uv,n)
            idx.append(table.setdefault(key,len(table)))
    return [len(table),*idx]
for s in (0,1):
    for h in (0,1):print(s,h,weld(s,h))
assert weld(0,0)==[4,0,1,2,0,2,3]
assert weld(1,0)[0]==weld(0,1)[0]==6

# %% 2 存储盈亏
def storage(k,stride,width):
    a=6*stride;b=k*stride+6*width
    return [a,b,a-b]
for k in (4,5,6):
    print(k,storage(k,32,2))
assert storage(4,32,2)==[192,140,52] and storage(6,32,2)[2]<0

# %% 3 解码真实字节
import struct
fmt=struct.Struct('<3f3f2f')
data=b''.join(fmt.pack(x,y,0,0,0,1,u,v)
    for x,y,u,v in [(-1,-1,0,0),(1,-1,1,0),(1,1,1,1),(-1,1,0,1)])
assert fmt.size==32
for i in range(4):
    print(i,fmt.unpack_from(data,i*32),struct.unpack_from('<2f',data,i*32+24))
assert struct.unpack_from('<2f',data,88)==(1.,1.)

# %% 4 两级寻址
def fetch(first,base,stride,offset):
    indices=[3,1,2,0,2,3]
    raw=indices[first];vertex=raw+base
    return [16+2*first,raw,vertex,64+stride*vertex+offset]
print(fetch(2,1,32,24))
assert fetch(2,1,32,24)==[20,2,3,184]

# %% 5 量化与格式转换
from math import sqrt
def norm(v):
    n=sqrt(sum(x*x for x in v))
    if not n:raise ValueError('零向量')
    return [x/n for x in v]
n=norm([1,-1,.2])
q=[round(x*127) for x in n]
decoded=norm([max(-1,x/127) for x in q])
print(n,q,decoded)
assert max(abs(x-y) for x,y in zip(n,decoded))<.01
print('同一字节 0x80',128/255,max(-1,-128/127))

# %% 6 图元装配与朝向
P=[(0,0),(2,0),(2,2),(0,2)]
def area(i,j,k):
    (x,y),(a,b),(c,d)=[P[t] for t in (i,j,k)]
    return (a-x)*(d-y)-(b-y)*(c-x)
strip=[1,2,0,3]
for i in range(2):
    a,b,c=strip[i:i+3]
    if i%2:a,b=b,a
    print(a,b,c,area(a,b,c))
    assert area(a,b,c)==4
assert area(0,0,2)==0

# %% 7 简化的 LRU 复用模型
def reuse(size,order):
    stream=([0,1,2,0,2,3,4,5,6,4,6,7] if not order else
            [0,1,2,4,5,6,0,2,3,4,6,7])
    cache=[];flags=[]
    for i in stream:
        flags.append(int(i not in cache))
        if i in cache:cache.remove(i)
        cache.insert(0,i)
        del cache[size:]
    return [sum(flags),*flags]
for n in range(1,9):print(n,reuse(n,0)[0],reuse(n,1)[0])
assert reuse(3,0)[0]==8 and reuse(3,1)[0]==12

# %% 8 索引范围与图元重启
def classify(i,base,count,restart):
    if restart and i==65535:return 'restart'
    return 'ok' if 0<=i+base<count else 'invalid'
assert classify(65535,0,65536,False)=='ok'
assert classify(65535,0,65536,True)=='restart'
assert classify(0,-1,10,False)=='invalid'
print([classify(i,0,4,True) for i in [1,4,65535]])

# %% 9 模拟 Khronos 的双分量格式
from struct import pack,unpack_from
v=pack('<6f',.5,-.5,.5,1,0,0)
xy=unpack_from('<2f',v,0)
xyz=unpack_from('<3f',v,0)
print('RG',(*xy,0.,1.),'RGB',(*xyz,1.))
assert xyz[2]==.5 and (*xy,0.)!=xyz

# %% 10 齐次投影与深度
def vertex(x,z):
    # +Z 向前，near=1，far=5；焦距归一化为 1
    c=1.25*(z-1)
    return [x,c,z,x/z,c/z]
for z in (.5,1,2,5):print(vertex(.5,z))
assert vertex(1,1)[4]==0 and vertex(1,5)[4]==1

# %% 11 实例属性与法线
from math import sqrt
t=(2.,1.);wrong=(2.,-1.);correct=(.5,-1.)
def cosine(a,b):
    return sum(x*y for x,y in zip(a,b))/sqrt(sum(x*x for x in a)*sum(y*y for y in b))
print(cosine(t,wrong),cosine(t,correct))
assert cosine(t,correct)==0
for inst in range(2,5):
    print('instance',inst,'record offset',16*inst)

# %% 12 构造下一讲的完整输入
from struct import Struct
layout=Struct('<3f3f2f')
raw=b''.join(layout.pack(x,y,z,-.6,0,.8,u,v) for x,y,z,u,v in
    [(-1,-1,.75,0,0),(1,-1,2.25,1,0),(1,1,2.25,1,1),(-1,1,.75,0,1)])
def shader(i):
    x,y,z,nx,ny,nz,u,v=layout.unpack_from(raw,32*i)
    return (x,y,1.25*(z-1),z,u,v)
mesh=[shader(i) for i in range(4)]
triangles=[(0,1,2),(0,2,3)]
for tri in triangles:print([mesh[i] for i in tri])
assert mesh[0]==(-1.,-1.,-.3125,.75,0.,0.)
assert mesh[2]==(1.,1.,1.5625,2.25,1.,1.)
