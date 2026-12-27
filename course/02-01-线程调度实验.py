"""第02卷第1讲。Python 3.10+，仅使用标准库。事件均为教学输入。"""
# %% 1 找出同进程内与跨地址空间切换
# (TID, TGID, address_space)。只模拟用户线程。
tasks=[(10,10,'A'),(12,10,'A'),(12,10,'A'),(40,40,'B'),(40,40,'B')]
changes=[(x[0],y[0],x[2]!=y[2]) for x,y in zip(tasks,tasks[1:]) if x[0]!=y[0]]
print(changes)
assert len(changes)==2 and sum(row[2] for row in changes)==1

# %% 2 时间窗裁剪与三类时间
def split(lo,hi):
    assert 0<=lo<hi<=8
    result=dict(run=0,blocked=0,ready=0)
    for start,end,k in [(0,1,'run'),(1,5,'blocked'),(5,7,'ready'),(7,8,'run')]:
        result[k]+=max(0,min(end,hi)-max(start,lo))
    assert sum(result.values())==hi-lo
    return result
for a,b in [(0,8),(1,7),(3,8)]:
    print(a,b,split(a,b))
assert split(0,8)==dict(run=2,blocked=4,ready=2)

# %% 3 三段唤醒与一次被抢占
# 已按目标 TID 过滤；只接收本例列出的完整事件。
def reconstruct(rows):
    state='sleep'
    last=0
    slices=[]
    move={('sleep','waking'):'waking',('waking','wakeup'):'ready',
          ('ready','in'):'run',('run','out_R'):'ready',('run','out_S'):'sleep'}
    for t,event in rows:
        assert t>=last and (state,event) in move
        slices.append((last,t,state))
        state=move[state,event]
        last=t
    return slices
events=[(20,'waking'),(30,'wakeup'),(80,'in'),(110,'out_R'),(140,'in'),(180,'out_S')]
parts=reconstruct(events)
print(parts)
assert sum(b-a for a,b,k in parts if k=='ready')==80
assert sum(b-a for a,b,k in parts if k=='run')==70

# %% 4 资格与虚拟截止时间
def choose(v,request,weight):
    # A、B 两个同层候选。教学虚拟时刻固定为 10。
    jobs=[('A',v,request,weight),('B',9,4,1)]
    eligible=[(t+r/w,k) for k,t,r,w in jobs if t<=10]
    return min(eligible)
for v in (8,10,11):
    print(v,choose(v,4,1))
assert choose(10,4,2)==(12,'A')
assert choose(11,1,1)==(13,'B')

# %% 5 多核切换与运行时间合并
# (CPU, TID, start, end)，单位为微秒
rows=[(0,11,0,100),(1,22,0,120),(0,22,140,220),(1,11,160,270)]
def track(tid):
    spans=sorted((s,e,cpu) for cpu,t,s,e in rows if t==tid)
    assert all(a[1]<=b[0] for a,b in zip(spans,spans[1:]))
    return sum(e-s for s,e,cpu in spans),sum(a[2]!=b[2] for a,b in zip(spans,spans[1:]))
print(track(11),track(22))
assert track(11)==(210,1) and track(22)==(200,1)

# %% 6 通知先到，等待先到，以及无条件变化的通知
def consume(events):
    count=0
    waiting=False
    completed=0
    for event in events:
        if event=='done': count+=1
        elif event=='wait':
            assert not waiting
            waiting=True
        else: assert event=='noise'
        if waiting and count:
            count-=1
            waiting=False
            completed+=1
    return count,waiting,completed
for seq in ['done wait','wait noise done','wait noise','done done wait']:
    print(seq,consume(seq.split()))
assert consume(['wait','noise'])==(0,True,0)
assert consume(['done','wait'])==(0,False,1)

# %% 7 同步汇合的剩余等待
def join(main,worker,ready,tail):
    wait=max(0,worker-main)
    queue=ready if wait else 0
    return wait,queue,main+wait+queue+tail
for args in [(1,5,2,1),(.5,5,2,.5),(5,3,2,1)]:
    print(args,join(*args))
assert join(1,5,2,1)==(4,2,8)
assert join(.5,5,2,.5)==(4.5,2,7.5)

# %% 8 同一条关键路径上的优化与尾延迟
from math import ceil
def percentile(values,p):
    return sorted(values)[ceil(len(values)*p)-1]
def frame(run,block,ready,factor):
    return run/factor+block+ready
before=[frame(2,4,q,1) for q in [1]*18+[4,6]]
after=[frame(2,4,q,2) for q in [1]*18+[4,6]]
for trace in (before,after):
    print(percentile(trace,.5),percentile(trace,.95),sum(x>1000/120 for x in trace))
assert frame(2,4,2,2)==7
assert percentile(after,.95)==9
