# Agent 模式下的六种定制机制，与一个可操作的 CAD Agent

> 前两篇讲了 Agent **怎么工作**（[agent-working-principles.md](./agent-working-principles.md)）和 **有哪些类型**（[agent-types-and-implementations.md](./agent-types-and-implementations.md)）。
> 本篇回答两个更实际的问题：
>
> 1. **Agent 模式下，我能往系统里"塞"哪几种东西？** —— Command / Skill / Agent / Hook / MCP / 记忆文件，各自是什么、放在哪、什么时候生效、怎么选。
> 2. **怎么从零做一个自己的 Agent？** —— 以"驱动 AutoCAD 画图 / 编辑 / 删除"为例，把每一步**真的做出来**：目录结构、配置文件、工具脚本、验证脚本、命令、技能、钩子，最后用一句话跑通。
>
> 边界声明：这是一份教学实现——目标是让你看清"一个 Agent 是由哪几块拼起来的"，不是发布一个生产级插件。所有代码都能直接跑，但不追求覆盖异常分支、跨平台与并发。

---

## 目录

- [0. 先看全景：六种机制分别插在哪一层](#0-先看全景六种机制分别插在哪一层)
- [1. 六种机制逐个说明](#1-六种机制逐个说明)
  - [1.1 Command：把一段提示词变成 / 命令](#11-command把一段提示词变成--命令)
  - [1.2 Skill：给模型一本现场手册](#12-skill给模型一本现场手册)
  - [1.3 Agent：派一个实习生出去](#13-agent派一个实习生出去)
  - [1.4 Hook：不经过模型的强制流水线](#14-hook不经过模型的强制流水线)
  - [1.5 MCP：用标准协议接入外部能力](#15-mcp用标准协议接入外部能力)
  - [1.6 记忆文件：每次都先读的那张纸](#16-记忆文件每次都先读的那张纸)
- [2. 六种机制对照表与选型口诀](#2-六种机制对照表与选型口诀)
- [3. 实战：做一个 CAD Agent](#3-实战做一个-cad-agent)
  - [3.1 目标、约束与总体设计](#31-目标约束与总体设计)
  - [3.2 第一步：封装一个可被调用的 CAD 工具](#32-第一步封装一个可被调用的-cad-工具)
  - [3.3 第二步：写 Agent 定义（Markdown + frontmatter）](#33-第二步写-agent-定义markdown--frontmatter)
  - [3.4 第三步：写 Skill（现场手册）](#34-第三步写-skill现场手册)
  - [3.5 第四步：写 Command（固定动作）](#35-第四步写-command固定动作)
  - [3.6 第五步：写 Hook（强制防线）](#36-第五步写-hook强制防线)
  - [3.7 第六步：接上 MCP（跨客户端复用）](#37-第六步接上-mcp跨客户端复用)
  - [3.8 第七步：验证与跑通](#38-第七步验证与跑通)
- [4. 一次完整调用的时序](#4-一次完整调用的时序)
- [5. 七个工程要点（教学版也必须守的）](#5-七个工程要点教学版也必须守的)
- [6. 速查表](#6-速查表)

---

## 0. 先看全景：六种机制分别插在哪一层

先把最容易混的事说清：这六种东西**不在同一层**。有的改"模型看到什么"，有的改"系统放不放行"，有的干脆另起一个循环。

```mermaid
flowchart LR
    U["用户输入"] --> H["宿主 Runtime"]
    H --> MEM["记忆文件<br/>每轮注入"]
    H --> CMD["Command<br/>展开进这一轮"]
    H --> SK["Skill<br/>描述常驻正文按需"]
    H --> MCP["MCP Server<br/>工具定义常驻"]
    MEM --> M["大模型"]
    CMD --> M
    SK --> M
    MCP --> M
    M -->|"决定动手"| G["强制层<br/>权限 + Hook"]
    G -->|"放行"| E["工具执行"]
    G -->|"阻断"| M
    M -->|"要独立上下文"| S["Agent 子代理"]
    S --> G
    E -->|"结果回灌"| M
    style M fill:#2d2440,stroke:#a78bfa,color:#eee
    style G fill:#3a2f14,stroke:#fbbf24,color:#eee
    style S fill:#1a2b38,stroke:#4fc3f7,color:#eee
    style E fill:#142b22,stroke:#34d399,color:#eee
```

读这张图的正确方式：

| 你想要的 | 该动哪一层 |
|---|---|
| 让模型**知道**某个常识/规范 | 记忆文件、Skill |
| 让模型**按固定套路**做 | Command |
| 让模型**自己做多步调研** | Agent（子代理） |
| 让某件事**一定能做 / 一定不能做** | Hook、权限规则 |
| 让 Agent 获得**新能力** | MCP Server、自定义工具脚本 |
| 让以上**能分发复用** | 打包成 Plugin（本篇不讲，见文末说明） |

---

## 1. 六种机制逐个说明

### 1.1 Command：把一段提示词变成 `/` 命令

**是什么**：一个 Markdown 文件，内容是一段**给模型看的提示词**。用户敲 `/name`，这段文字就被展开成"这一轮的用户消息"。

**放在哪**（以 Claude Code 为例）：

| 作用域 | 路径 | 谁能用 |
|---|---|---|
| 项目级 | `.claude/commands/<name>.md` | 仓库所有协作者 |
| 用户级 | `~/.claude/commands/<name>.md` | 只有你自己 |

**怎么工作**：

```mermaid
flowchart LR
    A["用户敲 /cad-review"] --> B["宿主读到<br/>commands/cad-review.md"]
    B --> C["文件正文<br/>替换 $ARGUMENTS"]
    C --> D["作为这一轮的用户消息<br/>发给模型"]
    D --> E["模型照做"]
    style A fill:#1a2b38,stroke:#4fc3f7,color:#eee
    style D fill:#2d2440,stroke:#a78bfa,color:#eee
    style E fill:#142b22,stroke:#34d399,color:#eee
```

**关键特性**：

- **不另起循环**：它在主对话里展开，用的是主 Agent 的上下文与工具。
- **可以带参数**：正文里写 `$ARGUMENTS`，用户输入的剩余部分会替换进去。
- **可以限制工具**：frontmatter 里写 `allowed-tools: Read, Grep`，让这个命令只能看不能改。
- **不执行代码**：它只是提示词。要动手，得靠工具。

**什么时候用**：流程固定、你希望**每次一字不差**地按同一套要求做（审查、写周报、生成模板文件）。

---

### 1.2 Skill：给模型一本现场手册

**是什么**：一个**目录**，里面至少有一个 `SKILL.md`，可以有脚本、模板、参考文档。它解决的问题是：**有些知识只在特定时刻需要，不该常驻上下文**。

**核心机制叫"渐进披露"（progressive disclosure）**——分三级加载：

| 级别 | 加载什么 | 何时加载 | 成本 |
|---|---|---|---|
| L1 | 只有 `name` + `description` | **常驻**（每次都出现在系统提示里） | 几十个 token |
| L2 | `SKILL.md` 正文 | 模型判断"这件事和描述有关"时 | 几百到几千 token |
| L3 | 目录里的脚本/模板/参考文件 | 正文里明确指向、且模型真的去读 | 用多少读多少 |

```mermaid
flowchart LR
    A["会话开始"] --> B["L1 只注入<br/>name + description"]
    B --> C{"模型判断<br/>与当前任务相关?"}
    C -->|"无关"| D["到此为止<br/>没有额外成本"]
    C -->|"相关"| E["L2 读取 SKILL.md 正文"]
    E --> F{"正文指向<br/>某个脚本/参考?"}
    F -->|"需要"| G["L3 按需读取或执行"]
    F -->|"不需要"| H["照着正文操作"]
    style B fill:#1a2b38,stroke:#4fc3f7,color:#eee
    style E fill:#3a2f14,stroke:#fbbf24,color:#eee
    style G fill:#142b22,stroke:#34d399,color:#eee
    style D fill:#1b2028,stroke:#6b7684,color:#eee
```

**放哪**：

| 作用域 | 路径 |
|---|---|
| 项目级 | `.claude/skills/<skill-name>/SKILL.md` |
| 用户级 | `~/.claude/skills/<skill-name>/SKILL.md` |

**关键特性**：

- **`description` 决定一切**：它常驻上下文，是模型"要不要打开这本手册"的唯一依据。写得准，胜过写得长。
- **Skill 不执行**：它改变"模型怎么做"，真正的动作仍通过 Tool。
- **可以带脚本**：脚本不是自动跑的，是正文里说"请运行 `scripts/verify.py`"，模型再去调 Bash。

**什么时候用**：某个领域有**一堆坑和经验**，写进记忆文件太占地方，不写又老出错。

---

### 1.3 Agent：派一个实习生出去

**是什么**：一个**独立模型实例**——有自己的上下文窗口、自己的系统提示、可选的工具白名单与模型选择。主 Agent 把任务描述交给它，它自己跑完，**只把结论交回来**。

**为什么需要它**：主上下文是稀缺资源。一次"在整个仓库里找谁用了这个旧 API"会产生几十万 token 的搜索结果。**让子代理在自己的上下文里翻垃圾，只带一句话结论回来**，主上下文就能继续干正事。

**放哪**：

| 作用域 | 路径 | 优先级 |
|---|---|---|
| 组织级（托管） | 由管理员统一下发 | 最高 |
| 命令行传入 | `--agents '{...}'` | 高 |
| 项目级 | `.claude/agents/<name>.md` | 中 |
| 用户级 | `~/.claude/agents/<name>.md` | 低 |
| 插件内 | 插件目录 `agents/` | 最低 |

同名时**高优先级覆盖低优先级**。

**定义格式**：Markdown + YAML frontmatter。

```markdown
---
name: code-reviewer
description: 审查代码质量与最佳实践；当需要只读审查时使用
tools: Read, Glob, Grep
model: sonnet
---

你是一名代码审查者。逐项检查：错误处理、边界条件、命名、可测试性。
只输出问题清单与改进建议，不要修改任何文件。
```

| 字段 | 作用 | 省掉会怎样 |
|---|---|---|
| `name` | 唯一标识 | 无法被点名调用 |
| `description` | **父模型据此决定何时委派**；常驻主上下文 | 父模型不知道它存在，永远不会用 |
| `tools` | 工具白名单 | 子代理能改文件，可能越权 |
| `model` | 指定更便宜/更强的模型 | 成本无法路由 |
| `permissionMode` | 子代理的权限模式（可选） | 继承父级设置 |

> 一条容易被忽略的预算规则：所有自定义 agent 的 `description` 合计会占用主上下文。描述写太多（例如数十条各写一段），预算会被挤掉。

**什么时候用**：任务**可独立完成**、**结果可摘要**、且**中间过程很脏**（大范围搜索、批量读文件、独立调研）。

---

### 1.4 Hook：不经过模型的强制流水线

**是什么**：宿主在**固定时机**自动执行的脚本或命令；**模型既不知道它存在，也无法绕过它**。

**为什么必须单独存在**：写在提示词里的规则是**概率性**的——模型可能忘、可能在长对话里被压缩掉、可能被用户的说法带偏。而有些事必须 100% 成立（比如"不许动生产配置"）。所以，凡是标着"必须"的事，都要放到 Hook 或权限层。

**七个核心事件**：

| 事件 | 时机 | 典型用途 |
|---|---|---|
| `SessionStart` | 会话开始/恢复 | 检查环境、注入项目状态 |
| `UserPromptSubmit` | 用户提交后、模型处理前 | 补上下文、输入合规检查 |
| `PreToolUse` | 工具执行**前** | **拦截危险命令**、参数校验 |
| `PermissionRequest` | 需要审批时 | 自动放行/拒绝特定操作 |
| `PostToolUse` | 工具执行成功后 | 自动格式化、记审计日志 |
| `PostToolUseFailure` | 工具执行失败后 | 收集错误、触发补救 |
| `Stop` | 模型准备结束时 | 要求继续（如"测试没过不准停"） |

**执行约定**：

- 匹配器是**大小写敏感的正则**，匹配工具名（`Bash`、`Edit`、`Write`、`Agent`…）。
- **退出码 0 = 放行，2 = 阻断**（并把理由回灌给模型），其他非零视为 Hook 自身出错。
- stdout 可以输出严格 schema 的 JSON，返回 `allow` / `ask` / `deny` 或注入额外上下文。

```mermaid
sequenceDiagram
    participant M as 模型
    participant R as 宿主
    participant H as Hook 脚本
    participant T as 真实工具
    M->>R: 请求调用 Bash
    R->>H: PreToolUse(matcher=Bash)
    H-->>R: exit 2 拒绝
    R-->>M: 拒绝原因写回上下文
    Note over M,T: 这一次没有任何真实副作用
```

> 反对抗原则：被 Hook 拦下时，不要换个写法绕过去（换个命令、直接调 API）。那条规则通常是有人故意设的防线，绕过等于拆墙。正确做法是把规则给用户看。

---

### 1.5 MCP：用标准协议接入外部能力

**是什么**：**Model Context Protocol**——一套开放协议，把外部系统（数据库、工单、浏览器、自研工具）包装成"工具列表 + 调用接口"，任何支持 MCP 的客户端都能接。

**为什么需要标准**：没有 MCP 时，每接一个系统都要为每个客户端写一遍适配；有了 MCP，**服务端写一次，所有客户端通用**。

**传输方式**：

| 传输 | 适用 | 配置要点 |
|---|---|---|
| `stdio` | 本地进程（最常用） | 一条命令 + 参数，进程由客户端拉起 |
| `http`（streamable-http） | 远程服务 | 一个 URL，可带 header |
| `sse` | 旧式远程（已弃用） | 仅在服务端只支持 SSE 时使用 |

**怎么配**：项目级 `.mcp.json`：

```json
{
  "mcpServers": {
    "cad": {
      "type": "stdio",
      "command": "python",
      "args": ["D:/cad-agent/mcp_server/server.py"],
      "env": { "CAD_WORKDIR": "D:/cad-work" }
    }
  }
}
```

> 一个高频错误：写了 `url` 却没写 `type`。客户端会把"没有 type 的条目"当成 stdio 服务，于是这条配置静默失效。远程服务必须显式写 `"type": "http"`。

**Agent 定义与 MCP 怎么配合**：子代理的 `tools` 里如果需要 MCP 工具，就写工具名（多数客户端显示为 `mcp__<server>__<tool>`）。这样"专业子代理"只需要**看到自己的那几个** MCP 工具。

---

### 1.6 记忆文件：每次都先读的那张纸

**是什么**：项目根目录的一份 Markdown（Claude Code 读 `CLAUDE.md`，其它工具常见 `AGENTS.md`），**每次请求都会（部分或全部）注入上下文**。

| 特性 | 说明 |
|---|---|
| 加载时机 | 会话开始 / 每次请求 |
| 成本 | **常驻**，写多长就占多少 |
| 强度 | **软约束**——模型大概会遵守，不是强制 |
| 适合写 | 项目结构、常用命令、编码规范、禁止事项 |
| 不适合写 | 大段领域手册（→ 用 Skill）、必须执行的事（→ 用 Hook） |

**判断标准很简单**：

> **每次都用得上 → 记忆文件；偶尔用得上但很长 → Skill；不用问、必须做到 → Hook。**

---

## 2. 六种机制对照表与选型口诀

| 机制 | 本质 | 谁触发 | 会执行代码吗 | 占主上下文吗 | 能否强制 |
|---|---|---|---|---|---|
| 记忆文件 | 常驻规则 | 系统 | 否 | **是，常驻** | 否 |
| Command | 提示词模板 | **用户** `/name` | 否 | 触发时占 | 否 |
| Skill | 领域手册 | **模型**按描述判断 | 否（脚本另走工具） | 描述常驻，正文按需 | 否 |
| Agent | 独立循环 | **主模型**委派 | 是（通过它的工具） | 只占最终报告 | 否 |
| Hook | 宿主脚本 | **宿主定时** | 是 | **完全不占** | **是** |
| MCP | 外部工具协议 | 模型调用 | 是 | 工具定义常驻 | 否 |

**选型口诀**

1. **"每次都得遵守"** → 记忆文件；**"必须做到"** → Hook。
2. **"我要它固定这么做"** → Command；**"它遇到这类活该这么干"** → Skill。
3. **"中间过程很脏、我只要结论"** → Agent。
4. **"它现在还没这个能力"** → MCP 或自定义工具脚本。
5. **"这套东西想给别人用"** → 打包成 Plugin（把 Command、Skill、Hook、Agent、MCP 清单装进一个目录）。

---

## 3. 实战：做一个 CAD Agent

### 3.1 目标、约束与总体设计

**目标**：在项目里新增一个 `cad` 子代理，可以：

- **查看**：列出图纸里的所有实体
- **绘制**：矩形、圆
- **编辑**：移动实体
- **删除**：按实体句柄删除

**硬约束**（来自实测，都是血泪）：

| 约束 | 原因 |
|---|---|
| `accoreconsole.exe` 不一定在 C 盘 | 实测装在 `D:\Program Files\Autodesk\AutoCAD 2022` |
| 脚本必须是 **CRLF** 换行 | LF 会被**沉默忽略**，不报错 |
| 中文版界面下命令行选项不可靠 | `_-LAYER` 的 `M` 会被当成未知命令 |
| `exit code 0` **不是**成功标志 | 输入文件不存在时也返回 0 |
| 调试输出不能裸 `(princ "x")` | 会污染命令流，凭空生成 `SAVED.dwg` |

**总体结构**：

```text
G:\github\Digital-Image-Processing\
├─ CLAUDE.md                              # 记忆文件（加一段 CAD 说明）
├─ .mcp.json                              # MCP 服务注册
├─ .claude\
│  ├─ agents\
│  │  └─ cad.md                           # ★ Agent 定义
│  ├─ commands\
│  │  ├─ cad-init.md                      # 新建空白图纸
│  │  └─ cad-entities.md                  # 列出实体
│  ├─ skills\
│  │  └─ autocad-headless\
│  │     ├─ SKILL.md                      # ★ 现场手册
│  │     └─ reference\
│  │        └─ entmake-cheatsheet.md      # L3 按需读取
│  └─ settings.json                       # Hook 注册
├─ scripts\cad\
│  ├─ cad_tool.py                         # ★ 核心工具（CLI）
│  ├─ cad_make_scr.py                     # LISP 代码生成
│  ├─ cad_parse.py                        # 解析读回结果
│  ├─ cad_verify.py                       # 三层验证
│  └─ hooks\
│     └─ cad_guard.py                     # ★ Hook 脚本
├─ mcp_server\
│  └─ server.py                           # MCP 包装（可选）
└─ logs\
   └─ cad-audit.jsonl                     # Hook 写的审计日志
```

**数据流**：

```mermaid
flowchart TD
    U["用户: 帮我画个 300x200 的框加个相切圆"] --> M["主 Agent"]
    M -->|"看到 cad 的 description"| SUB["cad 子代理<br/>独立上下文"]
    SUB -->|"加载技能"| SK["autocad-headless<br/>SKILL.md"]
    SK -->|"按手册调用"| T["Bash<br/>cad_tool.py"]
    T --> PRE["PreToolUse Hook<br/>cad_guard.py 审查"]
    PRE -->|"exit 0"| RUN["真的执行<br/>accoreconsole"]
    PRE -->|"exit 2"| BLOCK["拦下<br/>理由回灌"]
    RUN --> POST["PostToolUse Hook<br/>写审计日志"]
    POST --> VER["cad_verify.py<br/>三层验证"]
    VER -->|"通过"| SUB
    VER -->|"不通过"| SUB
    SUB -->|"摘要报告"| M
    M --> U
    style M fill:#2d2440,stroke:#a78bfa,color:#eee
    style SUB fill:#1a2b38,stroke:#4fc3f7,color:#eee
    style PRE fill:#3a2f14,stroke:#fbbf24,color:#eee
    style RUN fill:#142b22,stroke:#34d399,color:#eee
    style BLOCK fill:#3a1a1a,stroke:#f87171,color:#eee
```

### 3.2 第一步：封装一个可被调用的 CAD 工具

**为什么要先做工具**：Agent 定义里只能写"用什么工具"；**没有工具，Agent 就是个只会说话的实习生**。

核心思路：**Agent 只需要会说四条命令**，内部复杂度全部封装在脚本里。

```text
cad_tool.py <cmd> --dwg <图纸> [参数...]

cmd = init      从模板复制一份空白图纸
      insert    写实体（rect / circle）
      move      移动实体（按句柄）
      delete    删除实体（按句柄）
      list      读回全部实体
```

**分层**：`cad_tool.py` 只做"翻译"——把命令翻译成 LISP 脚本，保证 CRLF，跑 `accoreconsole`，再解析输出。真正"稳"的部分是 `cad_make_scr.py`（生成 `entmake` 代码），因为 **`entmake` 直接写数据、不走命令行交互，天然不受界面语言影响**。

关键的 `insert` 展开成 LISP 长这样（矩形用 `LWPOLYLINE`，圆用 `CIRCLE`）：

```lisp
(entmake (list '(0 . "LWPOLYLINE") '(100 . "AcDbEntity")
               '(8 . "0") '(100 . "AcDbPolyline") '(90 . 4) '(70 . 1)
               (cons 10 (list 0.0 0.0))
               (cons 10 (list 300.0 0.0))
               (cons 10 (list 300.0 200.0))
               (cons 10 (list 0.0 200.0))))
(entmake (list '(0 . "CIRCLE") '(100 . "AcDbEntity") '(8 . "0")
               '(100 . "AcDbCircle")
               (cons 10 (list 100.0 100.0 0.0))
               (cons 40 100.0)))
```

`delete` / `move` 用 `(handent "句柄")` 定位实体：

```lisp
;; 删除
(if (setq e (handent "1A3"))
  (progn (entdel e) (princ "\nDELETED" f))
  (princ "\nNOTFOUND" f))

;; 移动：改组码 10
(if (setq e (handent "1A3"))
  (progn
    (setq d (entget e))
    (entmod (subst (cons 10 (list 120.0 130.0 0.0)) (assoc 10 d) d))
    (entupd e)))
```

`list` 走另一条路：**读回**而不是修改，输出成可解析的纯文本：

```text
HANDLE=1A3 TYPE=CIRCLE LAYER=0 CX=100.0000 CY=100.0000 R=100.0000
HANDLE=1A4 TYPE=LWPOLYLINE LAYER=0 N=4 CLOSED=1 PTS=0,0;300,0;300,200;0,200
```

> 三个实现要点必须写死在工具里，不能指望模型每次都记得：
> 1. 写 `.scr` 之后**强制转 CRLF**；
> 2. **所有 LISP 输出走文件句柄**，stdout 只留 `(princ)` 一句空输出；
> 3. 执行完**永远做产物校验**，`returncode` 只当参考。

**实现骨架**（Windows + Python 3.10+，无第三方依赖）。完整代码约 140 行，结构如下——每个函数都对应一条前面踩过的坑：

```python
# cad_tool.py 的四个核心函数（其余是 argparse 与 JSON 输出）

def find_engine() -> Path:
    """绝不硬编码 C 盘：按候选列表探测 accoreconsole.exe"""
    for c in [r"D:\Program Files\Autodesk\AutoCAD 2022\accoreconsole.exe",
              r"C:\Program Files\Autodesk\AutoCAD 2022\accoreconsole.exe"]:
        if Path(c).exists():
            return Path(c)
    raise SystemExit("-CAD-TOOL: 未找到 accoreconsole.exe")


def lisp_rect(x, y, w, h) -> str:
    """矩形转 LWPOLYLINE：90 顶点数必须等于实际 cons 10 的个数"""
    pts = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    body = "".join(f" (cons 10 (list {px:.4f} {py:.4f}))" for px, py in pts)
    return ("(entmake (list '(0 . \"LWPOLYLINE\") '(100 . \"AcDbEntity\")"
            " '(8 . \"0\") '(100 . \"AcDbPolyline\") '(90 . 4) '(70 . 1)"
            f"{body}))")


def run_lisp(dwg: Path, lisp: str, work: Path) -> dict:
    """写 .scr（强制 CRLF）再执行，同时记录执行前后的文件大小"""
    scr = work / "cmd.scr"
    text = lisp.replace("\r\n", "\n").replace("\n", "\r\n")
    scr.write_bytes(text.encode("utf-8"))
    before = dwg.stat().st_size if dwg.exists() else 0
    proc = subprocess.run([str(find_engine()), "/i", str(dwg), "/s", str(scr)],
                          capture_output=True, timeout=180)
    after = dwg.stat().st_size if dwg.exists() else 0
    return {"returncode": proc.returncode,      # 只作参考
            "size_before": before, "size_after": after}


def cmd_mutate(dwg: Path, lisp: str, work: Path) -> dict:
    """真正的成功判据在这里：产物变了才算成功"""
    if not dwg.exists():
        return {"ok": False, "error": "DWG_NOT_FOUND",
                "hint": "先执行 cad_tool.py init 生成图纸"}
    r = run_lisp(dwg, lisp, work)
    r["ok"] = (r["size_after"] != r["size_before"]) or r["returncode"] != 0
    return r
```

四条命令的实现全部由这几个函数组合而成：

| 命令 | 生成的 LISP | 判成功的依据 |
|---|---|---|
| `init` | 无需 LISP，直接复制 `acad.dwt` | 文件存在且字节数等于模板 |
| `insert` | `entmake` 建矩形或圆 | `size_after != size_before` |
| `move` | `handent` 定位 + `entmod` 改组码 10 | 再次 `list` 时 `P10` 已变 |
| `delete` | `handent` 定位 + `entdel` | 再次 `list` 时 `count` 减 1 |
| `list` | `ssget` 遍历 + `princ` 写文件句柄 | `entities.txt` 存在且有行 |

**为什么要返回 JSON**：观察结果要**结构化**。模型读到 `{"ok": false, "error": "DWG_NOT_FOUND"}` 能立刻判断下一步；读到一坨 `命令: ... 命令: ...` 只能猜。

### 3.3 第二步：写 Agent 定义（Markdown + frontmatter）

`.claude/agents/cad.md`：

```markdown
---
name: cad
description: 通过 accoreconsole 驱动 AutoCAD 绘制/编辑/删除图形。当用户要求画图、改图、查看图纸实体、生成 dwg 时使用。不适用于图像处理（那用 Python 库即可）。
tools: Bash, Read, Glob
model: sonnet
---

你是 AutoCAD 无头自动化专家。你的全部能力都通过 `python scripts/cad/cad_tool.py` 暴露。

## 铁律（按顺序遵守，违反任何一条都算失败）

1. **先 `list` 再动手**：不知道句柄时不许猜。
2. **一次只改一个实体**：批量改动无法归因。
3. **判成功看产物，不看返回码**：`returncode == 0` 只说明进程没崩。
   必须确认 `size_after != size_before`，或 `list` 能读到预期结果。
4. **图纸不存在先 `init`**：`DWG_NOT_FOUND` 不是错误，是提醒。
5. **不绕过 Hook**：被拒绝就向用户说明原因，不要换个写法硬上。

## 工作流程

1. 确认图纸路径（默认 `D:/cad-work/plan.dwg`）。不存在则 `init`。
2. 用 `list` 读回当前实体，记录句柄。
3. 执行变更（`insert` / `move` / `delete`）。
4. 再次 `list`，把结果与预期逐项对照，写清"期望值 / 实际值 / 判定"。
5. 输出交付摘要：改了哪些实体、验证了什么、还有什么风险。

## 输出格式

| 步骤 | 命令 | 结果 |
|---|---|---|
| 读回 | `cad_tool.py list` | 3 个实体 |
| 删除 | `--handle 1A5` | 尺寸变化 32468 → 32100 |

最后给一句结论：完成 / 部分完成（说明原因）。
```

**这份文件里的每个字段都在做事**：

| 内容 | 机制 | 作用 |
|---|---|---|
| `description` | 常驻主上下文 | 让主模型知道"画图该找它" |
| `tools: Bash, Read, Glob` | 工具白名单 | 只读 + 执行脚本，**不给 Edit/Write**——图形只能通过工具改，路径唯一，可审计 |
| `model: sonnet` | 成本路由 | 结构化调用不需要最贵的模型 |
| 正文 | 子代理的**系统提示** | 铁律、流程、输出格式 |

> 一个设计取舍：为什么不给 `Write`？
> 因为一旦它能直接写文件，就可能绕过 `cad_tool.py` 自己拼 `.scr` —— 然后踩 CRLF、踩中文选项、踩 `princ` 污染。**把唯一通路留给工具，等于把知识固化进代码。** 这是 Agent 设计里最值钱的一条：**能用代码保证的，别指望提示词。**

### 3.4 第三步：写 Skill（现场手册）

Agent 定义里只放"铁律"，**细节留给 Skill**，避免每次委派都塞进几千 token。

`.claude/skills/autocad-headless/SKILL.md`：

```markdown
---
name: autocad-headless
description: 用 accoreconsole.exe 无头驱动 AutoCAD（2022 中文版实测）。当需要绘制、编辑、删除 dwg 实体，或排查"脚本不执行 / 未知命令 / 退出码 0 但没效果"时使用。
---

# AutoCAD 无头自动化现场手册

## 环境事实

| 项目 | 值 |
|---|---|
| 引擎 | `accoreconsole.exe`（`S.51.0.0`） |
| 常见路径 | `D:\Program Files\Autodesk\AutoCAD 2022\`（**不是 C 盘**） |
| 图纸版本 | `ACADVER = 24.1` |
| 界面语言 | 中文（zh-CN）——**多数失败根源** |

## 四个必踩的坑

### 坑 1：`exit code 0` 不等于成功

`/i` 指向不存在的 dwg 时，程序**打印 Usage 然后返回 0**。
**判据必须换成**：产物存在 + 大小变化 + 能读回。

### 坑 2：`.scr` 必须 CRLF

LF 换行的脚本会被**整段沉默忽略**，日志里只有几个空 `命令:` 提示符。

### 坑 3：中文版选项字母不可靠

`_-LAYER` 的 `生成(M)` / `设置(S)` 在**单独一行输入**时会被当作未知命令。
→ **不要走命令行交互，直接 `entmake` 写数据。**

### 坑 4：`(princ "文字")` 会污染命令流

裸 `princ` 输出到 stdout，会被随后的 `_.QSAVE` 当成文件名，凭空生成 `SAVED.dwg`。
→ **所有调试输出写文件句柄**，结尾只 `(princ)`。

## entmake 速查

需要具体组码时读 `reference/entmake-cheatsheet.md`（不要凭记忆写组码）。
```

`.claude/skills/autocad-headless/reference/entmake-cheatsheet.md`（**L3，只有真需要才加载**）：

```markdown
| 实体 | 必填组码 | 说明 |
|---|---|---|
| CIRCLE | `0`, `100`×2, `10`, `40` | `10` 是圆心三维点，`40` 是半径 |
| LWPOLYLINE | `0`, `100`×2, `90`, `70`, `10`×N | `90` 顶点数必须等于实际 `10` 的个数 |
| LINE | `0`, `100`×2, `10`, `11` | 起点 `10`，终点 `11` |
| TEXT | `0`, `100`×2, `10`, `40`, `1` | `1` 是文本内容 |
| LAYER | `0`, `100`×2, `2`, `70`, `62`, `6` | `2` 名称，`62` 颜色号，`6` 线型 |
```

> 这就是渐进披露的收益：`SKILL.md` 只有几百 token，常驻描述更只有一句话；速查表几 KB，只在真写组码时才被读进来。

### 3.5 第四步：写 Command（固定动作）

有些动作**每次一字不差**，用命令比让模型自由发挥更稳。

`.claude/commands/cad-new.md`：

```markdown
---
description: 新建一张空白图纸
allowed-tools: Bash, Read
argument-hint: <图纸路径>
---

为路径 `$ARGUMENTS` 新建一张空白 AutoCAD 图纸：

1. 运行 `python scripts/cad/cad_tool.py init --dwg "$ARGUMENTS"`。
2. 确认返回 JSON 里 `ok` 为 `true`，`bytes` 与模板大小一致（约 31540）。
3. 若返回 `ok: false`，说明模板路径不对或目录不可写——报告具体原因，不要重试。
4. 输出一行确认：`已创建 <路径>（<bytes> 字节）`。
```

`.claude/commands/cad-entities.md`：

```markdown
---
description: 列出图纸里的全部实体
allowed-tools: Bash
argument-hint: <图纸路径>
---

读取 `$ARGUMENTS` 的实体清单：

1. 运行 `python scripts/cad/cad_tool.py list --dwg "$ARGUMENTS"`。
2. 把结果整理成表格：句柄 / 类型 / 关键几何参数。
3. 若 `count` 为 0，明确说明"图纸为空"，不要编造实体。
```

**Command 与 Agent 的分工**：命令是**用户主动触发**的固定套路（我要一张白图）；Agent 是**主模型判断需要时**委派的专家（帮我把这个圆挪到右边并验证相切）。两者可以叠加——命令里写明"委派给 cad 子代理"。

### 3.6 第五步：写 Hook（强制防线）

到这里所有规则都还是"提示词"。**万一模型忘了 `list` 直接 `delete` 呢？** 加一道 Hook。

`.claude/settings.json`：

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "python scripts/cad/hooks/cad_guard.py",
            "timeout": 10
          }
        ]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "python scripts/cad/hooks/cad_audit.py",
            "timeout": 10
          }
        ]
      }
    ]
  }
}
```

`scripts/cad/hooks/cad_guard.py`：

```python
# -*- coding: utf-8 -*-
"""cad_guard.py —— PreToolUse Hook：拦下危险或违规的 CAD 调用

约定：退出码 0 放行，2 阻断（stderr 会回灌给模型）。
只关心含 cad_tool.py 的命令，其余一律放行。
"""
import json
import re
import sys
from pathlib import Path

TOOL = "cad_tool.py"
ALLOWED_DWG_ROOT = Path("D:/cad-work").resolve()


def block(reason: str) -> None:
    print(reason, file=sys.stderr)
    sys.exit(2)


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        sys.exit(0)          # Hook 自身出错时不阻断，避免误伤

    cmd = str(payload.get("tool_input", {}).get("command", ""))
    if TOOL not in cmd:
        sys.exit(0)          # 与 CAD 无关

    # 规则 1：图纸路径必须在白名单目录内
    for m in re.finditer(r"--dwg\s+\"?([^\"\s]+)", cmd):
        p = Path(m.group(1)).resolve()
        if ALLOWED_DWG_ROOT not in p.parents and p != ALLOWED_DWG_ROOT:
            block(f"[cad_guard] 拒绝：图纸必须位于 {ALLOWED_DWG_ROOT}，收到 {p}")

    # 规则 2：删除前必须已经查过实体（同一命令里带 list 才算）
    if " delete " in cmd and " list " not in cmd:
        block("[cad_guard] 拒绝：删除前必须先执行 list 获取句柄")

    # 规则 3：禁止绕过工具直接调引擎
    if "accoreconsole" in cmd and TOOL not in cmd:
        block("[cad_guard] 拒绝：请通过 cad_tool.py 调用，不要直连 accoreconsole")

    sys.exit(0)


if __name__ == "__main__":
    main()
```

`scripts/cad/hooks/cad_audit.py`：**只记账，不改行为**。

```python
# -*- coding: utf-8 -*-
"""cad_audit.py —— PostToolUse Hook：把每次 CAD 调用写进审计日志"""
import datetime
import json
import sys
from pathlib import Path

LOG = Path("logs/cad-audit.jsonl")


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        sys.exit(0)
    cmd = str(payload.get("tool_input", {}).get("command", ""))
    if "cad_tool.py" not in cmd:
        sys.exit(0)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    LOG.open("a", encoding="utf-8").write(json.dumps({
        "ts": datetime.datetime.now().isoformat(timespec="seconds"),
        "cmd": cmd,
    }, ensure_ascii=False) + "\n")
    sys.exit(0)


if __name__ == "__main__":
    main()
```

**为什么这三条规则值得写进 Hook 而不是提示词**：

| 规则 | 写在提示词里的后果 | 写在 Hook 里的效果 |
|---|---|---|
| 图纸必须在 `D:/cad-work` | 长对话后被压缩，模型忘了 | 每次都检查，越界直接拒 |
| 删除前先 `list` | 模型"觉得"自己查过了 | 命令里没有 `list` 就不放行 |
| 不许直连 `accoreconsole` | 模型为省事绕过工具 | 物理上做不到 |

### 3.7 第六步：接上 MCP（跨客户端复用）

前面五步**只在 Claude Code 里有效**。如果想让同一套能力也被别的 MCP 客户端用，就把 `cad_tool.py` 包一层。

`.mcp.json`：

```json
{
  "mcpServers": {
    "cad": {
      "type": "stdio",
      "command": "python",
      "args": ["scripts/cad/mcp_cad_server.py"],
      "env": { "CAD_WORKDIR": "D:/cad-work" }
    }
  }
}
```

`scripts/cad/mcp_cad_server.py`（伪代码骨架，只展示"如何把工具暴露成 MCP 工具"）：

```python
# 需要 pip install mcp
from mcp.server.fastmcp import FastMCP
import subprocess, json

mcp = FastMCP("cad")


@mcp.tool()
def cad_list(dwg: str) -> str:
    """列出图纸里的全部实体（句柄/类型/几何参数）。"""
    out = subprocess.run(["python", "scripts/cad/cad_tool.py", "list", "--dwg", dwg],
                         capture_output=True, text=True)
    return out.stdout


@mcp.tool()
def cad_insert_circle(dwg: str, cx: float, cy: float, r: float) -> str:
    """在图纸指定位置画一个圆。"""
    out = subprocess.run(["python", "scripts/cad/cad_tool.py", "insert", "--dwg", dwg,
                          "--shape", "circle", "--cx", str(cx), "--cy", str(cy),
                          "--r", str(r)], capture_output=True, text=True)
    return out.stdout


@mcp.tool()
def cad_delete(dwg: str, handle: str) -> str:
    """按句柄删除实体（危险：调用前请先 cad_list 确认）。"""
    out = subprocess.run(["python", "scripts/cad/cad_tool.py", "delete", "--dwg", dwg,
                          "--handle", handle], capture_output=True, text=True)
    return out.stdout


if __name__ == "__main__":
    mcp.run()
```

**MCP 与自建脚本的取舍**：

| 维度 | 直接用 Bash 调脚本 | 包装成 MCP |
|---|---|---|
| 接入成本 | 零 | 要写 server、装依赖 |
| 谁能用 | 只有当前产品 | 任何 MCP 客户端 |
| 参数校验 | 靠脚本 argparse | 协议层有类型 schema |
| 适合 | 单人、单机、快速迭代 | 团队、多工具、要复用 |

> 教学建议：先用"Bash + 脚本"把逻辑调通，再包 MCP。反过来做，会在协议细节里浪费掉所有时间。

### 3.8 第七步：验证与跑通

**不要等模型来验，先手动验一遍**。这一步通过，再交给 Agent。

```powershell
# 1. 建图纸
cd G:\github\Digital-Image-Processing
python scripts/cad/cad_tool.py init --dwg D:/cad-work/plan.dwg
# 期望: {"ok": true, "bytes": 31540}

# 2. 画矩形 + 圆
python scripts/cad/cad_tool.py insert --dwg D:/cad-work/plan.dwg --shape rect --x 0 --y 0 --w 300 --h 200
python scripts/cad/cad_tool.py insert --dwg D:/cad-work/plan.dwg --shape circle --cx 100 --cy 100 --r 100
# 期望: size_after 大于 size_before

# 3. 读回
python scripts/cad/cad_tool.py list --dwg D:/cad-work/plan.dwg
# 期望: count=2，一个 LWPOLYLINE、一个 CIRCLE，CIRCLE 的 P10=100.0000,100.0000 R=100.0000

# 4. 移动圆并再读
python scripts/cad/cad_tool.py move --dwg D:/cad-work/plan.dwg --handle <圆的句柄> --x 150 --y 100

# 5. 删除并确认数量下降
python scripts/cad/cad_tool.py delete --dwg D:/cad-work/plan.dwg --handle <句柄>
python scripts/cad/cad_tool.py list --dwg D:/cad-work/plan.dwg
# 期望: count 从 2 变 1
```

**验收清单**（每条都能动手核对）：

| # | 检查项 | 通过标准 |
|---|---|---|
| 1 | 引擎路径 | `init` 成功，返回 `ok: true` |
| 2 | CRLF | `list` 有输出（若为空，先查 `_scr/cmd.scr` 的字节） |
| 3 | 几何正确 | `list` 里 `P10=100.0000,100.0000 R=100.0000` |
| 4 | 编辑生效 | `move` 后同一句柄的 `P10` 变了 |
| 5 | 删除生效 | `count` 减少 1，且**没有**多出 `SAVED.dwg` |
| 6 | Hook 拦截 | 故意写 `--dwg C:/temp/x.dwg`，应被拒绝并给出理由 |
| 7 | 审计 | `logs/cad-audit.jsonl` 每次调用多一行 |

**人工验完之后**，就可以只对 Agent 说一句：

> "在 D:/cad-work/plan.dwg 里画一个 300×200 的矩形，再在里放一个半径 100 的圆，要求圆与左边竖线和上下两条水平线都相切。改完把实体清单和相切判定发我。"

预期它会：`list` → `insert rect` → `insert circle` → `list` → 逐项对照 → 给表格。

---

## 4. 一次完整调用的时序

把七块拼起来看一次真实交互：

```mermaid
sequenceDiagram
    participant U as 用户
    participant M as 主 Agent
    participant S as cad 子代理
    participant G as cad_guard
    participant T as cad_tool
    participant E as accoreconsole
    U->>M: 画 300x200 框加相切圆
    M->>S: 委派（带任务描述）
    S->>S: 加载 autocad-headless 技能
    S->>G: Bash: cad_tool.py list
    G-->>S: 放行
    S->>T: 执行 list
    T->>E: 无头执行 .scr
    E-->>T: 输出 entities.txt
    T-->>S: JSON count=0
    S->>G: insert rect 与 circle
    G-->>S: 放行
    S->>T: 执行 insert
    T-->>S: size 31540 到 32468
    S->>T: 再次 list
    T-->>S: 两个实体 几何匹配
    S-->>M: 摘要 改了 2 个实体 验证通过
    M-->>U: 交付摘要与风险说明
```

> 注意最后一步：主 Agent 拿到的不是几十条命令输出，而是一段摘要。这就是子代理最核心的价值——把脏活留在外面。

---

## 5. 七个工程要点（教学版也必须守的）

| # | 要点 | 为什么 |
|---|---|---|
| 1 | **工具先于 Agent** | 没有工具的 Agent 只会写"建议你这样操作" |
| 2 | **唯一通路** | 不给 `Write`/`Edit`，图形只能通过 `cad_tool.py` 改，才能审计与加固 |
| 3 | **成功判据前置** | 写代码前就定好"什么算成功"（本例：`size` 变化 + `list` 匹配 + 几何断言） |
| 4 | **结构化观察** | 工具输出 JSON；错误码用大写常量（`DWG_NOT_FOUND`、`NO_OUTPUT`） |
| 5 | **强制层单独放** | 必须做到的（路径、顺序、禁绕）→ Hook；建议性的 → 提示词 |
| 6 | **渐进披露** | `description` 一句话，`SKILL.md` 一页，速查表按需读 |
| 7 | **规则可验证** | 每条规则都要能用一条命令测出来（见 3.8 验收清单） |

**三个常见反模式**（都能在本例里看到对照）：

- ❌ **把组码写进 Agent 正文**：正文变成几千 token，每次委派都付钱 → ✅ 放 `reference/`，按需读。
- ❌ **在提示词里要求"必须验证"**：长对话后被压缩 → ✅ 让 `cad_tool.py` 自己返回判据字段，模型不看也不行。
- ❌ **一个 All-in-One 大 Agent**：什么都会，什么都做不好 → ✅ 拆成"工具层 + 技能 + 子代理"，各管一段。

---

## 6. 速查表

### 6.1 六种机制该用哪个

| 你的需求 | 用哪个 | 落点 |
|---|---|---|
| 每次都该遵守的规范 | 记忆文件 | `CLAUDE.md` / `AGENTS.md` |
| 固定套路、我主动触发 | Command | `.claude/commands/<n>.md` |
| 领域经验、坑清单 | Skill | `.claude/skills/<n>/SKILL.md` |
| 独立调研、脏活外包 | Agent | `.claude/agents/<n>.md` |
| 必须做到 / 必须不能做 | Hook | `.claude/settings.json` + 脚本 |
| 新能力、跨客户端复用 | MCP | `.mcp.json` + server |

### 6.2 做 CAD Agent 的最小步骤

```text
1. 摸环境     找 accoreconsole.exe，记录路径与语言
2. 写工具     cad_tool.py（init/insert/move/delete/list），返回 JSON
3. 手验一遍   3.8 的验收清单全过
4. 写定义     .claude/agents/cad.md（description + tools + 铁律）
5. 写技能     .claude/skills/autocad-headless/SKILL.md（四个坑 + 速查表）
6. 写命令     cad-new / cad-entities
7. 上锁       cad_guard（路径、顺序、禁绕）+ cad_audit（记账）；跨客户端再包 MCP
```

### 6.3 排错对照

| 症状 | 最可能原因 | 检查 |
|---|---|---|
| 脚本"执行成功"但图没变 | LF 换行 / 输入文件不存在 | 查 `.scr` 字节；查 log 是否只有 Usage |
| `未知命令 "M"` | 中文版走命令行选项 | 改 `entmake`，别数空行 |
| 凭空多出 `SAVED.dwg` | 裸 `princ` 污染命令流 | 输出改文件句柄 |
| `list` 返回 `NO_OUTPUT` | 引擎路径错 / 读回 LISP 报错 | 手跑一次看 stdout |
| 子代理从不被调用 | `description` 没写清"何时用" | 改成"当用户要求…时使用" |
| Hook 不生效 | 未启用 / matcher 写错（大小写敏感） | 看设置里的 `hooks.enabled` |

> 一句话收尾：Command 管用户怎么开口，Skill 管模型怎么做，Agent 管谁来做，Hook 管放不放行，MCP 管能做什么，记忆文件管默认立场——本例最值钱的旋钮是那个"不给 Write"的工具白名单。
>
> 实现说明：`cad_tool.py` 省略了并发锁、句柄校验、非中文版适配与 `move` 的顶点平移，真实项目须补齐。相关阅读见 [agent-working-principles.md](./agent-working-principles.md)（怎么工作）与 [agent-types-and-implementations.md](./agent-types-and-implementations.md)（有哪些类型）。
