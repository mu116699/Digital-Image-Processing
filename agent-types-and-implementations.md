# Agent 类型、实现原理与产品横评

> 上一份文档 [agent-working-principles.md](./agent-working-principles.md) 讲的是**一条**主线：`分析上下文 → 思考 → 选工具 → 执行 → 收观察 → 迭代 → 呈现 → 总结`。那是**自主型 Agent（ReAct 范式）**的标准流程，但**只是其中一种**。
>
> 本文分两部分：
>
> - **上半部分（第 0–7 章）**：把 Agent 按"**谁在控制流程、状态放在哪、如何验证**"切成 11 类，逐类讲清**每一步做什么、为什么需要这一步、如何实现**（伪代码 + 关键机制 + 失效模式）。
> - **下半部分（第 8–12 章）**：横向对比 **Claude Code / ZCode / DeepSeek Harness / WorkBuddy** 四个产品各自支持哪些类型、用什么机制落地、边界在哪里。
>
> 其中 **2.4 节**与 **10.2 节**用一份**本机实测**展开：Agent 驱动 AutoCAD 2022 画相切图，连续 4 次失败（每次都返回退出码 0）后换技术路线成功。它说明了一个论文里不会讲的问题——**当外部程序连报错都不给你，"观察"这一步必须由 Agent 自己构造。**

---

## 目录

- [0. 先定坐标系：三个问题决定一切](#0-先定坐标系三个问题决定一切)
- [1. 类型地图与谱系](#1-类型地图与谱系)
- [2. T1 ReAct：自由交错的循环](#2-t1-react自由交错的循环)
  - [2.4 深入一步：「执行」黑盒外部程序](#24-深入一步执行黑盒外部程序时五个环节各要做什么)- [3. T2 显式控制流（Plan / Router / Pipeline）](#3-t2-显式控制流plan--router--pipeline)
- [4. T5–T6 多路径搜索（Self-Consistency / ToT / LATS）](#4-t5t6-多路径搜索self-consistency--tot--lats)
- [5. T7–T8 学习与适应（Reflexion / Voyager）](#5-t7t8-学习与适应reflexion--voyager)
- [6. T9–T11 组织形态（多智能体 / 长期记忆 / 训练式）](#6-t9t11-组织形态多智能体--长期记忆--训练式)
- [7. 一张表横评：11 类流程步骤 × 作用 × 实现 × 失效](#7-一张表横评11-类流程步骤--作用--实现--失效)
- [8. Claude Code 支持哪些类型、怎么实现](#8-claude-code-支持哪些类型怎么实现)
- [9. ZCode 支持哪些类型、怎么实现](#9-zcode-支持哪些类型怎么实现)
- [10. DeepSeek Harness 与 WorkBuddy](#10-deepseek-harness-与-workbuddy)
  - [10.2 WorkBuddy 的实测证据](#实测证据一次真实的-cad-调用)
- [11. 四产品总对比与选型](#11-四产品总对比与选型)
- [12. 速查表](#12-速查表)

---

## 0. 先定坐标系：三个问题决定一切

所有"Agent 类型"的差异，归根到底由三个问题决定：

| 问题 | 可选答案 | 决定了什么 |
|---|---|---|
| **Q1 谁决定下一步做什么？** | 模型每轮临场决定 / 写死的代码 / 脚本 / 另一个 Agent / 训练出的策略 | 灵活性 vs 可预测性 |
| **Q2 中间状态放在哪？** | 上下文窗口 / 外部变量 / 共享任务列表 / 文件与技能库 / 模型权重 | 成本、可恢复性、能否复现 |
| **Q3 怎么判断"做对了"？** | 环境事实（exit code、测试）/ 自评 / 多数投票 / 价值函数 / 训练奖励 | 是否能自纠、可靠性上限 |

把这三个问题画成一条轴：

```mermaid
flowchart LR
    A["写死代码 / 脚本<br/>Q1=代码"] --> B["显式控制流<br/>Q1=代码+少量模型决策"]
    B --> C["ReAct 自由循环<br/>Q1=模型（每轮）"]
    C --> D["多路径搜索<br/>Q1=模型+搜索算法"]
    D --> E["自我反思 / 技能库<br/>跨试次学习"]
    E --> F["训练式 Agent<br/>Q1=策略参数"]
    style A fill:#1b2028,stroke:#6b7684,color:#eee
    style C fill:#2d2440,stroke:#a78bfa,color:#eee
    style F fill:#142b22,stroke:#34d399,color:#eee
```

**越往左越可预测、越便宜；越往右越灵活、越贵、越难调试。** 产品工程实践几乎都落在中间三类里，再往上叠加学习层。

---

## 1. 类型地图与谱系

| 编号 | 类型 | 一句话 | 代表工作 | Q1 控制者 |
|---|---|---|---|---|
| **T0** | 单次推理（Reflex） | 一次输入一次输出，不循环 | 普通 LLM 调用 | 不适用 |
| **T1** | ReAct | 想→做→看 自由交错 | ReAct (arXiv 2210.03629) | 模型，每轮 |
| **T2** | 显式控制流 | 流程写死在代码里 | Plan-and-Solve Prompting（零样本）；编程框架里的 Plan-Router-Pipeline | 代码 |
| **T3** | 工具/插件化（MRKL） | 模型只做"路由到哪个模块" | MRKL Systems (arXiv 2205.00445) | 模型（路由器） |
| **T4** | 委派型（Subagent as Tool） | 把"另一个 Agent"当成一个工具调 | 产品工程实践（Claude Code Agent 工具等） | 父 Agent |
| **T5** | 并行采样 | 采多条路径再聚合 | Self-Consistency (arXiv 2203.11171) | 采样策略 + 投票 |
| **T6** | 树搜索 | 用搜索算法做前瞻与回溯 | LATS (arXiv 2310.04406)；ToT | MCTS |
| **T7** | 反思型 | 用语言反馈替代梯度更新 | Reflexion (arXiv 2303.11366) | 模型 + 记忆缓冲 |
| **T8** | 终生学习型 | 技能沉淀成可执行代码库 | Voyager (arXiv 2305.16291) | 课程 + 技能库 |
| **T9** | 多智能体协作 | 多个角色对话/分工 | AutoGen (2308.08155)、MetaGPT (2308.00352)、Generative Agents (2304.03442) | 群聊/编排器 |
| **T10** | 自主长时运行 | 后台常驻、事件驱动、慢思考 | 产品工程实践（agent view / 后台会话） | 事件 + 调度器 |
| **T11** | 训练式 | 用 RL 把行为烧进权重 | DeepSeek-R1 (2501.12948)、GRPO (2402.03300) | 策略参数 |

> 编号顺序按"控制权转移"排列：T1–T4 是**单 Agent 的控制方式**，T5–T6 是**在控制之上加搜索**，T7–T8 是**在搜索之上加学习**，T9–T11 是**在单 Agent 之上加组织与训练**。

> 选型建议一句话：**能写死就别交给模型（T2）**，**不确定但单步可解就用 T1**，**怕单步错就用 T5/T6**，**需要跨次改进就叠 T7/T8**，**真的需要并行/长时才上 T9/T10**。

```mermaid
flowchart LR
    ROOT["Agent 类型谱系"] --> CTRL["流程控制<br/>谁决定下一步"]
    ROOT --> LEARN["学习机制<br/>跨次改进"]
    ROOT --> ORG["组织形态<br/>多个体 / 长时 / 训练"]
    CTRL --> T2["T2 显式控制流"]
    CTRL --> T1["T1 ReAct"]
    CTRL --> T3["T3 MRKL 路由"]
    CTRL --> T4["T4 委派子代理"]
    CTRL --> T5["T5 并行采样"]
    CTRL --> T6["T6 树搜索"]
    LEARN --> T7["T7 Reflexion 反思"]
    LEARN --> T8["T8 Voyager 技能库"]
    ORG --> T9["T9 多智能体"]
    ORG --> T10["T10 长时后台"]
    ORG --> T11["T11 RL 训练"]
    style T1 fill:#2d2440,stroke:#a78bfa,color:#eee
    style T2 fill:#1a2b38,stroke:#4fc3f7,color:#eee
    style T7 fill:#3a2f14,stroke:#fbbf24,color:#eee
    style T9 fill:#3a1a2a,stroke:#f472b6,color:#eee
    style T11 fill:#142b22,stroke:#34d399,color:#eee
```

---

## 2. T1 ReAct：自由交错的循环

```mermaid
flowchart TD
    A["分析上下文<br/>任务 + 历史 + 观察"] --> B["思考<br/>本轮要做什么"]
    B --> C{"信息够了吗?"}
    C -->|"不够（高频）"| D["选工具<br/>动作 + 参数"]
    D --> E["执行<br/>Runtime 真实副作用"]
    E --> F["收观察<br/>结果/报错转文本"]
    F --> G["迭代<br/>追加历史，回到分析"]
    G --> A
    C -->|"够了"| H["呈现<br/>输出给用户"]
    H --> I["总结<br/>本轮结论 / 未完成事项"]
    style A fill:#1a2b38,stroke:#4fc3f7,color:#eee
    style B fill:#2d2440,stroke:#a78bfa,color:#eee
    style E fill:#3a2f14,stroke:#fbbf24,color:#eee
    style H fill:#142b22,stroke:#34d399,color:#eee
```

### 2.1 每一步的作用与实现

| 步骤 | 这一步到底在解决什么 | 怎么实现 | 省掉它会怎样 |
|---|---|---|---|
| **分析上下文** | 把"任务 + 已发生的事实"装进模型眼前 | 拼装：系统提示 + 工具 schema + 历史 + 观察 | 模型只能凭想象猜代码/页面状态 → 幻觉 |
| **思考** | 产生显式推理轨迹，抑制错误传播（ReAct 论文的核心发现） | 思维摘要写在同一条消息里（`thinking` / `reasoning_content`），或干脆只体现在工具选择上 | 多跳任务容易"跳到结论"，错误被后续动作继承 |
| **选工具** | 把"意图"压成**可执行的结构化值** | 工具 schema（名/参数/枚举）+ 结构化输出（JSON）/ 原生 function calling | 意图无法落地；或落地成自由文本，宿主解析失败 |
| **执行** | 唯一的真实副作用发生点 | Runtime 校验参数 → 权限/沙箱 → spawn 进程 / 读写文件 / CDP 调用 | 没有任何变化发生 |
| **收观察** | 把世界的反馈**翻译回模型能读的文本** | 截断超长输出、保留 exit code、错误分类（`HarnessError` 带 `code`） | 模型看不到报错 → 无法自纠；输出刷屏 → 烧掉预算 |
| **迭代** | 用事实替换假设；是 Agent 强于一次性生成的根因 | 追加历史后再次请求；设最大轮数 / token 预算 / 无进展检测 | 单轮做完 = 成本低但正确率差；不死循环需上限 |
| **呈现** | 面向人的交付：diff、报告、截图 | UI 卡片（diff/terminal/read/search）与文本分离 | 人得自己去翻日志 |
| **总结** | 交代改了什么、验证了什么、还剩什么风险 | 结构化收尾（改动/验证/风险）+ 未完成项写入待办 | 下次会话重复劳动 |

### 2.2 伪代码（最小可运行结构）

```python
def react_loop(task, tools, budget=30):
    history = [sys_prompt(tools), user(task)]
    for _ in range(budget):
        msg = llm(history, tool_schemas=tools.schemas())
        history.append(msg)
        if not msg.tool_calls:                 # 停止条件 1：无工具调用
            return msg.content                 #        呈现 + 总结
        for call in msg.tool_calls:
            spec = tools.lookup(call.name)
            try:
                args = spec.validate(call.arguments)   # 参数校验在模型之外
            except SchemaError as e:
                history.append(err_result(call.id, e)); continue
            verdict = policy.check(spec, args)         # allow / ask / deny
            if verdict == "deny":
                history.append(err_result(call.id, "denied")); continue
            result = spec.execute(args)                # 执行：唯一副作用点
            history.append(render(call.id, result))    # 收观察：规范化后回灌
    return give_up(history)                    # 停止条件 2：预算耗尽
```

### 2.3 实现要点与失效模式

- **无状态重放**：每轮都把完整历史重新喂给模型，这是 ReAct 简单、可复现、也贵的根源。
- **观察质量 > 模型质量**：同样的模型，`exit code` + 末 40 行比"执行成功"四个字有用得多。
- **失效模式**：① 无进展打转（同一工具同参数重复）；② 观察被截断后关键信息丢失；③ 工具太多导致选错（工具描述本身吃 token）。
- **缓解手段**：无进展检测、并行工具调用、工具按需加载（Skill 渐进披露）。

### 2.4 深入一步：「执行」黑盒外部程序时，五个环节各要做什么

表 2.1 把执行当成一步，但**驱动不可控的外部程序**（CAD、EDA、排版软件、老 ERP、没有 `--json` 的商业 CLI）时，"执行"内部还要再分五步，而且宿主帮不上忙。以下用同一份实测案例展开：**Agent 调用 AutoCAD 2022 的 `accoreconsole.exe` 画一个 300×200 矩形 + R=100 相切圆**（完整复盘见 [agent-working-principles.md 第 6.6 节](./agent-working-principles.md)）。

| 环节 | 作用 | 实现 | 本例实测 |
|---|---|---|---|
| **环境探测** | 避免用"通用默认值"猜错 | 搜可执行文件、跑 `/?`、读版本与语言 | 装 `D:\Program Files\Autodesk\AutoCAD 2022`，**中文界面**，`S.51.0.0` |
| **造基线输入** | 先让"空任务"能通，再谈业务 | 从模板复制作业载体文件 | `acad.dwt` → `plan.dwg`（31,540 字节） |
| **构造输入** | 把意图编码成程序能接受的格式 | 脚本/配置文件；**注意编码与换行** | `.scr` 必须 **CRLF**；LF 被整段沉默忽略 |
| **执行** | 真实副作用点 | `spawn` 子进程，仅拿 stdout/exit code | 4 次失败**全部返回 0** |
| **验收** | 把"进程没崩"升级为"事情做成了" | 三层：产物粗验 → 内容读回 → 数值断言 | 大小 31540→32468；读回 2 个实体；3 处 `dist == R` |

**为什么这五步不能省**：通用工具（`Read`/`Edit`/`Bash`/浏览器）的反馈是**为机器设计的**——报错带文件行号、DOM 快照结构化。黑盒程序的反馈是**为人设计的**，甚至干脆没有。此时 `观察` 不能被动等待，必须由 Agent 主动构造：

```mermaid
flowchart LR
    A["意图"] --> B["构造输入<br/>编码 + 换行 + 语言"]
    B --> C["spawn 执行"]
    C --> D["只拿到 exit code<br/>+ 日志尾巴"]
    D --> E["L1 产物粗验<br/>存在 / 大小 / 时间戳"]
    E --> F["L2 独立脚本<br/>读回成文本"]
    F --> G["L3 数值断言<br/>dist == R ?"]
    G -->|"不通过"| H["定位：日志 / 字节 / 编码"]
    H --> A
    G -->|"通过"| OK["可交付"]
    style A fill:#2d2440,stroke:#a78bfa,color:#eee
    style C fill:#3a2f14,stroke:#fbbf24,color:#eee
    style F fill:#1a2b38,stroke:#4fc3f7,color:#eee
    style OK fill:#142b22,stroke:#34d399,color:#eee
    style H fill:#3a1a1a,stroke:#f87171,color:#eee
```

**本例四次失败的分类**，正好落在这五步上：

| # | 失败 | 归属环节 | 是否"重试就能好" |
|---|---|---|---|
| 1 | `/i` 指向不存在的 dwg → 只打印 Usage，**exit 0** | 造基线输入 | 否，要补前置条件 |
| 2 | 脚本用 LF 换行 → 一行都没执行，**exit 0** | 构造输入 | 否，属格式约束 |
| 3 | 中文版 `_-LAYER` 下单独输入 `M` → `未知命令` | 构造输入（本地化） | 否，参数换顺序也解不了 |
| 4 | 换技术路线：命令行 → LISP `entmake` 直接建实体 | 执行方式 | **这才是解法** |

> 对 T1 的补充：ReAct 论文里的"观察"假设环境**会给出信息**（文本游戏、维基检索）；真实世界里大量工具**不给**。所以工业级 Agent 的 `观察` 步骤必须包含一个子能力——**自建观测**：读产物、写校验脚本、做数值断言。**能自建观测的 Agent，才能操作黑盒。**

---

## 3. T2 显式控制流（Plan / Router / Pipeline）

**把"下一步做什么"从模型手里拿回来，交给代码。**

```mermaid
flowchart LR
    S["输入"] --> R{"意图路由"}
    R -->|"代码类"| S1["步骤1 检索"]
    R -->|"数据类"| S2["步骤2 查询"]
    S1 --> P["固定流水线<br/>步骤之间强校验"]
    S2 --> P
    P --> V{"校验通过?"}
    V -->|"否，最多重试 N 次"| S1
    V -->|"是"| O["输出"]
    style R fill:#1a2b38,stroke:#4fc3f7,color:#eee
    style P fill:#2d2440,stroke:#a78bfa,color:#eee
    style O fill:#142b22,stroke:#34d399,color:#eee
```

### 3.1 三种典型形态

| 形态 | 做法 | 实现要点 | 适用 |
|---|---|---|---|
| **Plan-then-Execute** | 先出完整计划，再逐步执行；执行中一般不改计划 | 计划必须是**可校验结构**（步骤列表 + 依赖），而不是散文；每步产物落盘 | 步骤可预知的长流程（发布、迁移、报表） |
| **Router** | 先分类，再走不同分支 | 分类器可以是小模型/规则/embedding 检索；错分成本的代价要低 | 客服分流、工具选择（MRKL，见 T3） |
| **Pipeline** | 固定步骤链，每步强校验 | 每步都有 schema 与断言；失败重试有上限 | 数据清洗、文档生成、代码审查流水线 |

> **Plan-and-Solve Prompting**（arXiv 2305.04091）是这一思想的纯提示词版本：先写"计划"把任务拆成子任务，再"按计划求解"。它是**零样本**的，因此容易误以为它是 T1；但它考察的是"是否先制定计划"，差别在于**计划被显式写出并约束后续步骤**。

### 3.2 为什么工程上偏 T2？

$$
P(\text{正确})_{\text{pipeline}} = \prod_{i=1}^{n} P(\text{第 } i \text{ 步正确}) \quad\text{vs}\quad P(\text{正确})_{\text{ReAct}} = \text{随轮数衰减的经验值}
$$

$n$：固定步骤数；$\prod_i$：各步独立正确率的乘积；ReAct 侧没有闭式，只能靠预算截断与观察质量控制衰减。

结论：**步骤确定性高时，T2 的方差远小于 T1**；但步骤不确定（缺陷在哪、页面长什么样）时，T2 会"计划得头头是道、执行得步步落空"。

---

## 4. T5–T6 多路径搜索（Self-Consistency / ToT / LATS）

### 4.1 T5 Self-Consistency：不是让 Agent 更聪明，而是让答案更稳

采样 $m$ 条推理路径，对最终答案做边缘化投票：

$$
\hat{a} = \arg\max_{a} \sum_{i=1}^{m} \mathbb{1}\!\left[\,a_i = a\,\right]
$$

$m$：采样条数（论文常用 40 左右）；$a_i$：第 $i$ 条路径给出的答案；$\mathbb{1}[\cdot]$：指示函数。

**实现**：同一 prompt 配 `temperature > 0` 采样多次 → 抽取每条路径的最终答案 → 众数。**作用**：抵消单路径的偶发错误；**代价**：线性增加 token，且只对"有唯一正确答案"的任务有效（写作、开放问答没法投票）。

### 4.2 T6 ToT / LATS：把循环变成树

```mermaid
flowchart TD
    R["根：初始状态"] --> N1["候选动作 A"]
    R --> N2["候选动作 B"]
    R --> N3["候选动作 C"]
    N1 --> E1["扩展 + 评估"]
    N2 --> E2["扩展 + 评估"]
    N3 --> E3["评估：低分"]
    E3 -.->|"剪枝"| X["放弃此分支"]
    E1 --> PICK["按上置信界选下一个节点"]
    E2 --> PICK
    PICK --> R2["继续展开 / 回溯"]
    style PICK fill:#3a2f14,stroke:#fbbf24,color:#eee
    style X fill:#3a1a1a,stroke:#f87171,color:#eee
```

**LATS（arXiv 2310.04406）** 把 MCTS 用在语言 Agent 上，四个机制值得记住：

| 机制 | 作用 | 实现 |
|---|---|---|
| **节点扩展** | 一次生成多个候选动作 | 对同一状态采样 $k$ 个 action |
| **价值函数** | 估计"这条路值不值得走" | LM 自评打分（0–1），或环境真实奖励 |
| **自反思** | 失败分支生成"下次不要这样做"的文字 | 失败轨迹 + 反馈 → 反思文本，挂在回溯点上 |
| **真实环境反馈** | 程序员/网页环境天然有奖励 | 跑测试、执行点击后读页面 |

树选择公式（UCT）：

$$
a^\* = \arg\max_{a} \; Q(s,a) + c\sqrt{\frac{\ln N(s)}{N(s,a)}}
$$

$Q(s,a)$：节点 $a$ 的平均价值；$N(s)$：父节点访问次数；$N(s,a)$：子节点访问次数；$c$：探索常数（越大越敢试新分支）。

**工程现实**：T6 的 token 成本通常是 T1 的 5–20 倍。产品里很少整棵树跑，常见的是**局部化**：只在关键分叉（选了哪个方案、改了哪个文件）上做 2–3 分支采样 + 交叉验证。

---

## 5. T7–T8 学习与适应（Reflexion / Voyager）

### 5.1 T7 Reflexion：不更新权重，更新"记忆里的教训"

```mermaid
flowchart LR
    T["尝试第 k 次<br/>ReAct 跑任务"] --> F["拿到反馈<br/>测试结果/环境信号"]
    F --> J{"成功?"}
    J -->|"是"| DONE["结束"]
    J -->|"否"| RF["自反思<br/>写一段教训文字"]
    RF --> MEM["放入情景记忆缓冲"]
    MEM --> T2["第 k+1 次尝试<br/>教训进上下文"]
    T2 --> T
    style RF fill:#3a2f14,stroke:#fbbf24,color:#eee
    style MEM fill:#1a2b38,stroke:#4fc3f7,color:#eee
    style DONE fill:#142b22,stroke:#34d399,color:#eee
```

**关键点**：反思文本**只在同一任务的重试之间生效**（episodic，情景级）。论文报告 HumanEval 上 pass@1 从 80% 提到 91%——但这是**多次尝试**的累计效果，不是单次变强。

**实现**：`if failed: reflection = llm(轨迹 + 反馈 + "为什么失败/下次改什么")`，把 `reflection` 追加进下一次尝试的上下文。生产环境要**限制反思条数**，否则上下文被历史教训挤爆。

### 5.2 T8 Voyager：把能力沉淀成可执行资产

| 组件 | 作用 | 实现 |
|---|---|---|
| **自动课程** | 决定"下一步该学什么" | 根据当前状态与已完成技能，由模型提出下一个难度合适的任务 |
| **技能库** | 存可复用的**代码**（不是文本） | 每完成一个任务，把验证过的程序存进库，附自然语言描述 + embedding 索引 |
| **迭代提示** | 用执行错误与自验证修代码 | 环境反馈 + 执行异常 + 自检，框架内继续修 |

> **同一思想在产品上的落点**：Claude Code 的 Skill、ZCode 的 Skill、DeepSeek Harness 的工具插件，本质都是"把经验固化成可复用资产"——区别只是**沉淀的是文本还是代码**。

---

## 6. T9–T11 组织形态（多智能体 / 长期记忆 / 训练式）

### 6.1 T9 多智能体：四种协调拓扑

```mermaid
flowchart TB
    subgraph S1["① 层级（Lead 派活）"]
        L1["Lead"] --> W1["Worker A"]
        L1 --> W2["Worker B"]
    end
    subgraph S2["② 群聊（轮流发言）"]
        C1["Planner"] --- C2["Coder"]
        C2 --- C3["Reviewer"]
        C3 --- C1
    end
    subgraph S3["③ 流水线（SOP 分工）"]
        P1["产品经理"] --> P2["架构师"]
        P2 --> P3["工程师"]
        P3 --> P4["测试"]
    end
    subgraph S4["④ 共享黑板"]
        B1["共享任务列表"] --- B2["任意 Agent 认领"]
    end
    style L1 fill:#3a2f24,stroke:#fb923c,color:#eee
    style C1 fill:#3a1a2a,stroke:#f472b6,color:#eee
    style P1 fill:#1a2b38,stroke:#4fc3f7,color:#eee
    style B1 fill:#3a2f14,stroke:#fbbf24,color:#eee
```

| 拓扑 | 代表 | 协调靠什么 | 主要风险 |
|---|---|---|---|
| 层级 | 产品里的 Subagent / Agent Teams | 父级分派 + 子级汇报 | 汇报丢信息（只回摘要） |
| 群聊 | **AutoGen**（2308.08155） | 可定制的对话模式；Agent 之间直接说话 | 串话、成本爆炸、无限互推 |
| 流水线 | **MetaGPT**（2308.00352） | 把 SOP 编码成提示词序列；中间产物结构化 | SOP 不适配时级联崩溃 |
| 共享黑板 | Agent Teams 的共享任务列表 | 认领 + 状态同步 | 重复劳动、死锁 |

**Generative Agents**（2304.03442）提供了另一条线：**长期记忆**。核心是"观察 → 记忆流 → 反思 → 规划 → 检索"，用重要性 × 时间衰减 × 相关性的加权和决定"此刻该想起什么"：

$$
\text{score}(m) = \alpha\,\text{rel}(q,m) + \beta\,\text{imp}(m) + \gamma\,\text{rec}(m)
$$

$m$：记忆条目；$\text{rel}$：与当前问题的相关度（通常用向量检索）；$\text{imp}$：当时记录的重要性评分；$\text{rec}$：时间新近度（指数衰减）；$\alpha,\beta,\gamma$：权重。

### 6.2 T10 自主长时运行

特征：**后台常驻、事件驱动（不靠轮询）、可中断恢复、跨会话记忆**。

| 需求 | 实现 |
|---|---|
| 不阻塞对话 | 后台会话/进程 + 完成事件通知 |
| 状态可恢复 | 会话日志（append-only）+ 检查点 |
| 不重复劳动 | 外部化待办（Todo 列表 / 共享任务板） |
| 慢思考 | 定期压缩上下文；长任务拆成子任务 |

### 6.3 T11 训练式：把行为烧进权重

- **PPO**（1707.06347）：用裁剪的代理目标做稳定策略梯度。
- **GRPO**（2402.03300）：去掉价值网络，用**同组采样**的相对优势估计基线，省一半显存。
- **DeepSeek-R1**（2501.12948）：大规模 RL 后训练，让"长链思考 + 自我验证"成为**默认行为**；并在 API 层把思维链以 `reasoning_content` 暴露出来。

> **对产品的影响**：T11 通常不是产品选配，而是**底座模型的出厂属性**。但产品要决定"要不要把思考过程吐出来、思考内容是否回传上下文"——这直接影响 T1 的观察质量与成本（见 10 章）。

## 7. 一张表横评：11 类流程步骤 × 作用 × 实现 × 失效

"步骤"列用该类型的**标准骨架**；"作用"列回答**为什么需要这一步**；"实现"列为落地手段；"失效"列是这一步省掉/做错时的典型症状。

### T1 ReAct

| 步骤 | 作用 | 实现 | 失效 |
|---|---|---|---|
| 分析上下文 | 让模型知道"世界现状" | 系统提示 + 工具 schema + 历史 + 观察 | 凭空猜细节 → 幻觉路径 |
| 思考 | 显式推理抑制错误继承 | thinking / reasoning 通道 | 跳到结论，错误被后续动作放大 |
| 选工具 | 意图 → 可执行结构 | JSON schema / function calling | 参数越界、工具选错 |
| 执行 | 唯一副作用点 | 校验 → 权限 → 沙箱 → 真实进程 | 误操作、越界写入 |
| 收观察 | 事实回灌 | 截断 + 保留 exit code + 错误码 | 看不到报错 → 无法自纠 |
| 迭代 | 用事实替换假设 | 追加历史重发；轮数/预算上限 | 打转、成本失控 |
| 呈现 | 面向人交付 | diff/terminal/卡片视图 | 人得自己翻日志 |
| 总结 | 交代改动与风险 | 结构化收尾 | 下次重复劳动 |

### T2 显式控制流

| 步骤 | 作用 | 实现 | 失效 |
|---|---|---|---|
| 路由 | 把问题分到正确分支 | 规则/小模型/embedding 分类 | 错分 → 整条流水线白跑 |
| 制定计划 | 把任务拆成可校验单元 | 步骤列表 + 依赖 + 产物路径 | 计划漂亮但不可执行 |
| 逐步执行 | 每步职责单一 | 代码调用（可含 LLM 节点） | 单步脆弱 → 级联失败 |
| 步间校验 | 阻止错误向下传播 | schema + 断言 + 测试 | 错误静默传到末端 |
| 有限重试 | 抗瞬时故障 | 指数退避 + 最大次数 | 无限重试烧钱 |
| 汇总输出 | 统一交付格式 | 模板渲染 | 人工再整理 |

### T4 委派型

| 步骤 | 作用 | 实现 | 失效 |
|---|---|---|---|
| 判断是否值得委派 | 控制主上下文膨胀 | 模型按 description 决策 | 该委派没委派 → 主上下文爆 |
| 构造子任务 | 给足必要上下文但不多给 | 任务描述 + 工具子集 + 模型选择 | 上下文不足 → 子代理瞎找 |
| 子循环执行 | 独立上下文内完成 | 独立会话 / 独立进程 | 子代理越权改动 |
| 只回报告 | 结果摘要回主上下文 | 结构化报告 + 引用 | 关键细节丢失，主代理需重查 |

### T5–T6 采样与搜索

| 步骤 | 作用 | 实现 | 失效 |
|---|---|---|---|
| 采样 | 覆盖多种推理路径 | temperature / top_p | 路径同质化，投票无意义 |
| 评分/价值 | 判断分支优劣 | LM 自评、环境奖励 | 自评虚高 → 选错分支 |
| 聚合 | 得出更稳的结论 | 投票 / UCT 选择 | 开放任务无法聚合 |
| 回溯 | 放弃死路 | 剪枝 + 反思文本 | 不剪枝 → 成本爆炸 |

### T7–T8 学习层

| 步骤 | 作用 | 实现 | 失效 |
|---|---|---|---|
| 收集反馈 | 知道哪里不对 | 测试、exit code、环境信号 | 反馈模糊 → 反思空转 |
| 自反思 | 生成可复用的教训 | 反思文本写入情景记忆 | 反思与问题无关，污染上下文 |
| 复用资产 | 避免重复试错 | 技能库（代码）+ 检索索引 | 库里垃圾技能被反复调用 |

---

## 8. Claude Code 支持哪些类型、怎么实现

### 8.1 支持矩阵

| 类型 | 是否支持 | 落地机制 |
|---|---|---|
| T1 ReAct | 支持（主循环） | Agent loop + 内置工具；思维可见 |
| T2 显式控制流 | 支持 | **Plan mode**（`plan` 权限模式，只读调研后再改）、**动态工作流**（脚本编排）、`/batch` |
| T3 路由/扩展 | 支持 | **Skills**（按描述按需加载）、**MCP server** 注册外部工具、插件 |
| T4 委派 | 支持 | **Subagents**：`Agent` 工具 + `subagent_type`；内置 Explore / Plan / general-purpose / claude |
| T5 采样 | 间接 | 多会话/多次运行；产品未暴露"投票"原语 |
| T6 树搜索 | 不支持 | 无内置 MCTS；可用动态工作流自建交叉验证 |
| T7 反思 | 支持（工程化） | 测试失败 → 自修 → 重跑（失败驱动回路）；`Stop` hook 可强制"没过测试不准停" |
| T8 技能沉淀 | 支持 | Skills 目录（含脚本）；`~/.claude/skills`、项目 `.claude/skills` |
| T9 多智能体 | 支持 | **Subagents**（层级）+ **Agent teams**（实验性，lead + teammates + 共享任务列表 + 互发消息）+ **动态工作流**（脚本跑几十到上百个 subagent） |
| T10 长时后台 | 支持 | **agent view**（`claude agents`，多后台会话/peek/attach）、跨会话消息、云端 Projects |
| T11 训练式 | 不适用 | 由底座模型决定；产品不训练 |

### 8.2 关键实现细节

**① Subagent 的定义方式是"Markdown + YAML frontmatter"**

```markdown
---
name: code-reviewer
description: Reviews code for quality and best practices
tools: Read, Glob, Grep
model: sonnet
---

You are a code reviewer. Analyze the code and provide actionable feedback.
```

- 正文成为**子代理的系统提示**（不是 Claude Code 的主系统提示）。
- `tools` 限定子代理能看到哪些工具 → 实现"只读审查员"。
- `model` 可以指定更便宜的模型（如 haiku）→ **成本路由**。
- description 会常驻主上下文，用来让父模型判断"何时委派"；官方文档提到所有自定义 subagent 的 description 合计超过 15,000 token 会告警——这说明**描述本身就是上下文预算的一部分**。

**② 优先级与作用域**：Managed（组织级，最高）> `--agents` CLI > 项目 `.claude/agents/` > 用户 `~/.claude/agents/` > 插件 `agents/`。同名取高优先级；定义文件热更新（几秒内生效，无需重启）。

**③ 并行三种形态的差别**（官方 `agents` 文档的对照）：

| | Subagents | Agent teams | 动态工作流 |
|---|---|---|---|
| 上下文 | 独立；结果回调用者 | 独立；完全自主 | 脚本变量之间 |
| 通信 | 回结果（命名的可互发消息） | teammates 直接互发 | 脚本书写编排 |
| 谁决定下一步 | Claude（逐轮） | Lead（逐轮） | **脚本** |
| 规模 | 每轮几个 | 少量长时同伴 | 单次几十到上百 |
| 成本 | 低（只回摘要） | 高（每人一个实例） | 中高（但主上下文只留最终答案） |

> **一个重要的工程判断**：动态工作流把"计划"从模型搬到代码，因此中间结果不占主上下文、可断点续跑、可加入"对抗式交叉验证"。这是 T2 与 T9 的混合形态。

**④ 权限模式（决定了 T1 每轮是否被打断）**

| 模式 | 免询问范围 | 用途 |
|---|---|---|
| `default`（manual） | 只读工作区文件等 | 敏感代码 |
| `acceptEdits` | 读 + 文件编辑 + 常见文件命令 | 边看边改 |
| `plan` | 只读（另有 classifier 批准的只读命令） | 先调研 |
| `auto` | 全部，后台由**第二个模型（classifier）**审查 | 长任务、减少打断 |
| `dontAsk` | 只放行预批准工具，其余一律拒 | CI / 脚本 |
| `bypassPermissions` | 全部（少数例外，如关键路径 `rm`） | 仅隔离容器 |

注意：`deny` 规则**在所有模式下都生效**（含 `bypassPermissions`），而 `allow` 规则在 `bypassPermissions` 下无效。

**⑤ Hooks 覆盖面极广**（官方 hooks 参考列出的事件远多于七个）：按会话（`SessionStart`/`SessionEnd`）、按回合（`UserPromptSubmit`/`Stop`/`StopFailure`/`Interrupt`）、按每次工具调用（`PreToolUse`/`PostToolUse`/`PostToolUseFailure`/`PostToolBatch`）、子代理（`SubagentStart`/`SubagentStop`）、任务（`TaskCreated`/`TaskCompleted`）、上下文压缩（`PreCompact`/`PostCompact`）、工作区（`WorktreeCreate`/`WorktreeRemove`/`CwdChanged`/`DirectoryAdded`/`FileChanged`）等；还支持 **prompt hook 与 agent hook**——用模型做判断，补齐"规则写不出来但需要判断"的地带。

---

## 9. ZCode 支持哪些类型、怎么实现

> 依据 [agent-working-principles.md](./agent-working-principles.md) 第 8–9 章整理的产品机制（Command / Skill / Agent / Hook / MCP / Plugin / 权限 / 子代理），以及本机配置现状。

### 9.1 支持矩阵

| 类型 | 是否支持 | 落地机制 |
|---|---|---|
| T1 ReAct | 支持（主循环） | 工具集 + 权限 + Hook 的七事件注入点 |
| T2 显式控制流 | 支持（轻量） | **Command**（`/review`、`/check` 等提示词模板，一句话触发固定流程）、**Plan 模式**（`EnterPlanMode` → `ExitPlanMode`） |
| T3 路由 | 支持 | **Skill** 渐进披露（只常驻 name + description）、**MCP** 工具（`mcp__server__tool`） |
| T4 委派 | 支持 | **Agent 工具** + `subagent_type`（`Explore` / `general-purpose` 等），子代理独立上下文，只回报告 |
| T5 采样 | 间接 | 无内置投票；可并行多个子代理再由主模型综合 |
| T6 树搜索 | 不支持 | 无内置搜索原语 |
| T7 反思 | 支持（工程化） | 失败驱动回路（跑测试 → 读错 → 改 → 重跑）+ `PostToolUseFailure` Hook 可自动收集错误 |
| T8 技能沉淀 | 支持 | `SKILL.md` + 脚本 + 资源（`~/.zcode/skills`、工作区 `.zcode/skills`、插件技能） |
| T9 多智能体 | 支持（层级） | 主代理 → 子代理；多个互不依赖的子任务可并行启动。**无** teammates/共享任务板式的对等协作 |
| T10 长时后台 | 支持 | 后台 Bash/命令 + 完成事件通知；Todo 外置进度 |
| T11 训练式 | 不适用 | 模型可换（如 `new-provider/glm-5.x`），产品不训练 |

### 9.2 关键实现细节

**① 七类"扩展点"分层非常清晰**（这是 ZCode 最值得借鉴的设计）：

| 层 | 机制 | 是否执行代码 | 何时进入上下文 |
|---|---|---|---|
| 规则层 | 用户级 / 工作区 `AGENTS.md` | 否 | 每次请求常驻 |
| 快捷层 | Command（`.md` + frontmatter，`$ARGUMENTS`/`$1`） | 否 | 用户 `/name` 时展开 |
| 知识层 | Skill（`SKILL.md` + 脚本） | 否（脚本另走工具） | 名称常驻，正文按需 |
| 能力层 | Tool / MCP | 是 | 定义常驻 |
| 强制层 | Hook（七个事件、退出码 0/2、可返回 allow/ask/deny、可注入 `additionalContext`） | 是（不经模型） | 不进上下文 |
| 容器层 | Plugin（skills/commands/hooks/agents/mcpServers 打包） | 否 | 不直接进入 |
| 边界层 | 权限模式（plan/build/edit/yolo/guarded）+ 沙箱 | 不适用 | 不适用 |

**② 七事件比 Claude Code 窄，但"够用且确定"**：`SessionStart`、`UserPromptSubmit`、`PreToolUse`、`PermissionRequest`、`PostToolUse`、`PostToolUseFailure`、`Stop`。匹配器是**大小写敏感正则**匹配工具名；退出码 `2` 表示阻断；配置文件需显式 `hooks.enabled: true`。

**③ Command ≠ Skill ≠ Agent 的分工**（正好对应 T2 / T3 / T4）：
- **Command**：用户触发（`/name`），是**用户的提示词**。
- **Skill**：模型按语义触发，是**技能的知识**。
- **Agent**：主模型触发，会**另起一个模型循环**，是**子代理的循环**。

**④ ZCode 的浏览器能力是 T3+T4 的组合样板**：`control-browser` 技能给流程与红线（知识层），`mcp__node_repl__js` 给执行能力（能力层），每次调用都是新 JS 内核（无状态），靠"快照 → 定位 → 动作 → 观察"完成 T1 循环。

---

## 10. DeepSeek Harness 与 WorkBuddy

### 10.1 DeepSeek Harness：把 Agent 做成"可插拔的运行时"

> 官方定位：**"用于构建 Agent Harness 的插件化 SDK"**（`dsh`），提供 Web UI、CLI 与 Python SDK；底层用 Cordis 插件框架。

**架构要点**：

```mermaid
flowchart TB
    subgraph CORE["Cordis 运行时（ctx）"]
        direction LR
        S1["ctx.tools<br/>ToolRuntime"]
        S2["ctx.llm<br/>LLM Service"]
        S3["ctx.agents<br/>Agent Service"]
        S4["ctx.jobs<br/>后台任务"]
        S5["ctx.shell<br/>Bash 能力"]
    end
    P1["插件：defineTool<br/>read_file / bash / edit"] -.inject.-> CORE
    P2["插件：LLM 适配器<br/>OpenAI/Anthropic/Gemini 协议"] -.inject.-> CORE
    P3["插件：Agent / 子代理"] -.inject.-> CORE
    P4["插件：策略门禁<br/>tools/pre-execute"] -.inject.-> CORE
    style CORE fill:#1a2b38,stroke:#4fc3f7,color:#eee
    style P1 fill:#2d2440,stroke:#a78bfa,color:#eee
    style P4 fill:#3a2f14,stroke:#fbbf24,color:#eee
```

| 类型 | 是否支持 | 落地机制 |
|---|---|---|
| T1 ReAct | 支持（主循环） | Agent 可读改工作区文件、运行命令；工具注册进系统提示 |
| T2 显式控制流 | 支持（可编程） | 在 `tools/execute`、策略钩子里加截止时间/重试/指标；插件内写流程 |
| T3 路由 | 支持 | 工具 schema 自动进系统提示；**PTC mode** 下所有工具可通过 `await tools.<name>(args)` 程序化调用 |
| T4 委派 | 支持 | **`ctx.agents` 服务**；实现细节属框架内部（文档未展开子代理定义格式） |
| T5 采样 | 间接 | 可多 provider 并跑 |
| T6 搜索 | 不支持 | 无内置 |
| T7 反思 | 支持（工程化） | 工具失败收敛为带 `code` 的 `HarnessError`；`tools/post-execute` 可附加模型可见上下文 |
| T8 沉淀 | 支持 | 插件即资产：`dsh-tool-fs` / `dsh-tool-bash` 等三包结构（Definition / Provider / Consumer） |
| T9 多智能体 | 部分 | 有 Agent 服务与后台任务（`ctx.jobs.start`）；未见对等 teammates 文档 |
| T10 长时后台 | 支持 | `ctx.jobs`：`run_in_background`、`job_kill`、owner cleanup、输出环 |
| T11 训练式 | 底座提供 | 模型侧提供 thinking mode、`reasoning_effort`（low/high/max 等）与 `reasoning_content` |

**DeepSeek 特有的三个工程约束（很容易踩）**：

1. **`reasoning_content` 回传规则**：请求**带 `tools`** 时，所有历史轮次的 `reasoning_content` **必须**回传（否则 API 返回 400）；**不带 `tools`** 时则会忽略、不拼入上下文。这直接决定 T1 循环里"思考要不要进历史"。
2. **thinking mode 与采样参数互斥**：thinking 模式下 `temperature` / `presence_penalty` / `frequency_penalty` 传入不报错但**无效**。
3. **工具执行的身份不可变**：注册表把 `arguments` 物化为分离 JSON 并冻结，分配不透明 `exec.token`；`args` 只读；取消走 `exec.signal`（统一记作 `TOOL_ABORTED`）。这是"把 T1 的执行步骤做成可审计"的典型做法。

**能力分层的三包范式**（Definition / Provider / Consumer）值得单独记；以 Bash 为例：

```text
dsh-shell (定义请求/结果类型) ← dsh-bash-local (本地执行实现)
                              ← dsh-tool-bash (注册成模型可调工具)
```

换执行后端（本地 / 远程 / 沙箱）只替换 Provider，工具定义与调用方不变。

### 10.2 WorkBuddy

**已核实**：WorkBuddy 是**腾讯云**的办公向 AI Agent 桌面应用（Windows / macOS；与 CodeBuddy 同一套文档站，`workbuddy.ai` / `workbuddy.cn` 只是品牌与区域差异）。产品描述是"运行在用户指定的文件夹上，读取其中的 PDF、Word、Excel、图片，一句话得到报告/演示/表格"。

**未找到**：公开文档站里**没有**发布"Agent 类型 / 子代理定义 / Hook 事件表 / 权限模式"这类实现级说明；`/docs` 直接重定向到 CodeBuddy 的文档首页。

因此下表只能用**公开信息 + 同类产品架构推断**，并明确标注。

| 类型 | 判断 | 依据 / 说明 |
|---|---|---|
| T1 ReAct | 已实测 | 主循环 + 通用 Shell 工具；见 10.2 的 AutoCAD 实盘：4 次失败均返回 0，靠**产物粗验 + 脚本读回 + 数值断言**才判定成功 |
| T2 显式控制流 | 支持 很可能 | 办公产出（报告/PPT/表格）通常是固定模板流水线 |
| T3 工具/扩展 | 支持 很可能 | 与 CodeBuddy 共用生态，支持 MCP / 插件是一致预期（**未在公开文档中确认**） |
| T4 委派 | 不确定 | 未见子代理配置文档 |
| T5/T6 | 不支持 | 办公场景无收益 |
| T7 反思 | 已实测（局部） | 失败驱动换路线：文件缺失 → 转换行 → 判本地化 → 改用 `entmake`；有诊断，未见"反思文本写回记忆"的证据 |
| T8 技能 | 不确定 | 若有，形态应接近 Skill/插件 |
| T9 多智能体 | 不确定 | 可能有"多角色办公流水线"（产品演示性质），实现未公开 |
| T10 后台 | 部分 | 桌面应用天然可后台跑长任务（未在本例中出现） |
| T11 训练式 | 未知 | 底座模型未公开 |

> 诚实结论：WorkBuddy 是一个**面向办公场景的垂直化 Agent 产品**——它把 T1 + T2 包装成"一句话产出成品"。要判断它究竟支持哪些 T4/T8/T9 能力，**只能以官方文档/设置界面为准**，本文不做猜测性断言。

#### 实测证据：一次真实的 CAD 调用

上面全是推断，但有一次**可复盘的实测**：让 WorkBuddy 在本机 AutoCAD 2022 上画一个 300×200 矩形 + R=100 相切圆。从这次记录里能**确认**下面的能力（其余仍属推断）：

| 观察到的事实 | 能确认的能力 | 对应类型 |
|---|---|---|
| 自主执行 `PowerShell` 搜索 `accoreconsole.exe`，发现装在 D 盘 | 通用 Shell 工具 + 环境探测 | T1 + T3 |
| 纯推理算出圆心与切点，再写脚本 | 推理与代码生成同处一条循环 | T1 |
| 被 `exit 0` 误导前的**主动产物校验**（大小 31540→32468、时间戳） | **有"验证产物"的行为，而非只看退出码** | T1（"观察"自建） |
| 又跑**独立 LISP 脚本**把实体读回、判定 3 处 `TANGENT` | **会构造二次观测**——这是黑盒驱动能力的关键 | T1 深化 |
| 连续 4 次失败后**换技术路线**（命令行 → `entmake`） | 有诊断与"换假设"能力，不是无脑重试 | T1 |
| 交付 `plan.dwg` + 测量数据 | 有面向用户的交付步骤 | T1 收尾 |

**仍无法确认**：这次任务里没出现子代理、Hook、Skill 的迹象——**没有出现 ≠ 不支持**，只是没有证据。所以 T4/T8/T9 的判定保持"不确定"。

> 方法论提示：判定一个"文档不公开"的产品支持哪些 Agent 类型，**最好的证据不是官网文案，而是一次可复盘的实测**。实测能确认"存在"（有证据），不能确认"不存在"（无证据）。这条不对称性必须写清楚。

---

## 11. 四产品总对比与选型

| 维度 | Claude Code | ZCode | DeepSeek Harness | WorkBuddy |
|---|---|---|---|---|
| **定位** | 编程 Agent（CLI/IDE/桌面/云） | 编程 Agent（桌面/CLI） | **Agent 运行时 SDK** | 办公 Agent 应用 |
| **主循环** | T1 | T1 | T1 | T1 |
| **显式流程** | Plan 模式、**动态工作流**、`/batch` | Command、Plan 模式 | 插件内编程 | 模板化产出（推断） |
| **扩展机制** | Skills、MCP、Plugins、Hooks（≥25 事件）、prompt/agent hooks | Command / Skill / MCP / Plugin / Hook（7 事件） | `ctx.*` 服务 + `defineTool` + 三包分层 + PTC | 未公开（共用 CodeBuddy 生态） |
| **委派** | Subagents（Explore/Plan/general-purpose/claude）+ **Agent teams** + 动态工作流 | Agent 工具 + 子代理类型 | `ctx.agents` | 未公开 |
| **并行** | agent view（多后台会话）、工作树隔离 | 并行子代理 | `ctx.jobs` 后台任务 | 未公开 |
| **权限** | 6 种模式（含 auto 的二次模型审查）；deny 全模式生效 | plan/build/edit/yolo/guarded + 沙箱 | `tools/pre-execute` 策略 + `guard()` 单调拒绝 + 沙箱 | 未公开 |
| **学习/沉淀** | Skills、CLAUDE.md、动态工作流可复用 | Skills、AGENTS.md、Command | 插件包（可补丁化配置） | 未公开 |
| **训练式能力** | 底座模型 | 可换模型 | **thinking mode + reasoning_effort + reasoning_content** | 未知 |
| **驱动黑盒外部程序**（CAD/EDA/办公软件） | 通用：`Bash` + 自建校验脚本 | 通用 | 通用（可写自定义 tool） | **已实测可驱动 AutoCAD**（三层验证：产物→读回→断言） |
| **最适合** | 大型代码库、需要并行与审计的工程 | 中文团队、需要清晰分层与 Hook 强制的工程 | **自建 Agent 产品/平台**、需要替换执行后端 | 日常办公文档流水线、桌面软件自动化 |

### 选型口诀

1. **你要"用" Agent → 选 Claude Code / ZCode / WorkBuddy**；你要"造" Agent → 选 DeepSeek Harness。
2. **流程确定的部分写成 T2**（Command / 工作流 / 插件代码），**只把不确定的部分留给 T1**。
3. **上下文要爆时上 T4**（委派）；**单步易错时加 T5/T7**（采样/反思）；**真需要并行才上 T9/T10**。
4. **"必须做到"的规则用强制层**（Hook / 策略 / 沙箱），不要写在提示词里指望模型自觉。

---

## 12. 速查表

| 你想…… | 用哪类 | 具体落点 |
|---|---|---|
| 流程完全确定 | T2 | Command / 提示词模板 / 动态工作流脚本 / 插件代码 |
| 需要边查边改 | T1 | 主循环 + 只读工具先行 |
| 工具太多总选错 | T3 | 渐进披露（Skill 只常驻描述）、工具分组 |
| 主上下文被日志淹没 | T4 | 子代理 / 后台会话，只回摘要 |
| 单步不可靠但答案唯一 | T5 | 多次采样 + 投票 |
| 关键分叉怕选错 | T6 | 2–3 分支采样 + 交叉验证 |
| 同一任务反复失败 | T7 | 把"教训"写进下一次尝试的上下文 |
| 同类任务反复出现 | T8 | 固化成 Skill / 脚本 / 工具插件 |
| 多个独立子任务 | T9 | 层级委派；需要讨论再上 teams |
| 任务要跑几小时 | T10 | 后台会话 + 检查点 + 待办外置 |
| 想让模型"天生会" | T11 | 选底座（如开启 thinking）而非改产品 |
| 驱动不给报错的黑盒程序 | T1 深化 | 环境探测 → 造基线 → 构造输入 → **三层验证**（产物/读回/断言） |

---

> **一句话收尾**：ReAct 只是"**让模型自己决定下一步**"这一种选择。真正的工程能力，在于**知道哪一段该交给代码、哪一段该交给模型、哪一段该交给外部强制层**。四款产品的差别，本质上就是这三条边界的切法不同。而一旦外部程序连报错都不给（第 2.4 节的 AutoCAD 实测），**"能自建观测"就成了 T1 的分水岭**。
>
> **相关文档**：[Agent 工作机制：一次请求的完整调用链路](./agent-working-principles.md) 讲单次请求怎么跑；[Agent 定制机制与 CAD Agent 实战](./agent-customization-and-cad-agent.md) 讲怎么用 Command / Skill / Agent / Hook / MCP 把这 11 类能力配成可复用的产品形态。
>
> 参考资料：ReAct (arXiv 2210.03629)、MRKL (2205.00445)、Self-Consistency (2203.11171)、Plan-and-Solve (2305.04091)、Reflexion (2303.11366)、Voyager (2305.16291)、LATS (2310.04406)、AutoGen (2308.08155)、MetaGPT (2308.00352)、Generative Agents (2304.03442)、PPO (1707.06347)、GRPO (2402.03300)、DeepSeek-R1 (2501.12948)、SWE-bench (2310.06770)；Claude Code 官方文档（sub-agents / agent-teams / agent-view / workflows / permission-modes / hooks / hooks-guide）；DeepSeek Harness 官方文档（quickstart / providers / develop/basic / reference/cookbook/adding-a-tool / develop/practice / framework/service）；DeepSeek API 文档（thinking_mode）；WorkBuddy 驱动 AutoCAD 2022 的本机实测记录。
