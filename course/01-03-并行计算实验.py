"""第 01 卷第 3 讲。Python 3.10+。运行 python 01-03-并行计算实验.py"""
# %% 1 通道位宽与饱和算术
for bits in (8,16,32,64):
    print(bits,128//bits)
for x in (0,222,223,224,240,255):
    print(x,(x+32)&255,min(255,x+32))
assert (240+32)&255==16 and min(255,240+32)==255

# %% 2 在有填充的两行上执行向量主循环与标量收尾
def row_gain(width,pitch,lanes):
    assert 0<width<=pitch and lanes>0
    data=bytearray([17]*(pitch*2))
    for y in range(2):
        base=y*pitch
        stop=base+width//lanes*lanes
        for i in range(base,stop,lanes):
            data[i:i+lanes]=bytes(min(x+32,255) for x in data[i:i+lanes])
        for i in range(stop,base+width):
            data[i]=min(data[i]+32,255)
    assert data==(bytes([49])*width+bytes([17])*(pitch-width))*2
    return divmod(width,lanes)
for w in (1,15,16,17,1921):
    print(w,row_gain(w,((w+63)//64)*64,16))

# %% 3 从三维派发简化到二维网格
def cover(w,h,bx,by):
    gx,gy=(w+bx-1)//bx,(h+by-1)//by
    hits=[0]*(w*h)
    for group in range(gx*gy):
        for local in range(bx*by):
            x=(group%gx)*bx+local%bx
            y=(group//gx)*by+local//bx
            if x<w and y<h: hits[y*w+x]+=1
    assert all(v==1 for v in hits)
    return gx,gy,gx*gy*bx*by-len(hits)
for dims in [(13,9,8,8),(13,9,4,4),(16,8,8,8)]:
    print(dims,cover(*dims))
assert cover(13,9,8,8)==(2,2,139)

# %% 4 按路径长度计算有效槽位
def use(mask,a,b):
    k=mask.count('1')
    w=len(mask)
    work=k*a+(w-k)*b
    slots=w*((a if k else 0)+(b if k<w else 0))
    return work,slots
for mask in ('11111111','11111110','11110000','10101010','00000000'):
    x,y=use(mask,6,2)
    print(mask,x,y,round(x/y,4))
assert use('11110000',6,2)==(32,64)

# %% 5 一个加载指令覆盖的地址段
def segments(lanes,stride,base,size=64):
    return sorted({(base+i*stride+b)//size for i in range(lanes) for b in range(4)})
for step,start in [(4,0),(4,4),(16,0),(64,0),(4,63)]:
    print(step,start,segments(16,step,start))
assert len(segments(16,4,4))==2
assert segments(1,4,63)==[0,1]

# %% 6 归约与 GPU 读回值的独立参照
def group_sum(n):
    values=[min((i*37+223)%256+32,255) for i in range(n)]
    out=[]
    for i in range(0,n,64):
        tmp=values[i:i+64]+[0]*max(0,i+64-n)
        for d in (32,16,8,4,2,1):
            tmp[:d]=[tmp[j]+tmp[j+d] for j in range(d)]
        out.append(tmp[0])
    assert out==[sum(values[i:i+64]) for i in range(0,n,64)]
    return out
for n in (1,63,64,65,127,128,1921):
    result=group_sum(n)
    print(n,len(result),result[-1])
assert group_sum(1921)[-1]==127

# %% 7 资源上限与端到端交叉点
def resident(t,r,s):
    return min(8,1024//t,32768//(r*t),65536//s)
for r in (16,32,33,48,64,128):
    print(r,resident(128,r,8192))
assert resident(128,32,8192)==8 and resident(128,33,8192)==7
for n in (1024,40000,200000):
    cpu=2*n
    gpu=60000+0.5*n
    print(n,cpu,gpu)
assert 2*40000==60000+0.5*40000
