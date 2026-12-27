"""第02卷第3讲，Python 3.10+，只读合成数据，不操作硬件。"""
# %% 1 从设备树 cell 还原资源
def cells(xs):
    n=0
    for x in xs:
        assert 0<=x<2**32
        n=(n<<32)|x
    return n
def reg(xs,ac,sc):
    step=ac+sc
    assert ac>0 and sc>=0 and len(xs)%step==0
    return [(cells(xs[i:i+ac]),cells(xs[i+ac:i+step]) if sc else None)
            for i in range(0,len(xs),step)]
resources=reg([0,0xfe040000,0,0x3000,0,0xfe044000,0,0x1000],2,2)
for a,n in resources:
    print(hex(a),hex(a+n-1),n)
assert reg([2],1,0)==[(2,None)]
assert cells([1,0])==4294967296

# %% 2 范围翻译与完整覆盖
def translate(offset,size):
    # 教学窗口：子地址从 0x1000 起，父地址从 0xfe000000 起，长度 0x4000
    if size<=0 or offset<0x1000 or offset+size>0x5000:
        return None
    return 0xfe000000+(offset-0x1000)
for p,n in [(0x1000,4),(0x4ffc,4),(0x4ffc,8),(0x5000,4)]:
    print(hex(p),n,translate(p,n))
assert translate(0x4ffc,4)==0xfe003ffc
assert translate(0x4ffc,8) is None

# %% 3 板级显示端点的双向检查
def defects(peer):
    return sorted(k for k,v in peer.items() if k==v or peer.get(v)!=k)
links={'vp0':'hdmi-in','hdmi-in':'vp0','hdmi-out':'con','con':'hdmi-out'}
assert not defects(links)
links['hdmi-in']='vp1'
print(defects(links))
assert defects(links)==['hdmi-in','vp0']
# 这里的键是端点简写，同一个 HDMI 组件内部的输入输出不靠 peer 互连。

# %% 4 匹配、延期和组件就绪
def classify(enabled,compatible,provider,complete):
    if not enabled:return 'disabled'
    if not compatible:return 'unmatched'
    if not provider:return 'defer'
    return 'bind' if complete else 'wait'
# 只模拟 OF 命中且没有其它回退的分支，供应者检查在登记组件前。
for row in [(1,0,1,1),(1,1,0,1),(1,1,1,0),(1,1,1,1)]:
    print(row,classify(*row))
assert classify(1,1,1,0)=='wait'

# %% 5 供应者解锁后的多轮重试
def boot(deps,available):
    pending=set(deps)
    done=set(available)
    rounds=[]
    while pending:
        batch=sorted(k for k in pending if deps[k]<=done)
        if not batch:break
        rounds.append(batch)
        done.update(batch)
        pending.difference_update(batch)
    return rounds,sorted(pending)
graph={'vop':{'clk','power'},'hdmi':{'power'},'drm':{'vop','hdmi'}}
print(boot(graph,{'power'}))
print(boot(graph,{'power','clk'}))
assert boot(graph,{'power'})[1]==['drm','vop']
assert boot({'a':{'b'},'b':{'a'}},set())[1]==['a','b']

# %% 6 HDF 分支与失败注入
def launch(policy,named,fail):
    # 只模拟 NONE、PUBLIC、CAPACITY，named=0 代表非 NULL 空字符串
    assert policy in (0,1,2)
    plan=(['Bind'] if policy else [])+['Init']
    if policy and named:plan+=['Public','Local']
    plan+=['Attach']
    done=[]
    for stage in plan:
        if fail==stage:return done,stage
        done.append(stage)
    return done,'ok'
for p in range(3):
    for named in (0,1):print(p,named,launch(p,named,'Local'))
assert launch(0,1,'Bind')==(['Init','Attach'],'ok')
assert launch(2,1,'Local')==(['Bind','Init','Public'],'Local')
assert launch(1,0,'Public')==(['Bind','Init','Attach'],'ok')

# %% 7 部分初始化需要可安全释放
def cleanup(reached,release,registered):
    calls=[]
    if not reached:return calls
    if release:calls.append('Release')
    if registered:calls.append('RemoveService')
    calls.extend(['Detach','Reclaim'])
    return calls
for flags in [(0,1,0),(1,1,0),(1,1,1)]:
    print(flags,cleanup(*flags))
assert cleanup(1,1,1)==['Release','RemoveService','Detach','Reclaim']
# reached 表示析构时仍为 LAUNCHED，假定默认回调与加载器可用。

# %% 8 首屏事件的证据边界
def first_frame(events):
    # 时间单位 ms，假设已用同一显示 ID、帧 ID 和时基关联
    stages=['service','hotplug','mode','commit','present']
    if any(k not in events for k in stages):
        return None
    t=[events[k] for k in stages]
    assert t==sorted(t)
    return [b-a for a,b in zip(t,t[1:])]
e={'service':3,'hotplug':10,'mode':13,'commit':24,'present':32}
print(first_frame(e))
assert first_frame(e)==[7,3,11,8]
del e['present']
assert first_frame(e) is None
print('missing present:',first_frame(e))
