# 内积、互相关、卷积定理与傅里叶变换：连续与离散双版本详解

> **独立知识速查文件**：不依赖、不引用本仓库任何其他文件，也不被其他文件引用。
> 用途：把「内积 / 互相关 / 卷积 / 傅里叶变换 / 卷积定理」这五个彼此纠缠的概念一次讲清；
> **连续版本与离散版本分开推导、分开实现**，最后统一比较它们的联系、相同点与不同点。
>
> **阅读路线**：
> - 只想查公式 → 直接看[附录 A](#附录-a-公式速查)。
> - 想理解四者关系 → 看[第 12 章](#12-统一视角四者都是内积)。
> - 想写代码 → 看各章的「数值实现」小节与[附录 B](#附录-b-代码速查)。
> - 想查常用二维变换对 → 看[4.8 节](#48-常用二维傅里叶变换对12-对)。
> - 想避开常见错误 → 看[第 15 章](#15-常见误区与坑)。
>
> **约定**：全文采用角频率 $\omega$ 的傅里叶变换约定（唯一例外是[4.8 节](#48-常用二维傅里叶变换对12-对)的二维变换对，改用普通频率 $u,v$，该节开头有换算说明）；内积对**第二个**参数取共轭；
> 所有代码均为可直接运行的 NumPy 实现，实测误差记录在[附录 D](#附录-d-数值验证记录)。

> **目录**
>
> **第 0 部分 全局地图**
> - [0. 全局地图](#0-全局地图)
>
> **第一部分 连续版本**
> - [1. 连续内积](#1-连续内积)
> - [2. 连续卷积](#2-连续卷积)
> - [3. 连续互相关](#3-连续互相关)
> - [4. 连续傅里叶变换](#4-连续傅里叶变换)
> - [5. 连续卷积定理](#5-连续卷积定理)
>
> **第二部分 离散版本**
> - [6. 离散内积](#6-离散内积)
> - [7. 离散线性卷积](#7-离散线性卷积)
> - [8. 离散互相关](#8-离散互相关)
> - [9. DTFT 与 DFT](#9-dtft-与-dft)
> - [10. 离散卷积定理](#10-离散卷积定理)
> - [11. 采样定理与连续到离散的桥](#11-采样定理与连续到离散的桥)
>
> **第三部分 关系、相同点与不同点**
> - [12. 统一视角：四者都是内积](#12-统一视角四者都是内积)
> - [13. 相同点](#13-相同点)
> - [14. 不同点](#14-不同点)
> - [15. 常见误区与坑](#15-常见误区与坑)
> - [16. 图像处理中的落地](#16-图像处理中的落地)
> - [17. 结论](#17-结论)
>
> **附录**
> - [A. 公式速查](#附录-a-公式速查)
> - [B. 代码速查](#附录-b-代码速查)
> - [C. 术语中英对照](#附录-c-术语中英对照)
> - [D. 数值验证记录](#附录-d-数值验证记录)

---

# 第 0 部分 全局地图

## 0. 全局地图

### 0.1 五个概念的一句话定义

| 概念 | 一句话 | 输出是什么 |
|---|---|---|
| **内积** | 两个对象的"相似度"或"投影系数" | 一个**标量** |
| **互相关** | 让内积沿位移滑动，看"在哪个位移下最像" | 一条**位移的函数** |
| **卷积** | 把核翻转后滑动加权求和，描述系统对输入的响应 | 一条**时间的函数** |
| **傅里叶变换** | 与复指数基做内积，得到每个频率的成分 | 一条**频率的函数** |
| **卷积定理** | 时域卷积等于频域乘积 | 一条**恒等式** |

一句话串起来：

> **内积**是母概念；**互相关**是"滑动的内积"；**卷积**是"核翻转后的互相关"；
> **傅里叶变换**是"与复指数基的内积"；**卷积定理**是"傅里叶变换把卷积对角化成乘法"。

### 0.2 关系总图

```mermaid
flowchart TD
    IP["内积<br/>Inner Product"]
    CORR["互相关<br/>Cross-Correlation"]
    CONV["卷积<br/>Convolution"]
    FT["傅里叶变换<br/>Fourier Transform"]
    CT["卷积定理<br/>Convolution Theorem"]
    FFT["FFT 快速卷积"]

    IP -->|"沿位移滑动"| CORR
    IP -->|"核翻转后加权求和"| CONV
    IP -->|"投影到复指数基"| FT
    CORR -->|"翻转核"| CONV
    CONV --> CT
    FT --> CT
    CT --> FFT
```

### 0.3 符号约定

| 符号 | 含义 | 出现位置 |
|---|---|---|
| $t,\tau$ | 连续时间 / 连续位移 | 连续版本 |
| $n,m,k$ | 离散下标 | 离散版本 |
| $\omega$ | 角频率，单位 rad/s | 连续傅里叶变换 |
| $f$ | 普通频率，单位 Hz，$\omega=2\pi f$ | 连续傅里叶变换替代写法 |
| $\Omega$ | 离散角频率，单位 rad/sample | DTFT |
| $\overline{z}$ | 复数 $z$ 的共轭 | 全文 |
| $\hat f$ | $f$ 的傅里叶变换 | 全文 |
| $*$ | 卷积 | 全文 |
| $\star$ | 互相关 | 全文 |
| $\circledast$ | 循环卷积 | 离散版本 |
| $\delta$ | 狄拉克冲激（连续）/ 克罗内克 delta（离散） | 全文 |
| $\mathrm{DFT}\{\cdot\}$ | 离散傅里叶变换算子 | 离散版本 |
| $\mathcal{F}\{\cdot\}$ | 连续傅里叶变换算子 | 连续版本 |

### 0.4 连续与离散的对照骨架

先给出全局对照，后面每一章再逐项展开：

| 环节 | 连续版本 | 离散版本 |
|---|---|---|
| 内积 | $\displaystyle\int f(t)\overline{g(t)}\,dt$ | $\displaystyle\sum_n x[n]\overline{y[n]}$ |
| 卷积 | $\displaystyle\int f(\tau)g(t-\tau)\,d\tau$ | $\displaystyle\sum_m x[m]h[n-m]$ |
| 互相关 | $\displaystyle\int f(t+\tau)\overline{g(t)}\,dt$ | $\displaystyle\sum_n x[n+k]\overline{y[n]}$ |
| 傅里叶变换 | $\displaystyle\hat f(\omega)=\int f(t)e^{-i\omega t}dt$ | $\displaystyle X[k]=\sum_{n=0}^{N-1}x[n]e^{-i2\pi kn/N}$ |
| 卷积定理 | $\widehat{f*g}=\hat f\cdot\hat g$ | $\mathrm{DFT}\{x\circledast h\}=X[k]H[k]$ |
| 采样定理 | $X_s(\omega)=\dfrac{1}{T}\displaystyle\sum_k X(\omega-k\omega_s)$ | $N>2$（每周期至少 2 个样本） |
| 计算方式 | 解析积分 / 数值积分 | 直接求和 / FFT |

---

# 第一部分 连续版本

> **本部分路线**：内积（1）→ 卷积（2）→ 互相关（3）→ 傅里叶变换（4）→ 卷积定理（5）。
> 每一章都按「定义 → 性质 → 几何/物理意义 → 数值实现 → 常见坑」组织。

## 1. 连续内积

### 1.1 定义

$$
\langle f,g\rangle=\int_{-\infty}^{\infty}f(t)\,\overline{g(t)}\,dt
$$

- $f,g$：定义在实轴上的复值函数，$f,g:\mathbb{R}\to\mathbb{C}$。
- $t$：连续自变量（时间或空间坐标）。
- $\overline{g(t)}$：$g(t)$ 的复共轭；当 $f,g$ 都是实值函数时可省略。
- $\int_{-\infty}^{\infty}$：全实轴上的积分（工程上按黎曼积分理解即可，严格定义用勒贝格积分）。
- 整体含义：把两个函数逐点相乘（其中一个取共轭）后积分，得到一个**复数标量**，衡量二者的相似程度。

实值情形退化为：

$$
\langle f,g\rangle=\int_{-\infty}^{\infty}f(t)g(t)\,dt
$$

**共轭放在哪一边？** 两种约定都常见：

- 本文（数学 / 物理常用）：对**第二个**参数取共轭，于是对第一变元线性、对第二变元共轭线性。
- 部分工程教材：对**第一个**参数取共轭，于是对第一变元共轭线性、对第二变元线性。

两种约定只差一个复共轭，**正交性**（$\langle f,g\rangle=0$）、**范数**、**Cauchy–Schwarz 不等式**都不受影响。混用两本书的公式时，先确认共轭在哪一边。

### 1.2 性质

| 性质 | 表达式 | 说明 |
|---|---|---|
| 共轭对称 | $\langle f,g\rangle=\overline{\langle g,f\rangle}$ | 交换次序要取共轭 |
| 第一变元线性 | $\langle \alpha f+\beta h,g\rangle=\alpha\langle f,g\rangle+\beta\langle h,g\rangle$ | 复系数可直接提出 |
| 第二变元共轭线性 | $\langle f,\alpha g+\beta h\rangle=\overline{\alpha}\langle f,g\rangle+\overline{\beta}\langle f,h\rangle$ | 系数要取共轭 |
| 正定性 | $\langle f,f\rangle=\int\lvert f(t)\rvert^2dt\ge 0$，等号仅当 $f=0$ | 诱导出范数 |
| 范数 | $\lVert f\rVert=\sqrt{\langle f,f\rangle}$ | $L^2$ 范数 |
| Cauchy–Schwarz | $\lvert\langle f,g\rangle\rvert\le\lVert f\rVert\,\lVert g\rVert$ | 相似度的上界 |
| 三角不等式 | $\lVert f+g\rVert\le\lVert f\rVert+\lVert g\rVert$ | 范数公理 |
| 正交 | $\langle f,g\rangle=0\iff f\perp g$ | 勾股定理成立 |

**逐项解释**：

- $\alpha,\beta$：任意复常数。
- $h$：第三个同空间的函数。
- $\lVert f\rVert$：由内积诱导的范数，物理上常对应"能量"的平方根。
- Cauchy–Schwarz 的等号成立当且仅当 $f$ 与 $g$ 线性相关。

### 1.3 几何解释：夹角与投影

$$
\cos\theta=\frac{\langle f,g\rangle}{\lVert f\rVert\,\lVert g\rVert}
$$

- $\theta$：两个函数在 $L^2$ 空间中的"夹角"。
- 分子：内积，衡量同向程度。
- 分母：两个范数之积，起归一化作用，使余弦落在 $[-1,1]$。
- 整体含义：把无穷维函数看成向量，内积就是欧氏点积的连续推广。

$g$ 在 $f$ 方向上的正交投影为：

$$
\mathrm{proj}_f(g)=\frac{\langle g,f\rangle}{\langle f,f\rangle}\,f
$$

- $\mathrm{proj}_f(g)$：$g$ 中"与 $f$ 同方向"的成分。
- 系数 $\langle g,f\rangle/\langle f,f\rangle$：投影长度（带符号）。
- 残差 $g-\mathrm{proj}_f(g)$ 与 $f$ 正交，这就是最小二乘的几何本质。

### 1.4 函数空间视角

所有满足 $\lVert f\rVert<\infty$ 的函数构成希尔伯特空间 $L^2(\mathbb{R})$。给定一组正交基 $\{e_k\}$（$\langle e_j,e_k\rangle=\delta_{jk}$），任意 $f$ 可展开为：

$$
f=\sum_k\langle f,e_k\rangle\,e_k
$$

- $e_k$：第 $k$ 个正交基函数。
- $\langle f,e_k\rangle$：$f$ 在该基上的坐标（傅里叶系数）。
- 整体含义：**"求坐标"就是做内积**。傅里叶变换不过是把基选成了复指数 $e^{i\omega t}$。

### 1.5 内积与傅里叶变换：变换就是内积

$$
\hat f(\omega)=\langle f,e^{i\omega t}\rangle=\int_{-\infty}^{\infty}f(t)e^{-i\omega t}\,dt
$$

- $\hat f(\omega)$：$f$ 在频率 $\omega$ 处的复振幅。
- $e^{i\omega t}$：频率为 $\omega$ 的复指数基函数。
- 内积中的共轭使 $e^{i\omega t}$ 变成 $e^{-i\omega t}$，这正是傅里叶变换核的来源。
- 整体含义：**傅里叶变换 = 信号与每个频率复指数基的内积**；内积越大，该频率成分越强。

Parseval（Plancherel）恒等式：

$$
\langle f,g\rangle=\frac{1}{2\pi}\langle\hat f,\hat g\rangle
$$

- 左边：时域内积。
- 右边：频域内积除以 $2\pi$，这个因子来自 $\omega$ 约定（若用普通频率 $f$ 则没有因子）。
- 整体含义：傅里叶变换是**酉变换**（差一个常数），保持内积与能量不变。

### 1.6 数值实现

```python
import numpy as np

def cont_inner(f, g, a, b, n=20001):
    """连续内积 <f,g> = ∫_a^b f(t) conj(g(t)) dt 的梯形法近似。"""
    t = np.linspace(a, b, n)
    return np.trapezoid(f(t) * np.conj(g(t)), t)
```

- `np.linspace(a, b, n)`：在 $[a,b]$ 上取 $n$ 个等距节点，步长 $\Delta t=(b-a)/(n-1)$。
- `np.trapezoid`：复合梯形公式，误差 $O(\Delta t^2)$；NumPy 2.0 起替代旧的 `np.trapz`。
- `np.conj`：对第二个函数取共轭，与本文约定一致。

**验证**：取 $f(t)=e^{-t^2/2}$，解析值 $\langle f,f\rangle=\int e^{-t^2}dt=\sqrt{\pi}$。

```python
gauss = lambda x: np.exp(-x ** 2 / 2)
v = cont_inner(gauss, gauss, -12, 12)
print(v, np.sqrt(np.pi))   # 1.772453850906 1.772453850906
```

实测误差 $2.2\times10^{-16}$，达到双精度极限。

### 1.7 常见坑

1. **共轭方向搞反**：$\langle f,g\rangle$ 与 $\langle g,f\rangle$ 互为共轭，实信号时看不出差别，复信号（如解析信号、频域数据）会出错。
2. **积分区间截断**：高斯、指数衰减在 $[-12,12]$ 外已可忽略；但 $\mathrm{sinc}$、常数函数不能随意截断，否则结果随区间振荡。
3. **把内积当逐点乘积**：内积输出标量，逐点乘积输出函数。
4. **忽略可积性**：常数函数、$1/t$ 不属于 $L^2$，内积可能发散；工程上要用加窗或广义函数处理。
5. **数值积分精度**：振荡被积函数（如 $f(t)e^{-i\omega t}$ 在高频处）需要每个周期至少 8–10 个采样点，否则梯形法严重失真。

---

## 2. 连续卷积

### 2.1 定义

$$
(f*g)(t)=\int_{-\infty}^{\infty}f(\tau)\,g(t-\tau)\,d\tau
$$

- $f$：输入信号（或图像）。
- $g$：核函数 / 冲激响应 / 滤波器。
- $\tau$：积分变量，遍历输入的定义域。
- $t-\tau$：输出时刻 $t$ 对应的"输入年龄"。
- 整体含义：把 $g$ **翻转**（$\tau\to-\tau$）再**平移** $t$，与 $f$ 逐点相乘后积分。

等价的换元写法（令 $u=t-\tau$）：

$$
(f*g)(t)=\int_{-\infty}^{\infty}f(t-u)\,g(u)\,du
$$

两种写法完全等价，只是"翻转 $f$"还是"翻转 $g$"的视角不同。

### 2.2 为什么必须翻转

这是初学者最常卡住的地方。三个互补的解释：

**解释一：LTI 系统视角（最本质）**

线性时不变系统对输入 $f$ 的响应为：

$$
y(t)=\int_{-\infty}^{\infty}f(\tau)\,h(t-\tau)\,d\tau
$$

- $h$：系统的冲激响应，即输入为 $\delta(t)$ 时的输出。
- 在时刻 $t$ 观察，输入 $f(\tau)$ 已经经过了 $t-\tau$ 的时间，因此被系统"记住"的权重是 $h(t-\tau)$。
- 随着 $t$ 增大，$h$ 的窗口相对 $f$ 向右滑动；从 $f$ 的角度看，等价于把 $h$ **翻转**后滑动。

**解释二：多项式乘法视角**

两个多项式相乘：

$$
\left(\sum_i a_i z^i\right)\left(\sum_j b_j z^j\right)=\sum_k\left(\sum_{i+j=k}a_i b_j\right)z^k
$$

令 $j=k-i$，内层和就是 $\sum_i a_i b_{k-i}$，即离散卷积。**系数相乘再按指数相加归类**，天然带"翻转"。

**解释三：概率视角**

两个独立随机变量 $X,Y$ 之和的密度：

$$
p_{X+Y}(z)=\int_{-\infty}^{\infty}p_X(x)\,p_Y(z-x)\,dx
$$

要让 $X+Y=z$，当 $X=x$ 时必须有 $Y=z-x$，所以是"翻转后对齐"。

### 2.3 性质

| 性质 | 表达式 | 说明 |
|---|---|---|
| 交换律 | $f*g=g*f$ | 换元即可证明 |
| 结合律 | $(f*g)*h=f*(g*h)$ | 级联系统可合并 |
| 分配律 | $f*(g+h)=f*g+f*h$ | 对加法线性 |
| 冲激恒等 | $f*\delta=f$ | $\delta$ 是卷积单位元 |
| 平移 | $f(t-t_0)*g=(f*g)(t-t_0)$ | 与平移可交换 |
| 尺度 | $f(at)*g(at)=\dfrac{1}{\lvert a\rvert}(f*g)(at)$ | 注意 $1/\lvert a\rvert$ |
| 微分 | $(f*g)'=f'*g=f*g'$ | 卷积与微分可交换 |
| 与常数 | $f*c=c\displaystyle\int f(t)\,dt$ | 常数是"直流" |
| 支撑 | $\mathrm{supp}(f*g)\subseteq\mathrm{supp}(f)+\mathrm{supp}(g)$ | 输出不会比输入"更宽" |

**逐项解释**：

- $t_0$：任意平移量。
- $a$：非零尺度因子。
- $\mathrm{supp}(\cdot)$：函数的支撑集（非零点的闭包）。
- 交换律说明卷积"不关心谁翻转"，但**实现时总有一个要被翻转**。

### 2.4 卷积与内积的精确关系

对实值核 $g$，卷积可以写成内积：

$$
(f*g)(t)=\int f(\tau)\,g(t-\tau)\,d\tau=\langle f,\,g(t-\cdot)\rangle
$$

- $g(t-\cdot)$：把 $g$ 翻转并平移 $t$ 后得到的函数。
- 整体含义：**卷积 = 与"翻转平移后的核"做内积**。

但对复值核，内积会多出一个共轭：

$$
\langle f,\,g(t-\cdot)\rangle=\int f(\tau)\,\overline{g(t-\tau)}\,d\tau=(f*\overline{g})(t)
$$

所以严格地说：

> **卷积是双线性型，不是内积**；只有核为实值时，它才退化为内积。
> 互相关才是"真正的内积"（对第二个参数共轭）。

这个区别在第 12 章还会再强调一次。

### 2.5 数值实现

```python
def cont_conv(f, g, t, a, b, n=20001):
    """连续卷积 (f*g)(t) = ∫_a^b f(tau) g(t - tau) dtau。"""
    tau = np.linspace(a, b, n)
    ftau = f(tau)
    out = np.empty(t.shape, dtype=complex)
    for i, ti in enumerate(t):
        out[i] = np.trapezoid(ftau * g(ti - tau), tau)
    return out
```

- `tau`：积分变量网格。
- `g(ti - tau)`：对每个输出时刻 $t_i$，把核翻转平移后取样。
- 复杂度 $O(N_t\cdot N_\tau)$；连续版本没有 FFT 的"精确"对应，工程上通常先离散化再用 FFT。

### 2.6 两个可手算的例子

**例 1：矩形 $\times$ 矩形 = 三角形**

设 $\mathrm{rect}(t)=1$（$\lvert t\rvert\le 1/2$），否则为 $0$。则：

$$
(\mathrm{rect}*\mathrm{rect})(t)=\max(0,\,1-\lvert t\rvert)
$$

- 几何意义：两个单位宽矩形的重叠长度随位移线性变化，形成三角形。
- 这也是"两个均匀分布之和是三角分布"的连续版本。

**例 2：高斯 $\times$ 高斯 = 更宽的高斯**

$$
e^{-t^2/2}*e^{-t^2/2}=\sqrt{\pi}\,e^{-t^2/4}
$$

- 方差相加：$1+1=2$，所以结果是方差为 $2$ 的高斯（标准差 $\sqrt2$）。
- 高斯是少数"卷积后仍为同族函数"的函数，这也是高斯滤波好用的原因之一。

数值验证（区间 $[-12,12]$，$n=20001$）：

```python
t = np.linspace(-4, 4, 17)
cv = cont_conv(gauss, gauss, t, -12, 12)
analytic = np.sqrt(np.pi) * np.exp(-t ** 2 / 4)
print(np.max(np.abs(cv - analytic)))   # 4.4e-16
```

### 2.7 常见坑

1. **忘记翻转**：直接 $\int f(\tau)g(\tau-t)d\tau$ 算出来的是互相关，不是卷积。
2. **翻转与平移的顺序**：先翻转再平移，还是先平移再翻转，结果差一个符号；写代码时用 $g(t-\tau)$ 最稳妥。
3. **积分区间不够**：核的支撑超出积分区间会截断尾部。
4. **把离散卷积公式直接套连续**：连续是积分，离散是求和，量纲不同（离散少一个 $\Delta t$）。
5. **对称核的错觉**：高斯、矩形、拉普拉斯核都是偶函数，翻转后不变，于是"卷积 = 相关"；换成 Sobel、Gabor 等非对称核就会暴露差别。

---

## 3. 连续互相关

### 3.1 定义

$$
(f\star g)(\tau)=\int_{-\infty}^{\infty}f(t+\tau)\,\overline{g(t)}\,dt
$$

- $f$：参考信号（或被搜索的信号）。
- $g$：模板 / 待比较信号。
- $\tau$：位移（时延），正负均可。
- $f(t+\tau)$：把 $f$ 沿时间轴**左移** $\tau$ 后与 $g$ 对齐。
- $\overline{g(t)}$：对模板取共轭；实信号时可省略。
- 整体含义：在每一个位移 $\tau$ 上，计算"平移后的 $f$"与"$g$"的内积，得到一条**相似度随位移变化的曲线**。

等价的换元写法（令 $t\to t-\tau$）：

$$
(f\star g)(\tau)=\int_{-\infty}^{\infty}f(t)\,\overline{g(t-\tau)}\,dt
$$

**峰值怎么读？** 若 $g(t)=f(t-\tau_0)$（即 $g$ 是 $f$ **延迟** $\tau_0$ 的结果），则：

$$
(f\star g)(\tau)=R_{ff}(\tau+\tau_0)
$$

峰值出现在 $\tau=-\tau_0$。换句话说，峰值位置 $\hat\tau$ 满足：

$$
g(t)\approx f(t+\hat\tau)
$$

即**峰值的相反数才是 $g$ 相对 $f$ 的延迟**。记住这个符号，做配准时不会把方向搞反。

### 3.2 与卷积的关系

定义"翻转共轭"算子：

$$
\tilde g(t)=\overline{g(-t)}
$$

则：

$$
(f\star g)(\tau)=(f*\tilde g)(\tau)
$$

**推导**：令 $s=-t$，则 $dt=-ds$，积分限翻转后：

$$
\int f(t+\tau)\overline{g(t)}\,dt=\int f(\tau-s)\overline{g(-s)}\,ds=\int f(\tau-s)\tilde g(s)\,ds=(f*\tilde g)(\tau)
$$

- $\tilde g$：先把 $g$ 翻转，再取共轭。
- 实信号时 $\tilde g(t)=g(-t)$，就是纯粹的翻转。
- 整体含义：**互相关 = 与"翻转共轭后的模板"做卷积**；反过来，**卷积 = 与"翻转后的模板"做相关**。

这两个方向都常用：

| 想算 | 用另一个算子怎么算 |
|---|---|
| $f\star g$ | $f*\tilde g$，$\tilde g(t)=\overline{g(-t)}$ |
| $f*g$ | $f\star g^{r}$，$g^{r}(t)=g(-t)$（无共轭） |

### 3.3 性质

| 性质 | 表达式 | 说明 |
|---|---|---|
| 不交换 | $f\star g=\overline{g\star f(-\tau)}$ | 交换后要翻转并共轭 |
| 自相关共轭对称 | $R_{ff}(-\tau)=\overline{R_{ff}(\tau)}$ | 实信号时是偶函数 |
| 自相关峰值 | $R_{ff}(0)=\lVert f\rVert^2$ | 零位移最像自己 |
| 自相关上界 | $\lvert R_{ff}(\tau)\rvert\le R_{ff}(0)$ | Cauchy–Schwarz |
| 平移 | $(f(\cdot-t_0)\star g)(\tau)=(f\star g)(\tau-t_0)$ | 参考信号平移，峰值跟着移 |
| 与冲激 | $f\star\delta=f$，$\delta\star f(\tau)=\overline{f(-\tau)}$ | 左右不对称 |
| 共轭 | $\overline{f\star g}=\overline{f}\star\overline{g}$ | 共轭可分配 |
| 有界 | $\lvert(f\star g)(\tau)\rvert\le\lVert f\rVert\lVert g\rVert$ | 归一化后可当相似度 |

**逐项解释**：

- $R_{ff}$：$f$ 的自相关，$R_{ff}(\tau)=(f\star f)(\tau)$。
- $t_0$：参考信号的平移量。
- 不交换性来自"只有第二个参数取共轭"，这是相关与卷积最本质的差别之一。

### 3.4 自相关

$$
R_{ff}(\tau)=\int_{-\infty}^{\infty}f(t+\tau)\,\overline{f(t)}\,dt
$$

- 衡量信号与"自己的延迟版本"有多像。
- 周期信号的自相关仍同周期；白噪声的自相关近似 $\delta$。
- 自相关的傅里叶变换就是功率谱密度（Wiener–Khinchin，见 5.4）。

**归一化自相关**：

$$
\rho_{ff}(\tau)=\frac{R_{ff}(\tau)}{R_{ff}(0)},\qquad \lvert\rho_{ff}(\tau)\rvert\le 1
$$

- $\rho_{ff}(0)=1$：完全自相似。
- $\rho_{ff}(\tau)\approx 0$：延迟 $\tau$ 后几乎不相关。

### 3.5 归一化互相关（NCC）

$$
\rho_{fg}(\tau)=\frac{(f\star g)(\tau)}{\lVert f(\cdot+\tau)\rVert\,\lVert g\rVert}
$$

- 分子：互相关。
- 分母：两个信号在**当前对齐位置**上的范数之积。
- 由 Cauchy–Schwarz，$\lvert\rho_{fg}(\tau)\rvert\le 1$。
- 整体含义：把互相关除以能量，得到与幅度无关的"余弦相似度"，适合光照变化的模板匹配。

对图像块（去掉均值后）就是大家熟悉的 NCC：

$$
\mathrm{NCC}(u,v)=\frac{\displaystyle\sum_{i,j}\left[I(u+i,v+j)-\bar I_{u,v}\right]\left[T(i,j)-\bar T\right]}
{\sqrt{\displaystyle\sum_{i,j}\left[I(u+i,v+j)-\bar I_{u,v}\right]^2}\;\sqrt{\displaystyle\sum_{i,j}\left[T(i,j)-\bar T\right]^2}}
$$

- $I$：待搜索图像。
- $T$：模板。
- $(u,v)$：模板左上角在图像中的位置。
- $\bar I_{u,v}$：当前窗口内图像的均值。
- $\bar T$：模板均值。
- 去均值使 NCC 对**亮度平移**不敏感；除以范数使它对**对比度缩放**不敏感。
- 整体含义：**去均值 + 归一化后的内积**，取值 $[-1,1]$，$1$ 表示完全匹配。

### 3.6 数值实现

```python
def cont_corr(f, g, tau, a, b, n=20001):
    """连续互相关 (f ⋆ g)(tau) = ∫_a^b f(t + tau) conj(g(t)) dt。"""
    t = np.linspace(a, b, n)
    gt = np.conj(g(t))
    out = np.empty(tau.shape, dtype=complex)
    for i, ti in enumerate(tau):
        out[i] = np.trapezoid(f(t + ti) * gt, t)
    return out
```

- `f(t + ti)`：对每个位移 $t_i$，把参考信号左移后取样。
- `gt`：模板共轭只需算一次，避免重复。
- 复杂度 $O(N_\tau\cdot N_t)$。

**验证相关定理**（见 5.3）：取 $f(t)=e^{-t^2/2}$，$g(t)=e^{-(t-0.3)^2/1.5}$，在 $\omega\in\{0,0.7,1.5,2.5\}$ 上比较两边：

```python
t = np.linspace(-8, 8, 801)
R = cont_corr(f, g, t, -12, 12).real
R_hat = np.trapezoid(R[None, :] * np.exp(-1j * np.outer(w2, t)), t, axis=1)
rhs = cont_fourier(f, w2, -12, 12) * np.conj(cont_fourier(g, w2, -12, 12))
print(np.max(np.abs(R_hat - rhs)))   # 1.7e-8
```

误差 $1.7\times10^{-8}$，主要来自对 $R(\tau)$ 再做一次数值积分。

### 3.7 常见坑

1. **以为相关可交换**：$f\star g\neq g\star f$，只有自相关才有共轭对称性。
2. **忘记共轭**：复信号（如解析信号、频域复数）必须共轭，否则相关定理不成立。
3. **峰值符号读反**：峰值位置是"$-$(延迟)"，做互相关配准时务必先做一个小实验确认方向。
4. **归一化分母用错**：NCC 要减均值再除范数；只除范数不减均值，对亮度变化仍然敏感。
5. **把相关当卷积**：OpenCV 的 `filter2D`、`matchTemplate` 的 `TM_CCORR` 默认算的是**相关**，不是卷积。
6. **边界处理**：相关在边界处需要补零、镜像或截断，不同选择会改变峰值附近的值。

---

## 4. 连续傅里叶变换

### 4.1 定义与逆变换

**正变换**：

$$
\hat f(\omega)=\mathcal{F}\{f\}(\omega)=\int_{-\infty}^{\infty}f(t)\,e^{-i\omega t}\,dt
$$

- $f(t)$：时域（或空域）信号。
- $\omega$：角频率，单位 rad/s。
- $e^{-i\omega t}$：频率为 $\omega$ 的复指数探针。
- $\hat f(\omega)$：复数，模表示该频率的幅度，辐角表示相位。
- 整体含义：把信号投影到每个频率的复指数基上。

**逆变换**：

$$
f(t)=\mathcal{F}^{-1}\{\hat f\}(t)=\frac{1}{2\pi}\int_{-\infty}^{\infty}\hat f(\omega)\,e^{i\omega t}\,d\omega
$$

- $\dfrac{1}{2\pi}$：$\omega$ 约定带来的归一化因子。
- 整体含义：把各频率成分按复振幅加权求和，重构原信号。

**普通频率写法**（$\omega=2\pi f$）：

$$
\hat f(f)=\int f(t)e^{-i2\pi ft}\,dt,\qquad f(t)=\int\hat f(f)e^{i2\pi ft}\,df
$$

此时正逆变换都**没有** $2\pi$ 因子，频谱的横轴单位是 Hz。

### 4.2 存在条件

| 条件 | 结论 |
|---|---|
| $f\in L^1$（绝对可积） | $\hat f$ 存在、连续、有界，且 $\lvert\hat f(\omega)\rvert\to0$（黎曼–勒贝格引理） |
| $f\in L^2$（有限能量） | 通过 Plancherel 延拓定义，$\mathcal{F}$ 是酉算子 |
| 广义函数（$\delta$、$1$、$e^{i\omega_0 t}$） | 在 tempered distribution 意义下存在，频谱含 $\delta$ |
| 周期信号 | 用傅里叶**级数**而不是变换；频谱是离散谱线 |

工程上遇到的信号几乎都能在某一意义下处理；真正需要小心的是"既不绝对可积也不有限能量"的函数。

### 4.3 性质表

以下均设 $f,g$ 的傅里叶变换存在，$a\neq0$：

| 性质 | 时域 | 频域 |
|---|---|---|
| 线性 | $\alpha f(t)+\beta g(t)$ | $\alpha\hat f(\omega)+\beta\hat g(\omega)$ |
| 时移 | $f(t-t_0)$ | $e^{-i\omega t_0}\hat f(\omega)$ |
| 频移 | $e^{i\omega_0 t}f(t)$ | $\hat f(\omega-\omega_0)$ |
| 尺度 | $f(at)$ | $\dfrac{1}{\lvert a\rvert}\hat f\!\left(\dfrac{\omega}{a}\right)$ |
| 共轭 | $\overline{f(t)}$ | $\overline{\hat f(-\omega)}$ |
| 反转 | $f(-t)$ | $\hat f(-\omega)$ |
| $n$ 阶微分 | $f^{(n)}(t)$ | $(i\omega)^n\hat f(\omega)$ |
| 乘 $t$ | $t\,f(t)$ | $i\dfrac{d}{d\omega}\hat f(\omega)$ |
| 卷积 | $(f*g)(t)$ | $\hat f(\omega)\hat g(\omega)$ |
| 乘积 | $f(t)g(t)$ | $\dfrac{1}{2\pi}(\hat f*\hat g)(\omega)$ |
| 相关 | $(f\star g)(\tau)$ | $\hat f(\omega)\overline{\hat g(\omega)}$ |
| Parseval | $\displaystyle\int f\overline{g}\,dt$ | $\dfrac{1}{2\pi}\displaystyle\int\hat f\overline{\hat g}\,d\omega$ |
| 能量 | $\displaystyle\int\lvert f\rvert^2dt$ | $\dfrac{1}{2\pi}\displaystyle\int\lvert\hat f\rvert^2d\omega$ |

**逐项解释**：

- $t_0$：时移量；时域平移只改变相位，不改变幅度谱。
- $\omega_0$：频移量；时域乘复指数等价于频谱整体搬移。
- $a$：尺度因子；时域压缩（$a>1$）对应频域展宽。
- $(i\omega)^n$：微分算子在对角化后的"特征值"。
- 卷积行与乘积行互为对偶，差一个 $2\pi$，这是 $\omega$ 约定的直接结果。

### 4.4 常用变换对

约定 $\mathrm{sinc}(x)=\dfrac{\sin x}{x}$（**非归一化**），$\mathrm{rect}(t)=1$（$\lvert t\rvert\le1/2$），$\Lambda(t)=\max(0,1-\lvert t\rvert)$。注意第 4.8 节与第 11 章改用**归一化**形式 $\mathrm{sinc}(x)=\dfrac{\sin(\pi x)}{\pi x}$，两者相差一个 $\pi$，跨章引用时务必核对：

| $f(t)$ | $\hat f(\omega)$ | 说明 |
|---|---|---|
| $\delta(t)$ | $1$ | 冲激含所有频率，幅度相同 |
| $1$ | $2\pi\delta(\omega)$ | 直流只在 $\omega=0$ |
| $e^{i\omega_0 t}$ | $2\pi\delta(\omega-\omega_0)$ | 单频 |
| $\cos(\omega_0 t)$ | $\pi\left[\delta(\omega-\omega_0)+\delta(\omega+\omega_0)\right]$ | 一对共轭谱线 |
| $\sin(\omega_0 t)$ | $\dfrac{\pi}{i}\left[\delta(\omega-\omega_0)-\delta(\omega+\omega_0)\right]$ | 注意虚数因子 |
| $\mathrm{rect}(t)$ | $\mathrm{sinc}\!\left(\dfrac{\omega}{2}\right)$ | 矩形 ↔ sinc |
| $\Lambda(t)$ | $\mathrm{sinc}^2\!\left(\dfrac{\omega}{2}\right)$ | 三角 ↔ sinc² |
| $e^{-t^2/2}$ | $\sqrt{2\pi}\,e^{-\omega^2/2}$ | 高斯 ↔ 高斯 |
| $e^{-at}u(t)$，$a>0$ | $\dfrac{1}{a+i\omega}$ | 单边指数 |
| $t\,e^{-at}u(t)$，$a>0$ | $\dfrac{1}{(a+i\omega)^2}$ | 二阶极点 |
| $u(t)$ | $\pi\delta(\omega)+\dfrac{1}{i\omega}$ | 阶跃（广义函数） |

- $u(t)$：单位阶跃。
- 高斯行说明"高斯在傅里叶变换下保持形状"，这是它成为理想平滑核的原因之一。
- 矩形行说明"时域越窄，频域越宽"，即不确定性原理的雏形。

### 4.5 数值实现

```python
def cont_fourier(f, omega, a, b, n=20001):
    """连续傅里叶变换 F(w) = ∫_a^b f(t) exp(-j w t) dt。"""
    t = np.linspace(a, b, n)
    ft = f(t)
    kernel = np.exp(-1j * np.outer(omega, t))
    return np.trapezoid(ft[None, :] * kernel, t, axis=1)
```

- `np.outer(omega, t)`：构造 $N_\omega\times N_t$ 的相位矩阵，一次性算出所有频率。
- `axis=1`：沿时间轴积分，保留频率轴。
- 复杂度 $O(N_\omega N_t)$，内存也是 $O(N_\omega N_t)$；频率点多时要分块。
- 这是**数值积分**，不是 FFT；它不要求等间隔频率，也不要求信号周期。

**验证**：$f(t)=e^{-t^2/2}$ 的解析变换是 $\sqrt{2\pi}e^{-\omega^2/2}$：

```python
w = np.array([0.0, 0.5, 1.0, 2.0, 3.0])
F = cont_fourier(gauss, w, -12, 12)
F_analytic = np.sqrt(2 * np.pi) * np.exp(-w ** 2 / 2)
print(np.max(np.abs(F - F_analytic)))   # 2.8e-16
```

### 4.6 从连续到离散：先采样，再 FFT

工程上不会真的做上面的数值积分，而是：

1. 以采样间隔 $T$ 采样：$x[n]=f(nT)$。
2. 截断为 $N$ 点。
3. 做 DFT / FFT。

这条链条的严格关系见第 11 章。这里先记住结论：

$$
X[k]\approx\frac{1}{T}\,\hat f(\omega_k),\qquad \omega_k=\frac{2\pi k}{NT}
$$

- $T$：采样间隔。
- $N$：采样点数。
- $\omega_k$：第 $k$ 个频点。
- 差一个 $1/T$ 因子，以及截断、混叠、泄漏带来的误差。

### 4.7 常见坑

1. **归一化因子放错位置**：正变换乘 $1/N$ 还是逆变换乘 $1/N$，不同库不同；NumPy 是逆变换乘 $1/N$。
2. **角频率与普通频率混用**：$\omega$ 约定下逆变换有 $1/(2\pi)$，$f$ 约定下没有；公式对不上时先查这一点。
3. **截断导致泄漏**：有限区间相当于乘矩形窗，频域被 sinc 卷积，谱线"拖尾"。
4. **高频振荡积分不准**：固定网格下，$\omega$ 越大，被积函数振荡越快，梯形法误差越大；要么加密网格，要么用 FFT。
5. **实信号频谱共轭对称**：$X[(-k)\bmod N]=\overline{X[k]}$，画图时只需看一半，但计算时不能只存一半就做逆变换。
6. **把 CFT 当 DFT**：CFT 的频谱连续非周期，DFT 的频谱离散周期；两者的横轴含义完全不同。

### 4.8 常用二维傅里叶变换对（12 对）

4.1–4.4 用的是角频率 $\omega$ 的一维约定。图像处理里更常用**二维、普通频率**的约定：把 $x,y$ 当空域坐标，把 $u,v$ 当**空间频率**（每单位长度上的周期数，单位如 cycles/pixel 或 lp/mm）。

**正变换与逆变换**：

$$
\mathcal{F}\{g\}(u,v)=\iint_{-\infty}^{\infty} g(x,y)\,e^{-i2\pi(ux+vy)}\,dx\,dy
$$

$$
\mathcal{F}^{-1}\{G\}(x,y)=\iint_{-\infty}^{\infty} G(u,v)\,e^{+i2\pi(ux+vy)}\,du\,dv
$$

- $g(x,y)$：空域二维函数（图像）。
- $G(u,v)=\mathcal{F}\{g\}(u,v)$：频域二维函数（频谱）。
- $x,y$：空域坐标，两个方向取同一单位。
- $u,v$：与 $x,y$ 对应的空间频率，单位是「1/长度」。
- $i$：虚数单位。
- $e^{-i2\pi(ux+vy)}$：频率为 $(u,v)$ 的二维复指数基。它**可分**：$e^{-i2\pi ux}\cdot e^{-i2\pi vy}$。
- 整体含义：把图像投影到每个「方向 + 疏密」的二维条纹基上。
- 与 4.1 的区别：这里正逆变换**都没有** $2\pi$ 因子，它被吸进了 $2\pi u$。换算关系是 $\mathcal{F}\{g\}(u,v)=\hat g(2\pi u,\,2\pi v)$，其中 $\hat g$ 是 4.1 那种角频率约定下的变换。

**读表前先统一几个符号**：

- $\delta(x,y)$：二维 Dirac 冲激，$\iint\delta(x,y)\,dx\,dy=1$，筛分性质 $\iint g(x,y)\delta(x-a,y-b)\,dx\,dy=g(a,b)$。
- $\mathrm{box}_1(x,y)$：边长 1、中心在原点的方形指示函数，$\lvert x\rvert\le\tfrac12$ 且 $\lvert y\rvert\le\tfrac12$ 时为 $1$，否则为 $0$。它等于 $\mathrm{rect}(x)\,\mathrm{rect}(y)$。
- $\sum_i\sum_j\delta(x-i,y-j)$：周期为 $1$ 的二维冲激梳（Dirac comb）。
- $f**g$：二维连续卷积，$(f**g)(x,y)=\iint f(\xi,\eta)\,g(x-\xi,y-\eta)\,d\xi\,d\eta$。
- $\mathrm{sinc}$：本表用**归一化**形式 $\mathrm{sinc}(u)=\dfrac{\sin\pi u}{\pi u}$（与 4.4 的非归一化 $\sin x/x$ 不同，见 4.4 的约定说明）。

| # | 空域 $g(x,y)$ | 频域 $\mathcal{F}\{g\}(u,v)$ | 名称与要点 |
|---|---|---|---|
| 1 | $g(x,y)$ | $\displaystyle\iint g(x,y)\,e^{-i2\pi(ux+vy)}\,dx\,dy$ | 正变换的定义 |
| 2 | $\displaystyle\iint G(u,v)\,e^{+i2\pi(ux+vy)}\,du\,dv$ | $G(u,v)$ | 逆变换的定义：核取共轭、方向相反 |
| 3 | $\delta(x,y)$ | $1$ | 冲激：全频带等幅同相 |
| 4 | $\dfrac{\partial f}{\partial x}(x,y)$ | $i2\pi u\,\mathcal{F}\{f\}(u,v)$ | 空域微分 = 频域乘 $i2\pi u$ |
| 5 | $\tfrac12\delta(x+a,y)+\tfrac12\delta(x-a,y)$ | $\cos(2\pi au)$ | 一对对称冲激 = 余弦条纹 |
| 6 | $e^{-\pi(x^2+y^2)}$ | $e^{-\pi(u^2+v^2)}$ | 高斯自对偶，形状不变 |
| 7 | $\mathrm{box}_1(x,y)$ | $\dfrac{\sin\pi u}{\pi u}\cdot\dfrac{\sin\pi v}{\pi v}$ | 方框 = 二维 sinc，可分 |
| 8 | $f(ax,by)$ | $\dfrac{1}{\lvert ab\rvert}\,\mathcal{F}\{f\}\!\left(\dfrac{u}{a},\dfrac{v}{b}\right)$ | 尺度：空域压缩 = 频域展宽 |
| 9 | $\sum_i\sum_j\delta(x-i,y-j)$ | $\sum_i\sum_j\delta(u-i,v-j)$ | 冲激梳自对偶 |
| 10 | $(f**g)(x,y)$ | $\mathcal{F}\{f\}(u,v)\,\mathcal{F}\{g\}(u,v)$ | 卷积定理 |
| 11 | $f(x-a,y-b)$ | $e^{-i2\pi(au+bv)}\,\mathcal{F}\{f\}(u,v)$ | 平移 = 线性相位斜坡 |
| 12 | $f(x\cos\theta-y\sin\theta,\ x\sin\theta+y\cos\theta)$ | $\mathcal{F}\{f\}(u\cos\theta-v\sin\theta,\ u\sin\theta+v\cos\theta)$ | 旋转：转图像 = 同向转频谱 |

- $a,b$：非零尺度因子，$a\neq0$、$b\neq0$。
- $\theta$：旋转角，逆时针为正。
- $f$：任意满足 4.2 存在条件的二维函数；$g$ 同理。
- 第 2 行说的是：对 $G$ 做逆变换得到 $h(x,y)$，再对 $h$ 做正变换又回到 $G$——正逆变换互逆，这就是「定义」本身。

**关于常数因子（务必核对）**：有些教材把上表写成 $\sin u/u$、$u\,\mathcal{F}\{f\}$ 这种「省略常数」的形式，因为它们的频率变量已经吸收了 $\pi$ 或 $2\pi$。按本节 $e^{-i2\pi(ux+vy)}$ 的约定逐项核对：

- **方框行**：$\displaystyle\int_{-1/2}^{1/2}e^{-i2\pi ux}dx=\frac{\sin\pi u}{\pi u}$，即归一化 sinc。若写成 $\dfrac{\sin u}{u}$，必须把频率变量理解成 $\pi u$。
- **微分行**：$\mathcal{F}\{\partial f/\partial x\}=i2\pi u\cdot\mathcal{F}\{f\}$，常数 $i2\pi$ 不能丢。换成角频率 $\omega=2\pi u$ 就是 $i\omega\,\hat f$，与 4.3 性质表的 $(i\omega)^n$ 一致。
- **尺度行**：$1/\lvert ab\rvert$ 的绝对值不能丢，否则 $a<0$ 时整体符号会错。
- 这与 4.7 第 2 条（角频率与普通频率混用）是同一个坑。

**怎么读这张表**：

1. **第 1、2 行是定义**，其余 10 行都是它的推论，全部可由定义直接积分验证（见本节末尾的数值核对）。
2. **可分性**：第 6、7 行的二维变换对等于两个一维变换对相乘。图像处理里的核大多可分（高斯、方框、Sobel），所以二维卷积能拆成两次一维卷积，复杂度从 $O(K^2)$ 降到 $O(2K)$。
3. **三种自对偶形态**：第 3 行（δ，最集中）、第 6 行（高斯，最平滑）、第 9 行（冲激梳，周期性最强）在变换下形状不变，只是尺度换位。它们分别对应「点」「团」「周期阵列」三种最典型的图像结构。
4. **频域的两类独立操作**：第 4 行作用在**幅度**上（$\lvert u\rvert$ 加权，越陡越亮），第 11 行作用在**相位**上（$u$ 线性加权，只改位置）。图像的锐化与配准就分别落在这两者上。
5. **几何变换的对称性**：第 8、12 行说明「空域做的几何变换，在频域做同样的几何变换」（尺度要取倒数并补 $1/\lvert ab\rvert$）。这是旋转不变描述子、频域配准、多尺度分析的基础。

**与本文其他章节的对应**：

| 表中行 | 对应章节 | 图像处理中的用途 |
|---|---|---|
| 1、2 | 4.1、本节 | 一切频域分析的出发点 |
| 3 | 5.1、16.6 | 点扩散函数、冲激响应、反卷积 |
| 4 | 4.3 微分行 | 拉普拉斯锐化、梯度边缘检测 |
| 5 | 4.4 余弦行、16.5 | 周期性纹理、条纹噪声 |
| 6 | 4.4 高斯行、16.1 | 高斯平滑、尺度空间 |
| 7 | 4.4 矩形行、16.2 | 均值滤波、理想低通 |
| 8 | 4.3 尺度行 | 图像金字塔、多尺度分析 |
| 9 | 11.2、11.8 | 采样、混叠、摩尔纹 |
| 10 | 第 5 章、第 10 章 | FFT 快速卷积、频域滤波 |
| 11 | 4.3 时移行、16.4 | 相位相关配准、亚像素平移 |
| 12 | — | 旋转不变匹配 |

**数值核对（第 6、7 行）**：

第 7 行在离散域精确对应的是 Dirichlet 核，而不是 sinc；方框足够大时两者才趋于一致。这正好演示「连续 ↔ 离散」的差别：

```python
N, M = 512, 8                               # 离散方框共 L = 2M+1 = 17 点
n = (np.arange(N) + N // 2) % N - N // 2    # 以中心为原点
box = (np.abs(n) <= M).astype(float)
G = np.fft.fftshift(np.fft.fft2(np.outer(box, box)))
u = np.fft.fftshift(np.fft.fftfreq(N))      # cycles/pixel
L = 2 * M + 1
d = np.sin(np.pi * u * L) / np.sin(np.pi * u)   # Dirichlet 核
d[u == 0] = L
print(np.max(np.abs(G - np.outer(d, d))))   # 1.1e-13
```

- `np.outer(box, box)`：二维方框 = 两个一维方框的外积，这就是第 2 条说的可分性。
- `np.outer(d, d)`：二维理论谱同样是两个一维核的外积。
- 误差 $1.1\times10^{-13}$ 是浮点舍入，不是模型误差。
- 当 $L$ 较大时 $\dfrac{\sin\pi uL}{\sin\pi u}\approx L\,\mathrm{sinc}(Lu)$，就回到第 7 行的连续形式。

第 6 行（高斯自对偶）用梯形法对连续积分核对，误差 $1.1\times10^{-16}$：

```python
x = np.linspace(-8, 8, 20001)
uv = np.array([0.0, 0.3, 0.7, 1.0, 1.5])
K = np.exp(-1j * 2 * np.pi * np.outer(uv, x))
G1 = np.trapezoid(np.exp(-np.pi * x**2)[None, :] * K, x, axis=1)
print(np.max(np.abs(G1 - np.exp(-np.pi * uv**2))))   # 1.1e-16
```

---

## 5. 连续卷积定理

### 5.1 时域卷积定理

$$
\boxed{\;\widehat{f*g}(\omega)=\hat f(\omega)\,\hat g(\omega)\;}
$$

- $\widehat{f*g}$：卷积结果的傅里叶变换。
- $\hat f,\hat g$：两个原函数的傅里叶变换。
- 整体含义：**时域卷积 = 频域逐点相乘**。这是 FFT 快速卷积、频域滤波、系统串联的全部理论基础。

**证明**（Fubini 交换积分次序）：

$$
\begin{aligned}
\widehat{f*g}(\omega)
&=\int_{-\infty}^{\infty}\left(\int_{-\infty}^{\infty}f(\tau)g(t-\tau)\,d\tau\right)e^{-i\omega t}\,dt\\
&=\int_{-\infty}^{\infty}f(\tau)\left(\int_{-\infty}^{\infty}g(t-\tau)e^{-i\omega t}\,dt\right)d\tau\\
&=\int_{-\infty}^{\infty}f(\tau)\,e^{-i\omega\tau}\left(\int_{-\infty}^{\infty}g(u)e^{-i\omega u}\,du\right)d\tau\\
&=\left(\int_{-\infty}^{\infty}f(\tau)e^{-i\omega\tau}\,d\tau\right)\left(\int_{-\infty}^{\infty}g(u)e^{-i\omega u}\,du\right)\\
&=\hat f(\omega)\,\hat g(\omega)
\end{aligned}
$$

- 第二行：把与 $t$ 无关的 $f(\tau)$ 提到内层积分外。
- 第三行：令 $u=t-\tau$，则 $e^{-i\omega t}=e^{-i\omega(u+\tau)}$，拆成两个因子的乘积。
- 第四行：两个积分分别只含 $\tau$ 和 $u$，完全分离。

### 5.2 频域卷积定理

$$
\boxed{\;\widehat{f\cdot g}(\omega)=\frac{1}{2\pi}\left(\hat f*\hat g\right)(\omega)\;}
$$

- $f\cdot g$：时域逐点相乘。
- $\hat f*\hat g$：频域卷积。
- $\dfrac{1}{2\pi}$：$\omega$ 约定的产物；若用普通频率 $f$，则没有这个因子。
- 整体含义：**时域相乘 = 频域卷积**，与时域卷积定理互为对偶。

**证明**（把 $f$ 写成逆变换）：

$$
\begin{aligned}
\widehat{fg}(\omega)
&=\int_{-\infty}^{\infty}f(t)g(t)e^{-i\omega t}\,dt\\
&=\int_{-\infty}^{\infty}\left(\frac{1}{2\pi}\int_{-\infty}^{\infty}\hat f(\eta)e^{i\eta t}\,d\eta\right)g(t)e^{-i\omega t}\,dt\\
&=\frac{1}{2\pi}\int_{-\infty}^{\infty}\hat f(\eta)\left(\int_{-\infty}^{\infty}g(t)e^{-i(\omega-\eta)t}\,dt\right)d\eta\\
&=\frac{1}{2\pi}\int_{-\infty}^{\infty}\hat f(\eta)\,\hat g(\omega-\eta)\,d\eta\\
&=\frac{1}{2\pi}\left(\hat f*\hat g\right)(\omega)
\end{aligned}
$$

- $\eta$：频域的积分变量。
- 第三行到第四行：内层积分正是 $\hat g(\omega-\eta)$。
- 最后一行：按卷积定义识别出 $\hat f*\hat g$。

### 5.3 相关定理

$$
\boxed{\;\widehat{f\star g}(\omega)=\hat f(\omega)\,\overline{\hat g(\omega)}\;}
$$

- $\widehat{f\star g}$：互相关的傅里叶变换。
- $\overline{\hat g}$：模板频谱的共轭。
- 整体含义：**时域相关 = 频域乘积再对模板取共轭**。这是相位相关、匹配滤波、白化滤波的核心公式。

**证明**：

$$
\begin{aligned}
\widehat{f\star g}(\omega)
&=\int_{-\infty}^{\infty}\left(\int_{-\infty}^{\infty}f(t+\tau)\overline{g(t)}\,dt\right)e^{-i\omega\tau}\,d\tau\\
&=\int_{-\infty}^{\infty}\overline{g(t)}\left(\int_{-\infty}^{\infty}f(t+\tau)e^{-i\omega\tau}\,d\tau\right)dt\\
&=\int_{-\infty}^{\infty}\overline{g(t)}\,e^{i\omega t}\left(\int_{-\infty}^{\infty}f(u)e^{-i\omega u}\,du\right)dt\\
&=\hat f(\omega)\int_{-\infty}^{\infty}\overline{g(t)}\,e^{i\omega t}\,dt\\
&=\hat f(\omega)\,\overline{\hat g(\omega)}
\end{aligned}
$$

- 第三行：令 $u=t+\tau$，则 $\tau=u-t$，$e^{-i\omega\tau}=e^{-i\omega(u-t)}=e^{-i\omega u}e^{i\omega t}$。
- 第五行：$\int\overline{g(t)}e^{i\omega t}dt=\overline{\int g(t)e^{-i\omega t}dt}=\overline{\hat g(\omega)}$。

### 5.4 自相关与功率谱（Wiener–Khinchin）

在相关定理中令 $g=f$：

$$
\widehat{R_{ff}}(\omega)=\hat f(\omega)\,\overline{\hat f(\omega)}=\left\lvert\hat f(\omega)\right\rvert^2
$$

- $R_{ff}(\tau)$：自相关函数。
- $\lvert\hat f(\omega)\rvert^2$：能量谱密度（功率谱密度）。
- 整体含义：**自相关与功率谱是一对傅里叶变换**。
- 推论：自相关的形状只取决于幅度谱，与相位无关；反过来，仅凭功率谱无法恢复相位（相位检索问题的根源）。

对随机信号，把 $R_{ff}$ 换成统计自相关 $R_{xx}(\tau)=E[x(t+\tau)\overline{x(t)}]$，结论同样成立（在功率谱意义下）。

### 5.5 特征函数视角：卷积定理为什么必须成立

设 $T_h$ 是"与 $h$ 卷积"的线性算子：

$$
(T_h f)(t)=(h*f)(t)
$$

把复指数 $e^{i\omega t}$ 代进去：

$$
(T_h e^{i\omega t})(t)=\int_{-\infty}^{\infty}h(\tau)e^{i\omega(t-\tau)}\,d\tau=e^{i\omega t}\int_{-\infty}^{\infty}h(\tau)e^{-i\omega\tau}\,d\tau=\hat h(\omega)\,e^{i\omega t}
$$

- $e^{i\omega t}$：卷积算子的**特征函数**。
- $\hat h(\omega)$：对应的**特征值**。
- 整体含义：复指数是卷积算子的特征函数，傅里叶变换就是把信号拆成这些特征函数的线性组合。

一旦换成特征基，算子就变成"逐点乘特征值"：

$$
f=\frac{1}{2\pi}\int\hat f(\omega)e^{i\omega t}d\omega
\quad\Longrightarrow\quad
T_h f=\frac{1}{2\pi}\int\hat h(\omega)\hat f(\omega)e^{i\omega t}d\omega
$$

这就是卷积定理的深层原因：**傅里叶变换对角化了卷积算子**。离散情形完全平行：循环卷积由循环矩阵表示，DFT 基向量就是循环矩阵的特征向量，特征值就是 $H[k]$。

### 5.6 交换图

```mermaid
flowchart LR
    subgraph TDOM["时域"]
        F["f(t)"] --> CONV["(f * g)(t)"]
        G["g(t)"] --> CONV
        CORR["(f ⋆ g)(τ)"]
    end
    subgraph FDOM["频域"]
        FH["F(ω)"] --> PROD["F(ω) · G(ω)"]
        GH["G(ω)"] --> PROD
        PRODC["F(ω) · conj(G(ω))"]
    end
    F -.->|"FT"| FH
    G -.->|"FT"| GH
    CONV -.->|"FT"| PROD
    CORR -.->|"FT"| PRODC
```

- 实线：时域内的运算。
- 虚线：傅里叶变换。
- 图的含义：**先在时域做卷积/相关，再变换到频域**，与**先变换到频域、再做乘法**，结果相同（差归一化因子）。

### 5.7 四条定理的统一表

| 定理 | 时域 | 频域 |
|---|---|---|
| 时域卷积 | $(f*g)(t)$ | $\hat f(\omega)\hat g(\omega)$ |
| 频域卷积 | $f(t)g(t)$ | $\dfrac{1}{2\pi}(\hat f*\hat g)(\omega)$ |
| 互相关 | $(f\star g)(\tau)$ | $\hat f(\omega)\overline{\hat g(\omega)}$ |
| 自相关 | $R_{ff}(\tau)$ | $\left\lvert\hat f(\omega)\right\rvert^2$ |

### 5.8 归一化约定变化表

同一个定理，换一种傅里叶约定就换一个常数。三种常见约定：

| 约定 | 正变换 | 逆变换 | 时域卷积定理 | 频域卷积定理 |
|---|---|---|---|---|
| 角频率 $\omega$（本文） | $\displaystyle\int f e^{-i\omega t}dt$ | $\dfrac{1}{2\pi}\displaystyle\int\hat f e^{i\omega t}d\omega$ | $\widehat{f*g}=\hat f\hat g$ | $\widehat{fg}=\dfrac{1}{2\pi}\hat f*\hat g$ |
| 普通频率 $f$ | $\displaystyle\int f e^{-i2\pi ft}dt$ | $\displaystyle\int\hat f e^{i2\pi ft}df$ | $\widehat{f*g}=\hat f\hat g$ | $\widehat{fg}=\hat f*\hat g$ |
| 酉（对称） | $\dfrac{1}{\sqrt{2\pi}}\displaystyle\int f e^{-i\omega t}dt$ | $\dfrac{1}{\sqrt{2\pi}}\displaystyle\int\hat f e^{i\omega t}d\omega$ | $\widehat{f*g}=\dfrac{1}{\sqrt{2\pi}}\hat f\hat g$ | $\widehat{fg}=\dfrac{1}{\sqrt{2\pi}}\hat f*\hat g$ |

- 表中"普通频率"一行的 $f$ 同时是函数名和频率变量，阅读时注意区分。
- 酉约定让正逆变换完全对称，Parseval 没有额外因子，适合理论推导。
- 工程库（NumPy、MATLAB）通常用"正变换不归一化、逆变换除以点数"的约定。

### 5.9 数值验证

用高斯函数验证时域卷积定理：

```python
w = np.array([0.0, 0.5, 1.0, 2.0, 3.0])
# 左边：先卷积再变换
t = np.linspace(-4, 4, 17)
cv = cont_conv(gauss, gauss, t, -12, 12)
# 右边：先变换再相乘
rhs = cont_fourier(gauss, w, -12, 12) ** 2
# 用解析卷积结果 sqrt(pi) exp(-t^2/4) 直接算左边
lhs = np.sqrt(np.pi) * cont_fourier(lambda x: np.exp(-x**2 / 4), w, -12, 12)
print(np.max(np.abs(lhs - rhs)))   # 8.9e-16
```

- 高斯卷积的解析结果是 $\sqrt{\pi}e^{-t^2/4}$，直接代入连续变换公式即可。
- 实测误差 $8.9\times10^{-16}$，说明定理与数值实现一致。

相关定理的验证已在 3.6 给出（误差 $1.7\times10^{-8}$）。

### 5.10 常见坑

1. **把卷积定理套到相关上**：相关的频域是 $\hat f\overline{\hat g}$，不是 $\hat f\hat g$；少了共轭，复信号会错。
2. **忘记 $1/(2\pi)$**：频域卷积定理的常数取决于约定；写代码前先确认库的归一化。
3. **认为"频域相乘一定等于时域卷积"**：只在**线性卷积 + 无限长/补零足够**时成立；循环卷积要另行讨论（见 10.1）。
4. **忽略 Fubini 条件**：两个函数不绝对可积时，交换积分次序可能不合法；工程上通常加窗或按广义函数处理。
5. **把特征函数当成"证明"**：特征函数视角给出的是直观解释，严格证明仍需 Fubini 或 Plancherel 定理。

---

# 第二部分 离散版本

> **本部分路线**：内积（6）→ 线性卷积（7）→ 互相关（8）→ DTFT/DFT（9）→ 离散卷积定理（10）→ 采样定理（11）。
> 与第一部分严格平行，但每一处都换成"求和 + 有限/周期"的语言。

## 6. 离散内积

### 6.1 定义

$$
\langle x,y\rangle=\sum_{n=0}^{N-1}x[n]\,\overline{y[n]}
$$

- $x,y$：长度为 $N$ 的复序列（向量）。
- $n$：离散下标，$0\le n\le N-1$。
- $\overline{y[n]}$：逐元素取共轭。
- 整体含义：两个向量的**点积**，是连续内积的离散对应。

实序列时退化为：

$$
\langle x,y\rangle=\sum_{n=0}^{N-1}x[n]y[n]
$$

### 6.2 矩阵形式

$$
\langle x,y\rangle=y^{H}x=x^{T}\overline{y}
$$

- $y^{H}$：共轭转置（Hermitian 转置）。
- $x^{T}$：普通转置。
- $\overline{y}$：逐元素共轭。
- 注意：$x^{H}y=\overline{\langle x,y\rangle}$，共轭在**第一个**参数上。NumPy 的 `np.vdot(a,b)` 正是 $a^{H}b$，与本文约定互为共轭。

### 6.3 与连续内积的对应

把连续积分用黎曼和近似：

$$
\int_{-\infty}^{\infty}f(t)\overline{g(t)}\,dt\approx\Delta t\sum_{n}f(n\Delta t)\,\overline{g(n\Delta t)}
$$

- $\Delta t$：采样间隔。
- 右边是"离散内积 × $\Delta t$"。
- 图像处理中像素间距取 $1$，所以离散内积与连续内积在数值上一致；信号处理中若 $T\neq1$，能量要乘 $T$。

### 6.4 加权内积

$$
\langle x,y\rangle_W=\sum_{n=0}^{N-1}w_n\,x[n]\,\overline{y[n]}=y^{H}Wx
$$

- $w_n>0$：第 $n$ 个权重。
- $W=\mathrm{diag}(w_0,\dots,w_{N-1})$：对角权重矩阵。
- 用途：非均匀采样、掩膜、置信度加权、度量学习中的马氏距离（$W$ 取协方差逆）。

### 6.5 正交基与 DFT

DFT 的基向量为 $b_k[n]=e^{i2\pi kn/N}$，满足：

$$
\sum_{n=0}^{N-1}e^{i2\pi(k-l)n/N}=N\,\delta_{kl}
$$

- $k,l$：频率下标。
- $\delta_{kl}$：克罗内克 delta，$k=l$ 时为 $1$，否则为 $0$。
- 整体含义：复指数基在离散内积下**正交**，但未归一化（模长为 $\sqrt N$）。

归一化后 $e_k[n]=\dfrac{1}{\sqrt N}e^{i2\pi kn/N}$ 构成**正交归一基**：

$$
\langle e_k,e_l\rangle=\delta_{kl}
$$

于是 DFT 就是"求坐标"：

$$
X[k]=\langle x,\,b_k\rangle=\sum_{n=0}^{N-1}x[n]e^{-i2\pi kn/N}
$$

- $X[k]$：$x$ 在第 $k$ 个复指数基上的坐标。
- 逆变换 $x[n]=\dfrac{1}{N}\sum_k X[k]e^{i2\pi kn/N}$ 就是基展开。
- 这与连续情形 $\hat f(\omega)=\langle f,e^{i\omega t}\rangle$ 完全平行。

### 6.6 数值实现

```python
def inner(x, y):
    """离散内积 <x,y> = sum(x * conj(y))。"""
    return np.sum(x * np.conj(y))
```

NumPy 三个易混函数：

| 调用 | 实际计算 | 与本文约定的关系 |
|---|---|---|
| `np.sum(x * np.conj(y))` | $\sum x\bar y$ | 完全一致 |
| `np.vdot(x, y)` | $\sum\bar x y$ | 互为共轭 |
| `np.dot(x, y)` | $\sum x y$ | 不取共轭，仅实向量可用 |
| `x @ y` | $\sum x y$ | 同 `np.dot` |

**建议**：复向量一律用 `np.vdot(y, x)` 或显式 `np.sum(x * np.conj(y))`，不要用 `np.dot`。

### 6.7 性质

| 性质 | 表达式 |
|---|---|
| 共轭对称 | $\langle x,y\rangle=\overline{\langle y,x\rangle}$ |
| 第一变元线性 | $\langle \alpha x+\beta z,y\rangle=\alpha\langle x,y\rangle+\beta\langle z,y\rangle$ |
| 第二变元共轭线性 | $\langle x,\alpha y+\beta z\rangle=\overline{\alpha}\langle x,y\rangle+\overline{\beta}\langle x,z\rangle$ |
| 正定 | $\langle x,x\rangle=\sum_n\lvert x[n]\rvert^2\ge0$ |
| Cauchy–Schwarz | $\lvert\langle x,y\rangle\rvert\le\lVert x\rVert\lVert y\rVert$ |
| 正交 | $\langle x,y\rangle=0\iff x\perp y$ |

### 6.8 常见坑

1. **`np.vdot` 的共轭方向**：它共轭第一个参数，与本文约定相反；混用会得到共轭结果。
2. **忘记乘 $\Delta t$**：连续能量与离散能量差一个采样间隔；做物理量换算时不能漏。
3. **把内积当逐元素乘**：`x * y` 是 Hadamard 积（向量），`np.sum(x * y)` 才是内积（标量）。
4. **复数用 `np.dot`**：不取共轭，结果不是内积。
5. **归一化基与未归一化基混用**：DFT 基模长为 $\sqrt N$，正交但非归一；写 Parseval 时因子要对上。

---

## 7. 离散线性卷积

### 7.1 定义

$$
y[n]=\sum_{m=-\infty}^{\infty}x[m]\,h[n-m]
$$

- $x$：长度 $N$ 的输入，$x[n]=0$（$n<0$ 或 $n\ge N$）。
- $h$：长度 $M$ 的核，$h[n]=0$（$n<0$ 或 $n\ge M$）。
- $y$：输出，长度 $L=N+M-1$。
- 整体含义：翻转、平移、相乘、求和，与连续卷积完全同构。

有限支撑下等价于：

$$
y[n]=\sum_{m=\max(0,\,n-M+1)}^{\min(N-1,\,n)}x[m]\,h[n-m],\qquad 0\le n\le N+M-2
$$

- 求和上下限：保证 $0\le m\le N-1$ 且 $0\le n-m\le M-1$。
- 这个"滑动窗口"形式是写代码时最常用的。

### 7.2 计算过程：翻转 → 平移 → 相乘 → 求和

以 $x=[1,2,3]$、$h=[1,1,1]$ 为例：

| $n$ | $h[n-m]$ 的非零 $m$ | 重叠的 $m$ | $y[n]$ |
|---|---|---|---|
| 0 | $-2,-1,0$ | $0$ | $1\cdot1=1$ |
| 1 | $-1,0,1$ | $0,1$ | $1\cdot1+2\cdot1=3$ |
| 2 | $0,1,2$ | $0,1,2$ | $1+2+3=6$ |
| 3 | $1,2,3$ | $1,2$ | $2+3=5$ |
| 4 | $2,3,4$ | $2$ | $3$ |

结果 $y=[1,3,6,5,3]$，长度 $3+3-1=5$。

**手算口诀**：

1. 把 $h$ 左右翻转得到 $h[-m]$。
2. 把翻转后的 $h$ 右移 $n$ 位。
3. 与 $x$ 逐点相乘。
4. 全部相加。

### 7.3 长度与边界模式

| 模式 | 输出长度 | 说明 |
|---|---|---|
| `full` | $N+M-1$ | 完整线性卷积，无信息丢失 |
| `same` | $\max(N,M)$ | 与较长输入等长，需指定对齐方式 |
| `valid` | $\max(N,M)-\min(N,M)+1$ | 只保留完全重叠部分 |

- `full` 是数学定义，FFT 卷积必须补零到这个长度。
- `same` 是图像滤波最常用的模式，需要处理边界（补零、复制、镜像、循环）。
- `valid` 用于模板匹配、卷积网络，只保留"核完全落在信号内"的位置。

### 7.4 性质

| 性质 | 表达式 |
|---|---|
| 交换律 | $x*h=h*x$ |
| 结合律 | $(x*h)*g=x*(h*g)$ |
| 分配律 | $x*(h+g)=x*h+x*g$ |
| 冲激恒等 | $x*\delta=x$ |
| 平移 | $x[n-n_0]*h=(x*h)[n-n_0]$ |
| 长度 | $\mathrm{len}(x*h)=N+M-1$ |
| 支撑 | $\mathrm{supp}(x*h)\subseteq[0,N+M-2]$ |

### 7.5 直接实现

```python
def conv_naive(x, h):
    """离散线性卷积，输出长度 N+M-1。"""
    x = np.asarray(x)
    h = np.asarray(h)
    N, M = x.size, h.size
    y = np.zeros(N + M - 1, dtype=np.result_type(x, h))
    for n in range(N):
        for m in range(M):
            y[n + m] += x[n] * h[m]
    return y
```

- 双重循环直接实现定义，复杂度 $O(NM)$。
- `dtype=np.result_type(x, h)`：自动兼容实/复、整型/浮点。
- 验证：`np.max(np.abs(conv_naive(x, h) - np.convolve(x, h, 'full')))` 为 $0$。

### 7.6 矩阵形式：Toeplitz 矩阵

线性卷积可以写成矩阵乘法：

$$
\mathbf{y}=H\mathbf{x}
$$

其中 $H$ 是 $(N+M-1)\times N$ 的 Toeplitz 矩阵：

$$
H=\begin{bmatrix}
h[0] & 0 & 0 & \cdots & 0\\
h[1] & h[0] & 0 & \cdots & 0\\
h[2] & h[1] & h[0] & \cdots & 0\\
\vdots & \vdots & \vdots & \ddots & \vdots\\
h[M-1] & h[M-2] & h[M-3] & \cdots & h[0]\\
0 & h[M-1] & h[M-2] & \cdots & h[1]\\
\vdots & \vdots & \vdots & \ddots & \vdots\\
0 & 0 & 0 & \cdots & h[M-1]
\end{bmatrix}
$$

- 每条对角线上的元素相同，故称 Toeplitz 矩阵。
- $H$ 的列是 $h$ 的平移版本。
- 这个视角把卷积变成线性变换，是理解"卷积网络 = 稀疏 Toeplitz 矩阵"的起点。

### 7.7 二维离散卷积

$$
y[i,j]=\sum_{p}\sum_{q}x[i-p,\,j-q]\,h[p,q]
$$

- $x$：$H\times W$ 的图像。
- $h$：$K_1\times K_2$ 的核。
- $y$：$(H+K_1-1)\times(W+K_2-1)$ 的输出。
- 整体含义：核在**两个方向都翻转**后滑动加权。

```python
def conv2_naive(img, ker):
    """二维线性卷积（full 模式）。"""
    img = np.asarray(img)
    ker = np.asarray(ker)
    L = (img.shape[0] + ker.shape[0] - 1,
         img.shape[1] + ker.shape[1] - 1)
    out = np.zeros(L)
    for i in range(img.shape[0]):
        for j in range(img.shape[1]):
            out[i:i + ker.shape[0], j:j + ker.shape[1]] += img[i, j] * ker
    return out
```

- 用"输入像素 × 整个核"的累加方式实现，避免显式翻转。
- 复杂度 $O(HWK_1K_2)$。
- 验证：与 `scipy.signal.convolve2d(img, ker, mode='full')` 一致。

**可分离核**：若 $h[p,q]=h_1[p]\,h_2[q]$，则：

$$
y=(x*h_1)*h_2
$$

- 先沿行做一维卷积，再沿列做一维卷积。
- 复杂度从 $O(HWK_1K_2)$ 降到 $O(HW(K_1+K_2))$。
- 高斯核、均值核、Sobel 核都可分离，这是图像滤波的标准优化。

### 7.8 图像中的三个典型核

| 核 | 矩阵 | 作用 |
|---|---|---|
| 均值 | $\dfrac{1}{9}\begin{bmatrix}1&1&1\\1&1&1\\1&1&1\end{bmatrix}$ | 平滑、去噪 |
| 高斯 | $\dfrac{1}{16}\begin{bmatrix}1&2&1\\2&4&2\\1&2&1\end{bmatrix}$ | 加权平滑，保边更好 |
| Sobel 水平 | $\begin{bmatrix}-1&-2&-1\\0&0&0\\1&2&1\end{bmatrix}$ | 提取水平边缘（注意：这是相关核，做卷积需翻转） |

- 均值核与高斯核都是**偶函数**，翻转后不变，所以"卷积 = 相关"。
- Sobel 核是**奇函数**，翻转后符号改变；用 `filter2D`（相关）和 `convolve2d`（卷积）会得到相反符号。

### 7.9 常见坑

1. **输出长度算错**：线性卷积是 $N+M-1$，不是 $N$；`same` 模式要额外处理边界。
2. **补零不足**：用 FFT 做线性卷积时，FFT 长度必须 $\ge N+M-1$，否则发生循环混叠（见 10.2）。
3. **边界模式不一致**：`scipy.ndimage.convolve` 默认 `reflect`，`scipy.signal.convolve2d` 默认补零，结果在边缘不同。
4. **把相关当卷积**：OpenCV `filter2D` 算相关；非对称核必须手动翻转。
5. **整型溢出**：`uint8` 图像与核相乘后累加会溢出，先转 `float32/float64`。
6. **可分离核写错顺序**：先列后行还是先行后列，对可分离核结果相同，但边界处理可能不同。

---

## 8. 离散互相关

### 8.1 定义

$$
r_{xy}[k]=\sum_{n=-\infty}^{\infty}x[n+k]\,\overline{y[n]}
$$

- $x$：长度 $N$ 的参考序列。
- $y$：长度 $M$ 的模板。
- $k$：整数位移，范围 $-(M-1)\le k\le N-1$（`full` 模式）。
- 输出长度 $N+M-1$。
- 整体含义：把 $x$ 左移 $k$ 后与 $y$ 做内积，得到相似度随位移的变化。

有限支撑下：

$$
r_{xy}[k]=\sum_{n=\max(0,\,-k)}^{\min(M-1,\,N-1-k)}x[n+k]\,\overline{y[n]}
$$

- 求和范围保证 $0\le n+k\le N-1$ 且 $0\le n\le M-1$。

### 8.2 与卷积的关系

定义翻转共轭序列：

$$
\tilde y[n]=\overline{y[-n]}
$$

则：

$$
r_{xy}[k]=(x*\tilde y)[k]
$$

- 实序列时 $\tilde y[n]=y[-n]$，就是翻转。
- 这与连续情形完全一致（见 3.2）。
- 反过来：$x*h=x*\tilde{\tilde h}$，其中 $\tilde{\tilde h}[n]=h[-n]$ 的共轭再共轭，即"相关再翻转"。

### 8.3 与 NumPy / SciPy 的对应

| 调用 | 计算 | 说明 |
|---|---|---|
| `np.correlate(x, y, 'full')` | $\sum_n x[n+k]\overline{y[n]}$ | 与本文定义一致 |
| `scipy.signal.correlate(x, y, 'full')` | 同上 | 支持 N 维、`method='fft'` |
| `np.convolve(x, y, 'full')` | $\sum_m x[m]y[n-m]$ | 卷积，不是相关 |
| `cv2.matchTemplate(img, tpl, cv2.TM_CCORR)` | 相关 | 未归一化 |
| `cv2.matchTemplate(img, tpl, cv2.TM_CCOEFF_NORMED)` | NCC | 去均值 + 归一化 |

**参数顺序**：`np.correlate(x, y)` 中 $y$ 是模板，共轭加在 $y$ 上；交换参数会得到翻转共轭的结果。

### 8.4 归一化互相关（NCC）与模板匹配

离散 NCC：

$$
\mathrm{NCC}[k]=\frac{\displaystyle\sum_n x[n+k]\,\overline{y[n]}}
{\sqrt{\displaystyle\sum_n\lvert x[n+k]\rvert^2}\;\sqrt{\displaystyle\sum_n\lvert y[n]\rvert^2}}
$$

- 分母：两个序列在当前对齐位置的能量。
- 由 Cauchy–Schwarz，$\lvert\mathrm{NCC}\rvert\le1$。
- 去均值版本对亮度平移不敏感，是图像模板匹配的默认选择。

二维 NCC 实现：

```python
def ncc_valid(img, tpl):
    """valid 模式的归一化互相关（去均值）。"""
    img = np.asarray(img, dtype=float)
    tpl = np.asarray(tpl, dtype=float)
    H, W = img.shape
    h, w = tpl.shape
    tpl0 = tpl - tpl.mean()
    tpl_norm = np.sqrt((tpl0 ** 2).sum())
    out = np.empty((H - h + 1, W - w + 1))
    for u in range(H - h + 1):
        for v in range(W - w + 1):
            patch = img[u:u + h, v:v + w]
            p0 = patch - patch.mean()
            denom = np.sqrt((p0 ** 2).sum()) * tpl_norm
            out[u, v] = (p0 * tpl0).sum() / denom if denom > 0 else 0.0
    return out
```

- `valid` 模式：只保留模板完全落在图像内的位置。
- 去均值：`patch - patch.mean()` 与 `tpl - tpl.mean()`。
- 分母为 0（全平坦区域）时返回 0，避免除零。
- 验证：在随机图像中嵌入模板，峰值位置与真值一致，峰值 $\approx1$。

### 8.5 直接实现

```python
def corr_naive(x, h):
    """离散互相关，输出长度 N+M-1。"""
    x = np.asarray(x)
    h = np.asarray(h)
    N, M = x.size, h.size
    hc = np.conj(h)
    y = np.zeros(N + M - 1, dtype=np.result_type(x, h))
    for k in range(-(M - 1), N):
        s = 0
        for n in range(M):
            idx = n + k
            if 0 <= idx < N:
                s += x[idx] * hc[n]
        y[k + M - 1] = s
    return y
```

- 外层循环遍历位移 $k$，内层遍历模板下标 $n$。
- `idx = n + k` 越界时跳过，等价于补零。
- 验证：与 `np.correlate(x, h, 'full')` 完全一致（实/复均通过）。

### 8.6 常见坑

1. **参数顺序**：`np.correlate(x, y)` 与 `np.correlate(y, x)` 结果不同（互为翻转共轭）。
2. **共轭方向**：复序列必须确认库对哪个参数取共轭。
3. **峰值符号**：与连续情形相同，峰值位置是"$-$(延迟)"；配准前先做小实验。
4. **归一化方式**：`TM_CCORR` 未归一化，亮区域会得分高；优先用 `TM_CCOEFF_NORMED`。
5. **边界模式**：`valid` 只输出完全重叠位置，`same`/`full` 需要补零或截断。
6. **计算复杂度**：直接相关 $O(NM)$；大模板用 FFT 相关（见 10.3）。

---

## 9. DTFT 与 DFT

### 9.1 离散时间傅里叶变换（DTFT）

$$
X(e^{i\Omega})=\sum_{n=-\infty}^{\infty}x[n]\,e^{-i\Omega n}
$$

- $x[n]$：离散时间序列（可无限长）。
- $\Omega$：离散角频率，单位 rad/sample。
- $X(e^{i\Omega})$：$\Omega$ 的连续函数，且以 $2\pi$ 为周期。
- 整体含义：离散序列的频谱是**连续且周期**的，这是"时域离散 ⇒ 频域周期"的必然结果。

逆变换：

$$
x[n]=\frac{1}{2\pi}\int_{-\pi}^{\pi}X(e^{i\Omega})\,e^{i\Omega n}\,d\Omega
$$

- 积分区间 $[-\pi,\pi]$：一个周期。
- 与 CFT 的逆变换相比，积分限有限、没有 $\omega$ 的连续谱。

### 9.2 离散傅里叶变换（DFT）

$$
X[k]=\sum_{n=0}^{N-1}x[n]\,e^{-i2\pi kn/N},\qquad k=0,1,\dots,N-1
$$

- $N$：序列长度（也是变换长度）。
- $k$：频率下标，对应 $\Omega_k=2\pi k/N$。
- $e^{-i2\pi kn/N}$：DFT 基向量。
- 整体含义：在 $N$ 个等间隔频点上对 DTFT 采样，得到 $N$ 个复数。

逆变换：

$$
x[n]=\frac{1}{N}\sum_{k=0}^{N-1}X[k]\,e^{i2\pi kn/N},\qquad n=0,1,\dots,N-1
$$

- $\dfrac{1}{N}$：NumPy/MATLAB 约定放在逆变换。
- 正变换不归一化，所以 $X[0]=N\bar x$（直流分量被放大 $N$ 倍）。

### 9.3 DFT 与 DTFT 的关系

对有限长序列（$0\le n\le N-1$，其余为 0），DFT 就是 DTFT 在 $N$ 个等间隔频点上的采样：

$$
X[k]=X(e^{i\Omega})\Big|_{\Omega=2\pi k/N}
$$

- 左边：DFT。
- 右边：DTFT 在 $\Omega_k=2\pi k/N$ 处的值。
- 整体含义：**DFT 是 DTFT 的频域采样**；采样间隔 $2\pi/N$。
- 反过来，DFT 的逆变换相当于把 DTFT 的周期延拓取主值，这就是"频域采样 ⇒ 时域周期化"。

### 9.4 归一化约定

| 约定 | 正变换 | 逆变换 | Parseval |
|---|---|---|---|
| 数学 / NumPy（本文） | $\displaystyle\sum_n x[n]e^{-i2\pi kn/N}$ | $\dfrac{1}{N}\displaystyle\sum_k X[k]e^{i2\pi kn/N}$ | $\displaystyle\sum_n\lvert x[n]\rvert^2=\dfrac{1}{N}\sum_k\lvert X[k]\rvert^2$ |
| 对称 / 酉 | $\dfrac{1}{\sqrt N}\displaystyle\sum_n x[n]e^{-i2\pi kn/N}$ | $\dfrac{1}{\sqrt N}\displaystyle\sum_k X[k]e^{i2\pi kn/N}$ | $\displaystyle\sum_n\lvert x[n]\rvert^2=\sum_k\lvert X[k]\rvert^2$ |
| 信号处理（部分教材） | $\dfrac{1}{N}\displaystyle\sum_n x[n]e^{-i2\pi kn/N}$ | $\displaystyle\sum_k X[k]e^{i2\pi kn/N}$ | 与第一行相同，因子位置不同 |

- 三种约定只差 $N$ 的幂次，**幅度谱的绝对值会差 $N$ 或 $\sqrt N$ 倍**。
- 做功率谱估计时，必须先确认用的是哪种约定，否则 dB 值会整体偏移。
- NumPy 的 `np.fft.fft` 用第一行；`np.fft.ifft` 自带 $1/N$。

### 9.5 性质表

| 性质 | 时域 | 频域 |
|---|---|---|
| 线性 | $\alpha x[n]+\beta y[n]$ | $\alpha X[k]+\beta Y[k]$ |
| 循环时移 | $x[(n-n_0)\bmod N]$ | $e^{-i2\pi kn_0/N}X[k]$ |
| 循环频移 | $e^{i2\pi k_0n/N}x[n]$ | $X[(k-k_0)\bmod N]$ |
| 循环卷积 | $x\circledast y$ | $X[k]Y[k]$ |
| 循环相关 | $r_{xy}^{\mathrm{circ}}[k]$ | $X[k]\overline{Y[k]}$ |
| 共轭 | $\overline{x[n]}$ | $\overline{X[(-k)\bmod N]}$ |
| 反转 | $x[(-n)\bmod N]$ | $X[(-k)\bmod N]$ |
| Parseval | $\displaystyle\sum_n\lvert x[n]\rvert^2$ | $\dfrac{1}{N}\displaystyle\sum_k\lvert X[k]\rvert^2$ |
| 实序列对称 | $x[n]\in\mathbb{R}$ | $X[k]=\overline{X[(-k)\bmod N]}$ |

**逐项解释**：

- $n_0,k_0$：整数位移。
- $\bmod N$：循环取模，体现 DFT 的周期性。
- 循环时移的相位因子 $e^{-i2\pi kn_0/N}$ 与连续时移 $e^{-i\omega t_0}$ 完全对应。
- 实序列的共轭对称性说明：$N$ 个复数中只有约 $N/2$ 个是独立的。

### 9.6 频率轴与分辨率

DFT 的第 $k$ 个频点对应物理频率：

$$
f_k=\frac{k}{NT},\qquad k=0,1,\dots,N-1
$$

- $T$：采样间隔（秒/像素）。
- $NT$：总时长（或总长度）。
- $\Delta f=\dfrac{1}{NT}$：频率分辨率。
- $f_s=\dfrac{1}{T}$：采样率。
- $k>N/2$ 的频点对应负频率 $f_k-f_s$。

用 `np.fft.fftfreq` 直接生成：

```python
f = np.fft.fftfreq(N, d=T)      # 顺序：0, 1, ..., N/2-1, -N/2, ..., -1
f_shifted = np.fft.fftshift(f)  # 顺序：-N/2, ..., -1, 0, 1, ..., N/2-1
```

- `fftshift` 只是把零频移到中心，不改变数值。
- 画频谱时通常配合 `np.fft.fftshift(np.abs(X))`。
- 分辨率 $\Delta f$ 只取决于总时长 $NT$，**补零不能提高真实分辨率**，只能让频谱曲线更平滑（插值）。

### 9.7 数值实现

**直接 DFT（$O(N^2)$，用于理解定义）**：

```python
def dft_naive(x):
    """直接按定义计算 DFT。"""
    x = np.asarray(x, dtype=complex)
    N = x.size
    n = np.arange(N)
    k = n.reshape(-1, 1)
    W = np.exp(-2j * np.pi * k * n / N)
    return W @ x
```

- `W`：$N\times N$ 的 DFT 矩阵，$W_{kn}=e^{-i2\pi kn/N}$。
- `W @ x`：矩阵乘法，一次算出所有频点。
- 复杂度 $O(N^2)$，内存 $O(N^2)$；$N>4096$ 时明显变慢。

**FFT（$O(N\log N)$）**：

```python
X = np.fft.fft(x)          # 正变换
x_rec = np.fft.ifft(X)     # 逆变换，自带 1/N
```

- `np.fft.fft` 要求长度尽量为 2 的幂或小素数乘积；否则内部会补零到下一个"快速长度"。
- 实数序列用 `np.fft.rfft` 只算一半频谱，节省一半时间与内存。
- 验证：`np.max(np.abs(np.fft.ifft(np.fft.fft(x)) - x))` 为 $2.2\times10^{-16}$。

### 9.8 二维 DFT

$$
X[k,l]=\sum_{m=0}^{M-1}\sum_{n=0}^{N-1}x[m,n]\,e^{-i2\pi(km/M+ln/N)}
$$

- $x$：$M\times N$ 的图像。
- $k,l$：行、列频率下标。
- 整体含义：二维复指数基上的投影，等价于"先对行做 DFT，再对列做 DFT"。

```python
F = np.fft.fft2(img)              # 二维 DFT
F_shift = np.fft.fftshift(F)      # 零频移到中心
img_rec = np.fft.ifft2(F)         # 逆变换，自带 1/(MN)
```

- 可分离性：`fft2` 内部就是先 `fft` 行、再 `fft` 列，复杂度 $O(MN\log(MN))$。
- `fftshift` 对二维的两个轴都做移位，方便可视化。
- 频域滤波的标准流程：`fftshift` → 乘滤波器 → `ifftshift` → `ifft2`。

### 9.9 常见坑

1. **把 DFT 当 DTFT**：DFT 只在 $N$ 个频点上有值，两点之间的频谱是未知的（补零只是插值）。
2. **补零提高分辨率**：补零提高的是**频域采样密度**，不是真实分辨率；真实分辨率由 $NT$ 决定。
3. **忘记 `fftshift`**：零频在左上角，直接画图会看到"四个角亮"的奇怪频谱。
4. **归一化因子**：`ifft` 自带 $1/N$，`fft` 没有；手写公式时容易多乘或少乘 $N$。
5. **实序列共轭对称**：只取一半频谱做逆变换会得到复数结果；要么用 `rfft/irfft`，要么补全共轭部分。
6. **频率轴单位**：`fftfreq` 返回的是"周期/采样间隔"的倒数，若 $T\neq1$ 要显式传 `d=T`。

---

## 10. 离散卷积定理

### 10.1 循环卷积

两个长度均为 $N$ 的序列的**循环卷积**定义为：

$$
(x\circledast h)[n]=\sum_{m=0}^{N-1}x[m]\,h[(n-m)\bmod N],\qquad n=0,\dots,N-1
$$

- $\bmod N$：下标循环，超出 $N-1$ 后回到 0。
- 输出长度仍是 $N$（不是 $N+M-1$）。
- 整体含义：把序列看成环上的周期信号，卷积也在环上进行。

**循环卷积定理**：

$$
\boxed{\;\mathrm{DFT}\{x\circledast h\}[k]=X[k]\,H[k]\;}
$$

- $X[k],H[k]$：两个序列的 DFT。
- 整体含义：**循环卷积 ↔ 频域逐点相乘**，与连续卷积定理完全同构。
- 证明：把定义代入 DFT，令 $r=(n-m)\bmod N$，利用 $e^{-i2\pi k(m+r)/N}=e^{-i2\pi km/N}e^{-i2\pi kr/N}$ 即可分离成两个和。

### 10.2 线性卷积 = 补零后的循环卷积

设 $x$ 长 $N$，$h$ 长 $M$，线性卷积长 $L_0=N+M-1$。取 $L\ge L_0$，把两者补零到 $L$：

$$
x_L[n]=\begin{cases}x[n],&0\le n<N\\0,&N\le n<L\end{cases}
\qquad
h_L[n]=\begin{cases}h[n],&0\le n<M\\0,&M\le n<L\end{cases}
$$

则：

$$
x_L\circledast h_L=x*h
$$

- 补零后循环卷积与线性卷积**逐点相等**。
- 这就是 FFT 卷积的标准做法：补零到 $L\ge N+M-1$，`fft` → 相乘 → `ifft`。

**补零不足会怎样？** 若 $L<N+M-1$，循环卷积等于线性卷积的**时域混叠**：

$$
\tilde y[n]=\sum_{r=-\infty}^{\infty}(x*h)[n+rL]
$$

- $\tilde y$：长度为 $L$ 的循环卷积结果。
- 右边：线性卷积以 $L$ 为周期搬移后叠加。
- 尾部（$n\ge L$ 的部分）会"绕回"到头部，污染前几个样本。
- 图像上表现为：卷积核从右边移出的内容从左边重新进入，形成**环绕伪影**。

### 10.3 离散相关定理

定义长度 $N$ 的**循环互相关**：

$$
r_{xy}^{\mathrm{circ}}[k]=\sum_{n=0}^{N-1}x[(n+k)\bmod N]\,\overline{y[n]}
$$

则：

$$
\boxed{\;\mathrm{DFT}\{r_{xy}^{\mathrm{circ}}\}[k]=X[k]\,\overline{Y[k]}\;}
$$

- 与连续相关定理完全一致。
- 线性相关同样可以通过补零到 $L\ge N+M-1$ 再用上式得到。
- 这是相位相关、FFT 模板匹配、匹配滤波的离散基础。

### 10.4 离散 Parseval 定理

$$
\sum_{n=0}^{N-1}\lvert x[n]\rvert^2=\frac{1}{N}\sum_{k=0}^{N-1}\lvert X[k]\rvert^2
$$

- 左边：时域能量。
- 右边：频域能量除以 $N$。
- 整体含义：DFT 是酉变换（差一个 $1/\sqrt N$ 的缩放），能量守恒。
- 若用对称归一化，则两边都没有因子。

### 10.5 实现与验证

**循环卷积（直接法）**：

```python
def cconv(x, h):
    """长度相同的循环卷积。"""
    x = np.asarray(x)
    h = np.asarray(h)
    N = x.size
    y = np.zeros(N, dtype=np.result_type(x, h))
    for n in range(N):
        for m in range(N):
            y[n] += x[m] * h[(n - m) % N]
    return y
```

**循环相关（直接法）**：

```python
def ccorr(x, h):
    """长度相同的循环互相关。"""
    x = np.asarray(x)
    h = np.asarray(h)
    N = x.size
    y = np.zeros(N, dtype=np.result_type(x, h))
    for k in range(N):
        for n in range(N):
            y[k] += x[(n + k) % N] * np.conj(h[n])
    return y
```

**FFT 线性卷积**：

```python
def fftconv(x, h):
    """用 FFT 计算线性卷积（自动补零到 N+M-1）。"""
    x = np.asarray(x)
    h = np.asarray(h)
    L = x.size + h.size - 1
    X = np.fft.fft(x, L)
    H = np.fft.fft(h, L)
    return np.real_if_close(np.fft.ifft(X * H))
```

**FFT 线性相关**：

```python
def fftcorr(x, h):
    """用 FFT 计算线性互相关（full 模式）。"""
    x = np.asarray(x)
    h = np.asarray(h)
    N, M = x.size, h.size
    L = N + M - 1
    X = np.fft.fft(x, L)
    H = np.fft.fft(h, L)
    c = np.fft.ifft(X * np.conj(H))
    # ifft 输出以 L 为周期，负位移部分绕到了尾部，需要搬回前面
    c = np.concatenate([c[-(M - 1):], c[:N]]) if M > 1 else c[:N]
    return np.real_if_close(c)
```

- `np.fft.fft(x, L)`：第二个参数指定 FFT 长度，自动补零。
- `np.real_if_close`：虚部接近 0 时转回实数，避免浮点噪声。
- 相关结果的"负位移"部分在 `ifft` 输出中位于尾部，必须手动拼接。

**验证结果**（随机实/复序列）：

| 对比 | 最大误差 |
|---|---|
| `conv_naive` vs `np.convolve` | $0$ |
| `fftconv` vs `np.convolve` | $3.9\times10^{-16}$ |
| `corr_naive` vs `np.correlate` | $0$ |
| `fftcorr` vs `np.correlate` | $4.4\times10^{-16}$ |
| 循环卷积直接法 vs FFT | $4.4\times10^{-16}$ |
| 循环相关直接法 vs FFT | $3.9\times10^{-16}$ |
| 补零循环卷积 vs 线性卷积 | $5.0\times10^{-16}$ |
| 二维 FFT 卷积 vs 直接卷积 | $1.8\times10^{-15}$ |

### 10.6 复杂度与选型

| 方法 | 复杂度 | 适用场景 |
|---|---|---|
| 直接卷积 | $O(NM)$ | 小核（$M\lesssim30$）、实时、嵌入式 |
| FFT 卷积 | $O(L\log L)$，$L\ge N+M-1$ | 大核、大图像、批量处理 |
| 可分离卷积 | $O(N(k_1+k_2))$ | 高斯、均值、Sobel 等可分离核 |
| 积分图 | $O(N)$ | 均值滤波、盒式滤波（与核大小无关） |

- 交叉点：$M$ 大约在 20–50 之间，取决于实现与缓存；小核直接法往往更快。
- FFT 卷积的额外开销：补零、两次正变换、一次逆变换、内存分配。
- 图像处理中，大高斯核常用"可分离 + 多次小核"近似，而不是直接 FFT。

### 10.7 常见坑

1. **补零不足**：$L<N+M-1$ 时时域混叠，图像边缘出现"环绕"。
2. **把循环卷积当线性卷积**：`ifft(fft(x)*fft(h))` 默认是循环卷积，长度等于 $N$。
3. **相关结果没搬移**：`ifft` 输出的负位移在尾部，直接取前 $N$ 个会错位。
4. **忘记共轭**：相关定理是 $X\overline{Y}$，不是 $XY$。
5. **归一化因子**：`ifft` 自带 $1/L$，不要再手动除。
6. **实数 FFT 的对称性**：用 `rfft` 时频域长度是 $L/2+1$，不能直接套用全长公式。

---

## 11. 采样定理与连续到离散的桥

> 这一章把连续版本与离散版本真正接起来。核心是**采样定理**：
> 采样多密才不丢信息、怎么从样本恢复原信号、采样不够会发生什么。
> 采样定理是"连续公式能直接改成离散代码"的唯一合法性来源。

### 11.1 为什么需要采样定理

连续信号 $x(t)$ 在每个时刻都有值，计算机只能存有限个数。采样把它变成序列：

$$
x[n]=x(nT),\qquad n=0,1,\dots,N-1
$$

- $x(t)$：原连续信号。
- $T$：采样间隔（秒/像素）。
- $x[n]$：第 $n$ 个样本。
- $N$：样本数。
- 整体含义：用规则网格上的有限个值，代表整条连续曲线。

三个必须回答的问题：

1. **采样多密才够？** —— 奈奎斯特条件 $\omega_s>2\omega_M$。
2. **能不能无损恢复？** —— 理想重建公式（Whittaker–Shannon 插值）。
3. **采样不够会怎样？** —— 混叠，且**不可逆**。

### 11.2 采样的数学模型

理想采样 = 连续信号乘冲激串：

$$
x_s(t)=x(t)\sum_{n=-\infty}^{\infty}\delta(t-nT)=\sum_{n=-\infty}^{\infty}x(nT)\,\delta(t-nT)
$$

- $x_s(t)$：采样后的冲激串。
- $\delta(t-nT)$：第 $n$ 个采样时刻的冲激。
- $x(nT)$：第 $n$ 个样本值，作为冲激的"面积"。
- 整体含义：采样不是"随便取点"，而是"用冲激串对信号做乘积"。
- 这个模型让"采样"可以用傅里叶变换严格分析。

冲激串的傅里叶变换：

$$
p(t)=\sum_{n=-\infty}^{\infty}\delta(t-nT)
\quad\longleftrightarrow\quad
P(\omega)=\frac{2\pi}{T}\sum_{k=-\infty}^{\infty}\delta(\omega-k\omega_s)
$$

- $p(t)$：周期为 $T$ 的冲激串。
- $P(\omega)$：频域也是冲激串，间隔 $\omega_s$，每个冲激的权重是 $2\pi/T$。
- $\omega_s=\dfrac{2\pi}{T}$：采样角频率。
- 推导：$p(t)$ 是周期函数，傅里叶级数系数 $c_k=\dfrac{1}{T}\int_{-T/2}^{T/2}p(t)e^{-ik\omega_s t}dt=\dfrac{1}{T}$，所以 $p(t)=\dfrac{1}{T}\sum_k e^{ik\omega_s t}$，逐项做傅里叶变换即得。

采样后的频谱：

$$
X_s(\omega)=\frac{1}{2\pi}(X*P)(\omega)=\frac{1}{T}\sum_{k=-\infty}^{\infty}X(\omega-k\omega_s)
$$

- $X(\omega)$：原信号频谱。
- $X_s(\omega)$：采样信号频谱。
- $k$：副本编号。
- $1/T$：幅度缩放。
- 整体含义：**时域采样 ⇒ 频域周期化**，把原频谱以 $\omega_s$ 为周期复制无限多份。

```mermaid
flowchart LR
    X["原频谱<br/>只在 ±ωM 内非零"]
    R["复制后的频谱<br/>以 ωs 为周期的多个副本"]
    X -->|"采样：以 ωs 为周期复制"| R
```

### 11.3 采样定理（奈奎斯特–香农）

**带限信号**：若存在 $\omega_M$ 使

$$
X(\omega)=0,\qquad \lvert\omega\rvert>\omega_M
$$

则称 $x(t)$ 是最高角频率为 $\omega_M$ 的带限信号。

- $\omega_M$：信号最高角频率。
- $f_M=\omega_M/(2\pi)$：信号最高普通频率。
- 带限是采样定理的前提；现实信号很少严格带限，只能"近似带限"。

**采样定理**：若采样角频率满足

$$
\boxed{\;\omega_s>2\omega_M\;}\quad\Longleftrightarrow\quad \boxed{\;f_s>2f_M\;}
$$

则 $x(t)$ 可以由样本 $\{x(nT)\}$ **唯一、无失真**地恢复。

- $\omega_s=2\pi/T$：采样角频率。
- $f_s=1/T$：采样率。
- $2f_M$：奈奎斯特率（Nyquist rate），采样率必须**严格大于**它。
- $f_s/2$：奈奎斯特频率（Nyquist frequency），也叫**折叠频率**（folding frequency）。
- 整体含义：采样率至少是信号最高频率的两倍。

**为什么**：复制后的频谱副本之间不重叠。因为 $\omega_s>2\omega_M$，每个副本占据 $[\omega_s k-\omega_M,\ \omega_s k+\omega_M]$，相邻副本之间有间隙。用一个截止频率为 $\omega_s/2$ 的理想低通滤波器，就能把 $k=0$ 的基带副本单独取出来。

### 11.4 理想重建

在频域把采样频谱乘一个理想低通：

$$
X(\omega)=T\,X_s(\omega)\,\mathrm{rect}\!\left(\frac{\omega}{\omega_s}\right)
$$

- $X(\omega)$：恢复出的原频谱。
- $T$：抵消采样带来的 $1/T$ 幅度。
- $\mathrm{rect}(\omega/\omega_s)$：在 $\lvert\omega\rvert<\omega_s/2$ 内为 $1$，其余为 $0$。
- 整体含义：低通滤掉所有高频副本，只留基带。

低通滤波器的冲激响应是 sinc：

$$
h(t)=\mathrm{sinc}\!\left(\frac{t}{T}\right),\qquad
\mathrm{sinc}(x)=\frac{\sin(\pi x)}{\pi x}
$$

- 这里用的是**归一化** sinc：$\mathrm{sinc}(0)=1$，$\mathrm{sinc}(n)=0$（$n$ 为非零整数）。
- 因此 $h(t)$ 在采样点上"只对自己为 1，对别人为 0"，天然满足插值条件。
- 注意第 4.4 节用的是**非归一化** sinc $\sin x/x$，两者相差一个 $\pi$。

时域重建公式（Whittaker–Shannon 插值）：

$$
\boxed{\;x(t)=\sum_{n=-\infty}^{\infty}x(nT)\,\mathrm{sinc}\!\left(\frac{t-nT}{T}\right)\;}
$$

- $x(nT)$：第 $n$ 个样本，作为权重。
- $\mathrm{sinc}((t-nT)/T)$：第 $n$ 个样本的插值基函数，中心在 $t=nT$。
- 整体含义：每个样本"负责"一个 sinc 波形，所有 sinc 叠加就还原出连续信号。

**插值性验证**：令 $t=mT$，则

$$
x(mT)=\sum_{n=-\infty}^{\infty}x(nT)\,\mathrm{sinc}(m-n)=x(mT)
$$

因为 $\mathrm{sinc}(m-n)=1$（$m=n$）或 $0$（$m\neq n$）。

**三个必须注意的点**：

1. 求和是**无限长**的，物理上不可实现；实际用截断 sinc + 窗函数（Lanczos 插值就是截断 sinc）。
2. 理想低通在频域是"砖墙"，时域是 sinc，旁瓣衰减慢，截断后会有振铃。
3. 重建对采样时刻的相位敏感：采样点必须等间隔，且已知 $T$。

### 11.5 混叠：采样不够会发生什么

若 $\omega_s<2\omega_M$，相邻频谱副本重叠，高频搬到了低频，这就是**混叠**（aliasing）：

$$
X_s(\omega)=\frac{1}{T}\sum_{k=-\infty}^{\infty}X(\omega-k\omega_s)
$$

- 重叠区域的值是多个副本之和，无法再分离出原信号。
- 混叠发生在**采样那一刻**，之后任何滤波都无法还原。

**单频信号的混叠频率**：

$$
f_a=\left\lvert f_0-f_s\,\mathrm{round}\!\left(\frac{f_0}{f_s}\right)\right\rvert
$$

- $f_0$：原信号频率。
- $f_s$：采样率。
- $f_a$：采样后看到的"假频率"，落在 $[0,f_s/2]$。
- $\mathrm{round}$：四舍五入到最近的整数。
- 整体含义：频率 $f_0$ 与 $f_0+kf_s$ 采样后**完全无法区分**。

**例子**（$f_s=1000$ Hz，奈奎斯特频率 $500$ Hz）：

| 原频率 $f_0$ | $f_0/f_s$ | round | 混叠频率 $f_a$ | 说明 |
|---|---|---|---|---|
| 200 | 0.2 | 0 | 200 | 低于奈奎斯特，正常 |
| 400 | 0.4 | 0 | 400 | 低于奈奎斯特，正常 |
| 600 | 0.6 | 1 | 400 | 搬到 400 Hz |
| 800 | 0.8 | 1 | 200 | 搬到 200 Hz |
| 1200 | 1.2 | 1 | 200 | 搬到 200 Hz |
| 1800 | 1.8 | 2 | 200 | 两次折叠后到 200 Hz |

- 600 Hz 与 400 Hz 采样后完全一样，无法区分。
- 1200 Hz 与 200 Hz 采样后完全一样。
- 混叠是**不可逆**的：一旦发生，后续滤波无法区分"真 200 Hz"和"假 200 Hz"。

**图像中的混叠**：

| 现象 | 原因 |
|---|---|
| 摩尔纹（moiré） | 细密纹理频率超过像素采样率，搬到低频形成条纹 |
| 锯齿（jaggies） | 边缘高频被采样，产生阶梯 |
| 车轮倒转 | 视频帧率低于运动频率，运动方向看起来反了 |
| 细纹理丢失 | 高频信息混叠成低频噪声 |

**抗混叠的三道防线**：

1. **采样前模拟低通**：截止频率 $\le f_s/2$，把高频先滤掉。
2. **提高采样率（过采样）**：让奈奎斯特频率远高于信号带宽。
3. **图像专用**：光学低通滤波器（OLPF）、像素孔径积分、下采样前先高斯模糊。

### 11.6 过采样与欠采样

**过采样**（oversampling）：$f_s\gg2f_M$。

- 好处 1：抗混叠滤波器的过渡带可以很宽，阶数低、成本低。
- 好处 2：量化噪声被摊到更宽的频带，降采样后带内噪声降低。
- 量化噪声改善量：过采样比 $\mathrm{OSR}=\dfrac{f_s}{2f_M}$，每倍频约 $3$ dB，即 $10\log_{10}\mathrm{OSR}$ dB。

**欠采样**（undersampling）：$f_s<2f_M$。

- 对低通信号：必然混叠，不可逆。
- 对**带通信号**：可以有意识地欠采样，只要信号带宽 $B$ 满足 $B<f_s/2$，且频带搬移后不重叠。这叫**带通采样**，常用于射频/中频采样。
- 条件：存在整数 $k$ 使 $\dfrac{2f_H}{k+1}\le f_s\le\dfrac{2f_L}{k}$，其中 $f_L,f_H$ 是信号频带的上下界。

### 11.7 采样率转换：抽取与内插

**抽取**（decimation）：每隔 $M$ 个取一个。

$$
y[n]=x[nM]
$$

- 先低通到 $\pi/M$，再抽取；否则会混叠。
- 频谱：$Y(e^{i\Omega})=\dfrac{1}{M}\displaystyle\sum_{k=0}^{M-1}X\left(e^{i(\Omega-2\pi k)/M}\right)$。
- 低通的作用：把可能搬到低频的高频成分先滤掉。

**内插**（interpolation）：每两个样本之间插 $L-1$ 个零，再低通。

$$
y[n]=\begin{cases}x[n/L],&n\equiv0\pmod L\\0,&\text{其他}\end{cases}
$$

- 频谱：$Y(e^{i\Omega})=X(e^{i\Omega L})$，频谱被压缩 $L$ 倍，出现镜像。
- 低通的作用：滤掉镜像，只留基带。
- 低通截止频率：$\pi/L$，增益 $L$。

**有理数采样率转换** $L/M$：先内插 $L$，再抽取 $M$，中间用一个低通（截止频率 $\min(\pi/L,\pi/M)$）。

**图像缩放对应**：

| OpenCV 插值 | 适用 | 说明 |
|---|---|---|
| `INTER_NEAREST` | 放大 | 最快，锯齿明显 |
| `INTER_LINEAR` | 放大 | 双线性，平滑但略糊 |
| `INTER_CUBIC` | 放大 | 双三次，更锐利 |
| `INTER_AREA` | 缩小 | 区域平均，自带抗混叠，缩小首选 |
| `INTER_LANCZOS4` | 放大 | Lanczos，接近 sinc 插值 |

- 缩小图像时若用 `INTER_LINEAR`，会跳过像素、产生混叠；`INTER_AREA` 先把像素区域平均，相当于低通。
- 放大图像时若用 `INTER_NEAREST`，会看到明显方块。

### 11.8 二维采样与图像

二维采样：

$$
x_s[m,n]=x(m\Delta x,\ n\Delta y)
$$

- $\Delta x,\Delta y$：像素间距（采样间隔）。
- $m,n$：整数像素下标。
- 整体含义：图像是连续光强在规则网格上的样本。

二维采样频谱：

$$
X_s(u,v)=\frac{1}{\Delta x\,\Delta y}\sum_{k}\sum_{l}X\left(u-\frac{k}{\Delta x},\ v-\frac{l}{\Delta y}\right)
$$

- $u,v$：空间频率（周期/单位长度）。
- $1/\Delta x,1/\Delta y$：x、y 方向的采样频率。
- $k,l$：两个方向的副本编号。
- 整体含义：二维频域也被周期复制，两个方向各自复制。

二维奈奎斯特条件：

$$
\frac{1}{\Delta x}>2u_{\max},\qquad \frac{1}{\Delta y}>2v_{\max}
$$

- $u_{\max},v_{\max}$：图像内容的最高空间频率。
- 不满足时出现二维混叠：摩尔纹、锯齿、纹理失真。

**像素不是点采样**：一个像素的感光区域有面积，输出是该区域上的积分，等效于先与一个矩形"像素孔径"卷积再采样：

$$
h_{\text{pixel}}(x,y)=\mathrm{rect}\!\left(\frac{x}{\Delta x}\right)\mathrm{rect}\!\left(\frac{y}{\Delta y}\right)
$$

- 像素孔径的频谱是二维 sinc，对高频有衰减，天然起到一定的抗混叠作用。
- 但 sinc 旁瓣会漏高频，所以专业相机还会加 OLPF。

### 11.9 时域截断 ↔ 频域卷积（泄漏）

实际只能处理有限长数据，相当于乘矩形窗：

$$
x_N[n]=x[n]\,w[n],\qquad
w[n]=\begin{cases}1,&0\le n<N\\0,&\text{其他}\end{cases}
$$

由频域卷积定理：

$$
X_N(e^{i\Omega})=\frac{1}{2\pi}\,X(e^{i\Omega})*W(e^{i\Omega})
$$

- $w[n]$：矩形窗。
- $W$：矩形窗的频谱（Dirichlet 核 / 离散 sinc）。
- 整体含义：**时域截断 ⇒ 频域被窗函数频谱卷积**，谱线展宽、出现旁瓣，这就是**泄漏**。
- 缓解方法：换用 Hann、Hamming、Blackman 等旁瓣更低的窗。

### 11.10 频域采样 ↔ 时域周期化

DFT 在频域只取 $N$ 个点，相当于频域乘冲激串，时域对应周期延拓：

$$
\tilde x[n]=\sum_{r=-\infty}^{\infty}x[n+rN]
$$

- $\tilde x$：以 $N$ 为周期的延拓。
- 若 $x$ 的长度超过 $N$，延拓会重叠，产生**时域混叠**（与 10.2 的补零不足是同一件事）。
- 这就是"DFT 隐含周期性"的来源：DFT 处理的不是有限长序列，而是其周期延拓。

### 11.11 三种傅里叶变换对照

| 变换 | 时域 | 频域 | 周期性 | 计算 |
|---|---|---|---|---|
| 连续傅里叶变换 CFT | 连续、非周期 | 连续、非周期 | 无 | 积分 |
| 傅里叶级数 FS | 连续、周期 | 离散、非周期 | 时域周期 | 级数求和 |
| 离散时间傅里叶变换 DTFT | 离散、非周期 | 连续、周期 $2\pi$ | 频域周期 | 无穷级数 |
| 离散傅里叶变换 DFT | 离散、周期 $N$ | 离散、周期 $N$ | 两者都周期 | 有限和 |

**记忆口诀**：

> 时域离散 ⇒ 频域周期；时域周期 ⇒ 频域离散。
> 一个域"离散化"，另一个域就"周期化"；一个域"周期化"，另一个域就"离散化"。

### 11.12 完整链条

```mermaid
flowchart LR
    C["连续信号<br/>x(t)"]
    A["抗混叠低通"]
    S["采样<br/>x[n] = x(nT)"]
    W["截断 / 加窗<br/>N 点"]
    D["DFT<br/>X[k]"]
    C --> A
    A -->|"限制带宽"| S
    S -->|"频域周期化"| W
    W -->|"频域泄漏"| D
```

- 抗混叠低通：把带宽限制在 $f_s/2$ 以内。
- 采样：频域周期化，可能混叠（已被前一步抑制）。
- 截断：频域卷积，产生泄漏。
- DFT：频域采样，时域周期化。

### 11.13 连续公式 → 离散公式的替换表

| 连续 | 离散 | 注意 |
|---|---|---|
| $\displaystyle\int dt$ | $\displaystyle\sum_n$ | 差一个 $\Delta t$ |
| $\delta(t)$ | $\delta[n]$ | 连续冲激有量纲，离散 delta 无量纲 |
| $e^{i\omega t}$ | $e^{i2\pi kn/N}$ | 频率离散化 |
| $\omega$ | $2\pi k/N$ | 周期 $2\pi$ |
| $\dfrac{1}{2\pi}\displaystyle\int d\omega$ | $\dfrac{1}{N}\displaystyle\sum_k$ | 归一化因子对应 |
| $f*g$ | $x\circledast h$ 或补零后的 $x*h$ | 注意循环 vs 线性 |
| $\hat f\overline{\hat g}$ | $X[k]\overline{Y[k]}$ | 完全一致 |
| $\omega_s>2\omega_M$ | 每周期至少 2 个样本 | 工程上常取 $4\sim10$ 倍 |

### 11.14 常见坑

1. **采样率不够**：高频混叠成低频，后期无法用滤波去除；必须在采样前抗混叠。
2. **截断太短**：频率分辨率 $\Delta f=1/(NT)$ 不够，两个靠近的谱线分不开。
3. **补零当提高分辨率**：补零只增加频域采样点，不增加信息量。
4. **窗函数改变幅度**：加窗后谱线幅度要乘窗函数的相干增益（如 Hann 为 $0.5$）。
5. **DFT 隐含周期**：直接对非周期信号做 DFT，边界处不连续会被当成"跳变"，产生高频泄漏。
6. **sinc 约定混用**：归一化 sinc 与非归一化 sinc 差一个 $\pi$，插值公式会整体错位。
7. **重建时截断 sinc**：直接用有限项 sinc 重建，边缘会有振铃；要加窗（Lanczos）。
8. **忽略像素孔径**：把图像当成点采样，忽略像素积分，做亚像素平移时会出现偏差。

---

# 第三部分 关系、相同点与不同点

> **本部分路线**：先建立统一视角（12），再列相同点（13）与不同点（14），
> 然后集中排坑（15）、落地到图像处理（16），最后总结（17）。

## 12. 统一视角：四者都是内积

### 12.1 内积是母概念

前两部分的所有运算，都可以写成同一种形式——**内积**（或它的双线性推广）：

| 概念 | 统一形式 | 输出 |
|---|---|---|
| 内积 | $\langle x,y\rangle$ | 标量 |
| 互相关 | $\langle x(\cdot+k),\,y\rangle$ | 位移 $k$ 的函数 |
| 卷积 | $\displaystyle\int x(\tau)\,h(t-\tau)\,d\tau$（实核时 $=\langle x,h(t-\cdot)\rangle$） | 时间 $t$ 的函数 |
| DFT | $\langle x,\,b_k\rangle$，$b_k[n]=e^{i2\pi kn/N}$ | 频率 $k$ 的函数 |
| 逆 DFT | $\dfrac{1}{N}\langle X,\,b_{\cdot}[n]\rangle$ | 时间 $n$ 的函数 |

- 第一行：内积本身，输出一个数。
- 第二行：把内积的第二个参数固定，第一个参数沿位移滑动，输出一条曲线。
- 第三行：把内积的"模板"翻转，输出一条曲线；复核时退化为双线性型。
- 第四、五行：把内积的"模板"换成复指数基，输出频域坐标。

### 12.2 互相关 = 滑动的内积

$$
(f\star g)(\tau)=\left\langle f(\cdot+\tau),\,g\right\rangle
$$

- 把 $f$ 平移 $\tau$ 后与 $g$ 做内积。
- $\tau=0$ 时退化为普通内积 $\langle f,g\rangle$。
- 所以"内积"是互相关的一个切片，互相关是内积的"全景"。

### 12.3 卷积 = 翻转核的双线性型

$$
(f*g)(t)=\int f(\tau)\,g(t-\tau)\,d\tau
$$

- 与相关的差别只有两点：**不取共轭**、**核翻转**。
- 实核时，卷积就是"与翻转核的内积"：$(f*g)(t)=\langle f,\,g(t-\cdot)\rangle$。
- 复核时，内积会多出共轭，所以严格说卷积是**双线性型**：$B(f,g)(t)=\int f(\tau)g(t-\tau)d\tau$，对 $f$ 和 $g$ 都是线性的。

### 12.4 傅里叶变换 = 与复指数基的内积

$$
\hat f(\omega)=\langle f,\,e^{i\omega t}\rangle,\qquad
X[k]=\langle x,\,b_k\rangle
$$

- 连续：基函数 $e^{i\omega t}$，连续无穷多。
- 离散：基向量 $b_k[n]=e^{i2\pi kn/N}$，共 $N$ 个。
- 逆变换就是"用内积求出的坐标重新展开"。
- 所以傅里叶变换不是"另一种运算"，而是"换一组基做内积"。

### 12.5 卷积定理 = 内积基下的对角化

卷积算子 $T_h$ 在复指数基下是对角的：

$$
T_h e^{i\omega t}=\hat h(\omega)\,e^{i\omega t}
$$

- $e^{i\omega t}$：特征函数。
- $\hat h(\omega)$：特征值。
- 把任意 $f$ 展开成特征函数之和，$T_h$ 就变成"逐点乘特征值"：

$$
T_h f=\mathcal{F}^{-1}\left\{\hat h\cdot\hat f\right\}
$$

这正是卷积定理。离散情形完全平行：

$$
C=F^{H}\,\mathrm{diag}(H)\,F
$$

- $C$：循环矩阵（第一列是 $h$）。
- $F$：归一化 DFT 矩阵，$F_{kn}=\dfrac{1}{\sqrt N}e^{-i2\pi kn/N}$。
- $\mathrm{diag}(H)$：以 $H[k]$ 为对角元的对角矩阵。
- 整体含义：**循环卷积 = DFT 基下的对角算子**；卷积定理就是这句矩阵分解的坐标形式。

### 12.6 一张图总结

```mermaid
flowchart TD
    IP["内积<br/>Inner Product"]
    CORR["互相关<br/>Cross-Correlation"]
    CONV["卷积<br/>Convolution"]
    FT["傅里叶变换<br/>Fourier Transform"]
    CT["卷积定理<br/>Convolution Theorem"]
    DIAG["对角化<br/>Diagonalization"]

    IP -->|"沿位移滑动"| CORR
    IP -->|"双线性推广"| CONV
    IP -->|"换复指数基"| FT
    CORR -->|"翻转核、去共轭"| CONV
    CONV --> CT
    FT --> CT
    CT --> DIAG
```

### 12.7 一句话把四者串起来

> **内积**回答"有多像"；**互相关**回答"平移多少最像"；
> **卷积**回答"系统对输入怎么响应"；**傅里叶变换**回答"由哪些频率组成"；
> **卷积定理**回答"为什么频域乘法等于时域卷积"。

---

## 13. 相同点

### 13.1 代数结构相同

| 性质 | 内积 | 互相关 | 卷积 | 傅里叶变换 |
|---|---|---|---|---|
| 对第一个参数线性 | ✔ | ✔ | ✔ | ✔ |
| 对第二个参数线性/共轭线性 | 共轭线性 | 共轭线性 | 线性 | 线性 |
| 平移等变 | — | ✔ | ✔ | 时移 ↔ 相移 |
| 可逆 | — | — | 一般不可逆 | ✔（在 $L^2$ 上） |
| 有 Parseval 型恒等式 | ✔ | ✔（相关定理） | ✔（卷积定理） | ✔ |
| 有单位元 | — | $\delta$（右单位） | $\delta$ | — |
| 可推广到 2D/ND | ✔ | ✔ | ✔ | ✔ |

- "平移等变"：输入平移，输出跟着平移（相关/卷积）；傅里叶变换则是"时移 ↔ 频域乘相位"。
- "单位元"：$f*\delta=f$；相关中 $f\star\delta=f$，但 $\delta\star f=\overline{f(-\cdot)}$，左右不对称。

### 13.2 都可用 FFT 加速

| 运算 | 直接复杂度 | FFT 复杂度 | 关键条件 |
|---|---|---|---|
| 卷积 | $O(NM)$ | $O(L\log L)$ | $L\ge N+M-1$ |
| 相关 | $O(NM)$ | $O(L\log L)$ | 同上 + 共轭 |
| 内积 | $O(N)$ | 不需要 | 内积本身已是 $O(N)$ |
| DFT | $O(N^2)$ | $O(N\log N)$ | 长度适合 FFT |

- 内积是 $O(N)$ 的，没必要用 FFT；但"多次内积"（如相关）可以用 FFT 批量算。
- 卷积/相关的 FFT 加速，本质就是卷积定理/相关定理。

### 13.3 都有"能量守恒"形式

| 运算 | 恒等式 |
|---|---|
| 内积 | $\langle f,g\rangle=\dfrac{1}{2\pi}\langle\hat f,\hat g\rangle$ |
| 卷积 | $\lVert f*g\rVert_2\le\lVert f\rVert_1\lVert g\rVert_2$（Young 不等式） |
| 相关 | $\lvert(f\star g)(\tau)\rvert\le\lVert f\rVert_2\lVert g\rVert_2$ |
| DFT | $\displaystyle\sum_n\lvert x[n]\rvert^2=\frac{1}{N}\sum_k\lvert X[k]\rvert^2$ |

- 这些不等式/恒等式都来自 Cauchy–Schwarz 或 Plancherel。
- 它们给出"相似度/卷积输出"的界，是做数值稳定性分析的工具。

### 13.4 都有对偶性

| 时域 | 频域 |
|---|---|
| 卷积 | 乘积 |
| 乘积 | 卷积（带 $1/2\pi$） |
| 相关 | 乘积再共轭 |
| 自相关 | 功率谱 |
| 平移 | 相位 |
| 微分 | 乘 $i\omega$ |

- 对偶性是傅里叶分析的核心美学：一个域的"复杂运算"在另一个域变成"简单运算"。
- 卷积定理、相关定理、Wiener–Khinchin 都是这张表的不同行。

---

## 14. 不同点

### 14.1 内积、互相关、卷积的三方对比

| 维度 | 内积 | 互相关 | 卷积 |
|---|---|---|---|
| 定义 | $\int f\bar g$ | $\int f(t+\tau)\bar g(t)dt$ | $\int f(\tau)g(t-\tau)d\tau$ |
| 输出 | 标量 | 位移的函数 | 时间的函数 |
| 共轭 | 有（第二个参数） | 有（第二个参数） | 无 |
| 翻转 | 无 | 无 | 有（核翻转） |
| 交换律 | 共轭对称 | 无 | 有 |
| 结合律 | 无 | 无 | 有 |
| 几何意义 | 投影/夹角 | 滑动相似度 | 系统响应/加权叠加 |
| 典型用途 | 相似度、能量、正交性 | 配准、匹配、时延估计 | 滤波、模糊、反卷积 |

### 14.2 互相关 vs 卷积：最容易被混淆的一对

| 维度 | 卷积 $f*g$ | 互相关 $f\star g$ |
|---|---|---|
| 核是否翻转 | **翻转** | **不翻转** |
| 是否取共轭 | 不取 | 取（第二个参数） |
| 交换律 | $f*g=g*f$ | $f\star g=\overline{g\star f(-\tau)}$ |
| 结合律 | 有 | 无 |
| 单位元 | $\delta$（双边） | $\delta$（仅右单位） |
| 峰值位置 | 无固定位置 | 自相关峰值在 $0$；互相关峰值给出时延 |
| 频域 | $\hat f\hat g$ | $\hat f\overline{\hat g}$ |
| 物理意义 | 系统对输入的响应 | 两个信号的相似度 |
| 对称核时 | 两者相同 | 两者相同 |
| 典型算法 | 高斯模糊、Sobel、反卷积 | 模板匹配、相位相关、匹配滤波 |
| OpenCV | `filter2D` 实际算相关 | `matchTemplate` 算相关 |

**一句话记忆**：

> 卷积 = 相关 + 翻转核 + 去掉共轭。
> 相关 = 卷积 + 翻转核 + 加上共轭。

### 14.3 连续 vs 离散

| 维度 | 连续版本 | 离散版本 |
|---|---|---|
| 基本运算 | 积分 | 求和 |
| 定义域 | 实数轴 / 区间 | 有限长或周期序列 |
| 频谱形态 | 连续、非周期（CFT） | 离散、周期（DFT） |
| 卷积定理 | $\widehat{f*g}=\hat f\hat g$ | $\mathrm{DFT}\{x\circledast h\}=XH$ |
| 混叠 | 无（理论上） | 补零不足时有 |
| 归一化因子 | $2\pi$ | $N$ |
| 存在性 | 需可积/有限能量条件 | 有限和总是存在 |
| 计算 | 解析积分 / 数值积分 | $O(N^2)$ 直接法 / $O(N\log N)$ FFT |
| 量纲 | 有物理量纲 | 采样后无量纲（差 $\Delta t$） |
| 典型工具 | 纸笔、符号计算 | NumPy、MATLAB、OpenCV |

### 14.4 线性卷积 vs 循环卷积

| 维度 | 线性卷积 | 循环卷积 |
|---|---|---|
| 输出长度 | $N+M-1$ | $N$（要求等长） |
| 边界 | 补零，无环绕 | 下标取模，环绕 |
| 频域实现 | 补零到 $L\ge N+M-1$ 后 FFT | 直接 FFT（长度 $N$） |
| 混叠 | 无 | 补零不足时有 |
| 对应矩阵 | Toeplitz | 循环矩阵 |
| 特征向量 | 复指数（连续谱） | DFT 基向量（离散 $N$ 个） |
| 典型用途 | 真实系统响应、图像滤波 | DFT 定理、快速算法、卷积网络理论分析 |

**关系**：

$$
\text{循环卷积}=\text{线性卷积的周期搬移叠加}
$$

补零到 $L\ge N+M-1$ 后，两者相等。

### 14.5 CFT vs DTFT vs DFT

| 维度 | CFT | DTFT | DFT |
|---|---|---|---|
| 时域 | 连续、非周期 | 离散、非周期 | 离散、周期 $N$ |
| 频域 | 连续、非周期 | 连续、周期 $2\pi$ | 离散、周期 $N$ |
| 变换式 | 积分 | 无穷级数 | 有限和 |
| 逆变换 | 积分（带 $1/2\pi$） | 积分（带 $1/2\pi$） | 有限和（带 $1/N$） |
| 计算 | 数值积分 | 近似积分 | FFT |
| 典型用途 | 理论分析、解析解 | 数字信号处理理论 | 工程计算、频谱分析 |

**包含关系**：

- 对连续信号采样 → DTFT。
- 对 DTFT 频域采样 → DFT。
- DFT 是 DTFT 的一个周期、$N$ 个等间隔样本。

### 14.6 归一化约定

| 库/教材 | 正变换 | 逆变换 | 卷积定理 |
|---|---|---|---|
| NumPy | 不除 | 除 $N$ | `ifft(fft(x)*fft(h))` |
| MATLAB | 不除 | 除 $N$ | 同上 |
| 对称/酉 | 除 $\sqrt N$ | 除 $\sqrt N$ | 多一个 $1/\sqrt N$ |
| 本文连续 | 不除 | 除 $2\pi$ | $\widehat{f*g}=\hat f\hat g$ |

### 14.7 计算复杂度

| 运算 | 直接法 | FFT 法 | 备注 |
|---|---|---|---|
| 1D 卷积 | $O(NM)$ | $O(L\log L)$ | $L\ge N+M-1$ |
| 1D 相关 | $O(NM)$ | $O(L\log L)$ | 加共轭 |
| 2D 卷积 | $O(HWK_1K_2)$ | $O(HW\log(HW))$ | 大核才划算 |
| 可分离 2D 卷积 | $O(HW(K_1+K_2))$ | — | 高斯/均值/Sobel |
| 内积 | $O(N)$ | — | 无需 FFT |
| DFT | $O(N^2)$ | $O(N\log N)$ | 长度适合 FFT |

---

## 15. 常见误区与坑

下面 12 条是这条知识链上最高频的错误，每条给出"现象 → 原因 → 修正"。

### 15.1 把相关当卷积

- **现象**：用 `cv2.filter2D` 做锐化，边缘方向反了；用 `matchTemplate` 得到的峰值位置偏了一个核宽。
- **原因**：OpenCV 的 `filter2D` 与 `matchTemplate` 的 `TM_CCORR` 计算的是**相关**，不翻转核。
- **修正**：要卷积就先 `np.flip(kernel)`；要相关就直接用，但心里清楚它不是卷积。

### 15.2 忘记翻转核

- **现象**：手写卷积结果与 `scipy.signal.convolve2d` 不一致，图像整体偏移。
- **原因**：把 $h[n-m]$ 写成了 $h[n+m]$，或者先平移后翻转。
- **修正**：严格按 $y[n]=\sum_m x[m]h[n-m]$ 写；先翻转 $h$，再平移 $n$。

### 15.3 忘记共轭

- **现象**：复信号的互相关结果与 `np.correlate` 差一个共轭；相关定理验证失败。
- **原因**：内积/相关对第二个参数取共轭，卷积不取。
- **修正**：相关写成 $\sum x[n+k]\overline{y[n]}$；频域写成 $X\overline{Y}$。

### 15.4 补零不足导致循环混叠

- **现象**：FFT 卷积结果的前几个样本被"尾部"污染，图像边缘出现环绕。
- **原因**：循环卷积长度 $L<N+M-1$，线性卷积的尾部绕回头部。
- **修正**：补零到 $L\ge N+M-1$；2D 时两个方向都要补。

### 15.5 归一化因子错位

- **现象**：FFT 卷积结果整体大 $N$ 倍或小 $N$ 倍；频谱 dB 值整体偏移。
- **原因**：正变换与逆变换的 $1/N$ 分配不同，或连续/离散的 $2\pi$ 与 $N$ 混用。
- **修正**：先确认库的约定（NumPy：逆变换除 $N$），再统一公式。

### 15.6 `fftshift` 误用

- **现象**：频谱图四个角亮，或者滤波后图像整体偏移半个画面。
- **原因**：`fft2` 的零频在左上角；`fftshift` 只改变显示顺序，不改变数值。
- **修正**：`fftshift` 与 `ifftshift` 成对使用；滤波掩膜要在 shift 后的坐标系里构造。

### 15.7 把 DFT 当 DTFT

- **现象**：以为补零能提高频率分辨率；以为 DFT 两点之间的频谱已知。
- **原因**：DFT 只是 DTFT 的 $N$ 点采样，补零只增加采样密度。
- **修正**：真实分辨率由 $NT$ 决定；要看连续谱就用 DTFT 或零填充插值。

### 15.8 连续公式直接套离散

- **现象**：离散卷积结果比连续小一个 $\Delta t$；Parseval 差 $N$ 倍。
- **原因**：积分变求和少乘 $\Delta t$；连续逆变换的 $1/2\pi$ 在离散里变成 $1/N$。
- **修正**：建立"连续 ↔ 离散"替换表（见 11.6），逐项核对。

### 15.9 对称核造成的"卷积 = 相关"错觉

- **现象**：一直用高斯核，以为卷积与相关完全一样；换成 Sobel 后结果反了。
- **原因**：偶函数翻转后不变，所以对称核下两者相同。
- **修正**：记住"对称核是特例"；非对称核必须区分翻转。

### 15.10 相位相关符号搞反

- **现象**：配准得到的位移方向与真实方向相反。
- **原因**：$A\overline{B}$ 与 $B\overline{A}$ 的峰值互为相反数。
- **修正**：先用已知平移的小图做一次标定，确认峰值与位移的符号关系。

### 15.11 数值积分截断/振荡

- **现象**：连续傅里叶变换的高频分量误差大，结果随积分区间振荡。
- **原因**：固定网格下高频被积函数振荡太快；截断区间不够。
- **修正**：加密网格（每周期 8–10 点）、增大积分区间，或改用 FFT。

### 15.12 实数 FFT 的共轭对称浪费

- **现象**：对实图像做 `fft2` 后存储了全部复数，内存翻倍；手动改一半频谱导致逆变换出现虚部。
- **原因**：实序列频谱共轭对称，一半信息是冗余的。
- **修正**：用 `rfft2/irfft2`；若手动改频谱，必须同时改共轭位置。

---

## 16. 图像处理中的落地

### 16.1 高斯模糊 = 卷积

二维高斯核：

$$
G(x,y)=\frac{1}{2\pi\sigma^2}\exp\left(-\frac{x^2+y^2}{2\sigma^2}\right)
$$

- $\sigma$：标准差，控制模糊程度。
- $\dfrac{1}{2\pi\sigma^2}$：归一化常数，保证积分为 $1$。
- 整体含义：离中心越远权重越小，是"加权平均"的平滑核。

**可分离性**：

$$
G(x,y)=G(x)\,G(y),\qquad G(x)=\frac{1}{\sqrt{2\pi}\sigma}e^{-x^2/(2\sigma^2)}
$$

- 先沿行做一维卷积，再沿列做一维卷积。
- 复杂度从 $O(HWk^2)$ 降到 $O(HWk)$。
- 核大小通常取 $k\approx 6\sigma+1$（覆盖 $\pm3\sigma$）。

```python
import cv2
blurred = cv2.GaussianBlur(img, (0, 0), sigmaX=2.0, sigmaY=2.0)
```

- `(0,0)`：让 OpenCV 根据 $\sigma$ 自动计算核大小。
- 高斯核是偶函数，`GaussianBlur` 用相关还是卷积结果相同。

### 16.2 频域滤波 = 卷积定理

流程：

1. `F = np.fft.fftshift(np.fft.fft2(img))`
2. 构造滤波器 $H(u,v)$
3. `G = F * H`
4. `img_out = np.real(np.fft.ifft2(np.fft.ifftshift(G)))`

三种低通滤波器：

| 类型 | $H(u,v)$ | 特点 |
|---|---|---|
| 理想低通 | $1$（$D\le D_0$），$0$（其他） | 陡峭，空域 sinc 振铃 |
| 巴特沃斯 | $\dfrac{1}{1+(D/D_0)^{2n}}$ | 可调阶数，振铃较轻 |
| 高斯 | $e^{-D^2/(2D_0^2)}$ | 无振铃，过渡平滑 |

- $D(u,v)=\sqrt{(u-u_0)^2+(v-v_0)^2}$：到频域中心的距离。
- $D_0$：截止频率。
- $n$：巴特沃斯阶数，越大越接近理想低通。
- 理想低通的振铃来自其空域响应是 sinc，旁瓣导致 Gibbs 现象。

```python
F = np.fft.fftshift(np.fft.fft2(img))
H, W = img.shape
u = np.arange(H) - H // 2
v = np.arange(W) - W // 2
D = np.sqrt(u[:, None] ** 2 + v[None, :] ** 2)
H_gauss = np.exp(-(D ** 2) / (2 * D0 ** 2))
out = np.real(np.fft.ifft2(np.fft.ifftshift(F * H_gauss)))
```

### 16.3 模板匹配 = 归一化互相关

```python
res = cv2.matchTemplate(img, tpl, cv2.TM_CCOEFF_NORMED)
_, max_val, _, max_loc = cv2.minMaxLoc(res)
```

- `TM_CCOEFF_NORMED`：去均值 + 归一化，等价于 8.4 的 NCC。
- `max_loc`：模板左上角在图像中的位置。
- 对旋转/尺度变化不鲁棒，需要配合多尺度/多角度搜索或学习型匹配。

### 16.4 相位相关配准

相位相关只保留互相关频谱的相位：

$$
R(k,l)=\frac{F_1(k,l)\,\overline{F_2(k,l)}}{\left\lvert F_1(k,l)\,\overline{F_2(k,l)}\right\rvert+\epsilon}
$$

$$
r=\mathcal{F}^{-1}\{R\}
$$

- $F_1,F_2$：两幅图像的 DFT。
- 分母：归一化幅度，只保留相位差。
- $\epsilon$：防止除零的小常数。
- $r$：相关峰图，峰值位置给出平移量。
- 整体含义：**相位差 ↔ 平移**；幅度被归一化掉，所以对亮度变化不敏感。

**符号约定**：若 $B(x)=A(x-d)$（$B$ 是 $A$ 平移 $d$ 的结果），则峰值出现在 $(-d)\bmod N$；峰值 $\hat d$ 满足 $B(x)\approx A(x+\hat d)$。

```python
def phase_correlate(a, b):
    A = np.fft.fft2(a)
    B = np.fft.fft2(b)
    R = A * np.conj(B)
    R /= np.maximum(np.abs(R), 1e-12)
    r = np.fft.ifft2(R).real
    return np.unravel_index(np.argmax(r), r.shape), r
```

**验证**：随机 $32\times32$ 图像，`B = np.roll(np.roll(A, 5, 0), 7, 1)`，峰值 $(27,25)$，与 $(-5,-7)\bmod32$ 一致，峰值 $1.0000$。

**亚像素**：对 $R$ 做上采样 DFT（Guizar–Sicairos 方法）或在峰值附近拟合抛物线，可达到 $0.01$ 像素精度。

### 16.5 自相关测周期

周期为 $P$ 的信号，自相关在 $\tau=P,2P,\dots$ 处出现峰值：

$$
R_{xx}(P)\approx R_{xx}(0)
$$

- 用途：纹理周期估计、织物疵点检测、心率/呼吸率估计。
- 实现：`np.correlate(x, x, 'full')`，取后半段（正延迟），找局部极大。

```python
r = np.correlate(x, x, 'full')[len(x) - 1:]
peaks, _ = scipy.signal.find_peaks(r, height=0.5 * r[0])
period = peaks[0] if len(peaks) else None
```

- 只取正延迟，避免对称重复。
- `height=0.5*r[0]`：忽略噪声引起的小峰。

### 16.6 反卷积与维纳滤波

**逆滤波**：

$$
\hat F(u,v)=\frac{G(u,v)}{H(u,v)}
$$

- $G$：退化图像频谱。
- $H$：退化核（模糊核）频谱。
- 问题：$H$ 在高频接近 $0$ 时，噪声被放大，结果爆炸。

**维纳滤波**：

$$
W(u,v)=\frac{\overline{H(u,v)}}{\left\lvert H(u,v)\right\rvert^2+K},\qquad
\hat F=W\cdot G
$$

- $K$：噪声功率与信号功率之比（常数近似）。
- $K\to0$ 时退化为逆滤波；$K$ 越大越抑制噪声，但越模糊。
- 整体含义：在"去模糊"与"抑制噪声"之间做最小均方误差折中。

```python
G = np.fft.fft2(blurred)
H = np.fft.fft2(kernel, s=blurred.shape)
W = np.conj(H) / (np.abs(H) ** 2 + K)
restored = np.real(np.fft.ifft2(W * G))
```

- `s=blurred.shape`：把核补零到图像大小。
- $H$ 的零点附近由 $K$ 兜底。

---

## 17. 结论

### 17.1 一张表收束全文

| 问题 | 答案 | 关键公式 |
|---|---|---|
| 两个信号有多像？ | 内积 | $\langle f,g\rangle=\int f\bar g$ |
| 平移多少最像？ | 互相关 | $(f\star g)(\tau)=\int f(t+\tau)\bar g(t)dt$ |
| 系统怎么响应？ | 卷积 | $(f*g)(t)=\int f(\tau)g(t-\tau)d\tau$ |
| 由哪些频率组成？ | 傅里叶变换 | $\hat f(\omega)=\int f e^{-i\omega t}dt$ |
| 为什么频域乘法等于时域卷积？ | 卷积定理 | $\widehat{f*g}=\hat f\hat g$ |
| 连续与离散怎么对应？ | 采样定理 | $X_s(\omega)=\frac1T\sum_k X(\omega-k\omega_s)$ |

### 17.2 三句话总结

1. **内积是根**：相关是滑动的内积，傅里叶变换是与复指数基的内积，卷积是去掉共轭、翻转核的双线性型。
2. **卷积定理是桥**：傅里叶变换把卷积算子对角化，时域的复杂运算在频域变成逐点乘法，这就是 FFT 快速卷积的全部秘密。
3. **连续与离散只差"采样"**：采样让频域周期化，截断让频域卷积，DFT 让频域离散化；补零足够时，离散循环卷积与连续线性卷积一致。

### 17.3 学习建议

- 先手推一遍 1D 连续卷积定理，再写一遍离散 FFT 卷积，最后用一幅图像做频域滤波，三步走通即可牢固掌握。
- 遇到"结果差一个符号/常数/共轭"时，按"翻转 → 共轭 → 归一化 → 补零"的顺序排查。
- 把本文附录 A 的速查表打印出来，写代码时对照，比反复翻推导更高效。

---

# 附录

## 附录 A 公式速查

### A.1 内积

| 版本 | 公式 |
|---|---|
| 连续 | $\displaystyle\langle f,g\rangle=\int_{-\infty}^{\infty}f(t)\overline{g(t)}\,dt$ |
| 离散 | $\displaystyle\langle x,y\rangle=\sum_{n=0}^{N-1}x[n]\overline{y[n]}$ |
| 加权离散 | $\displaystyle\langle x,y\rangle_W=\sum_{n}w_nx[n]\overline{y[n]}$ |
| Cauchy–Schwarz | $\lvert\langle f,g\rangle\rvert\le\lVert f\rVert\lVert g\rVert$ |
| 余弦 | $\cos\theta=\dfrac{\langle f,g\rangle}{\lVert f\rVert\lVert g\rVert}$ |

### A.2 卷积

| 版本 | 公式 |
|---|---|
| 连续 | $\displaystyle(f*g)(t)=\int f(\tau)g(t-\tau)\,d\tau$ |
| 离散线性 | $\displaystyle y[n]=\sum_m x[m]h[n-m]$ |
| 离散循环 | $\displaystyle y[n]=\sum_{m=0}^{N-1}x[m]h[(n-m)\bmod N]$ |
| 二维 | $\displaystyle y[i,j]=\sum_p\sum_q x[i-p,j-q]h[p,q]$ |
| 长度 | $N+M-1$ |
| 交换律 | $f*g=g*f$ |
| 与 $\delta$ | $f*\delta=f$ |

### A.3 互相关

| 版本 | 公式 |
|---|---|
| 连续 | $\displaystyle(f\star g)(\tau)=\int f(t+\tau)\overline{g(t)}\,dt$ |
| 离散 | $\displaystyle r_{xy}[k]=\sum_n x[n+k]\overline{y[n]}$ |
| 循环 | $\displaystyle r^{\mathrm{circ}}[k]=\sum_{n=0}^{N-1}x[(n+k)\bmod N]\overline{y[n]}$ |
| 与卷积 | $f\star g=f*\tilde g$，$\tilde g(t)=\overline{g(-t)}$ |
| 自相关 | $R_{ff}(\tau)=(f\star f)(\tau)$ |
| 峰值 | $R_{ff}(0)=\lVert f\rVert^2$ |
| 归一化 | $\rho=\dfrac{f\star g}{\lVert f\rVert\lVert g\rVert}$ |

### A.4 傅里叶变换

| 版本 | 正变换 | 逆变换 |
|---|---|---|
| 连续（$\omega$） | $\displaystyle\hat f(\omega)=\int f(t)e^{-i\omega t}dt$ | $\displaystyle f(t)=\frac{1}{2\pi}\int\hat f(\omega)e^{i\omega t}d\omega$ |
| 连续（$f$） | $\displaystyle\hat f(f)=\int f(t)e^{-i2\pi ft}dt$ | $\displaystyle f(t)=\int\hat f(f)e^{i2\pi ft}df$ |
| DTFT | $\displaystyle X(e^{i\Omega})=\sum_n x[n]e^{-i\Omega n}$ | $\displaystyle x[n]=\frac{1}{2\pi}\int_{-\pi}^{\pi}X(e^{i\Omega})e^{i\Omega n}d\Omega$ |
| DFT | $\displaystyle X[k]=\sum_{n=0}^{N-1}x[n]e^{-i2\pi kn/N}$ | $\displaystyle x[n]=\frac{1}{N}\sum_{k=0}^{N-1}X[k]e^{i2\pi kn/N}$ |
| 二维 DFT | $\displaystyle X[k,l]=\sum_m\sum_n x[m,n]e^{-i2\pi(km/M+ln/N)}$ | 带 $\dfrac{1}{MN}$ 的双重求和 |

### A.5 四条定理

| 定理 | 时域 | 频域 |
|---|---|---|
| 时域卷积 | $f*g$ | $\hat f\hat g$ |
| 频域卷积 | $fg$ | $\dfrac{1}{2\pi}\hat f*\hat g$ |
| 互相关 | $f\star g$ | $\hat f\overline{\hat g}$ |
| 自相关 | $R_{ff}$ | $\lvert\hat f\rvert^2$ |
| Parseval（连续） | $\displaystyle\int f\bar g$ | $\dfrac{1}{2\pi}\displaystyle\int\hat f\overline{\hat g}$ |
| Parseval（离散） | $\displaystyle\sum_n\lvert x[n]\rvert^2$ | $\dfrac{1}{N}\displaystyle\sum_k\lvert X[k]\rvert^2$ |

### A.6 采样定理

| 项目 | 公式 |
|---|---|
| 采样信号 | $\displaystyle x_s(t)=\sum_n x(nT)\delta(t-nT)$ |
| 采样频谱 | $\displaystyle X_s(\omega)=\frac{1}{T}\sum_k X(\omega-k\omega_s)$ |
| 采样角频率 | $\omega_s=\dfrac{2\pi}{T}$ |
| 奈奎斯特条件 | $\omega_s>2\omega_{\max}$ 或 $f_s>2f_{\max}$ |
| 折叠频率 | $f_s/2$ |
| 混叠频率 | $f_a=\left\lvert f_0-f_s\,\mathrm{round}(f_0/f_s)\right\rvert$ |
| 理想重建 | $\displaystyle x(t)=\sum_n x(nT)\,\mathrm{sinc}\!\left(\frac{t-nT}{T}\right)$ |

> 注：本表 $\mathrm{sinc}(x)=\dfrac{\sin(\pi x)}{\pi x}$ 为归一化形式；若用非归一化形式，参数要乘 $\pi$。

---

## 附录 B 代码速查

| 功能 | 函数 | 所在章节 |
|---|---|---|
| 连续内积 | `cont_inner` | 1.6 |
| 连续卷积 | `cont_conv` | 2.5 |
| 连续互相关 | `cont_corr` | 3.6 |
| 连续傅里叶变换 | `cont_fourier` | 4.5 |
| 离散内积 | `inner` | 6.6 |
| 离散线性卷积 | `conv_naive` | 7.5 |
| 二维卷积 | `conv2_naive` | 7.7 |
| 离散互相关 | `corr_naive` | 8.5 |
| NCC 模板匹配 | `ncc_valid` | 8.4 |
| 直接 DFT | `dft_naive` | 9.7 |
| 循环卷积 | `cconv` | 10.5 |
| 循环相关 | `ccorr` | 10.5 |
| FFT 线性卷积 | `fftconv` | 10.5 |
| FFT 线性相关 | `fftcorr` | 10.5 |
| 相位相关 | `phase_correlate` | 16.4 |

**最小可运行骨架**：

```python
import numpy as np

# 离散卷积
y = np.convolve(x, h, mode='full')

# 等价的 FFT 卷积
L = len(x) + len(h) - 1
y2 = np.real_if_close(np.fft.ifft(np.fft.fft(x, L) * np.fft.fft(h, L)))

# 离散相关
r = np.correlate(x, h, mode='full')

# DFT 与逆变换
X = np.fft.fft(x)
x_rec = np.fft.ifft(X)

# 采样定理示例：fs = 1000 Hz，信号 200 Hz
fs, T = 1000.0, 1.0 / 1000.0
t = np.arange(0, 0.1, T)
x = np.sin(2 * np.pi * 200 * t)
```

---

## 附录 C 术语中英对照

| 中文 | 英文 | 符号 |
|---|---|---|
| 内积 | inner product | $\langle \cdot,\cdot\rangle$ |
| 点积 | dot product | $x\cdot y$ |
| 卷积 | convolution | $*$ |
| 循环卷积 | circular convolution | $\circledast$ |
| 互相关 | cross-correlation | $\star$ |
| 自相关 | autocorrelation | $R_{xx}$ |
| 傅里叶变换 | Fourier transform | $\mathcal{F}$ |
| 离散傅里叶变换 | discrete Fourier transform | DFT |
| 快速傅里叶变换 | fast Fourier transform | FFT |
| 离散时间傅里叶变换 | discrete-time Fourier transform | DTFT |
| 卷积定理 | convolution theorem | — |
| 相关定理 | correlation theorem | — |
| 帕塞瓦尔定理 | Parseval's theorem | — |
| 维纳–辛钦定理 | Wiener–Khinchin theorem | — |
| 采样定理 | sampling theorem | — |
| 奈奎斯特频率 | Nyquist frequency | $f_s/2$ |
| 混叠 | aliasing | — |
| 折叠频率 | folding frequency | $f_s/2$ |
| 泄漏 | leakage | — |
| 窗函数 | window function | $w[n]$ |
| 冲激响应 | impulse response | $h(t)$ |
| 传递函数 | transfer function | $H(\omega)$ |
| 功率谱密度 | power spectral density | $S_{xx}(\omega)$ |
| 归一化互相关 | normalized cross-correlation | NCC |
| 相位相关 | phase correlation | — |
| 反卷积 | deconvolution | — |
| 维纳滤波 | Wiener filter | — |
| 循环矩阵 | circulant matrix | $C$ |
| 托普利茨矩阵 | Toeplitz matrix | $H$ |
| 特征函数 | eigenfunction | — |
| 对角化 | diagonalization | — |

---

## 附录 D 数值验证记录

以下数据由本文代码在 NumPy 2.1.0 / SciPy 1.17.1 / Python 3.12.5 下实测得到。

### D.1 连续版本

| 验证项 | 解析值 / 对照 | 实测误差 |
|---|---|---|
| 内积 $\langle f,f\rangle$，$f=e^{-t^2/2}$ | $\sqrt{\pi}=1.772453850906$ | $2.22\times10^{-16}$ |
| 连续傅里叶变换（高斯） | $\sqrt{2\pi}e^{-\omega^2/2}$ | $2.75\times10^{-16}$ |
| 连续卷积（高斯 × 高斯） | $\sqrt{\pi}e^{-t^2/4}$ | $4.44\times10^{-16}$ |
| 连续卷积（矩形 × 矩形） | 三角形 $\max(0,1-\lvert t\rvert)$ | $1.0\times10^{-4}$（折点处网格误差） |
| 相关定理 | $\hat f\overline{\hat g}$ | $1.69\times10^{-8}$ |
| Parseval | 时域内积 = 频域内积 $/2\pi$ | $2.22\times10^{-16}$ |

### D.2 离散版本

| 验证项 | 对照 | 最大误差 |
|---|---|---|
| `conv_naive` | `np.convolve(..., 'full')` | $0$ |
| `fftconv` | `np.convolve(..., 'full')` | $3.89\times10^{-16}$ |
| `corr_naive`（实） | `np.correlate(..., 'full')` | $0$ |
| `fftcorr`（实） | `np.correlate(..., 'full')` | $4.44\times10^{-16}$ |
| `corr_naive`（复） | `np.correlate(..., 'full')` | $2.78\times10^{-17}$ |
| `fftcorr`（复） | `np.correlate(..., 'full')` | $4.97\times10^{-16}$ |
| 循环卷积（直接 vs FFT） | — | $4.44\times10^{-16}$ |
| 循环相关（直接 vs FFT） | — | $3.89\times10^{-16}$ |
| 补零循环卷积 | 线性卷积 | $5.00\times10^{-16}$ |
| 二维 FFT 卷积 | 直接二维卷积 | $1.80\times10^{-15}$ |
| 离散 Parseval | $2.5725137680$ vs $2.5725137680$ | $<10^{-15}$ |
| 离散相关定理 | $X\overline{Y}$ | $1.78\times10^{-15}$ |
| `ifft(fft(x))` | 原序列 | $2.22\times10^{-16}$ |

### D.3 图像级验证

| 验证项 | 结果 |
|---|---|
| NCC 模板匹配 | 峰值位置 $(17,23)$，真值 $(17,23)$，峰值 $0.9995$ |
| 相位相关 | 峰值 $(27,25)$，期望位移 $(5,7)$（模 $32$ 取负），峰值 $1.0000$ |

### D.4 复现方式

把各章「数值实现」小节的函数按顺序复制到一个 `.py` 文件，末尾加上对应的验证语句即可复现上表。所有函数只依赖 NumPy；NCC 与相位相关只依赖 NumPy；图像读写才需要 OpenCV。

---

> **全文完**。
>
> 如果只能记住一句话：
> **内积量相似，相关找位移，卷积算响应，傅里叶换基，卷积定理把两者接起来。**
