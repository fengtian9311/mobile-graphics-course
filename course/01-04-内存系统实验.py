"""01-04. Python 3.10+，无需第三方包。模型参数不代表手机配置。"""
# %% 1 验证行跨度与保护字节
def offset(x,y,w,h,pitch,size):
    assert 0<=x<w and 0<=y<h
    assert pitch>=4*w and size>=(h-1)*pitch+4*w
    return y*pitch+4*x
buf=bytearray([0xcc]*128)
for y in range(2):
    for x in range(13):
        i=offset(x,y,13,2,64,len(buf))
        buf[i:i+4]=bytes([x,y,20,255])
assert buf[52:64]==buf[116:128]==bytes([204]*12)
assert buf[64:68]==bytes([0,1,20,255])
print("row 1:",buf[64:68].hex(),"wrong:",buf[52:56].hex())

# %% 2 找出一次访问触及的全部行与页
def units(start,n,unit):
    assert start>=0 and n>0 and unit>0
    return list(range(start//unit,(start+n-1)//unit+1))
for base in [0,4,4032,4036]:
    print(base,units(base,64,64),units(base,64,4096))
assert units(4036,64,64)==[63,64]
assert units(4036,64,4096)==[0,1]

# %% 3 组相联 LRU 与九行反例
def walk(pitch,rows,ways,sets=64):
    groups=[[] for _ in range(sets)]
    misses=[0,0]
    for t in range(2):
        for y in range(rows):
            line=y*pitch//64
            q=groups[line%sets]
            if line in q: q.remove(line)
            else:
                misses[t]+=1
                if len(q)==ways:q.pop(0)
            q.append(line)
    return misses
for pitch in (4032,4096,4160,4224):
    print(pitch,walk(pitch,9,8))
assert walk(4096,8,8)==[8,0]
assert walk(4096,9,8)==[9,9]
assert walk(4160,9,8)==[9,0]

# %% 4 拆解 48 位地址并模拟末级映射
def parts(va):
    assert 0<=va<1<<48
    return [(va>>s)&511 for s in (39,30,21,12)]+[va&4095]
va=(1<<39)+(2<<30)+(3<<21)+(4<<12)+0xabc
p=parts(va)
assert p==[1,2,3,4,2748]
# 只模拟一条有效的页映射，忽略描述符属性
pages={tuple(p[:4]):0x34000}
pa=pages[tuple(p[:4])]+p[-1]
assert pa==0x34abc and tuple(parts(va+4096)[:4]) not in pages
print(hex(va),p,hex(pa))

# %% 5 用相同的缓存组索引隔离 TLB 容量
def trans(rows,page,capacity):
    lru=[]; out=[]
    for _ in range(2):
        miss=0
        for i in range(rows):
            vpn=i*4096//page
            if vpn in lru:lru.remove(vpn)
            else:
                miss+=1
                if len(lru)==capacity:lru.pop(0)
            lru.append(vpn)
        out.append(miss)
    return out
for p in (4096,16384,65536):
    print(p,trans(33,p,32))
assert trans(33,4096,32)==[33,33]
assert trans(33,16384,32)==[9,0]

# %% 6 比较分块访问、按行与按列
def scan(tile):
    tags=[[] for _ in range(64)]
    misses=0; checked=0
    # 32 行，16 列有效像素，每行相距 4096 字节
    for start in range(0,32,tile):
        for x in range(16):
            for y in range(start,min(start+tile,32)):
                block=(y*4096+4*x)//64
                q=tags[block%64]
                if block in q:q.remove(block)
                else:
                    misses+=1
                    if len(q)==8:q.pop(0)
                q.append(block)
                checked+=1
    assert checked==512
    return misses
for t in [1,4,8,9,16,32]:print(t,scan(t))
assert scan(1)==scan(8)==32 and scan(32)==512

# %% 7 将完成顺序与数据可见性拆开
from itertools import product
def handoff(wait,publish,refresh):
    # 固定最不利时序。旧值 1 留在读取侧，新值 2 在写入侧。
    if not wait:return "busy"
    shared=2 if publish else 1
    return shared if refresh else 1
for config in product((False,True),repeat=3):
    print(config,handoff(*config))
assert handoff(True,True,True)==2
assert handoff(True,True,False)==handoff(True,False,True)==1
assert handoff(False,True,True)=="busy"

# %% 8 非整行区间的边界保护
def maintain(start,end,line=64):
    assert end>start>=0
    for a in range(start//line*line,end,line):
        partial=a<start or a+line>end
        yield a,("CIVAC" if partial else "IVAC")
print(list(maintain(20,148)))
assert list(maintain(20,148))==[(0,"CIVAC"),(64,"IVAC"),(128,"CIVAC")]
assert list(maintain(12,16))==[(0,"CIVAC")]
assert list(maintain(64,128))==[(64,"IVAC")]
