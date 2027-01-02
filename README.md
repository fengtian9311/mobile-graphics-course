# 移动图形与显示系统

从手机 SoC 的一次访存出发，追踪一帧图像怎样经过 GPU、驱动、图形 API 和系统合成器到达屏幕。以 OpenHarmony 为主线，结合 Android 与上游 Linux 源码对照。

## 开始学习

[下载整套课程 ZIP](https://github.com/fengtian9311/mobile-graphics-course/archive/refs/heads/main.zip)，完整解压后在浏览器中打开 **course/课程导航.html**。GitHub 文件页展示 HTML 源码，交互图表请在本地打开。查看外部源码与官方手册需要联网。

- [20 卷 100 章核心讲义](course/移动图形显示系统-20卷100章.html) 覆盖芯片、内核、数学、光栅化、KMD、UMD、图形 API、窗口、显示、3DGS 与神经混合渲染。
- [20 卷配套实验](course/20卷配套实验.py) 可以按分节执行。
- 深度精讲目前更新到第 04 卷第 5 讲，包括两讲导论和二十讲正文。下表列出独立讲义。

|卷次|讲义|插图|配套实验|
|---|---|---:|---|
|00.01|[移动图形显示系统全景](course/00-01-移动图形显示系统全景.html)|19|见讲义|
|00.02|[手机 SoC 硬件架构全景](course/00-02-手机SoC硬件架构全景.html)|21|见讲义|
|01.01|[晶体管、逻辑门与计算单元](course/01-01-晶体管逻辑门与计算单元.html)|21|[Python](course/01-01-数字电路与像素实验.py)|
|01.02|[CPU 微架构、指令流水线、乱序执行与分支预测](course/01-02-CPU微架构与乱序执行.html)|25|[Python](course/01-02-CPU微架构实验.py)|
|01.03|[SIMD、SIMT 与 GPU 大规模并行计算原理](course/01-03-SIMD与SIMT并行计算.html)|27|[Python](course/01-03-并行计算实验.py)|
|01.04|[Cache、TLB、MMU 与内存一致性](course/01-04-Cache与地址翻译.html)|24|[Python](course/01-04-内存系统实验.py)|
|01.05|[SoC 总线、AXI 协议、片上互连与内存带宽](course/01-05-AXI与片上互连.html)|26|[Python](course/01-05-总线与带宽实验.py)|
|02.01|[进程、线程、上下文切换与调度](course/02-01-进程线程与调度.html)|25|[Python](course/02-01-线程调度实验.py)|
|02.02|[虚拟内存与页表](course/02-02-虚拟内存与页表.html)|30|[Python](course/02-02-虚拟内存实验.py)|
|02.03|[设备树、驱动与 HDF](course/02-03-设备树驱动与HDF.html)|28|[Python](course/02-03-设备树与HDF实验.py)|
|02.04|[中断、锁与内存顺序](course/02-04-中断锁与内存顺序.html)|29|[Python](course/02-04-锁与内存顺序实验.py)|
|02.05|[IPC、对象代理与 DMA](course/02-05-IPC对象代理与DMA.html)|24|[Python](course/02-05-IPC与DMA实验.py)|
|03.01|[向量、矩阵与几何](course/03-01-向量矩阵与几何.html)|24|[Python](course/03-01-向量矩阵实验.py)|
|03.02|[透视相机、投影与旋转](course/03-02-透视相机投影与旋转.html)|25|[Python](course/03-02-相机投影实验.py)|
|03.03|[采样与蒙特卡洛积分](course/03-03-采样与蒙特卡洛积分.html)|30|[Python](course/03-03-采样与积分实验.py)|
|03.04|[辐射度量与颜色](course/03-04-辐射度量与颜色.html)|28|[Python](course/03-04-辐射度量与颜色实验.py)|
|03.05|[优化、自动微分与矩阵分解](course/03-05-优化自动微分与矩阵分解.html)|45|[Python](course/03-05-优化与自动微分实验.py)|
|04.01|[网格与顶点处理](course/04-01-网格与顶点处理.html)|29|[Python](course/04-01-网格与顶点实验.py)|
|04.02|[裁剪、覆盖与深度](course/04-02-裁剪覆盖与深度.html)|39|[Python](course/04-02-裁剪覆盖与深度实验.py)|
|04.03|[纹理过滤、LOD与抗锯齿](course/04-03-纹理过滤LOD与抗锯齿.html)|30|[Python](course/04-03-纹理过滤实验.py)|
|04.04|[PBR、光照与阴影](course/04-04-PBR光照与阴影.html)|41|[Python](course/04-04-PBR光照与阴影实验.py)|
|04.05|[前向、延迟与后处理](course/04-05-前向延迟与后处理.html)|56|[Python](course/04-05-前向延迟与后处理实验.py)|

## 实验环境

Python 3.10 或更高版本，基础实验使用标准库。第 03 卷第 5 讲的可选实验 13 需安装 PyTorch。保留断言以便自动核对结果。在仓库根目录运行以下命令。

```sh
python -X utf8 course/20卷配套实验.py
python -X utf8 course/01-05-总线与带宽实验.py
python -X utf8 course/02-01-线程调度实验.py
python -X utf8 course/02-02-虚拟内存实验.py
python -X utf8 course/02-03-设备树与HDF实验.py
python -X utf8 course/02-04-锁与内存顺序实验.py
python -X utf8 course/02-05-IPC与DMA实验.py
python -X utf8 course/03-01-向量矩阵实验.py
python -X utf8 course/03-02-相机投影实验.py
python -X utf8 course/03-03-采样与积分实验.py
python -X utf8 course/03-04-辐射度量与颜色实验.py
python -X utf8 course/03-05-优化与自动微分实验.py
python -X utf8 course/04-01-网格与顶点实验.py
python -X utf8 course/04-02-裁剪覆盖与深度实验.py
python -X utf8 course/04-03-纹理过滤实验.py
python -X utf8 course/04-04-PBR光照与阴影实验.py
python -X utf8 course/04-05-前向延迟与后处理实验.py
```

第 01 卷第 3 讲提供 [Vulkan 实验源码](vulkan/) 和 [含 SPIR-V 的工程包](course/01-03-Vulkan实验.zip)。在 vulkan 目录按讲义编译运行。桌面 GPU 验证记录只用于核对数值。第 5 讲提供 [AXI 写通道采样示例](course/01-05-写通道.csv)，可将文本粘入讲义中的采样区重放。

第 02 卷第 2 讲的双进程实验使用临时文件，在子进程中分别执行私有和共享写入。第 3 讲用可重复的失败注入对照设备树匹配、组件就绪和 HDF 服务发布。两讲都可以先在桌面运行，无需开发板。

第 4 讲提供 [C++17 双线程环形队列](course/02-04-双线程环形队列.cpp)。编译命令和三组参考输出见讲义。第 5 讲的 Python 实验使用管道传递控制消息，由另一个进程通过文件映射读取像素。这两个实验可以在桌面运行，均不要求手机或 GPU 驱动开发环境。

第 03 卷第 1 讲的 [法线变换工程](course/03-01-Vulkan法线实验.zip) 包含 C++、GLSL、SPIR-V 和运行记录。可以在 [vulkan/geometry](vulkan/geometry/) 直接阅读源码。第 2 讲接着从相机外参推到像素坐标，比较近平面裁剪、深度和四元数插值。两讲的交互图均可离线使用。

第 03 卷第 3 讲从像素覆盖率推导半球采样与多重重要性采样，附 [Vulkan 半球采样工程](course/03-03-Vulkan半球采样实验.zip) 和 [着色器、主机代码及实测日志](vulkan/sampling/)。第 4 讲从辐射度量进入颜色管理，对照线性光混合和编码值混合，检查色域转换。两讲合计 21 个 Python 实验。

第 03 卷第 5 讲用相机尺度歧义串起自动微分与矩阵分解，对照 OpenHarmony 3D 与 Android Matrix。包含 12 个标准库实验和 1 个可选 PyTorch 交叉验证实验。

第 04 卷前两讲共用一块倾斜的索引网格。第 1 讲完成顶点取值与投影，第 2 讲实现六平面裁剪、共享边覆盖、透视校正与深度测试。第 2 讲脚本追加参数 <code>--ppm</code> 可在当前目录生成两张对照图，请使用没有同名输出的目录。两讲内含 24 个 Python 实验。

第 04 卷第 3、4 讲从纹理足迹走到微表面反射和阴影比较。两份实验脚本追加 <code>--export</code> 即可向空目录导出图像。另附 [纹理采样](course/04-03-tex18.frag) 和 [直接光与阴影](course/04-04-brdf19.frag) 两个独立的 Vulkan 片元着色器，编译方法及绑定约定见讲义。

第 04 卷第 5 讲用相同的双三角形和 BRDF 对照前向、延迟与后处理。Python 实验追加 <code>--export</code> 可在空目录导出八张图。另附 [Vulkan 双子通道工程](course/04-05-Vulkan双子通道实验.zip) 和 [C++、着色器及验证日志](vulkan/subpasses/)。GPU 验证针对附件映射与读回，未测量手机带宽。

## 资料与适用范围

各讲标明所用版本和源文件链接。教学模型中的缓存、带宽、调度和帧时序参数用于复算，手机上的实际配置需结合对应固件与测量。OpenHarmony 开源实现与商品手机实现可能有差异。源码摘录的版权与许可归各上游项目，复用前请查阅相应源文件及项目许可。
