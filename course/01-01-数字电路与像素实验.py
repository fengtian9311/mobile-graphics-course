"""卷 01 章 01：Python 3.10+，仅使用标准库。"""
# %% 1 用开关网络验证反相器和与非门
from itertools import product

def node(up, down):
    # 两条通路都存在或都不存在时不能当成稳定的布尔输出
    if up == down:
        return 'conflict' if up else 'floating'
    return int(up)

def inv(a):
    return node(not a, bool(a))

def nand(a, b):
    return node((not a) or (not b), a and b)

for a, b in product(range(2), repeat=2):
    assert inv(a) == 1-a
    assert nand(a,b) == 1-a*b
    print(a,b,'NAND',nand(a,b))
assert node(True,True) == 'conflict'
assert node(False,False) == 'floating'

# %% 2 逐位传播、进位与补码溢出
def ripple(a,b,n=8,carry=0):
    assert n>0 and 0<=a<2**n and 0<=b<2**n
    rows=[]
    total=0
    for i in range(n):
        x,y=(a>>i)&1,(b>>i)&1
        p,g=x^y,x&y
        s=p^carry
        nxt=g | (p&carry)
        rows.append((i,x,y,p,g,carry,s,nxt))
        total |= s<<i
        carry=nxt
    overflow=rows[-1][5]^carry
    return total,carry,overflow,rows

def signed(x,n):
    return x-(1<<n) if x&(1<<(n-1)) else x

print('i a b P G Cin S Cout')
for row in ripple(240,32)[3]:
    print(*row)
for a in range(256):
    for b in range(256):
        y,c,v,_=ripple(a,b)
        assert y+256*c==a+b
        assert bool(v)==(not -128<=signed(a,8)+signed(b,8)<=127)
print('8-bit exhaustive: 65536 pairs OK')

# %% 3 对照 Ibex 的扩展加减通路
def ibex(a,b,n,sub,low=1):
    mask=(1<<n)-1
    u=(a<<1) | low
    w=b<<1
    if sub:
        w ^= (1<<(n+1))-1
    full=u+w
    return (full>>1)&mask, full>>(n+1)

for a in range(256):
    for b in range(256):
        assert ibex(a,b,8,False)==((a+b)&255,int(a+b>255))
        assert ibex(a,b,8,True)==((a-b)&255,int(a>=b))
# 故意破坏 A 的附加位，演示减法少 1
assert ibex(7,3,4,True,0)[0] == 3
print('8-bit ADD/SUB: 131072 checks OK')
print('32-bit: 0 - 1',ibex(0,1,32,True))
assert ibex(0,1,32,True) == (4294967295,0)

# %% 4 线性 RGBA8 的像素、通道和行尾保护
def brighten(src,width,height,pitch,step,wrap=False):
    if not (width>0 and height>0 and pitch>=4*width
            and len(src)>=pitch*height and 0<=step<=255):
        raise ValueError('bad layout or offset')
    dst=bytearray(src)
    for y in range(height):
        for x in range(width):
            p=y*pitch+x*4
            for k in range(3):
                wide=src[p+k]+step
                dst[p+k]=wide%256 if wrap else min(255,wide)
    return dst

line=bytes([240,40,10,255, 0,0,0,255, 224,1,2,255]+[205]*4)
src=line*2
sat=brighten(src,3,2,16,32)
mod=brighten(src,3,2,16,32,True)
assert sat[:4]==bytes([255,72,42,255])
assert mod[:4]==bytes([16,72,42,255])
assert all(sat[i:i+4]==bytes([205]*4) for i in (12,28))
assert all(sat[i]==255 for i in (3,7,11,19,23,27))
print('sat',list(sat[:4]),'wrap',list(mod[:4]))
try:
    brighten(src,3,2,10,32)
except ValueError:
    print('bad stride rejected')
else:
    raise AssertionError('stride check missing')

# %% 5 建立时间、保持时间和动态功耗
def budget(period,tcq_max,delay_max,setup,reserve,tcq_min,delay_min,hold):
    # 全部为皮秒。简化模型，时钟偏斜取零，reserve 只用于建立检查
    return period-tcq_max-delay_max-setup-reserve, tcq_min+delay_min-hold

assert budget(1000,80,790,70,40,35,25,55)==(20,5)
assert budget(2000,80,790,70,40,35,10,55)==(1020,-10)
for v,f in [(0.8,2),(0.9,2.5)]:
    # 有效开关电容 40 pF，频率 GHz，输出 mW
    print(v,f,'dynamic power mW',round(40*v*v*f,3))
