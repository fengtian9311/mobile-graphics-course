"""02-02 虚拟内存与页表。Python 3.10+，标准库。"""
# %% 1 半开区间触及的基础页
def span(start,length,page):
    if min(start,length)<0 or page<=0:
        raise ValueError('invalid range')
    return 0 if not length else (start+length-1)//page-start//page+1
for page in (4096,16384):
    print(page,[span(x,n,page) for x,n in [(0,4096),(4,4096),(4092,8),(4096,0)]])
assert span(4092,8,4096)==2 and span(4092,8,16384)==1

# %% 2 逐行枚举矩形涉及的页
def region(base,pitch,x,y,w,h,page):
    assert min(base,x,y)>=0 and min(w,h,page)>0 and 4*(x+w)<=pitch
    pages=set(); touches=0
    for row in range(y,y+h):
        a=base+row*pitch+4*x
        this=range(a//page,(a+w*4-1)//page+1)
        touches+=len(this)
        pages.update(this)
    return touches,sorted(pages)
for pitch in (4096,8192,16384):
    print(pitch,region(0,pitch,1022,0,2,4,4096))
assert region(0,8192,1023,0,2,4,4096)==(8,list(range(8)))
assert region(0,4096,0,0,1,4,16384)==(4,[0])

# %% 3 统计叶级页表页
def leaf(start,length):
    assert start>=0 and length>=0
    end=start+length
    if not length:return 0,0
    return ((end-1)//4096-start//4096+1,
            (end-1)//(2**21)-start//(2**21)+1)
for start in [0,4096,2**21-4096]:
    print(start,leaf(start,2**21))
assert leaf(0,2**21)==(512,1)
assert leaf(4096,2**21)==(512,2)

# %% 4 匿名映射状态机
def replay(seq):
    state='empty'; faults=alloc=0
    for op in seq:
        assert op in 'RW'
        if state=='empty':
            faults+=1
            state='zero' if op=='R' else 'private'
            alloc+=int(op=='W')
        elif state=='zero' and op=='W':
            faults+=1;alloc+=1;state='private'
    return state,faults,alloc
for s in ['R','RW','RRWW','W','WR']:
    print(s,replay(s))
assert replay('RW')==('private',2,1)
assert replay('W')==('private',1,1)

# %% 5 共享后分离的内存账
def bill(n,w,page_kib=4):
    assert n>=w>=0
    rss=n*page_kib
    pss=((n-w)/2+w)*page_kib
    return rss,pss,(n+w)*page_kib
for w in [0,1,4,8]:
    rss,pss,ram=bill(8,w)
    assert pss*2==ram
    print(w,rss,pss,ram)
assert bill(8,2)==(32,20,40)

# %% 6 虚拟地址不同，后备对象相同
def resolve(space,va):
    for base,size,obj,start in space:
        if base<=va<base+size:
            return obj,start+va-base
    return None
a=[(0x10000,8192,'frame7',0)]
b=[(0x90000,4096,'frame7',4096)]
assert resolve(a,0x11014)==resolve(b,0x90014)==('frame7',4116)
assert resolve(a,0x12000) is None
print(resolve(a,0x11014),resolve(b,0x90014),resolve(b,0x91000))

# %% 7 两个进程真的共享了一次写入吗
import mmap,subprocess,sys,tempfile
from pathlib import Path
child="""
import mmap,sys
access=mmap.ACCESS_COPY if sys.argv[2]=='copy' else mmap.ACCESS_WRITE
with open(sys.argv[1],'r+b') as f, mmap.mmap(f.fileno(),0,access=access) as view:
    assert view[0]==17
    view[0]=99
    if access==mmap.ACCESS_WRITE:
        view.flush()
    print(view[0])
"""
with tempfile.TemporaryDirectory() as d:
    for mode in ('copy','shared'):
        path=Path(d)/(mode+'.bin')
        path.write_bytes(bytes([17])*mmap.PAGESIZE)
        with path.open('r+b') as f, mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as parent:
            before=parent[0]
            output=subprocess.check_output([sys.executable,'-c',child,str(path),mode],text=True)
            result=before,int(output),parent[0],path.read_bytes()[0]
            print(mode,result)
            assert result==((17,99,17,17) if mode=='copy' else (17,99,99,99))

# %% 8 访问交接的独立约束
def access(mapped,owned,complete,prepared):
    missing=[name for name,ok in zip(['map','ownership','dependency','cpu-access'],
                                       [mapped,owned,complete,prepared]) if not ok]
    return missing or ['ready']
for case in [(1,0,0,1),(1,1,0,1),(0,1,1,1),(1,1,1,1)]:
    print(case,access(*case))
assert access(1,1,0,1)==['dependency']
assert access(1,1,1,1)==['ready']

# %% 9 把每帧页触及量和缺页事件分开
def frames(sequence,discard):
    present=set(); trace=[]
    for pages in sequence:
        targets=set(pages)
        faults=len(targets-present)
        present.update(targets)
        trace.append((len(targets),faults,len(present)))
        if discard:present.clear()
    return trace
seq=[range(4),range(2,6),range(4)]
print(frames(seq,False),frames(seq,True))
assert frames(seq,False)==[(4,4,4),(4,2,6),(4,0,6)]
assert frames(seq,True)==[(4,4,4)]*3
