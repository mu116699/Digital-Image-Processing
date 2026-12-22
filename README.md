# Digital-Image-Processing

数字图像处理学习笔记与知识速查仓库，涵盖颜色空间理论、色度子采样、图像描述子、经典机器学习算法、CNN / Transformer 原理、JPEG / JPEG 2000 压缩原理、内积 / 卷积 / 傅里叶变换基础以及深度学习经典论文总览等主题。每份笔记均提供 Markdown 源文件与对应的 PDF 版本。

## 文档目录

| 文档 | 说明 |
|---|---|
| [颜色空间理论清单](color-space-theory-checklist.md) | 从定义、数学原理、物理基础到使用范围，系统梳理颜色空间。**第 1 章是全书地基**（11 节）：先分别讲清辐射度学（W 系）、光度学（lm 系）、色度学（无量纲）三门学科及各自的量与单位换算，再讲三者的关系；接着用一整节（1.6）打通计算机图形学与计算机视觉——三套术语约定、局部着色模型（Lambert / Phong / Blinn-Phong / Cook-Torrance / Oren-Nayar）与全局着色模型（渲染方程、辐射度方程）的公式与含义、从 W 到 cd/m² 的单位流水线、视觉侧的正问题与逆问题（SfS、光度立体、Retinex），并附公式来源核对表；然后辨析 radiance / luminance / illuminance / brightness / lightness 等“亮度”术语（物理量 → 信号值 → 感知量三层），给出基础颜色空间（XYZ / RGB / Gray）与扩展颜色空间（六族 + 容器族）的分类与关系，最后以速查表与小结承接后面各章。第 2–4 章讲颜色空间的本质、物理基础与总览（含五层分类表）；第 5–14 章按**五层**逐个展开——标准层（XYZ）、设备层（RGB 与 sRGB、CMY/CMYK、Gray）、视觉层（HSI/HSV/HSL、Lab、Luv/LCh、Munsell）、压缩层（YUV/YCbCr）、工业层（ICCBased/Separation/DeviceN）；第 15–16 章讲两类“容器”（PDF 设备模型、Indexed 查表）；第 17–19 章为选型、统一理解与一句话总结。每个公式附逐项符号解释与常见坑（OpenCV 的 BGR / H 范围、sRGB 线性化、CMYK 的 K 不唯一、PDF 没有 CalCMYK 等）。 |
| [YUV 家族与色度子采样](yuv-family-chroma-subsampling.md) | 厘清 YUV、YPbPr、YIQ、YCbCr 四个"亮度-色差"色彩空间的关系与用途，详解 4:4:4 / 4:2:2 / 4:2:0 / 4:1:1 采样实现，并区分 Y'（luma）与 Y（luminance）。 |
| [图像描述子综述](feature-descriptors-notes.md) | 按"全局 → 局部 → 纹理 → 学习型 → 颜色"脉络组织，区分手工设计与学习型两大分支，覆盖 SIFT、SURF、ORB、HOG、LBP、VLAD、SuperPoint 等描述子的原理、分类与应用；每个公式附逐项符号解释，并给出各描述子的特征提取处理步骤与作用。 |
| [CNN 与 Transformer 原理详解](cnn-transformer-notes.md) | 从卷积到注意力，系统讲解 CNN 与 Transformer 的数学原理、关键组件、反向传播、架构演进与高效注意力，并给出两者统一视角及其与特征描述子的关系；每个公式附逐项符号解释。 |
| [JPEG 与 JPEG 2000 压缩原理详解](jpeg-jpeg2000-knowledge-reference.md) | 独立知识速查文件：JPEG 的 DCT、量化、ZigZag、霍夫曼/算术编码、文件结构与伪影，以及 JPEG 2000 的小波变换、EBCOT、渐进性与 ROI，并附对比选型。 |
| [形态学图像处理](morphological-image-processing.md) | 系统梳理二值形态学与灰度形态学的全部运算：腐蚀、膨胀、开闭、击中击不中、边界提取、区域填充、细化、骨架化、形态学重建，以及灰度扩展（顶帽、底帽、梯度、平滑、粒度测定），每个运算附原理推导、用途变化与 OpenCV 关键代码。 |
| [十大机器学习算法详解](machine-learning-ten-algorithms-notes.md) | 围绕"十大机器学习算法"这一经典提法，逐算法讲解原理并给出**每个公式的逐项符号解释**；厘清 ICDM 2008 版与入门教材版的名单差异并补齐扩展项（C4.5、CART、PageRank、神经网络、AdaBoost、EM、Apriori）；落到图像领域应用并补充非图像用途，建立与后续深度学习的对应关系。 |
| [图割与谱聚类](graph-cut-spectral-clustering-notes.md) | 从零讲透图割（Graph Cut）与谱聚类（Spectral Clustering）：图建模、割与体积 $vol(A)$、拉普拉斯矩阵 $L=D-W$ 的来源、NCut 的完整推导、广义特征系统 $Ly=\lambda Dy$ 的逐步构造、求解 $y$ 后的分割方法，并**重点辨析两张图里 NCut 公式为何写法不同**（$assoc(A,V)=cut(A,V)=vol(A)$）；每个公式附逐项符号解释，面向零基础读者。 |
| [双目视觉几何与深度推导：平行、对视与一般构型](双目视觉几何与深度推导：平行、对视与一般构型.md) | 严格以第一相机光心为坐标原点，统一向量/坐标记法并逐项解释每个公式的全部变量；对比平行、对视与一般构型下的三角测量、极点/极线与对极约束、本质矩阵 $\mathbf{E}$ 和基础矩阵 $\mathbf{F}$ 的推导与关系，含手绘示意图、三类构型对照表与速查表。 |
| [内积、互相关、卷积定理与傅里叶变换](inner-product-correlation-convolution-fourier.md) | 独立知识速查文件：把内积、卷积、互相关、傅里叶变换、卷积定理这五个彼此纠缠的概念一次讲清，**连续版本与离散版本分开推导、分开实现**。第 0 部分给全局地图、符号约定与连续/离散对照骨架；第一部分（1–5 章）讲连续内积、连续卷积、连续互相关、连续傅里叶变换（含 4.8 节 **12 对常用二维傅里叶变换对**）、连续卷积定理；第二部分（6–11 章）讲离散内积、离散线性卷积、离散互相关、DTFT/DFT、离散卷积定理，以及**采样定理**（14 节：采样模型、奈奎斯特–香农定理、理想重建、混叠、过采样与欠采样、抽取与内插、二维图像采样、截断泄漏、频域采样、CFT/DTFT/DFT 对照、连续→离散替换表）；第三部分（12–17 章）给统一内积视角、相同点、不同点、常见坑、图像处理落地与结论；附录含公式速查、代码速查、术语中英对照与数值验证记录（误差均为实测）。 |
| [深度学习经典论文原理总览](deep-learning-papers-principles.md) | 基于《论文总览.xlsx》整理，覆盖 CNN、视觉 Transformer、生成模型、目标检测、对比学习、视频理解、多模态、NLP、分布式训练、GNN、优化理论、新领域应用、CLIP 生态、综述与 2023-2025 大模型进展共 15 大类；146 篇经典论文/工作按「核心思想 → 关键设计 → 影响与意义」逐篇讲解，附录提供按年份与按技术脉络的双索引速查表。 |
| [Skills 使用指南](skills-workflow-guide.md) | 工具类文档（适用于 GitHub Copilot、Claude Code、ZCode、Codex、DeepSeek Harness、WorkBuddy 六个平台）：把 14 个已安装的全局技能（`in-your-own-words`、`reframe`、`grilling`、`sharpen`、`to-spec`、`to-tickets`、`create-verification-skill`、`tdd`、`retro`、`correct`、`no-prose`、`improve-codebase-architecture`、`bro`、`handoff`）按「需求设计 → 计划实施 → 复盘改进」组织，给出 6 条心法、按困境速查表、14 个技能详解、各技能运行时维护的文件及其存放位置（含各平台读取的指令文件与技能目录差异）、新项目与接手项目的完整工程样例（每个技能附用法与产出/去向，含无文档旧项目的建档与快速上手）、调用方式与注意事项，以及安装地址。 |
| [Claude Code 使用手册](claude-code-usage-guide.md) | 工具类手册（与图像处理主题无关）：基于本机实测 Claude Code v2.1.296（Windows）的**快速掌握版**，共 13 章 + 21 个可直接敲的例子，覆盖入门命令、斜杠命令 / 快捷键速查、网关与四种形态、权限工具、上下文记忆、子代理 / 后台 / 云会话、Skill / Hook / MCP / 插件、Git 回退、无头脚本、配置排障与 30 天路线，完整参考收在第 13 章。 |
| [Agent 类型、实现原理与产品横评](agent-types-and-implementations.md) | 工具类文档（上一文的续篇）：先定坐标（谁决定下一步 / 状态放哪 / 怎么验证），再按"控制权转移"把 Agent 切成 **11 类**——T1 ReAct、T2 显式控制流（Plan/Router/Pipeline）、T3 MRKL 路由、T4 委派子代理、T5 并行采样、T6 树搜索（ToT/LATS）、T7 反思（Reflexion）、T8 终生学习（Voyager）、T9 多智能体（层级/群聊/流水线/共享黑板）、T10 长时后台、T11 训练式（PPO/GRPO/R1）。每类逐步骤讲清**作用 / 实现 / 失效模式**，含伪代码、UCT 与投票公式、11 类横评表；再把 **Claude Code / ZCode / DeepSeek Harness / WorkBuddy** 逐一对照"支持哪些类型、用什么机制落地、边界在哪"，附四产品总对比与选型口诀。 |
| [Claude Code 使用手册（完整版）](claude-code-usage-guide-full.md) | 上一版留档：26 章，逐章展开安装配置、启动参数全表、交互界面与快捷键全表、斜杠命令全表、内置工具、权限、上下文、子代理、Skills / Hooks / MCP / 插件、会话管理、Git / PR / CI、无头脚本、配置与故障排查、本机环境等，适合按主题深入查阅。 |
| [Agent 工作机制：一次请求的完整调用链路](agent-working-principles.md) | 工具类文档（图解版 + 机制版合并）：用「想 → 做 → 看」循环解释 Agent 为什么不直接改文件；六个角色分工表（LLM / Runtime / Tool / Permission / Skill / Hook）；上下文如何拼装、每一轮的 token 如何增长（含公式）；改代码与浏览器填表两条场景线的逐帧回放与 Mermaid 时序图；Command / Skill / Agent / MCP / Hook / Plugin 的边界对照；权限 / Hook / 沙箱三层护栏与 Hook 七事件；上下文压缩与失效症状；末尾附三张速查表。 |
| [Point-Based Graphics 逐章精读与公式详解](Point-Based%20Graphics%20逐章精读与公式详解.md) | 对 Gross & Pfister 主编《Point-Based Graphics》(2007) 按官方章节顺序逐章精读：历史、采集、基础与表示、数字处理、渲染、物理动画与精选专题，每章核心公式附逐符号详解，并附公式速查表、符号表与术语表。 |
| [Agent 定制机制与 CAD Agent 实战](agent-customization-and-cad-agent.md) | 工具类文档（Agent 三篇之三）：把 **Command / Skill / Agent / Hook / MCP** 等定制机制一次讲清——统一用「谁触发 / 上下文从哪来 / 影响谁 / 失效模式」四问定位，再给一张机制对照表与选型口诀；随后以「用 Agent 调用 AutoCAD 画图、改图、删图」为完整教学案例，从目录结构、`cad_tool.py` 骨架、`.claude/agents/cad.md`、`SKILL.md`、两个斜杠命令、`settings.json` + 护栏/审计 Hook、`.mcp.json` + MCP 服务器七步走通，配完整时序图、七个工程要点（工具收窄、护栏前置、审计留痕、失败可诊断）与验收清单。 |

> 各文档的 PDF 版本与同名 Markdown 文件位于同一目录，便于离线阅读与打印。
> 所有 PDF 均已写入**目录书签（outline）**，可在阅读器的书签面板中按层级跳转。

## 工具脚本

`scripts/` 目录下提供 Markdown → PDF 转换与 PDF 目录书签生成工具。

| 脚本 | 说明 |
|---|---|
| [`scripts/md_to_pdf.py`](scripts/md_to_pdf.py) | 一键把 Markdown 转为带书签的 PDF：Markdown → HTML（注入 KaTeX 公式与 Mermaid 图表）→ headless Edge/Chrome 打印 PDF → 调用书签脚本写入 outline。 |
| [`scripts/add_pdf_bookmarks.py`](scripts/add_pdf_bookmarks.py) | 为单个 PDF 生成目录书签：从同名 Markdown 解析 1~4 级标题，再按 PDF 字号（h1=36 / h2=28 / h3=24 / h4=20）识别标题行，两者对齐后写入 PDF outline。 |
| [`scripts/add_all_bookmarks.py`](scripts/add_all_bookmarks.py) | 批量处理：扫描仓库根目录下所有「同名 Markdown + PDF」文件对，逐个生成书签。 |

### 依赖

```bash
pip install pypdf markdown
```

### 用法

```bash
# 一键生成 PDF（含公式、图表与书签）
python scripts/md_to_pdf.py machine-learning-ten-algorithms-notes.md

# 单个文件（--dry 只预览前 15 个书签，不写入）
python scripts/add_pdf_bookmarks.py cnn-transformer-notes.md cnn-transformer-notes.pdf
python scripts/add_pdf_bookmarks.py feature-descriptors-notes.md feature-descriptors-notes.pdf --dry

# 批量处理全部文件对
python scripts/add_all_bookmarks.py
python scripts/add_all_bookmarks.py --dry
```

### 说明

- `md_to_pdf.py` 需本机安装 Edge 或 Chrome（headless 打印）；公式与图表依赖 CDN，首次渲染需联网。
- `md_to_pdf.py` 会在写入前检查 PDF 是否被阅读器占用，并在写入后校验文件是否真正更新，失败时以非零退出码结束。
- 书签脚本**原地**更新 PDF（先写 `<pdf>.tmp` 再替换），重复运行不会叠加旧书签。
- 标题在 PDF 中折行时会自动合并续行；行内代码 / 行内公式导致的字号混排也能正确判定层级。
- Windows 控制台默认 GBK，标题含生僻字时建议先执行
  `[Console]::OutputEncoding=[Text.Encoding]::UTF8`，否则打印可能乱码。
- 字号约定需与 Markdown → PDF 的导出样式一致；若导出工具不同，请调整脚本中的 `SIZE_TO_LEVEL`。

## 示例 Agent：`simple-cad-agent`

[`simple-cad-agent`](https://github.com/mu116699/simple-cad-agent) 是一个**可安装的示例 Agent**——它是
[《Agent 定制机制与 CAD Agent 实战》](agent-customization-and-cad-agent.md) 第 3 章「实战：做一个 CAD Agent」
的可运行落地实现，用六种机制（记忆文件 / Command / Skill / Agent / Hook / MCP）驱动 AutoCAD 无头出图。

**独立仓库**：`https://github.com/mu116699/simple-cad-agent`

```text
# Claude Code 2.1.275+ 一行装（会话里输入；装完 /reload-plugins）
/plugin install simple-cad-agent --marketplace mu116699/simple-cad-agent
```

```powershell
# 等价的 CLI 两步
claude plugin marketplace add mu116699/simple-cad-agent
claude plugin install simple-cad-agent@simple-cad-agent
```

```powershell
# 或者克隆后把仓库根当工作目录（记忆文件 CLAUDE.md 也生效）
git clone https://github.com/mu116699/simple-cad-agent.git
cd simple-cad-agent
```

- **不属于本仓库**：代码、配置、现场手册与踩坑记录都在那个独立仓库里，这里只留一行入口。
  写笔记与编译 PDF 的流程完全不受影响。
- 目录结构、两种安装方式的差别、七项验收、本机踩过的坑见该仓库的 `README.md` 与 `CLAUDE.md`。
- 画图、改图、删图只走 `scripts/cad/cad_tool.py` 这一条通路，不要手写 `.scr`、不要直连 `accoreconsole`。
- 自检：在该仓库里跑 `python scripts/cad/selfcheck.py`（`--offline` 可跳过需要 AutoCAD 的部分）。

## 许可说明

本项目采用 [MIT License](LICENSE) 授权。

Copyright (c) 2026 tianheju

你可以自由地使用、复制、修改、合并、发布、分发、再授权和/或销售本项目的副本，但需在副本或实质性部分中保留上述版权声明与许可声明。本软件按"原样"提供，不附带任何形式的明示或暗示担保。
