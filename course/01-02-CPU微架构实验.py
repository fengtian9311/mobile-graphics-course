"""第 01 卷 02 章。Python 3.10+。所有时序均为教学输入。"""
# %% 1 流水线的填充、排空与切分
def pipeline(delays, latch, n):
    assert n>0 and delays and min(delays)>0
    period=max(delays)+latch
    return period, len(delays)*period, (n+len(delays)-1)*period
for n in (1,4,100):
    base=pipeline([180,140,250,200,130],30,n)
    split=pipeline([180,140,125,125,200,130],30,n)
    print(n,base,split)
assert pipeline([180,140,250,200,130],30,4)==(280,1400,2240)
assert pipeline([10]*5,5,100)[2]==1560

# %% 2 比较一位和两位方向预测器
def predict(stream,bits):
    cut=1<<(bits-1)
    state=cut-1
    misses=[]
    for i,truth in enumerate(stream,1):
        if (state>=cut)!=(truth=='T'):
            misses.append(i)
        state=min(2*cut-1,max(0,state+(1 if truth=='T' else -1)))
    return misses
for stream in ['TTTNTTTN','TNTNTNTN','TTTTNNNN','NNNNTTTT']:
    print(stream, predict(stream,1),predict(stream,2))
assert predict('TTTNTTTN',2)==[1,4,8]
assert len(predict('TN'*4,2))==8

# %% 3 重命名与一次回滚
def rename(mapping,free,op):
    dest,*args=op
    sources=[mapping[r] for r in args]
    old=mapping[dest]
    new=free.pop(0)
    mapping[dest]=new
    return sources,(dest,old,new)
m={'A':0,'B':1,'C':2,'D':3}
free=[4,5,6]
history=[]
for op in [('A','B','C'),('D','A','B'),('A','D','C')]:
    src,entry=rename(m,free,op)
    print(op,'reads',src,'writes',entry[2])
    history.append(entry)
assert m['A']==6
# 假设第三条在错误路径，前两条保留
name,old,new=history.pop()
m[name]=old
free.insert(0,new)
assert m['A']==4 and m['D']==5 and free==[6]
print('recover',m,free)

# %% 4 双发射、乱序执行与按序退休
def simulate(ooo=True,load=5,width=2,retire=2,window=6):
    # (执行延迟, 依赖指令序号)；一开始所有指令已译码
    jobs=[(load,[]),(1,[0]),(1,[]),(2,[]),(1,[2,3]),(1,[1,4])]
    assert min(load,width,retire,window)>0
    done={}; issued={}; commits={}
    t=head=0
    while head<len(jobs):
        for _ in range(retire):
            if done.get(head,t+1)>t: break
            commits[head]=t
            head+=1
        used=0
        for i in range(head,min(len(jobs),head+window)):
            if i in issued: continue
            cost,deps=jobs[i]
            if any(done.get(j,t+1)>t for j in deps):
                if not ooo: break
                continue
            issued[i]=t
            done[i]=t+cost
            used+=1
            if used==width: break
        t+=1
        assert t<1000
    return [(issued[i],done[i],commits[i]) for i in range(len(jobs))]
for mode in (False,True):
    rows=simulate(mode)
    print('OoO' if mode else 'in order',rows)
    assert all(a<b<=c for a,b,c in rows)
    assert [r[2] for r in rows]==sorted(r[2] for r in rows)
assert simulate()[2]==(0,1,6)
assert simulate(True)[-1][2]<simulate(False)[-1][2]
assert simulate(True,window=1)==simulate(False,window=1)

# %% 5 未完成加载的重叠与真实依赖
def loads(count,delay,slots,chain):
    ready=[0]*slots
    last=0
    for _ in range(count):
        k=ready.index(min(ready))
        start=max(ready[k],last if chain else 0)
        ready[k]=last=start+delay
    return max(ready)
for k in (1,2,4,8):
    print(k,loads(8,10,k,False),loads(8,10,k,True))
assert loads(8,10,4,False)==20
assert loads(8,10,4,True)==80

# %% 6 线程时间分账与帧截止点
from math import ceil
# 每段使用半开区间，互斥且覆盖整个观测窗口
segments=[('ready',0,1.4),('running',1.4,2.0),
          ('blocked',2.0,3.6),('running',3.6,4.0)]
def account(rows):
    total={}
    last=rows[0][1]
    for state,start,end in rows:
        assert start==last and end>=start
        total[state]=total.get(state,0)+end-start
        last=end
    return total
def boundary(ms,hz=120):
    return max(1,ceil(ms*hz/1000))*1000/hz
t=account(segments)
assert abs(t['running']-1)<1e-9 and abs(sum(t.values())-4)<1e-9
print({k:round(v,3) for k,v in t.items()})
for gain in (0,0.2,0.4):
    need=4-gain+4.1+.5
    print('saved',gain,'need',round(need,3),'edge',round(boundary(need),3))
assert boundary(8.6)==boundary(8.4)>boundary(8.2)

# %% 7 绘制项排序与透明混合的反例
def draw(items):
    last=None; changes=0; color=0.
    for material,value,alpha in items:
        changes+=material!=last
        last=material
        color=value*alpha+(1-alpha)*color
    return changes,color
items=[('A',1,.5),('B',0,.5),('A',1,.5)]
a=draw(items)
b=draw(sorted(items,key=lambda r:r[0]))
assert a==(3,.625) and b==(2,.375)
print('original',a,'sorted',b)
