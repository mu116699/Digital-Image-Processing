# 颜色空间理论清单：定义、数学原理、物理基础与使用范围

> **怎么读这篇文档（新人先看这里）**
>
> - **想打地基**：第 1 章是全书前置——辐射度学、光度学、色度学三门学科，单位怎么换算，以及颜色空间怎么从这三门学科长出来。读完第 1 章，后面每一章都能找到它的物理出处。
> - **只想快速建立概念**：读第 1、2、4、18、19 章，再跳到第 17 章“怎么选”。
> - **想弄清某个颜色空间的公式**：第 5–16 章是正文，按「标准层 → 设备层 → 视觉层 → 压缩层 → 工业层」五层组织，结构统一为「定义 → 数学 → 直觉 → 使用范围」。
> - **被“亮度”绕晕了**：直接去第 1 章，1.1 有三个问题定坐标，1.10 有一页速查。
> - **符号约定**：全文 $R,G,B$ 指 **0–1 的线性光**，$R',G',B'$ 指 **伽马编码后的数值**；凡出现 $\int S(\lambda)\cdots d\lambda$，被积函数 $S(\lambda)$ 都是“每纳米的光谱量”。第 6 章会解释为什么必须区分这两种。
> - 读完第 6 章后再回头看第 3 章，会顺很多：**光谱 → 三刺激值 → 线性 RGB → 编码值** 是一条链，每一环都在丢信息。

## 1. 光学基础：辐射度学、光度学、色度学与颜色空间

> 颜色空间不是凭空定义的坐标。它下面压着三门学科：**辐射度学**（光有多少能量，单位 W）、**光度学**（人眼觉得有多少光，单位 lm）、**色度学**（这是什么颜色，无量纲）。三门学科各有一套量、一套单位、一套公式，而颜色空间就是把这些量组织成坐标的方式。
>
> 这一章是全书的地基：先把三门学科**分别**讲清楚（1.2–1.4），再讲它们怎么接起来（1.5）；然后进入两个实际使用这些量的圈子——**计算机图形学**（把光算成像素）和**计算机视觉**（把像素反推成光），把三套术语对齐，把局部着色与全局着色的公式讲透（1.6）；接着处理“亮度”这个词在物理量、信号值、感知量三层里的七八种含义（1.8）；最后回到颜色空间本身——哪些是基础空间、哪些是扩展空间、它们和这三门学科是什么关系（1.9），并用一节小结把后面各章串起来（1.11）。
>
> **按目的跳读**：
>
> | 你的目的 | 读哪几节 |
> |---|---|
> | 只想快速分清几个“亮度”词 | 1.1 → 1.10 一页速查 |
> | 要写论文/做实验，需要公式和单位 | 1.2 → 1.3 → 1.4 → 1.5 |
> | 做渲染、相机仿真、HDR | 1.2 → 1.3 → 1.6.2 → 1.6.4 → 1.8.4 |
> | 读图形学书，被 radiosity / exitance 搞晕 | 1.6.1 → 1.6.3 |
> | 读 CV 论文，被 $L$、$I$、$R$ 搞晕 | 1.6.5 → 1.8.5 → 1.8.6 |
> | 调色、做 UI、写颜色描述 | 1.8.3 → 1.8.8 |
> | 想知道颜色空间从哪来、怎么分类 | 1.4 → 1.5 → 1.9 → 1.11 |
> | 想知道网上/AI 的说法哪里错 | 1.8.8 |

**全章结构**：

```mermaid
graph TD
    A["1.1 三个问题定坐标<br/>五分钟入门"] --> B["1.2 辐射度学<br/>W 系，纯物理"]
    B --> C["1.3 光度学<br/>lm 系，加人眼权重"]
    C --> D["1.4 色度学<br/>XYZ，无量纲"]
    D --> E["1.5 三者的关系<br/>同一束光，三个问题"]
    E --> F["1.6 图形学与视觉<br/>术语 · 局部/全局着色 · 单位流水线"]
    F --> G["1.7 提纲对照"]
    G --> H["1.8 物理层 → 信号层 → 感知层<br/>术语与判断"]
    H --> I["1.9 颜色空间与三门学科<br/>基础空间 vs 扩展空间"]
    I --> J["1.10–1.11 一页速查 + 本章小结"]
```

### 1.1 五分钟入门：三个问题定坐标

#### 1.1.1 三个问题

拿到任何一个“亮度”，按顺序问三个问题，就能把它归到唯一的一层：

| 顺序 | 问题 | 回答“是” | 回答“否” |
|---|---|---|---|
| 1 | 这个数**能用仪器直接测**吗？ | **物理量**：radiance、luminance、illuminance、luminous intensity、luminous flux | 进入问题 2 |
| 2 | 这个数是**存进文件/码流里的编码值**吗？ | **信号量**：$Y'$、$V$、$L$（HSL）、$I$（HSI）、$f$、$c(x)$ | 进入问题 3 |
| 3 | 这个数描述的是**“看起来多亮”**吗？ | **感知量**：brightness（绝对）、lightness（相对白） | 它可能不是亮度，而是对比度、彩度、色温 |

三个问题的分界线：

- **物理量**与观察者无关，换个人测、换个房间测，数值不变；
- **信号量**与设备相关，换个相机、换个编码标准，数值就变；
- **感知量**与观察者状态相关，同一个人换个适应状态，判断就变。

#### 1.1.2 一张图：光从灯到大脑

```mermaid
graph TD
    SRC["光源<br/>Φ_v 光通量 lm<br/>I_v 发光强度 cd"] -->|"距离 d、夹角 θ"| EV["照度 E_v<br/>lx"]
    EV -->|"反射率 ρ / 透射率 τ"| LV["光亮度 L_v<br/>cd/m²"]
    LV -->|"镜头、光圈、曝光、传感器"| F["图像强度 f = i·r"]
    F -->|"响应函数 g"| C["相机响应 c(x)<br/>像素值"]
    C -->|"伽马域加权"| LUMA["luma Y'"]
    LV -->|"眼睛的光学成像"| RET["视网膜照度"]
    RET -->|"视锥/视杆的光谱响应"| NEU["神经信号"]
    NEU -->|"大脑解释（含照明估计）"| PERC["brightness（绝对）<br/>lightness（相对白）"]
```

这张图是全节的骨架。**左边是物理，中间是信号，右边是感知**；每跨一条边界，就换一套术语、换一套单位、换一种测法。

#### 1.1.3 三个日常场景先建立直觉

| 场景 | 光路与数值 | 关键量 | 你会怎么描述 |
|---|---|---|---|
| 办公室看白纸 | 灯 800 lm → 桌面 500 lx → 白纸 $\rho = 0.8$ → $L_v \approx 127$ cd/m² | $E_v$、$\rho$、$L_v$ | “纸是白的” → 这是 **lightness** |
| 阳光下看手机 | 屏幕自发光 $L_v = 300$ nit；环境 $10^5$ lx 在屏幕上反射出上千 cd/m² 的眩光（按 $\rho\approx0.05$ 估算约 $1.6\times10^3$） | 屏幕 $L_v$、反射 $L_v$、对比度 | “屏幕看不清” → 这是**对比度**下降，不是屏幕变暗 |
| 夜晚路灯下的白墙 | 路灯 10 lx → 白墙 $\rho = 0.8$ → $L_v \approx 2.5$ cd/m² | $E_v$、$L_v$ | “墙还是白的” → **lightness 不变**，但 brightness 很低 |

三个场景说明同一件事：**同一个物体，物理量可以差几十倍甚至上千倍，而 lightness 判断几乎不变。** 这就是后面所有辨析的出发点。

#### 1.1.4 英文定义与中文含义对照

中文译名不统一，所以先看英文定义。下表是 CIE 国际照明词汇（CIE S 017）与现代教材用法的**改写**，不是原文引用；第三列给出中文含义，避免只记住一个译名却不知道它到底在说什么。

| 英文术语 | 英文定义（改写） | 中文含义 | 关键限定词 | 中文术语 |
|---|---|---|---|---|
| **radiance** | Radiant flux emitted, reflected, transmitted or received per unit projected area per unit solid angle. | 沿某个方向、每单位投影面积、每单位立体角上通过的**辐射功率**。它是纯能量的量，还没按人眼灵敏度加权。 | 纯物理，未按人眼加权 | 辐射亮度 |
| **luminance** | Luminous flux per unit projected area per unit solid angle, in a given direction; radiance weighted by $V(\lambda)$. | 把 radiance 按人眼视见函数加权后的结果：沿某个方向、每单位投影面积、每单位立体角上有多少“人眼觉得有用的光”。 | 物理、有方向、可测 | 光亮度 |
| **illuminance** | Luminous flux incident on a surface per unit area. | **落到**单位面积表面上的光通量。它描述“这个面收到多少光”，不描述光源本身朝某方向有多强。 | 物理、入射、可测 | 照度 |
| **illumination** | The act or condition of lighting; in image formation, the spatially varying incident light field $i(x)$. | 照明的行为或条件；在图像形成模型里，指**空间变化的入射光场**，即每个像素位置上“有多少光落下来”。 | 条件/场，不是量 | 照明、光照 |
| **illuminant** | A light source with a defined spectral power distribution. | 具有确定**光谱功率分布**的光源定义，例如 D65。它描述“用什么光谱的光在照”，不描述强弱。 | 光源的光谱定义 | 照明体 |
| **brightness** | The attribute of a visual perception according to which an area appears to emit, transmit or reflect more or less light. | 视觉感受的属性：一个区域**看起来**发出、透过或反射了多少光。它是主观的、绝对的，任何区域都适用。 | 感知、绝对、**任何区域** | 视亮度 |
| **lightness** | The brightness of an area judged relative to the brightness of a similarly illuminated area that appears white or highly transmitting. | 在**同样照明**条件下，把一个区域的 brightness 与“看起来是白（或高透射）”的区域相比之后得到的**判断**。 | 感知、相对白 | 明度 |
| **luma** | The weighted sum of gamma-coded $R',G',B'$, used as a video signal that resembles luminance. | 对**伽马编码后**的 $R'$、$G'$、$B'$ 做加权求和得到的视频信号分量。它“像”luminance，但不是物理量。 | 信号、非线性 | 亮度信号 |
| **value** | The coordinate along the light–dark axis in HSV/HSB or Munsell. | HSV/HSB 或 Munsell 体系里“从黑到白”这条轴的**坐标**。不同体系公式不同，都不是感知均匀的明度。 | 坐标，定义随空间而变 | 明度/亮度值 |
| **contrast** | The degree of difference in luminance or lightness between two areas. | 两个区域之间在 luminance 或 lightness 上的**差异程度**。它描述关系，不描述某个区域有多亮。 | 关系量，不是亮度 | 对比度 |

四条最容易读错的限定词：

1. **brightness 不限于自发光物体。** CIE 的定义是 "an area appears to emit, transmit or reflect"——白纸、墙面、屏幕都适用。说“brightness 只用于光源”是常见的过度简化。
2. **lightness 不是“反射率的感知”。** 它是“与同样照明下的白相比”的亮度判断。对哑光表面，它与反射率高度相关，但它是**相对亮度判断**，不是反射率读数。
3. **luminance 不是 brightness 的唯一决定因素。** 它是最主要的物理相关量，但 brightness 还受适应状态、背景、面积、饱和度（Helmholtz–Kohlrausch 效应）影响。
4. **luminance 不只来自反射。** 自发光（灯、屏幕）、反射（纸、墙）、透射（毛玻璃、雾）都产生 luminance；反射率 $\rho$ 只是反射那一支的系数，且无量纲。

一句话英文记忆：

> **Illuminance goes in, luminance comes out, brightness is what you see, lightness is what you see relative to white.**

对应的中文记忆：

> **照度是落进来的，光亮度是射出去的；brightness 是眼睛觉得多亮，lightness 是跟白纸比算多亮。**

### 1.2 辐射度学：只算能量的“光”

辐射度学（radiometry）是纯物理的：它只问“有多少能量通过”，完全不考虑人眼。所有量的单位都由 **W（瓦特）** 派生出来，几何因子只有两个——**立体角 sr** 和 **面积 m²**。

#### 1.2.1 六个辐射度学量

| 量 | 英文 | 符号 | 公式 | 单位 | 光路位置 |
|---|---|---|---|---|---|
| 辐射能 | radiant energy | $Q_e$ | $\int \Phi_e\,dt$ | J | 一段时间内的总能量 |
| 辐射通量 | radiant flux | $\Phi_e$ | $dQ_e/dt$ | W | 穿过一个面，不分方向 |
| 辐射强度 | radiant intensity | $I_e$ | $d\Phi_e/d\Omega$ | W/sr | 从光源射向某个方向 |
| 辐照度 | irradiance | $E_e$ | $d\Phi_e/dA$ | W/m² | 落到表面上（入射） |
| 辐射出射度 | radiant exitance | $M_e$ | $d\Phi_e/dA$ | W/m² | 从表面射向整个半球 |
| 辐射亮度 | radiance | $L_e$ | $d^2\Phi_e/(dA\cos\theta\,d\Omega)$ | W/(sr·m²) | 沿某个方向离开（或到达）某点 |

> 这六个量是**纯物理**的，与观察者无关。1.3 会给出结构相同的六个光度学量，但**“公式一字不改”只对其中四条成立**：$I$、$E$、$M$、$L$ 都是对 $\Phi$ 做几何微分，把下标 $e$ 换成 $v$、把 W 换成 lm 即可；而 $\Phi$ 本身要换成光谱加权积分 $\Phi_v = K_m\int\Phi_{e,\lambda}V(\lambda)\,d\lambda$——**人眼只在这一步进入**，其余四个量都是在它之上做纯几何运算。逐项对照见 1.3.6。

**（1）辐射能 $Q_e$**

$$
Q_e = \int \Phi_e\,dt \quad [\mathrm{J}]
$$

- $Q_e$：辐射能，单位焦耳（J）
- $\Phi_e$：辐射通量（W）
- $t$：时间（s）
- 实例：1 W 的激光照 1 s，$Q_e = 1$ J
- 注意：$Q_e$ 是六个量里唯一带时间维的，其余五个都是“功率”或“功率密度”

**（2）辐射通量 $\Phi_e$**

$$
\Phi_e = \frac{dQ_e}{dt} \quad [\mathrm{W}]
$$

- $\Phi_e$：辐射通量，单位瓦特（W）
- $dQ_e$：$dt$ 时间内通过的能量
- 实例：60 W 白炽灯的电功率几乎全部变成辐射功率（大部分在红外），约 53 W；9 W LED 约 2.7 W
- 关键：$\Phi_e$ 与面积、方向都无关，是“总量”

**（3）辐射强度 $I_e$**

$$
I_e = \frac{d\Phi_e}{d\Omega} \quad [\mathrm{W/sr}]
$$

- $I_e$：辐射强度，单位 W/sr
- $d\Phi_e$：某个方向上、立体角 $d\Omega$ 内发出的辐射通量
- $d\Omega$：立体角元（sr）；整个球面是 $4\pi$ sr
- 实例：各向同性 1 W 光源，$I_e = 1/(4\pi) \approx 0.08$ W/sr
- 关键：$I_e$ 是**光源**的属性，**与距离无关**

**（4）辐照度 $E_e$**

$$
E_e = \frac{d\Phi_e}{dA} \quad [\mathrm{W/m^2}]
$$

- $E_e$：辐照度，单位 W/m²
- $d\Phi_e$：**入射到**面元 $dA$ 上的辐射通量
- $dA$：面元面积（m²）
- 实例：地面太阳辐照度约 1000 W/m²（AM1.5）；大气层顶 1361 W/m²
- 关键：$E_e$ 是**被照表面**的属性，**随距离平方衰减**
- 点光源垂直照射：$E_e = I_e/d^2$；斜射再乘 $\cos\theta$

**（5）辐射出射度 $M_e$**

$$
M_e = \frac{d\Phi_e}{dA} \quad [\mathrm{W/m^2}]
$$

- $M_e$：辐射出射度，单位 W/m²
- $d\Phi_e$：**离开**面元、射向整个半球的总辐射通量
- 实例：白纸在 1000 W/m² 下（$\rho = 0.8$）约 800 W/m²
- 关键：与 $E_e$ **同量纲但方向相反**——$E_e$ 是“进来的”，$M_e$ 是“出去的总和”
- 朗伯面：$M_e = \rho E_e$（反射）或 $M_e = \tau E_e$（透射）

**（6）辐射亮度 $L_e$**

$$
L_e = \frac{d^2\Phi_e}{dA\cos\theta\,d\Omega} \quad [\mathrm{W/(sr\cdot m^2)}]
$$

- $L_e$：辐射亮度，单位 W/(sr·m²)
- $dA\cos\theta$：**投影面积**——斜着看时“看起来”的面积变小
- 等价写法：$L_e = dI_e/(dA\cos\theta)$，即“单位投影面积上的辐射强度”
- 实例：太阳表面约 $1.5\times10^7$ W/(sr·m²)；白纸在晴天约 255 W/(sr·m²)
- 关键性质：**在无吸收、无散射的介质中，$L_e$ 沿光线传播方向不变**——这是渲染方程以它为主角的根本原因（1.8.4）

#### 1.2.2 立体角、投影面积与几何因子

辐射度学的所有“难”都集中在两个几何因子上：**立体角**和**投影面积**。

**（1）立体角 $\Omega$**

$$
\Omega = \frac{A}{r^2}\ \mathrm{sr}
$$

- $\Omega$：立体角，单位球面度（sr）
- $A$：球面上被截出的面积（m²）
- $r$：球半径（m）
- 整个球面：$4\pi$ sr；半球：$2\pi$ sr
- 圆锥（半顶角 $\alpha$）：$\Omega = 2\pi(1-\cos\alpha)$；小角度时 $\Omega \approx \pi\alpha^2$

**（2）投影面积 $dA\cos\theta$**

- 面元 $dA$ 斜对观察方向时，**看起来**的面积是 $dA\cos\theta$
- $\theta$：面元法线与观察方向的夹角
- 这就是 $L_e$ 定义里那个 $\cos\theta$ 的来历：亮度按“看起来多大”算，不按“实际多大”算
- 推论：**同一块面，正对着看最亮，斜着看不变暗**——因为 $dA\cos\theta$ 和 $d\Omega$ 同步变小

**（3）半球积分：$\pi$ 从哪来**

$$
\int_{\text{半球}}\cos\theta\,d\omega
= \int_0^{2\pi}\!\!\int_0^{\pi/2}\cos\theta\,\sin\theta\,d\theta\,d\varphi
= \pi\ \mathrm{sr}
$$

- $\theta$：与法线的夹角
- $\varphi$：方位角
- $\sin\theta\,d\theta\,d\varphi$：球坐标下的立体角元
- 结果 $\pi$ 的量纲是 **sr**，不是无量纲的 3.14
- 所以朗伯面 $M_e = \pi L_e$ 里的 $\pi$ 就是“$\pi$ 球面度”

#### 1.2.3 公式链：从 Φ_e 一路推到 L_e

以“太阳照白纸”为例，全程只用 W 系。

**第一步：太阳表面有多亮**

$$
L_e = \frac{E_e}{\Omega_\odot}
= \frac{1000}{6.8\times10^{-5}}
\approx 1.5\times10^{7}\ \mathrm{W/(sr\cdot m^2)}
$$

- $E_e \approx 1000$ W/m²：地面太阳辐照度（AM1.5）
- $\Omega_\odot \approx 6.8\times10^{-5}$ sr：太阳的立体角（角直径 $0.533°$）
- 这一步是“W/m² → W/(sr·m²)”，除以立体角
- 大气层外按 1361 W/m² 算是 $2.0\times10^7$；地面因大气消光降到 $1.5\times10^7$

**第二步：白纸收到多少**

$$
E_e = 1000\ \mathrm{W/m^2}
$$

- 辐照度计读数就是它
- 若太阳斜射（天顶角 $z$），$E_e = E_{e,\perp}\cos z$

**第三步：白纸反射出多少**

$$
M_e = \rho E_e = 0.8 \times 1000 = 800\ \mathrm{W/m^2}
$$

- $\rho = 0.8$：白纸反射率（无量纲）
- $M_e$：射向整个半球的辐射出射度

**第四步：沿视线方向有多亮**

$$
L_e = \frac{M_e}{\pi} = \frac{800}{\pi} \approx 255\ \mathrm{W/(sr\cdot m^2)}
$$

- $\pi$：半球积分 $\int\cos\theta\,d\omega = \pi$ sr（1.2.2）
- 合并：$L_e = \rho E_e/\pi$

**整条链**：

$$
\underbrace{L_{e,\odot}}_{\text{太阳表面}}
\xrightarrow{\ \times\Omega_\odot\ }
\underbrace{E_e}_{\text{地面}}
\xrightarrow{\ \times\rho\ }
\underbrace{M_e}_{\text{纸面出射}}
\xrightarrow{\ \div\pi\ }
\underbrace{L_e}_{\text{纸面亮度}}
$$

- 每一步只做一次乘除，单位里的 sr 和 m² 在积分里进进出出，**W 始终不变**
- 光度学版见 1.3.3，把 W 换成 lm 即可——这条链全是几何运算，不涉及 $V(\lambda)$

#### 1.2.4 每个量的实例：它说的是哪一段光路

| 量 | 符号 | 在光路的哪一段 | 具体实例 | 它**不是** |
|---|---|---|---|---|
| 辐射能 | $Q_e$ | 一段时间内的总量 | 1 W 激光照 1 s = 1 J | 不是功率 |
| 辐射通量 | $\Phi_e$ | 穿过某个截面，不分方向 | 60 W 白炽灯约 53 W 辐射功率（大部分红外）；9 W LED 约 2.7 W | 不是“亮度”：与面积、方向都无关 |
| 辐射强度 | $I_e$ | 从光源射向某个方向 | 各向同性 1 W 光源约 0.08 W/sr | 不是辐照度：它是**光源**的属性，与距离无关 |
| 辐照度 | $E_e$ | 落到表面上（入射） | 地面太阳 1000 W/m²；大气层顶 1361 W/m² | 不是光源辐射强度：它随距离平方衰减 |
| 辐射出射度 | $M_e$ | 从表面射向整个半球 | 白纸在 1000 W/m² 下约 800 W/m² | 不是辐射亮度：它把半球所有方向加在一起 |
| 辐射亮度 | $L_e$ | 沿某个方向离开（或到达）某点 | 太阳表面 $1.5\times10^7$ W/(sr·m²)；白纸约 255 W/(sr·m²) | 不是反射率：自发光、反射、透射都贡献 $L_e$ |

**一张 A4 白纸放在 1000 W/m² 的阳光下**，五个量分别是多少：

| 量 | 计算 | 数值 |
|---|---|---|
| 辐照度 $E_e$ | 辐照度计读数 | 1000 W/m² |
| 落到纸上的辐射通量 $\Phi_e$ | $E_e \times A = 1000 \times 0.0624\ \mathrm{m^2}$ | 约 62 W |
| 反射率 $\rho$ | 白纸的物性 | 0.8 |
| 辐射出射度 $M_e$ | $\rho E_e = 0.8 \times 1000$ | 800 W/m² |
| 辐射亮度 $L_e$ | $M_e/\pi = 800/\pi$ | 约 255 W/(sr·m²) |

同一张纸换成黑绒（$\rho = 0.04$）：$E_e$ 仍是 1000 W/m²，$M_e$ 降到 40 W/m²，$L_e$ 降到约 12.7 W/(sr·m²)。**辐照度没变，辐射亮度变了**——这就是 $\rho$ 在公式里的位置。

#### 1.2.5 典型量级

| 场景 | 辐照度 $E_e$ | 辐射亮度 $L_e$ |
|---|---|---|
| 大气层顶（太阳常数） | 1361 W/m² | — |
| 晴天正午地面 | 约 1000 W/m² | 白纸约 255 W/(sr·m²) |
| 阴天户外 | 约 100–300 W/m² | — |
| 办公室（500 lx，$\eta_v \approx 300$） | 约 1.7 W/m² | 白纸约 0.42 W/(sr·m²) |
| 满月夜（0.25 lx） | 约 $8\times10^{-4}$ W/m² | — |
| 星光夜（0.001 lx） | 约 $3\times10^{-6}$ W/m² | — |
| 太阳表面 | — | 约 $1.5\times10^7$ W/(sr·m²) |
| 白炽灯灯丝（2800 K 黑体） | — | 约 $1.1\times10^6$ W/(sr·m²) |
| 夜空 | — | 约 $10^{-6}$ W/(sr·m²) |

> 换算依据：$E_e \approx E_v/\eta_v$，$\eta_v$ 取 300 lm/W（白光 LED）或 100 lm/W（太阳）。数量级用来建立直觉即可，不同资料会有差异。

### 1.3 光度学：加了人眼权重的“光”

光度学（photometry）在辐射度学上只做了一件事：**按人眼灵敏度加权**。同一个 1 W，555 nm 的绿光值 683 lm，450 nm 的蓝光只值 26 lm。所以光度学的单位不是 W 的简单换算，而是“W × 一条曲线”的积分。

#### 1.3.1 视见函数 V(λ) 与 K_m

- **辐射度学（radiometry）**：只算能量，不管人眼。单位 W、W/sr、W/(sr·m²)、W/m²。
- **光度学（photometry）**：用视见函数 $V(\lambda)$ 对辐射量加权，换算成“人眼觉得有多少光”。单位 lm、cd、cd/m²、lx。

两套量的换算公式：

$$
X_v = K_m \int_{380}^{780} X_e(\lambda)\, V(\lambda)\, d\lambda
$$

逐项含义：

- $X_v$：光度学量（如光通量 $\Phi_v$、光亮度 $L_v$），下标 $v$ 表示 visual
- $X_e(\lambda)$：对应的**光谱**辐射量，即“每纳米波长上有多少能量”，下标 $e$ 表示 energy
- $V(\lambda)$：CIE 明视觉视见函数，无量纲，峰值 1 在 555 nm，两端趋近 0
- $K_m \approx 683$ lm/W：最大光谱光视效能，把瓦特换算成流明的比例常数
- 积分区间 380–780 nm：可见光范围，区间外 $V(\lambda) \approx 0$，贡献可忽略

两个要点：

1. **同一个辐射功率，不同波长换算出的流明数差很多。** 1 W 的 555 nm 绿光 = 683 lm；1 W 的 450 nm 蓝光只有约 26 lm（$V(450) \approx 0.038$）。
2. **暗视觉用另一条曲线。** 暗视觉视见函数 $V'(\lambda)$ 峰值在 507 nm，这就是浦肯野效应（暗处蓝色显得更亮）的物理基础。

> $V(\lambda)$ 的数值表在 CIE 015 里，1 nm 间隔；工程上常用 5 nm 表。$\int V(\lambda)\,d\lambda \approx 106.9$ nm，这个数在算等能白的光视效能时会用到（1.3.7）。

#### 1.3.2 六个光度学量

先看总表，再逐个展开。

| 量 | 英文 | 符号 | 公式 | 单位 | 光路位置 |
|---|---|---|---|---|---|
| 光通量 | luminous flux | $\Phi_v$ | $K_m \int \Phi_e(\lambda) V(\lambda) d\lambda$ | lm | 穿过一个面，不分方向 |
| 发光强度 | luminous intensity | $I_v$ | $d\Phi_v / d\Omega$ | cd = lm/sr | 从光源射向某个方向 |
| 照度 | illuminance | $E_v$ | $d\Phi_v / dA$ | lx = lm/m² | 落到表面上（入射） |
| 光出射度 | luminous exitance | $M_v$ | $d\Phi_v / dA$ | lm/m² | 从表面射向整个半球 |
| 光亮度 | luminance | $L_v$ | $d^2\Phi_v / (dA\cos\theta\, d\Omega)$ | cd/m² = nit | 沿某个方向离开（或到达）某点 |
| 反射率 | reflectance | $\rho$ | $\Phi_{\text{反射}} / \Phi_{\text{入射}}$ | 无量纲 0–1 | 表面把入射光反射回去的比例 |

> 单位与辐射度学**一一对应**：lm↔W、cd↔W/sr、lx↔W/m²、cd/m²↔W/(sr·m²)。但**公式并非全部一字不改**——只有 $I_v$、$E_v$、$M_v$、$L_v$ 这四条与辐射度学版逐字相同（它们只是对 $\Phi_v$ 做几何微分）；$\Phi_v$ 本身是光谱加权积分，与 $\Phi_e = dQ_e/dt$ 形式完全不同。第（6）项反射率 $\rho$ 是两套系统通用的无量纲比值，**不是光度学专有量**，不参与这套对应；辐射能 $Q_e$ 的对应物是光能 $Q_v = \int\Phi_v\,dt$ [lm·s]，本表未列，见 1.3.6。对应规则见 1.3.6，渲染管线见 1.6.4。

**（1）光通量 $\Phi_v$**

$$
\Phi_v = K_m \int_{380}^{780} \Phi_e(\lambda)\, V(\lambda)\, d\lambda \quad [\mathrm{lm}]
$$

- $\Phi_v$：光通量，单位流明（lm），描述“这个光源总共发出多少**人眼能看见**的光”
- $\Phi_e(\lambda)$：光谱辐射通量，单位 W/nm，是纯物理量
- $V(\lambda)$：视见函数，把“能量”折算成“视觉当量”
- $K_m = 683$ lm/W：换算常数
- 实例：60 W 白炽灯约 800 lm；9 W LED 灯泡同样 800 lm；投影仪标称 3000 lm；蜡烛约 12 lm
- 注意：$\Phi_v$ 与面积、方向都无关，所以它**不是**“亮度”

**（2）发光强度 $I_v$**

$$
I_v = \frac{d\Phi_v}{d\Omega} \quad [\mathrm{cd} = \mathrm{lm/sr}]
$$

- $I_v$：发光强度，单位坎德拉（cd）
- $d\Phi_v$：在某个方向上、立体角 $d\Omega$ 内发出的光通量
- $d\Omega$：立体角元，单位球面度（sr）；整个球面是 $4\pi$ sr
- 实例：蜡烛约 1 cd（“1 烛光”的由来）；5 mm 指示 LED 约几十 mcd 到几 cd；手电筒轴向约 $10^4$ cd
- 关键：$I_v$ 是**光源**的属性，**与距离无关**。同一个手电筒，在 1 m 和 10 m 处 $I_v$ 都是 $10^4$ cd，变的是照度
- 各向同性光源：$I_v = \Phi_v / (4\pi)$

**（3）照度 $E_v$**

$$
E_v = \frac{d\Phi_v}{dA} \quad [\mathrm{lx} = \mathrm{lm/m^2}]
$$

- $E_v$：照度，单位勒克斯（lx）
- $d\Phi_v$：**入射到**面元 $dA$ 上的光通量
- $dA$：面元面积，单位 m²
- 实例：晴天户外 $10^5$ lx；阴天 $10^3$–$10^4$ lx；办公室 500 lx；满月夜 0.25 lx；星光夜 0.001 lx
- 关键：$E_v$ 是**被照表面**的属性，**随距离平方衰减**
- 点光源垂直照射时：$E_v = I_v / d^2$；斜射时再乘 $\cos\theta$

**（4）光出射度 $M_v$**

$$
M_v = \frac{d\Phi_v}{dA} \quad [\mathrm{lm/m^2}]
$$

- $M_v$：光出射度，单位 lm/m²
- $d\Phi_v$：**离开**面元、射向整个半球空间的总光通量
- $dA$：面元面积
- 实例：白纸在 500 lx 下约 400 lm/m²；LED 面板每平方米出射的光通量
- 关键：与 $E_v$ **同量纲但方向相反**——$E_v$ 是“进来的”，$M_v$ 是“出去的总和”
- 朗伯面：$M_v = \rho E_v$（反射）或 $M_v = \tau E_v$（透射）

**（5）光亮度 $L_v$**

$$
L_v = \frac{d^2\Phi_v}{dA \cos\theta \, d\Omega} \quad [\mathrm{cd/m^2} = \mathrm{nit}]
$$

- $L_v$：光亮度，单位 cd/m²，工程上也叫 nit
- $d^2\Phi_v$：沿给定方向、在立体角 $d\Omega$ 内、穿过面元 $dA$ 的光通量
- $dA$：面元面积
- $\theta$：面元法线与观察方向的夹角
- $dA\cos\theta$：**投影面积**（projected area）——斜着看时“看起来”的面积变小
- $d\Omega$：观察方向上的立体角元
- 等价写法：$L_v = dI_v / (dA\cos\theta)$，即“单位投影面积上的发光强度”
- 实例：显示器白 200–300 nit；白纸在 500 lx 下约 127 cd/m²；太阳表面 $1.6\times10^9$ cd/m²；夜空约 $10^{-4}$ cd/m²
- 关键性质：**在无吸收、无散射的介质中，$L_v$ 沿光线传播方向不变**。这就是为什么“远处的东西不会因为远而变暗”——变的是它在视网膜上成像的面积，不是 $L_v$

**（6）反射率 $\rho$**

$$
\rho = \frac{\Phi_{\text{反射}}}{\Phi_{\text{入射}}} \quad [\text{无量纲}]
$$

- $\rho$：反射率（reflectance），也叫反照率（albedo）
- $\Phi_{\text{反射}}$：被表面反射回去的光通量
- $\Phi_{\text{入射}}$：落到表面上的光通量
- 实例：雪 0.9；白纸 0.8；中性灰卡 0.18；黑绒 0.04
- 关键：$\rho$ **不是光度量**，没有 cd/m² 或 lx；它只是公式里的一个系数

#### 1.3.3 公式链：从 Φ_v 一路推到 L_v

这五个量不是并列的，而是一条链。以“灯泡照桌子”为例，每一步都给出公式和逐项含义。

**第一步：光源发出多少光**

$$
\Phi_v = 800\ \mathrm{lm}
$$

各向同性光源的发光强度：

$$
I_v = \frac{\Phi_v}{4\pi} = \frac{800}{4\pi} \approx 64\ \mathrm{cd}
$$

- $4\pi$：整个球面的立体角（sr），因为光向所有方向均匀发出
- 若灯罩把光聚向前方，则前方 $I_v$ 会远大于 64 cd，但总 $\Phi_v$ 不变

**第二步：桌面收到多少光**

$$
E_v = \frac{I_v \cos\theta}{d^2}
$$

- $E_v$：桌面照度（lx）
- $I_v$：光源在该方向的发光强度（cd）
- $\theta$：桌面法线与入射方向的夹角；垂直照射时 $\cos\theta = 1$
- $d$：光源到桌面的距离（m）
- $d^2$：平方反比律的来源——同样的光通量摊在越来越大的球面上

假设灯罩把光聚到前方 $I_v = 100$ cd，代入 $d = 2$ m、垂直照射：

$$
E_v = \frac{100 \times 1}{2^2} = 25\ \mathrm{lx}
$$

**第三步：桌面反射出多少光**

$$
M_v = \rho E_v
$$

- $M_v$：光出射度（lm/m²）
- $\rho$：桌面反射率，白纸 0.8
- $E_v$：照度（lx）

$$
M_v = 0.8 \times 25 = 20\ \mathrm{lm/m^2}
$$

**第四步：沿视线方向有多亮**

朗伯面的关键关系：

$$
L_v = \frac{M_v}{\pi}
$$

为什么是 $\pi$ 而不是 $2\pi$？因为 $M_v$ 是**所有方向**的出射总和，而每个方向都要乘投影因子 $\cos\theta$：

$$
M_v = \int_{\text{半球}} L_v \cos\theta \, d\Omega
= L_v \int_0^{2\pi}\!\!\int_0^{\pi/2} \cos\theta \sin\theta \, d\theta \, d\varphi
= L_v \cdot 2\pi \cdot \frac{1}{2}
= \pi L_v
$$

逐项含义：

- $M_v$：光出射度，半球内所有方向的出射光通量密度
- $L_v$：光亮度；朗伯面假设各方向 $L_v$ 相同，所以可以提到积分号外
- $\theta$：出射方向与法线的夹角
- $\cos\theta$：投影因子，斜方向的有效面积是 $dA\cos\theta$
- $d\Omega = \sin\theta \, d\theta \, d\varphi$：球坐标下的立体角元
- 积分限 $\theta \in [0, \pi/2]$：只积半球（出射方向）；$\varphi \in [0, 2\pi]$：绕法线一圈
- 内层积分 $\int_0^{\pi/2}\cos\theta\sin\theta\,d\theta = 1/2$；外层 $\int_0^{2\pi} d\varphi = 2\pi$
- 结果 $\pi L_v$：所以 $L_v = M_v/\pi$

代入：

$$
L_v = \frac{20}{\pi} \approx 6.4\ \mathrm{cd/m^2}
$$

**合并成一条公式**：

$$
L_v = \frac{\rho E_v}{\pi} = \frac{\rho I_v \cos\theta}{\pi d^2}
$$

逐项含义：

- $L_v$：观察方向上的光亮度（cd/m²）
- $\rho$：表面反射率（无量纲）
- $E_v$：表面照度（lx）
- $I_v$：光源发光强度（cd）
- $\theta$：表面法线与入射方向夹角
- $d$：光源到表面的距离（m）
- $\pi$：朗伯体半球积分的换算因子

这条公式把“灯有多强”“离多远”“表面多白”“看起来多亮”串成了一条链。**注意 $\rho$ 只出现在反射这一支**：自发光面（灯、屏幕）和透射面（毛玻璃、雾）的 $L_v$ 不由 $\rho$ 决定。

#### 1.3.4 每个量的实例：它说的是哪一段光路

同一个“光”，在光路的不同位置有不同的名字。先看位置，再看实例：

| 量 | 符号 | 在光路的哪一段 | 具体实例 | 它**不是** |
|---|---|---|---|---|
| 光通量 | $\Phi_v$ | 穿过某个截面，不分方向 | 60 W 白炽灯约 800 lm；9 W LED 灯泡同样 800 lm；投影仪标称 3000 lm；蜡烛约 12 lm | 不是“亮度”：与面积、方向都无关 |
| 发光强度 | $I_v$ | 从光源射向某个方向 | 手电筒轴向约 $10^4$ cd；5 mm 指示 LED 约几十 mcd 到几 cd；蜡烛约 1 cd | 不是照度：它是**光源**的属性，与距离无关 |
| 照度 | $E_v$ | 落到表面上（入射） | 晴天户外 $10^5$ lx；办公室 500 lx；满月夜 0.25 lx；星光夜 0.001 lx | 不是光源发光强度：它随距离平方衰减 |
| 光出射度 | $M_v$ | 从表面射向整个半球 | 白纸在 500 lx 下约 400 lm/m²；LED 面板每平方米出射的光通量 | 不是亮度：它把半球所有方向加在一起，不分方向 |
| 光亮度 | $L_v$ | 沿某个方向离开（或到达）某点 | 显示器白 200–300 nit；白纸在 500 lx 下约 127 cd/m²；太阳表面 $1.6\times10^9$ cd/m²；夜空约 $10^{-4}$ cd/m² | 不是反射率：自发光、反射、透射都贡献 $L_v$ |
| 反射率 | $\rho$ | 表面把入射光反射回去的比例 | 雪 0.9；白纸 0.8；中性灰卡 0.18；黑绒 0.04 | 不是光度量：无量纲，没有 cd/m² 或 lx |

**一张 A4 白纸放在 500 lx 的办公室桌面上**，六个量分别是多少：

| 量 | 计算 | 数值 |
|---|---|---|
| 照度 $E_v$ | 照度计读数 | 500 lx |
| 落到纸上的光通量 $\Phi_v$ | $E_v \times A = 500 \times 0.0624\ \mathrm{m^2}$ | 约 31 lm |
| 反射率 $\rho$ | 白纸的物性 | 0.8 |
| 光出射度 $M_v$ | $\rho E_v = 0.8 \times 500$ | 400 lm/m² |
| 光亮度 $L_v$ | $M_v/\pi = 400/\pi$ | 约 127 cd/m² |
| brightness | 主观，无法由上面任何一列算出 | — |

同一张纸换成黑绒（$\rho = 0.04$）：照度仍是 500 lx，$M_v$ 降到 20 lm/m²，$L_v$ 降到约 6.4 cd/m²。**照度没变，光亮度变了**——这就是 $\rho$ 在公式里的位置。

#### 1.3.5 典型量级

| 场景 | 照度 $E_v$ | 光亮度 $L_v$ |
|---|---|---|
| 晴天正午户外 | 约 100,000 lx | 白纸约 25,000 cd/m² |
| 阴天户外 | 约 1,000–10,000 lx | — |
| 办公室/教室 | 约 300–500 lx | 白纸约 80–130 cd/m² |
| 家居客厅 | 约 100–300 lx | — |
| 满月夜 | 约 0.1–1 lx | — |
| 星光夜 | 约 0.001 lx | — |
| SDR 显示器白 | — | 80–300 cd/m² |
| HDR 显示器峰值 | — | 1,000–4,000 cd/m² |
| 太阳表面 | — | 约 $1.6 \times 10^9$ cd/m² |

> 白纸的数值按 $\rho = 0.8$、$L_v = \rho E_v/\pi$ 估算。数量级用来建立直觉即可，不同资料会有差异。

#### 1.3.6 辐射度 ↔ 光度：单位是怎么一一对应的

> **一句话回答**：两套系统只差**一次**光谱加权 $K_m\int V(\lambda)\,d\lambda$，几何部分（sr、m²、$\cos\theta$）完全相同。所以 $I$、$E$、$M$、$L$ 四条公式逐字相同，只有 $\Phi$ 的定义式不同（光度学版是光谱积分，辐射度学版是 $dQ_e/dt$）。**W/m² 对应 $E_e$（辐照度），光度学孪生是 lx**；W/(sr·m²) 对应 $L_e$，孪生是 cd/m²。

**（1）一条规则：W → lm，sr 和 m² 原样保留**

$$
X_v = K_m \int_{380}^{780} X_{e,\lambda}(\lambda)\, V(\lambda)\, d\lambda
\quad\Longleftrightarrow\quad
\text{单位里把 W 换成 lm，sr 与 m}^2 \text{ 不动}
$$

| 量 | 辐射度学符号 | 辐射度学单位 | 光度学符号 | 光度学单位 | 换算 |
|---|---|---|---|---|---|
| 辐射能 / 光能 | $Q_e$ | J | $Q_v$ | lm·s | $Q_v = K_m\int Q_{e,\lambda}V\,d\lambda$ |
| 辐射通量 / 光通量 | $\Phi_e$ | W | $\Phi_v$ | lm | $K_m\int\Phi_{e,\lambda}V\,d\lambda$ |
| 辐射强度 / 发光强度 | $I_e$ | W/sr | $I_v$ | cd = lm/sr | $K_m\int I_{e,\lambda}V\,d\lambda$ |
| 辐照度 / 照度 | $E_e$ | W/m² | $E_v$ | lx = lm/m² | $K_m\int E_{e,\lambda}V\,d\lambda$ |
| 辐射出射度 / 光出射度 | $M_e$ | W/m² | $M_v$ | lm/m² | $K_m\int M_{e,\lambda}V\,d\lambda$ |
| 辐射亮度 / 光亮度 | $L_e$ | W/(sr·m²) | $L_v$ | cd/m² | $K_m\int L_{e,\lambda}V\,d\lambda$ |
| 光谱辐射亮度 | $L_{e,\lambda}$ | W/(sr·m²·nm) | — | — | 被积函数，不单独换算 |

**关键一句**：**W/m² 是 $E_e$ 的单位，它的光度学对应物是 lx；W/(sr·m²) 是 $L_e$ 的单位，对应物是 cd/m²。** 所以 1.3.2 里 $E_v = d\Phi_v/dA$ 那条公式，把 $v$ 换成 $e$、lm 换成 W，就是 $E_e = d\Phi_e/dA$ [W/m²]——**同一个公式，两套单位**。

**（2）sr 是两套系统里唯一“藏起来”的量纲**

$$
1\ \mathrm{lx} = 1\ \frac{\mathrm{lm}}{\mathrm{m^2}} = 1\ \frac{\mathrm{cd\cdot sr}}{\mathrm{m^2}},
\qquad
1\ \frac{\mathrm{cd}}{\mathrm{m^2}} = 1\ \frac{\mathrm{lx}}{\mathrm{sr}}
$$

- 由 $1\ \mathrm{cd} = 1\ \mathrm{lm/sr}$ 得 $1\ \mathrm{lm} = 1\ \mathrm{cd\cdot sr}$
- 所以 lx 与 cd/m² **只差一个 sr**：前者是“每平方米收到多少”，后者是“每平方米每球面度发出多少”
- 辐射度学那边完全一样：W/m² 与 W/(sr·m²) 也只差一个 sr

这就是 1.3.3 里 $L_v = M_v/\pi$ 那个 $\pi$ 的来源——半球上 $\int\cos\theta\,d\omega$ 正好等于 $\pi$ **球面度**：

$$
\int_{\text{半球}}\cos\theta\,d\omega
= \int_0^{2\pi}\!\!\int_0^{\pi/2}\cos\theta\,\sin\theta\,d\theta\,d\varphi
= \pi\ \mathrm{sr}
$$

- $\theta$：与表面法线的夹角
- $\varphi$：方位角
- $\sin\theta\,d\theta\,d\varphi$：球坐标下的立体角元
- 结果 $\pi$ 的量纲是 sr，不是无量纲的 3.14——**“除以 $\pi$”就是“除以 $\pi$ 球面度”**

**（3）683 lm/W 只在 555 nm 成立**

| 波长 | $V(\lambda)$ | 1 W 等于多少 lm | 直观 |
|---|---|---|---|
| 380 nm | 0.00004 | 0.03 lm | 几乎看不见 |
| 450 nm | 0.038 | 26 lm | 深蓝，很暗 |
| 500 nm | 0.323 | 221 lm | 青绿 |
| 555 nm | 1.000 | **683 lm** | 峰值，定义点 |
| 600 nm | 0.631 | 431 lm | 橙 |
| 650 nm | 0.107 | 73 lm | 红，偏暗 |
| 780 nm | ≈0 | ≈0 lm | 几乎看不见 |

> 所以“1 W = 683 lm”这句话**只在 555 nm 单色光下成立**。对白光、对太阳、对屏幕，这个系数都要按光谱重新算。

**（4）数值例子：同一张白纸，两套单位**

一盏 $\eta_v \approx 300$ lm/W 的灯照在白纸（$\rho = 0.8$）上，照度 500 lx：

| 环节 | 辐射度学 | 光度学 | 比值 |
|---|---|---|---|
| 入射 | $E_e = 1.66$ W/m² | $E_v = 500$ lx | 301 lm/W |
| 出射（$\rho = 0.8$） | $M_e = 1.33$ W/m² | $M_v = 400$ lm/m² | 301 lm/W |
| 沿视线 | $L_e = 0.42$ W/(sr·m²) | $L_v = 127$ cd/m² | 302 lm/W |

- 三个比值相等，都等于这盏灯的 $\eta_v$
- 换一盏灯，三个比值**同时**变；同一盏灯下，它们**永远相等**
- 这就是“辐射度 → 光度”的全部内容：**一个只与光谱有关、与几何无关的常数**

#### 1.3.7 光视效能：把整段光谱折成一个数

**（1）把整段光谱折成一个数：光视效能**

$$
\eta_v = \frac{\Phi_v}{\Phi_e}
= \frac{K_m \int \Phi_{e,\lambda} V(\lambda)\, d\lambda}{\int \Phi_{e,\lambda}\, d\lambda}
\quad [\mathrm{lm/W}]
$$

- $\eta_v$：辐射的光视效能（luminous efficacy of radiation, LER）
- 分子：加权后的光通量（lm）
- 分母：不加权的总辐射通量（W），**包括红外和紫外**
- 取值范围：0（纯红外/紫外）到 683（555 nm 单色）

| 光源 | $\eta_v$ | 说明 |
|---|---|---|
| 555 nm 单色光 | 683 lm/W | 理论上限 |
| 白光 LED | 250–300 lm/W | 光谱集中在可见区 |
| D65 日光 | 约 203 lm/W | 标准日光光谱 |
| 等能白（380–780 nm 均匀） | 约 182 lm/W | $683 \times 106.9/400$ |
| 太阳（AM1.5，含红外） | 约 100 lm/W | 1000 W/m² ↔ 约 100,000 lx |
| 白炽灯 | 约 15 lm/W | 大部分功率变成红外 |

> 注意区分两个“光效”：$\eta_v$ 的分母是**辐射功率**（W）；灯具标称的 lm/W 分母是**输入电功率**。白炽灯两者都约 15（电几乎全变成辐射）；LED 电气光效约 90–150 lm/W，而辐射光视效能约 250–300 lm/W，差额是发热。

### 1.4 色度学：只关心“什么颜色”的“光”

辐射度学和光度学都只给**一个数**：有多少能量、人眼觉得有多少光。但颜色至少需要**三个数**——因为人眼有三种锥细胞。色度学（colorimetry）就是把这“三个数”标准化下来的学科。

#### 1.4.1 三刺激值与颜色匹配函数

CIE 定义了三刺激值：

$$
X = \int S(\lambda)\bar{x}(\lambda)\,d\lambda,\quad
Y = \int S(\lambda)\bar{y}(\lambda)\,d\lambda,\quad
Z = \int S(\lambda)\bar{z}(\lambda)\,d\lambda
$$

- $S(\lambda)$：光谱功率分布（SPD），单位 W/nm（绝对标定）或相对值
- $\bar{x}(\lambda),\bar{y}(\lambda),\bar{z}(\lambda)$：CIE 1931 颜色匹配函数（CMF），无量纲
- $X,Y,Z$：三刺激值

**关键设计**：CIE 特意让 $\bar{y}(\lambda)$ **等于明视觉视见函数 $V(\lambda)$**。于是：

$$
Y = \int S(\lambda)\,V(\lambda)\,d\lambda = \frac{\Phi_v}{K_m}
$$

也就是说，**$Y$ 就是光度学量**（差一个 $K_m$ 常数）。这是三门学科之间最重要的一条缝——光度学从这条缝钻进了色度学。

实际计算时积分变成求和：

$$
X \approx \sum_i S(\lambda_i)\,\bar{x}(\lambda_i)\,\Delta\lambda
$$

- $\lambda_i$：第 $i$ 个采样波长
- $\Delta\lambda$：采样间隔（nm），1–5 nm 是常见工程精度
- 采样越密越准，但 5 nm 已经够用

#### 1.4.2 XYZ 与色度图

$X,Y,Z$ 三个数里，**$Y$ 管亮度，$X$ 和 $Z$ 管颜色**。把亮度除掉，就得到纯色度坐标：

$$
x = \frac{X}{X+Y+Z},\qquad
y = \frac{Y}{X+Y+Z},\qquad
z = 1 - x - y
$$

- $x,y$：色度坐标，无量纲，$x+y+z=1$
- 因为 $z$ 可以由 $x,y$ 算出，所以**颜色只需要两个数 $(x,y)$**
- 加上亮度 $Y$，就是完整的 $(x,y,Y)$ 表示，即 **xyY**

CIE 1931 色度图就是把所有 $(x,y)$ 画在一张平面图上：马蹄形边界是单色光轨迹，内部是各种混合色，白点在中间。

**白点**：$(x,y)$ 相同的两个颜色，色相和饱和度相同，只有亮度可能不同。所以“白色”也需要定义——D65 是 $(0.3127, 0.3290)$，A 光源是 $(0.4476, 0.4074)$。

#### 1.4.3 色度学没有单位

这是三门学科里最容易搞混的一点：

| 量 | 单位 | 说明 |
|---|---|---|
| $X, Y, Z$ | **无量纲** | 严格说是“相对值”；只有 $S(\lambda)$ 用绝对单位（W/nm）时，$Y$ 才能换算成 cd/m² |
| $x, y$ | **无量纲** | 纯比值，$x+y+z=1$ |
| $L^*$、$a^*$、$b^*$ | **无量纲** | Lab 的坐标，$L^*$ 取 0–100 |
| $C^*$、$h_{ab}$ | 无量纲 / 度 | 彩度、色相角 |

对比一下：

- 辐射度学：$L_e$ 的单位是 W/(sr·m²)，**有绝对物理意义**
- 光度学：$L_v$ 的单位是 cd/m²，**有绝对视觉意义**
- 色度学：$X,Y,Z$ 是**相对值**，只有比值有意义

所以“这个颜色有多少 XYZ”这句话本身不完整——必须说明 $S(\lambda)$ 的归一化方式（通常归一化到 $Y=100$ 或 $Y=1$）。

#### 1.4.4 色度学与光度学的分工

| | 光度学 | 色度学 |
|---|---|---|
| 回答 | 有多少光 | 什么颜色 |
| 输出 | 1 个数 | 3 个数（2 色度 + 1 亮度） |
| 单位 | lm 系 | 无量纲 |
| 加权函数 | $V(\lambda)$ | $\bar{x},\bar{y},\bar{z}$ |
| 与另一门的关系 | $Y = \Phi_v/K_m$ | 用 $V$ 当 $\bar{y}$ |

一句话：**光度学是色度学的一个分量**。XYZ 里的 $Y$ 就是光度学量，$X$ 和 $Z$ 是色度学为了凑成三维而补上的两个正交方向。

> 详细推导（三刺激假设、锥细胞、CMF 的来历）见第 3 章；XYZ 作为颜色空间的完整讨论见第 5 章。

### 1.5 三者的关系：同一束光，三个问题

#### 1.5.1 一条链：辐射度 → 光度 → 色度

```mermaid
graph TD
    S["光谱功率分布 S(λ)<br/>单位 W/nm"] --> R["辐射度学<br/>∫S dλ → Φ_e [W]"]
    S --> P["光度学<br/>K_m∫S·V dλ → Φ_v [lm]"]
    S --> C["色度学<br/>∫S·x̄ dλ → X<br/>∫S·ȳ dλ → Y<br/>∫S·z̄ dλ → Z"]
    R -->|"× η_v"| P
    P -->|"Y = Φ_v / K_m"| C
    C -->|"x, y"| XY["色度坐标 (x, y)"]
    C -->|"Y"| LUM["亮度 Y"]
```

三条路径的**输入是同一个 $S(\lambda)$**，区别只在加权函数：

| 学科 | 加权函数 | 输出 | 单位 |
|---|---|---|---|
| 辐射度学 | 1（不加权） | $\Phi_e$ | W |
| 光度学 | $V(\lambda)$ | $\Phi_v$ | lm |
| 色度学 | $\bar{x},\bar{y},\bar{z}$ | $X,Y,Z$ | 无量纲 |

#### 1.5.2 三个学科各自回答什么

| 学科 | 回答的问题 | 典型量 | 单位 | 维数 | 依赖观察者吗 |
|---|---|---|---|---|---|
| 辐射度学 | 有多少能量 | $\Phi_e, E_e, L_e$ | W 系 | 1 | 否 |
| 光度学 | 人眼觉得有多少光 | $\Phi_v, E_v, L_v$ | lm 系 | 1 | 只依赖标准观察者 $V(\lambda)$ |
| 色度学 | 是什么颜色 | $X,Y,Z$ / $x,y$ | 无量纲 | 3（2 色度 + 1 亮度） | 只依赖标准观察者 CMF |

三句话记住：

- **辐射度学**：物理学家关心，与观察者无关
- **光度学**：照明工程师关心，只关心“够不够亮”
- **色度学**：色彩科学家关心，只关心“是什么颜色”

#### 1.5.3 为什么 XYZ 的三个分量来自三门学科

这是本章最重要的一条缝：

| XYZ 的分量 | 来自哪门学科 | 依据 |
|---|---|---|
| $Y$ | **光度学** | $\bar{y}(\lambda) \equiv V(\lambda)$，所以 $Y = \Phi_v/K_m$ |
| $X, Z$ | **色度学** | 为了把“颜色”补成三维而构造的两个正交方向 |
| 被积函数 $S(\lambda)$ 的绝对标定 | **辐射度学** | 只有 $S$ 用 W/nm 时，$Y$ 才能换算成 cd/m² |

所以：

$$
\underbrace{X,Y,Z}_{\text{色度学坐标}}
= \underbrace{\int}_{\text{色度学}}
\underbrace{S(\lambda)}_{\text{辐射度学标定}}
\underbrace{\bar{x},\bar{y},\bar{z}}_{\bar{y} = V \text{ 来自光度学}}
$$

**这就是为什么几乎所有颜色空间的“亮度轴”都要回到 XYZ 的 $Y$**：Lab 的 $L^*$ 是 $f(Y/Y_n)$，YCbCr 的 $Y'$ 是伽马编码后的 $R',G',B'$ 按 luma 系数加权，WCAG 的 relative luminance 就是 $Y$。它们都在借用光度学那条缝。

#### 1.5.4 三层单位：辐射度 / 光度 / 感知

| 层 | 代表量 | 单位 | 与上一层的关系 | 依赖观察者状态吗 |
|---|---|---|---|---|
| 辐射度学 | $L_e$、$E_e$、$\Phi_e$ | W 系 | — | 否 |
| 光度学 | $L_v$、$E_v$、$\Phi_v$ | lm 系 | **线性积分** $K_m\int V\,d\lambda$ | 只依赖“标准观察者”$V(\lambda)$ |
| 感知 | brightness、lightness | 无 | **无闭式公式** | 是（适应、背景、色度、面积、时间） |

**（1）第一层到第二层：线性，但不可逆**

- 正向：$X_v = K_m\int X_{e,\lambda}V\,d\lambda$，一个线性泛函
- 反向：**不可逆**。同一个 $L_v$ 可以由无数种光谱分布产生（同色异谱），所以从 cd/m² 回不到 W/(sr·m²)
- 只有在**已知光谱**时才能反算；单色 555 nm 时系数是 683，其他波长各不相同

**（2）第二层到第三层：非线性，也不可逆**

没有公式。CIE 只给出了**定义**，不是定律：

$$
L^* = \begin{cases}
116\,(Y/Y_n)^{1/3} - 16, & Y/Y_n \gt 0.008856 \\[4pt]
903.3\,(Y/Y_n), & \text{否则}
\end{cases}
$$

- $L^*$：CIE 1976 明度，0–100
- $Y$：相对亮度（0–1，已线性化）
- $Y_n$：同样照明下白的 $Y$
- 立方根是**人为选的**，为了让 $L^*$ 在感知上均匀，不是从物理推出来的
- 真正的 brightness 还要过 CIECAM02 那一套（1.8.3）

**（3）同一个数，四种含义**

| 写法 | 层 | 含义 |
|---|---|---|
| $L_e = 100$ W/(sr·m²) | 辐射度 | 每球面度每平方米 100 瓦 |
| $L_v = 100$ cd/m² | 光度 | 标准观察者觉得相当于 100 坎德拉每平方米 |
| $L^* = 100$ | 感知 | 比同样照明下的白稍暗一点 |
| 像素值 100 | 信号 | 编码后的数，与上面三者都没有固定关系 |

**（4）换算速查**

| 想知道 | 公式 | 需要知道 |
|---|---|---|
| W → lm | $683\int\Phi_{e,\lambda}V\,d\lambda$ | 光谱 |
| W/m² → lx | $683\int E_{e,\lambda}V\,d\lambda$ | 光谱 |
| W/(sr·m²) → cd/m² | $683\int L_{e,\lambda}V\,d\lambda$ | 光谱 |
| 单色 555 nm 的 W → lm | ×683 | 无 |
| 白光的 W → lm | ×$\eta_v$（约 100–300） | 光源类型 |
| cd/m² → brightness | 无公式 | 心理物理实验 |
| cd/m² → $L^*$ | 先算 $Y$，再套立方根 | 白点 $Y_n$ |

### 1.6 计算机图形学与计算机视觉：术语、局部着色与全局着色

前五节讲的是“光本身”。这一节讲**别人怎么用这些量**——图形学把光算成像素（正向），视觉把像素反推成光（逆向）。两个圈子都建立在 1.2–1.5 的量之上，但**术语和公式各有各的约定**，混着读必然出错。

这一节也是后面所有颜色空间分章的物理前提：**颜色空间编码的那些 RGB 值，就是本节这些着色公式算出来的结果**。不知道 $L_o$ 是怎么来的，就不知道 RGB 里的“1.0”代表什么。

#### 1.6.1 三套约定：同一个量，三个名字

同一个物理量在三个圈子里有三个名字；同一个名字在三个圈子里指三个不同的量。

| 概念 | CIE 辐射度学 | 传热学 | 计算机图形学 / 视觉 |
|---|---|---|---|
| 单位面积**总出射**功率（自发光 + 反射 + 透射） | **radiant exitance** $M_e$ | **radiosity** $J$ | **radiosity** $B$ |
| 单位面积**自身发射**功率 | 无独立术语（说 "emitted $M_e$"） | 黑体辐射力 $\varepsilon\sigma T^4$ | **exitance** $E$ |
| 单位面积**入射**功率 | **irradiance** $E_e$ | **irradiation** $G$ | **irradiance** $E$ |

两条冲突：

1. **CIE 的量体系里没有 radiosity。** 它是传热学/图形学术语，等价于 CIE 的 radiant exitance $M_e$。
2. **exitance 在 CIE 里指“总出射”**（定义原文是 leaving，含反射与透射），**在图形学里指“只算自发光”**。同一个词，差一个反射项。

所以图形学这两个词相对 CIE 是**对调**的：

$$
\underbrace{B}_{\text{graphics radiosity}} \;\equiv\; \underbrace{M_e}_{\text{CIE exitance}},
\qquad
\underbrace{E}_{\text{graphics exitance}} \;\subset\; \underbrace{M_e}_{\text{CIE exitance}}
$$

#### 1.6.2 局部着色模型：只看光源，不看邻居

**定义**：着色只依赖“这个点 + 光源 + 观察方向”，不考虑其他表面反射来的光。**一次求值，无迭代**。

判据很简单：**公式右边有没有出现“别的表面”**。没有，就是局部模型。

**（1）Lambert 漫反射**

BRDF 形式（这是最本质的写法）：

$$
f_r = \frac{\rho}{\pi}\ \left[\frac{1}{\mathrm{sr}}\right]
$$

渲染形式（把 BRDF 代进渲染方程，只取一个光源）：

$$
L_o = \frac{\rho}{\pi}\,E = \frac{\rho}{\pi}\,I\,\frac{\cos\theta}{d^2}
$$

图形学里更常见的写法（把光源强度折进 $L_i$）：

$$
L_o = k_d\,(\mathbf{n}\cdot\mathbf{l})\,L_i
$$

- $f_r$：BRDF，单位 $1/\mathrm{sr}$
- $\rho$：反照率（albedo），无量纲，$0\le\rho\le 1$
- $L_o$：出射辐射亮度，W/(sr·m²)
- $k_d = \rho$：漫反射系数
- $\mathbf{n}$：表面法线（单位向量）
- $\mathbf{l}$：指向光源的单位向量
- $\mathbf{n}\cdot\mathbf{l} = \cos\theta$：入射角余弦，无量纲
- $L_i$：入射辐射亮度，W/(sr·m²)
- $E$：辐照度，W/m²；$I$：辐射强度，W/sr；$d$：距离，m

**为什么是 $\rho/\pi$ 而不是 $\rho$**：$\rho$ 是“半球总出射 ÷ 入射”，而 $L_o$ 是“某个方向”。朗伯面把半球均匀摊开，$\int\cos\theta\,d\omega = \pi$ sr，所以每个方向只分到 $1/\pi$。**这个 $\pi$ 的单位是 sr**（见 1.3.6）。

能量守恒检查：

$$
\int_{\Omega^+} f_r\cos\theta\,d\omega
= \frac{\rho}{\pi}\int_{\Omega^+}\cos\theta\,d\omega
= \frac{\rho}{\pi}\cdot\pi = \rho \le 1 \quad \checkmark
$$

> 同一个 $\rho/\pi$ 在计算机视觉的 shape-from-shading 文献里也原样出现：$L = \frac{\rho}{\pi}(\vec N\cdot\vec S)$。**两个圈子在这里是一致的**，不一致的只是术语（见 1.6.5）。

**（2）Phong 镜面反射**

$$
L_o = \underbrace{k_a L_a}_{\text{环境项}} + \underbrace{k_d(\mathbf{n}\cdot\mathbf{l})L_i}_{\text{漫反射项}} + \underbrace{k_s(\mathbf{r}\cdot\mathbf{v})^{n_s}L_i}_{\text{镜面项}}
$$

$$
\mathbf{r} = 2(\mathbf{n}\cdot\mathbf{l})\mathbf{n} - \mathbf{l}
$$

- $k_a$：环境光系数——**这是假的全局光照**，用一个常数顶替“其他表面反射来的光”
- $L_a$：环境光亮度，W/(sr·m²)
- $k_s$：镜面反射系数，无量纲
- $\mathbf{r}$：$\mathbf{l}$ 关于 $\mathbf{n}$ 的镜面反射方向（单位向量）
- $\mathbf{v}$：指向观察者的单位向量
- $n_s$：高光指数（shininess），越大高光越锐
- $\mathbf{r}\cdot\mathbf{v} = \cos\alpha$，$\alpha$ 是反射方向与视线的夹角

三项的物理含义：环境项是**常数**（不随几何变化），漫反射项随 $\cos\theta$ 变化，镜面项随 $\cos^{n_s}\alpha$ 变化。

**Phong 不满足能量守恒**：$\int(k_s\cos^{n_s}\alpha)\cos\theta\,d\omega$ 随 $n_s$ 变化，可以超过 1。所以它“看起来对”但“物理不对”——这是 1.6.2（4）要换成 Cook-Torrance 的原因。

**（3）Blinn-Phong**

$$
L_o = k_a L_a + k_d(\mathbf{n}\cdot\mathbf{l})L_i + k_s(\mathbf{n}\cdot\mathbf{h})^{n_s}L_i,
\qquad
\mathbf{h} = \frac{\mathbf{l} + \mathbf{v}}{\|\mathbf{l} + \mathbf{v}\|}
$$

- $\mathbf{h}$：半程向量（half vector），$\mathbf{l}$ 与 $\mathbf{v}$ 的角平分方向
- 用 $\mathbf{n}\cdot\mathbf{h}$ 代替 $\mathbf{r}\cdot\mathbf{v}$，省一次反射向量计算
- 几何上 $\mathbf{n}\cdot\mathbf{h} = \cos(\alpha/2)$，所以 $(\cos(\alpha/2))^{n_s} = (\cos\alpha)^{n_s/2}$
- **换算**：视觉上要 $n_s^{\text{Blinn}} \approx 4\,n_s^{\text{Phong}}$ 才相当（因为 $\cos^{n_s/2}$ 的宽度约是 $\cos^{n_s}$ 的两倍，而高光宽度按指数平方缩放）

**（4）Cook-Torrance（微表面模型）**

$$
f_r = \frac{D(\mathbf{h})\,F(\mathbf{v},\mathbf{h})\,G(\mathbf{l},\mathbf{v},\mathbf{h})}{4(\mathbf{n}\cdot\mathbf{l})(\mathbf{n}\cdot\mathbf{v})}
\quad \left[\frac{1}{\mathrm{sr}}\right]
$$

- $D$：法线分布函数（NDF），描述微表面法线朝向 $\mathbf{h}$ 的统计密度，单位 $1/\mathrm{sr}$
- $F$：菲涅耳项，Schlick 近似 $F = F_0 + (1-F_0)(1-\mathbf{v}\cdot\mathbf{h})^5$，无量纲
- $G$：几何遮蔽项（masking-shadowing），描述微表面互相遮挡的比例，无量纲
- 分母 $4(\mathbf{n}\cdot\mathbf{l})(\mathbf{n}\cdot\mathbf{v})$：从微表面立体角到宏观立体角的雅可比
- 单位 **$1/\mathrm{sr}$**——这是 BRDF 的定义要求，见 1.6.3（1）

**实时渲染里的写法**：把 $f_r$ 代进渲染方程，$(n\cdot l)$ 会与分母里的一个约掉：

$$
L_o = \underbrace{\frac{D\,F\,G}{4(\mathbf{n}\cdot\mathbf{l})(\mathbf{n}\cdot\mathbf{v})}}_{f_r}\cdot\underbrace{(\mathbf{n}\cdot\mathbf{l})}_{\text{渲染方程的 }\cos\theta_i}\cdot L_i
= \frac{D\,F\,G}{4(\mathbf{n}\cdot\mathbf{v})}\,L_i
$$

这就是 shader 里常见的 `spec = D*F*G / (4*NdotV)`。**分母只剩一个 $(\mathbf{n}\cdot\mathbf{v})$**，不是两个——很多教程抄错就错在这里。

三个函数的具体形式（以 UE4 用的组合为例）：

| 项 | 常用形式 | 参数 |
|---|---|---|
| $D$ | Trowbridge-Reitz GGX：$\dfrac{\alpha^2}{\pi\big((\mathbf{n}\cdot\mathbf{h})^2(\alpha^2-1)+1\big)^2}$ | $\alpha$ = 粗糙度² |
| $F$ | Schlick：$F_0 + (1-F_0)(1-\mathbf{v}\cdot\mathbf{h})^5$ | $F_0$ ≈ 0.04（电介质） |
| $G$ | Smith-Schlick-GGX | $\alpha$、$k$ |

**（5）Oren-Nayar 粗糙漫反射**

简化形式（渲染器里实际用的）：

$$
f_r = \frac{\rho}{\pi}\Big(A + B\max\big(0,\cos(\phi_i-\phi_o)\big)\sin\alpha\tan\beta\Big)
$$

$$
A = 1 - 0.5\,\frac{\sigma^2}{\sigma^2+0.33},
\qquad
B = 0.45\,\frac{\sigma^2}{\sigma^2+0.09}
$$

- $\sigma$：微表面坡度分布的标准差，**单位是弧度**（$\sigma = 0$ 时退化为 Lambert）
- $\alpha = \max(\theta_i,\theta_o)$，$\beta = \min(\theta_i,\theta_o)$：入射角与出射角中的大者与小者
- $\phi_i,\phi_o$：入射与出射的方位角
- $A$：$\sigma\to\infty$ 时 $A\to 0.5$，即掠射角下亮度只剩一半
- $B$：$\sigma\to\infty$ 时 $B\to 0.45$，即回射（backscattering）强度

原论文的完整形式还多一项 $C_3$ 和一个互反射项：

$$
C_3 = 0.125\left(\frac{\sigma^2}{\sigma^2+0.09}\right)\left(\frac{4\alpha\beta}{\pi^2}\right)^2
$$

$$
L_r^{(2)} = 0.17\,\frac{\rho^2}{\pi}\,E_0\cos\theta_i\,
\frac{\sigma^2}{\sigma^2+0.13}\big(1-\cos(\phi_r-\phi_i)\big)\left(\frac{2\beta}{\pi}\right)^2
$$

- $C_3$ 项只在 $\cos(\phi_r-\phi_i)<0$（逆光侧）时起作用
- $L_r^{(2)}$ 是**微表面之间的互反射**——注意它含 $\rho^2$，因为光被反射了两次
- 这一项是“局部模型里唯一带一点全局味道的东西”，但它只算**同一面片内部**的互反射，不算场景里其他物体

**（6）五个模型的对照**

| 模型 | 额外输入 | 考虑互反射 | 能量守恒 | 单位 | 典型用途 |
|---|---|---|---|---|---|
| Lambert | $\mathbf{n}, \mathbf{l}, \rho$ | 否 | 是（$\rho\le1$） | 无量纲（$k_d$） | 哑光塑料、纸、墙 |
| Phong | $+ \mathbf{v}, k_s, n_s$ | 否 | **否** | 无量纲 | 老式实时渲染 |
| Blinn-Phong | $+ \mathbf{h}$ | 否 | **否** | 无量纲 | 实时渲染默认 |
| Cook-Torrance | $+ D, F, G$ | 否 | 是 | $1/\mathrm{sr}$ | PBR、金属、车漆 |
| Oren-Nayar | $+ \sigma$ | 面片内 | 是 | $1/\mathrm{sr}$ | 月壤、布料、石膏 |

> 局部模型都是**一次求值**：给定光源和法线，直接算出 $L_o$。它们把“其他表面反射来的光”折成一个常数 $k_a L_a$——这就是纯局部着色的画面看起来“平”的原因。

#### 1.6.3 全局着色模型：把邻居也算进来

**定义**：着色依赖整个场景——一个点的出射光，取决于其他所有表面反射来的光。**必须解积分方程，不能一次求值**。

判据：**公式右边出现了 $L_i$，而 $L_i$ 又来自别的表面的 $L_o$**——这就是递归，就是全局。

**（1）渲染方程（Kajiya 1986）**

$$
L_o(x,\omega_o) = L_e(x,\omega_o) + \int_{\Omega^+} f_r(x,\omega_i,\omega_o)\,L_i(x,\omega_i)\,(\mathbf{n}\cdot\omega_i)\,d\omega_i
$$

- $L_o$：出射辐射亮度，W/(sr·m²)
- $L_e$：自发光项，同单位
- $f_r$：BRDF，单位 **$1/\mathrm{sr}$**
- $L_i$：入射辐射亮度，W/(sr·m²)
- $\mathbf{n}\cdot\omega_i = \cos\theta_i$：投影因子，无量纲
- $d\omega_i$：立体角元，sr
- $\Omega^+$：法线所在的半球

量纲检查：

$$
\frac{1}{\mathrm{sr}} \times \frac{\mathrm{W}}{\mathrm{sr\cdot m^2}} \times 1 \times \mathrm{sr}
= \frac{\mathrm{W}}{\mathrm{sr\cdot m^2}}
$$

- 一个 sr 来自 $d\omega_i$，一个 sr 来自 $f_r$ 的分母，正好抵消
- 所以 **BRDF 的单位必须是 $1/\mathrm{sr}$**，否则渲染方程两边对不上

**递归形式**（这才是“全局”的体现）：把 $L_i$ 用光线投射函数 $t(x,\omega)$ 展开成“另一个点的 $L_o$”：

$$
L(x,\omega_o) = L_e(x,\omega_o) + \int_{S^2} f_r(x,\omega_o,\omega_i)\,
L\big(t(x,\omega_i),\,-\omega_i\big)\,|\cos\theta_i|\,d\omega_i
$$

- $t(x,\omega_i)$：从 $x$ 沿 $\omega_i$ 射出的光线**第一个打到的表面点**
- $L(t(x,\omega_i),-\omega_i)$：那个点朝反方向射出的亮度
- 这一步用了“**radiance 沿光线不变**”（见 1.8.4）——所以可以把远处的 $L_o$ 直接搬过来
- 方程两边都是同一个未知函数 $L$，所以它是**第二类 Fredholm 积分方程**，只能迭代求解

**能量平衡**是它的出发点：

$$
\Phi_o - \Phi_i = \Phi_e - \Phi_a
$$

- $\Phi_o$：离开物体的功率；$\Phi_i$：进入物体的功率
- $\Phi_e$：物体自己发出的功率；$\Phi_a$：物体吸收的功率
- 含义：出射比入射多出来的部分，只能来自“自己发的减去自己吸的”

**（2）radiosity 方程（Goral et al. 1984）**

渲染方程在“全漫反射 + 有限个面片”下的离散形式。标准写法：

$$
B(x) = B_e(x) + \rho(x)\int_S F(x,x')\,B(x')\,dA'
$$

$$
F(x,x') = \frac{\cos\theta\cos\theta'}{\pi\,|x-x'|^2}\,V(x,x')
$$

- $B(x)$：radiosity，单位面积**离开**的总功率（W/m²）——自发光 + 反射
- $B_e(x)$：exitance，单位面积**自身发射**的功率（W/m²）
- $\rho(x)$：漫反射率，无量纲
- $F(x,x')$：**形状因子密度**（form factor density），单位 $1/\mathrm{m^2}$
- $\theta$、$\theta'$：法线与连线在 $x$、$x'$ 处的夹角
- $|x-x'|$：两点距离（m）
- $V(x,x')$：可见性函数，两点互相可见为 1，被遮挡为 0
- $S$：所有其他表面

**形状因子的归一化**：$\int_S F(x,x')\,dA' = 1$，即“从 $x$ 出发的能量 100% 落到某个地方”。这就是 $F$ 带 $1/\mathrm{m^2}$ 单位的原因。

**离散形式**（把表面切成 $n$ 个面片，每片 $B$ 为常数）：

$$
B_i = B_{e,i} + \rho_i\sum_{j=1}^{n} F_{ij}\,B_j
$$

- $B_i$：第 $i$ 片的 radiosity，W/m²
- $F_{ij}$：从 $i$ 到 $j$ 的形状因子，无量纲，$\sum_j F_{ij} = 1$
- 这就是“**第 $i$ 片的亮度 = 自己发的 + 反射率 × 所有片照过来的加权和**”

**互易性**（reciprocity）：

$$
A_i F_{ij} = A_j F_{ji}
$$

- $A_i$：第 $i$ 片的面积，m²
- 含义：$i$ 发给 $j$ 的总功率 = $j$ 发给 $i$ 的总功率（几何对称）
- 这条性质让 $n^2$ 个形状因子只需算一半

**矩阵形式**：

$$
(\mathbf{I} - \mathbf{R}\mathbf{F})\,\mathbf{B} = \mathbf{B}_e
$$

- $\mathbf{I}$：$n\times n$ 单位矩阵
- $\mathbf{R} = \mathrm{diag}(\rho_1,\dots,\rho_n)$：反射率对角阵
- $\mathbf{F}$：形状因子矩阵，$F_{ij}$
- $\mathbf{B}$：待求的 radiosity 向量
- $\mathbf{B}_e$：自发光向量
- 因为 $\sum_j F_{ij}=1$ 且 $\rho_i<1$，矩阵**对角占优**，所以迭代必收敛

**量纲检查**（用原始积分形式）：

$$
\frac{\cos\theta'\,dA'}{|x-x'|^2} = d\omega\ [\mathrm{sr}]
\;\Longrightarrow\;
\frac{\cos\theta\cos\theta'}{\pi\,|x-x'|^2}dA' = \frac{\cos\theta\,d\omega}{\pi}\ [\text{无量纲}]
$$

- 方括号里是 $\cos\theta\,d\omega/\pi$，无量纲（$\pi$ 的单位是 sr）
- 乘 $B(x')$ 得 W/m²
- 再乘 $\rho$，结果 W/m²，与左边 $B(x)$ 一致 ✓

> 那个 $\pi$ 不是无量纲的 3.14，是 $\pi$ **球面度**。它来自朗伯面 $L = B/\pi$——把“半球总出射”折回“某个方向的亮度”。

**（3）两个方程的关系**

| | 渲染方程 | radiosity 方程 |
|---|---|---|
| 未知量 | $L_o$（方向性，5 维） | $B$（半球积分，2 维） |
| 表面假设 | 任意 BRDF | 只有漫反射 |
| 求解方式 | 蒙特卡洛采样（路径追踪） | 线性方程组（Gauss-Seidel、逐步求精） |
| 复杂度 | 高（有噪声） | 低（无噪声，但只能漫反射） |
| 单位 | W/(sr·m²) | W/m² |
| 视角相关 | 是 | **否**（解一次，任意视角可用） |

**radiosity 方程是渲染方程在“朗伯面”上的投影**：把 $L_o = B/\pi$ 代进去，两边对半球积分，方向性就消掉了。所以 radiosity 只能算漫反射，但算完与视角无关——这是它当年在建筑照明设计里流行的原因。

**（4）求解器**

| 方法 | 解哪个方程 | 做法 | 噪声 |
|---|---|---|---|
| 光线追踪 | 渲染方程（只取镜面 + 直接光） | 沿反射方向追一条光线 | 无 |
| 路径追踪 | 渲染方程 | 按 BRDF 概率采样方向，递归 | 有 |
| 光子映射 | 渲染方程 | 从光源发光子，再收集 | 有 |
| Radiosity | radiosity 方程 | 面片间形状因子矩阵，迭代求解 | 无 |
| 环境光遮蔽 AO | 渲染方程的近似 | 只算可见性，不算颜色 | 有 |

#### 1.6.4 单位流水线：从 W 到 cd/m²

先纠正一个常见说法：渲染的起点**不是**“辐照度 W/m²”。起点是两样东西——光源的**辐射通量 $\Phi_e$ [W]**（或直接给辐射亮度），以及贯穿全程的**辐射亮度 $L_e$ [W/(sr·m²)]**。W/m² 是光线打到表面之后**积分出来**的中间量。

**（1）为什么主角是 radiance 而不是 irradiance**

- radiance 沿光线不变（1.8.4），所以可以“带着它走”——光线追踪追的就是它
- irradiance 是“一个面上收到多少”，依赖整个半球，不能沿光线传递
- 渲染方程两边都是 radiance，量纲自洽

**（2）单位阶梯：哪个积分产生哪个单位**

| 从 | 到 | 积分 | 单位演算 |
|---|---|---|---|
| $L_e$ | $E_e$ | $\int_\Omega L_e\cos\theta\,d\omega$ | W/(sr·m²) × sr = W/m² |
| $L_e$ | $I_e$ | $\int_A L_e\cos\theta\,dA$ | W/(sr·m²) × m² = W/sr |
| $L_e$ | $\Phi_e$ | $\iint L_e\cos\theta\,dA\,d\omega$ | W/(sr·m²) × m² × sr = W |
| $E_e$ | $\Phi_e$ | $\int_A E_e\,dA$ | W/m² × m² = W |
| $I_e$ | $\Phi_e$ | $\int_\Omega I_e\,d\omega$ | W/sr × sr = W |
| $E_e$ | $L_e$ | $\div \pi$（朗伯面） | W/m² ÷ sr = W/(sr·m²) |

> 这张表就是“单位怎么转换”的全部答案：**sr 和 m² 在积分里进进出出，W 始终不变**。光度学版把 W 换成 lm，其余一模一样——因为这张表里全是几何积分，人眼权重 $V(\lambda)$ 早在 $\Phi_e \to \Phi_v$ 那一步（1.3.2）就已经乘完了。

**（3）朗伯面：$\pi$ 从哪来**

$$
f_r = \frac{\rho}{\pi}\ \left[\frac{1}{\mathrm{sr}}\right],
\qquad
L_o = \frac{\rho E}{\pi},
\qquad
M = \pi L_o
$$

- $\rho$：反射率，无量纲
- $\pi$：半球上 $\int\cos\theta\,d\omega = \pi$ sr
- 三个式子互为逆运算：$E \to L$ 除以 $\pi$，$L \to M$ 乘以 $\pi$
- 能量守恒：$\int_\Omega f_r\cos\theta\,d\omega = \rho \le 1$

**（4）光源的四种给法与单位**

| 光源类型 | 渲染器里给什么 | 单位 | 怎么变成 radiance |
|---|---|---|---|
| 点光源 | 总功率 $\Phi_e$ | W | $I_e = \Phi_e/(4\pi)$，再 $E_e = I_e\cos\theta/d^2$ |
| 聚光灯 | 功率 + 配光曲线 $D(\omega)$ | W | $I_e(\omega) = \Phi_e D(\omega)/(4\pi)$ |
| 面光源 | 辐射亮度 $L_e$ | W/(sr·m²) | 直接用；朗伯面 $L_e = \Phi_e/(A\pi)$ |
| 环境贴图 | 每个方向的 $L_e$ | W/(sr·m²) | 直接用 |
| 太阳 | 辐照度 $E_e$ | W/m² | $L_e = E_e/\Omega_\odot$ |

太阳那一行值得单独算一遍，因为它是“W/m² → W/(sr·m²)”最常用的换算：

- 地面太阳辐照度 $E_e \approx 1000$ W/m²（AM1.5）
- 太阳立体角 $\Omega_\odot = \pi(\theta/2)^2$，$\theta = 0.533° = 9.3\times10^{-3}$ rad，得 $\Omega_\odot \approx 6.8\times10^{-5}$ sr
- 所以 $L_e = 1000/6.8\times10^{-5} \approx 1.5\times10^7$ W/(sr·m²)
- 光度学版：$L_v \approx 1.6\times10^9$ cd/m²，乘回去 $1.6\times10^9 \times 6.8\times10^{-5} \approx 1.1\times10^5$ lx——正好是晴天户外照度
- 两边的比值 $1.6\times10^9/1.5\times10^7 \approx 107$ lm/W，与 1.3.6 表里太阳的 $\eta_v \approx 100$ 一致

**（5）完整流水线：从 800 lm 到像素值**

```mermaid
graph TD
    P["灯泡 Φ_v = 800 lm<br/>η_v ≈ 300 lm/W<br/>Φ_e = 2.7 W"] -->|"÷ 4π"| INT["I_v = 64 cd<br/>I_e = 0.21 W/sr"]
    INT -->|"÷ d²，d = 0.357 m"| E["E_v = 500 lx<br/>E_e = 1.66 W/m²"]
    E -->|"× ρ = 0.8"| M["M_v = 400 lm/m²<br/>M_e = 1.33 W/m²"]
    M -->|"÷ π sr"| L["L_v = 127 cd/m²<br/>L_e = 0.42 W/(sr·m²)"]
    L -->|"π/4 · T/N²"| ES["像面照度 5.6 lx"]
    ES -->|"× t = 1/60 s"| H["曝光量 0.094 lx·s"]
    H -->|"响应函数 g"| DN["像素值 DN"]
```

| 步 | 量 | 辐射度学 | 光度学 | 公式 |
|---|---|---|---|---|
| 1 | 光源总输出 | $\Phi_e = 2.7$ W | $\Phi_v = 800$ lm | $\Phi_e = \Phi_v/\eta_v$ |
| 2 | 朝某方向 | $I_e = 0.21$ W/sr | $I_v = 64$ cd | $I = \Phi/(4\pi)$ |
| 3 | 桌面收到 | $E_e = 1.66$ W/m² | $E_v = 500$ lx | $E = I/d^2$ |
| 4 | 纸面发出 | $M_e = 1.33$ W/m² | $M_v = 400$ lm/m² | $M = \rho E$ |
| 5 | 沿视线 | $L_e = 0.42$ W/(sr·m²) | $L_v = 127$ cd/m² | $L = M/\pi$ |
| 6 | 像面照度 | — | $E_{v,\text{像}} = 5.6$ lx | $\frac{\pi}{4}\frac{L_v}{N^2}T$ |
| 7 | 曝光量 | — | $H_v = 0.094$ lx·s | $H = E\,t$ |
| 8 | 像素值 | — | DN | $c = g(H)$ |

第 6 步的符号：

- $N = 4$：光圈 f 数
- $T = 0.9$：镜头透过率
- $\pi/4$：出瞳立体角折出来的常数
- 完整形式还要乘 $\cos^4\alpha$（$\alpha$ 是像点离轴角），这就是“四角变暗”的来源

第 6、7 步可以用标准曝光方程反查，验证数字是否自洽：

$$
\frac{N^2}{t} = \frac{L_v S}{K}
$$

- $N$：光圈 f 数
- $t$：曝光时间（s）
- $L_v$：被摄体光亮度（cd/m²）
- $S$：ISO 感光度
- $K \approx 12.5$：相机标定常数

代入 $N = 4$、$t = 1/60$ s、$L_v = 127$ cd/m²：$S = 16 \times 60 \times 12.5/127 \approx 94$，正好是 ISO 100。**这说明前面每一步的单位换算都没有错。**

**（6）光度学在渲染里什么时候才出现**

- 渲染内部：全程用辐射度学（W 系），因为要保证能量守恒和线性叠加
- 光源标称：常给 lm（灯具）或 W（灯泡），需要 $\eta_v$ 换算
- 显示端：屏幕给 cd/m²，人眼看的是这个
- 中间不要来回换：每换一次都要知道光谱，而 RGB 渲染器里根本没有光谱

> 这就是“基于物理的渲染”和“看起来对”的分界线：**RGB 渲染器里没有 W，只有相对值**；一旦要标定绝对亮度（HDR 显示、照明设计、相机仿真），就必须把 W 系补回来。

#### 1.6.5 计算机视觉里的对应公式

图形学是“光 → 像素”（正向），视觉是“像素 → 光”（逆向）。**同一个物理模型，反着用。**

**（1）图像形成方程**

$$
I(x) = g\Big(\rho(x)\,\big(\mathbf{n}(x)\cdot\mathbf{l}(x)\big)\,E(x)\Big)
$$

- $I(x)$：观测到的像素值
- $g$：相机响应函数（含曝光、伽马）
- $\rho(x)$：反照率（albedo），无量纲
- $\mathbf{n}(x)\cdot\mathbf{l}(x)$：入射角余弦（shading），无量纲
- $E(x)$：照度，lx

这就是 1.6.2 的 Lambert 模型 + 相机响应，只是把“渲染”换成“观测”。

**（2）本征图像分解（intrinsic images）**

$$
I(x) = R(x)\cdot S(x)
$$

对数域（把乘法变加法，便于分离）：

$$
\log I = \log R + \log S + N
$$

- $I$：观测图像
- $R$：反射率（albedo / reflectance）
- $S$：shading（把照明 $i$ 与 $\mathbf{n}\cdot\mathbf{l}$ 合并在一起）
- $N$：噪声 + 偏离朗伯假设的残差
- 目标：从 $I$ 分离出 $R$，即“去掉光照”
- 与 1.8.5 的 $f = i\cdot r$ 是同一个模型，只是 $S$ 多吸收了法线项

**（3）从明暗恢复形状（shape from shading）**

$$
I(x,y) = \rho\,\big(\mathbf{n}(x,y)\cdot\mathbf{l}\big)
$$

- 已知 $I$、$\rho$、$\mathbf{l}$，求 $\mathbf{n}(x,y)$，再积分成深度 $z(x,y)$
- 这是 Lambert 模型的逆问题，**病态**（一个 $I$ 对应无穷多 $\mathbf{n}$），必须加正则化

用梯度 $(p,q) = (\partial z/\partial x,\ \partial z/\partial y)$ 表示法线：

$$
\mathbf{n} = \frac{(-p,\,-q,\,1)}{\sqrt{p^2+q^2+1}}
$$

当光源沿视线方向（$\mathbf{l} = (0,0,1)$）时，代入得**程函方程**（eikonal equation）：

$$
E = \frac{E_{\max}}{\sqrt{p^2+q^2+1}}
$$

- $E_{\max}$：正对光源处的辐照度
- 这是一个 Hamilton-Jacobi 型偏微分方程，可用快速行进法（FMM）求解
- 它把“求亮度”变成了“求最短路径”，是 SfS 里最经典的可解形式

**（4）光度立体（photometric stereo）**

$$
I_j(x) = \rho(x)\,\big(\mathbf{n}(x)\cdot\mathbf{l}_j\big),
\qquad j = 1,\dots,k
$$

- $k$ 张图，每张换一个光源方向 $\mathbf{l}_j$
- $k \ge 3$ 且 $\mathbf{l}_j$ 线性无关时，可解出 $\rho\mathbf{n}$（三个未知数，$k$ 个方程）
- 这是 Lambert 模型**唯一有闭式解**的情形

矩阵形式（把所有像素一起解）：

$$
\mathbf{Y} = \mathbf{N}\mathbf{L}
$$

- $\mathbf{Y}\in\mathbb{R}^{m\times k}$：$m$ 个像素 × $k$ 张图
- $\mathbf{N} = [\rho_1\mathbf{n}_1,\ \dots,\ \rho_m\mathbf{n}_m]^T\in\mathbb{R}^{m\times 3}$：**反照率已折进法线**
- $\mathbf{L} = [\mathbf{l}_1,\ \dots,\ \mathbf{l}_k]\in\mathbb{R}^{3\times k}$：光源方向矩阵

最小二乘解：

$$
\hat{\mathbf{N}} = \mathbf{Y}\mathbf{L}^{+}
= \mathbf{Y}\mathbf{L}^T(\mathbf{L}\mathbf{L}^T)^{-1}
$$

- $\mathbf{L}^{+}$：$\mathbf{L}$ 的伪逆
- 然后逐像素拆开：$\rho_i = \|\hat{\mathbf{N}}_i\|$，$\mathbf{n}_i = \hat{\mathbf{N}}_i/\rho_i$
- **反照率就是解出来的向量的模长**——这是光度立体最漂亮的一点：法线和反照率一次解出

**（5）Retinex**

$$
I(x,y) = R(x,y)\cdot L(x,y)
$$

- 与（2）同构，只是字母不同（详见 1.8.5）
- 对数域减低频：$\log R = \log I - \log(F * I)$
- $F$：高斯核；$F*I$ 是照明分量的估计
- 这就是“同态滤波”（homomorphic filtering）的视觉版

**（6）正向与逆向对照**

| 任务 | 方向 | 已知 | 求 | 公式 |
|---|---|---|---|---|
| 渲染 | 正向 | 几何、材质、光源 | 像素 | 渲染方程 |
| Radiosity | 正向 | 面片、反射率、发光 | 面片亮度 | radiosity 方程 |
| 本征分解 | 逆向 | 像素 | $S$、$R$ | $I = S\cdot R$ |
| Shape from shading | 逆向 | 像素、光源 | 法线、深度 | $I = \rho\,\mathbf{n}\cdot\mathbf{l}$ |
| 光度立体 | 逆向 | 多张像素、多光源 | 法线、反照率 | $I_j = \rho\,\mathbf{n}\cdot\mathbf{l}_j$ |
| Retinex | 逆向 | 像素 | 照明、反射率 | $I = R\cdot L$ |

> 一句话：**图形学解渲染方程，视觉解它的逆。** 两者用的是同一个 Lambert / BRDF 模型，只是未知量不同。

#### 1.6.6 第二处混用：illumination ≠ illuminance

有些视觉教材写 "the appropriate unit for **illumination** is **radiance**"。这里的 illumination 是口语，指“场景受到的光照/光场”，不是 CIE 的 illuminance（照度 $E_v$，lx）。radiance 是**方向性**量 W/(sr·m²)，照度是**半球积分**量 lx，两者差一次立体角积分。

#### 1.6.7 读外文书时的对齐规则

| 书上看到 | 想成 | 对应本文档 |
|---|---|---|
| radiosity $B$ | 总出射度（自发光 + 反射） | $M_e$ |
| exitance $E$ | 自发光项 | $M_e$ 的自发光部分 |
| illumination | 入射光 / 光场 | $E_e$ 或 $L_e$，看上下文 |
| irradiance $E$ | 辐照度 | $E_e$ |
| radiance $L$ | 辐射亮度 | $L_e$ |
| BRDF $f_r$ | 反射分布函数 | 单位 $1/\mathrm{sr}$，无量纲的 $\rho$ 是它的半球积分 |
| albedo $\rho$ | 反照率 | 与 1.2 的反射率 $\rho$ 同一个量 |
| shading $S$ | 明暗分量 | 照明 × 法线点积，不是反射率 |
| local / direct illumination | 局部着色 | 1.6.2，一次求值 |
| global illumination | 全局着色 | 1.6.3，解积分方程 |
| form factor $F_{ij}$ | 形状因子 | 无量纲，$\sum_j F_{ij}=1$ |

> 一句话：**图形学的 radiosity 就是 CIE 的 exitance；图形学的 exitance 只是 CIE exitance 里自发光的那一块。**

#### 1.6.8 公式来源与核对

本节所有公式都对照过原始文献或权威教材，不是凭记忆写的：

| 公式 | 核对来源 |
|---|---|
| Lambert $f_r = \rho/\pi$ | Pharr, Jakob & Humphreys, *Physically Based Rendering* 3ed, §8.3 Lambertian Reflection |
| Torrance-Sparrow / Cook-Torrance $f_r = DGF/(4\cos\theta_o\cos\theta_i)$ | 同上，§8.4.4 The Torrance–Sparrow Model, Eq. 8.18 |
| 渲染方程 / LTE | 同上，§14.4 The Light Transport Equation, Eq. 14.13 |
| 能量平衡 $\Phi_o-\Phi_i=\Phi_e-\Phi_a$ | 同上，§14.4.1 Basic Derivation |
| radiosity 方程 + 形状因子 + 互易性 | P. Hanrahan, *CS348B Lecture 17: Radiosity*, Stanford, 2002（引 Goral et al. 1984） |
| Oren-Nayar 系数 $A,B,C_3$ 与互反射项 | M. Oren & S. Nayar, *Generalization of Lambert's Reflectance Model*, SIGGRAPH 1994, Eq. 27–29 |
| Phong / Blinn-Phong 三项结构 | LearnOpenGL-CN, 基础光照（环境 + 漫反射 + 镜面） |
| 光度立体 $\mathbf{Y}=\mathbf{N}\mathbf{L}$ 与最小二乘 | Wagenmaker, Moore & Nadakuditi, *Robust Photometric Stereo via Dictionary Learning*, IEEE TCI, Eq. 1–4（引 Woodham 1980） |
| SfS 的 $\rho/\pi$ 与程函方程 | *Boundary conditions for Shape from Shading*, arXiv:1607.03289, Eq. 2–4 |
| 本征图像 $I=R\cdot S$、$\log I=\log R+\log S+N$ | *Intrinsic Images in the Wild* 系列, arXiv:1804.00582, Eq. 1 |

> 核对方法：把公式的**量纲**和**退化情形**都验一遍。比如 Oren-Nayar 在 $\sigma=0$ 时必须退化成 Lambert（$A=1$、$B=0$），radiosity 方程在单面片时必须退化成 $B=B_e/(1-\rho)$。**能退化回已知结果，公式才算对。**

### 1.7 与《Light and Color》的对照：覆盖了什么、缺了什么

手边这份《Light and Color》（Andy Chish，2022，5 页）是“从光到颜色”的提纲，主干是**辐射度学 → 光度学 → 色度学**。它和本文档的关系是：**主干重合，但停在色度学门口**。

**（1）它讲了什么，对应本文档哪一节**

| 它的内容 | 页 | 本文档对应 |
|---|---|---|
| 辐射度学五个量（Q、Φ、E、I、L）与单位 | 1–2 | 1.2.1、1.8.4 |
| $E = \Phi/A = \Phi/(4\pi r^2)$ | 1 | 1.2.3 第二步、1.8.1 |
| 直射与斜射（$\cos\theta$） | 2 | 1.2.3 第二步 |
| 立体角与 $I = \Phi/(4\pi)$ | 2 | 1.2.2（1）、1.3.2（2） |
| $L = d^2\Phi/(dA\,d\omega)$ | 2 | 1.2.1（6）、1.8.4 |
| SPD 与 XYZ 三元组 | 3 | 1.4.1、3.1、3.3、5.1 |
| 光度学与 CIE 视见曲线 | 3 | 1.3.1 |
| 辐射/光度单位对照表 | 3 | 1.3.6（1） |
| 亮度实例（HDR、天空、灯泡、太阳） | 3 | 1.3.5、1.8.4 |
| 色度学、锥体响应、配色函数 | 4 | 1.4.1、3.2、3.3 |
| XYZ、色度坐标、CIE 1931 | 4–5 | 1.4.2、5.1、5.2.1 |
| sRGB / DCI-P3 / ACEScg | 5 | 6.2、6.1.4、4.1.2（ACEScg 本文档未展开） |
| XYZ ↔ RGB 矩阵 | 5 | 5.4.3（CIE 1931 RGB ↔ XYZ）、5.5.3（sRGB 矩阵推导） |

**（2）它简化或需要补充说明的地方**

| 它的写法 | 问题 | 正确写法 |
|---|---|---|
| “Photometry = Radiometric × CIE curve” | 量纲不对：W × 无量纲 = W，不是 lm；而且漏了积分 | $X_v = K_m\int X_{e,\lambda}V\,d\lambda$，$K_m = 683$ lm/W |
| $E = \Phi/(4\pi r^2)$ | 只对**各向同性点光源**成立 | 一般式 $E = \int L\cos\theta\,d\omega$；点光源才是 $I\cos\theta/d^2$ |
| “60 瓦的灯泡亮度约为 12 万尼特” | 这是**整个灯泡投影面积上的平均值** $L = \Phi/(\pi A)$，不是灯丝亮度 | 灯丝约 $2\times10^7$ cd/m²，磨砂外壳约 $2\times10^4$ cd/m²，差两个数量级 |
| “地平线上的太阳亮度为 60 万尼特” | 这是**大气衰减后**的值 | 太阳光球 $1.6\times10^9$ cd/m²；地平线附近被消光降到 $10^5$–$10^6$ |
| “晴空的亮度约为 8000 尼特” | 天空亮度随天顶角变化很大 | 天顶约 3000–5000 cd/m²，地平线附近可达 $10^4$ |

**（3）它没讲的部分**

| 缺的内容 | 本文档在哪补 |
|---|---|
| 光出射度 $M_v$ 与反射率 $\rho$ | 1.3.2（4）（6）、1.3.3 |
| $E = \int L\cos\theta\,d\omega$（radiance 积分成 irradiance） | 1.6.4（2） |
| 渲染方程、BRDF、能量守恒 | 1.6.3 |
| radiance 沿光线不变 | 1.8.4 |
| 相机成像链（像面照度、曝光量、响应函数） | 1.6.4（5）、1.8.5 |
| 感知层（brightness / lightness / 适应 / H-K 效应） | 1.8.3、1.8.4 |
| 中文术语歧义（“亮度”对应八个英文词） | 1.8.6 |

**（4）结论**

- 它把“辐射度 → 光度 → 色度”这条主干讲清楚了，**作为提纲是合格的**
- 但它停在色度学门口：**渲染传输、成像、感知三层都没进去**
- 本文档 1.2–1.8 正好补上这三层；1.3.6、1.5.4、1.6.4 补的是它最含糊的那一步——**单位怎么从 W 走到 cd/m²**

### 1.8 物理层、信号层、感知层：术语与判断

1.2–1.5 讲“光是什么”，1.6 讲“别人怎么用”。这一节把剩下的术语一次收干净：**同一个“亮度”，在物理层、信号层、感知层各指什么，怎么判断，怎么用。**

#### 1.8.1 三组最容易说错的对比

**（1）illuminance ≠ 光源的发光强度**

| | 发光强度 $I_v$ | 照度 $E_v$ |
|---|---|---|
| 属于谁 | 光源 | 被照表面 |
| 定义 | 单位立体角内的光通量 | 单位面积上的入射光通量 |
| 单位 | cd = lm/sr | lx = lm/m² |
| 随距离变吗 | **不变** | **按 $1/d^2$ 衰减** |
| 测量仪器 | 配光曲线测量仪 | 照度计 |

两者的桥梁：

$$
E_v = \frac{I_v \cos\theta}{d^2}
$$

- $E_v$：被照表面的照度（lx）
- $I_v$：光源在该方向的发光强度（cd）
- $\theta$：表面法线与入射方向的夹角
- $d$：光源到表面的距离（m）

同一个灯泡 $I_v = 100$ cd 固定不变，但桌面照度随距离迅速下降：1 m 处 100 lx，2 m 处 25 lx，3 m 处 11 lx。

> 口诀：**单位是 cd，说的是光源朝某方向有多强；单位是 lx，说的是某个面收到多少。** 换灯泡改 $I_v$，挪桌子只改 $E_v$。

**（2）luminance ≠ 反射率**

$L_v$ 有单位 cd/m²，$\rho$ 是无量纲比例；而且反射只是 $L_v$ 的三个来源之一：

| 来源 | 例子 | $L_v$ 由什么决定 | $\rho$ 起作用吗 |
|---|---|---|---|
| 自发光 emission | LED、OLED 屏幕、灯丝、太阳 | 驱动电流、温度、材料 | 不起作用 |
| 反射 reflection | 纸、墙、月球、桌面 | 照度 × 反射率，再按方向分布 | 起作用（朗伯面 $L_v = \rho E_v/\pi$） |
| 透射 transmission | 毛玻璃、雾、LCD 背光穿过面板 | 背光亮度 × 透射率 $\tau$ | 不起作用，用 $\tau$ |

- 手机屏幕在暗室里 $L_v = 300$ nit，环境照度接近 0，$\rho E_v/\pi \approx 0$——**完全来自自发光**
- 同一块屏幕在阳光下，反射环境光又叠加约 $1.6\times10^3$ cd/m²（按 $\rho\approx0.05$），这部分才与 $\rho$ 有关
- 磨砂玻璃后面的灯：$L_v$ 由背光亮度乘 $\tau$ 决定，$\rho$ 完全用不上

**（3）“入射 / 出射”要说到具体是哪一段**

只有 $E_v$、$M_v$、$L_v$ 能用这两个词粗略描述，$\Phi_v$ 和 $I_v$ 都不在表面上。

| 想说的话 | 该用的量 | 精确表述 | 单位 |
|---|---|---|---|
| 这个光源总共发了多少光 | $\Phi_v$ | 光通量 | lm |
| 这个光源朝那个方向有多强 | $I_v$ | 发光强度 | cd |
| 有多少光落到这个面上 | $E_v$ | 照度 | lx |
| 这个面总共往外发了多少光 | $M_v$ | 光出射度 | lm/m² |
| 这个面朝观察者方向有多亮 | $L_v$ | 光亮度 | cd/m² |
| 这个面把入射光反射回多少比例 | $\rho$ | 反射率 | 无量纲 |

> 记忆句：**$\Phi$ 是总量，$I$ 朝方向，$E$ 落上来，$M$ 全出去，$L$ 沿视线，$\rho$ 是比例。**

#### 1.8.2 信号层：文件里存的“亮度”

这些是“存进文件里的数”，不是物理亮度，也不是感知明度。

| 记号 | 名称 | 公式 | 范围 | 出现在 |
|---|---|---|---|---|
| $Y'$ | luma（亮度信号） | $0.299R' + 0.587G' + 0.114B'$（BT.601） | 16–235（8 bit 视频） | JPEG、MPEG、H.264 |
| $Y$ | relative luminance（相对亮度） | $0.2126R_{lin} + 0.7152G_{lin} + 0.0722B_{lin}$ | 0–1 | sRGB、WCAG |
| $V$ | value（HSV/HSB） | $\max(R,G,B)$ | 0–1 | 调色板、颜色选择器 |
| $L$ | lightness（HSL） | $(\max + \min)/2$ | 0–1 | CSS、设计软件 |
| $I$ | intensity（HSI） | $(R+G+B)/3$ | 0–1 | 图像分割、阈值 |
| $L^*$ | lightness（CIELAB） | $116f(Y/Y_n) - 16$ | 0–100 | 色差、色彩管理 |
| — | gray level（灰度） | 量化后的 $Y'$ 或 $Y$ | 0–255 | 灰度图、直方图 |

> $Y'$ 与 $Y$ 的详细区别（为什么码流里存的是 $Y'$）见《YUV 家族与色度子采样》第 2 节。

**（1）同一个黄色，五个“亮度”给出五个答案**

以纯黄 $(R,G,B)=(1,1,0)$ 和纯蓝 $(0,0,1)$ 为例：

| 表示 | 纯黄 | 纯蓝 | 说明 |
|---|---|---|---|
| HSV 的 $V$ | 1.00 | 1.00 | 两者都“最亮”，完全分不出差别 |
| HSL 的 $L$ | 0.50 | 0.50 | 两者都“中等”，也分不出 |
| HSI 的 $I$ | 0.67 | 0.33 | 有差别，但不是感知亮度 |
| luma $Y'$（8 bit） | 226 | 29 | 接近视频里的观感 |
| 相对亮度 $Y$ | 0.928 | 0.072 | 线性光加权，差约 13 倍 |
| CIELAB $L^*$ | 97 | 32 | 感知明度，差 65 |

- **$V$ 和 $L$ 只是 RGB 的几何变换，不是明度**。纯黄和纯蓝在 HSV/HSL 里“一样亮”，但人眼看到的是天壤之别
- **$Y'$ 比 $V/L$ 更接近感知**，因为它在伽马域加权，权重来自人眼灵敏度
- **$L^*$ 才是感知均匀的明度**，它做了立方根压缩，让“数值差 = 感觉差”

**（2）灰度 128 不是 50% 亮度**

sRGB 的编码值经过伽马校正，编码 128 对应的线性相对亮度只有约 **21.6%**：

| 表示 | 编码值 | 相对亮度 $Y$ | 明度 $L^*$ |
|---|---|---|---|
| sRGB 中灰 | 128 | 21.6% | 53.6 |
| 18% 灰卡 | 约 118 | 18.0% | 49.5 |
| 线性光 50% | — | 50.0% | 76.1 |

- 摄影里的“中灰”是 **18% 反射率**，对应 sRGB 约 **118**、$L^* = 50$
- 软件里的“128 中灰”是**编码中点**，不是感知中点，也不是光强中点
- 把 sRGB 128 当“50% 亮度”去做线性混合，结果一定偏暗

> 这就是为什么亮度调整、alpha 混合、光照计算都应该在**线性空间**做，而不是直接在 sRGB 编码值上做。

#### 1.8.3 感知层：brightness 与 lightness

**（1）定义**

- **brightness（亮度/视亮度）**：一个区域看起来发出、透过或反射了多少光的**主观属性**
- **lightness（明度）**：在**同样照明**条件下，一个区域的 brightness 相对于“看起来是白色（或高透射）”的区域的**判断**

差别就在“**同样照明**”和“**相对于白**”这两个限定：

| | brightness | lightness |
|---|---|---|
| 参照 | 无（绝对感受） | 同样照明下的白 |
| 会不会随照明变化 | 会 | 基本不变（明度恒常性） |
| 典型量 | CIECAM02 的 $Q$ | CIELAB 的 $L^*$、CIECAM02 的 $J$ |
| 中文 | 亮度、视亮度 | 明度 |

**（2）棋盘阴影：luminance 相同，lightness 不同**

Adelson 的棋盘阴影错觉里，标为 A 的“黑格”和标为 B 的“白格”在屏幕上的**像素值完全相同**，但 B 看起来明显更亮。原因是视觉系统先估计了“阴影”这个照明条件，再把 B 的亮度“除以”阴影的衰减。

- **luminance 是物理量，lightness 是大脑解释后的结果**
- 两者之间隔着一个“照明估计”（illumination estimation）
- 图像处理里的 Retinex、同态滤波，做的就是显式估计并分离这个照明分量

**（3）恒常性与效应**

| 现象 | 英文 | 含义 |
|---|---|---|
| 亮度恒常性 | brightness constancy | 照明变化时，主观亮度保持相对稳定 |
| 明度恒常性 | lightness constancy | 照明变化时，物体明度判断保持稳定 |
| 同时对比 | simultaneous contrast | 同一灰度放在不同背景上显得不同亮 |
| 亥姆霍兹–科尔劳施效应 | Helmholtz–Kohlrausch effect | 同等 luminance 下，高饱和颜色显得更亮 |
| 亨特效应 | Hunt effect | 亮度升高时，感知彩度升高 |
| 史蒂文斯效应 | Stevens effect | 亮度升高时，感知对比度升高 |
| 浦肯野效应 | Purkinje shift | 暗视觉下光谱灵敏度向蓝移（555 nm → 507 nm） |
| 贝佐尔德–布吕克偏移 | Bezold–Brücke shift | 亮度变化引起感知色相偏移 |

这些效应说明：**brightness 不是 luminance 的单一函数**，还受饱和度、背景、适应状态、照明估计影响。

**（4）Stevens 幂律：把感受变成数**

$$
S = k\,(I - I_0)^n
$$

- $S$：主观感受强度（被试报告的量表值）
- $I$：物理刺激强度（例如 luminance，cd/m²）
- $I_0$：阈值，低于它感受为 0
- $k$：比例常数，由量纲和实验设置决定
- $n$：幂指数，$n<1$ 表示感受被压缩，$n>1$ 表示扩张
  - 亮度（暗背景中的点光源）$n$ 常见约 0.3–0.5
  - 明度（反射色样）$n$ 常见约 0.5；CIELAB 的立方根相当于 $n \approx 1/3$，是工程简化
  - 电击 $n \approx 3.5$：刺激翻倍，感受增加约 11 倍

> **幂指数随实验条件变化很大。** 背景亮度、观察者、刺激大小都会改变 $n$，同一类刺激在不同研究里从 0.3 到 0.7 的报道都有。**真正稳定的是 $L^*$ 的立方根结构**（由 CIE 规定），而不是某一个实验测出的指数。

**（5）CIELAB 的明度公式**

$$
L^* = 116\, f\!\left(\frac{Y}{Y_n}\right) - 16,
\qquad
f(t) =
\begin{cases}
t^{1/3}, & t \gt \left(\frac{6}{29}\right)^3 \\[4pt]
\frac{1}{3}\left(\frac{29}{6}\right)^2 t + \frac{4}{29}, & t \le \left(\frac{6}{29}\right)^3
\end{cases}
$$

- $L^*$：明度，0（黑）到 100（白）
- $Y$：颜色的相对亮度（0–1，线性光加权）
- $Y_n$：白点的相对亮度；三刺激值归一到“白点 $Y_n=100$”时取 1
- $Y/Y_n$：相对于白的比例，这就是“lightness 相对白”的数学体现
- $116$ 和 $-16$：让 $Y/Y_n = 1$ 时 $L^* = 100$、$Y/Y_n = 0$ 时 $L^* = 0$ 的标定常数
- $t^{1/3}$：立方根压缩，对应亮度幂律的 $n \approx 1/3$
- 分段点 $(6/29)^3 \approx 0.008856$：暗端改用线性段，避免立方根在 0 附近斜率无穷大
- 线性段系数 $\frac{1}{3}\left(\frac{29}{6}\right)^2 \approx 7.787$：保证分段点处函数值与斜率都连续

| $Y/Y_n$ | $L^*$ | 直观 |
|---|---|---|
| 1.00 | 100 | 纯白 |
| 0.80 | 92 | 白纸 |
| 0.18 | 49.5 | 中性灰卡 |
| 0.04 | 24 | 黑绒 |
| 0.00 | 0 | 纯黑 |

**（6）为什么感知量不能由物理量直接算出**

brightness 至少依赖六个输入：

$$
Q = F\big(L_v,\ A,\ C,\ S,\ t,\ \text{任务}\big)
$$

- $Q$：brightness（绝对感知亮度）
- $L_v$：光亮度（物理输入）
- $A$：适应亮度水平
- $C$：空间上下文（背景亮度、邻近区域、边框）
- $S$：色度（饱和度、色相，通过 H-K 效应影响亮度感）
- $t$：时间（暗适应/明适应需要几十秒到几十分钟）
- 任务：被试在做什么判断（检测、匹配、排序）

$F$ 没有闭式解，只能用色貌模型（CIECAM02、CAM16）近似。而 lightness 因为有“相对白”这个锚点，反而可以用 $L^*$ 这样的闭式公式近似——**这正是 lightness 比 brightness 更好用的原因**。

#### 1.8.4 radiance 与 brightness 的关系

radiance 是整条链的**起点**，但它和 lightness / brightness 之间隔着好几层，不能直接换算。

**（1）定义与三个关键性质**

$$
L_e = \frac{d^2\Phi_e}{dA \cos\theta \, d\Omega}
\quad \left[\mathrm{W/(sr \cdot m^2)}\right]
$$

- $L_e$：radiance，辐射亮度
- $d^2\Phi_e$：给定方向上、立体角 $d\Omega$ 内、穿过面元 $dA$ 的辐射通量（W）
- $dA$：面元面积（m²）
- $\theta$：面元法线与观察方向的夹角
- $dA\cos\theta$：**投影面积**，斜着看时有效面积变小
- $d\Omega$：观察方向上的立体角元（sr）

光谱形式：$L_{e,\lambda} = dL_e/d\lambda$，单位 W/(sr·m²·nm)。与 luminance 的关系就是一次人眼加权：

$$
L_v = K_m \int_{380}^{780} L_{e,\lambda}(\lambda)\, V(\lambda)\, d\lambda
$$

三个关键性质：

| 性质 | 公式 | 含义 |
|---|---|---|
| 沿光线不变 | $L_e(x_1,\omega) = L_e(x_2,\omega)$ | 无吸收无散射时，radiance 沿一条光线是常数 |
| 与距离无关 | $L_e \ne f(d)$ | 太阳表面 radiance 在地球和火星都一样 |
| 可加 | $L_e^{\text{total}} = \sum_i L_{e,i}$ | 多光源照同一点，radiance 直接相加 |

这三条让 radiance 成为**渲染方程和相机成像模型的核心量**：沿光线不变 → 可以“追踪光线”；与距离无关 → 可以“预计算环境贴图”；可加 → 可以“多光源叠加”。

**（2）从 radiance 到 brightness 的完整链条**

```mermaid
graph TD
    LE["radiance L_e<br/>W/(sr·m²)<br/>纯物理"] -->|"V(λ) 加权 × K_m"| LV["luminance L_v<br/>cd/m²<br/>物理 + 人眼"]
    LV -->|"镜头、光圈、曝光"| F["图像强度 f<br/>无量纲"]
    F -->|"响应函数 g"| C["相机响应 c(x)<br/>DN"]
    LV -->|"眼睛光学成像"| RET["视网膜照度"]
    RET -->|"视锥/视杆 + 适应"| NEU["神经信号"]
    NEU -->|"大脑解释"| Q["brightness Q<br/>绝对感知"]
    NEU -->|"除以照明估计"| J["lightness J / L*<br/>相对感知"]
```

| 环节 | 量 | 公式 | 单位 | 怎么测 |
|---|---|---|---|---|
| 辐射源 | radiance $L_e$ | $d^2\Phi_e/(dA\cos\theta\,d\Omega)$ | W/(sr·m²) | 光谱辐射计 |
| 人眼加权 | luminance $L_v$ | $K_m\int L_{e,\lambda}V\,d\lambda$ | cd/m² | 亮度计 |
| 相机成像 | 图像强度 $f$ | $f \approx k\,L_v\,t/N^2$ | 无量纲 | 读像素 |
| 编码 | 响应 $c$ | $c = g(f)$ | DN | 读像素 |
| 感知（绝对） | brightness $Q$ | 无闭式公式 | — | 心理物理实验 |
| 感知（相对） | lightness $J$ | 近似 $f(Y/Y_n)$ | 0–100 | 心理物理实验 |

表中 $f \approx k L_v t / N^2$ 的符号：$k$ 是由量子效率、透过率、像素面积决定的常数；$t$ 是曝光时间（s）；$N$ 是光圈 f 数（$N = f_{\text{焦距}}/D_{\text{孔径}}$），$N^2$ 在分母，f 数越大进光量按平方减少。

**（3）四者对照**

| 维度 | radiance $L_e$ | luminance $L_v$ | brightness | lightness |
|---|---|---|---|---|
| 本质 | 物理辐射量 | 物理光度量 | 主观感知（绝对） | 主观判断（相对白） |
| 单位 | W/(sr·m²) | cd/m² | 无 | 无（或 0–100） |
| 按人眼加权 | 否 | 是 | — | — |
| 与观察者无关 | 是 | 是 | 否 | 否 |
| 随距离变 | 不变 | 不变 | 不变 | 不变 |
| 随照明变 | 变 | 变 | 变 | **基本不变** |
| 随背景变 | 不变 | 不变 | **变** | **变** |
| 随色度变 | 不变 | 不变 | **变**（H-K 效应） | 略变 |
| 仪器直读 | 能 | 能 | 不能 | 不能 |
| 参照 | 无 | 人眼 $V(\lambda)$ | 无（绝对感受） | 同样照明下的白 |
| 典型符号 | $L_e$ | $L_v$ | $Q$ | $J$、$L^*$ |

一句话区分：

- **radiance 问“有多少辐射能量沿这个方向走”**——与观察者完全无关
- **luminance 问“这些能量里，人眼觉得有用的有多少”**——仍与观察者无关，只与“标准观察者”有关
- **brightness 问“这个观察者此刻觉得多亮”**——依赖适应、背景、色度、面积、时间
- **lightness 问“相对于同样照明下的白，这个表面有多亮”**——依赖照明估计，主要反映反射率

**（4）为什么 radiance 不能直接换算成 brightness**

五个反例，每个都保持 $L_v$ 不变、只改一个变量：

| 反例 | 保持不变的 | 改变的 | 结果 |
|---|---|---|---|
| 电影院 vs 白天看同一屏幕 | 屏幕 $L_v$ | 适应亮度 $A$ | 电影院刺眼，白天平淡 |
| 灰块放黑底 vs 白底 | 灰块 $L_v$ | 背景 $C$ | 黑底上显得更亮 |
| 高饱和红 vs 同亮度灰 | $L_v$ | 色度 $S$ | 红显得更亮（H-K） |
| 小光点 vs 大面积同亮度面 | $L_v$ | 面积 | 大面积显得更亮 |
| 闪光 vs 持续光 | $L_v$ | 时间 $t$ | 闪光显得更亮（Broca–Sulzer） |

但 radiance 是**必要条件**：radiance 为 0，就没有光进入眼睛，brightness 必为 0。所以：

> **radiance 决定 brightness 的“上限”和“必要条件”，但不决定它的具体数值。**

**（5）数值例子：同一块灰卡在三种照明下**

灰卡 $\rho = 0.18$：

| 场景 | 照度 $E_v$ | 灰卡 $L_v = \rho E_v/\pi$ | brightness | lightness |
|---|---|---|---|---|
| 昏暗室内 | 50 lx | 2.9 cd/m² | 很暗 | 中灰 $L^* \approx 50$ |
| 办公室 | 500 lx | 28.6 cd/m² | 中等 | 中灰 $L^* \approx 50$ |
| 晴天户外 | 50,000 lx | 2865 cd/m² | 刺眼 | 中灰 $L^* \approx 50$ |

固定照明 500 lx，只改反射率：

| 表面 | $\rho$ | $L_v$（cd/m²） | $L^*$ | 直观 |
|---|---|---|---|---|
| 雪 | 0.90 | 143 | 96 | 接近白 |
| 白纸 | 0.80 | 127 | 92 | 白 |
| 中性灰卡 | 0.18 | 28.6 | 50 | 中灰 |
| 黑绒 | 0.04 | 6.4 | 24 | 接近黑 |

**结论**：radiance / luminance 随“照明 × 反射率”变；brightness 随 luminance 变，但还受适应和背景影响；**lightness 主要随反射率变，几乎不受照明影响**。这就是为什么颜色科学描述“颜色有多亮”用 lightness，照明工程描述“这个面有多亮”用 luminance。

#### 1.8.5 图像形成：四个词与三套字母

**（1）四个长得像的词**

| 英文 | 中文 | 词性 | 含义 | 例子 |
|---|---|---|---|---|
| **illumination** | 照明、光照 | 过程/条件/场 | 用光照射物体的行为、环境，或空间变化的入射光场 | 室内照明、同态滤波里的 $i(x,y)$ |
| **illuminant** | 照明体、光源 | 名词（光谱） | 具有特定光谱功率分布的光 | D65、A、F2 |
| **illuminance** | 照度 | 物理量 | 入射到单位面积的光通量，lx | 桌面 500 lx |
| **luminance** | 光亮度 | 物理量 | 沿某方向、单位投影面积、单位立体角的光通量，cd/m² | 屏幕 300 nit |

记忆：**-ance 结尾的是量**（illuminance、luminance、radiance、irradiance）；**-ation 结尾的是过程/条件/场**（illumination）；**-ant 结尾的是光源**（illuminant）。

**（2）三套字母，同一个乘法模型**

“照明 × 反射率”这个模型只有一套，但三支文献给了它三套完全不同的字母。**读论文时踩的坑几乎全在字母上，不在模型上。**

| 传统 | 观测/输出 | 照明 | 反射率 | 相机常数 | 模型 |
|---|---|---|---|---|---|
| Forsyth & Ponce | $C(x)$ | $I(x)$ | $\rho(x)$ | $k_c$ | $C = k_c I \rho$ |
| 同态滤波（Gonzalez & Woods） | $f(x,y)$ | $i(x,y)$ | $r(x,y)$ | — | $f = i \cdot r$ |
| Retinex（Land；Jobson 等） | $I(x,y)$ | $L(x,y)$ | $R(x,y)$ | — | $I = R \cdot L$ |

**Forsyth & Ponce** 写的是相机响应形式：

$$
C(x) = k_c \, I(x) \, \rho(x)
$$

- $C(x)$：相机响应，模型里的观测量
- $k_c$：相机常数，把增益、曝光时间、光圈折成一个常数
- $I(x)$：照明（illumination），落到该点的入射光
- $\rho(x)$：反射率（reflectance / albedo），无量纲 0–1

紧接着取对数，因为乘法在对数域变加法：

$$
\log C(x) = \log k_c + \log I(x) + \log \rho(x)
$$

这是后面所有“照明–反射分离”算法的起点：$\log k_c$ 是常数，$\log I$ 空间变化缓慢（低频），$\log \rho$ 含边缘与纹理（高频），于是可以按频率把两者分开。

**同态滤波**（Gonzalez & Woods，源头是 Oppenheim–Schafer–Stockham 1968）用另一套字母：

$$
f(x,y) = i(x,y) \cdot r(x,y)
$$

- $f(x,y)$：图像（image），即输入的那张图
- $i(x,y)$：照明分量，$0 < i(x,y) < \infty$
- $r(x,y)$：反射分量，$0 < r(x,y) < 1$
- 两个不等式是 G&W 明确写出的约束：照明恒正、反射率落在 0 与 1 之间

完整流程就是把这个乘法变成加法、滤完再变回来：

$$
\begin{aligned}
\ln f &\;\xrightarrow{\text{DFT}}\; F = I + R \\
&\;\xrightarrow{\;H(u,v)\;}\; Z = H \cdot F \\
&\;\xrightarrow{\text{IDFT}}\; z \;\xrightarrow{\;\exp\;}\; g
\end{aligned}
$$

- $\ln$ 把乘法变加法：$\ln f = \ln i + \ln r$
- $F$、$I$、$R$ 分别是 $\ln f$、$\ln i$、$\ln r$ 的频谱——**注意这里的 $I$、$R$ 是频域的量，又是一次字母重载**
- $H(u,v)$ 是同态滤波器，通常是**高频提升**：低频增益 $< 1$ 压照明，高频增益 $> 1$ 提反射
- $g$ 是最终输出，$\exp$ 把对数域变回原域

> 注意：这里被取对数的是**图像 $f$**，不是 luminance。同态滤波从头到尾没有出现过 cd/m²。

**Retinex**（Land & McCann 1971 起，到 Jobson–Rahman–Woodell 的 SSR / MSR / MSRCR）用第三套字母：

$$
I(x,y) = R(x,y) \cdot L(x,y)
$$

- $I(x,y)$：观测图像，等价于上面的 $f$
- $R(x,y)$：反射率分量，Retinex 要恢复的目标
- $L(x,y)$：照明分量，待求解的未知量
- 乘法可交换，写成 $I = R \cdot L$ 还是 $I = L \cdot R$ **完全等价**

**为什么用 $L$ 而不是 $i$**：Retinex 文献里 $I$ 已经固定表示**图像**，照明必须另找字母；$L$ 是 Light / iLlumination 的首字母，从 Land 时代起就这么写。代价是 $L$ 同时撞上三样东西：luminance $L_v$、CIELAB 的明度 $L^*$、以及 lightness 这个词本身。**Retinex 的 $L$ 与这三者都无关**——它只是一个与图像同量纲的照明场。

由 $I = R \cdot L$ 得 $L = I/R$，即“**如果该点表面是理想白（$R = 1$），图像会长成什么样**”。所以：

- $L$ 与 $I$ **同量纲**（都停在图像强度那一层），不是 cd/m² 的 luminance
- $L$ 也不是 0–100 的 $L^*$，更不是 lightness——它没有经过任何视觉模型
- 物理上 $L$ 对应“照度 × 曝光 × 镜头”，但文献里通常不换算成 lx，只当作一个待估的场

标准解法（对数域）：$\log I = \log R + \log L$，用低通滤波估计 $\log L$，减掉就得到 $\log R$。单尺度 Retinex（SSR）写成：

$$
R_{\text{SSR}}(x,y) = \log I(x,y) - \log\big(F(x,y) * I(x,y)\big)
$$

- $R_{\text{SSR}}$：Retinex 的**输出**（对数域的反射率估计）。注意这里的 $R$ 已经是“结果”，不再是乘法模型里那个待乘的因子——**同一个字母 $R$ 在 Retinex 内部就有两种用法**
- $F$：归一化高斯环绕函数（$\iint F = 1$），$\sigma$ 控制“环绕”的范围
- $*$：卷积
- 多尺度版本 MSR 把几个不同 $\sigma$ 的 SSR 加权求和（权重和为 1）；MSRCR 再乘一个色彩恢复因子，抑制灰化

**（3）三套字母怎么互相翻译**

| 含义 | Retinex | Forsyth & Ponce | 同态滤波 / 本文档 | 量纲 |
|---|---|---|---|---|
| 观测图像 / 响应值 | $I$ | $C$ | $f$（线性）/ $c$（编码后） | 与曝光相关 |
| 照明 | $L$ | $I$ | $i$ | 与观测图像相同 |
| 反射率 | $R$ | $\rho$ | $r$ | 0–1（无量纲） |
| 相机常数 | — | $k_c$ | 折进 $g$ | — |

本文档正文统一用 $f = i \cdot r$ 与 $c = g(f)$，因为 $i$/$r$ 不会和 luminance $L_v$、红色通道 $R$ 撞车。引用 F&P 时写 $C = k_c I \rho$，引用 Retinex 时写 $I = R \cdot L$ 并注明“原文用 $L$ 表示照明”。

**（4）三条读法规则**

1. **看到 $L$ 先问：是 luminance 还是 illumination？** 有 cd/m² 就是 luminance；出现在 $I = R \cdot L$ 里就是照明场
2. **看到 $I$ 先问：是图像还是照明？** 在 Retinex 的 $I = R \cdot L$ 里是图像；在 F&P 的 $C = k_c I \rho$ 里是照明；在 HSI 三元组 $(H,S,I)$ 里是 $(R+G+B)/3$
3. **看到 $R$ 先问：是反射率还是红色通道？** 出现在乘法分解里是反射率；出现在 $(R,G,B)$ 里是红色

**（5）与感知层的连接**

Retinex 的 $R$ 是**物理量**（反射率），lightness 是**感知量**。Land 的假设是：视觉系统通过比较图像各处的强度比值把照明除掉，估计出反射率，而这个估计就是 lightness。于是三者的分工是：

- $L$（Retinex 照明）——要**除掉**的东西
- $R$（Retinex 反射率）——要**保留**的东西，是 lightness 的物理代理
- lightness——$R$ 的感知对应物

所以 $L$ 既不是 lightness，也不是 luminance。看到 $I = R \cdot L$ 里的 $L$，第一反应应该是“照明场”，而不是“亮度”。

#### 1.8.6 中文歧义、对比度与判断流程

**（1）“亮度”可能对应八个英文词**

| 中文 | 可能对应 | 怎么判断 |
|---|---|---|
| 亮度 | **luminance** | 有单位 cd/m²、nit；屏幕/投影/纸张参数；XYZ 的 Y |
| 亮度 | **brightness** | 无单位；描述主观感受；“亮度滑块” |
| 亮度 | **luma** | 视频/JPEG 的 Y' 分量；有 16–235 的范围 |
| 亮度 | **value** | HSV/HSB 的 V；Photoshop 的“明度”滑块 |
| 亮度 | **intensity** | HSI 的 I；图像处理教材里的“亮度分量” |
| 亮度 | **illuminance** | 有单位 lx；“桌面亮度”口语；照度计 |
| 亮度 | **image intensity $f$** | 出现在 $f = i \cdot r$ 里；是模型观测量，不是物理量 |
| 亮度 | **camera response $c(x)$** | 出现在 $c = g(f)$ 里；是编码后的像素值 |

**（2）“明度”也不是唯一译法**

| 中文 | 英文 | 出现场景 |
|---|---|---|
| 明度 | lightness | CIELAB $L^*$、HSL $L$、CIE 术语 |
| 明度 | value | Munsell $V$、HSV/HSB $V$、Photoshop HSB |
| 明度 | brightness | 少数教材把 HSV 的 V 叫 brightness |
| 辉度 | luminance | 日文、台湾地区用语；大陆少用 |
| 视亮度 | brightness | 强调“主观感受”时的严谨译法 |
| 光亮度 | luminance | 强调“物理量”时的严谨译法 |

**（3）其他容易混的中文词**

| 中文 | 英文 | 说明 |
|---|---|---|
| 明暗 | light and shade | 艺术/摄影用语，不是量 |
| 影调 | tonality | 画面明暗分布结构（高调/低调/中间调） |
| 色阶 | levels / gray levels | 灰度等级；Photoshop 的“色阶”是直方图拉伸工具 |
| 灰度 | gray level / grayscale | 单通道编码值，不是 luminance |
| 色调 | hue / tone | **歧义**：色彩语境指 hue，摄影语境指 tone |
| 反差 | contrast | 摄影/胶片语境，等同对比度 |
| 深浅 | — | 口语，通常指明度或饱和度，需看语境 |
| 浓淡 | — | 口语，多指饱和度/浓度，不是亮度 |

> 写文档时的建议：**首次出现时写“英文（中文）”**，例如 “luminance（光亮度）”、“lightness（明度）”，后面再简写。只写“亮度”一定会被误读。

**（4）对比度家族**

对比度不是“亮度”，而是**两个区域之间明暗差异的程度**——它描述关系，不描述某个区域的亮度水平，所以不能和 luminance / brightness / lightness 并列成“第四种亮度”。

| 名称 | 公式 | 适用场景 | 范围 |
|---|---|---|---|
| 韦伯对比度 | $C_W = \frac{L_t - L_b}{L_b}$ | 小目标在均匀背景上 | $-1$ 到 $\infty$ |
| 迈克尔逊对比度 | $C_M = \frac{L_{max} - L_{min}}{L_{max} + L_{min}}$ | 周期条纹、光栅 | $0$ 到 $1$ |
| RMS 对比度 | $C_{RMS} = \frac{\sigma_I}{\bar{I}}$ | 自然图像整体统计 | $0$ 到 $\infty$ |
| WCAG 对比度比 | $R = \frac{L_1 + 0.05}{L_2 + 0.05}$ | 网页文字可读性 | $1$ 到 $21$ |
| 显示器静态对比度 | $L_{white} / L_{black}$ | 屏幕规格 | 例如 $1000:1$ |
| 动态范围 | $\log_2 \frac{L_{max}}{L_{min}}$ | 相机/HDR | 以 stop 计 |

- $L_t$ 是目标亮度，$L_b$ 是背景亮度
- $L_{max}, L_{min}$ 是画面中的最大/最小亮度
- $\sigma_I$ 是像素强度标准差，$\bar{I}$ 是均值
- $L_1, L_2$ 是两种颜色的相对亮度（0–1），$+0.05$ 避免除零

要点：**韦伯**描述“目标比背景亮多少”，适合小目标检测；**迈克尔逊**描述“条纹的调制深度”，最大值 1；**WCAG 比值**是网页无障碍标准，$4.5:1$ 是正文常见门槛；**显示器对比度**是白/黑亮度比，和感知对比度不是一回事；**动态范围**是全局跨度，**对比度**是局部差异，两者不能互换。

同一块灰色放在黑底上显得亮、放在白底上显得暗，这叫**同时对比（simultaneous contrast）**——说明对比度不仅是物理量，也是感知现象。做 UI 配色时，背景会改变前景的 apparent lightness。

**（5）五步判断**

拿到一个“亮度”，按顺序问：

1. **有单位吗？**
   - W/(sr·m²) → **radiance**
   - cd/m²、nit → **luminance**
   - lx → **illuminance**
   - lm → **luminous flux**
   - lm/m² → **luminous exitance**（与 lx 同量纲，但一个是出射、一个是入射）
   - cd → **luminous intensity**
   - 无单位 → 继续
2. **是视频/JPEG 的 Y' 分量吗？** → **luma**
3. **是 HSV 的 V、HSL 的 L、HSI 的 I 吗？** → **value / lightness / intensity**（都不是感知明度）
4. **是“相对于白”的判断吗？** → **lightness**
5. **是“眼睛觉得多亮”吗？** → **brightness**

**（6）常见误用**

| 误用 | 为什么错 | 正确说法 |
|---|---|---|
| 把 $Y'$ 叫 luminance | $Y'$ 是伽马域加权，不是线性光 | $Y'$ 是 luma；$Y$ 是 relative luminance；$L_v$ 才是 luminance |
| 把 HSV 的 $V$ 当明度 | $V = \max(R,G,B)$，纯黄和纯蓝都是 1 | $V$ 是 value，明度看 $L^*$ |
| 把投影仪“流明”当亮度 | lm 是光通量，不是 cd/m² | 投影仪标称亮度是光通量；画面实际光亮度还要除以屏幕面积并考虑增益 |
| 把照度当亮度 | lx 是入射量，cd/m² 是出射量 | 一个测“照到多少”，一个测“发出多少” |
| 把 brightness 和 lightness 混用 | 一个绝对、一个相对 | 有“同样照明下的白”参照就是 lightness |
| 把对比度当亮度 | 对比度是比值，无量纲 | 对比度高不等于整体亮 |
| 把 luminosity 当 luminance | luminosity 在天文里是总功率 | 色彩学里不要用 luminosity 代替 luminance |
| 在 sRGB 编码值上做线性运算 | 编码值不是线性光 | 先逆伽马，再计算，再编码 |
| 把“128 灰”当 50% 亮度 | 128 只有约 21.6% 相对亮度 | 18% 灰卡约 118，$L^*=50$ |
| 把 $f$ 或 $c(x)$ 叫 luminance | $f$ 是图像强度，$c$ 是相机响应，都还没换算成 cd/m² | $f = i \cdot r$，$c = g(f)$；luminance 是 $L_v$ |
| 说 brightness 只用于自发光物体 | CIE 定义包含 emit / transmit / reflect | 白纸、墙面也有 brightness |
| 把 illumination 只当“过程” | 图像形成里它还是空间变化的场 | illumination 既是条件，也是 $i(x)$ |
| 把 lightness 当“反射率感知” | 它是相对同样照明下白的判断 | 哑光表面下与 $\rho$ 高度相关，但不等同 |
| 把 radiance 直接当 brightness | radiance 是物理量，brightness 还受适应、背景、色度影响 | radiance 是必要条件，不是充分条件 |
| 认为 radiance 随距离变暗 | radiance 沿光线不变 | 变的是立体角/成像面积，不是 radiance |
| 把 radiosity 当 CIE 的 exitance | 图形学 radiosity 含反射，CIE exitance 也含反射，但图形学 exitance 只含自发光 | 见 1.6.1 的三套约定 |

#### 1.8.7 全术语总表

| 英文 | 中文 | 层 | 符号 | 单位/范围 | 感知均匀 | 一句话 |
|---|---|---|---|---|---|---|
| radiant flux | 辐射通量 | 物理 | $\Phi_e$ | W | — | 纯能量 |
| radiant intensity | 辐射强度 | 物理 | $I_e$ | W/sr | — | 每立体角能量 |
| radiance | 辐射亮度 | 物理 | $L_e$ | W/(sr·m²) | — | 每投影面积每立体角能量 |
| spectral radiance | 光谱辐射亮度 | 物理 | $L_{e,\lambda}$ | W/(sr·m²·nm) | — | 每纳米波长的 radiance |
| irradiance | 辐照度 | 物理 | $E_e$ | W/m² | — | 入射能量密度 |
| radiosity | 辐射出射度 | 物理 | $M_e$ | W/m² | — | 出射能量密度（图形学含义见 1.6.1） |
| luminous flux | 光通量 | 物理 | $\Phi_v$ | lm | — | 人眼加权后的总光 |
| luminous intensity | 发光强度 | 物理 | $I_v$ | cd | — | 每立体角光通量 |
| luminance | 光亮度 | 物理 | $L_v$ | cd/m² | — | 沿方向每投影面积每立体角光通量 |
| illuminance | 照度 | 物理 | $E_v$ | lx | — | 入射光通量密度 |
| luminous exitance | 光出射度 | 物理 | $M_v$ | lm/m² | — | 出射光通量密度 |
| exposure | 曝光量 | 物理 | $H$ | lx·s | — | 照度×时间 |
| relative luminance | 相对亮度 | 信号 | $Y$ | 0–1 | 否 | 线性 RGB 加权 |
| luma | 亮度信号 | 信号 | $Y'$ | 16–235（视频）/0–255（全范围） | 近似 | 伽马域加权 |
| gray level | 灰度 | 信号 | — | 0–255 | 否 | 量化编码值 |
| value | 明度/亮度值 | 信号 | $V$ | 0–1 | 否 | HSV 的 max |
| lightness (HSL) | 明度 | 信号 | $L$ | 0–1 | 否 | $(\max+\min)/2$ |
| intensity (HSI) | 强度/亮度 | 信号 | $I$ | 0–1 | 否 | RGB 平均 |
| image intensity | 图像强度 | 信号 | $f$ | 设备相关 | 否 | $f = i \cdot r$ 的观测量 |
| camera response | 相机响应 | 信号 | $c(x)$ | 0–255 / 0–1 | 否 | $c = g(f)$ 的输出 |
| illumination field | 照明场 | 物理 | $i(x)$ | 与照度同量纲 | — | 空间变化的入射光；Retinex 里记作 $L$ |
| reflectance / albedo | 反射率/反照率 | 物理 | $r(x)$, $\rho$ | 0–1 | — | 表面反射比例 |
| BRDF | 双向反射分布函数 | 图形学 | $f_r$ | 1/sr | — | 入射到出射的反射分布 |
| radiosity (graphics) | 图形学 radiosity | 图形学 | $B$ | W/m² | — | 单位面积总出射（含反射） |
| exitance (graphics) | 图形学 exitance | 图形学 | $E$ | W/m² | — | 单位面积自发光 |
| shading | 明暗分量 | 视觉 | $S$ | 与图像同 | — | 照明 × 法线点积 |
| lightness (Lab) | 明度 | 感知 | $L^*$ | 0–100 | 是 | 立方根压缩 |
| brightness | 亮度/视亮度 | 感知 | $Q$ | 无 | — | 主观绝对亮度 |
| lightness (CIE) | 明度 | 感知 | $J$ | 0–100 | 是 | 相对白的亮度 |
| value (Munsell) | 明度 | 感知 | $V$ | 0–10 | 是 | 经验明度阶 |
| contrast | 对比度 | 感知/物理 | $C$ | 无量纲 | — | 亮度比值 |
| dynamic range | 动态范围 | 物理 | — | stop/dB | — | 最亮/最暗跨度 |
| luminosity | 光度 | 天文 | $L$ | W | — | 天体总功率，勿混用 |

#### 1.8.8 用词选择与常见说法核对

**（1）各类语境里该用 lightness 还是 brightness**

结论：**在颜色科学和颜色空间里，绝大多数场合用 lightness；brightness 只在需要“绝对感知亮度”时才用。**

| 语境 | 该用的词 | 符号 | 理由 |
|---|---|---|---|
| CIELAB / CIELUV | **lightness** | $L^*$ | 定义就是相对白点的明度，0（黑）–100（白） |
| CIECAM02 / CAM16 | 两个都要 | $J$（lightness）、$Q$（brightness） | 模型显式区分相对与绝对 |
| Munsell | **value** | $V$ | 0–10 的经验明度阶，不叫 lightness 也不叫 brightness |
| HSL | **lightness** | $L$ | 名字就叫 lightness，但公式是 $(\max+\min)/2$，非感知均匀 |
| HSV / HSB | **value**（软件常标 brightness） | $V$ | $V = \max(R,G,B)$；Photoshop 的 B 滑块就是它 |
| HSI | **intensity** | $I$ | $(R+G+B)/3$，既不是 lightness 也不是 brightness |
| 显示器 / 照明工程 | **luminance**（物理）、**brightness**（感知） | $L_v$ | 规格书写 cd/m²；主观评价写 brightness |
| 摄影 | **brightness**（曝光/整体明暗）、**luminance**（测光） | — | “调亮一点”是 brightness；“测光表读 luminance” |
| 计算机视觉 | **intensity** $f$、**luminance**、**luma** $Y'$ | $f$, $L_v$, $Y'$ | 看具体在哪一层，见 1.8.5 |
| 计算机图形学 | **radiance**、**radiosity**、**BRDF** | $L_e$, $B$, $f_r$ | 见 1.6.1 的三套约定 |
| 网页无障碍（WCAG） | **relative luminance** | $Y$ | 0–1 线性加权，用来算对比度比 |
| 绘画 / 设计 | **value** | — | 美术里的“明度/色价”，指黑到白的深浅 |
| 日常颜色描述 | **lightness**（浅/深）、**chroma**（鲜艳/暗淡） | — | 见下表 |

五条判断规则：

1. **有 $L^*$、$J$、HSL 的 $L$、Munsell 的 $V$ 吗？** → 都是 lightness 家族（Munsell 叫 value）
2. **有 $Q$ 吗？** → brightness（CIECAM02 的绝对量）
3. **软件里写 “Brightness” 滑块，但底层是 HSV 的 $V$ 吗？** → 那是 value，不是 CIE brightness。Photoshop 的 “Brightness” 调整是加性偏移，也不是 brightness
4. **在说“这个颜色浅/深”吗？** → lightness（或 value）
5. **在说“这个颜色鲜艳/灰暗”吗？** → 那是 chroma / saturation，不是 brightness

**（2）英文颜色描述词对应哪个维度**

| 英文说法 | 对应维度 | 例子 | 中文 |
|---|---|---|---|
| light / dark | **lightness** | light blue, dark red | 浅蓝、深红 |
| pale / deep | **lightness + chroma** | pale pink, deep blue | 淡粉、深蓝 |
| bright / dull | **chroma**（多数情况） | bright red, dull green | 鲜红、暗绿 |
| vivid / muted | **chroma / saturation** | vivid orange, muted teal | 鲜艳橙、灰调青 |
| luminous / dim | **luminance / brightness** | luminous screen, dim lamp | 明亮的屏幕、昏暗的灯 |
| high-key / low-key | **tone 分布** | high-key portrait | 高调/低调人像 |
| pastel | **lightness 高 + chroma 低** | pastel yellow | 粉彩黄 |
| neon | **chroma 极高 + luminance 高** | neon green | 荧光绿 |

关键陷阱：**“bright red” 通常不是“明度高的红”，而是“彩度高的红”。** 纯红 $L^* \approx 53$，并不亮；它 “bright” 是因为 chroma 接近最大。

| 说法 | 变化的是 | 大致 $L^*$ | 大致 $C^*$ |
|---|---|---|---|
| light red（浅红） | lightness ↑ | 70 | 40 |
| dark red（深红） | lightness ↓ | 30 | 45 |
| bright red（鲜红） | chroma ↑ | 53 | 80 |
| pale red（淡红） | lightness ↑、chroma ↓ | 80 | 20 |
| deep red（深浓红） | lightness ↓、chroma ↑ | 35 | 60 |
| dull red（暗红） | chroma ↓ | 50 | 25 |

所以：**要改“明暗”就说 lightness，要改“鲜艳”就说 chroma。**

**（3）对常见 AI 答案的核对**

| 流行说法 | 判定 | 说明 |
|---|---|---|
| 分三个层面：物理刺激 / 主观感知 / 派生关系 | ✅ 对 | 这是最有用的框架，本文 1.1 采用同样的分层 |
| luminance 是物理量，brightness / lightness 是心理量，仪器读不出 | ✅ 对 | 心理量只能通过心理物理实验间接测量 |
| illuminance 是入射量，luminance 是出射量 | ⚠️ 大体对 | 方向性是好记的区分；但 luminance 也可以描述到达观察者的光 |
| illumination 是过程，illuminance 是结果 | ⚠️ 不完整 | 在图像形成里 illumination 还是空间变化的场 $i(x)$ |
| brightness 通常用于自发光物体 | ❌ 过度简化 | CIE 定义包含 emit / transmit / reflect |
| lightness 本质是对反射率的感知 | ⚠️ 不精确 | 它是“相对同样照明下白”的判断，与 $\rho$ 高度相关但不等同 |
| luminance 是 brightness 的物理对应物 | ⚠️ 过度简化 | 是主要相关量，但 brightness 还受适应、背景、面积、饱和度影响 |
| illuminance 是“光源的发光强度” | ❌ 错 | 发光强度是 $I_v$（cd），照度是 $E_v$（lx） |
| luminance 是“反射出来的光” | ⚠️ 不完整 | 自发光、反射、透射都贡献 $L_v$ |
| radiance 就是亮度感受 | ❌ 错 | radiance 是物理量，与观察者无关 |
| radiance 越远越暗 | ❌ 错 | radiance 沿光线不变；变的是立体角与成像面积 |
| 白纸在室内 brightness 低、lightness 高；到阳光下 brightness 升、lightness 不变 | ✅ 对 | 这是 lightness constancy 的标准例子 |
| 对比度是关系量，不能和 lightness / brightness 并列 | ✅ 对 | 对比度描述两个区域的差异 |
| 中文“亮度”在不同语境可能指 luminance / brightness / lightness | ✅ 对 | 这正是翻译混乱的根源 |
| 辉度 = luminance | ⚠️ 地区用法 | 大陆标准术语是“光亮度”；“辉度”多见于日文与台湾地区文献 |
| brightness 偏绝对、偏光源；lightness 偏相对、偏表面 | ⚠️ 启发式 | 作为记忆钩子好用，但不能当定义 |

一句话评价：**分层框架和“入射/出射”“绝对/相对”两组对照是对的；把 brightness 限定为自发光、把 illuminance 说成光源发光强度、把 radiance 当成亮度感受、把 radiance 说成越远越暗，是四处明确的错误；把 lightness 等同于反射率感知、把 luminance 说成反射量，则是需要加限定的过度简化。**

**（4）英文例句与常见搭配**

| 术语 | 例句 | 中文 |
|---|---|---|
| radiance | The **radiance** of the sky is nearly uniform on an overcast day. | 阴天时天空的辐射亮度几乎是均匀的。 |
| luminance | The display reaches a peak **luminance** of 1000 cd/m². | 这块屏幕峰值光亮度 1000 cd/m²。 |
| illuminance | The desk **illuminance** should be at least 500 lx for reading. | 阅读时桌面照度应不低于 500 lx。 |
| illumination | Changing the **illumination** changed the shadows but not the paper's lightness. | 改变照明只改变了阴影，没改变纸的明度。 |
| illuminant | D65 is the standard **illuminant** for sRGB. | D65 是 sRGB 的标准照明体。 |
| brightness | The lamp's **brightness** was uncomfortable at night. | 夜里这盏灯的亮度让人不适。 |
| lightness | The two patches have the same luminance but different **lightness**. | 两块色块光亮度相同，但明度不同。 |
| luma | Convert RGB to **luma** before subsampling chroma. | 先把 RGB 转成亮度信号，再对色度下采样。 |
| value | In HSV, **value** is the maximum of R, G and B. | HSV 里 V 是 R、G、B 的最大值。 |
| contrast | WCAG requires a **contrast** ratio of at least 4.5:1 for body text. | WCAG 要求正文对比度至少 4.5:1。 |
| radiosity | The **radiosity** solver computes interreflection between diffuse patches. | radiosity 求解器计算漫反射面片之间的互反射。 |
| BRDF | The **BRDF** must have units of inverse steradians. | BRDF 的单位必须是球面度的倒数。 |

| 搭配 | 含义 | 注意 |
|---|---|---|
| spectral radiance | 光谱辐射亮度 | 单位 W/(sr·m²·nm) |
| peak luminance | 峰值光亮度 | 显示器规格，单位 nit |
| ambient illuminance | 环境照度 | 单位 lx |
| illumination condition | 照明条件 | 实验/拍摄设置 |
| standard illuminant | 标准照明体 | A、D65、F 系列 |
| perceived brightness | 感知亮度 | 明确是主观量 |
| relative brightness | 相对亮度 | 需要说明参照 |
| lightness constancy | 明度恒常性 | 经典视觉现象 |
| brightness constancy | 亮度恒常性 | 与 lightness constancy 常混用，严格说参照不同 |
| luma component | 亮度信号分量 | Y'，不是 luminance |
| tone mapping | 色调映射 | 把 HDR luminance 压到显示范围 |
| exposure compensation | 曝光补偿 | 改的是 $f$，不是 lightness |
| white balance | 白平衡 | 改的是 illuminant 估计 |
| local shading model | 局部着色模型 | 只看光源，不看邻居，见 1.6.2 |
| global shading model | 全局着色模型 | 解积分方程，见 1.6.3 |

> 写作建议：**在英文里，只要能用 cd/m² 或 lx 描述，就用 luminance / illuminance；只要在说“看起来多亮”，就用 brightness；只要在说“相对于白有多亮”，就用 lightness。** 三者不要互相替代。

### 1.9 颜色空间与这三门学科：基础空间与扩展空间

前面八节讲的是“光”。这一节回到“坐标”：**颜色空间和这三门学科是什么关系？哪些是基础空间，哪些是扩展空间？**

#### 1.9.1 三门学科各自产出什么坐标

| 学科 | 产出 | 维数 | 能不能直接当颜色空间 |
|---|---|---|---|
| 辐射度学 | $L_e$（一个绝对量） | 1 | 不能——只有“多亮”，没有“什么颜色” |
| 光度学 | $L_v = Y$（一个绝对量） | 1 | 不能——同上，但它是所有“亮度轴”的源头 |
| 色度学 | $X,Y,Z$（三个相对量） | 3 | **能**——这就是 XYZ |

所以：**XYZ 是唯一一个“直接由学科定义”的颜色空间**。其他所有颜色空间，要么是它的变换，要么是设备原色的组合。

#### 1.9.2 基础颜色空间

**判据**：坐标直接对应物理量或设备原色，中间没有“为了某个目的”而加的变换。

| 空间 | 基础是什么 | 为什么算基础 |
|---|---|---|
| **XYZ** | 色度学的三刺激值 | 设备无关、绝对、由 CIE 标准观察者定义 |
| **RGB** | 显示设备的三个原色 | 加色法的物理起点，所有显示设备的原生坐标 |
| **Gray** | 单一亮度通道 | 1 维退化情形，是 RGB 的等权特例 |

三个基础空间对应三种“起点”：

- **XYZ**：从“人眼看到什么”出发（色度学）
- **RGB**：从“设备发出什么”出发（加色法）
- **Gray**：从“只要亮度”出发（降维）

#### 1.9.3 扩展颜色空间

**判据**：由基础空间经过某种变换得到。按变换类型分六族：

| 族 | 变换类型 | 成员 | 基础 | 目的 |
|---|---|---|---|---|
| **标准化** | 白点 + 基色 + 传递函数 | sRGB、Rec.709、DCI-P3、ACEScg | RGB | 让“同一个 RGB 值”在不同设备上一致 |
| **感知均匀化** | 非线性点变换 | Lab、Luv、LCh | XYZ | 让“数值差 = 感觉差” |
| **信号/传输** | 线性矩阵 + 子采样 | YUV、YCbCr、YIQ、YPbPr | R'G'B' | 亮度色度分离，便于压缩 |
| **直觉重参数化** | 非线性重参数化 | HSV、HSL、HSI | RGB | 让“调色”符合人的直觉 |
| **减色/印刷** | 逐通道取补 + 黑版 | CMY、CMYK | RGB | 描述油墨的吸收 |
| **经验标定** | 实验数据 | Munsell | —（不来自 XYZ） | 用真实色样建立感知标尺 |

还有一族**容器**，它们不产生新坐标，只改变“怎么解释已有坐标”：

| 容器 | 作用 | 底层坐标 |
|---|---|---|
| Indexed | 查表 | 任意（通常是 RGB） |
| ICCBased | 用 ICC profile 解释 | 任意 |
| CalRGB / CalGray | 带标定参数的 RGB / Gray | RGB / Gray |
| Separation / DeviceN | 专色 / 多通道 | 任意 |

> **两种切法**：1.9.2 / 1.9.3 按“基础 vs 扩展”切（看坐标从哪来），第 4 章按“五层”切（看坐标给谁用）。同一批空间，两种视角——XYZ 在基础切法里是基础，在五层切法里是标准层；sRGB 在基础切法里是扩展，在五层切法里归设备层。读后面各章按五层走，回到 1.9 按基础/扩展理解来源。

#### 1.9.4 基础与扩展的关系

| 颜色空间 | 基础 | 变换 | 可逆 | 感知均匀 | 设备相关 |
|---|---|---|---|---|---|
| XYZ | — | — | — | 否 | 否 |
| RGB | — | — | — | 否 | 是 |
| Gray | — | — | — | 否 | 是 |
| sRGB | RGB | 白点 + 基色 + 传递函数 | 是 | 否 | 否（标准化） |
| CMY | RGB | 逐通道取补 | 是 | 否 | 是 |
| CMYK | CMY | 加 K（欠定） | **否**（K 不唯一） | 否 | 是 |
| Lab | XYZ | 非线性点变换 | 是 | **是** | 否 |
| Luv | XYZ | 非线性点变换 | 是 | **是** | 否 |
| LCh | Lab / Luv | 直角 → 极坐标 | 是 | **是** | 否 |
| YCbCr | R'G'B' | 线性矩阵 + 子采样 | 是（无子采样时） | 否 | 是（标准） |
| HSV / HSL | RGB | 非线性重参数化 | 是 | 否 | 是 |
| HSI | RGB | 非线性重参数化 | 是 | 否 | 是 |
| Munsell | —（经验） | 实验标定 | 否 | **是** | 否 |
| Indexed | 任意 | 查表 | 是 | 继承 | 继承 |
| ICCBased | 任意 | profile | 是 | 继承 | 否 |

三条规律：

1. **所有扩展空间都能追到 XYZ 或 RGB**。追不到 XYZ 的（Munsell）是经验系统，追不到 RGB 的（CMYK）是设备系统。
2. **越“感知”的变换越不可逆**。Lab 可逆（有闭式逆变换），CMYK 不可逆（K 不唯一），Munsell 不可逆（只有离散色样）。
3. **容器不改变坐标，只改变解释方式**。Indexed 的 5 号索引是什么颜色，取决于调色板；ICCBased 的三个数是什么颜色，取决于 profile。

#### 1.9.5 一张总图

```mermaid
graph TD
    S["光谱 S(λ)"] -->|"三刺激积分"| XYZ["XYZ<br/>基础 · 色度学"]
    XYZ -->|"立方根"| LAB["Lab / Luv / LCh<br/>扩展 · 感知均匀"]
    XYZ -->|"矩阵 + 传递函数"| RGB["RGB<br/>基础 · 设备"]
    RGB -->|"标准化"| SRGB["sRGB / Rec.709 / DCI-P3<br/>扩展 · 标准化"]
    RGB -->|"线性矩阵"| YCC["YUV / YCbCr<br/>扩展 · 信号"]
    RGB -->|"重参数化"| HSV["HSV / HSL / HSI<br/>扩展 · 直觉"]
    RGB -->|"取补 + 黑版"| CMYK["CMY / CMYK<br/>扩展 · 印刷"]
    RGB -->|"降维"| GRAY["Gray<br/>基础 · 1 维"]
    MUN["Munsell<br/>扩展 · 经验"] -.->|"无解析关系"| XYZ
    XYZ -->|"查表 / profile"| CONT["Indexed / ICCBased<br/>容器"]
    RGB -->|"查表 / profile"| CONT
```

**一句话**：**XYZ 和 RGB 是两根柱子，其余都是挂在柱子上的梯子。** XYZ 那根通向“人眼”，RGB 那根通向“设备”；Lab 挂在 XYZ 上，sRGB / YCbCr / HSV / CMYK 挂在 RGB 上，Gray 是 RGB 的降维，Munsell 是独立的一把尺子，Indexed / ICC 是给梯子贴标签的容器。

### 1.10 一页速查

把全节压成一张表。**先看“层”，再看“单位”，最后看“一句话”。**

| 你看到的词 | 层 | 单位 | 一句话 | 常见误用 |
|---|---|---|---|---|
| radiance $L_e$ | 物理 | W/(sr·m²) | 沿方向每投影面积每立体角的辐射功率 | 当成亮度感受 |
| luminance $L_v$ | 物理 | cd/m² | radiance 的人眼加权版 | 当成像素值 |
| illuminance $E_v$ | 物理 | lx | 落到单位面积的光通量 | 当成光源发光强度 |
| luminous intensity $I_v$ | 物理 | cd | 光源朝某方向每立体角的光通量 | 当成照度 |
| luminous flux $\Phi_v$ | 物理 | lm | 光源总输出 | 当成亮度 |
| luminous exitance $M_v$ | 物理 | lm/m² | 表面向半球的总出射 | 当成亮度 |
| reflectance $\rho$ | 物理 | 无量纲 | 反射比例 | 当成 luminance |
| illumination $i(x)$ | 物理/场 | 与照度同量纲 | 空间变化的入射光 | 只当“过程” |
| illuminant | 物理/光源 | — | 光谱功率分布 | 当成照度 |
| image intensity $f$ | 信号 | 设备相关 | $f = i \cdot r$ | 当成 luminance |
| camera response $c$ | 信号 | DN | $c = g(f)$ | 当成物理量 |
| luma $Y'$ | 信号 | 16–235（视频）/0–255（全范围） | 伽马域加权 | 当成 luminance |
| relative luminance $Y$ | 信号 | 0–1 | 线性加权 | 当成 luma |
| value $V$ | 信号 | 0–1 | HSV 的 max | 当成明度 |
| lightness (HSL) $L$ | 信号 | 0–1 | $(\max+\min)/2$ | 当成 CIE lightness |
| intensity (HSI) $I$ | 信号 | 0–1 | RGB 平均 | 当成亮度 |
| lightness $L^*$ / $J$ | 感知 | 0–100 | 相对白的明度 | 当成 brightness |
| brightness $Q$ | 感知 | 无 | 绝对感知亮度 | 当成 luminance |
| contrast | 关系 | 无量纲 | 两区域差异 | 当成亮度 |
| **radiosity $B$** | **图形学** | **W/m²** | **单位面积总出射（自发光 + 反射）** | **当成 CIE 的 exitance** |
| **exitance $E$** | **图形学** | **W/m²** | **只算自发光那一块** | **当成 CIE 的 exitance（含反射）** |
| **BRDF $f_r$** | **图形学** | **1/sr** | **反射分布函数** | **当成无量纲** |
| **albedo $\rho$** | **图形学/视觉** | **无量纲** | **反照率 = BRDF 的半球积分** | **当成亮度** |
| **shading $S$** | **图形学/视觉** | **无量纲** | **照明 × 法线点积** | **当成反射率** |
| **form factor $F_{ij}$** | **图形学** | **无量纲** | **面片间能量传递比例，$\sum_j F_{ij}=1$** | **当成亮度** |
| **$k_d,\ k_s,\ n_s$** | **图形学** | **无量纲** | **着色模型系数（不是物理量）** | **当成材质参数** |

**三条铁律**：

1. **有单位就是物理量，没单位先问是不是编码值，再问是不是感受。**
2. **radiance / luminance 与观察者无关；brightness / lightness 与观察者有关。**
3. **lightness 的参照是“同样照明下的白”，brightness 没有参照。**

**单位换算速查**：

| 从 | 到 | 系数 | 前提 |
|---|---|---|---|
| W | lm | 683 | 555 nm 单色 |
| W | lm | $\eta_v$（约 100–300） | 白光，需知光谱 |
| W/m² | lx | 同上 | 同上 |
| W/(sr·m²) | cd/m² | 同上 | 同上 |
| lx | cd/m² | ÷π | 朗伯面（$L = \rho E/\pi$） |
| cd/m² | brightness | 无公式 | — |
| W/m²（$E$） | W/(sr·m²)（$L$） | ÷π | 朗伯面 |
| W/(sr·m²)（$L$） | W/m²（$M$） | ×π | 朗伯面 |

> 两套单位只差一次 $K_m\int V\,d\lambda$ 加权，几何部分（sr、m²）完全相同。详见 1.3.6。

**图形学 / 视觉 术语对照**（同一个量，三个名字）：

| 概念 | CIE 辐射度学 | 传热学 | 图形学 / 视觉 |
|---|---|---|---|
| 单位面积**总出射** | radiant exitance $M_e$ | radiosity $J$ | radiosity $B$ |
| 单位面积**自身发射** | 无独立术语 | $\varepsilon\sigma T^4$ | exitance $E$ |
| 单位面积**入射** | irradiance $E_e$ | irradiation $G$ | irradiance $E$ |
| 反射分布 | BRDF $f_r$（1/sr） | — | BRDF $f_r$（1/sr） |
| 反射比例 | reflectance $\rho$ | — | albedo $\rho$ |
| 明暗分量 | — | — | shading $S$ |

> **图形学的 radiosity 就是 CIE 的 exitance；图形学的 exitance 只是 CIE exitance 里自发光的那一块。** 详见 1.6.1。

**着色模型速查**（局部 vs 全局）：

| 模型 | 类型 | 核心公式 | 单位 |
|---|---|---|---|
| Lambert | 局部 | $f_r = \rho/\pi$ | 1/sr |
| Phong | 局部 | $k_aL_a + k_d(\mathbf{n}\cdot\mathbf{l})L_i + k_s(\mathbf{r}\cdot\mathbf{v})^{n_s}L_i$ | 无量纲 |
| Blinn-Phong | 局部 | 同上，$(\mathbf{r}\cdot\mathbf{v})^{n_s}\to(\mathbf{n}\cdot\mathbf{h})^{n_s}$ | 无量纲 |
| Cook-Torrance | 局部 | $f_r = DGF/\big(4(\mathbf{n}\cdot\mathbf{l})(\mathbf{n}\cdot\mathbf{v})\big)$ | 1/sr |
| Oren-Nayar | 局部 | $f_r = \frac{\rho}{\pi}(A + B\cos(\phi_i-\phi_o)\sin\alpha\tan\beta)$ | 1/sr |
| 渲染方程 | 全局 | $L_o = L_e + \int f_rL_i\cos\theta_i\,d\omega_i$ | W/(sr·m²) |
| radiosity 方程 | 全局 | $B_i = B_{e,i} + \rho_i\sum_jF_{ij}B_j$ | W/m² |

> 判据：**公式右边有没有出现“别的表面”**。没有就是局部（一次求值），有就是全局（解积分方程）。详见 1.6.2、1.6.3。

**三套字母速记**：F&P 写 $C = k_c I \rho$（$I$ 是照明）；同态滤波写 $f = i \cdot r$；Retinex 写 $I = R \cdot L$（$I$ 是图像）。**同一个 $I$，在 F&P 里是照明，在 Retinex 里是图像。** 详见 1.8.5。

### 1.11 本章小结：从“光”到“颜色空间”，以及后面各章要讲什么

#### 1.11.1 四句话总结本章

1. **光有三层描述**：辐射度学（W，纯物理）→ 光度学（lm，加人眼权重）→ 色度学（XYZ，加颜色维度）。三层之间只差加权函数，几何部分（sr、m²）完全相同。
2. **“亮度”有七八个意思**：物理量（$L_e$、$L_v$、$E_v$）、信号值（$Y'$、$V$、$L$、$I$、$f$、$c$）、感知量（brightness、lightness）。判断顺序是“有单位吗 → 是编码值吗 → 是感受吗”。
3. **图形学和视觉用的是同一套物理量，但换了名字**：图形学的 radiosity 就是 CIE 的 exitance，图形学的 exitance 只是自发光那一块。着色模型分局部（一次求值）和全局（解积分方程）两类，判据是“公式右边有没有出现别的表面”。
4. **颜色空间只有两根柱子**：XYZ（通向人眼）和 RGB（通向设备）。其余都是挂在柱子上的变换：Lab 挂在 XYZ 上，sRGB / YCbCr / HSV / CMYK 挂在 RGB 上。

#### 1.11.2 本章各节解决什么问题

| 节 | 解决的问题 | 一句话答案 |
|---|---|---|
| 1.1 | 拿到一个“亮度”怎么定位 | 三个问题：能测吗 → 是编码值吗 → 是感受吗 |
| 1.2 | 纯物理的光怎么描述 | 六个量，单位全是 W 系，几何因子只有 sr 和 m² |
| 1.3 | 人眼觉得有多少光 | 六个量，单位全是 lm 系，只差一次 $K_m\int V\,d\lambda$ |
| 1.4 | 颜色怎么变成三个数 | 三刺激值 $X,Y,Z$，其中 $Y$ 就是光度学量 |
| 1.5 | 三门学科怎么接起来 | 同一个 $S(\lambda)$，三种加权函数 |
| 1.6 | 图形学和视觉怎么用这些量 | 三套术语对照 + 局部/全局着色公式 + 单位流水线 + 视觉逆问题 |
| 1.7 | 手边那份提纲覆盖了什么 | 主干齐全，停在色度学门口 |
| 1.8 | 物理层、信号层、感知层怎么区分 | 三组易错对比 + 信号值 + 感知量 + 判断流程 + 全术语总表 |
| 1.9 | 颜色空间怎么分类 | 基础（XYZ / RGB / Gray）vs 扩展（六族）+ 容器 |
| 1.10 | 一页速查 | 层 → 单位 → 一句话 |
| 1.11 | 本章小结 | 本节 |

#### 1.11.3 承接：后面各章讲什么

本章讲“光”，后面各章讲“坐标”。每一章都能在本章找到它的物理出处：

| 章 | 主题 | 与本章的关系 |
|---|---|---|
| 第 2 章 | 颜色空间是什么 | 本章讲“光怎么变成数”，第 2 章讲“数怎么组织成坐标” |
| 第 3 章 | 物理基础：为什么颜色可以数字化 | 1.4 色度学的完整展开（三刺激假设、CMF、采样） |
| 第 4 章 | 颜色空间总览 | 1.9 分类表的完整展开，并给出五层组织 |
| 第 5 章 | 标准层：XYZ | 1.4 色度学的坐标化，1.9.2 的基础空间；负值与虚拟基色见 5.3–5.5 |
| 第 6 章 | 设备层：RGB 与 sRGB | 1.9.2 的基础空间之一 + 1.9.3 的“标准化”族；渲染侧的来源见 1.6.2 |
| 第 7 章 | 设备层：CMY / CMYK | 1.9.3 的“减色/印刷”族 |
| 第 8 章 | 设备层：Gray | 1.9.2 的 1 维基础空间 |
| 第 9 章 | 视觉层：HSI / HSV / HSL | 1.9.3 的“直觉重参数化”族，$V/L/I$ 见 1.8.2 |
| 第 10 章 | 视觉层：Lab | 1.9.3 的“感知均匀化”族，$L^*$ 见 1.5.4 |
| 第 11 章 | 视觉层：Luv / LCh | 同上，极坐标版本 |
| 第 12 章 | 视觉层：Munsell | 1.9.3 的“经验标定”族 |
| 第 13 章 | 压缩层：YUV / YCbCr | 1.9.3 的“信号/传输”族，$Y'$ 见 1.8.2 |
| 第 14 章 | 工业层：ICCBased / Separation / DeviceN | 1.9.3 的“容器”族 |
| 第 15 章 | PDF 中的颜色空间 | 1.9.3 的“容器”族在 PDF 里的具体写法 |
| 第 16 章 | Indexed Color | 1.9.3 的“容器”族 |
| 第 17 章 | 颜色空间怎么选 | 1.9 的分类 + 各章细节的应用层总结 |
| 第 18 章 | 关键结论 | 全书的统一框架 |
| 第 19 章 | 一句话总结 | 全书的收束 |

**读法建议**：

- 想弄清“为什么”，从本章 1.2–1.5 读起，再进第 3、5 章
- 想弄清“渲染里怎么算”，读 1.6.2–1.6.4，再回来看第 6 章的 RGB 与传递函数
- 想弄清“视觉里怎么反推”，读 1.6.5，再进第 10、11 章的 Lab / Luv
- 想弄清“怎么用”，从 1.9 的分类表挑一个族，直接跳到对应章
- 想弄清“怎么选”，读完 1.9 后直接去第 17 章
- 被某个“亮度”卡住，回 1.1 的三个问题，或查 1.10 一页速查

> 本章是地基，不是全部。**地基讲的是“光怎么变成数”，后面各章讲的是“数怎么变成坐标”。** 两者合起来，才是完整的颜色空间理论。

---

## 2. 颜色空间是什么？

颜色空间本质上是“把颜色映射为一组数值”的规则。它不是颜色本身，而是一种编码方式。

从数学角度看，颜色通常可以看作一个多维坐标：

- 1 维：灰度
- 3 维：RGB、XYZ、Lab、YCbCr 等
- 4 维：CMYK 等
- 更高维：专色、DeviceN 等（ICC-based 本身不是维度，而是“借用某个 ICC profile 来解释几维坐标”的机制，见第 14 章）

从物理角度看，颜色来自光谱能量分布；从视觉角度看，颜色最终由人眼的三类锥细胞响应决定。

需要特别注意的是：不同颜色空间里的“亮度”轴并不是同一个量（luminance、luma、lightness、value、intensity 各不相同），第 1 章会专门辨析。

**一个类比**：颜色空间像地图。经纬度不是“土地本身”，只是一套坐标；同一块地可以用经纬度、U 站图、街道门牌三种方式标出，各有各的用途。RGB 像“屏幕厂商的坐标”，XYZ 像“世界标准坐标”，Lab 像“按人眼距离画的地图”——**它们描述的是同一件事，转换会丢精度，但不会改变“颜色”这个概念。**

---

## 3. 物理基础：为什么颜色可以被数字化？

### 3.1 光谱与颜色

任何可见光都可以用光谱功率分布表示：

$$
S(\lambda), \quad \lambda \in [380, 780] \text{ nm}
$$

其中：

- $\lambda$ 是波长
- $S(\lambda)$ 表示该波长上的光强分布

不同的光谱分布会被人眼感知成不同颜色。

**一个反直觉的事实**：不同的 $S(\lambda)$ 可以看起来是同一种颜色。这就是“同色异谱”（metamerism）——白色 LED、黄色钠灯、你手机屏幕的白，光谱完全不同，但人眼可能判断“都是白的”。正因为人眼只有三种锥细胞，三维的 XYZ 就足以描述“看得到什么颜色”，**这让颜色可以被压缩成三个数**，也是整个色彩科学的起点。

### 3.2 人眼的三刺激假设

人眼对光的响应并不是“按波长一一对应”，而是由三类锥体细胞负责：

- L 型（长波，偏红）
- M 型（中波，偏绿）
- S 型（短波，偏蓝）

因此，颜色在视觉上可以近似表示为一个三维刺激向量。

补充两点，避免常见误解：

- L/M/S 的敏感峰值大约在 570 / 540 / 440 nm，但 **L 型并不对应红色**——红色是“L 响应强、M 响应弱”比较出来的结果，不是某一个锥细胞单独负责的。
- 锥细胞只在较亮环境下工作；暗处由**视杆细胞**主导，它只有一种响应曲线、几乎不分辨颜色。这就是“夜里看东西没有颜色”的原因，也是第 1 章浦肯野效应的生理基础。

### 3.3 CIE 三刺激值

CIE 定义了三刺激值：

$$
X = \int S(\lambda)\bar{x}(\lambda)\,d\lambda
$$

$$
Y = \int S(\lambda)\bar{y}(\lambda)\,d\lambda
$$

$$
Z = \int S(\lambda)\bar{z}(\lambda)\,d\lambda
$$

其中：

- $\bar{x}(\lambda), \bar{y}(\lambda), \bar{z}(\lambda)$ 是颜色匹配函数
- $(X,Y,Z)$ 是颜色的三刺激值
- 这为后续所有颜色空间提供了统一基础

**为什么 $\bar{y}(\lambda)$ 的权重特别重要**：CIE 在设计颜色匹配函数时，特意让 $\bar{y}(\lambda)$ **等于明视觉视见函数 $V(\lambda)$**（见 1.3.1）。于是 XYZ 中的 $Y$ 直接就是“光度量意义下的亮度”，这就是为什么几乎所有颜色空间在“亮度”这一轴上都要回到 XYZ 的 $Y$：Lab 的 $L^*$ 是 $f(Y/Y_n)$，YCbCr 的 $Y'$ 是伽马编码后的 $R',G',B'$ 按 luma 系数加权。

### 3.3.1 三刺激值怎么真正用起来（新人最容易卡的一步）

公式看起来是积分，实际计算时要做三步：

1. **采样**：在 380–780 nm 上每隔 1–5 nm 取一个点，得到 $S(\lambda_i)$ 和 $\bar{x}(\lambda_i),\bar{y}(\lambda_i),\bar{z}(\lambda_i)$。
2. **乘加**：把每个波长的 $S$ 乘上对应的 $\bar{x}$，再把所有波长加起来，得到 $X$；$Y$、$Z$ 同理。
3. **归一化**：一般把 $Y$ 归一化到 100（若 $S(\lambda)$ 取相对于某光源白光的值）。所以 $Y$ 通常写作“相对亮度”，满分 100。

积分变成求和，就是：

$$
X \approx \sum_{i} S(\lambda_i)\,\bar{x}(\lambda_i)\,\Delta\lambda,\quad
Y \approx \sum_{i} S(\lambda_i)\,\bar{y}(\lambda_i)\,\Delta\lambda,\quad
Z \approx \sum_{i} S(\lambda_i)\,\bar{z}(\lambda_i)\,\Delta\lambda
$$

- $X,Y,Z$：三刺激值
- $S(\lambda_i)$：第 $i$ 个采样点上的光谱功率（单位通常取相对于标准光的比例，因此是“相对值”）
- $\bar{x},\bar{y},\bar{z}$：第 $i$ 个采样点上的 CIE 颜色匹配函数值
- $\Delta\lambda$：采样间隔（nm），间隔越小越准；1–5 nm 是常见工程精度
- 下标 $i$：第几个采样点

只有 $Y$ 有明确的“亮度”含义，$X$ 和 $Z$ 只承担“把颜色补齐成三维”的职责——这是 XYZ 不好看、但又不可缺少的根本原因。

### 3.4 物理意义

- $X,Y,Z$ 不等于“波长”，而是“视觉刺激量”
- 它们是标准化表述颜色的一种数学方式
- 这也是为什么 XYZ 是许多颜色空间的基础

---

## 4. 颜色空间总览

后面第 5–14 章按**五层**组织，从“最标准”到“最工业”：

| 层 | 章 | 成员 | 共同点 |
|---|---|---|---|
| **标准层** | 5 | XYZ | 设备无关、由 CIE 定义，是所有换算的中枢 |
| **设备层** | 6–8 | RGB / sRGB、CMY / CMYK、Gray | 坐标值本身没有绝对颜色含义，必须连同设备或标准一起说 |
| **视觉层** | 9–12 | HSI / HSV / HSL、Lab、Luv / LCh、Munsell | 按“人怎么感觉”重新组织坐标 |
| **压缩层** | 13 | YUV / YCbCr | 亮度色度分离，为子采样和熵编码服务 |
| **工业层** | 14 | ICCBased、Separation、DeviceN | 不产生新坐标，只改变“怎么解释已有坐标” |

第 15–16 章讲两类“容器”（PDF 设备模型、Indexed 查表），第 17–19 章是选型与总结。

| 章 | 颜色空间 | 层 | 核心特征 | 典型用途 |
|---|---|---|---|---|
| 5 | XYZ | 标准 | 设备无关三刺激值 | 色彩管理 |
| 6 | RGB / sRGB | 设备 | 三基色加法；sRGB 补上白点与 gamma 规则 | 屏幕、图像处理、Web |
| 7 | CMY / CMYK | 设备 | 减色法，加黑色 K | 印刷前逻辑、打印、出版 |
| 8 | Gray | 设备 | 单通道亮度 | OCR、二值化 |
| 9 | HSI / HSV / HSL | 视觉 | 色相、饱和度、亮度 | 交互、阈值 |
| 10 | Lab | 视觉 | 感知均匀 | 色差分析 |
| 11 | Luv / LCh | 视觉 | 亮度色度分离；极坐标 | 光源评价、调色 |
| 12 | Munsell | 视觉 | 色相-明度-彩度，经验标定 | 色板、设计 |
| 13 | YUV / YCbCr | 压缩 | 分离亮度和色度 | JPEG、视频 |
| 14 | ICCBased / Separation / DeviceN | 工业 | 借用 profile 或专色定义 | 跨设备一致性、生产印刷 |
| 15 | DeviceRGB / DeviceCMYK / CalRGB / Lab | 容器 | PDF 设备模型 | PDF 视图/打印 |
| 16 | Indexed | 容器 | 颜色表映射 | GIF、低色图 |

> **三种“类型”的区别**：像 RGB、Lab 这样的是**真正的坐标空间**；像 ICCBased、Indexed 这样的更像**“解释规则”**（索引色是查表，ICCBased 是“照这份 profile 去理解”）。把它们放在一张表里只是为了总览，概念上要分开。

> **五层与“基础/扩展”的关系**：1.9 按“坐标从哪来”分成基础空间（XYZ、RGB、Gray）和扩展空间（其余）；本章按“坐标给谁用”分成五层。同一批空间，两种视角——XYZ 在基础切法里是基础，在五层切法里是标准层；sRGB 在基础切法里是扩展，在五层切法里归设备层。读后面各章按五层走，回到 1.9 按基础/扩展理解来源。

---

### 4.1 标准来源与定义依据

颜色空间有两类来源：

- 由国际色彩学与标准组织正式定义的标准空间，如 CIE、ISO、IEC、ITU、ICC、W3C、PDF 标准
- 由应用领域约定或经验模型形成的表示方法，如 HSI、HSV、HSL、Munsell、Indexed color

> 读标准号时的小提醒：**同一个空间常被多家机构“转述”**——CIE 写定义、ISO 把它收编、ITU 为电视做编码参数、ICC 负责设备间转换、PDF 规定文件里怎么写。所以同一个 sRGB 会出现在 IEC、ISO、ICC 多处，但**定义内容是一样的**；看到不同标准号不必以为它们是不同空间。

### 4.1.1 CIE / ISO 体系

- XYZ、Lab、Luv、LCh 的基石来自 CIE（Commission Internationale de l’Éclairage，国际照明委员会）
- CIE 1931 2° 标准观察者和 CIE 1964 10° 标准观察者是现代色度学的基础（“2°/10°”指视野角：2° 对应中央凹，10° 更接近大面积观察）
- CIE 15 是 CIE 关于色度学的核心标准（《Colorimetry》）；光度学的术语和定义收在 CIE S 017《国际光与照明词汇》中
- 这些定义通常通过 ISO 相关标准传播与引用

### 4.1.2 IEC / ITU / 视频与图像行业

- sRGB 的正式标准来源是 IEC 61966-2-1
- YUV、YCbCr 的定义和采样规范通常来自 ITU-R BT.601、BT.709、BT.2020 等标准（ITU-T H.273 把这些编码参数统一定义为“色彩原色 / 传递函数 / 矩阵系数 / 量化范围”四组标志）
- JPEG 的色彩表示与采样规则通常与 JFIF、JPEG 标准和 ITU/ISO 相关规范相联系；JPEG 2000 中可逆的 RCT（分量变换）与不可逆的 ICT（多分量变换）都定义在 ISO/IEC 15444-1 的附录 G 中；Part 2 定义的是更一般的 MCT（任意分量变换矩阵）

### 4.1.3 ICC 与打印领域

- ICC profile 由 International Color Consortium（ICC）定义，规范版本为 ICC Profile Specification（v4 为 ISO 15076-1）
- CMYK 在印刷工业中本质上是设备相关模型，通常结合 ICC profile 和印刷规范使用；ISO 12647 系列规定的是印刷的**过程控制与条件**（如网点增大、油墨颜色），它不定义 CMYK 空间本身
- 颜色测量与计算惯例（CIELAB 参考白、色差公式等）另见 ISO/CIE 11664 系列（与 CIE 15 内容对应）

### 4.1.4 PDF 与文档标准

- PDF 中 DeviceRGB、DeviceCMYK、CalGray、CalRGB、Lab、ICCBased、Indexed、Separation、DeviceN 等形式定义于 ISO 32000 系列（PDF 里**没有** CalCMYK，CMYK 的校准要靠 ICCBased 或 DeviceCMYK + 输出意图）
- PDF 标准本身是文档描述标准，而不是纯色彩学标准，但它明确规定了颜色空间如何在文档中解释

### 4.1.5 经验与算法模型

- HSI、HSV、HSL 本身不是统一国际标准的唯一定义，而是图像处理和计算机图形学中的重要数学模型
- Munsell 系统来自 A.H. Munsell（约 1900 年代）的经验色彩系统，后被 ASTM D1535 等标准与专业色板体系吸收
- Indexed color 作为调色板映射法，来自图像文件格式设计约定，而非统一的颜色科学标准

---

## 5. 标准层：XYZ 三刺激值

### 5.1 定义

#### 5.1.1 连续形式：光谱函数与 XYZ 向量

在每个波长 $\lambda$ 处，CIE 标准观察者给出三个权重 $\bar{x}(\lambda),\bar{y}(\lambda),\bar{z}(\lambda)$。把它们排成一列，用光谱分布 $S(\lambda)$ 加权，再沿波长积分，就得到三刺激值向量：

$$
\boxed{\begin{bmatrix}X\\Y\\Z\end{bmatrix}
=\int_{\Lambda} S(\lambda)
\begin{bmatrix}\bar{x}(\lambda)\\\bar{y}(\lambda)\\\bar{z}(\lambda)\end{bmatrix}\,d\lambda}
$$

$\Lambda$ 是采用的波长区间，三行分别积分，沿用 3.3 节省略公共比例因子的约定。例如第二行是 $Y=\int_{\Lambda}S(\lambda)\bar{y}(\lambda)\,d\lambda$；对 CIE 1931 2° 标准观察者，$\bar{y}$ 就是明视觉视见函数 $V(\lambda)$。

**函数内积。** 记 $g$ 为任一条匹配函数。它对应的三刺激值分量就是内积 $\langle S,g\rangle$：

$$
\langle f,g\rangle=\int_{\Lambda} f(\lambda)\,g^*(\lambda)\,d\lambda .
$$

星号上标表示复共轭；光谱和匹配函数都是实函数，所以在 XYZ 公式里不必写共轭。匹配函数上的横线是 CIE 的命名，不是取共轭的运算。

**互相关与卷积。** 为了讨论平移，把区间外的函数值取为零。设 $\tau$ 为波长位移（nm），两种运算的差别在第二个函数的自变量：

$$
R_{fg}(\tau)=\int_{\mathbb R} f(\lambda)\,g^*(\lambda-\tau)\,d\lambda,\qquad
(f*g)(\tau)=\int_{\mathbb R} f(\lambda)\,g(\tau-\lambda)\,d\lambda .
$$

互相关把模板平移后做内积，因而 $R_{Sg}(0)=\langle S,g\rangle$：计算 XYZ 时，光谱与匹配函数按**同一波长**对齐。卷积则先翻转模板再平移。令 $\tilde g(\lambda)=g^*(-\lambda)$，才有 $R_{fg}=f*\tilde g$；一般不能把 XYZ 分量写成 $(S*g)(0)$。

**傅里叶变换与卷积定理。** 取 $F(\nu)=\int_{\mathbb R}f(\lambda)e^{-2\pi i\nu\lambda}\,d\lambda$，并记 $G$ 为 $g$ 的同样变换。这里 $i$ 是虚数单位，$\nu$ 的单位是周/nm，表示曲线沿波长轴起伏的快慢，不是光的振荡频率。按这个约定：

$$
\mathcal F\{f*g\}=FG,\qquad
\mathcal F\{R_{fg}\}=FG^*,\qquad
\langle f,g\rangle=\int_{\mathbb R}F(\nu)G^*(\nu)\,d\nu .
$$

第一式是卷积定理；第二式的共轭来自相关模板的翻转共轭。对第二式作逆变换并取 $\tau=0$，就得到第三式（Parseval 内积恒等式）。它说明同一个内积也可以在频域表示，并没有改变 XYZ 的定义。

#### 5.1.2 离散形式：光谱样本、矩阵与 DFT

**XYZ 矩阵与向量内积。** 在 $N$ 个等间隔波长 $\lambda_n=\lambda_0+n\Delta\lambda$ 上取样，$n=0,\ldots,N-1$。把样本 $s_n=S(\lambda_n)$ 排成列向量 $\mathbf s$；把三个匹配函数的样本排成矩阵 $C$ 的三行。采用等权矩形求和时，XYZ 的数值估计为：

$$
\boxed{\mathbf t_{\mathrm d}=\Delta\lambda\,C\mathbf s},\qquad
C=
\begin{bmatrix}
\bar{x}(\lambda_0)&\cdots&\bar{x}(\lambda_{N-1})\\
\bar{y}(\lambda_0)&\cdots&\bar{y}(\lambda_{N-1})\\
\bar{z}(\lambda_0)&\cdots&\bar{z}(\lambda_{N-1})
\end{bmatrix}.
$$

$C$ 是 $3\times N$ 矩阵；输出 $\mathbf t_{\mathrm d}=(X_{\mathrm d},Y_{\mathrm d},Z_{\mathrm d})^T$ 有三个分量。每一行与 $\mathbf s$ 做一次点积，$\Delta\lambda$ 是每个样本代表的波长宽度。例如用 $\mathbf c_y$ 表示第二行的样本，则 $Y_{\mathrm d}=\Delta\lambda\,\langle\mathbf s,\mathbf c_y\rangle$，其中 $\langle\mathbf f,\mathbf g\rangle=\sum_n f_n g_n^*$。若各点的求积权重不同，就把统一的 $\Delta\lambda$ 换成各项自己的权重。

**线性互相关与卷积。** 设 $f_n,g_n$ 为两个有限序列，越界样本取零。用整数 $m$ 表示位移：

$$
r_{fg}[m]=\sum_n f_n g_{n-m}^*,\qquad
(f*g)[m]=\sum_n f_n g_{m-n}.
$$

第一个和式在 $m=0$ 时是点积，因此 $Y_{\mathrm d}=\Delta\lambda\,r_{s c_y}[0]$；$X_{\mathrm d},Z_{\mathrm d}$ 只需换用相应的行。第二个和式是线性卷积。这里的 $[0]$ 指**零位移**，不一定是存储完整互相关结果的数组首项。

**DFT 与离散卷积定理。** 对长度为 $L$ 的序列，采用正变换不带系数、逆变换带 $1/L$ 的约定：

$$
F_k=\sum_{n=0}^{L-1}f_n e^{-2\pi i kn/L},\qquad
f_n=\frac1L\sum_{k=0}^{L-1}F_k e^{2\pi i kn/L}.
$$

$n$ 是样本下标，$k$ 是频点下标，$G_k$ 表示 $g_n$ 的 DFT。若把下标按 $L$ 取模，得到循环卷积 $f\circledast g$ 和循环互相关 $r^{\mathrm{circ}}_{fg}$；它们满足：

$$
\mathrm{DFT}(f\circledast g)_k=F_kG_k,\qquad
\mathrm{DFT}(r^{\mathrm{circ}}_{fg})_k=F_kG_k^*,\qquad
\sum_{n=0}^{L-1} f_n g_n^*=\frac1L\sum_{k=0}^{L-1}F_kG_k^* .
$$

前两式分别是离散卷积定理和相关定理，最后一式是离散 Parseval 恒等式。用 FFT 求长度分别为 $N,M$ 的两个序列的**完整线性**卷积或互相关时，应先将两者补零至同一长度 $L\ge N+M-1$，以免首尾重叠。若只要 XYZ，直接算三个点积即可，不必求所有位移，也不必做 FFT。

### 5.2 物理含义

- 它是“视觉刺激量”的标准化描述
- 一个光谱分布对应一个 $(X,Y,Z)$
- 这是标准色彩管理的基础
- **真实光的 XYZ 非负**：对非负光谱 $S(\lambda)$，CIE 的 $\bar{x},\bar{y},\bar{z}$ 也非负，所以积分得到的 $X,Y,Z$ 都非负。CIE 通过换坐标避免了真实光的负配色系数；这不意味着虚拟颜色、运算差值等任意数学上的 XYZ 都必须非负，也不意味着每组非负 XYZ 都对应真实光。

### 5.2.1 xyY：把“颜色”和“亮度”拆开

XYZ 三个数里，**三个数的比例决定色度（色相 + 饱和度），$Y$ 决定亮度**。所以常用 **xyY** 表示：

$$
x = \frac{X}{X+Y+Z},\quad y = \frac{Y}{X+Y+Z},\quad Y = Y
$$

逐项含义：

- $x, y$：色度坐标（chromaticity），只描述“颜色是哪一种”，不含亮度
- $Y$：保留三刺激值里的亮度
- $X+Y+Z$：归一化的分母，$x+y+z=1$，所以只用两个坐标就能在平面图上画出色度图（CIE 1931 色度图），第三个由归一化推出

**直观用法**：理想三原色 sRGB 的色度范围是三个原色点构成的三角形；实际显示器在指定亮度下还受黑位和各通道最大输出限制。多原色设备的色度范围则可能是多边形。某个真实颜色如果落在屏幕的色度范围外（如很纯的深绿），屏幕无法准确显示，只能近似。这也解释了为什么同一张照片在不同显示器上“某些颜色看起来不对”。

> 注意：xyY 的 $Y$ 是线性相对亮度，与亮度感知不成正比，所以色度图上“等距离”不代表“等色差”。

### 5.2.2 白点：为什么“白色”也需要定义

中性灰满足 $X:Y:Z = X_n:Y_n:Z_n$（色度与白点相同），但“白”的具体数值取决于**照明体 + 观察者**。常用白点：

| 白点 | 色温（近似） | 典型场景 |
|---|---|---|
| D65 | 6500 K | sRGB、显示器、日光 |
| D50 | 5000 K | 印刷、ICC v4 |
| A | 2856 K | 白炽灯/钨丝灯 |

白点为什么重要：Lab 的 $L^*$、$a^*$、$b^*$ 计算要先除以白点 $X_n,Y_n,Z_n$；同一颜色用不同白点算出的 Lab 数值会变。所以“Lab 值”必须附带“在哪个白点下计算”。

### 5.3 负值从哪来：颜色匹配实验

> 这一节回答三个问题：负值是怎么测出来的、为什么必然出现、它到底意味着什么。

#### 5.3.1 实验装置与负值的出现

**先说结论：这不是仪器把能量测成了负数。** 即使光源和测量都理想、误差为零，固定三束真实原色也不一定能只靠增加光强匹配任意目标光。负数是描述这个限制时出现的**配色坐标**；实际发出的光、到达人眼的辐射功率和光子能量都不需要为负。

**（1）装置测的是什么**

Wright 和 Guild 的配色实验是 CIE 1931 标准观察者的基础。可把实验理解为一个分成左右两半的视场：左边是目标光，右边是三束原色光的混合，观察者调节原色，判断两边能否在规定条件下匹配。CIE 1931 RGB 系统后来统一采用约 700 nm、546.1 nm、435.8 nm 三个参考原色；不应把它们误认为两组原始实验都直接采用了完全相同的原色。

设三束原色的光谱分别为 $S_R,S_G,S_B$，右侧的物理光谱是：

$$
S_{\text{右}}(\lambda)=a_R S_R(\lambda)+a_G S_G(\lambda)+a_B S_B(\lambda),
\qquad a_R,a_G,a_B\ge 0
$$

- $\lambda$：波长；$S_R,S_G,S_B$ 是相同测量几何下三束真实原色的光谱分布，各波长处均非负。
- $a_R,a_G,a_B$：相对于各原色参考光强的实际输出比例，均非负；关闭原色是 0，而不是负数。
- $S_{\text{右}}$：相互非相干光的叠加光谱，仍处处非负。左侧目标光的光谱同样非负。

这里加的是**光谱功率**，不是把红、绿、蓝各当作一种独立的锥细胞。三种锥细胞对波长的敏感范围彼此重叠：每束原色通常都会同时刺激不止一种锥细胞，不能分别只调一个锥细胞。

**（2）物理原因：光谱不同，三种锥细胞得到的响应比例也不同**

在近似线性的三刺激模型中，一束光引起的三类锥细胞响应可写为：

$$
\mathbf q(S)=
\begin{bmatrix}
\int S(\lambda)\ell(\lambda)\,d\lambda\\
\int S(\lambda)m(\lambda)\,d\lambda\\
\int S(\lambda)s(\lambda)\,d\lambda
\end{bmatrix}
$$

- $S(\lambda)$：进入观察者眼中的非负光谱辐射量。
- $\ell,m,s$：L、M、S 三类锥细胞的相对光谱敏感度；若 $S$ 按辐射功率表示，敏感度中也包含功率到光子吸收率的换算。
- $\mathbf q=(q_L,q_M,q_S)^T$：三类锥细胞的相对响应，不是 RGB 光强；三项各自对光谱做加权积分。

在规定的明视觉配色条件下，这个模型用三类响应描述颜色匹配。叠加光时，三类响应也分别相加，因此右侧只能产生：

$$
\mathbf q_{\text{右}}=a_R\mathbf q_R+a_G\mathbf q_G+a_B\mathbf q_B,
\qquad a_R,a_G,a_B\ge 0
$$

- $\mathbf q_R,\mathbf q_G,\mathbf q_B$：各束参考原色单独照射时产生的三通道响应。
- $a_R,a_G,a_B$：上式中同样的非负光强比例。
- $\mathbf q_{\text{右}}$：三束原色叠加后的响应；要匹配左边，三个响应必须同时满足配色条件。

关键不只是“总光能够不够”，而是 **L、M、S 的响应能否同时达到目标比例**。某束原色增加时，它会按照自身光谱同时增加多个通道的响应；不能增加其中一个响应而随意减少另一个。有些目标的响应组合落在这三束原色所有非负混合能产生的范围之外，因此增大功率、提高仪器精度都无法精确匹配。

两束光配色成功，也只说明在规定观察条件下的三刺激响应相同，**不要求光谱或总辐射功率相同**。不同光谱得到相同三刺激值称为同色异谱；不同观察者或观看条件下，匹配结果可能不同。

**（3）用 CIE 实际数据证明：500 nm 光为什么配不出来**

下面用 CIE 1931 **2° 标准观察者**的 XYZ 数据表达同一配色约束。XYZ 是由标准配色关系构造的坐标，可用于检验配色是否一致；$X$ 和 $Y$ 不是某一种锥细胞的能量，也不是两束光的总功率。

假设各束都是理想窄带光，在相同测量几何下分别取相同的参考辐射功率 $P_0$。对应的相对 XYZ 如下：

| 光 | 波长 | 同一参考功率 $P_0$ 下的 $(X,Y,Z)$ | $X/Y$ |
|---|---|---|---|
| 目标光 | 500 nm | (0.004900, 0.323000, 0.272000) | 0.0152 |
| 红原色 | 700 nm | (0.011359, 0.004102, 0) | 2.769 |
| 绿原色 | 546.1 nm | (0.375539, 0.984425, 0.012207) | 0.3815 |
| 蓝原色 | 435.8 nm | (0.333181, 0.017774, 1.649716) | 18.746 |

数据来自 [CIE 1931 2° 颜色匹配函数的 1 nm 官方表](https://cie.co.at/datatable/cie-1931-colour-matching-functions-2-degree-observer)；546.1 nm 和 435.8 nm 的值由相邻采样点线性插值得到。数值用于说明原理，真实设备还要测量实际带宽、光谱和观察条件。

三束原色的 $X/Y$ 分别约为 2.769、0.3815、18.746；只用非负光强混合时，混合光的 $X/Y$ 是这三个比值的加权平均：

$$
\frac{X_{\text{右}}}{Y_{\text{右}}}
=\sum_{i\in\{R,G,B\}} w_i\frac{X_i}{Y_i},
\qquad
w_i=\frac{a_iY_i}{\sum_{j\in\{R,G,B\}}a_jY_j}\ge 0,
\qquad \sum_i w_i=1
$$

- $X_i,Y_i$：上表中第 $i$ 束原色在参考功率 $P_0$ 下的三刺激值分量。
- $a_i$：第 $i$ 束原色相对于 $P_0$ 的实际功率比例；至少一束非零，所以分母大于 0。
- $w_i$：各原色对混合光 $Y$ 的非负贡献比例。加权平均不能小于表中最小的原色比值 0.3815。
- 500 nm 目标光的 $X/Y\approx 0.0152$，远小于 0.3815，故右侧不可能同时匹配目标的 $X$ 和 $Y$，更不可能匹配完整 XYZ。**增加三束光的功率不会突破这个比例限制。**

**（4）负号怎么记录：增加一束真实红光，再移项**

既然单独的 500 nm 目标光无法匹配，可以改变实验：向**目标侧**加入一束真实红光，再用绿、蓝光匹配改变后的目标。设 $\mathbf t$ 为表中 500 nm 目标的 XYZ，$\mathbf p_R,\mathbf p_G,\mathbf p_B$ 为三个原色在参考功率 $P_0$ 下的 XYZ，则近似有：

$$
\mathbf t+17.4768\,\mathbf p_R
\approx 0.39801\,\mathbf p_G+0.16193\,\mathbf p_B
$$

- 左侧实际发出的光：$1P_0$ 的 500 nm 光，加上 $17.4768P_0$ 的 700 nm 红光。
- 右侧实际发出的光：$0.39801P_0$ 的 546.1 nm 绿光，加上 $0.16193P_0$ 的 435.8 nm 蓝光。
- 所有实际功率均为正；等式比较的是**XYZ 三刺激值**，不是光谱或总功率。700 nm 的明视觉效率较低，因此等辐射功率标度下红光系数会较大。

将红色那一项在数学上移到右边，得到原始目标的配色坐标：

$$
\mathbf t\approx -17.4768\,\mathbf p_R
+0.39801\,\mathbf p_G+0.16193\,\mathbf p_B
$$

这里 $-17.4768$ 的意思是：配色时用了 $17.4768P_0$ 的**正红光放在目标侧**；没有产生或发射负红光。这个式子仅是三刺激向量的代数表达，不能当作从真实光谱中物理减去能量的操作。

这组系数采用三个原色**相同辐射功率**的参考单位；CIE 标准 RGB 使用另一套原色归一化，因此 500 nm 的标准红坐标约为 $-0.0717$，数值不同而负号含义相同。后续 5.3.2 和 5.4.3 使用的是后者。

> **归纳**：负号来自“固定原色 + 非负物理光强”不能匹配某些人眼响应组合，而不是仪器误差，也不是负能量。把一束原色加到目标侧后，实验匹配的是**改变后的目标**；移项才给原目标写出了负坐标。

#### 5.3.2 哪些波长会出负值

用 CIE 1931 2° XYZ 的 1 nm 表和 5.4.3 的近似矩阵换算，主要负瓣如下；端点及极小值会受表格和矩阵取整影响：

| 波段 | 现象 | 极值 |
|---|---|---|
| 约 380–435 nm（蓝紫） | $\bar g < 0$，绿原色要加到目标侧 | $\bar g \approx -0.0014$（426 nm） |
| 约 436–546 nm（蓝绿） | $\bar r < 0$，红原色要加到目标侧 | $\bar r \approx -0.0940$（517 nm） |
| 约 547–697 nm（绿黄至红） | $\bar b < 0$，蓝原色要加到目标侧，长波端逐渐趋近零 | $\bar b \approx -0.0014$（566 nm） |

所以“负值”主要就是**蓝绿段的负红**。这也解释了为什么 CIE 1931 RGB 的 $\bar r$ 曲线在 500 nm 附近有一个明显的负瓣。

> 这些数值依赖原色的归一化方式；绿、蓝负瓣很小，但不应因此断言它们不存在。

#### 5.3.3 几何原因：马蹄形装不进三角形

把三根基色的色度点画在 CIE 1931 xy 图上：

| 基色 | 波长 | 色度坐标 (x, y) |
|---|---|---|
| R | 700 nm | (0.7347, 0.2653) |
| G | 546.1 nm | (0.2738, 0.7174) |
| B | 435.8 nm | (0.1665, 0.0089) |

三个点连成一个三角形。忽略各原色的功率上限时，这个三角形表示“三根原色以非负强度混合能得到的所有**色度**”；实际显示亮度还有上限。

但人眼能看到的全部颜色是**马蹄形**（谱色轨迹 + 紫线）。马蹄形的边界是弯的，三角形是直的。**任何内接于马蹄形的三角形都装不下马蹄形**——弯边总会露在外面。露在外面的颜色，就需要负系数才能用三角形顶点表示。

这就是负值的几何本质：**基色三角形的凸包小于可见色域**。

具体到 CIE 1931 RGB：

- G–B 这条边（546.1–435.8 nm 的弦）切掉了蓝绿段的一大块，所以 436–546 nm 的谱色需要负红。
- R–G 这条边（700–546.1 nm 的弦）离黄橙段很近，所以负蓝很小。
- R–B 这条边连接 700 nm 红光和 435.8 nm 蓝光，并非完整的紫线；比蓝原色更短波的蓝紫色也可能需要负绿。

#### 5.3.4 代数原因：三根真实基色张成的锥

更严格地说：

- 所有物理可实现的光，其 SPD 满足 $S(\lambda) \ge 0$。把这些光谱转换为三刺激向量后，得到视觉刺激空间中的**凸锥** $\mathcal{K}$：两束光相加或按非负系数缩放，仍对应真实光。
- 三根基色的三刺激向量 $\mathbf{R},\mathbf{G},\mathbf{B}$ 线性无关；“系数非负”把可表示的刺激限制在它们张成的**凸锥**里：

$$
\mathcal{C} = \{r\mathbf{R}+g\mathbf{G}+b\mathbf{B} : r,g,b \ge 0\}
$$

逐项含义：

- $\mathcal{C}$：三根基色张成的凸锥
- $r,g,b$：非负系数
- 这个锥在色度图上的截面就是那个三角形

可见色域的锥 $\mathcal{K}$（截面是马蹄形）比 $\mathcal{C}$ 大，所以 $\mathcal{C}$ 外的颜色必须用负系数。

一个常见的误解是“换三根更纯的基色就行了”。不行：只要基色是**真实的光**（SPD 非负），它们的色度点就落在马蹄形内部或边界上，三角形就装不下马蹄形。若三角形要装下整个马蹄形，至少有一个顶点必须在外面——而外面的色度不能由真实光产生。

#### 5.3.5 负值不是错误，是基色不够用

负值不是测量错误，也不是“人眼有 bug”。它说明：

- 颜色匹配是**线性**的（Grassmann 定律），所以可以用线性代数描述；
- 但“三根真实基色 + 非负系数”这个坐标系**覆盖不了整个可见色域**；
- 负值是这个坐标系在色域外的**坐标**，并不是功率、能量或光子数为负；5.3.1 的配色实例中，两边实际发光的功率均为正。

所以问题不是“怎么让负值消失”，而是“换一组坐标，让所有可见颜色都落在非负象限里”。这就是 XYZ 做的事。

---

### 5.4 XYZ 怎么消除负值：换一组虚拟基

#### 5.4.1 换基：同一束光，不同坐标

颜色匹配是线性的，所以两组基色之间的换算是**一个 3×3 矩阵**：

$$
\begin{bmatrix} X \\ Y \\ Z \end{bmatrix}
= \mathbf{M}
\begin{bmatrix} R \\ G \\ B \end{bmatrix}
$$

逐项含义：

- $[R,G,B]^T$：用 RGB 基色表示的坐标
- $[X,Y,Z]^T$：用 XYZ 基色表示的坐标
- $\mathbf{M}$：3×3 变换矩阵，由两组基色的关系决定

关键：**换基不换色**。同一束光的光谱和人眼响应都没有改变，只是描述它的坐标变了。XYZ 可以让真实光的坐标非负，但不会因此扩大三束真实原色的物理色域。

#### 5.4.2 CIE 的设计约束与结果

CIE 1931 选择 $\mathbf{M}$ 时考虑以下要求，并得到相应的色度范围：

1. **三条 CMF 全部非负**：$\bar x(\lambda), \bar y(\lambda), \bar z(\lambda) \ge 0$，对所有 $\lambda$。这样任何真实光的 XYZ 都非负。
2. **$\bar y(\lambda) \equiv V(\lambda)$**：$Y$ 与相应的明视觉光度量成正比；单位和归一化取决于输入光谱（见 1.3.1、1.5.3）。
3. **等能白光 $X=Y=Z$**：$S(\lambda)$ 为常数时，三个刺激值相等，色度点落在 $(1/3, 1/3)$。
4. **色度图落在单位三角形内**：由三条非负 CMF 可得 $x\ge 0$、$y\ge 0$、$x+y\le 1$，整个可见色度区域都在这个三角形中。

第 1 条是“消除负值”的直接要求；第 2 条关联光度学，第 3 条规定等能白的归一化，第 4 条则是第 1 条在色度图中的结果。

#### 5.4.3 变换矩阵

从 CIE 1931 RGB 到 XYZ 的标准矩阵（Wyszecki & Stiles）：

$$
\begin{bmatrix} X \\ Y \\ Z \end{bmatrix}
=
\begin{bmatrix}
2.7689 & 1.7517 & 1.1302 \\
1.0000 & 4.5907 & 0.0601 \\
0.0000 & 0.0565 & 5.5943
\end{bmatrix}
\begin{bmatrix} R \\ G \\ B \end{bmatrix}
$$

逐项含义：

- 第一行：$X$ 由 $R,G,B$ 按 $2.7689 : 1.7517 : 1.1302$ 加权
- 第二行：$Y$ 由 $R,G,B$ 按 $1.0000 : 4.5907 : 0.0601$ 加权；这一行保证 $\bar y = V$
- 第三行：$Z$ 由 $R,G,B$ 按 $0 : 0.0565 : 5.5943$ 加权；$R$ 的系数为 0，因为红基色对 $Z$ 没有贡献

反过来：

$$
\begin{bmatrix} R \\ G \\ B \end{bmatrix}
=
\begin{bmatrix}
0.4185 & -0.1587 & -0.0828 \\
-0.0912 & 0.2524 & 0.0157 \\
0.0009 & -0.0025 & 0.1786
\end{bmatrix}
\begin{bmatrix} X \\ Y \\ Z \end{bmatrix}
$$

注意逆矩阵里有负系数：即使真实光的 XYZ 非负，换回 RGB 时，色度落在该三原色范围外的光仍可能得到负坐标。

> 这里的矩阵是 CIE 1931 RGB 系统的，不是 sRGB 的；sRGB 的矩阵在 5.5.3 推导。

#### 5.4.4 代价：三根基色都变成虚拟光

XYZ 的三根基色在色度图上的位置是：

| 基色 | 色度坐标 (x, y) | 位置 |
|---|---|---|
| X | (1, 0) | 红端之外，马蹄形右侧 |
| Y | (0, 1) | 绿峰之上，马蹄形上方 |
| Z | (0, 0) | 蓝端之外，马蹄形左下 |

三个点都在马蹄形**外面**。这意味着：**没有任何真实的光具有这三种色度**。它们是“超饱和”的虚拟色，物理上造不出来。

这就是消除负值的代价：若要求**所有真实颜色**的三坐标都非负，三根基色不可能全部是真实光；CIE XYZ 的三根基色恰好都是虚拟的。反过来，基色虚拟并不自动保证它能以非负坐标覆盖所有真实颜色。XYZ 的用途是**计算和连接**，不是**发光**。

#### 5.4.5 对偶关系：非负坐标与真实基色不可兼得

这个 trade-off 可以用一句话概括：

> **一组三基色以非负系数能表示的刺激范围，是它们张成的锥；要让所有真实颜色坐标非负，这个锥必须包含整个真实光刺激锥。其色度三角形至少有一个顶点必须在马蹄形外，而这样的基色不是真实的光。**

用线性代数的话说：

- 设 $\mathcal{K}$ 是所有可实现 SPD 投影到三维刺激空间得到的凸锥（截面是马蹄形）。
- 基色 $\mathbf{p}_1,\mathbf{p}_2,\mathbf{p}_3$ 张成锥 $\mathcal{C} = \{c_1\mathbf{p}_1+c_2\mathbf{p}_2+c_3\mathbf{p}_3 : c_i \ge 0\}$。
- 要所有颜色都有非负坐标，必须 $\mathcal{K} \subseteq \mathcal{C}$。
- 但 $\mathcal{K}$ 的色度边界是弯的，$\mathcal{C}$ 的色度截面是三角形；三角形要包住整个马蹄形，至少一个原色点必须在真实色度区域之外。
- 因此至少一个 $\mathbf{p}_i \notin \mathcal{K}$，即至少一个基色不是可实现的真实光；XYZ 则选择了三个虚拟基色。

反过来，如果三根基色都是真实的光（$\mathbf{p}_i \in \mathcal{K}$），那么 $\mathcal{C} \subseteq \mathcal{K}$，但 $\mathcal{C} \ne \mathcal{K}$（因为 $\mathcal{K}$ 不是多面锥），所以总有一些颜色在 $\mathcal{C}$ 外面，坐标必须为负。

**这就是为什么“负值”和“虚拟光”是一枚硬币的两面。**

用一张表总结三种坐标系：

| 系统 | 基色 | 基色是否真实 | 坐标是否非负 | 用途 |
|---|---|---|---|---|
| CIE 1931 RGB | 700 / 546.1 / 435.8 nm | 真实 | 部分真实光为负 | 标准配色坐标 |
| CIE 1931 XYZ | 虚拟 | 虚拟 | 真实光非负 | 计算 / 连接 |
| 显示器 RGB（sRGB / P3 / 2020） | 实际发光体 | 真实 | 色度范围外有负分量；亮度超限也可能大于 1 | 显示 |

---

### 5.5 从虚拟光回到真实光：显示屏的色域是怎么造出来的

#### 5.5.1 显示器不需要覆盖全部颜色

XYZ 的基色是虚拟的，不能用来造显示器。显示器通常以覆盖某个**目标色域**（sRGB、DCI-P3、Rec.2020 等）为设计目标，而不是覆盖全部可见色域；实际设备能否覆盖目标，还要看其原色光谱和输出能力。

所以显示器的做法是：

- **放弃“全色域”**，只做“目标色域”；
- **用真实基色**（LED、激光、荧光粉、量子点）去逼近三角形的三个顶点；
- **接受“色域外颜色坐标为负”**，用色域映射处理。

这就是从 XYZ 回到真实光的核心思路：**把“非负”的要求从“全部颜色”缩小到“目标色域”**。

#### 5.5.2 构造流程：从目标色域到 3×3 矩阵

给定目标色域的三个顶点 $(x_r,y_r), (x_g,y_g), (x_b,y_b)$ 和白点 $(x_w,y_w)$，构造显示器的 RGB→XYZ 矩阵，分四步：

这里假设三个原色线性无关、各自 $y_i>0$，白点落在原色三角形内，且线性通道可独立相加。矩阵描述理想目标；实际面板还需测量和校准，不能靠矩阵造出设备没有的原色。

**第一步：把色度坐标变成 XYZ 方向向量。**

对每个基色：

$$
\mathbf{p}_i = \begin{bmatrix} x_i/y_i \\ 1 \\ (1-x_i-y_i)/y_i \end{bmatrix}
$$

逐项含义：

- $x_i, y_i$：第 $i$ 根基色的色度坐标
- $y_i$：归一化因子，令该基色的 $Y=1$
- $(1-x_i-y_i)/y_i$：由 $x+y+z=1$ 推出的 $z/y$

这一步只定了**方向**，没定**强度**。

**第二步：解出三根基色的强度比例。**

设三根基色的实际 XYZ 向量为 $S_r\mathbf{p}_r, S_g\mathbf{p}_g, S_b\mathbf{p}_b$。要求三者相加等于白点：

$$
S_r\mathbf{p}_r + S_g\mathbf{p}_g + S_b\mathbf{p}_b = \mathbf{w}
$$

逐项含义：

- $S_r,S_g,S_b$：三根原色的缩放因子（未知数），也就是 $Y=1$ 的白点中各原色对 $Y$ 的贡献
- $\mathbf{w} = [x_w/y_w, 1, (1-x_w-y_w)/y_w]^T$：白点的 XYZ 方向向量
- 这是一个 3×3 线性方程组，解出 $S_r,S_g,S_b$

**第三步：组装矩阵。**

$$
\mathbf{M} = \begin{bmatrix} \mathbf{p}_r & \mathbf{p}_g & \mathbf{p}_b \end{bmatrix}
\begin{bmatrix} S_r & 0 & 0 \\ 0 & S_g & 0 \\ 0 & 0 & S_b \end{bmatrix}
$$

逐项含义：

- 列向量 $\mathbf{p}_i$：三根基色的方向
- 对角矩阵：三根基色的强度
- $\mathbf{M}$ 就是“线性 RGB → XYZ”的矩阵

**第四步：求逆，得到 XYZ → RGB。**

$$
\begin{bmatrix} R \\ G \\ B \end{bmatrix} = \mathbf{M}^{-1} \begin{bmatrix} X \\ Y \\ Z \end{bmatrix}
$$

逐项含义：

- $\mathbf{M}^{-1}$：显示器的“颜色解码矩阵”
- 某分量为负表示该色度不在理想原色三角形内；若分量大于 1，也可能是色度在三角形内、但指定亮度超过通道上限

用 Mermaid 画流程：

```mermaid
graph TD
    A["目标色域<br/>三个顶点 (x,y) + 白点"] --> B["第一步<br/>色度 → XYZ 方向向量 p_i"]
    B --> C["第二步<br/>解 3×3 方程<br/>S_r p_r + S_g p_g + S_b p_b = w"]
    C --> D["第三步<br/>组装 M = [p_r p_g p_b] · diag(S)"]
    D --> E["第四步<br/>求逆 M⁻¹<br/>XYZ → RGB"]
    E --> F["校准<br/>实测面板响应，修正矩阵 / 3D LUT"]
    F --> G["生成设备 ICC 配置文件<br/>供色彩管理使用"]
```

EDID 可提供设备报告的参数，但不等同于逐台实测的 ICC 配置文件。

#### 5.5.3 算例：sRGB 矩阵的推导

sRGB 的参数（见 6.2.1）：

- R: (0.640, 0.330)
- G: (0.300, 0.600)
- B: (0.150, 0.060)
- 白点 D65: (0.3127, 0.3290)

第一步，方向向量：

$$
\mathbf{p}_r = \begin{bmatrix} 0.640/0.330 \\ 1 \\ (1-0.640-0.330)/0.330 \end{bmatrix}
= \begin{bmatrix} 1.9394 \\ 1 \\ 0.0909 \end{bmatrix}
$$

$$
\mathbf{p}_g = \begin{bmatrix} 0.300/0.600 \\ 1 \\ (1-0.300-0.600)/0.600 \end{bmatrix}
= \begin{bmatrix} 0.5000 \\ 1 \\ 0.1667 \end{bmatrix}
$$

$$
\mathbf{p}_b = \begin{bmatrix} 0.150/0.060 \\ 1 \\ (1-0.150-0.060)/0.060 \end{bmatrix}
= \begin{bmatrix} 2.5000 \\ 1 \\ 13.1667 \end{bmatrix}
$$

白点方向向量：

$$
\mathbf{w} = \begin{bmatrix} 0.3127/0.3290 \\ 1 \\ (1-0.3127-0.3290)/0.3290 \end{bmatrix}
= \begin{bmatrix} 0.9505 \\ 1 \\ 1.0891 \end{bmatrix}
$$

第二步，解方程，得到：

$$
S_r = 0.2126,\quad S_g = 0.7152,\quad S_b = 0.0722
$$

这三个数是线性 sRGB 对 $Y$ 的加权系数，即白点中三原色的相对亮度贡献。视频中的 luma $Y'$ 使用编码后的通道，不能与线性光的 $Y$ 混为一谈。

第三步，组装：

$$
\mathbf{M}_{sRGB} \approx
\begin{bmatrix}
0.412391 & 0.357584 & 0.180481 \\
0.212639 & 0.715169 & 0.072192 \\
0.019331 & 0.119195 & 0.950532
\end{bmatrix}
$$

第四步，求逆：

$$
\mathbf{M}_{sRGB}^{-1} \approx
\begin{bmatrix}
3.240970 & -1.537383 & -0.498611 \\
-0.969244 & 1.875968 & 0.041555 \\
0.055630 & -0.203977 & 1.056972
\end{bmatrix}
$$

逐项含义：

- 第一行：$R = 3.240970X - 1.537383Y - 0.498611Z$；这是坐标运算，不是物理上从光中减去 $Y$ 或 $Z$。
- 第二行：$G = -0.969244X + 1.875968Y + 0.041555Z$。
- 第三行：$B = 0.055630X - 0.203977Y + 1.056972Z$。
- 对某些真实颜色，换算结果会出现负通道；这表示它的色度不在该三原色的可实现范围内。

**验证**：把白点 $(0.950456,1,1.089058)$ 代入逆矩阵，约得到 $(1,1,1)$；把纯红 $(0.412391,0.212639,0.019331)$ 代入，约得到 $(1,0,0)$。系数由本节给定的四位小数 D65 色度推导，不同白点取整约定会带来末位差异。

#### 5.5.4 真实基色从哪来：发光材料

显示器的三根基色不是数学点，是**真实的光谱**。常见实现：

| 技术 | 怎样产生三种真实原色 | 色域取决于什么 |
|---|---|---|
| CRT | 电子束分别激发红、绿、蓝荧光粉 | 荧光粉的发射光谱 |
| LCD + 白光 LED | 背光经过液晶调制和红、绿、蓝滤色片 | 背光与滤色片的光谱 |
| 量子点 LCD | 蓝光激发红、绿量子点，配合背光和滤色结构 | 量子点发射光谱及滤色片 |
| OLED | 有机发光层直接发光，部分方案使用色转换或滤色 | 发光材料、转换层与滤色结构 |
| 激光投影 / Micro-LED | 采用不同波长的激光或微型 LED 作为原色 | 原色波长、光谱宽度及实际光功率 |

关键点：

- 每根基色都是一条**真实 SPD** $S_i(\lambda) \ge 0$，它的 XYZ 由第 3 章的积分算出。
- 基色的色度点由整条 SPD 决定；窄带光在合适的峰值波长下通常更靠近谱色轨迹，但三角形大小还取决于三个原色的位置。
- 工程取舍包括效率、成本和寿命；色转换会有能量损失，激光还可能有散斑。
- 若显示器白点被校准到与 D65 具有相同 XYZ，其白光一般与 D65 光谱不同，是相对于指定标准观察者的**同色异谱**。观察者差异可能使匹配改变；环境光也可能通过屏幕反射和视觉适应影响观感，但不是说环境一变就会改变原有光谱。

#### 5.5.5 窄带与宽带：显示器色域和计算机视觉中的两种用法

“窄带 / 宽带”说的是某个**光谱函数分布在波长轴上有多宽**，不是光的能量大小、颜色深浅或通道数量。工程上常用半高全宽（FWHM）描述谱线宽度；如果光谱有多个峰，还要看各峰和整个响应曲线，不能只靠一个宽度数字。窄到什么程度没有适用于所有任务的统一分界，关键是带宽相对于可见光范围、材料反射谱和光源变化有多小。

本节讨论两个容易混淆的“窄带”：

| 场景 | 窄带的是哪个光谱函数 | 窄带意味着什么 |
|---|---|---|
| 显示器原色 | 原色发出的 SPD $S_i(\lambda)$ | 红、绿、蓝原色的能量集中在各自较窄的波长范围 |
| 相机通道 | 传感器的光谱敏感度 $\sigma_k(\lambda)$ | 第 $k$ 个通道主要响应较窄的一段波长 |
| 窄带照明 | 照到场景上的光谱 $S(\lambda)$ | 场景主要被一个较窄波段的光照亮 |

这三者不是一回事。尤其要注意：下面关于去除阴影的“窄带相机”假设，指的是**每个相机感光通道的 $\sigma_k(\lambda)$ 窄**，并不是要求显示器原色窄，也不是说拍摄光源必须窄带。

**（1）为什么窄带显示器原色通常能扩大色域**

光谱中各波长对色度的贡献是加权平均，但权重不只是 SPD。令 $T(\lambda)=\bar x(\lambda)+\bar y(\lambda)+\bar z(\lambda)$，且在 $T(\lambda)>0$ 时令 $x_\lambda=\bar x(\lambda)/T(\lambda)$、$y_\lambda=\bar y(\lambda)/T(\lambda)$，则：

$$
(x,y)=
\frac{\int S(\lambda)T(\lambda)(x_\lambda,y_\lambda)\,d\lambda}
{\int S(\lambda)T(\lambda)\,d\lambda}
$$

- $S(\lambda)$：原色的非负光谱；分母是该光谱的 $X+Y+Z$，这里假设不为零。
- $(x_\lambda,y_\lambda)$：波长 $\lambda$ 的单色光在色度图上的位置。
- $S(\lambda)T(\lambda)$：该波长对色度平均的权重。

因此，以合适波长为中心的窄带原色通常更靠近对应的谱色轨迹；宽带光是多个谱色点的平均，通常向内部移动，但不一定指向白点。三个原色都要选对波长，才能得到较大的三角形：**色域面积与带宽、纯度不存在普遍的正比关系**。窄带原色之所以有利，是色度更接近外侧的谱色边界，原色三角形可能随之变大；不是“越窄越好”，也不是只缩窄一个原色就必然扩大整个色域。

**（2）计算机视觉里的“窄带相机”是什么意思**

相机一个通道的数值不是某一个波长的反射率，而是光源、表面和传感器敏感度沿波长相乘后再积分。以漫反射、线性且未饱和的相机为例：

$$
p_k(\mathbf{x}) =
g\int_\Lambda
\sigma_k(\lambda)\,\rho_{\mathbf{x}}(\lambda)\,S_{\mathbf{x}}(\lambda)\,d\lambda
+ b_k
$$

- $\mathbf{x}$：场景中的一个表面点及其成像像素；$k$：相机的一个感光通道。
- $p_k(\mathbf{x})$：相机在该通道记录的线性响应；使用前需扣除黑电平 $b_k$。
- $g$：曝光与电子增益等共同缩放；比较两次拍摄时需保持稳定，或先行校正。
- $\sigma_k(\lambda)$：第 $k$ 个通道的**相机光谱敏感度**，综合镜头/滤色片与传感器的波长响应。它不同于 CIE 的 $\bar x,\bar y,\bar z$ 颜色匹配函数。
- $\rho_{\mathbf{x}}(\lambda)$：表面反射率；此模型忽略镜面高光，并把表面几何和光照因素并入 $S_{\mathbf{x}}(\lambda)$。
- $S_{\mathbf{x}}(\lambda)$：照到该表面点上的光谱辐照度，可能因阴影、天空光和间接光而改变；$\Lambda$ 是相关波长范围。

普通彩色相机的 R、G、B 敏感曲线通常是**宽带且互相重叠**的。某通道会收集一整段波长的信息，再把它们压成一个数字。所谓该通道“窄带”，是指 $\sigma_k(\lambda)$ 集中在中心波长 $\lambda_k$ 附近、有效带宽 $\Delta\lambda_k$ 较小，且在这个带宽内 $\rho$ 和 $S$ 变化不剧烈。此时积分可近似为：

$$
p_k(\mathbf{x})-b_k
\approx g\,c_k\,\rho_{\mathbf{x}}(\lambda_k)\,S_{\mathbf{x}}(\lambda_k),
\qquad
c_k=\int_\Lambda \sigma_k(\lambda)\,d\lambda
$$

- $\lambda_k$：第 $k$ 个通道的代表波长。
- $\Delta\lambda_k$：该通道实际接收的波长范围；窄带近似要求在这段范围里反射率和照明光谱变化不大。
- $c_k$：该通道敏感度曲线的总权重；窄带近似把曲线覆盖的小范围内的光谱量视作在 $\lambda_k$ 处近似不变。

所以“窄带”不是把像素值当作某个波长的真实能量，也不是相机只有一个通道；它是把一个**宽度较小的加权积分近似成在代表波长处取样**。带宽不够窄、反射谱有尖峰、滤光片漏光或通道交叠时，这个近似会有误差。

**（3）为什么窄带通道能帮助去除阴影**

在同一块漫反射表面上，分别考虑受光时的光谱 $S_{\mathrm{lit}}$ 和阴影中的光谱 $S_{\mathrm{shadow}}$。先假设两次比较的是**同一表面材料**，相机设置相同，并已扣除黑电平。对第 $k$ 个相机通道，阴影和受光响应的比值是：

$$
r_k(\mathbf{x}) =
\frac{p_{\mathrm{shadow},k}(\mathbf{x})-b_k}
     {p_{\mathrm{lit},k}(\mathbf{x})-b_k}
=
\frac{\int_\Lambda \sigma_k(\lambda)\rho_{\mathbf{x}}(\lambda)
S_{\mathrm{shadow}}(\lambda)\,d\lambda}
     {\int_\Lambda \sigma_k(\lambda)\rho_{\mathbf{x}}(\lambda)
S_{\mathrm{lit}}(\lambda)\,d\lambda}
$$

- $r_k(\mathbf{x})$：该表面在第 $k$ 个通道中的阴影 / 受光响应比；分母不能为零或接近噪声底。
- 两次成像中相同的增益 $g$ 在比值里抵消；表面反射率 $\rho_{\mathbf{x}}(\lambda)$ 留在积分中。
- $S_{\mathrm{lit}}$ 和 $S_{\mathrm{shadow}}$ 分别是受光区和阴影区的照明光谱；它们不一定只差一个常数。

**宽带通道**会把一段波长混在一起。若遮挡使照明光谱形状也发生变化，例如直射日光与偏蓝的天空光、间接光之间有差异，那么上式的比值还依赖表面反射谱 $\rho_{\mathbf{x}}(\lambda)$。同一种光照变化落在红色表面和蓝色表面上，算出的通道比值可能不同；算法容易把材质变化误判成阴影，或把阴影色偏当作物体本色。

若相机通道是窄带的，积分可近似为在 $\lambda_k$ 处取样，表面反射率便近似抵消：

$$
r_k(\mathbf{x}) \approx
\frac{S_{\mathrm{shadow}}(\lambda_k)}
     {S_{\mathrm{lit}}(\lambda_k)}
$$

在 $\rho_{\mathbf{x}}(\lambda_k)>0$、两次成像相机设置一致且通道信号足够高时，这个比值主要由照明决定，对表面材料的依赖小得多。同一照明变化因而能在不同漫反射表面上产生更一致的窄带通道比值，便于估计阴影带来的衰减或颜色变化，再做补偿。**这就是计算机视觉模型中常把相机通道近似成窄带的原因：它把“表面反射率 × 照明”的宽光谱混合，近似拆成每个波长上的乘积。**

但如果阴影只让光谱整体乘同一个衰减系数，即 $S_{\mathrm{shadow}}(\lambda)=\alpha S_{\mathrm{lit}}(\lambda)$，那么无论相机通道宽或窄，都有 $r_k=\alpha$。此时普通线性相机的各通道同比例变暗，色度不变，**无需窄带假设**。窄带假设主要帮助处理阴影区与受光区光谱不同、使阴影不再是“单纯灰色缩放”的情况。

另外，单张照片并不会自动提供同一个表面点在受光与阴影下的两份观测；实际算法仍需依靠相邻区域、重复材质、边界/光照模型或其他先验估计阴影比值。窄带敏感度让模型更容易成立，但不能单独完成阴影识别，也不能消除高光、间接光、多光源、饱和、黑电平误差和相机噪声的影响。

**（4）怎样获得窄带响应，以及它的代价**

| 方法 | 做法 | 适用性和限制 |
|---|---|---|
| 光学滤光片 | 在镜头前加带通滤光片，并在多个波段分别拍摄 | 可以得到真实窄带观测；若只有一片滤光片，通常只得到一个波段，多个波段需切换滤片或使用多光谱设备 |
| 多光谱 / 高光谱相机 | 直接采集多个较窄波段 | 光谱区分能力强，但成本、数据量和标定复杂度较高，光子数也可能减少 |
| 计算变换 | 已知相机敏感度并有足够的光谱标定数据时，将传感器输出变换成更接近窄带通道的响应 | 通常只是近似；普通 RGB 已把连续光谱积分成少数几个数，不能普遍无损地还原任意窄波段或完整光谱。变换还可能放大噪声 |
| 窄带假设 | 把普通通道近似为少数波长处的采样，并容忍误差 | 计算简单；当相机通道较宽、材料反射谱变化快或光照复杂时，结果可能偏差较大 |

计算机视觉**并非普遍都偏好窄带**：窄带照明可用于受控检测、配合滤光片抑制环境光；窄带相机通道则适合光谱建模、材质区分和阴影分析。两者各有用途，不能混作一个假设。普通 RGB 宽带通道收光多、信噪比高、成本低，在大量自然图像任务中更实用；窄带采集则以光量、设备、标定和光谱信息覆盖范围为代价换取更干净的波长区分。

最后，阴影公式必须作用在线性传感器响应上：伽马 / sRGB 编码、局部色调映射、非线性去噪，以及两次拍摄间变化的自动白平衡，都会破坏简单比例关系。固定的线性白平衡增益可并入通道系数，并在同一通道的比值中抵消；但白平衡通常**不会把宽带相机敏感曲线变成窄带**。标准 RGB 矩阵也不能凭空恢复已经积分丢失的波长信息。

#### 5.5.6 色域之外：负 RGB 与色域映射

给定一个颜色 $(X,Y,Z)$，代入 $\mathbf{M}^{-1}$：

- 如果 $R,G,B \in [0,1]$：在理想设备的颜色体积内，可按对应输出显示。
- 某分量 $<0$：色度在三原色三角形外；某分量 $>1$：该亮度下超出输出能力，但色度不一定在三角形外。两者都不能在当前输出限制下精确显示，需要映射或压缩。

常见做法：

| 做法 | 效果 | 代价 |
|---|---|---|
| 裁剪（clip） | 把负值截到 0，超过 1 的截到 1 | 色相偏移、细节丢失 |
| 压缩（compress） | 将超出设备范围的颜色压入可显示范围 | 可能降低饱和度或改变对比 |
| 感知意图（perceptual） | 通常考虑整体观感并压缩色域 | 具体映射依赖 ICC 配置文件 |
| 相对色度（relative colorimetric） | 以参考白点为基准转换，色域外映射依赖设备配置文件 | 色域外细节可能丢失 |
| 绝对色度（absolute colorimetric） | 尽量保留可实现的绝对色度，包括白点差异 | 设备无法实现的颜色仍需映射 |
| 饱和度（saturation） | 优先保留饱和度 | 色相偏移 |

这就是为什么 P3 图片在 sRGB 屏上可能失去饱和度或细节：部分 P3 色度位于 sRGB 三角形之外，换算后会有负通道，只能近似显示。具体观感还取决于色彩管理及映射方式。

#### 5.5.7 多基色能不能覆盖全部颜色

一个自然的问题：既然三根基色不够，为什么不用四根、五根、六根？

- 多基色显示器可以增加色域，但前提是新增原色的色度点位于原三角形之外；RGBW 中的白色若在原三角形内，主要帮助亮度和效率，并不扩大色度范围。
- 原因：任何有限根真实基色的凸包，都是马蹄形内部的一个多边形；多边形的直边装不下马蹄形的弯边。
- 理论上若能按需产生连续可调波长的光，就不再受固定有限原色多边形的同一限制；实际还受光谱、功率和器件条件限制。光谱仪是测量光谱的仪器，不等同于这样的光源。
- Rec.2020 的三角形约占 CIE 1931 xy 可见色度区域面积的 63%；这个二维面积比例取决于所用色度图和边界定义，不代表人眼颜色数量，也不是所有显示器的物理上限。宣传中的“100% 色域”通常指覆盖某个指定标准，而非全部可见色。

另外，二维色度面积不能反映全部亮度限制；完整的**颜色体积**（color volume）还要考虑亮度。HDR 可能扩大亮度范围，但实际颜色体积仍取决于设备。

---

### 5.6 使用范围

- 色彩管理系统
- 标准色域转换
- Lab 计算的中间空间
- 打印/显示器间颜色一致性

### 5.7 数学地位

XYZ 不是直观颜色空间，但它是最重要的统一中间坐标系。

---

## 6. 设备层：RGB 与 sRGB

> 设备层是“设备原生坐标”这一层：显示器用 RGB 发光，印刷机用 CMYK 吸光，灰度设备只有一个通道。它们的共同点是**坐标值本身没有绝对颜色含义**，必须连同设备（或标准）一起说。本章先讲 RGB 这个加法模型，再讲 sRGB 如何把它标准化。

### 6.1 RGB：最基础的加法模型

#### 6.1.1 定义

RGB 由三个通道表示：

$$
(R,G,B), \quad R,G,B \in [0,1] \text{ 或 } [0,255]
$$

这里的 $R,G,B$ 指**线性光**强度：$R=0.5$ 就是“发出一半的红光”，不是“文件里存着 128”。存储时通常先做伽马编码，见 6.2 节。

#### 6.1.2 数学原理

RGB 采用加法模型：

$$
C = R\mathbf{r} + G\mathbf{g} + B\mathbf{b}
$$

其中：

- $\mathbf{r}, \mathbf{g}, \mathbf{b}$ 是三种基色的刺激向量（每种基色本身是一条光谱分布）
- 颜色由三种基色的不同组合得到
- $C$ 是合成后的光谱分布；要和 XYZ 等标准空间对接时，再把 $C$ 代入第 3 章的三刺激积分

#### 6.1.3 特点

- 适合显示器与数码图像
- 直观、简单
- 但依赖设备特性，不是绝对颜色

#### 6.1.4 为什么“同一个 RGB 值”在不同设备上不是同一个颜色

RGB 不是一个空间，而是**一族空间**。同样写 `(255, 0, 0)`，在三套不同的“基色坐标”下对应三种可见颜色：

| 变量 | 含义 | 例 |
|---|---|---|
| 原色（primaries） | 三个基色各自的 xy 色度坐标 | sRGB 的 R 是 (0.640, 0.330) |
| 白点（white point） | $R=G=B=1$ 时代表的白 | sRGB 用 D65 |
| 传递函数（transfer function） | 编码值与线性光的关系 | sRGB 的分段函数 |
| 矩阵/色域 | 三者共同决定的三角形 | sRGB、Adobe RGB、Display P3 各不相同 |

所以“RGB 值”必须**连同这套描述一起说**才有意义。ICC 色彩管理做的事情，本质上就是：知道图片是按哪套 RGB 编的、显示器是按哪套 RGB 显示的，然后中间做一次转换。这也是为什么手机拍的 P3 图片在旧显示器上会“褪色”——显示器的三角形比 P3 小，角落的颜色装不下。

#### 6.1.5 使用范围

- 显示器输出
- 图像处理
- 计算机视觉基础表示
- 大多数算法所用的中间图像数据

> 新人提示：OpenCV 的 `cv2.imread` 默认给的是 **BGR** 顺序，不是 RGB；PIL 给的是 RGB。看到的颜色“红蓝反了”，通常就是这一步。另外，OpenCV 读到的 8 位图像是**编码值**，不是线性光。

### 6.2 sRGB：标准化 RGB

#### 6.2.1 定义

sRGB 是在 RGB 的基础上，给出统一的白点、色域和 gamma 规则的标准化表示。具体是：

- **原色**：红 (0.640, 0.330)、绿 (0.300, 0.600)、蓝 (0.150, 0.060)（xy 色度坐标）
- **白点**：D65（约 6500 K 的日光）
- **传递函数**：下面的分段函数
- **观看条件**：ISO 3664 规定的环境光（亮度与色温都有要求）

#### 6.2.2 数学关键：线性化

sRGB 文件里存的数值是**编码值** $C_{sRGB}$，展示或做计算时先要还原成**线性光** $C_{linear}$。这对反向函数统称 **sRGB 传递函数**：线性光到码值是编码，码值到线性光是解码。资料中常把两方向简称 OETF / EOTF；严格视频系统还会区分相机 OETF、显示 EOTF 和系统 OOTF，不能把所有“gamma”都当成同一条设备曲线。公式里 $C$ 用 0–1 的归一化值，8 位时先除以 255：

$$
C_{linear} =
\begin{cases}
\frac{C_{sRGB}}{12.92}, & C_{sRGB} \le 0.04045 \\
\left(\frac{C_{sRGB}+0.055}{1.055}\right)^{2.4}, & C_{sRGB} > 0.04045
\end{cases}
$$

逐项含义：

- $C_{sRGB}$：存进文件的编码值（0–1），比如 8 位 128 就是 $128/255 \approx 0.502$
- $C_{linear}$：还原后的线性光强度，和物理发光强度成正比，可以参与加法、平均、模糊
- $12.92$ 与 $0.04045$：暗端的线性段及其分界点，保证像素值从 0 开始的一小段不出现“斜率无穷大”的量化问题
- $1.055$、$0.055$、$2.4$：亮端幂律段的系数，$2.4$ 是这条曲线的名义指数

反过来（编码方向）：

$$
C_{sRGB} =
\begin{cases}
12.92 C_{linear}, & C_{linear} \le 0.0031308 \\
1.055 C_{linear}^{1/2.4} - 0.055, & C_{linear} > 0.0031308
\end{cases}
$$

- $0.0031308$：编码方向的线性段分界点，正好等于 $0.04045$ 经解码得到的值
- $1/2.4$：解码指数的倒数，把线性光压回编码值

#### 6.2.3 名义指数 2.4、“常用的 2.2”与实际显示链路

很多教材和软件把 sRGB 简写成 “gamma 2.2”，但 sRGB **不是**单一的 $C^{1/2.2}$ 或 $C^{2.2}$ 幂函数。解码公式亮端写有指数 $2.4$，同时还有 $+0.055$、除以 $1.055$ 和暗端线性段；这些部分共同构成整条曲线。

- **2.4** 是 sRGB 亮端幂律段里的名义指数，不代表整条 sRGB 曲线就是 $C^{2.4}$。
- **2.2** 是对中间调和常见 SDR 显示响应的简便近似，不是 sRGB 的精确定义。
- 例如线性值 $0.18$ 经 sRGB 编码约为 $0.461$，用纯 $1/2.2$ 次幂约为 $0.459$；而编码值 $0.5$ 经 sRGB 解码约为 $0.214$，用纯 $2.2$ 次幂约为 $0.218$。中间调很接近，但暗端不能互相替代。
- 暗端线性段的编码斜率是 $12.92$。纯 $C^{1/2.2}$ 编码在零点附近斜率趋于无穷；sRGB 用线性段避免这个奇异斜率。要注意斜率方向：编码和解码互为反向关系，不能因为解码幂函数在零点斜率为零，就断言暗部量化一定更差。

因此，“gamma 2.2”必须说明方向：它可能指**线性光编码** $C' = C^{1/2.2}$，也可能指**解码** $C = (C')^{2.2}$。严格处理 sRGB 像素时，用 6.2.2 的分段公式；不能用“看到 2.4 就统一乘方”替代。

**先区分：文件编码和显示器响应不是同一个步骤**

对常见的 SDR sRGB 图片，非线性编码**已经写进文件中的通道数值**。它通常在相机 ISP 输出、绘图软件导出或图像转换时完成，不是每次把文件打开时才临时“给图片加 gamma”。显示器收到的则是经过图像软件、操作系统和显卡处理后的**设备信号**；显示器再按自身的电光转换响应（EOTF）把信号变成实际光。

$$
\text{线性光} \xrightarrow{\text{编码函数 }E} \text{文件编码值}
\xrightarrow{\text{解码 / 色彩管理}} \text{目标显示信号}
\xrightarrow{\text{显示器 EOTF}} \text{屏幕发出的光}
$$

- $E$：把线性光映射为文件编码值的函数；对 sRGB 图片就是 6.2.2 的 sRGB 编码函数。
- **文件编码值**：例如 JPEG / PNG 中的 8 位 RGB 数值，常见的是非线性 sRGB 值，而不是线性光强。
- **显示器 EOTF**：设备输入码值到屏幕实际光输出的响应；不是写进图片里的同一个标志位。

一个简单例子：

| 数值 | 含义 |
|---|---|
| 线性光 $0.5$ | 目标是最大白光的一半（相对强度） |
| sRGB 编码约 $0.735$（8 位约 187） | 用来在 sRGB 文件 / 信号中表示上面的线性光 |
| sRGB 编码 $0.5$（8 位约 128） | 解码后线性光约为 $0.214$，不是 $0.5$ |

如果把线性值未经编码就交给一个期待 sRGB 码值的显示链路，设备会再次按其 EOTF 解读，结果通常偏暗；若已编码的值又被重复编码一次，则通常偏亮。**文件里的 sRGB 数值不是光本身；正确的解码和输出转换让它最终变成目标光。**

**文件有没有标出“这是线性 RGB”？**

没有适用于所有图像格式的通用 `is_linear` 标志位。文件可以用颜色配置文件或格式专属字段说明色域和传递函数，也可能完全没有标记；缺少标记时，软件常按格式或使用场景做默认假设。常见情况如下：

| 格式 / 来源 | 可能提供的线索 | 需要注意 |
|---|---|---|
| PNG | `sRGB`、`iCCP`，或 `gAMA` 与 `cHRM` 等色彩信息块 | 这些信息可能缺失；不能只看像素值或位深判断是否线性 |
| JPEG | 可嵌入 ICC 配置文件；EXIF 有时标明 sRGB | 很多网页 JPEG 没有完整配置文件，阅读器通常按 sRGB 约定处理；JPEG 文件内部常用 YCbCr 编码，解码成 BGR 并不等于线性化 |
| 相机 RAW | 传感器马赛克值通常近似正比于曝光，需黑电平校正和后续处理 | 它不是已完成白平衡、色域转换和显示编码的普通 RGB 图片 |
| OpenEXR / 科学图像 | 工作流常采用线性浮点值 | 这是常见约定，不是“浮点数必为线性”的保证；需核对生成软件和元数据 |
| 视频 | 可能在流元数据中标记 BT.709、PQ、HLG 等传递特性 | HDR 的 PQ / HLG 不能按 sRGB gamma 2.2 解码 |

ICC 配置文件可以描述原色、白点和每个通道的传递曲线（TRC）。不过，“P3”只说明原色 / 色域，不自动说明传递函数：Display P3 常与 sRGB 传递函数配合，而 DCI-P3 的影院链路使用不同的伽马约定。**色域、传递函数和数据是否线性是三件相关但不等价的事。**

当元数据缺失或相互矛盾时，仅凭 RGB 数值分布无法可靠推断它是线性还是非线性；需要查文件配置、生成软件、相机工作流或已知的项目约定。对于普通网页图片，常把未标记的 RGB 按 sRGB 解释，但这是一项约定 / 假设，不是对像素的检测结果。

**OpenCV 能不能读到这个标志？**

`cv2.imread` 默认把像素读成 BGR 数组；对普通 8 位 JPEG / PNG，它通常返回文件中的**非线性编码值**，不会因为图片有 ICC profile 就自动做 ICC 转换，也不会自动逆 sRGB 曲线。`cv2.IMREAD_UNCHANGED` 主要影响通道和位深保留，**不等于线性读取**。

较新的 OpenCV Python 绑定提供 `cv2.imreadWithMetadata`，可取回编解码器支持的元数据，例如 ICC、EXIF 或 XMP。它没有跨格式通用的 `is_linear` / `gamma_corrected` 布尔值；当前 OpenCV 4.12.0 绑定暴露的元数据类型是 EXIF、ICCP、XMP，没有单独的 PNG `gAMA` / `sRGB` 标志类型。读取 ICC 数据也只是取得配置文件，OpenCV 不会自动解析其 TRC 并转换像素：

```python
import cv2

image, metadata_types, metadata = cv2.imreadWithMetadata("photo.jpg")
if image is None:
    raise OSError("无法读取图片")

has_icc_profile = cv2.IMAGE_METADATA_ICCP in metadata_types
```

`has_icc_profile` 只能说明接口返回了 ICC 元数据，不能单独回答 RGB 是否线性；还需用 ICC 色彩管理库解析该 profile 的 TRC。不同 OpenCV 版本和图像编解码器支持的元数据也可能不同。若需要检查 PNG 的 `gAMA` / `sRGB` 块，需用能读取这些块的 PNG 元数据工具；若信息不存在，就必须依据来源约定，而不是猜一个 gamma。

若已知输入就是普通 sRGB，手动线性化后再做光学计算。以下示例假定输入为 8 位 sRGB；其它位深要用其实际满量程归一化：

```python
import cv2
import numpy as np

bgr8 = cv2.imread("photo.jpg", cv2.IMREAD_COLOR)
if bgr8 is None:
    raise OSError("无法读取图片")

encoded_bgr = bgr8.astype(np.float32) / 255.0
linear_bgr = np.where(
    encoded_bgr <= 0.04045,
    encoded_bgr / 12.92,
    ((encoded_bgr + 0.055) / 1.055) ** 2.4,
)
linear_rgb = linear_bgr[..., ::-1]
M_sRGB = np.array([
    [0.412391, 0.357584, 0.180481],
    [0.212639, 0.715169, 0.072192],
    [0.019331, 0.119195, 0.950532],
], dtype=np.float32)
xyz = linear_rgb @ M_sRGB.T
```

这里的逆 sRGB 函数是基于“输入确实为 sRGB”的前提，不是从数值中自动检测出来的。OpenCV 的矩阵型 `BGR2XYZ` 转换也不应被当成 ICC 色彩管理器：在当前 OpenCV 4.12.0 中，直接把 8 位灰值 128 转成 XYZ，$Y$ 仍约为 $128/255=0.502$；若该值实际是 sRGB 编码，其线性值应先解码到约 $0.214$。所以在需要物理 XYZ 时，应先按已知的源传递函数线性化，再乘对应的线性 RGB → XYZ 矩阵。

**线性 RGB 能不能直接转 XYZ？可以，但先要保证它真的是线性 RGB**

线性 sRGB 与 XYZ 之间是矩阵关系，不需要在矩阵中再塞一次 gamma。对于已编码的 sRGB 图片，正确顺序是：

$$
\mathrm{sRGB\ 编码值}
\xrightarrow{\text{逆 sRGB 传递函数}}
\mathrm{线性\ sRGB}
\xrightarrow{\text{线性 sRGB}\to XYZ}
XYZ
$$

若 $RGB$ 已经是线性光，确实可以直接使用 5.5.3 的矩阵得到 XYZ。反向显示时则依目标设备进行：

$$
XYZ
\xrightarrow{\text{白点 / ICC 转换及色域映射}}
\mathrm{目标设备线性 RGB}
\xrightarrow{\text{目标编码函数}}
\mathrm{显示设备码值}
\xrightarrow{\text{设备 EOTF}}
\mathrm{屏幕实际出光}
$$

若源与目标白点不同，还要做白点适应；若 XYZ 超出设备色域，还要先做色域映射。最后一步的码值究竟采用 sRGB、Display P3、PQ 还是设备专用曲线，由输出目标决定，而不是一律“再做一次 gamma 2.2”。

**显示器自己的 gamma / EOTF 曲线是什么**

把单个显示通道的输入码值记为 $V\in[0,1]$，屏幕的亮度输出可以粗略写成：

$$
L(V)=L_{\mathrm{black}}+
\bigl(L_{\mathrm{white}}-L_{\mathrm{black}}\bigr)F_{\mathrm{dev}}(V),
\qquad
F_{\mathrm{dev}}(V)\approx V^{\gamma_{\mathrm{dev}}}
$$

- $V$：送到显示设备的归一化通道码值，不一定等于图片文件中的原始码值。
- $L(V)$：该通道实际产生的亮度，单位通常为 $\mathrm{cd/m^2}$。
- $L_{\mathrm{black}}$、$L_{\mathrm{white}}$：设备黑位和白位亮度。
- $F_{\mathrm{dev}}$：设备实际的归一化电光响应；纯幂律只是简化近似。
- $\gamma_{\mathrm{dev}}$：用纯幂律拟合时的指数；常见 SDR 显示链路约为 2.2，参考观看条件和视频标准可能不同。

在纯幂律的理想模型里，若 $l$ 是扣除黑位并归一化后的目标线性亮度，编码端用 $V=l^{1/\gamma_{\mathrm{dev}}}$，显示端再用 $F_{\mathrm{dev}}(V)=V^{\gamma_{\mathrm{dev}}}$，两者组合后得到 $l$。这就是“编码端和显示端互相补偿”的意思。实际 sRGB 使用 6.2.2 的分段曲线，显示器响应也不一定是纯幂律；色彩管理和校准负责把实际设备拉到目标，而不是让用户对图片随手做两次 gamma。

真实显示器并非理想的 $V^\gamma$：黑位不为零，各通道曲线可能略有差异，低亮度可能有不同斜率；手机的局部调光、自动亮度、HDR 色调映射和“鲜艳”模式也会改动最终输出。因此专业显示流程会**测量设备响应、校准设备并建立显示器 ICC profile**：

- **校准（calibration）**：用显示器设置或显卡 LUT 把设备调整到目标白点、亮度和传递曲线。
- **特性描述 / profile（characterization）**：记录校准后设备的色域、白点和通道 TRC，供色彩管理软件转换。
- **色彩管理**：应用读取源图的 ICC（或按约定假设 sRGB），把颜色转换到显示器 profile；转换可能经过 XYZ / ICC PCS，也可能由 LUT 实现。

校准与 profile 不是同一个动作；profile 也不意味着每个应用都会使用它。色彩管理应用通常读取源 profile，并结合当前显示器 profile 输出；未进行色彩管理的应用可能直接把 sRGB 码值交给显示器，或假定显示器就是 sRGB。现代电脑和手机系统通常提供显示器校准 / 色彩管理链路，但具体到应用、外接显示器、HDR 与厂商显示模式，处理并不完全相同。

可以把典型 SDR 查看过程概括为：

```mermaid
flowchart LR
    FILE["文件 RGB 编码值<br/>例如 sRGB + 可选 ICC"] --> APP["图像软件<br/>读取 profile 或按约定假设"]
    APP --> SRC["源传递函数解码<br/>得到线性值 / 工作空间"]
    SRC --> CMM["色彩管理<br/>源色域 → 显示器色域"]
    CMM --> OUT["输出码值 / 校准 LUT"]
    OUT --> EOTF["显示器 EOTF<br/>设备曲线"]
    EOTF --> LIGHT["面板发出实际光"]
```

这是解释原理的模型；真实软件可能把矩阵、曲线和 LUT 合并，也可能由操作系统合成器或显示器硬件完成其中几步。最终人眼接收到的是**屏幕发出的物理光**，不是“线性 RGB 数字”或“gamma 编码数字”。在普通图片软件中，文件通常以带传递函数的编码值保存；软件在需要时解码到工作空间，预览时再映射到显示器，导出时按目标 profile 编码并尽可能写入配置文件。模糊、合成和光照等物理运算宜在线性光上进行；观感类调色则可能在非线性或感知空间进行，具体取决于软件和操作。

#### 6.2.4 物理解释

- 图片编码曲线与显示器 EOTF 是链路两端的不同函数：前者把线性光编码成码值，后者把设备码值变成实际出光；色彩管理负责在源与目标设备不一致时做转换。
- 人眼对亮度的感受不是线性的，非线性编码也能更有效地分配有限的码值；但 sRGB 并不是简单按人眼主观敏感度推导出的唯一“感知曲线”。
- 对 8 位图像而言，编码可以避免线性量化把大量码值浪费在过亮区域；暗部细节是否保留还受位深、噪声、压缩、显示黑位和编码曲线共同影响。

#### 6.2.5 为什么这条曲线决定了很多图像处理的“坑”

| 要做的事 | 在编码值上做 | 在线性光上做 |
|---|---|---|
| 两张图各占 50% 混合 | 混完变暗 | 正确 |
| 模糊 / 缩放 / 抗锯齿 | 边缘发暗、发灰 | 正确 |
| 光照、透明度合成、3D 渲染 | 亮度错误 | 正确 |
| 对比度、锐化、直方图拉伸 | **编码值空间通常更好** | 不一定更符合观感 |

最后一行的“例外”很重要：对比度类操作本来就是面向人眼观感的，所以很多软件在编码空间做；而**物理意义明确的操作（混合、模糊、光照）必须线性化**。判断标准是：这个操作描述的是“光”还是“看”？

#### 6.2.6 使用范围

- 网页图像
- 标准显示器
- 大多数图像软件默认颜色空间
- 跨平台图像一致性的重要基础

> 范围上要注意两点：sRGB 色域比 Adobe RGB、Display P3 小，专业照片和手机 HDR 图片常常不是 sRGB；而且 sRGB 三角形只覆盖 CIE 1931 xy 色度图上约三分之一的光谱轨迹所围面积（按 xy 坐标算约 33%，按 u'v' 坐标算约 36%，不同资料口径略有差异），所以“用 sRGB 看图颜色不够艳”是空间本身的限制，不是设备坏了。

---

## 7. 设备层：CMY 与 CMYK

### 7.1 CMY

若 RGB 归一化值为 $R,G,B \in [0,1]$，则：

$$
C = 1-R,
\quad
M = 1-G,
\quad
Y = 1-B
$$

逐项含义：

- $C,M,Y$：青（Cyan）、品红（Magenta）、黄（Yellow）三种油墨的相对浓度，0 表示“不上墨”，1 表示“满墨”
- $R,G,B$：对应的线性 RGB 通道，取值 0–1
- $1 - \cdot$：取补——RGB 里“红最多”就意味着“青最少”，因为青墨恰好吸收红光

> 这个 $C=1-R$ 是**理想化**的互补关系，只在教科书模型和“假设油墨完全理想”时成立。真实油墨吸收谱很宽、会互相污染，所以实际印刷要通过 ICC profile 或印刷色标来换算，不能直接用 1 减。

### 7.2 物理意义

CMY 代表“吸收某些波长”而不是“发出某些波长”：

- 白纸反射光
- 油墨吸收一部分波长
- 视觉上剩余的光决定颜色

### 7.3 CMYK

真正的印刷中，加上黑色 $K$ 是必要的，因为：

- 单独用 CMY 很难得到稳定黑色：三者都在 100% 附近时，稍微一点浓度偏差就会“发脏”（偏棕/偏紫）
- 需要大量墨水，成本高：等于用三倍墨铺一个黑面
- 叠了三层湿墨后干燥慢、易蹭脏，还容易发生套印不准（色彩边缘出现彩边）
- 纯黑墨（K）浓度高、边缘锐利，适合小字和线条

**一个常见的“三原色全覆盖”换算**（这是很多教材用的简单版）：

$$
K = \min(C,M,Y)
$$

然后去除黑色分量：

$$
C' = \frac{C-K}{1-K},\quad
M' = \frac{M-K}{1-K},\quad
Y' = \frac{Y-K}{1-K}
$$

得到：

$$
(C',M',Y',K)
$$

逐项含义：

- $K$：黑色分量，取三通道最小值——三种墨最浓的那一份就是“公共的暗部”，交给黑墨来承担
- $1-K$：剩下的“还能用彩色墨表达”的比例
- $C',M',Y'$：去掉公共黑之后，各彩色墨在自身刻度上的相对值
- 分母 $1-K$ 的意义：不要把颜色重复扣减两次；$K=1$ 时无定义，此时 $C'=M'=Y'=0$

**但真实的 CMYK 不是这样算的。** 同一个颜色可以由很多组 $(C,M,Y,K)$ 印出来（例如一个中灰可以用“浅的 CMY + 少量 K”，也可以“深的 CMY + 较多 K”），这叫 **GCR/UCR 与黑色生成策略**，由印刷厂和 ICC profile 决定。所以：

- **RGB→CMYK 不是一个一一对应的数学变换**；
- 在 PS/PDF 里看到同一个颜色，转成 CMYK 后 K 的比例可能完全不同；
- 印刷前要用**软打样**确认实际效果，而不是只看屏幕上转换后的样子。

### 7.3.1 为什么油墨叠在纸上会变暗

理想减色法在理想油墨下应满足**透射率（或反射率）相乘**：每种油墨只吸收一个通道，所以最终反射是三块互不重叠的叠加（对应加色法的三个基色），即 $C=1-R,\ M=1-G,\ Y=1-B$ 严格成立。但真实油墨并不是只吸收某个窄波段：青墨会同时吸收一部分蓝和绿，品红也会吸收一部分蓝和红。结果就是**每个通道都被多扣了一点**，叠加三种墨后整体偏暗、偏脏。这就是为什么印刷色彩需要“网点增大补偿”“墨量限制”“UCR/GCR”——都是为了对抗这个“互相污染”。

### 7.4 使用范围

- 书籍、报纸、包装
- 印刷厂输出
- PDF 的印刷色彩表达

### 7.5 数学本质

CMY/CMYK 是“基于吸收模型”的颜色描述，真正对应的是印刷材料与反射过程，而不是屏幕发光过程。

---

## 8. 设备层：Gray

### 8.1 定义

灰度值是单通道：

$$
I \in [0,1] \text{ 或 } [0,255]
$$

### 8.2 数学含义

灰度仅保留亮度，不保留颜色信息。

最常见的“彩色转灰度”是 BT.601 的 luma 系数：

$$
I = 0.299R' + 0.587G' + 0.114B'
$$

逐项含义：

- $I$：灰度编码值（0–255 或 0–1）
- $R',G',B'$：**伽马编码后**的通道值（也就是文件里的 0–255）
- $0.299/0.587/0.114$：BT.601 定义的 luma 权重，绿最大、蓝最小，因为人眼对绿最敏感

三个要澄清的点：

1. **这是 luma 加权，不是物理亮度**。系数来自 BT.601 的 $Y'$，作用于伽马编码值；若要在物理意义上算亮度，应把 $R',G',B'$ 先线性化，再用 Rec.709 系数 $0.2126/0.7152/0.0722$（见 1.8.2 节）。
2. **OpenCV 的 `cv2.cvtColor(img, COLOR_BGR2GRAY)` 用的就是这组 0.299/0.587/0.114**（在编码值上加权），所以它转出的灰度是“像视频的亮”，不是“光强”。
3. 对大多数**找特征**的任务（边缘、OCR、阈值），用哪组权重差别很小；对**需要物理准确**的任务（光度学、HDR、颜色测量），必须区分。

**另一个直觉例子**：纯绿的 luma 约 $0.587 \times 255 \approx 150$，纯红的约 76，纯蓝的约 29——一张“红绿蓝三色条纹”照片转成灰度后，绿条最亮、蓝条几乎全黑。这也解释了为什么夜间模式压低蓝光后画面会略变暗（蓝只占 luma 的 11%）。

### 8.3 使用范围

- OCR
- 二值化
- 边缘检测
- 轮廓提取
- 低复杂度图像处理
- 灰度直方图、模板匹配、光流等只关心“明暗结构”的算法

### 8.4 优缺点

优点：

- 简单、轻量
- 更适合很多视觉任务：数据量降到 1/3、算法设计简单、很多经典算子（Sobel、Canny、Otsu）本来就是为单通道定义的
- 避开了彩色图像里“同一物体在不同光线下 RGB 值差很多”的问题

缺点：

- 丢失颜色语义
- 不能表达彩色特征
- 不同颜色可能得到相同的灰度（等亮度异色，isoluminant），此时灰度图“看不见”那个物体——例如红色字和绿色字亮度相近时，转灰度后差别很小

> 一个实用技巧：如果目标物体和背景在灰度上接近、只在颜色上不同，**不要转灰度**，而是用 Lab 的 $a^*$ 或 HSV 的 $S$ 通道单独看——这往往能直接分开。

---

## 9. 视觉层：HSI / HSV / HSL

### 9.1 HSI

HSI 由：

- $H$：色相
- $S$：饱和度
- $I$：亮度

定义中：

$$
I = \frac{R+G+B}{3}
$$

$$
S = 1 - \frac{3\min(R,G,B)}{R+G+B}
$$

逐项含义：

- $I$：强度（intensity），三通道的算术平均，取值 0–1
- $S$：饱和度，通道最小值越小（越不灰）越饱和；$R=G=B$ 时 $S=0$
- $\min(R,G,B)$：三通道中最暗的那个，代表“混入的灰成分”

色相 $H$ 由 RGB 的角度关系决定（推导自 HSI 在 RGB 立方体上对主对角线的投影）：

$$
\theta = \cos^{-1}\left(\frac{\frac{1}{2}[(R-G)+(R-B)]}{\sqrt{(R-G)^2+(R-B)(G-B)}}\right)
$$

并按判定式设置：

$$
H =
\begin{cases}
\theta, & B \le G \\
360^\circ - \theta, & B > G
\end{cases}
$$

逐项含义：

- $\theta$：由余弦定理算出的夹角，$0^\circ$–$180^\circ$
- $(R-G)$、$(R-B)$：当前颜色相对红色的偏移；红偏向绿/蓝时夹角变化
- 分母是两向量长度的乘积，保证以 $R$ 轴为基准的余弦在 $[-1,1]$
- 当 $R=G=B$ 时分子分母都趋于 0，$H$ 无定义（灰色没有色相），实现中通常置 0
- 判定 $B>G$ 时取 $360^\circ-\theta$：把色相从“红到蓝”的半圆折到另一半，使色相沿红→黄→绿→青→蓝→品连续覆盖 0–360°

> 还有两个常见补充：若 $R=G=B$，$S=0$；若 $I=0$，$S$ 也定义为 0。

### 9.2 HSV / HSL

- HSV：Hue-Saturation-Value
- HSL：Hue-Saturation-Lightness

两者都用“角度 + 半径 + 高度”的思路描述颜色，直观强、易用于调色。但**“高度”那根轴不一样**：

| | HSV 的 V | HSL 的 L |
|---|---|---|
| 定义 | $\max(R,G,B)$ | $(\max+\min)/2$ |
| 纯色（如纯红） | V = 1 | L = 0.5 |
| 白色 | V = 1（和纯色一样高） | L = 1 |
| 黑色 | V = 0 | L = 0 |
| 几何形状 | 倒立的圆锥（顶点为黑） | 双圆锥（顶点黑、底点白，赤道最饱和） |

**直观理解**：

- **HSV** 像一管颜料：V 决定这管颜料本身多“浓”（明暗），S 决定加了多少白（变浅）。
- **HSL** 像从灰色往外一层层刷色：L = 0 全黑、L = 0.5 最鲜艳、L = 1 全白。

**“颜色变淡”在两者里原因不同**：HSV 里颜色变淡是 S 降低（V 不变）；HSL 里颜色变淡可能是 S 降低，也可能只是 L 偏离 0.5。所以从截图取色时看到“淡了”，要分清是**加了白**（HSV 的 S 变小）还是**接近白/黑**（HSL 的 L 偏向两端）。

### 9.2.1 什么时候该用哪个

- **要找“颜色相近的像素”**（肤色、交通灯、植物）：用 HSV 的 H 范围阈值，S 排除灰色，V 排除过暗/过亮
- **要“调节色相/饱和度而不破坏明度关系”**：用 LCh 而不是 HSL/HSV（HSL 的 L 和 HSV 的 V 都不是感知明度）
- **要做颜色空间变换的中间层**：HSV/HSL/HSI 都不感知均匀，不要用来算色差

> 注意：OpenCV 的 HSV 范围是 **H∈[0,180], S,V∈[0,255]**（8 位），不是 [0,360]/[0,255]。这是 HSV 阈值代码最常见的错误来源。

### 9.3 使用范围

- 颜色选择器
- 图像分割
- 交互设计
- 颜色阈值处理

### 9.4 优缺点

优点：

- 非常符合人类直觉
- 易于操作

缺点：

- 不是严格的色彩管理空间
- 不适于精确数学计算和色差测量

---

## 10. 视觉层：Lab

### 10.1 定义

CIELAB 定义为：

$$
L^* = 116f(Y/Y_n)-16
$$

$$
a^* = 500(f(X/X_n)-f(Y/Y_n))
$$

$$
b^* = 200(f(Y/Y_n)-f(Z/Z_n))
$$

其中：

$$
f(t)=
\begin{cases}
 t^{1/3}, & t > \delta^3 \\
 \frac{\kappa t + 16}{116}, & t \le \delta^3
\end{cases}
$$

以 $\delta = 6/29$, $\kappa = 903.3$ 为标准常数。

逐项含义：

- $L^*$：明度，0（黑）到 100（参考白），**注意是带星的符号**，与 YCbCr 的 $Y$、HSI 的 $I$ 区分开
- $a^*$：红–绿轴，正值偏红、负值偏绿
- $b^*$：黄–蓝轴，正值偏黄、负值偏蓝
- $X,Y,Z$：待转换颜色的三刺激值；$X_n,Y_n,Z_n$：**参考白**（白点）的三刺激值，例如 D65
- $Y/Y_n$：颜色亮度相对于白的比例，这就是“lightness 相对白”的来源
- $f(t)$：立方根压缩，让“数值差 ≈ 感觉差”；暗端 $(t \le \delta^3 \approx 0.008856)$ 改用直线，避免立方根在 0 附近斜率无穷大
- 标准常数：$\delta = 6/29 \approx 0.2069$，其平方 $\delta^2 = (6/29)^2 \approx 0.0428$，$\delta^3 = (6/29)^3 \approx 0.008856$（常写作 $0.008856$）
- $\kappa = 903.3 = 24389/27$，而 $\frac{\kappa}{116}\approx 7.787 = 841/108$：与线性段系数配套，保证暗端直线与立方根在分界点 $t=\delta^3$ 处**斜率连续**；函数值连续则来自 $+16$ 这个常数
- 等价的常见写法：$f(t) = \frac{1}{3}\left(\frac{29}{6}\right)^2 t + \frac{4}{29}$（$t\le\delta^3$），与正文给出的写法是同一个式子（$7.787 \approx \frac13 (29/6)^2$，$\frac{16}{116}=\frac{4}{29}$）
- 推导：$116 \cdot \frac{\kappa t + 16}{116} - 16 = \kappa t$，所以 $L^*$ 的暗端近似就是 $903.3\,Y/Y_n$；在 $t=1$ 处 $L^*=100$，在 $t=0$ 处 $L^*=0$

> **为什么是立方根**：Stevens 幂律测出亮度（brightness）的感知指数约 1/3（见 1.8.3），立方根是它的工程化近似。更准确地说，CIE 采用了“明度与亮度的立方根成正比”的经验规律，而不是从幂律推导出来的。

**反向换算**（Lab → XYZ）也常用：先由 $L^*$ 反解 $f_Y$，由 $a^*,b^*$ 得到 $f_X,f_Y,f_Z$，再判断每个 $f$ 是否大于 $\delta$，大于取立方、否则取线性，最后乘回 $X_n,Y_n,Z_n$。

### 10.2 物理/视觉意义

- $L^*$ 表示明度
- $a^*$ 表示红绿轴
- $b^*$ 表示黄蓝轴

它比 RGB 更贴近人类感知，能够更自然地衡量颜色差异。

### 10.3 色差公式

CIE 1976 色差（$\Delta E$ 中的 $E$ 来自德语 Empfindung“感觉”，中文称“色差”）：

$$
\Delta E_{ab} = \sqrt{(\Delta L^*)^2 + (\Delta a^*)^2 + (\Delta b^*)^2}
$$

逐项含义：

- $\Delta E_{ab}$：两色的总色差；文献常把“$\Delta E_{ab}\lesssim1$ 刚可察觉、约 2–3 可辨、5 以上明显不同”当作粗略经验参考，但这些阈值是工程约定，随观察条件和行业而异
- $\Delta L^*$：明度差
- $\Delta a^*$：红绿方向差
- $\Delta b^*$：黄蓝方向差
- 开平方：三维欧氏距离；Lab 之所以叫“感知均匀”，就是让这个距离近似对应人眼“感觉的距离”

**但欧氏距离并不理想**：在蓝色区域和暗部，同样的 $\Delta E_{ab}$ 人眼会觉得差得更多。所以后来又有了 CIEDE2000（$\Delta E_{00}$，考虑明度/彩度/色相各自加权和非线性修正），印刷、纺织等行业多改用它。**做比较时要说清楚用的是哪种 ΔE**：$\Delta E_{ab}$、$\Delta E_{94}$、$\Delta E_{00}$ 数值能差几倍。

### 10.4 使用范围

- 色差分析
- 颜色校正
- 图像压缩质量评价
- 印刷颜色控制

---

## 11. 视觉层：Luv 与 LCh

### 11.1 Luv

Luv 是另一种 CIE 感知空间，强调“亮度 + 色度”的分离。它与 Lab 最大的区别在**色度的组织方式**：

- **Lab** 的 $a^*,b^*$ 是直角坐标，色度差异较均匀地分布在“红绿—黄蓝”平面上；
- **Luv** 的色度用的是 **$u',v'$（基于 xy 色度图的投影）**，更直接地对应人眼对“白光附近差异”的敏感程度，更适合评价**光源和显示器**的颜色差异。

记法：**Lab 面向“表面色”（反射、印刷），Luv 面向“光源色”（屏幕、灯）**——这是行业里常用的实用区分。

### 11.2 LCh

将 Lab 变为极坐标形式：

$$
C^* = \sqrt{a^{*2}+b^{*2}}
$$

$$
H = \arctan2(b^*, a^*)
$$

其中：

- $C^*$ 表示彩度（chroma），即离中性轴的距离，越大越鲜艳
- $H$ 表示色相角（hue angle），单位是度
- $a^*, b^*$：Lab 的两个对立色轴
- $\arctan2(y, x)$：工程上常用的四象限反正切，返回 $(-\pi, \pi]$，保证 $a^*=0$ 时也能正确处理

> 符号：公式习惯写作 $h_{ab}$，如 $h_{ab} = 26.5^\circ$。LCh 相比 Lab 的价值在于：**“只改色相不改鲜艳度”**在 LCh 里是“只改 $H$”、而**“只改鲜艳度不改色相”**是“只改 $C^*$”；在 Lab 里改一个参数通常两个都会变。所以调色面板常用 LCh。

### 11.2.1 一眼看懂三者关系

```mermaid
graph LR
    XYZ["XYZ<br/>三刺激值"] -->|"立方根压缩"| Lab["Lab<br/>直角坐标：L*, a*, b*"]
    XYZ -->|"另一套色度投影"| Luv["Luv<br/>L*, u*, v*"]
    Lab -->|"极坐标变换"| LCh["LCh<br/>L*, C*, H"]
    Luv -->|"极坐标变换"| LChuv["LCh(uv)<br/>L*, C*, h_uv"]
    Lab -->|"色差"| DE["ΔE_ab / ΔE_00"]
```

> 注意有两套 LCh：**基于 Lab 的叫 LCh(ab)（CIE 1976）**；**基于 Luv 的叫 LCh(uv)**。日常调色软件里说的 “LCh” 一般指前者。

### 11.3 使用范围

- 色彩设计
- 色相分析
- 视觉研究
- 图像和材料颜色比较

---

## 12. 视觉层：Munsell

### 12.1 定义

Munsell 使用三变量：

$$
(H, V, C)
$$

其中：

- $H$：色相
- $V$：明度（Value）
- $C$：彩度（Chroma）

### 12.2 结构

- 色相按环形顺序排列：红、黄、绿、蓝、紫等
- 明度在 0 到 10 之间
- 彩度表示距离中性轴的程度

### 12.3 数学特点

Munsell 并不是像 RGB 那样的三基色线性系统，而更偏经验型色彩几何结构。其目标是：

- 让颜色在视觉上的“距离感”更接近人眼体验：**每一级 V 的明度感知间隔相同、每一级 C 的彩度感知间隔相同**
- 让色彩命名和样板比较更容易：一个名字如 “5R 4/14” 就唯一确定一种颜色（色相 5R、明度 4、彩度 14）

**它最特殊的一点**：Munsell 的坐标是靠**大量被试的视觉匹配实验**确定刻度位置的，而不是先写公式再套实验——这也是它被 ASTM D1535 采纳、至今仍是涂料/土壤/植物比色标准的原因。它后来被 CIE 数据“重新测量”并近似映射到 Lab，但两者不是严格的公式转换。

### 12.4 使用范围

- 涂料与油墨行业
- 设计和样本库
- 专业色板系统
- 教育与视觉研究

### 12.5 与 Lab 的关系

Munsell 更偏颜色命名和经验感知；Lab 更偏数学精度和色差计算。两者在现代应用中常常互补。

---

## 13. 压缩层：YUV 与 YCbCr

### 13.1 定义

YUV 中：

- $Y$：亮度
- $U,V$：色度

严格说，**YUV 是一个历史名称**（早期模拟彩色电视里由 Y、U、V 信号组成），今天我们见到的 YUV 文件基本都是 **YCbCr**——它的数字版本。下面写的公式是 **BT.601 8 位满范围**的常用形式：

$$
Y = 0.299R' + 0.587G' + 0.114B'
$$

$$
C_b = -0.1687R' - 0.3313G' + 0.5B' + 128
$$

$$
C_r = 0.5R' - 0.4187G' - 0.0813B' + 128
$$

逐项含义：

- $Y$：luma（亮度信号），0–255 满范围；注意它是在**伽马编码值** $R',G',B'$ 上加权，不是物理亮度（见 1.8.2 节）
- $C_b$：蓝色差，$B' - Y$ 的缩放版；$R'=G'=B'$ 时为 0，加 128 后变成中灰 128
- $C_r$：红色差，$R' - Y$ 的缩放版，同样 +128 居中
- $R',G',B'$：0–255 的编码值
- 系数 $0.5$：把色差的取值范围归一，使 $C_b,C_r$ 也落在 0–255
- 系数之和：$0.299+0.587+0.114=1$，$Y$ 与 $R'=G'=B'$ 时相等，所以灰度图在 YCbCr 里 $C_b=C_r=128$

**不同标准系数不同**：

| 标准 | $Y$ 的系数 | 适用 |
|---|---|---|
| BT.601 | 0.299 / 0.587 / 0.114 | SD 视频、JPEG 常见、老摄像机 |
| BT.709 | 0.2126 / 0.7152 / 0.0722 | HD 视频 |
| BT.2020 | 0.2627 / 0.6780 / 0.0593 | UHD、HDR |

**“范围”也有两种**：视频常用有限范围（$Y$ 16–235，色度 16–240），JPEG/全范围用 0–255。**混用就会出现“发灰”或“对比度被压”的经典问题**——这是 FFmpeg 里 `-color_range` 参数、以及手机相机 JPEG “发灰”问题的根源。

### 13.2 数学动机

人眼对亮度比对色度更敏感，因此在压缩时可以降低色度分辨率。具体数字：人眼空间分辨色度的能力大约只有亮度的一半到四分之一，所以色度多降一些分辨率，观感损失很小，但数据量直接减少。这也是“彩色电视能与黑白电视兼容”的历史原因——$Y$ 一通道就够了。

### 13.3 采样方式

常见 JPEG 采样：

- 4:4:4：全色度保留（每个像素都有自己的一套 Y、Cb、Cr）
- 4:2:2：横向压缩一半（每两个横向像素共享一组色度）
- 4:2:0：横向和纵向各压缩一半（2×2 像素块共享一组色度，数据量是 4:4:4 的一半）
- 4:1:1：横向压缩为四分之一（DV 常用）

> 记法：**4:x:y 里 x 表示每 4 个横向像素里有多少组色度采样，y 表示纵向**。所以 4:2:0 实际是“每 2×2 像素共享一组色度”，并不是“纵向为 0”。详见 [YUV 家族与色度子采样](yuv-family-chroma-subsampling.md)。

### 13.4 使用范围

- JPEG
- 视频编码
- 运动图像压缩
- 亮度与色度分离处理
- 肤色检测、颜色空间变换中的中间表示（很多算法在 YCbCr 的 $C_b,C_r$ 平面做肤色分割）

**新人最容易踩的坑**：OpenCV 的 `cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb)` 输出的通道顺序是 **Y、Cr、Cb**（Cb 在后），而 JPEG 数据流里是 **Cb 在前**。对着 JPEG 结构图读 OpenCV 代码时会以为 Cb/Cr 反了。另外，默认 `imread` 拿到的是 JPEG 解码后转好的 BGR，OpenCV 再转 YCrCb 时用的是自己的整数近似公式，与解码器内部原始的 YCbCr 不完全相同（量化截断、色度上采样先后顺序不同）。

---

## 14. 工业层：ICCBased、Separation、DeviceN

工业层不是“新的坐标”，而是**给已有坐标贴标签的机制**：ICCBased 说“照这份 profile 解释这几个数”，Separation / DeviceN 说“这是专色 / 多油墨，不是 CMYK”。它们主要出现在 PDF 和印刷生产流程里，日常图像处理基本用不到，但读 PDF 规范、排查印刷文件时必须认识。

### 14.1 ICCBased

- 使用 ICC profile 定义其颜色行为
- 这是颜色管理中最正式的表示之一
- ICCBased 会指定通道数（1/3/4 或 N），所以**同一个 ICCBased 可能是 Lab 型、RGB 型或 CMYK 型**，不能只看名字

### 14.2 Separation / DeviceN

- Separation 表示**单一专色或单色油墨**（如 Pantone 专色），通常带 tint transform，用来在没有该专色的设备上近似
- DeviceN 表示**任意多色油墨**（常说 N 色，但技术上是任意通道数）
- 常见于高级印刷和品牌专色
- 相关但不属于颜色空间的：**Pattern**（用图案/渐变代替颜色）和 **Shading**（渐变），PDF 中还有专门的对象

### 14.3 在体系里的位置

这三种形式**不产生新坐标，只改变“怎么解释已有坐标”**——它们属于 1.9.3 里说的“容器”族。在 PDF 文件里的具体写法见第 15 章。

---

## 15. PDF 中的颜色空间

PDF 中的颜色模型并不是只有 RGB/CMYK，通常是“文档描述语义”而非只看图像存储。PDF 里的颜色空间分三类，理解这个分类比死记名字更重要：

| 类别 | 含义 | 例子 | 风险 |
|---|---|---|---|
| **设备相关** | “请按输出设备的 RGB/CMYK 解释” | DeviceRGB、DeviceCMYK、DeviceGray | 不同设备显示不同；必须靠 ICC 输出意图兜底 |
| **设备无关/校准** | 自带白点、矩阵或 profile，自己有精确定义 | CalGray、CalRGB、Lab、ICCBased | 正确但复杂，文件更大 |
| **特殊** | 不是直接给颜色值，而是索引/专色/多油墨 | Indexed、Separation、DeviceN | 需要理解底层空间才能正确转换 |

### 15.1 DeviceRGB

- 依赖输出设备的 RGB
- 常见于一般文档显示
- 危险点：如果没有 ICC 输出意图，不同阅读器/打印机会“各显神通”

### 15.2 DeviceCMYK

- 依赖打印设备的 CMYK
- 适合印刷文档
- 危险点：PDF 里 **没有 CalCMYK**；CMYK 的校准只能靠 ICCBased，或用 DeviceCMYK + 输出意图

### 15.3 DeviceGray

- 灰度或黑白设备模型
- **它不是 Lab 的 $L^*$**：DeviceGray 没有线性明度定义，常被当作“线性光”或“sRGB 灰”，不同阅读器处理不一样

### 15.4 CalGray / CalRGB

- 根据白点、gamma 和（CalRGB 的）矩阵定义的校准模型
- 比直接 DeviceRGB 更规范
- CalGray 有白点、gamma 和可选的 BlackPoint；CalRGB 另有 Matrix（3×3，把三通道映射到 XYZ）和可选的 BlackPoint

### 15.5 Lab

- PDF 可以直接存放 Lab 颜色，$L^*$ 0–100，$a^*,b^*$ 各有范围，并带白点
- 用于颜色管理流程中可以“安全中转”的颜色

### 15.6 Indexed

- 适合低色数图像
- 底层可以是任意一个颜色空间（如 Indexed + DeviceRGB），所以是“查表 + 基准空间”的组合
- PDF 规范**禁止** Indexed 的基色空间是另一个 Indexed（也不能是 Pattern）；这是检查 PDF 工具健壮性时常被拿来测试的边界情况

### 15.7 ICCBased

用 ICC profile 解释坐标，属于工业层，详见 14.1。

### 15.8 Separation / DeviceN

专色与多油墨，属于工业层，详见 14.2。

### 15.9 一句话选型

| 文件用途 | 颜色空间 | 说明 |
|---|---|---|
| 屏幕上看的 PDF | DeviceRGB，或 ICCBased sRGB | ICCBased 用于对颜色严格的项目 |
| 要印刷的 PDF | DeviceCMYK（+ 输出意图），或 ICCBased CMYK | 必须有正确的输出意图 |
| 有专色的包装/品牌 | Separation / DeviceN | 专色需带 tint transform |
| 需要一致的颜色中转 | Lab / ICCBased | 作为中间 PCS，避免反复转换丢精度 |

> 排查 PDF 颜色问题的方法：用 `pdfimages`、`mutool info` 或任何能看对象字典的工具，检查 `/ColorSpace` 项；如果是 `/DeviceRGB` 且文件没有 OutputIntent，颜色一致性就只能看运气。

---

## 16. Indexed Color：索引表模型

### 16.1 定义

每个像素不直接存彩色值，而是存索引：

$$
\text{pixel} = i, \quad i \in [0, N-1]
$$

然后由调色板映射：

$$
\text{palette}[i] = (R,G,B)
$$

### 16.2 使用范围

- GIF
- 小型图像
- 低颜色图像
- 图标、简单图表

### 16.3 优点

- 数据量小
- 适合颜色种类少的图像

### 16.4 缺点

- 颜色数有限
- 复杂照片不适合

---

## 17. 颜色空间怎么选？

**先记住一条总原则**：选颜色空间，取决于三件事——**最终输出是什么设备**、**下一步要用它做什么运算**、**是否要跨设备保持一致**。

### 选 RGB 的情况

- 屏幕显示
- 图像处理原始数据
- OpenCV、PIL 等通用图像处理场景

### 选 CMYK 的情况

- 印刷输出
- 图书、包装、出版
- 专业设计稿

### 选 YCbCr 的情况

- JPEG、视频压缩
- 亮度/色度分离
- 灰度与彩色兼容的流水线

### 选 Lab / XYZ 的情况

- 颜色管理
- 色差分析
- 跨设备一致性

### 选 HSI / HSV / HSL 的情况

- 人工调色
- 图像分割
- 颜色筛选

### 选 Munsell 的情况

- 颜色命名
- 色板与样本系统
- 设计与油墨行业
- 需要“人看不看得出区别”的物理样本库（土壤、植物、涂料）

### 新人常见任务速查

| 你想做的事 | 建议用 | 别用 | 原因 |
|---|---|---|---|
| 两张图按比例混合、做透明度 | 先线性化 sRGB 再混合 | 直接混编码值 | 编码值平均会让结果偏暗 |
| 模糊、缩放、抗锯齿 | 线性光 | 编码值 | 边缘会发暗/发灰 |
| 调整亮度/对比度 | 编码空间通常可接受 | — | 面向观感，编码空间反而顺手 |
| 找特定颜色（交通灯、肤色） | HSV / HSI | RGB 阈值 | RGB 三个通道耦合，阈值难写 |
| 比较两种颜色“差多少” | Lab / LCh（ΔE） | RGB 欧氏距离 | RGB 距离与感知不对应 |
| 图像压缩 | YCbCr + 色度子采样 | RGB 直接下采样 | 色度可以少采，亮度不能 |
| 印刷输出 | CMYK（ICC profile） | RGB 直接印 | 加色与减色不兼容 |
| 跨设备配色 | ICC + Lab/PCS | 直接复制 RGB 数值 | 设备 RGB 不算数 |

## 18. 关键结论：颜色空间的统一理解

如果把颜色空间放到统一框架中，最简洁的理解是：

1. 物理层：光谱分布 $S(\lambda)$（第 1、3 章）
2. 生理层：人眼三刺激响应（第 3 章）
3. 标准层：$X,Y,Z$ 三刺激值（第 5 章）
4. 设备层：RGB、CMYK、Gray（线性光或编码值）（第 6–8 章）
5. 视觉层：HSI、HSV、HSL、Lab、LCh、Luv、Munsell（第 9–12 章）
6. 压缩层：YCbCr、YUV（第 13 章）
7. 工业层：ICCBased、Separation、DeviceN（第 14 章）

```mermaid
graph TD
    S["光谱 S(λ)<br/>物理层"] -->|"三刺激积分"| XYZ["XYZ<br/>标准层"]
    XYZ -->|"矩阵 + 传递函数"| RGB["RGB / sRGB<br/>设备层"]
    XYZ -->|"立方根"| Lab["Lab / LCh<br/>视觉层"]
    RGB -->|"线性变换"| YCC["YCbCr<br/>压缩层"]
    RGB -->|"极坐标"| HSV["HSV / HSL / HSI<br/>视觉层"]
    CMYK["CMYK<br/>设备层（吸收）"] -->|"ICC profile"| ICC["ICCBased<br/>工业层"]
    RGB -->|"ICC profile"| ICC
    Lab -->|"ICC PCS"| ICC
```

这张图说明两件事：**所有颜色空间最终都可以经由 XYZ/Lab 互相换算**；而现实中的“转换”之所以会“色不准”，是因为设备色域、传递函数和观察条件不同，**矩阵转换只能保证数学正确，不能保证视觉一致**——视觉一致要交给 ICC 色彩管理。

也就是说，颜色空间的本质在于：

- 选择什么维度表达颜色
- 选择什么数学结构和几何模型来组织颜色
- 选择什么视角来适应设备、视觉、印刷或压缩的需求

---

## 19. 一句话总结

颜色空间不是“颜色的真实本体”，而是“描述颜色的坐标系”。

- RGB 是发光的设备表达
- CMY/CMYK 是吸收和印刷的表达
- XYZ/Lab 是标准化和感知化的表达
- YCbCr 是压缩友好的表达
- HSI/HSV/HSL 是人类直觉的表达
- Munsell 是经验感知的表达

它们各有数学基础、物理出发点和适用范围，构成了整个颜色学的核心体系。

**给新人的最后一句话**：遇到颜色问题，先问三个问题——**这是哪个空间的值？这个值有没有线性化？它描述的是物理光，还是人眼感受？** 大多数“颜色不对”的 bug，都能在这三个问题里找到答案。
