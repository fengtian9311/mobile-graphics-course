"""移动图形与显示系统 · 20 个独立教学实验。Python 3.10+，无第三方依赖。"""
# %% 01 缓存行与空间局部性
def touched_lines(count, stride, size=64):
    # 固定假设每次读取一个对齐的 4 字节整数
    return len({i * stride // size for i in range(count)})

assert touched_lines(1024, 4) == 64
assert touched_lines(1024, 64) == 1024
print("01 顺序与跨行", touched_lines(1024,4), touched_lines(1024,64))
# %% 02 缺页边界
def covered_pages(address, length, page=4096):
    if length <= 0:
        return []
    return list(range(address // page, (address + length-1)//page + 1))

assert covered_pages(3000,1096) == [0]
assert covered_pages(3000,1097) == [0,1]
print("02 覆盖页", covered_pages(3000,6000))
# %% 03 针孔相机与有限差分
def project(z, f=800, X=0.4):
    if z <= 0:
        raise ValueError("点不在相机前方")
    return f * X / z

z, h = 2., 1e-5
grad = (project(z+h) - project(z-h))/(2*h)
assert abs(grad + 80) < 1e-6
print("03 深度方向投影导数", round(grad, 4))
# %% 04 软件光栅化，逆时针三角形，数学坐标
def edge(a,b,p):
    return (b[0]-a[0])*(p[1]-a[1]) - (b[1]-a[1])*(p[0]-a[0])

tri = [(0,0),(6,0),(0,6)]
def inside(p):
    return all(edge(tri[i-1],tri[i],p) >= 0 for i in range(3))

mask = [''.join('#' if inside((x+.5,y+.5)) else '.'
                for x in range(6)) for y in reversed(range(6))]
assert sum(row.count('#') for row in mask) == 21
print('04 单三角形，含所有边', *mask, sep='\n')
# %% 05 驻留约束
def groups(regs_per_thread, group_size, shared_bytes):
    limits = {"寄存器":65536//(regs_per_thread*group_size),
              "线程槽":2048//group_size,
              "共享存储":65536//shared_bytes}
    return min(limits.values()), min(limits,key=limits.get)

assert groups(48,128,8192)[0] == 8
print("05 首个限制", groups(48,128,8192))
# %% 06 分桶。屏幕内非空半开矩形，未做三角形精确覆盖
def tiles(box, side=16):
    x0,y0,x1,y1 = box
    return {(x,y) for x in range(x0//side,(x1-1)//side+1)
                  for y in range(y0//side,(y1-1)//side+1)}

assert len(tiles((0,0,16,16))) == 1
assert len(tiles((15,15,17,17))) == 4
print("06 跨块列表", sorted(tiles((15,15,17,17))))
# %% 07 多读者同步
def reuse_after(write_done, reader_durations):
    done = [write_done+t for t in reader_durations]
    return max([write_done]+done)

assert reuse_after(4,[2,8,5]) == 12
print("07 下一轮写入下界",reuse_after(4,[2,8,5]))
# %% 08 模拟 Vulkan 子分配，忽略专用分配和资源类别约束
def offsets(items):
    end = 0
    for size, align in items:
        start = (end + align-1)//align*align
        yield start
        end = start + size

o = list(offsets([(1000,16),(256,256),(19,64)]))
assert o == [0,1024,1280]
print("08 起始偏移",o)
# %% 09 教学命令流，按连续状态消除重复绑定
def record(states):
    last = None
    for pipeline in states:
        if last != pipeline:
            yield ('bind',pipeline)
            last = pipeline
        yield ('draw',3)

cmds = list(record(['A','A','B','B','A']))
assert sum(c[0]=='bind' for c in cmds) == 3
print("09 命令",cmds)
# %% 10 单队列，按拓扑顺序处理，故障沿依赖传播
def run_jobs(jobs, timeout=5):
    status = {}
    for name,dep,ms in jobs:
        if dep and status[dep] != 'ok':
            status[name] = 'dependency_error'
        else:
            status[name] = 'timeout' if ms>timeout else 'ok'
    return status

r = run_jobs([('A',None,1),('B','A',7),('C','B',1)])
assert r['C']=='dependency_error'
print("10 作业状态",r)
# %% 11 按帧去重脏节点，保持首次出现顺序
def collect(changes):
    dirty = {}
    for node, prop, value in changes:
        dirty.setdefault(node,{})[prop] = value
    return dirty

nodes = collect([(1,'alpha',.2),(2,'width',60),(1,'alpha',.8)])
assert len(nodes)==2 and nodes[1]['alpha']==.8
print("11 本帧最后状态",nodes)
# %% 12 取图与事务处理有不同的观察点
def latest(events, cutoff):
    return max((e for e in events if e[0]<=cutoff),default=None)

images = [(0,'B7'),(2.5,'B8')]
commands = [(0,'T41'),(2.3,'T42')]
chosen = latest(images,2)[1], latest(commands,3)[1]
assert chosen == ('B7','T42')
print("12 本轮场景",chosen)
# %% 13 单槽循环，状态与完成时间是两回事
class Slot:
    def __init__(self):
        self.state,self.ready='released',0
    def transfer(self,old,new,ready):
        assert self.state==old
        self.state,self.ready=new,ready

s=Slot()
s.transfer('released','requested',4)
write_start=max(1,s.ready)
s.transfer('requested','flushed',write_start+3)
s.transfer('flushed','acquired',s.ready)
read_start=max(5,s.ready)
s.transfer('acquired','released',read_start+2)
assert s.ready==9
print("13 再写下界",s.ready)
# %% 14 对照相同边界，不能按不同平台的对象编号配对
def stages(events):
    return [b-a for a,b in zip(events,events[1:])]

# 输入、缓冲就绪、合成结束、可见事件，均为合成数据
path_a, path_b = [0,6,9,16], [100,105,111,116]
assert sum(stages(path_a))==sum(stages(path_b))
print("14 两组分段",stages(path_a), stages(path_b))
# %% 15 显示时序
def refresh(pixel_clock, h, v):
    return pixel_clock/(sum(h)*sum(v))

rate=refresh(148500000,[1920,88,44,148],[1080,4,5,36])
assert rate==60
print("15 逐行刷新率",rate)
# %% 16 最近秩分位数
from math import ceil
def pct(data,p):
    assert data and 0<p<=1
    return sorted(data)[ceil(len(data)*p)-1]

samples=[8.33]*94+[16.67]*5+[33.3]
assert pct(samples,.95)==16.67
print("16 P50 P95 P99 最大值",*[pct(samples,p) for p in (.5,.95,.99,1)])
# %% 17 用半开活跃区间估算同时在用的逻辑容量
def peak(resources):
    return max(sum(size for a,b,size in resources if a<=t<b)
               for t in {a for a,b,size in resources})

assert peak([(0,3,20),(3,5,12),(0,5,8)])==28
print("17 重叠后峰值",peak([(0,4,20),(3,5,12),(0,5,8)]))
# %% 18 NeRF 单通道离散积分，距离为真实光程
from math import exp
def integrate(samples, background=0):
    T,C=1.,0.
    for density,distance,color in samples:
        alpha=1-exp(-density*distance)
        C += T*alpha*color
        T *= 1-alpha
    return C+T*background,T

a=integrate([(2,.5,1)])
b=integrate([(2,.25,1)]*2)
assert abs(a[0]-b[0])<1e-12
print("18 颜色和剩余透射率",a)
# %% 19 一个像素的高斯近似，中心深度排序，省略裁剪
from math import exp
def splat(items):
    T,C=1.,0.
    for depth,color,opacity,d2 in sorted(items,key=lambda t:t[0]):
        alpha=opacity*exp(-.5*d2)
        C+=T*alpha*color
        T*=1-alpha
    return C,T

a=splat([(1,1,.6,0),(2,0,.5,0)])
b=splat([(2,1,.6,0),(1,0,.5,0)])
assert abs(a[0]-.6)<1e-8 and abs(b[0]-.3)<1e-8
print("19 顺序变化",a,b)
# %% 20 只允许本帧且未超时的推理结果参与合成
def output(frame, candidates, deadline):
    valid=[(t,result) for fid,t,result in candidates
           if fid==frame and t<=deadline]
    return max(valid)[1] if valid else 'raster'

assert output(9,[(8,4,'old'),(9,12,'late')],10)=='raster'
print("20 本轮路径",output(9,[(9,8,'hybrid')],10))
