"""02-04 中断、锁与内存顺序。Python 3.10+，仅使用标准库。"""
# %% 1 逐个枚举两次非原子更新
from itertools import combinations
def counter(order):
    shared=0
    seen={}
    for who in order:
        if who not in seen: seen[who]=shared
        else: shared=seen[who]+1
    return shared
orders=[''.join('A' if i in a else 'B' for i in range(4)) for a in combinations(range(4),2)]
print([(s,counter(s)) for s in orders])
assert [counter(s) for s in orders].count(1)==4
assert counter('AABB')==counter('BBAA')==2

# %% 2 保留一个空槽的环
def ring(size,head,tail):
    assert size>=2 and size&(size-1)==0
    assert 0<=head<size and 0<=tail<size
    used=(head-tail)&(size-1)
    space=(tail-head-1)&(size-1)
    assert used+space==size-1
    return used,space,min(used,size-tail)
for h,t in [(0,0),(7,0),(2,6),(0,1)]:
    print(h,t,ring(8,h,t))
assert ring(8,2,6)==(4,3,2)

# %% 3 先完成不代表可以跨过未填好的槽位
def prefix(mask,n=4):
    i=0
    while i<n and mask&(1<<i):i+=1
    return i
mask=0
for i in [1,3,0,2]:
    mask|=1<<i
    print(i,format(mask,'04b'),prefix(mask))
assert prefix(0b1010)==0 and prefix(0b1011)==2
assert prefix(0b1111)==4

# %% 4 两个方向的交接都需要顺序
from itertools import permutations
def schedules(publish,release):
    # D 数据可见，H 发布，R 读取，T 归还，X 下一次覆盖
    valid=[]
    for s in permutations('DHRTX'):
        pos=s.index
        if not(pos('H')<pos('R') and pos('T')<pos('X')):continue
        if publish and pos('D')>pos('H'):continue
        if release and pos('R')>pos('T'):continue
        valid.append(''.join(s))
    bad=[s for s in valid if not s.index('D')<s.index('R')<s.index('X')]
    return len(valid),len(bad),bad[:1]
for a in (0,1):
    for b in (0,1):print(a,b,schedules(a,b))
assert schedules(1,1)==(1,0,[])
assert schedules(1,0)[1] and schedules(0,1)[1]

# %% 5 一个线程与本地中断的等待关系
def irq_case(holds,masked,same_lock):
    if masked:return 'pending'
    if holds and same_lock:return 'cycle'
    return 'can-return'
for args in [(1,0,1),(1,1,1),(1,0,0),(0,0,1)]:
    print(args,irq_case(*args))
assert irq_case(1,0,1)=='cycle'
assert irq_case(1,1,1)=='pending'

# %% 6 按任务编号重建完成进度
def retire(pending,completed):
    done=[x for x in pending if x<=completed]
    return done,[x for x in pending if x>completed]
pending=[41,42,43,44]
for completed in [42,42,44]:
    done,pending=retire(pending,completed)
    print(completed,done,pending)
assert not pending
assert retire([43,44],42)==([],[43,44])

# %% 7 真的通知两次，只消费一次
from threading import Condition,Thread,Event
cv=Condition()
waiting=Event()
checked=Event()
queue=[]
output=[]
def consume():
    with cv:
        while not queue:
            waiting.set()
            if not cv.wait(timeout=10):
                raise TimeoutError('worker timed out')
            if not queue:checked.set()
        output.append(queue.pop(0))
t=Thread(target=consume)
t.start()
if not waiting.wait(10):raise TimeoutError
with cv:cv.notify()
if not checked.wait(10):raise TimeoutError
with cv:
    queue.append(42)
    cv.notify()
t.join(10)
assert not t.is_alive() and output==[42] and not queue
print('one empty wake, consumed',output)

# %% 8 重新检查候选与容量
def decide(stopped,free,reserved,used,cap):
    assert 0<=reserved<=free<=used<=cap
    if stopped:return 'stop'
    if free>reserved:return 'reuse'
    if used<cap:return 'grow'
    return 'wait'
for row in [(0,0,0,2,3),(0,1,1,3,3),(0,2,1,3,3),(1,1,0,2,3)]:
    print(row,decide(*row))
assert decide(0,1,1,3,3)=='wait'
assert decide(0,1,1,2,3)=='grow'

# %% 9 同一时基上的中断与调度
def timing(gpu,irq,work,ready):
    assert min(gpu,irq,work,ready)>=0
    event=gpu+irq
    signal=event+work
    run=signal+ready
    return event,signal,run
for case in [(4,1,2,3),(4,1,0,3),(4,1,2,0)]:
    print(case,timing(*case))
assert timing(4,1,2,3)==(5,7,10)
