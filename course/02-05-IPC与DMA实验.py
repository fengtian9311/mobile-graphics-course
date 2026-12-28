"""02-05 · Python 3.10+ · 默认运行全部实验，保留断言。"""
# %% 1 区分描述消息与一遍像素读取
def budget(width,height,fps):
    # 紧密 RGBA8；固定控制消息 256 B 是假设
    return [width*height*4,width*height*4*fps,256*fps]
for rate in [30,60,120]:
    print(rate,budget(2048,1024,rate))
assert budget(2048,1024,60)==[8388608,503316480,15360]

# %% 2 从消息游标解析一个缩小的协议
import struct
def pack(seq,handle):
    return struct.pack('<IB',seq,int(handle is not None))+(b'' if handle is None else struct.pack('<I',handle))
def unpack(blob):
    if len(blob)<5: raise ValueError('header')
    seq,has=struct.unpack_from('<IB',blob)
    if has not in [0,1] or len(blob)!=5+has*4: raise ValueError('length')
    return seq,struct.unpack_from('<I',blob,5)[0] if has else None
for h in [None,0,13]:
    data=pack(7,h)
    print(data.hex(),unpack(data))
    assert unpack(data)==(7,h)
try:
    unpack(pack(7,13)[:-1])
except ValueError as e:
    print('truncated',e)
else:
    raise AssertionError('length check failed')

# %% 3 一次调用里有哪些时间
def timeline(queue,service,reply):
    # 发送到入队耗时固定 1 ms；没有嵌套请求
    return [1+queue+service+reply,1,1+queue+service]
for q in [0,3,7]:print(q,timeline(q,2,1))
assert timeline(3,2,1)==[7,1,6]
assert 999999//1000000==0

# %% 4 序号命中与删除列表
def resolveBuffer(present,cached,removed):
    source='reply' if present else 'cache' if cached else 'missing'
    # 模型仅处理一个序号。missing 早退，不推断业务层已处理错误。
    return [source,int(source!='missing' and not removed)]
for a in [0,1]:
    for b in [0,1]:
        for c in [0,1]:print(a,b,c,resolveBuffer(a,b,c))
assert resolveBuffer(0,1,1)==['cache',0]
assert resolveBuffer(0,0,0)==['missing',0]

# %% 5 进程中的描述符与对象身份
a={5:'frame7',6:'fence8'}
b={5:'logs'}
def receive(table,sender,fd):
    target=next(i for i in range(3,100) if i not in table)
    table[target]=sender[fd]
    return target
copy=receive(b,a,5)
print(a,b,copy)
assert a[5]!=b[5] and a[5]==b[copy]
del a[5]
a[5]='frame9'
assert b[copy]=='frame7'
print(a,b)

# %% 6 设备附件与缓存的映射方向
def mapstate(attached,current,desired):
    # 映射代码 0 未缓存、1 设备读、2 设备写、3 双向
    if not attached:return 'attach-first'
    if not current:return 'map-required'
    return 'reuse' if current in [desired,3] else 'busy'
for old in range(4):print(old,[mapstate(1,old,d) for d in (1,2,3)])
assert mapstate(1,1,2)=='busy'
assert mapstate(1,3,2)=='reuse'

# %% 7 两个进程通过管道交付控制消息
import json,mmap,subprocess,sys,tempfile
from pathlib import Path
worker="""
import json,mmap,sys
m=json.loads(sys.stdin.readline())
with open(sys.argv[1],'rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as v:
    offset=m['row']*m['pitch']+4*m['col']
    assert 0<=offset and offset+4<=len(v)
    print(json.dumps([m['sequence'],list(v[offset:offset+4])]))
"""
with tempfile.TemporaryDirectory() as d:
    path=Path(d)/'frame.bin'
    path.write_bytes(bytes(8192))
    msg=dict(sequence=7,row=1,col=3,pitch=4096)
    with path.open('r+b') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_WRITE) as view:
        view[4108:4112]=bytes([12,34,56,255])
        view.flush()
        data=json.dumps(msg,separators=(',',':'))+'\n'
        result=subprocess.check_output([sys.executable,'-c',worker,str(path)],input=data,text=True)
    print('control',len(data.encode()),'file',path.stat().st_size,'reply',result.strip())
    assert json.loads(result)==[7,[12,34,56,255]]

# %% 8 消费前的依赖与显示边界
def edge(gpu,reply,period):
    # gpu 与 reply 都是相对于同一起点的时刻。另加固定 2 ms 合成。
    ready=max(gpu,reply)
    display=((ready+2+period-1)//period)*period
    return [ready,display]
for t in [1,4,7,8,12]:
    print(t,edge(t,4,8))
assert edge(7,1,8)==edge(7,4,8)==[7,16]
assert edge(6,4,8)==[6,8]

# %% 9 复用缓冲造成的跨帧误关联
rows=[('Q',7,101,2),('Q',7,104,17),('R',7,104,14)]
bad={s:t for q,s,f,t in rows}
good={(q,s,f):t for q,s,f,t in rows}
assert len(bad)==1 and len(good)==3
assert good['Q',7,101]==2 and bad[7]==14
print(bad,good)
