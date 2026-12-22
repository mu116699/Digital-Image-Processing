# Point-Based Graphics（基于点的图形学）逐章精读

> **书目信息**
> Markus Gross 与 Hanspeter Pfister 主编，*Point-Based Graphics*，Morgan Kaufmann / Elsevier，2007 年，ISBN 978-0-12-370604-1（约 525 页，附 CD-ROM）。
> 本书是“点式图形学”领域的第一部系统性专著，作者均为该方向的奠基者（Levoy、Pfister、Zwicker、Pauly、Gross、Kobbelt、Rusinkiewicz、Alexa、Amenta、Pajarola、Ertl 等）。
> 出版方电子版 ISBN：978-0-08-054882-1。

**本文档定位**：按官方章节顺序（已通过 Crossref / Elsevier 的章节 DOI 核对）逐章梳理每章主要内容，并给出每章**核心公式**及其**逐符号详解**。公式的记号以各章沿用文献的标准写法为准；对于我无法逐字核对原书排版的公式，会以“> 注：”提示——请以原书或所引原始论文为准。

## 目录

- [全书结构总览](#全书结构总览)
- [阅读路线与章节关系](#阅读路线与章节关系)
- [第 1 章 引言（Introduction）](#第-1-章-引言introduction)
- [第 2 章 点图形学的早期历史（The Early History of Point-Based Graphics）](#第-2-章-点图形学的早期历史the-early-history-of-point-based-graphics)
- [第 3 章 采集（Acquisition）](#第-3-章-采集acquisition)
- [第 4 章 基础与表示（Foundations and Representations）](#第-4-章-基础与表示foundations-and-representations)
- [第 5 章 数字处理（Digital Processing）](#第-5-章-数字处理digital-processing)
- [第 6 章 渲染（Rendering）](#第-6-章-渲染rendering)
- [第 7 章 基于点的物理动画（Physics-Based Animation）](#第-7-章-基于点的物理动画physics-based-animation)
- [第 8 章 精选专题（Selected Topics）](#第-8-章-精选专题selected-topics)
- [附录 A 公式速查表（按符号）](#附录-a-公式速查表按符号)
- [附录 B 符号表与术语表](#附录-b-符号表与术语表)
- [附录 C 延伸阅读](#附录-c-延伸阅读)
- [说明与免责声明](#说明与免责声明)

## 全书结构总览

| 章 | 英文标题 | 页码 | 主要作者 | 主题一句话 |
|---|---|---|---|---|
| 1 | INTRODUCTION | 1–7 | Gross, Pfister | 为什么用“点”作为图形图元、全书主题 |
| 2 | THE EARLY HISTORY OF POINT-BASED GRAPHICS | 8–16 | Levoy | 1983–2004 点式图形学的历史脉络 |
| 3 | ACQUISITION | 18–93 | Rusinkiewicz, Weyrich, Matusik, Sadlo, Peikert, Pfister | 距离扫描与外观（BRDF）采集 |
| 4 | FOUNDATIONS AND REPRESENTATIONS | 94–184 | Amenta, Wu, Pauly, Guennebaud, Paulin, Alexa, Kobbelt, Pajarola, Barthe | 采样理论、MLS、空间结构与多分辨率表示 |
| 5 | DIGITAL PROCESSING | 186–244 | Weyrich, Zwicker, Pauly, Gross, Wicke, Kobbelt | 点云上的滤波、重采样、布尔、纹理、变形 |
| 6 | RENDERING | 246–339 | Zwicker, Kobbelt, Adamson, Dachsbacher, Botsch, Adams, Wand, Stamminger | 表面泼溅 / EWA、光照、阴影、透明、GPU |
| 7 | PHYSICS-BASED ANIMATION | 340–387 | Müller-Fischer, Pauly, Gross, Keiser, Wicke | 粒子、SPH 流体、无网格变形仿真 |
| 8 | SELECTED TOPICS | 388–474 | Würmlin, Kalaiah, Reina, Ertl, Gross, Varshney, Klein, Christensen | 层次点集、点式体绘制、压缩、流体、可视化、Pointshop3D |

（书末还有 BIBLIOGRAPHY 第 475–514 页、Index 第 515–525 页；另有 Foreword（Turner Whitted 撰）与 Editors 简介。）

## 阅读路线与章节关系

全书是一条“**采集 → 表示 → 处理 → 渲染 → 仿真 → 专题**”的链条：

```
第 2 章（历史）       第 3 章（采集：几何 + 外观）
                              │
                              ▼
                  第 4 章（数学基础：MLS、层次结构）
                       │                 │
                       ▼                 ▼
              第 5 章（数字处理）   第 6 章（渲染：splatting）
                       │                 │
                       └───────┬─────────┘
                               ▼
                  第 7 章（物理动画：SPH / 无网格）
                               │
                               ▼
                  第 8 章（专题：LOD、体绘制、压缩、应用）
```

- **只想快速了解思想**：第 1 章 + 第 2 章 + 第 6 章（6.2、6.5 节）。
- **做几何处理/重建**：第 3 章（3.2）、第 4 章（4.1–4.7）、第 5 章。
- **做渲染/引擎**：第 4 章（4.4、4.5）、第 6 章、第 8 章（8.1、8.2）。
- **做仿真**：第 7 章 + 第 8 章（8.4）。
- **做扫描/数字化**：第 3 章 + 第 5 章。

贯穿全书的中心问题只有一个：**“点”既是离散采样，又是渲染图元；如何在这两种身份之间自洽地定义曲面、重建信号、做处理与物理？** 各章分别从不同角度回答它。

## 第 1 章 引言（Introduction）

### 1.1 为什么以"点"作为渲染图元

传统的计算机图形学流水线以多边形网格为基本图元：曲面被离散成三角形，随后经过顶点变换、光栅化与逐像素着色。这一范式在数据规模可控、拓扑规整时十分有效，但面对三维扫描与 3D 摄影产生的海量、无拓扑、带噪声的采样数据时，问题随之显现——网格重建耗时长、容易丢失细节，而扫描数据本身却天然是"点"的集合。

以点作为基本图元的思想可追溯到 Levoy 与 Whitted 在 1985 年发表的《The Use of Points as a Display Primitive》：他们提出可以把离散采样点直接作为屏幕空间的显示图元，而无需先构造连续的曲面表示。随后 Westover 在 1990 年提出"splatting"，将每个采样点视为一个在屏幕空间中具有有限支撑（footprint）的核函数，通过有序混合完成体积数据的直接绘制，这为"以核函数替代多边形"奠定了数学基础。

2000 年，Pfister 等人提出"surfels"（表面元素，surface elements），把每个点扩展为带有位置、法向、半径与颜色的小面片，并在屏幕空间用方差矩阵描述其投影足迹，从而以统一的点集表示曲面，实现了与分辨率无关的高质量点绘制。这一工作使"点图形学"从一种绘制技巧上升为一种完整的表示与处理范式，也为 2007 年由 Gross 与 Pfister 主编的专著《Point-Based Graphics》作了直接铺垫：点既是数据的存储格式，也是重建与渲染的载体。

> 注：本章对 1985 年论文标题与 Westover 1990 年工作的概括基于公开文献，书中的具体措辞以原书为准。

### 1.2 本书的核心主题

本书围绕"从采集到显示"的完整链路组织内容，可归纳为五个主题。**采集（acquisition）**既包括以激光测距、结构光为代表的距离扫描（range scanning），也包括同时获取几何与颜色的外观采集，即所谓 3D 摄影（3D photography）。**表示（representation）**涵盖 surfels、点采样曲面（point-sampled surfaces）、面向层次细节的 QSplat 结构，以及"带法向与半径的点"等变体，其共同点是不依赖全局拓扑、便于流式处理。**处理（processing）**讨论移动最小二乘（MLS）曲面拟合、滤波与降噪、布尔运算、纹理映射与细分（subdivision）等几何操作如何在点集上实现。**渲染（rendering）**则包括前向 splatting / warping、由后向前的排序混合、EWA splatting 以及延迟着色（deferred shading）。**基于物理的动画（physics-based animation）**引入光滑粒子流体力学（SPH）与基于 MLS 的形状匹配（shape matching）等无网格方法，说明点集同样适合做动力学仿真。此外，书中还涉及自适应采样、GPU 加速与 Pointshop3D 等专题。

本书的结构大体遵循上述主题顺序，并配有若干综述与展望章节。书中的许多内容来自作者团队在 2002 至 2004 年间于 SIGGRAPH 与 Eurographics 上开设的一系列点图形学教程，因此概念与实现之间有较强的连贯性。

> 注：书中具体章节的编号与收编年份以原书目录为准；教程年份为公开会议记录。

### 1.3 图像空间与物体空间：两种视角

点图形学中一个贯穿全书的问题是：采样究竟定义在物体空间还是图像空间？物体空间（object space）中的点是三维曲面上的样本，携带位置 $\mathbf{p}_i$、法向 $\mathbf{n}_i$ 与半径 $r_i$；图像空间（image space）中的"点"则是投影到屏幕上的核函数足迹。二者的转换关系可写为

$$
\mathbf{x}_i = \Pi(\mathbf{p}_i), \qquad V_i = \mathbf{J}_i \mathbf{W}_i \, r_i^2 \mathbf{I} \, \mathbf{W}_i^{\mathsf{T}} \mathbf{J}_i^{\mathsf{T}}
$$

- $\mathbf{p}_i$：第 $i$ 个点在物体空间中的三维位置；
- $\Pi$：从物体空间到屏幕空间的投影变换；
- $\mathbf{x}_i$：该点在屏幕空间（图像空间）中的位置，$\mathbf{x}_i = \Pi(\mathbf{p}_i)$；
- $r_i$：该点在物体空间中的支撑半径（surfel 半径）；
- $\mathbf{W}_i$：从物体空间到相机空间（裁剪空间之前）的变换矩阵，其线性部分记作 $\mathbf{W}_i$；
- $\mathbf{J}_i$：投影在 $\mathbf{x}_i$ 处的雅可比矩阵，描述局部坐标变换（含透视缩放）；
- $\mathbf{I}$：单位矩阵；乘积 $\mathbf{W}_i \mathbf{W}_i^{\mathsf{T}}$ 描述各向同性圆盘经相似性变换后的形状；
- $V_i$：屏幕空间中的 $2\times 2$ 协方差矩阵，刻画 splat 的椭圆足迹与其朝向；
- 公式的作用：把物体空间的"圆盘核"经投影近似为图像空间的"椭圆高斯"，即 EWA 重采样的核心近似。

这一"物体空间定义、图像空间绘制"的分工解释了为什么点图形学能摆脱网格拓扑：点的支撑在物体空间中定义，而屏幕上的足迹由投影雅可比自动决定，天然适应不同的视点与分辨率。

### 1.4 EWA 与重采样视角

从信号处理角度，点绘制可被理解为一次重采样（resampling）过程：物体空间中的连续信号 $L$ 被采样为点集 $\{(L_i, \mathbf{p}_i)\}$，渲染时再以重构核将离散样本重建为连续函数。EWA（elliptical weighted average）滤波器给出了一种在屏幕空间近似该重采样的方式：

$$
L(\mathbf{x}) \approx \sum_i w_i \, G_{V_i}(\mathbf{x} - \mathbf{m}_i), \qquad
G_{V_i}(\mathbf{x}) = \frac{1}{2\pi\sqrt{\det V_i}} \exp\!\left(-\tfrac{1}{2}\mathbf{x}^{\mathsf{T}} V_i^{-1} \mathbf{x}\right)
$$

- $L(\mathbf{x})$：屏幕空间位置 $\mathbf{x}$ 处的重建颜色（或辐射度）；
- $L_i$：第 $i$ 个样本在物体空间中的值（颜色）；
- $\mathbf{m}_i$：该样本投影到屏幕空间后的中心；
- $V_i$：上一节定义的屏幕空间协方差矩阵，决定高斯核的宽度与朝向；
- $G_{V_i}$：以 $V_i$ 为协方差矩阵的二维高斯核，其归一化因子保证积分为 1；
- $w_i$：样本权重，在重采样公式中由各向异性滤波的雅可比与核矩阵共同决定，用于校正采样密度与足迹大小。

若从连续形式出发，屏幕上的重建可写为对物体空间采样点集求和

$$
L(x) = \sum_i w_i \, G_{V_i}(x - m_i), \qquad
w_i = L_i \, \frac{r_i^2}{r_M^2} \, \sqrt{\frac{\det M_i}{\det V_i}}
$$

- $L_i$：样本在物体空间中的颜色值；
- $r_i$ 与 $r_M$：分别为样本的支撑半径与参考半径，比值补偿采样密度差异；
- $M_i$：重构核在样本处的矩阵形式，$V_i$ 为屏幕协方差；
- 公式的作用：把重采样积分中的雅可比与核矩阵归并为可逐点计算的权重 $w_i$。

> 注：上式说明的是各向异性滤波权重的一般结构；书中权重表达式涉及投影雅可比 $\mathbf{J}_i$、变换 $\mathbf{W}_i$ 与核矩阵 $\mathbf{M}_i$ 的具体组合，精确记号请以原书或 Zwicker 等人的原始论文为准。

这一视角的要点有三：其一，绘制等价于"以核函数加权求和"；其二，足迹 $V_i$ 的大小与形状决定了抗锯齿与细节保留的平衡；其三，多分辨率表示可以通过改变 $r_i$ 自动获得，无需重建网格。

### 1.5 本章小结

本章说明了以点作为渲染图元的动因：扫描与 3D 摄影数据天然是点集，网格重建代价高且易丢细节。围绕采集、表示、处理、渲染与物理动画五个主题，本书把点集提升为一种与拓扑无关的完整表示范式；而"物体空间定义、图像空间绘制"的 EWA 重采样视角，则把 splatting 统一到信号重建的框架之下。

## 第 2 章 点图形学的早期历史（The Early History of Point-Based Graphics）

### 2.1 前史：粒子系统与体积绘制

点图形学的源头可以追溯到两条独立的脉络。其一是 1983 年 Reeves 提出的粒子系统（particle systems），用大量带有生命周期与随机属性的点来模拟火焰、烟雾等模糊现象——这里点不是几何表面的采样，而是物理现象的离散载体。其二是 1990 年 Westover 的 splatting：他把体积数据中的每个采样点投影为屏幕空间的一个核函数足迹，按由后向前或由前向后的顺序累积，从而直接绘制体积数据而不必构造多边形。这两条脉络共同确立了"以核函数代替多边形"的基本思路。

> 注：Reeves 1983 与 Westover 1990 的年份为公开文献所载；书中对其定位的表述以原书为准。

### 2.2 从显示图元到表面元素

1985 年 Levoy 与 Whitted 的《The Use of Points as a Display Primitive》首次明确提出：点本身即可作为屏幕空间的显示图元，无需先重建连续曲面。1998 年 Grossman 与 Dally 进一步研究"点采样曲面"（points sampled surfaces）的绘制，指出当采样密度足够时，点集可逼近光滑曲面。2000 年 Pfister 等人提出 surfels，把每个点扩展为带法向、半径与颜色的面片，并用屏幕空间协方差矩阵 $V_i$ 描述其投影足迹，使点绘制在质量上可与三角形光栅化相比拟。同年，Rusinkiewicz 与 Levoy 提出 QSplat，用八叉树组织大规模点模型，并为每个节点存储包围球，通过视锥与屏幕误差进行层次剔除与自适应细化，从而实时绘制数百万点的模型。

> 注：QSplat 的八叉树与包围球剔除细节为公开论文所述；书中是否给出相同的层次参数，以原书为准。

### 2.3 表面 splatting 与 EWA splatting

2001 年 Zwicker 等人提出表面 splatting（surface splatting）与 EWA splatting，为点绘制提供了严格的信号处理框架。其核心是把物体空间的圆盘核经投影近似为图像空间的椭圆高斯：

$$
V_i = \mathbf{J}_i \mathbf{W}_i \, r_i^2 \mathbf{I} \, \mathbf{W}_i^{\mathsf{T}} \mathbf{J}_i^{\mathsf{T}}
$$

- $\mathbf{W}_i$：物体空间到相机空间的线性变换；
- $\mathbf{J}_i$：投影在样本处的雅可比矩阵；
- $r_i$：样本在物体空间中的支撑半径；
- $\mathbf{I}$：二维单位矩阵（各向同性圆盘）；
- $V_i$：屏幕空间 $2\times 2$ 协方差矩阵，刻画椭圆足迹的宽度、长宽比与朝向；
- 公式的作用：把"圆盘 → 屏幕椭圆"的变换写成矩阵乘积，使足迹计算只需一次矩阵乘法。

屏幕空间的 splat 核定义为

$$
G_{V_i}(\mathbf{x}) = \frac{1}{2\pi\sqrt{\det V_i}} \exp\!\left(-\frac{1}{2}\mathbf{x}^{\mathsf{T}} V_i^{-1} \mathbf{x}\right)
$$

- $\mathbf{x}$：屏幕空间中的偏移向量（相对于 splat 中心）；
- $V_i$：上述协方差矩阵；
- $\det V_i$：协方差的行列式，归一化因子保证核的积分为 1；
- $G_{V_i}$：以 $V_i$ 为协方差的高斯核，其等高线为椭圆。

最终的屏幕重建为加权求和

$$
L(\mathbf{x}) = \sum_i w_i \, G_{V_i}(\mathbf{x} - \mathbf{m}_i)
$$

- $L(\mathbf{x})$：屏幕位置 $\mathbf{x}$ 处的重建值；
- $\mathbf{m}_i$：第 $i$ 个样本投影到屏幕后的中心；
- $w_i$：样本权重，由重采样公式给出，用于校正采样密度与核足迹；
- 公式的作用：把离散样本合成为连续图像，是 splatting 的直接实现形式。

权重 $w_i$ 的来源是重采样积分。设物体空间连续函数为 $L$，采样点为 $L_i = L(\mathbf{p}_i)$，则屏幕上的重建可写成

$$
L(x) = \sum_i L_i \, \frac{r_i^2}{\det V_i^{1/2}} \, G_{\mathbf{M}}(x - m_i) \, \Delta V_i
$$

> 注：其中 $\Delta V_i$ 为样本对应的物体空间面积元，$\mathbf{M}$ 为重构核矩阵，$r_i$ 为支撑半径；书中权重 $w_i$ 以矩阵表达式给出（涉及投影雅可比 $\mathbf{J}_i$、变换 $\mathbf{W}_i$ 与核矩阵 $\mathbf{M}$），此处保留结构，精确记号请以 Zwicker 等人的原始论文或原书为准。

这一框架的意义在于：它把"点的半径"与"屏幕足迹"通过投影雅可比显式联系起来，使得点集能够自动适应视距变化，并以解析形式完成抗锯齿。

### 2.4 点集几何处理与实时绘制

2000 年代初，研究重点从"如何画点"扩展到"如何在点集上做几何运算"。Kobbelt 与 Botsch 在 2004 年前后系统研究了点采样曲面的处理，包括 MLS 投影、点集滤波与重采样；Amenta 与 Kolluri 在 2001 年提出基于 Voronoi 图的曲面重建方法，为从不带法向的点集恢复曲面提供了理论工具；Alexa 等人提出点集曲面（point-set surfaces）的概念，用移动最小二乘定义隐式曲面，使点集具备了可微的几何定义。Pauly 在 2002 年的扫描渲染工作中，把 MLS 投影与自适应 splat 半径结合，用于处理带噪声的扫描数据；Ohtake 等人在 2003 年提出基于点的多分辨率表示与重建方法，进一步推动了这一方向。

> 注：上述各工作的具体年份与贡献以公开论文为准；书中对它们的归类方式（如归入"处理"还是"表示"）可能与本章叙述略有差异。

### 2.5 层次绘制与实时渲染

QSplat 的八叉树结构值得单独说明其直观思想：它把整幅点模型递归地划分为八个子区域，每个节点记录该区域内所有点的包围球（bounding sphere）与平均属性（位置、法向、半径、颜色）。绘制时从根节点开始，用包围球的投影大小与预设的屏幕误差阈值比较：若节点投影足够小，就直接用该节点的代表点画一个 splat；否则继续细分到子节点。这样，远离视点的部分自动由粗粒度 splat 覆盖，近处则继续细化，从而在有限预算内实现逐级细节（LOD）。包围球还提供了快速视锥剔除（frustum culling）的依据——球体完全在视锥外即可整节点丢弃。这一"层次组织 + 屏幕误差控制"的思路后来被广泛沿用，也是点图形学能在实时应用中落地的关键。

在实时渲染方面，Zwicker 等人的 EWA splatting 提供了由前向后或由后向前的顺序混合；随后研究者又引入了延迟着色（deferred shading）与 GPU 加速实现，把屏幕空间的足迹计算移到片元阶段，使每帧可处理的点数大幅提升。与此同时，表面 splatting 中的可见性问题（前后重叠时的遮挡判断）促使人们研究逐点深度排序与近似可见性算法，这些内容构成了后续各章渲染部分的基础。

### 2.6 里程碑时间线

| 年份 | 工作 | 主要贡献 |
| --- | --- | --- |
| 1983 | Reeves，粒子系统 | 以大量点模拟模糊现象 |
| 1985 | Levoy & Whitted | 点作为屏幕空间显示图元 |
| 1990 | Westover，splatting | 核函数足迹与体积直接绘制 |
| 1998 | Grossman & Dally | 点采样曲面的绘制 |
| 2000 | Pfister 等，surfels | 带法向/半径的点面片与屏幕协方差 |
| 2000 | Rusinkiewicz & Levoy，QSplat | 八叉树与包围球层次剔除 |
| 2001 | Zwicker 等，EWA splatting | 协方差足迹与重采样框架 |
| 2001 | Amenta & Kolluri | 基于 Voronoi 的曲面重建 |
| 2002 | Pauly | 扫描数据的点渲染 |
| 2003 | Ohtake 等 | 基于点的多分辨率表示 |
| 2004 | Kobbelt & Botsch | 点采样曲面的处理 |

### 2.7 本章小结

早期历史显示，点图形学并非单一技术的发明，而是粒子系统、体积 splatting 与点采样曲面三条脉络汇合的结果：Levoy 与 Whitted 确立了"点即图元"，Westover 引入了核函数足迹，Pfister 等人的 surfels 把点扩展为带半径与协方差的面片，Zwicker 等人的 EWA splatting 则以重采样理论统一了足迹计算与抗锯齿，QSplat 与 MLS 相关工作则分别解决了大规模层次绘制与点集几何处理的问题。

## 第 3 章 采集（Acquisition）

> 章节信息：第 3 章 *Acquisition*（第 18–93 页），作者 Szymon Rusinkiewicz、Tim Weyrich、Wojciech Matusik、Filip Sadlo、Ronald Peikert、Hanspeter Pfister。

本章回答"点从哪里来"。点式图形的数据有两个来源：**几何**与**外观**。前者来自距离扫描（range scanning），后者来自反射特性采集（appearance acquisition）。本章后半部分还延伸到点集上的高层次测量，如流场/拓扑分析。

### 3.1 为什么直接采集点

传统建模把扫描数据先三角化为网格；点式方法则直接以**点样本**（采样点 + 法向 + 半径等属性）存储与渲染。这样做的理由：

1. **避免网格化瓶颈**：扫描得到的点云动辄数千万至数十亿点，网格化（重建、简化、拓扑维护）代价高且易产生错误。
2. **多分辨率友好**：点集可以按空间位置或重要性直接层次化（QSplat、八叉树）。
3. **采集与渲染的表示一致**：传感器输出的就是离散采样点，无需中间网格。
4. **外观可与几何逐点绑定**：每个点可以携带 BRDF 参数、颜色、法向等。

### 3.2 距离扫描（Range Scanning）

#### 3.2.1 扫描仪类别

| 类型 | 原理 | 特点 |
|---|---|---|
| 结构光 / 激光三角 | 投射光条纹或激光，三角测量 | 精度高、单视角、需对齐 |
| 飞行时间（ToF） | 测量光脉冲往返时间 | 范围大、精度较低 |
| 时空立体（spacetime stereo） | 结构光 + 运动视频 | 速度快 |
| 双目 / 多视图立体 | 被动视觉、立体匹配 | 成本低、对纹理敏感 |

扫描输出通常是一个**深度图像**（depth image / range image）：每个像素给出沿视线的深度 $z$，从而得到三维点 $\mathbf{p} = z \cdot \mathbf{K}^{-1} \tilde{\mathbf{u}}$。这里 $\mathbf{K}$ 是相机内参矩阵，$\tilde{\mathbf{u}} = (u, v, 1)^T$ 是齐次像素坐标。

#### 3.2.2 扫描的误差与伪影

- **深度量化误差**：硬件分辨率限制。
- **边缘/遮挡混合像素（flying pixels）**：一个像素内同时含前后两个表面，产生中间深度的错误点。
- **镜面与半透明**：镜面反射导致深度丢失或错误。
- **配准误差**：多视角对齐误差会在表面间造成重影。

处理手段：基于法向与邻域的点云去噪、marching-cubes 前的中值滤波、活度掩码（各扫描之间自动剔除相互遮挡的不可靠点）。

#### 3.2.3 多视角配准（Registration）

用 ICP（Iterative Closest Point）把各扫描对齐到同一坐标系。ICP 的目标函数：

$$
E(\mathbf{R}, \mathbf{t}) = \sum_{i=1}^{N} \left\| \mathbf{R}\,\mathbf{a}_i + \mathbf{t} - \mathbf{b}_i \right\|^2
$$

- $\mathbf{a}_i$：待配准扫描中的点；$\mathbf{b}_i$：参考模型上离 $\mathbf{a}_i$ 最近的点；$\mathbf{R}$ 为旋转矩阵，$\mathbf{t}$ 为平移向量。
- 给定当前对应关系，最优 $(\mathbf{R}, \mathbf{t})$ 由奇异值分解（SVD）在闭式中求得；对应关系由最近点搜索重新计算，二者迭代交替。
- 变体：点到面（point-to-plane）度量 $\sum_i ((\mathbf{R}\mathbf{a}_i + \mathbf{t} - \mathbf{b}_i)\cdot \mathbf{n}_i)^2$，收敛更快；局部权重与鲁棒核用于抑制离群点。

#### 3.2.4 从深度图到点云与法向估计

由深度图生成的初始点云是**无序**的。法向的经典做法是拟合局部平面，即 PCA（主成分分析）：

给定点 $\mathbf{p}$，其 $k$ 个最近邻 $\{\mathbf{p}_1,\dots,\mathbf{p}_k\}$，先算质心 $\bar{\mathbf{p}} = \frac{1}{k}\sum_j \mathbf{p}_j$，再对协方差矩阵

$$
\mathbf{C} = \sum_{j=1}^{k} (\mathbf{p}_j - \bar{\mathbf{p}})(\mathbf{p}_j - \bar{\mathbf{p}})^T
$$

做特征分解 $\mathbf{C}\mathbf{v}_i = \lambda_i \mathbf{v}_i$，取最小特征值对应的特征向量作为法向 $\mathbf{n} = \mathbf{v}_{\min}$。符号（朝向）由视点或距离图的连续性统一。

对一个平面，三个特征值满足 $\lambda_1 \ge \lambda_2 \gg \lambda_3 \approx 0$；对尖锐特征，小邻域会平滑掉棱角，需要更细的分层策略。

> 注：本书第 3、4 章都讨论了从点集估计法向与几何量；上面的 PCA 形式是标准教材表述。

#### 3.2.5 深度图与点云的对齐与合并

对每幅扫描，把点变换到全局坐标系，然后统一重采样（通常以单层网格体素为单位做"表面单元"的合并）。在点式方案中，最常用的合并结构是自顶向下的空间划分（八叉树、k-d 树，见第 4 章）。

> 注：第 3 章对具体合并算法的叙述以扫描流程为主，详细的数据结构见第 4 章的层次化表示。

#### 3.2.6 扫描数据的真实案例

- **数字米开朗基罗（Digital Michelangelo）**：用结构光激光扫描大卫雕像，产生约 20 亿个采样点级别的数据，是点式渲染/压缩的驱动项目之一。
- **Q-Splat**：把大型扫描模型（如 3 亿三角形的斯坦福模型）以层次点集表示，实现交互显示。
- 带颜色的距离扫描虽能记录表面颜色，但颜色中已“烘焙”了拍摄时的光照，不利于换光照下的真实感渲染——这正是 3.3 节外观采集要解决的问题。

### 3.3 外观采集（Appearance Acquisition）

#### 3.3.1 采集什么：反射函数

外观采集的目标是获取表面的**反射函数**，典型为双向反射分布函数（BRDF）：

$$
f_r(\omega_i, \omega_o) = \frac{dL_o(\mathbf{x}, \omega_o)}{dE(\mathbf{x}, \omega_i)}
$$

- $\omega_i$：入射方向（通常指向光源），$\omega_o$：出射方向（指向观察者）。
- 即"给定方向入射辐照度变化引起的出射辐亮度变化"。注意这里 $\omega_i$ 指从点指向光源的方向，接受光的半球称为 $\Omega_i$。
- 常见参数化：半角 $\theta_h$ 与差角 $\theta_d$（half-angle / difference angle），用 Rusinkiewicz 的 half-vector 参数化能更好地表达高光。

采集得到的多视角多光照图像再以**点**为单位重投影：点 $\mathbf{p}$ 的 BRDF 系数从不同相机、不同光源下的颜色样本中拟合。

#### 3.3.2 亮度归一化与相对 BRDF

测量前需归一化亮度。用镜子（或参考漫反射板）测量得到的图像除以参照，得到只与表面有关的相对 BRDF 值。随后用基函数做低维拟合，例如圆盘正交基：

$$
f_r(\theta_h, \theta_d) = \sum_{k=0}^{K} \mu_k(\theta_h)\, \psi_k(\theta_d)
$$

- $\theta_h = \arccos(\mathbf{h}\cdot \mathbf{n})$ 为半角，$\mathbf{h} = (\omega_i + \omega_o)/\|\omega_i + \omega_o\|$；$\theta_d$ 为入射与出射方向的差角（例如 $\cos\theta_d = \omega_i \cdot \omega_o$）。
- $\mu_k$：采样的基函数系数；$\psi_k$：固定的基（如 $(\cos\theta_h)^k$ 型基或修改型基）。
- 这种**分离式参数化**把 4 维 BRDF 降到 2 个角度，利于采集稀疏化与压缩。

#### 3.3.3 采集装置

- **密集半球机位**：如"球面视点阵列"，用多台相机或移动相机绕物体采样。
- **LED 球 / 光源阵列**：固定相机，依次点亮不同方向的光源。
- **点光照 / 可编程光源**：LED 球（LED sphere）或光纤端点提供近似点光源，配准后得到 $\omega_i$。
- **数据量**：每个点可存几十到几百个基系数，需压缩存储。

#### 3.3.4 外观与几何的绑定

先对物体做距离扫描得到几何与法向，再做光照采集；把每个点的 BRDF 参数与位置/法向一起存入点云属性。渲染时用这些值（连同阴影、环境光遮蔽）合成图像，从而在重新打光时呈现真实材质。

### 3.4 点集上的高层次测量：流场与拓扑

本章作者中的 Sadlo、Peikert 把基于点的技术用于**向量场/流场**的采集与可视化分析：

1. 流场采样：在点集上通过流线（streamline）积分得到沿轨迹的样本点，再基于这些点构造局部张量/速度场。
2. 拓扑提取：从沿流线采样的点集出发，识别涡核（vortex cores）、临界点（critical points）与分离线（separation lines）等流场拓扑特征。这类分析依赖点集上插值出的连续向量场（例如用 SPH 型核插值，见第 7 章）。

> 注：这一小节属于第 3 章较独立的部分，本书对它的展开以可视化应用为主；这里的核心公式是流线的积分方程：
> $$\frac{d\mathbf{x}}{dt} = \mathbf{v}(\mathbf{x}), \quad \mathbf{x}(0)=\mathbf{x}_0$$
> 其中 $\mathbf{v}$ 是速度场，数值积分用 Euler 或 Runge–Kutta 方法；沿积分得到的样本点可以构造局部的流形分析。

### 3.5 采集到表示的总结

| 阶段 | 输出 | 关键问题 |
|---|---|---|
| 单视角扫描 | 深度图 / 带法向点 | 噪声、边缘混合 |
| 多视角配准 | 全局点云 | ICP 精度、重叠区融合 |
| 合并与重采样 | 层次化点集 / surfel 集合 | 无孔、无过度重叠、密度均衡 |
| 外观采集 | 每点 BRDF 参数 / 基函数系数 | 低维参数化、压缩 |
| 分析/可视化 | 流线、拓扑结构 | 点集上的向量场插值 |

### 3.6 本章小结
采集是点式图形学的"入口"。本章强调三点：**(1) 扫描数据天然是点**，应当直接以点集表示，而非强行网格化；**(2) 外观是点的重要属性**，必须与几何一起采集、以低维 BRDF 参数化存储；**(3) 配准与法向估计**是所有后续几何处理的基础。第 4 章的表示与重建、第 5 章的处理算法、第 6 章的渲染都建立在这些采集结果之上。

## 第 4 章 基础与表示（Foundations and Representations）

> 章节信息：第 4 章 *Foundations and Representations*（第 94–184 页），作者 Nina Amenta、Jianhua Wu、Mark Pauly、Gaël Guennebaud、Mathias Paulin、Marc Alexa、Leif Kobbelt、Renato Pajarola、Loïc Barthe。

本章给出点式图形的**数学基础**（采样、重构、密度、插值与近似）与**数据结构**（空间划分、层次化表示、多分辨率）。核心问题是：一堆散乱点如何"定义"一个光滑曲面，并且能以可控的质量被重建、查询与渲染。

### 4.1 采样理论与点云连续性

#### 4.1.1 采样与重构的两个方向

- **向下**：从连续曲面采样得到点集（采样过程，如均匀随机采样、最远点采样、泊松盘采样）。
- **向上**：从点集**重构**连续函数/曲面（reconstruction）。

二者的基本关系是采样定理的推广：若曲面 $S$ 被充分稠密地采样（采样间距不大于特征尺寸），则存在某种重构算子可在误差 ε 内恢复 $S$。

#### 4.1.2 法向与局部几何

点云的基本属性是位置 $\mathbf{p}_i$ 与法向 $\mathbf{n}_i$（有时还有半径 $r_i$、颜色等）。法向的意义：

1. 定义局部切平面（切空间 $\mathbf{n}_i^\perp$）；
2. 使表面元（surfel）有朝向，从而在渲染时做**背面剔除**与正交投影；
3. 定义有符号距离、隐含函数等。

法向估计的标准方法即第 3 章的 PCA：取 $k$ 近邻的协方差最小特征向量。邻域大小是关键参数——太小对噪声敏感，太大则平滑掉细节。

#### 4.1.3 密度的定义

点集没有网格的连通性，"密度"只能从邻域统计中定义。常用的局部密度估计是**核密度估计**（KDE）：

$$
\hat{\rho}(\mathbf{x}) = \sum_{i=1}^{N} w_i \, K\!\left(\frac{\mathbf{x} - \mathbf{p}_i}{h}\right)
$$

- $\mathbf{x}$：查询点；$N$：样本总数；$w_i$：样本权重（可理解为点携带的面积）；$K$：归一化核（如三维高斯 $K(\mathbf{u}) = (2\pi)^{-3/2} e^{-\|\mathbf{u}\|^2/2}$）；$h$：带宽/核半径。
- 核函数满足 $\int K(\mathbf{u})\,d\mathbf{u} = 1$，于是 $\int \hat{\rho}\,d\mathbf{x} = \sum_i w_i$ 等于总面积。
- 若点被当作面积 $A_i$ 的小片，则可令 $w_i = A_i$，使 $\hat{\rho}$ 在理想分布下近似等于 1。

对表面采样，常用的是**表面面积密度**：局部面积与点数之比。若在面积 $A$ 内有 $n$ 个点，则平均每点覆盖面积为 $A/n$。

### 4.2 从样本到曲面：无网格的重构

#### 4.2.1 隐式重构（implicit surface reconstruction）

用点集定义标量场 $f(\mathbf{x})$，然后提取等值面 $f(\mathbf{x}) = 0$。典型选择：

- **有符号距离函数**（SDF）：$f$ 在物体外部为正、内部为负。
- **径向基函数**（RBF）插值：$f(\mathbf{x}) = \sum_i \alpha_i \phi(\|\mathbf{x} - \mathbf{p}_i\|) + P(\mathbf{x})$，解线性方程组求系数 $\alpha_i$。
- **移动最小二乘（MLS）隐含函数**：见第 4.3 节，是点式图形的核心。

#### 4.2.2 MLS 隐含曲面

Guennebaud、Barthe 等在本书中系统讨论了 MLS 的隐含形式（implicit MLS）：

$$
f(\mathbf{x}) = \sum_{i=1}^{N} \theta\!\left(\|\mathbf{x} - \mathbf{p}_i\|\right) \left(\mathbf{n}_i \cdot (\mathbf{x} - \mathbf{p}_i)\right)
$$

- $\mathbf{n}_i$：点 $i$ 的法向；$\theta(r)$：权重函数（递减），常用 $ \theta(r) = (1 - r^2/h^2)^4$ 或高斯权重。
- 每一项 $\mathbf{n}_i \cdot (\mathbf{x} - \mathbf{p}_i)$ 是点 $i$ 的切平面到 $x$ 的**有符号距离**。$f(\mathbf{x}) = 0$ 的零等值面即为重建曲面；全体样本的加权平均使零集平滑穿过点集。
- 点云须有**定向法向**（法向朝向一致），否则 $f$ 会出现符号冲突。
- 这一形式可看作：对每个样本的切平面做加权平均，从而得到隐式函数，无需先构造网格。

> 注：在 Guennebaud & Barthe 的"robust implicit MLS"中，对权重加入法向一致性约束；本书在第 4.2 节（多分辨率）与第 5 章中会再次出现。

#### 4.2.3 MLS 曲面（参数/投影形式）

Levin 的移动最小二乘曲面把重构定义为"局部参考平面 + 偏移"：

在点 $\mathbf{x}$ 附近找一个参考平面（中心 $\mathbf{q}$ 与法向 $\mathbf{n}$），使加权能量最小：

$$
E(\mathbf{q}, \mathbf{n}) = \sum_{i} \theta(\|\mathbf{p}_i - \mathbf{q}\|)\, \left(\mathbf{n} \cdot (\mathbf{p}_i - \mathbf{q})\right)^2
$$

- $\mathbf{q}$：局部平面上的点；$\mathbf{n}$：平面法向；$\theta$：权重。
- 该问题在 $(\mathbf{q}, \mathbf{n})$ 上求解，$\mathbf{q}$ 是使 $\mathbf{n}$ 方向加权距离平方最小的点（对固定 $\mathbf{n}$，$\mathbf{q}$ 是样本在平面上的加权投影的均值）。
- 然后在该平面上拟合一个局部多项式（常为二次），曲面即该多项式在局部坐标系下的图像。移动最小二乘曲面可看成从一个采样点出发的投影算子：对任意 $\mathbf{x}$，把 $\mathbf{x}$ 投影到这个局部曲面，得到 $P(\mathbf{x})$。

#### 4.2.4 局部多项式拟合

在局部坐标系下拟合二次曲面 $y = \beta_0 + \beta_1 x + \beta_2 z + \beta_3 x^2 + \beta_4 xz + \beta_5 z^2$。系数由加权最小二乘求：

$$
\boldsymbol{\beta} = \arg\min_{\beta} \sum_i \theta(\|\mathbf{p}_i - \mathbf{q}\|) \left( f_\beta(\mathbf{p}_i) - y_i \right)^2, \qquad \boldsymbol{\beta} = [\beta_0, \dots, \beta_5]^T
$$

- $y_i$：样本点到局部平面（切平面）的高度；$(x_i, z_i)$ 为其在平面内的坐标；$f_\beta$ 为二次多项式。
- 二次项让 MLS 曲面能贴合弯曲表面，而不只是平面。

### 4.3 局部插值函数

对给定的查询点 $\mathbf{x}$，用邻域样本加权重建某个函数（如颜色、隐式值）。基本形式：

$$
\hat{f}(\mathbf{x}) = \frac{\sum_{i} \theta(\|\mathbf{x} - \mathbf{p}_i\|)\, f_i}{\sum_{i} \theta(\|\mathbf{x} - \mathbf{p}_i\|)}
$$

- $f_i$：样本值，$\theta$：权重函数。这就是 **Shepard 插值**（反距离加权），分母归一化保证常数场被精确重现（partition of unity）。
- **径向基函数**（RBF）插值：$\hat{f}(\mathbf{x}) = \sum_i \alpha_i \phi(\|\mathbf{x} - \mathbf{p}_i\|)$，由插值条件 $\hat{f}(\mathbf{p}_j) = f_j$ 解出 $\alpha_i$，精度高但全局求解，开销 $O(N^3)$（稀疏化/局部化后降低）。
- **移动最小二乘**（MLS）近似是更强的通用算子，见 4.4 节。

### 4.4 移动最小二乘（Moving Least Squares）

#### 4.4.1 定义

给定散乱数据 $\{(\mathbf{p}_i, f_i)\}$，MLS 近似定义为：

$$
\hat{f}(\mathbf{x}) = \sum_{i=1}^{N} \phi_i(\mathbf{x})\, f_i
$$

其中 $\phi_i(\mathbf{x}) = \mathbf{b}(\mathbf{x})^T \left[\mathbf{P}^T \mathbf{W}(\mathbf{x}) \mathbf{P}\right]^{-1} \mathbf{P}^T \mathbf{W}(\mathbf{x})\, \mathbf{e}_i$ 是第 $i$ 个样本的**形状函数**（$\mathbf{e}_i$ 为单位向量，$\mathbf{P}$ 的第 $i$ 行是 $\mathbf{b}(\mathbf{p}_i)^T$）。下面给出更常用的等价形式。

取基函数 $\mathbf{b}(\mathbf{x}) = [b_1(\mathbf{x}),\dots,b_m(\mathbf{x})]^T$（例如二维的 $[1, x, y]^T$），对每个 $\mathbf{x}$ 解加权最小二乘：

$$
\mathbf{a}(\mathbf{x}) = \arg\min_{\mathbf{a}} \sum_{i} w_i(\mathbf{x}) \left( \mathbf{b}(\mathbf{p}_i)^T \mathbf{a} - f_i \right)^2
$$

则 $\hat{f}(\mathbf{x}) = \mathbf{b}(\mathbf{x})^T \mathbf{a}(\mathbf{x})$。

- 最小化问题有正规方程解：
$$
\left( \sum_i w_i(\mathbf{x})\, \mathbf{b}(\mathbf{p}_i)\mathbf{b}(\mathbf{p}_i)^T \right) \mathbf{a}(\mathbf{x}) = \sum_i w_i(\mathbf{x})\, \mathbf{b}(\mathbf{p}_i) f_i
$$
- $w_i(\mathbf{x})$：以 $\mathbf{x}$ 为中心的权函数（随 $\mathbf{x}$ 变化），这就是"移动"的含义；典型 $w_i(\mathbf{x}) = \theta(\|\mathbf{x} - \mathbf{p}_i\|)$。
- 矩阵 $\mathbf{M} = \sum_i w_i \mathbf{b}_i\mathbf{b}_i^T$ 是 $m\times m$ 的小矩阵（例如 $m=6$ 的二次基），只需在查询点附近就地求解。
- **性质**：MLS 能精确重现基空间内的函数（线性/二次精度）；结果在 $\mathbf{x}$ 上连续光滑（取决于权函数的连续性）。

#### 4.4.2 链式与顺序无关计算

在某个 $\mathbf{x}$ 上合并多个子集（如层次节点）时，MLS 需要的是加权统计量之和：

$$
\mathbf{b} \rightarrow \sum_i w_i \mathbf{b}_i,\quad \mathbf{b}\mathbf{b}^T \rightarrow \sum_i w_i \mathbf{b}_i\mathbf{b}_i^T,\quad f \rightarrow \sum_i w_i f_i,\quad \mathbf{b}f \rightarrow \sum_i w_i \mathbf{b}_i f_i
$$

只要权重 $w_i(\mathbf{x})$ 可按 $\mathbf{x}$ 与节点的相对位置重算，这些量与顺序无关，可分层合并，从而支持层次化 MLS 查询。

### 4.5 空间数据结构与邻居查询

几乎所有点算法都需要"查 $\mathbf{x}$ 附近的点"。两个标准结构：

1. **k-d 树**：交替沿坐标轴二分空间。回答 $k$ 最近邻（kNN）与范围查询平均 $O(\log N + k)$。构建 $O(N \log N)$。
2. **均匀网格 / 哈希网格**（uniform grid / hash grid）：给定单元大小 $h$，把点按网格坐标取整后放入桶。邻域查询 $O(1)$ 平均；最坏情况在点分布极其不均匀时退化。
3. **八叉树**：3D 细分空间，适合层次化多分辨率表示（QSplat 等）。

**邻域半径如何确定**：常用 $k$ 近邻（取 $k$ 个最近点）或固定半径 $h$（取球形邻域）。$k$-NN 的自适应性好，半径法局部范围一致。

### 4.6 点集曲面（Point Set Surfaces）

Alexa 等提出把点集本身当作曲面的定义：**点集曲面**（point set surface, PSS）就是 MLS 曲面在采样点集上的特例。其核心是为局部拟合引入局部参考平面，即 4.2.3 中的 $(\mathbf{q}, \mathbf{n})$ 求解。

#### 4.6.1 多分辨率与层次

- **层次化邻域**：用空间结构（八叉树、分层网格）把点集分块，查询时按层合并。
- **多分辨率简化 / 细化**：把点集按重要性排序，用 LOD 控制采样密度（QSplat、DLOD，见第 8 章）。
- **基于 MLS 的降噪与变形**：在 MLS 曲面定义下，通过移动参数/基函数实现滤波、变形与多尺度编辑。

### 4.7 曲率与微分几何量

在点集上可以通过 MLS 曲面求曲率。二次曲面拟合给出 Hessian，从而得到主曲率。若局部二次曲面为 $z = \frac{1}{2}(k_1 x^2 + k_2 y^2)$，则主曲率即 $k_1, k_2$（在局部坐标系下）。



> 注：这些是标准微分几何关系；书中将 MLS 拟合系数直接映射到曲率估计。

### 4.8 法向传播与定向

- **法向传播**：把所有样本的法向朝向统一，逐步沿邻域图传播（最小生成树/图传播），解决法向符号歧义。
- **法向平滑 / 加权**：用邻域法向加权平均提升鲁棒性。
- **法向场的重要性**：MLS 隐含曲面的正确性、渲染面片的朝向都依赖一致的法向。

### 4.9 小结表：点集上主要几何算子

| 算子 | 形式 | 主要用途 |
|---|---|---|
| KDE 密度 | $\hat\rho(\mathbf{x})=\sum_i w_i K((\mathbf{x}-\mathbf{p}_i)/h)$ | 采样均匀性判断、自适应采样 |
| Shepard 插值 | $\sum \theta_i f_i / \sum \theta_i$ | 快速属性插值 |
| MLS 近似 | 解 $\mathbf{a}(\mathbf{x})$ 的加权最小二乘 | 光滑属性/几何重建 |
| MLS 曲面 | 局部平面 + 局部多项式 | 点集曲面、降噪、变形 |
| MLS 隐含曲面 | $\sum \theta_i\,\mathbf{n}_i\cdot(\mathbf{x}-\mathbf{p}_i)$ | 无符号歧义的面重建 |
| 法向估计 | 邻域协方差最小特征向量 | 一切后续几何处理 |

### 4.10 本章小结
第 4 章确立了"**点集如何定义一个曲面**"的数学框架：以法向为局部切平面、以核权重做邻域统计、以 MLS 做光滑重构，并以 k-d 树/八叉树为高效查询结构。这些表示是第 5 章数字处理与第 6 章渲染（surfel、EWA）的共同基础。

## 第 5 章 数字处理（Digital Processing）

> 章节信息：第 5 章 *Digital Processing*（第 186–244 页），作者 Tim Weyrich、Matthias Zwicker、Mark Pauly、Markus Gross、Martin Wicke、Leif Kobbelt。

本章讨论如何在**保持点表示**的前提下对点云做"编辑"：滤波、加密/简化、布尔、纹理映射、变形、动画准备等。其方法论核心是 **MLS 算子**（第 4 章）提供的局部表面定义，使原本依赖网格连通性的操作可以改写为基于邻域统计的操作——这就是"**点云上的数字处理**（digital processing）"的含义。

### 5.1 点式处理的总体框架

点处理算子一般具有统一结构：

1. **邻域查询**：用 k-d 树/网格找 $r$ 半径内的点。
2. **局部拟合**：MLS（或局部平面）建立局部曲面/函数。
3. **算子作用**：按操作类型改变点的位置、法向、属性或权重。
4. **重采样 / 合并**：把结果重新写回为点集（可能改变点的数量和分布）。

与网格处理相比，点式处理的优点：**无需维护拓扑**、可直接处理非流形与噪声、算子局域且并行；缺点是均匀性与孔洞需要显式控制。

### 5.2 权重与采样密度

#### 5.2.1 权重函数

所有局部算子都依赖权函数 $w_i(\mathbf{x}) = K(\|\mathbf{x}-\mathbf{p}_i\|/h)$：

- 高斯核：$K(r) = e^{-r^2/(2\sigma^2)}$（光滑、无限支撑）；
- 紧支撑核（如 Wendland 型）：$\theta(r) = (1 - r^2/h^2)^4$，$r < h$，$r \ge h$ 时为 0。

选择紧支撑核可显著加速（局部计算只遍历有限邻域）。

#### 5.2.2 均匀化采样（Resampling）

若点间距不均匀，会出现局部"过密/过疏"，渲染出现孔洞或过度重叠。均匀化通常按面积/密度重采样：

1. 计算局部密度 $\hat\rho(\mathbf{x})$；
2. 按密集区域删点、稀疏区域插点；
3. 用"密度目标" $ \rho_0 $（每单位面积的点数）驱动自适应细分。

### 5.3 滤波与降噪

#### 5.3.1 MLS 投影滤波

最直接的去噪是**把每个点投影到 MLS 曲面上**：对点 $\mathbf{p}_i$，在其局部 MLS 坐标系中先求局部平面 $(\mathbf{q}, \mathbf{n})$，再把 $\mathbf{p}_i$ 沿法向消除偏移量：

$$
\mathbf{p}_i' = \mathbf{p}_i - \left( \mathbf{n}_i \cdot (\mathbf{p}_i - \mathbf{q}) \right) \mathbf{n}_i
$$

- $\mathbf{q}$：MLS 局部平面的中心；$\mathbf{n}_i$：局部法向。
- 直观：把点沿法向"拍"到切平面上，去掉法向噪声；切向噪声不在本步处理。
- 迭代执行（多次滤波）可进一步平滑；替代方案是双边滤波（bilateral filter）：按空间距离与法向/高度差共同加权，保边。

#### 5.3.2 二元滤波的离散形式

双边滤波在点集上的形式（对法向或颜色等属性 $a_i$）：

$$
\hat{a}_j = \frac{ \sum_i w^{\text{space}}\!\left(\|\mathbf{p}_i - \mathbf{p}_j\|\right)\, w^{\text{range}}\!\left(|a_i - a_j|\right) a_i }{ \sum_i w^{\text{space}}\!\left(\|\mathbf{p}_i - \mathbf{p}_j\|\right)\, w^{\text{range}}\!\left(|a_i - a_j|\right) }
$$

- $w^{\text{space}}$：空间核（高斯，按距离）；$w^{\text{range}}$：范围核（按属性差）。范围核抑制跨边缘的平滑，从而保留特征。

### 5.4 曲面重建与管道

从点集生成可渲染曲面的管线可以概括为：

1. **方位/法向估计**（PCA）。
2. **MLS 表面拟合**（局部多项式）。
3. 若需要网格：**隐式抽取**（marching cubes）或**三角化投影**（把点投到 MLS 曲面后用二维 Delaunay）。
4. **重采样**：输出均匀点或网格。

> 注：第 4 章与第 5 章都讨论了从点集到曲面的重建路径；主线是 MLS 定义曲面，再做均匀化。

### 5.5 布尔运算（Boolean Operations）

Zwicker、Pauly 等把布尔运算推广到点集，其思想：

1. 把点集各自用**有符号距离函数**表示（例如由 MLS 隐含函数给出，或表面到点的距离）。
2. 集合运算对应到符号/距离场的运算：
   - 并集 $A \cup B$：$\min(d_A, d_B)$（距离场）；或取 $f = \min(f_A, f_B)$（隐含函数）；
   - 交集 $A \cap B$：$\max(d_A, d_B)$；
   - 差集 $A \setminus B$：$\max(d_A, -d_B)$。
3. 在结果场的零等值面上重新**采样点**，并重新估计法向。

$$
f_{A \cup B}(\mathbf{x}) = \min\big( f_A(\mathbf{x}), f_B(\mathbf{x}) \big), \quad
f_{A \cap B}(\mathbf{x}) = \max\big( f_A(\mathbf{x}), f_B(\mathbf{x}) \big)
$$

- $f_A, f_B$：两个点集各自定义的有符号隐式函数（内部为负，外部为正；约定不同则符号相应变化）。
- 该式使两曲面的交线处产生尖锐角，不经过网格即可把两个点云"焊"在一起；再对该隐式场重采样即可得到新的点集。
- 拼接处的法向需要用 $\nabla f$ 归一化得到：$\mathbf{n} = \nabla f / \|\nabla f\|$。

### 5.6 纹理映射（Texture Mapping）

点云上做纹理映射的难点是缺少参数化。两条路线：

1. **基于 MLS 参数化**：给点集建立局部坐标系（如最短轴投影到切平面），把纹理坐标 $(u,v)$ 视为点属性，在 MLS 拟合中同步插值。
2. **直接逐点颜色**：把每点颜色作为属性，渲染时用 splat 混合，无需参数化。

对细节纹理，用点云表示的 surfel 需要每个点携带 $(u,v)$ 或纹理索引；也可将**纹理拼块**（texture atlas / patch）与点的位置绑定。

### 5.7 变形（Deformation）

点式变形常用 **MLS 变形**（例如基于控制柄的 MLS 变形，类似图像编辑）：

给定控制点 $\mathbf{q}_k$ 及其目标位置 $\mathbf{q}_k'$，在每个 $\mathbf{x}$ 处解一个加权最小二乘仿射变换：

$$
\mathbf{T}(\mathbf{x}) = \arg\min_{\mathbf{T}} \sum_{k} \theta(\|\mathbf{x}-\mathbf{q}_k\|)\, \left\| \mathbf{T}\,\mathbf{q}_k - \mathbf{q}_k' \right\|^2
$$

- $\mathbf{T}$ 可以是平移、仿射或刚体变换（在"刚性移动最小二乘"变形中，每个 $\mathbf{x}$ 处求一个刚体变换）。
- 点云所有点套用 $\mathbf{T}(\mathbf{p}_i)$ 即得到变形结果；若变化过大需重采样保持均匀。
- 该框架可做交互式雕刻：控制柄拉动 → 局部 MLS 变形 → 重生成点。

### 5.8 形变与动画（Deformation of Point Models）

- **点云动画**：为点定义变形图元（bones、MLS 骨架、粒子），用线性混合/局部变换驱动。
- **基于 MLS 的形变**：系数可以在粗控制网格上插值（coarse cage），再作用于所有点，节省计算。
- **关键点**：变形后表面积/密度变化需要重采样（自适应重新分布点）。

### 5.9 点集上的简化与压缩

- **基于层次化简**：用八叉树/k-d 树做"代表点"合并；代理误差由法向方差与曲率估计。
- **几何压缩**：量化位置/法向、预测编码。法向用 octahedral 映射或球面量化。
- **属性压缩**：BRDF 系数、颜色的量化，以及用基函数/主成分降低维度。

目标函数可以写成：在误差 $\varepsilon$ 下最小化存储量，即

$$
\min_{\mathcal{S}'} |\mathcal{S}'| \quad \text{s.t.} \quad d(\mathcal{S}, \mathcal{S}') \le \varepsilon
$$

- $\mathcal{S}$：原始点集，$\mathcal{S}'$：近似点集，$d$：点集间的几何距离度量（如单向 Hausdorff 或面积加权均方距离）。

### 5.10 小结表

| 操作 | 基本工具 | 要点 |
|---|---|---|
| 降噪 | MLS 投影、双边滤波 | 保边、迭代控制 |
| 重采样/均匀化 | 密度估计 + 增删点 | 避免孔洞与过度重叠 |
| 布尔 | 隐式场 min/max + 重采样 | 无需网格 |
| 纹理 | 属性 MLS 插值 / 逐点颜色 | 参数化困难 |
| 变形/雕刻 | MLS 变换（仿射/刚体） | 控制柄 + 局部变换 |
| 压缩 | 层次化简 + 量化 | 误差度量驱动 |

### 5.11 本章小结
第 5 章的核心认识是：选定一种**局部表面定义（MLS）**后，大量原本依赖网格的操作都能改写为点集上的邻域统计，且保持点表示不变。这使"点云"具备与图像、网格类似的**可编辑性**——这正是数字处理（而不是仅仅显示）的含义。

## 第 6 章 渲染（Rendering）

> 章节信息：第 6 章 *Rendering*（第 246–339 页），作者 Matthias Zwicker、Leif Kobbelt、Anders Adamson、Carsten Dachsbacher、Mario Botsch、Bart Adams、Michael Wand、Marc Stamminger。

本章是全书的技术核心：如何把点集**画出来**。渲染一个无网格模型需要三个问题同时解决：**(1) 一个点覆盖多大面积（splat 足迹）；(2) 采样是否充分（孔洞与过覆盖）；(3) 与光线/阴影/透明度如何交互**。

### 6.1 两种基本策略

| 策略 | 做法 | 优点 | 缺点 |
|---|---|---|---|
| **从前向后（forward）** | 每个点投影为一个面片（splat），光栅化后累加 | 与图形管线契合、易于 GPU 实现 | 重叠/漏点、次序敏感 |
| **从后向前 / 逆向（backward）** | 对每个像素构造射线，在点集中查询/重建 | 精确、易做属性混合 | 需要加速结构与重建 |

本书主要讲 forward 的**表面泼溅**（surface splatting）与 **EWA 泼溅**（EWA splatting），并讨论基于点的实时光照、透明、阴影、GPU 实现（第 6 章后半）。

### 6.2 表面泼溅（Surface Splatting）

#### 6.2.1 从采样到连续信号

把一个点看作一个**面片**（surfel）：位置 $\mathbf{p}$、法向 $\mathbf{n}$、半径 $r$，局部切平面上的高斯泼溅。屏幕上某个像素的颜色来自所有覆盖它的 splat 的**加权平均**。

信号模型：

$$
L(\mathbf{x}) = \sum_{i=1}^{N} w_i\, G_{V_i}\!\left(\mathbf{x} - \mathbf{m}_i\right)
$$

- $\mathbf{m}_i$：点 $i$ 在屏幕空间的投影中心；$V_i$：该点的**屏幕空间协方差矩阵**（2×2）；
- $G_{V}(\mathbf{d}) = \dfrac{1}{2\pi \sqrt{\det V}}\, \exp\!\left(-\dfrac{1}{2}\mathbf{d}^T V^{-1} \mathbf{d}\right)$：二维高斯核，归一化因子保证 $\iint G_V(\mathbf{d})\,d\mathbf{d} = 1$；
- $w_i$：样本权重（携带的能量/颜色权重），使重建在采样意义下守恒。

#### 6.2.2 屏幕空间协方差的推导（EWA）

EWA（Elliptical Weighted Average）把每个 3D 点处的圆盘高斯通过**投影 Jacobian** 变换到屏幕，得到椭圆：

1. 3D 中，点 $i$ 的切平面内高斯半径 $r_i$，其 3D 协方差为 $r_i^2 \mathbf{I}$（在切平面内）。
2. 该样本沿法向被看作一个圆盘（splat）。
3. 世界坐标到屏幕坐标的映射为 $\mathbf{x} = \pi(\mathbf{u})$，其 Jacobian 为 $\mathbf{J}_i = \partial \pi / \partial \mathbf{u} \big|_{\mathbf{p}_i}$（2×3 矩阵）。
4. 变换后的屏幕空间协方差：

$$
V_i = r_i^2\, \mathbf{J}_i\, \mathbf{W}_i\, \mathbf{W}_i^{T}\, \mathbf{J}_i^{T}
\doteq\ r_i^2\, \tilde{\mathbf{J}}_i\, \tilde{\mathbf{J}}_i^{T}
$$

其中 $\tilde{\mathbf{J}}_i = \mathbf{J}_i \mathbf{W}_i$ 为 2×3 的**投影-旋转乘积**。$\mathbf{W}_i$ 把点局部坐标系旋到相机坐标系，$\mathbf{J}_i$ 再把切平面投影到屏幕；两者相乘后 $V_i$ 是 2×2 的屏幕协方差矩阵。

- $\mathbf{J}_i$：3D 到屏幕投影的 Jacobian（2×3 矩阵），由视点与相机参数导出；
- $\mathbf{W}_i$：从点局部坐标系到世界（相机）坐标系的旋转部分；
- $r_i$：点 $i$ 的半径（世界空间），由采样密度决定；
- $V_i$ 是 2×2 协方差矩阵，其特征值决定椭圆的长短轴，长轴方向决定 splat 的朝向。

> 注：上述 EWA 表述与 Zwicker et al. (2001) 一致；本书在其上补充了"每个点的半径随视角和深度自适应"的处理。

#### 6.2.3 采样充分与抗锯齿

- **欠采样**：投影半径过小 → 像素间有缝隙（孔洞）。常用判据：把每点的屏幕半径放大到覆盖约 $\sqrt{2}$ 像素的直径，或使相邻 splat 足迹的重叠足够。
- **过采样**：投影半径过大 → 模糊或重叠过度。需要按深度调整半径、避免同一像素被过多个 splat 加权。
- **低通滤波**：EWA 的"平均"本身是低通滤波；屏外采样用预滤波（pre-filter）做抗锯齿，等效于在采样前对信号做带限处理。

#### 6.2.4 可见性与深度

- Splat 光栅化后按深度排序或使用 **per-pixel z-buffer** 做可见性。
- 对半透明用深度排序（back-to-front）或加权混合；
- 对"细薄"几何可用 alpha 混合减小边缘锯齿。

### 6.3 点渲染的数据结构与加速

- **网格体素化/八叉树**：按块（block）合并为一个 splat（层次化）；QSplat、DLOD 属于此类。
- **空间索引查询**：逆向方法用 k-d 树查邻域。
- **GPU 实现**：把每个点的中心、半径、法向打包为顶点属性；顶点着色器计算屏幕椭圆；片元着色器按高斯权重累加颜色（类似 point sprite）。第 6 章介绍了多种 GPU 实现方案与性能权衡。

### 6.4 基于点的光照与着色

#### 6.4.1 局部光照

点云没有网格法向的连续性，但每个点有法向 $\mathbf{n}_i$。光照（Bloom、Phong、Blinn）机制与网格相同：

$$
L_o(\mathbf{x}, \omega_o) = \int_{\Omega} f_r(\omega_i, \omega_o)\, L_i(\omega_i)\, (\omega_i \cdot \mathbf{n})\, d\omega_i
$$

- 每个 splat 在片元处可以用插值的法向计算光照；这是**延迟着色**（deferred shading）式做法，先存位置/法向/G-buffer 再统一着色。
- 逐点光照也可直接来自点属性（法向 + BRDF 参数），无需全局表面。

#### 6.4.2 点云上的阴影

- **阴影贴图**（shadow maps）：先以光源为视点把点集渲染成深度图（用 splat 的深度），再在相机渲染时查询点是否被遮挡。
- 需要解决 **shadow acne**（深度偏移 bias）和 **漏点**（要保证光视图中的 splat 也覆盖充分）。

#### 6.4.3 环境光遮蔽（AO）与全局光照近似

- **点云 AO**：在点 $i$ 的半球内做射线/邻域检查，估计被遮挡的比例：

$$
AO_i = 1 - \frac{1}{\pi} \int_{\Omega^{+}(\mathbf{n}_i)} V(\omega)\, (\omega \cdot \mathbf{n}_i)\, d\omega
$$

$V(\omega)$：半球方向的遮挡函数（0/1 或软遮挡）；$\Omega^{+}(\mathbf{n}_i)$：法向半球。
- 还可以用 splat 做**辐射度/光传输**近似（例如基于点的辐照度缓存、可预计算的环境光）。

### 6.5 基于点的全局光照与半透明

#### 6.5.1 点云透明度

半透明点云的合成遵循**前后混合**（over 算子）：

$$
C = \sum_{i=1}^{N} c_i \alpha_i \prod_{j < i} (1 - \alpha_j)
$$

- $c_i$：第 $i$ 个样本（沿视线由近到远）的颜色；$\alpha_i$：其不透明度；乘积项是从近到远的**透过率**。
- 等价于沿光线的体绘制积分：$C = \int_0^\infty T(t)\,\sigma(t)c(t)\,dt$，$T(t) = \exp(-\int_0^t \sigma)$。
- 实现要求：**深度排序**或**加权顺序无关透明**（WBOIT 类近似）；点云特别适合做这种混合。

#### 6.5.2 点云上的光线追踪

Implicit MLS 曲面可以作为光线求交的对象：对射线沿程用 MLS 隐含函数找零点，再计算法向，着色。对透明材质也可沿射线在 splat 集合中做积分。

### 6.6 自适应与层次点渲染

- **Screen-space LOD**：按屏幕上投影尺寸选层次（QSplat、DLOD）。判据：

$$
e = \frac{r\, f}{z}
$$

$e$ 为投影后的点的屏幕半径，$r$ 世界半径，$f$ 焦距（像素），$z$ 深度；当 $e$ 小于某阈值时使用较粗层次。
- **Instant Points**（Wimmer & Scheiblauer 2006）：用瓦片化（tile）与深度排序做高效点渲染。
- **GPU 加速八叉树遍历**：在顶点着色器里做层次选择。

### 6.7 基于图像与基于点的混合

- **IBR 与点式方法**：由多视图重建的点云可直接作为"带深度的图像"，用 splat 合成新视角。
- 点渲染与延迟着色/阴影贴图的组合可视为"**基于点的图形管线**"。

### 6.8 渲染中的质量评价

- **孔洞率**、**过覆盖**、**模糊**三者的权衡；
- 采样密度与投影半径的关系：若采样间距为 $d$，则半径应满足 $r \gtrsim d/\sqrt{2}$（近似覆盖判据）；
- 抗锯齿与足迹滤波的"面积守恒"原则：$\int G = 1$。

### 6.9 本章小结
第 6 章的脉络是：**把点当作带有限大小的面片（surfel），用高斯核重建连续信号**——EWA 公式给出屏幕协方差，从而解决覆盖与抗锯齿；再配以可见性、透明、光照与阴影。点式渲染的关键取舍始终是 **splat 足迹 vs 采样密度**：足迹太大模糊，太小出现孔洞；为此需要自适应半径、层次化与抗锯齿预滤波。

## 第 7 章 基于点的物理动画（Physics-Based Animation）

> 章节信息：第 7 章 *Physics-Based Animation*（第 340–387 页），作者 Matthias Müller-Fischer、Mark Pauly、Markus Gross、Richard Keiser、Martin Wicke。

本章把点集从"几何表示"推进为"**物理仿真表示**"：粒子、无网格方法（SPH、MLS 形函数）既可以驱动流体/可变形体的仿真，也直接以点数据作为仿真结果。核心问题是：**如何在没有网格的离散点集上求解偏微分方程**，以及如何把这些方法与点渲染/交互结合。

### 7.1 基于粒子的动力学基础

粒子系统是点式物理动画的出发点。每个粒子 $i$ 有质量 $m_i$、位置 $\mathbf{x}_i$、速度 $\mathbf{v}_i$；由牛顿第二定律：

$$
\mathbf{f}_i = m_i \frac{d\mathbf{v}_i}{dt} = m_i \ddot{\mathbf{x}}_i
$$

- $\mathbf{f}_i$：作用在粒子 $i$ 上的总力（外力 + 内部相互作用力）。
- 数值积分通常采用半隐式（symplectic）Euler 或 Verlet 积分：
$$
\mathbf{v}^{n+1} = \mathbf{v}^{n} + \Delta t\, \frac{\mathbf{f}^{n}}{m}, \qquad \mathbf{x}^{n+1} = \mathbf{x}^{n} + \Delta t\, \mathbf{v}^{n+1}
$$
$\Delta t$：时间步长；上标 $n$ 为时间层。半隐式法先更新速度再更新位置，稳定性好。

连续介质（流体）还可以写成 **Navier–Stokes** 方程：

$$
\begin{aligned}
\rho \left( \frac{\partial \mathbf{u}}{\partial t} + (\mathbf{u} \cdot \nabla)\mathbf{u} \right) &= -\nabla p + \mu \nabla^2 \mathbf{u} + \rho \mathbf{g} \\
\nabla \cdot \mathbf{u} &= 0
\end{aligned}
$$

- $\rho$：密度；$\mathbf{u}$：速度场；$p$：压强；$\mu$：黏性系数；$\mathbf{g}$：重力加速度。
- 点式方法用粒子近似其中的连续性方程与动量方程（见 SPH），无需网格。

### 7.2 SPH（Smoothed Particle Hydrodynamics）

#### 7.2.1 核插值的基本思想

SPH 把连续场 $A(\mathbf{x})$ 用粒子值加权表示：

$$
A(\mathbf{x}) \approx \sum_{j=1}^{N} \frac{m_j}{\rho_j}\, A_j\, W\!\left(\mathbf{x} - \mathbf{x}_j,\, h\right)
$$

- $\mathbf{x}_j$：粒子 $j$ 的位置；$m_j$：粒子质量；$\rho_j$：粒子密度；$A_j$：粒子 $j$ 上携带的物理量（速度、温度等）；$W$：光滑核函数；$h$：核半径（光滑长度）。
- 性质：$W \ge 0$、紧支撑（$r > h$ 时为 0）、归一化 $\int W(\mathbf{r}, h)\,d\mathbf{r} = 1$。
- 常用核（三次样条，Monaghan 1992）：
$$
W(r, h) = \frac{1}{\pi h^3} \begin{cases} 1 - \dfrac{3}{2} q^2 + \dfrac{1}{2} q^3, & 0 \le q < 1 \\ \dfrac{1}{4}(2 - q)^3, & 1 \le q < 2 \\ 0, & q \ge 2 \end{cases}, \quad q = \frac{r}{h}
$$

#### 7.2.2 密度估计与压强

粒子 $i$ 处的密度由核插值给出：

$$
\rho_i = \sum_{j=1}^{N} m_j\, W\!\left(\mathbf{x}_i - \mathbf{x}_j,\, h\right)
$$

- 对所有邻域粒子（$|\mathbf{x}_i - \mathbf{x}_j| < h$）求和；密度是"局部质量体积比"。
- 有效压强用状态方程：
$$
p_i = k \left( \rho_i - \rho_i^0 \right)
$$
$k$：气体常数/刚度系数；$\rho_i^0$：静止密度。也可用 Tait 方程 $p = B((\rho/\rho_0)^\gamma - 1)$ 增强不可压缩性。

#### 7.2.3 压力与力的计算

经典 SPH 的压强梯度项可写成对称形式（Monaghan 形式）：

$$
\mathbf{f}_i^{\text{pressure}} = -\sum_{j \ne i} m_j \left( \frac{p_i}{\rho_i^2} + \frac{p_j}{\rho_j^2} \right) \nabla W\!\left(\mathbf{x}_i - \mathbf{x}_j,\, h\right)
$$

- 求和对所有邻域粒子；$\nabla W$：核函数的梯度。
- 对称化保证内力 Newton 第三定律满足（$\mathbf{f}_{i \leftarrow j} = -\mathbf{f}_{j \leftarrow i}$），系统总动量守恒。
- 黏性力（黏性项）另加，例如：
$$
\mathbf{f}_i^{\text{visc}} = \mu \sum_{j \ne i} m_j \frac{\mathbf{v}_j - \mathbf{v}_i}{\rho_i \rho_j}\, \nabla^2 W(\mathbf{x}_i - \mathbf{x}_j, h)
$$
$\mu$：黏性系数，$\nabla^2 W$ 为核的拉普拉斯。
- 质量守恒与不可压缩性通过 $\nabla \cdot \mathbf{u} = 0$ 约束（例如预测-校正投影法，或连续用密度约束迭代，如 PBF）。

#### 7.2.4 实现要点

- **邻域查询**用空间哈希/网格，粒子的邻居只在半径 $h$ 内。
- **时间步长**受 $\Delta t < \lambda h / c$（CFL 条件）约束；$\lambda$ 为常数，$c$ 为声速（刚度越大 $c$ 越大）。
- **表面渲染**：SPH 流体表面常用"带法向的点"+ 表面 splatting 或密度场等值面（marching cubes）。
- **交互**：实时流体（如 10 万级粒子）需要 GPU 或 SIMD 并行。

### 7.3 基于 MLS 的无网格变形仿真

对可变形固体的仿真，点式方法提供了**无网格 Galerkin** 路线：把形函数的构造从有限元网格搬到点集上。MLS 形状函数（第 4 章）在这里充当插值基：

- 位移场 $\mathbf{u}(\mathbf{x}) = \sum_j N_j(\mathbf{x})\, \mathbf{u}_j$，其中 $N_j$ 是由 MLS 得到的节点形状函数；
- 应变（小应变）：
$$
\boldsymbol{\varepsilon} = \frac{1}{2}\left( \nabla \mathbf{u} + (\nabla \mathbf{u})^T \right)
$$
- 本构关系（线弹性）：
$$
\boldsymbol{\sigma} = \lambda\, \mathrm{tr}(\boldsymbol{\varepsilon})\, \mathbf{I} + 2\mu \boldsymbol{\varepsilon}
$$
$\lambda, \mu$：Lamé 常数（与杨氏模量 $E$、泊松比 $\nu$ 的关系 $\lambda = E\nu/((1+\nu)(1-2\nu))$、$\mu = E/(2(1+\nu))$）。
- 求解离散运动方程 $\mathbf{M}\ddot{\mathbf{u}} + \mathbf{D}\dot{\mathbf{u}} + \mathbf{K}\mathbf{u} = \mathbf{f}_{\text{ext}}$：$\mathbf{M}$ 质量矩阵、$\mathbf{D}$ 阻尼、$\mathbf{K}$ 刚度矩阵、$\mathbf{f}_{\text{ext}}$ 外力。
- **大变形**用更新拉格朗日/共旋转（co-rotational）形式。无网格方法的难点是 **稳定性与边界条件**（与网格 FEM 相比，MLS 形函数不满足 Kronecker delta，位移边界需弱施加）。

### 7.4 无网格物理与图像/几何方法的联系

- **物理动画的输入/输出都是点**：运动捕捉的点、粒子系统的点、扫描的点——点式表示贯穿采集、仿真、渲染。
- 对于**形状变形**（如人脸/角色动画）用点表示的模型配合 MLS 变形与物理模拟。
- **点集的物理属性**：密度、速度、应力作为点属性存储与传递（属性插值 = 第 4 章 MLS）。

### 7.5 小节对照表

| 方法 | 核心方程 | 适用对象 | 关键挑战 |
|---|---|---|---|
| 粒子系统 + 半隐式 Euler | $\mathbf{f}=m\ddot{\mathbf{x}}$ | 简单动力学/柔性体近似 | 时间步长稳定性 |
| SPH | $\rho_i=\sum m_j W$, $p_i=k(\rho_i-\rho_i^0)$, $\mathbf{f}_i^{\text{p}}=-\sum m_j(\frac{p_i}{\rho_i^2}+\frac{p_j}{\rho_j^2})\nabla W$ | 流体、可变形体、细粒度 | 邻域查询、时间步长、表面重建 |
| 无网格 Galerkin + MLS 形函数 | $\mathbf{M}\ddot{\mathbf{u}}+\dots=\mathbf{f}$ | 弹性固体 | 稳定性、边界条件 |
| 位置约束（PBF 等） | 约束投影迭代 | 不可压缩流体 | 迭代收敛 |

### 7.6 本章小结
第 7 章把点集从"几何采样"推进到"**物理离散**"：粒子即材质点，核函数既是插值基又定义相互作用，SPH 与 MLS 无网格法是两条主线。本章强调的工程要点是：**邻域查询、时间积分稳定性、不可压缩性约束**——以及一个自然的闭环：仿真结果（点的位置/速度/属性）可直接用第 6 章的点式渲染展示。

## 第 8 章 精选专题（Selected Topics）

第 8 章不同于前几章的"单一主题深入"，它是一部**专题合集**：由多位活跃在基于点图形学（point-based graphics）领域的研究者各自贡献，内容从多分辨率数据结构、体数据的点式绘制、点云的采样与压缩，一直延伸到流体仿真、科学可视化以及软件系统与应用。本章的署名作者包括 Stephan Würmlin、Aravind Kalaiah、Guido Reina、Thomas Ertl、Markus Gross、Amitabh Varshney、Thomas Klein 与 Per Christensen——这份名单本身也说明了本章的定位：把该领域在不同分支上"正在发生的事"以及已有的工程经验汇聚在一处。下面的若干小节按照主题对这些内容进行梳理与讲解。

> 注：本章各小节的具体标题与排列顺序以原书为准；以下小节划分是为了便于学习而做的主题归类，个别主题在书中可能在其他章节已有铺垫（例如点集层次结构、SPH 流体等），本章的贡献可能侧重于特定视角或应用。小节中标注"注："之处表示笔者无法完全确认该细节是否与原书完全一致，读者应以原书为准。

### 8.1 层级点集与多分辨率表示（Hierarchical Point Sets and Multiresolution）

点云缺少显式的连接信息，因此对点云做多分辨率（multiresolution）处理的第一步，往往是把无序的点**组织到某种空间层级结构**中。最常用的是 k-d 树与八叉树（octree）：递归地沿坐标轴或按 $x$、$y$、$z$ 三个方向同时把空间切成子单元，直到每个单元中的点数低于某个阈值，或者单元尺寸小到足以表达表面的细节。八叉树的每个叶子节点天然对应一个立方体区域，内部节点则代表整个子空间。

对于表面型点云，仅有空间划分还不够，还需要每个单元能够"近似一个面片"。一种典型的做法是：在每个单元中拟合一个局部代表，即**最佳逼近平面（best approximating plane）**，用中心 $\mathbf{c}$、法向 $\mathbf{n}$ 与半径 $r$ 来描述，并把该单元内的所有点视为落在这个"点元（surfel）"所覆盖的圆盘附近。Kalaiah 与 Varshney 在 "Modeling and Rendering of Points with Local Geometry"（2001）中提出的 **DLOD（Differential Level of Detail，微分层次细节）** 结构，正是利用八叉树单元来做连续的细节层次：每个单元可以进一步细分为子单元，子单元的最佳平面与父单元的最佳平面之间的差异，刻画了"再细分能带来多少几何信息"。

更一般地，一个单元是否继续细分，可以由两种判据决定。一种来自**几何误差**：用单元内点的法向离散程度或到拟合平面的偏离来度量；另一种来自**屏幕空间误差**：根据单元半径在屏幕上投影的大小来判断。

$$
e_{\text{screen}} = \frac{r \cdot f}{d}, \qquad
\text{subdivide if } e_{\text{screen}} > \tau \ \text{ or }\ \sigma_n^2 > \sigma_{\max}^2
$$

$$
\sigma_n^2 = \frac{1}{|\mathcal{P}_c|} \sum_{\mathbf{p} \in \mathcal{P}_c} \left\| \mathbf{n}_{\mathbf{p}} - \bar{\mathbf{n}} \right\|^2,
\qquad
\bar{\mathbf{n}} = \frac{1}{|\mathcal{P}_c|} \sum_{\mathbf{p} \in \mathcal{P}_c} \mathbf{n}_{\mathbf{p}}
$$

- $e_{\text{screen}}$：单元代表半径 $r$ 投影到屏幕上的像素尺寸（误差）近似值；$r$ 为单元的最佳逼近球/圆盘半径。
- $f$：透视投影的焦距（focal length），通常取视场角与图像分辨率换算得到的像素焦距。
- $d$：单元中心到视点的距离（沿视线的深度）。
- $\tau$：屏幕空间误差阈值；当 $e_{\text{screen}}$ 超过 $\tau$ 时，单元应继续细分，使远处单元用大代表、近处单元用小代表，从而在保持画面质量的同时控制点数。
- $\sigma_n^2$：一个八叉树单元内法向的方差，度量该单元内表面朝向的一致性；方差大说明该区域包含折角、曲面变化或不同物体交界，需要细分。
- $\mathcal{P}_c$：单元 $c$ 内的点集；$\mathbf{n}_{\mathbf{p}}$ 为点 $\mathbf{p}$ 的法向；$\bar{\mathbf{n}}$ 为平均法向；$\sigma_{\max}^2$ 为允许的最大法向方差阈值。
- 公式的作用：把"几何复杂度"与"屏幕贡献"统一为可计算的预算准则，使层级结构可以按视点动态地展开或折叠，而不是预先构建固定的多套 LOD。

除八叉树之外，还有几种相关思路常与之并行使用。其一是**混合点/网格表示（hybrid point/mesh）**：在近处或曲率大的区域用三角形网格，在远处或平坦区域用点，二者之间按误差判据切换，以兼顾网格的插值质量与点的简洁性。其二是**渐进表示（progressive representation）**与**小波（wavelet）类表示**：通过一系列"合并/分裂"操作或小波基，把点云编码为可以从粗到细逐步恢复的序列，这与点云压缩、渐进传输天然契合。其三是**多分辨率点云**本身：把每个八叉树单元存为带属性的代表点（位置、法向、半径、颜色等），渲染时按视距选择合适的层级，这正是后续 DLOD 渲染与点式绘制的数据基础。

### 8.2 基于点的体绘制与半透明（Point-Based Volume Rendering and Transparency）

体数据（volume data）同样可以看作"空间中的一整套采样点"，每一个体素或按所需分辨率重采样的样本都携带一个密度 $\sigma$ 与颜色 $c$。把这些样本当作"点"来做 splatting，就得到了基于点的体绘制：每个样本在屏幕上投影成一个核函数足迹（kernel footprint），用足迹内的积分来近似该样本对图像的贡献。与表面点云不同，体数据的样本是**半透明**的：视线穿过若干层样本时，后面的样本会被前面的部分遮挡，因此必须处理透射率与混合顺序。

体绘制的连续模型是沿视线的**体渲染积分（volume rendering integral）**：

$$
C = \int_0^{\infty} T(t)\, \sigma(t)\, c(t)\, dt,
\qquad
T(t) = \exp\left( -\int_0^{t} \sigma(s)\, ds \right)
$$

- $t$：沿视线方向的弧长参数，$t=0$ 为视点或相机平面。
- $\sigma(t)$：体介质在 $t$ 处的衰减系数（消光系数/密度），越大表示该处越不透明。
- $c(t)$：$t$ 处的发射或散射颜色（通常为 RGB 向量）。
- $T(t)$：从相机到 $t$ 处的**透射率（transmittance）**，即光线到达该处前没有被吸收的概率；它是对消光系数沿程积分的指数衰减，这就是 Beer–Lambert 定律的连续形式。
- 公式的作用：给出了"光线穿过半透明介质时最终看到的颜色"的积分表达式，体绘制的所有离散方案都是对它的逼近。

实际计算时，把体积沿视线离散成 $N$ 个样本，每个样本用不透明度 $\alpha_i$ 与颜色 $c_i$ 表示，则得到**前向合成（front-to-back）**的离散形式：

$$
C = \sum_{i=1}^{N} c_i\, \alpha_i \prod_{j < i} (1 - \alpha_j),
\qquad
\alpha_i = 1 - \exp(-\sigma_i \Delta t)
$$

- $i$：沿视线从近到远的样本序号；$j < i$ 表示排在样本 $i$ 之前的样本。
- $\alpha_i$：样本 $i$ 的不透明度，由密度 $\sigma_i$ 与采样步长 $\Delta t$ 通过 $1-\exp(-\sigma_i\Delta t)$ 转换得到（当 $\sigma_i \Delta t \ll 1$ 时可近似为 $\sigma_i \Delta t$）。
- $\prod_{j<i}(1-\alpha_j)$：样本 $i$ 之前所有样本的透射率乘积，即光线到达 $i$ 时剩余的能量。
- $C$：最终合成的像素颜色。若需反向合成（back-to-front），形式为 $C \leftarrow C(1-\alpha_i) + c_i\alpha_i$，两者在数学上等价，只是遍历方向不同。
- 公式的作用：把体渲染积分转化为对样本的"逐层加权累加"，这既是体绘制算法的基础，也直接描述了**点云半透明渲染**的合成规则——每个 splat 就是一个带有 $\alpha$ 与颜色的"样本层"。

围绕这一模型，本章及相关工作中常见的技术路线包括：**预积分体渲染（pre-integrated volume rendering）**，即把相邻样本之间的片段用预先计算好的查找表来积分，以在较大步长下保持精度，避免出现层状伪影；**多层点云**，即把体数据按深度或透明度分成若干层，每层以点集/splat 存储与绘制；**顺序无关透明（order-independent transparency, OIT）**，对任意顺序的 splat 或点样本用深度剥离（depth peeling）、按像素排序的 A-buffer 或者基于累积与修正的近似方法，来避免逐点排序带来的开销；以及**光线追踪式透明**（例如 Klein 与 Ertl 面向 GPU 点绘制与体绘制的工作），在片段或光线层面直接求交与合成。Per Christensen 在 RenderMan 中的点基透明（point-based transparency）工作，则把这一思想带入电影级渲染：用代表面向摄像机的点来近似几何，在光线被遮挡时用点的全局/半透明透射度来加速阴影与间接光。

> 注：本章关于 Christensen 的具体内容、以及 Klein 与 Ertl 的体绘制/点绘制工作细节，笔者只能依据该领域公开文献的大致脉络描述；是否在书中以"光线追踪透明"或"点基遮挡"的标题出现，请以原书为准。

### 8.3 点云采样、上采样与压缩（Sampling, Upsampling, and Compression）

点云的"质量"取决于采样是否足够：稀疏区域会露出背景（出现孔洞），过密区域则浪费存储与绘制时间。因此，**自适应采样（adaptive sampling）**与**选择性采样（selective sampling）**是点式图形学的核心问题之一：根据曲率、法向变化或屏幕误差，在需要的区域多放点，在平坦或远处少放点。Kalaiah 与 Varshney 的 "Differential Point Rendering"（2001）从微分的角度讨论了点如何随视点变化而改变其细节层次与采样密度，这是把"点集层次"与"运行时采样"结合起来的典型思路。

与采样对偶的是**上采样（upsampling）**：当输入点云太稀时，需要用局部几何（法向、局部平面或邻近点）来插值出新的点，或者增大已有点的足迹（splat 半径）来填补空白。前者会引入估计误差，后者则等价于改变每个点的"影响范围"。在屏幕上，一个世界空间半径为 $r$ 的圆盘投影后的像素半径取决于透视投影：

$$
r_p = r \cdot \frac{f}{z}
$$

- $r_p$：投影到图像平面上的足迹（splat）像素半径。
- $r$：点在物体表面上的世界空间半径（或它在局部平面中的覆盖半径）。
- $f$：透视投影的像素焦距（与 8.1 节中的 $f$ 含义一致）。
- $z$：点到相机平面的深度（沿光轴的距离）；当采用视图空间深度时，该式是投影比例因子 $\frac{f}{z}$ 的直接结果。
- 公式的作用：说明"屏幕足迹大小 = 世界尺寸 × 透视缩放"，这是选择 splat 半径、决定 LOD 以及做点大小衰减（point size attenuation）的依据。

为了使点云在屏幕上不出现孔洞，点的足迹必须覆盖屏幕上的一个像素格。设相邻点的屏幕间距约为 1 像素，那么覆盖一个像素方格所需的半径至少为其半对角线 $\frac{\sqrt{2}}{2}$：

$$
r_p \ge \frac{\sqrt{2}}{2} \approx 0.707
$$

- 这是"每像素至少被一个足迹覆盖"的最基本条件：当 $r_p < \sqrt{2}/2$ 时，相邻足迹之间可能留下缝隙，画面出现"针孔"或闪烁。
- 实际系统中通常取 $r_p$ 略大于该值（例如接近 1）以保证抗锯齿与稳健过渡，并在点的世界半径 $r$ 上相应叠加一个由视距决定的放大项；在点云的**渲染时**，这等价于对每个点按深度调整其足迹，使其屏幕尺寸不低于该阈值。
- 公式的作用：把"采样充分性"从一个几何概念变成一个可执行的屏幕空间判据，是点式绘制中"何时需要加密/放大点"的直接依据。

**压缩（compression）**方面，层级点集天然提供了一种压缩框架：八叉树或层次结构中每个节点只保存一个代表点及少量残差，细层可以按需存储或丢弃，从而支持**渐进传输（progressive transmission）**与**选择性加载（out-of-core）**。对于大规模扫描点云（动辄数千万点），压缩与层次化不仅用于存储，更用于流式浏览：先传输粗层，让用户在低带宽下先看到整体，再逐层细化。

### 8.4 基于点的流体与物理仿真（Point-Based Fluid and Physics）

第 7 章（Müller-Fischer 等）已经介绍了基于点的流体仿真，本章在该体系下进一步讨论**纯点式流体（pure fluid simulation on points）**:不用网格，直接用粒子表示流体，通过粒子的邻域加权求和来计算任意位置上的场量。其数学基础是**光滑粒子流体动力学（Smoothed Particle Hydrodynamics, SPH）**，一种无网格（mesh-free）方法。

SPH 的核心是**核函数插值（kernel interpolation）**：把连续场 $A(\mathbf{x})$ 用粒子样本来近似，每个粒子 $j$ 以自己的质量与密度加权：

$$
A(\mathbf{x}) \approx \sum_j \frac{m_j}{\rho_j}\, A_j\, W(\mathbf{x} - \mathbf{x}_j,\, h)
$$

- $A(\mathbf{x})$：在任意位置 $\mathbf{x}$ 上要重构的场量（速度、压力、颜色、密度等）。
- $A_j, m_j, \rho_j$：粒子 $j$ 携带的场量值、质量与密度。
- $\mathbf{x}_j$：粒子 $j$ 的位置；$\mathbf{x}-\mathbf{x}_j$ 为查表时的相对位移。
- $W(\mathbf{r}, h)$：光滑核（如多项式核、高斯核、三次样条核），以光滑长度 $h$ 为尺度，满足归一化 $\int W\, d\mathbf{r}=1$；通常 $W$ 取为径向对称的紧支撑函数，只在几个 $h$ 为半径的邻域内非零。
- 公式的作用：把"对连续介质的积分"替换为"对邻近粒子的加权离散和"，这是 SPH 中计算一切场量的通用模板；它也体现了"点 = 采样"这一思想在物理仿真里的延伸。

对密度做同样的插值，就得到每个粒子的局部密度：

$$
\rho_i = \sum_j m_j\, W(\mathbf{x}_i - \mathbf{x}_j,\, h)
$$

- $\rho_i$：粒子 $i$ 所在位置的密度，由邻近粒子质量按核函数叠加得到。
- 注意此处省略了 $\rho_j$ 的分母，因为密度本身由质量直接加权求和定义（标准 SPH 形式中 $A = \rho$ 时，右端 $\sum_j \frac{m_j}{\rho_j}\rho_j W = \sum_j m_j W$）。
- 公式的作用：给出粒子间的"聚集程度"，是后续压力的来源；粒子越密，$\rho_i$ 越大。

再从密度得到压力与压力梯度力可以使流体运动。最简单的是**理想气体状态方程**：

$$
p_i = k\,(\rho_i - \rho_i^0), \qquad \mathbf{F}_i^{\text{pressure}} = -\sum_j m_j \left( \frac{p_i}{\rho_i^2} + \frac{p_j}{\rho_j^2} \right) \nabla W(\mathbf{x}_i - \mathbf{x}_j,\, h)
$$

- $p_i$：粒子 $i$ 的压强；$k$ 为刚度常数（与声速的平方相关，控制流体的"可压缩性"）。
- $\rho_i^0$：粒子的静止（参考）密度；当 $\rho_i > \rho_i^0$ 时压强为正，产生排斥力，防止粒子过度聚集。
- $\mathbf{F}_i^{\text{pressure}}$：作用在粒子 $i$ 上的压力，方向沿核函数梯度 $\nabla W$；$\nabla W$ 指向 $W$ 减小的方向，通过符号约定使相邻粒子在高压时相互推开。
- 公式的作用：把"密度差"转成"受力"，再配合外力（重力）与黏性力，经 $\ddot{\mathbf{x}}_i = \mathbf{F}_i / m_i$ 积分更新粒子位置与速度，即完成一次时间步。SPH 的样本即粒子，粒子的运动即流体的运动，这就是"纯点式流体仿真"的含义。

> 注：本章中 SPH 内容与第 7 章（Müller-Fischer 部分）的具体分工、以及本章是否给出与上式不完全相同的公式形式（如黏性项、表面张力项、核函数的具体类型），请以原书为准；此处按 SPH 的标准形式讲解其含义。

### 8.5 基于点的交互式可视化（Interactive Point-Based Visualization）

在科学可视化（scientific visualization）中，点云与点式绘制承担着"以最少的数据表达最多的信息"的角色。大规模体数据（医学 CT/MRI、流体计算结果、气象数据）常常超出显存容量，需要**核外（out-of-core）渲染**：只把当前视点需要的数据块（子体积、八叉树节点、点块）从磁盘/网络缓存到显存中，其余部分按层级近似或被忽略。前面 8.1 节讨论的层次结构与 8.2 节的层级点云，正是这种"按需加载 + 层级替换"的基础。

在交互式绘制方面，GPU 点绘制（point sprites）让每个点可以携带一个核函数足迹，从而以点的方式绘制体积数据，而不必生成大量代理几何；扫描得到的点云模型可以借助 **QSplat**（Rusinkiewicz & Levoy, 2000）一类的层次点云结构在交互帧率下浏览，QSplat 的树形层次与屏幕误差驱动的遍历策略，为后续的 LOD 点渲染提供了经典范式。Reina 与 Ertl 关于 GPU 点式体绘制与交互式可视化的工作，则强调把体数据的 splatting 转移到可编程图形管线上，在保持交互帧率的同时提供不错的图像质量。

若用**屏幕误差预算**来形式化这种交互式 LOD 的选择，可以写为：

$$
\sum_{i \in \mathcal{V}} N_i(\tau) \le N_{\text{budget}}, \qquad
\max_{i \in \mathcal{V}} e_i^{\text{screen}} \le \varepsilon
$$

其中 $\mathcal{V}$ 为所选节点集合，$N_i(\tau)$ 为节点 $i$ 在当前误差阈值 $\tau$ 下所含点数，$N_{\text{budget}}$ 为交互帧率允许的点数预算，$e_i^{\text{screen}}$ 为节点 $i$ 的屏幕误差，$\varepsilon$ 为允许误差。

- $\mathcal{V}$：当前视点下被展开渲染的节点集合（八叉树/树形点云中的一组节点）。
- $N_i(\tau)$：节点 $i$ 在当前误差阈值 $\tau$ 下所含的点数（或 splat 数）。
- $N_{\text{budget}}$：交互帧率所允许的点/绘制预算。
- 公式的作用：把"交互性能"与"画面误差"放在同一个约束里；实现上通常用优先队列按屏幕误差从大到小展开节点，直到预算用完或误差满足 $\varepsilon$，这正是 QSplat 之类系统的基本遍历策略。

> 注：QSplat 并非本书作者所提出，此处作为背景对照；关于本章是否具体讨论了 out-of-core 点渲染或 QSplat，笔者不能完全确认，请以原书为准。

### 8.6 应用与软件（Applications and Pointshop3D）

基于点的表示在**应用层面**的落脚点之一，是面向艺术创作与几何编辑的软件系统。**Pointshop3D**（Zwicker、Pauly、Gross 等，2002 年前后）是一个具有代表性的开源点云编辑工具，它直接以点集作为几何与属性的载体，提供了一整套面向点云的建模与绘制功能：**过程式编辑（procedural editing）**，即用程序化的操作符对点云的属性与几何进行编辑；**雕刻（sculpting）**，用笔刷直接"推拉"点云的局部表面；**绘画（painting）**，在点云的属性（颜色、法向、材质参数）上进行笔刷式修改；**滤镜（filters）**，例如对点云做平滑、锐化或特征增强；**布尔运算（Boolean operations）**，对多个点云或点云与网格之间做并、交、差；以及**动画（animation）**，对点云施加形变与运动。这些功能把点云从"扫描数据的临时表示"扩展成了可以像曲面一样编辑的对象。

在**渲染与扫描应用**方面，点式表示已进入多个实际领域：三维扫描（3D scanning）直接产生点云，点式绘制让扫描结果可以不经网格化直接浏览与编辑；数字米开朗基罗（Digital Michelangelo）一类大型文化遗产数字化项目产生的海量高精度扫描数据，推动了层次点云、out-of-core 渲染与点式 LOD 等技术的发展；文化遗产存档、医学 CT/MRI 可视化、娱乐与数字动画中的扫描和动作捕捉数据，也都是点式表示的常见应用场景。Christensen 在 RenderMan 中的点基透明工作，则说明点式表示已经进入了电影级离线渲染的生产流程。

> 注：本章 8.6 节所涉及的应用清单（数字米开朗基罗、文化遗产、医学、娱乐）是对该领域文献中常见应用的归纳；Pointshop3D 在本章中的具体功能区（雕刻、绘画、滤镜、布尔、动画）请以原书为准，笔者仅能确认该系统整体上提供点云编辑功能。

### 8.7 本章小结
作为"精选专题"，第 8 章把围绕点的关键议题放在同一视野下：**层级结构**（8.1）为视点相关的多分辨率 LOD 提供数据组织基础，屏幕误差与法向方差判据把几何复杂度变成可计算的渲染预算；**体数据的点式绘制**（8.2）表明 splat 同样适用于半透明介质，体渲染积分与离散透射率合成连接了连续模型与逐样本实现；**采样、上采样与压缩**（8.3）给出"多密才够用"的投影判据 $r_p = r f / z \ge \sqrt{2}/2$，并把层次化与渐进传输联系起来；**流体仿真**（8.4）展示粒子化的 SPH 如何用核函数插值替代网格，完成密度、压力与受力计算；**交互式可视化**（8.5）把上述结构放进核外渲染与 GPU 点绘制的场景，统一了误差预算与帧率约束；**软件与应用**（8.6）以 Pointshop3D 和扫描、文化遗产、医学、娱乐等应用，说明点式表示已从"扫描结果的格式"成长为可编辑、可生产的完整技术路线。各小节侧重不同，主线却一致：**点既是几何样本，也是属性载体；围绕点的组织、绘制、采样与仿真，构成了基于点图形学的方法论。**

## 附录 A 公式速查表（按符号）

> 本表汇总正文出现的主要公式，便于复习；每个公式的逐符号详解见对应章节。

| 编号 | 公式 | 含义 | 出处 |
|---|---|---|---|
| (A1) | $G_V(\mathbf{d}) = \frac{1}{2\pi\sqrt{\det V}}\exp\!\left(-\tfrac12 \mathbf{d}^T V^{-1}\mathbf{d}\right)$ | 2D 高斯泼溅核（屏幕空间） | 6.2、1.4、2.3 |
| (A2) | $V_i = r_i^2\,\mathbf{J}_i\mathbf{W}_i\mathbf{W}_i^T\mathbf{J}_i^T$ | 圆盘高斯投影为屏幕椭圆（EWA 核心） | 6.2、1.3、2.3 |
| (A3) | $L(\mathbf{x}) = \sum_i w_i\, G_{V_i}(\mathbf{x}-\mathbf{m}_i)$ | 前向泼溅重建图像 | 6.2、2.3 |
| (A4) | $\mathbf{C} = \sum_j (\mathbf{p}_j-\bar{\mathbf{p}})(\mathbf{p}_j-\bar{\mathbf{p}})^T$，法向=最小特征向量 | 局部 PCA 法向估计 | 3.2.4、4.1 |
| (A5) | $\hat\rho(\mathbf{x}) = \sum_i w_i K\!\left(\frac{\mathbf{x}-\mathbf{p}_i}{h}\right)$ | 核密度估计 | 4.1 |
| (A6) | $f(\mathbf{x}) = \sum_i \theta(\|\mathbf{x}-\mathbf{p}_i\|)\,\mathbf{n}_i\cdot(\mathbf{x}-\mathbf{p}_i)$ | MLS 隐含曲面（零等值面） | 4.2 |
| (A7) | $\mathbf{a}(\mathbf{x}) = \arg\min_{\mathbf{a}}\sum_i w_i(\mathbf{x})(\mathbf{b}(\mathbf{p}_i)^T\mathbf{a}-f_i)^2$ | MLS 加权最小二乘 | 1.4、4.4 |
| (A8) | $\left[\sum_i w_i \mathbf{b}_i\mathbf{b}_i^T\right]\mathbf{a} = \sum_i w_i \mathbf{b}_i f_i$ | MLS 正规方程 | 4.4 |
| (A9) | $\hat f(\mathbf{x})=\frac{\sum_i\theta_i f_i}{\sum_i\theta_i}$ | Shepard / 归一化加权插值 | 4.3 |
| (A10) | $f_{A\cup B}=\min(f_A,f_B)$，$f_{A\cap B}=\max(f_A,f_B)$ | 隐含函数布尔运算 | 5.5 |
| (A11) | $C=\sum_i c_i\alpha_i\prod_{j<i}(1-\alpha_j)$，$\alpha_i=1-e^{-\sigma_i\Delta t}$ | 体绘制 / 透明合成 | 6.5、8.2 |
| (A12) | $C=\int_0^\infty T(t)\sigma(t)c(t)\,dt$，$T(t)=e^{-\int_0^t\sigma}$ | 体渲染积分 | 8.2 |
| (A13) | $\mathbf{f}=m\ddot{\mathbf{x}}$；$\mathbf{v}^{n+1}=\mathbf{v}^n+\Delta t\,\mathbf{f}^n/m$ | 粒子动力学与半隐式 Euler | 7.1 |
| (A14) | $\rho\,(\partial_t\mathbf{u}+(\mathbf{u}\cdot\nabla)\mathbf{u})=-\nabla p+\mu\nabla^2\mathbf{u}+\rho\mathbf{g}$，$\nabla\cdot\mathbf{u}=0$ | Navier–Stokes（不可压） | 7.1 |
| (A15) | $A(\mathbf{x})\approx\sum_j \frac{m_j}{\rho_j}A_j W(\mathbf{x}-\mathbf{x}_j,h)$ | SPH 核插值 | 7.2 |
| (A16) | $\rho_i=\sum_j m_j W(\mathbf{x}_i-\mathbf{x}_j,h)$ | SPH 密度 | 7.2、8.4 |
| (A17) | $p_i=k(\rho_i-\rho_i^0)$ | SPH 状态方程 | 7.2 |
| (A18) | $\mathbf{f}_i^{\text{p}}=-\sum_j m_j\left(\frac{p_i}{\rho_i^2}+\frac{p_j}{\rho_j^2}\right)\nabla W$ | SPH 压力梯度力（对称形式） | 7.2、8.4 |
| (A19) | $r_p = r\,f/z$ | 世界半径到屏幕像素半径 | 8.3、6.6 |
| (A20) | $r_p \ge \tfrac{\sqrt{2}}{2}$ | 无孔洞的最小屏幕足迹判据 | 8.3 |
| (A21) | $e_{\text{screen}} = r f/d$；法向方差 $\sigma_n^2$ | 层次 LOD 细分判据 | 8.1、6.6 |
| (A22) | $f_r(\omega_i,\omega_o)=\frac{dL_o}{dE}$ | BRDF 定义 | 3.3 |
| (A23) | $f_r(\theta_h,\theta_d)\approx\sum_k\mu_k(\theta_h)\psi_k(\theta_d)$ | 外观采集的低维基表示 | 3.3 |
| (A24) | $\boldsymbol{\varepsilon}=\tfrac12(\nabla\mathbf{u}+\nabla\mathbf{u}^T)$，$\boldsymbol{\sigma}=\lambda\,\mathrm{tr}(\boldsymbol{\varepsilon})\mathbf{I}+2\mu\boldsymbol{\varepsilon}$ | 线弹性（无网格变形） | 7.3 |

## 附录 B 符号表与术语表

### B.1 常用符号

| 符号 | 含义 |
|---|---|
| $\mathbf{p}_i, \mathbf{x}_i$ | 第 $i$ 个样本的三维位置 |
| $\mathbf{n}_i$ | 法向（单位向量） |
| $r_i$ | 样本的支撑半径 / surfel 半径 |
| $w_i, \theta(\cdot), K(\cdot)$ | 权重 / 核函数；$h$ 为带宽（核半径） |
| $\mathbf{J}_i$ | 世界→屏幕投影的 Jacobian（2×3） |
| $\mathbf{W}_i$ | 局部→相机坐标的旋转（3×3） |
| $V_i$ | 屏幕空间 2×2 协方差（splat 足迹） |
| $G_V$ | 二维高斯核（协方差 $V$） |
| $\mathbf{m}_i$ | 样本在屏幕上的中心 |
| $\alpha_i, \sigma_i, T$ | 不透明度、消光系数、透射率 |
| $\rho, p, \mu, k$ | 密度、压强、黏度、刚度 / 气体常数 |
| $W(\mathbf{r},h)$ | SPH 光滑核 |
| $m_j, \rho_j$ | 粒子质量与密度 |
| $\mathbf{M}, \mathbf{K}, \mathbf{D}$ | 质量 / 刚度 / 阻尼矩阵 |
| $f, z$ | 像素焦距、深度 |

### B.2 术语表

| 中文 | 英文 | 释义 |
|---|---|---|
| 点式图形学 | point-based graphics | 以离散采样点（而非三角形网格）为表示与绘制单位的图形学方法 |
| 表面元素 / 泼溅面片 | surfel | 携带位置、法向、半径、颜色等属性的点面片 |
| 泼溅 | splatting | 把每个样本投影为屏幕核函数足迹并累加 |
| EWA | Elliptical Weighted Average | 以椭圆高斯足迹做各向异性重采样的泼溅方法 |
| 点集曲面 | point set surface (PSS) | 由点集直接定义的曲面（常由 MLS 给出） |
| 移动最小二乘 | moving least squares (MLS) | 以随查询点变化的权函数做局部加权最小二乘拟合 |
| 核密度估计 | kernel density estimation (KDE) | 用核函数在邻域上统计样本密度 |
| 层次化 LOD | level of detail (LOD) | 依视点/屏幕误差切换不同精度的表示 |
| QSplat | — | 基于八叉树与包围球的层次点渲染算法（Rusinkiewicz & Levoy, 2000） |
| DLOD | differential level of detail | 以局部微分几何为核心的层次点表示（Kalaiah & Varshney, 2001） |
| SPH | Smoothed Particle Hydrodynamics | 无网格粒子法流体/连续介质仿真 |
| 无网格 Galerkin | meshfree Galerkin | 以 MLS 形函数代替有限元网格的求解方法 |
| BRDF | bidirectional reflectance distribution function | 双向反射分布函数 |
| 3D 摄影 | 3D photography | 同时采集几何与外观（颜色/反射） |
| 过程式编辑 | procedural editing | 用程序化操作符在点云上施加编辑 |
| Pointshop3D | — | 点云编辑与绘制软件（Zwicker 等） |

## 附录 C 延伸阅读

与本书章节直接对应的原始文献（便于对照公式出处）：

- **历史**：Levoy & Whitted, *The Use of Points as a Display Primitive*, 1985；Reeves, *Particle Systems*, SIGGRAPH 1983；Westover, *Footprint Evaluation for Volume Rendering*, SIGGRAPH 1990；Grossman & Dally, *Point Sample Rendering*, 1998。
- **surfel / 泼溅**：Pfister, Zwicker, van Baar, Gross, *Surfels: Surface Elements as Rendering Primitives*, SIGGRAPH 2000；Zwicker, Pfister, van Baar, Gross, *Surface Splatting*, SIGGRAPH 2001；Zwicker 等, *EWA Splatting*, IEEE TVCG 2002。
- **层次渲染**：Rusinkiewicz & Levoy, *QSplat: A Multiresolution Point Rendering System for Large Meshes*, SIGGRAPH 2000；Kalaiah & Varshney, *Differential Point Rendering*, 2001；Wimmer & Scheiblauer, *Instant Points*, SPBG 2006。
- **几何处理**：Alexa, Behr, Cohen-Or, Fleishman, Levin, Silva, *Point Set Surfaces*, IEEE Visualization 2001；Pauly, Zwicker, Gross, *Point-Based Multiscale Surface Representation*, ACM TOG 2006；Amenta & Kolluri, *Accurate and Efficient Unions of Balls*, 2001；Guennebaud & Barthe, *Robust MLS 变体*, 2007 前后。
- **编辑与布尔**：Zwicker, Pauly, Knoll, Gross, *Pointshop 3D: An Interactive System for Point-Based Surface Editing*, SIGGRAPH 2002；Adams & Dutré, *Interactive Boolean Operations on Surfel-Bounded Solids*, SIGGRAPH 2003。
- **外观采集**：Matusik, Pfister, Brand, McMillan, *Efficient Isotropic BRDF Measurement*, EGSR 2003；Lensch 等、Weyrich 等的外观采集工作。
- **仿真**：Müller, Charypar, Gross, *Particle-Based Fluid Simulation for Interactive Applications*, SCA 2003；Müller 等, *Meshless Deformations Based on Shape Matching*, SIGGRAPH 2005。
- **透明与渲染**：Klein & Ertl, 面向 GPU 的点/体绘制；Christensen, *Point-Based Global Illumination / Transparency*（RenderMan 系列工作）。

## 说明与免责声明

1. **章节顺序与标题**：第 1–8 章的标题、作者与页码核对自 Crossref 与 Elsevier 的章节元数据（DOI 前缀 `10.1016/B978-012370604-1/…`）。
2. **小节划分**：各章的二级/三级小节编号是本文档为讲解方便所做的梳理（第 8 章的主题归类尤为如此），不一定与原书小标题逐字一致。
3. **公式记号**：公式采用相应原始文献的标准记号（如 Zwicker 等的 EWA 记号、Müller 等的 SPH 记号）。若原书排版有细微差异，以原书为准；凡不确定处已用“> 注：”标出。
4. **无逐字引用**：本文档未引用原书原句，未给出公式页码，亦未复制原书图表。
5. **版权**：原书内容版权归 Elsevier / Morgan Kaufmann 所有，本文档仅供学习参考。

---

*文档生成：基于官方章节元数据 + 公开原始文献整理。*
