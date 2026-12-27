"""01-05 · Python 3.10+ · 数值为教学输入，并非手机实测。"""
# %% 1 从采样沿重建写数据通道
import csv, io
example="""cycle,valid,ready,word,wstrb,last
0,1,1,10,ffff,0
1,1,0,11,ffff,0
2,1,1,11,ffff,0
3,1,0,12,ffff,0
4,1,1,12,ffff,0
5,1,1,13,ffff,0
6,1,0,14,ffff,0
7,1,1,14,ffff,0
8,1,0,15,ffff,1
9,1,1,15,ffff,1"""
def inspect_w(text):
    rows=list(csv.DictReader(io.StringIO(text)))
    assert rows
    held=None
    payload=stalls=0
    hits=[]
    for n,r in enumerate(rows):
        cycle,v,ready,word,last=(int(r[k]) for k in ('cycle','valid','ready','word','last'))
        mask=int(r['wstrb'],16)
        assert cycle==n and {v,ready,last}<={0,1}
        assert 0<=mask<65536 and 0<=word<2**128
        now=(word,mask,last)
        if held is not None:
            assert v and held==now, f'背压期间数据改变，周期 {cycle}'
        held=now if v and not ready else None
        stalls+=int(held is not None)
        if v and ready:
            hits.append((cycle,last))
            payload+=mask.bit_count()
    assert held is None and [k for _,k in hits]==[0]*5+[1]
    return hits,stalls,payload,payload*0.5/len(rows)
print(inspect_w(example))
assert inspect_w(example)[1:]==(4,96,4.8)
assert inspect_w(example.replace('15,ffff','15,000f'))[2]==84
try:
    inspect_w(example.replace('2,1,1,11','2,1,1,99'))
except AssertionError as e:
    print(e)
else:
    raise AssertionError('未检出错误')

# %% 2 生成对齐的 AXI4 INCR 突发
def split(start,count,size=16,limit=256):
    assert start>=0 and start%size==0 and size in (1,2,4,8,16)
    assert count>=0 and count%size==0 and 1<=limit<=256
    ans=[]
    while count:
        beats=min(count//size,limit,(4096-start%4096)//size)
        end=start+beats*size
        assert start//4096==(end-1)//4096
        ans.append((start,beats-1))
        start=end
        count-=size*beats
    return ans
for a,n in [(0xff0,64),(0xfc0,64),(0,8192),(0x1000,0)]:
    print([(hex(p),l) for p,l in split(a,n)])
assert split(4080,64)==[(4080,0),(4096,2)]
assert split(0,4096,4)==[(i*1024,255) for i in range(4)]

# %% 3 以字节为单位的写选通
def merge(old,new,mask):
    assert len(old)==len(new)==16 and 0<=mask<65536
    return bytes(new[i] if mask>>i&1 else old[i] for i in range(16))
old=bytes([0xcc]*16)
new=bytes(range(16))
for m in (0,0xf0,0x8001,0xffff):
    print(hex(m),merge(old,new,m).hex(),m.bit_count())
assert merge(old,new,0xf0)==old[:4]+new[4:8]+old[8:]

# %% 4 带宽延迟积与在途上限
from math import ceil
def outstanding(rate,delay,size,depth):
    assert min(rate,delay,size,depth)>0
    return ceil(rate*delay/size),min(rate,depth*size/delay)
for d in (1,4,8,12,13,16):
    print(d,outstanding(8,200,128,d))
assert outstanding(8,200,128,12)==(13,7.68)

# %% 5 分开算图层、目标和扫描读取
def traffic(w,h,bpp,fps,layers,client):
    plane=w*h*bpp*fps
    return plane*layers,plane*int(client),plane*int(client)
for hz in (60,90,120):
    for client in (False,True):
        v=traffic(1080,2400,4,hz,3,client)
        print(hz,client,v,sum(v)/1e9)
assert sum(traffic(1080,2400,4,120,3,True))==6220800000

# %% 6 ICC 平均请求和峰值字段
def vote(crtcs,paths):
    assert paths>0
    total=sum(ab for ab,ib in crtcs)
    return (total+999)//1000,total//(paths*1000),max(ib for ab,ib in crtcs)
print(vote([(1200000000,800000),(900001001,650000)],2))
assert vote([(1200000000,800000),(900001001,650000)],2)==(2100002,1050000,800000)

# %% 7 相同到达总量，不同的缺数时刻
def fifo(arrivals,initial=8,capacity=16,demand=4):
    level=initial
    missing=overflow=0
    hist=[]
    for offer in arrivals:
        available=level+offer
        overflow+=max(0,available-capacity)
        level=min(capacity,available)
        missing+=max(0,demand-level)
        level=max(0,level-demand)
        hist.append(level)
    assert initial+sum(arrivals)==level+overflow+len(arrivals)*demand-missing
    return hist,missing,overflow
for a in ([4]*8,[0]*4+[8]*4,[8,0]*4):
    print(a,fifo(a))
assert fifo([0]*4+[8]*4)==([4,0,0,0,4,8,12,12],8,4)

# %% 8 端口仲裁的最坏连续空窗
def gaps(seq):
    return max(len(run) for run in seq.split('D'))
for seq in ('DGDGDGDG','DDDDGGGG','GGGGDDDD'):
    print(seq,seq.count('D'),gaps(seq))
assert gaps('DGDGDGDG')==1 and gaps('DDDDGGGG')==4
assert gaps('DDDDGGGG'+'GGGGDDDD')==8
