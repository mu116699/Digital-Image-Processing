# Claude Code 使用手册（完整版）

> **这是留档的完整版**，共 26 章，覆盖面广，适合按章查阅。
> 想快速上手请看 [快速掌握版（claude-code-usage-guide.md）](claude-code-usage-guide.md)：13 章 + 20 多个例子，1 小时能读完。
> 两篇内容有重叠；快速掌握版新增的「VS Code 面板 vs TUI 对比」「后台 / 云会话详解」「无头模式细节」也已回填到本文第 5 章 ②③④。

> 基于本机实测 **Claude Code v2.1.296**（Windows / PowerShell）。
> 本文所有命令、参数、快捷键均从本机可执行文件与运行时配置中提取，非转述。
> 配置路径：`C:\Users\heju_tian\.claude\`

---

## 目录

1. [它是什么：定位与设计哲学](#1-它是什么定位与设计哲学)
2. [和 Copilot 的本质差异](#2-和-copilot-的本质差异)
3. [安装、升级与自检](#3-安装升级与自检)
4. [模型与网关配置](#4-模型与网关配置)
5. [四种使用形态](#5-四种使用形态)
6. [启动参数全表](#6-启动参数全表)
7. [交互式界面详解](#7-交互式界面详解)
8. [快捷键全表](#8-快捷键全表)
9. [斜杠命令全表](#9-斜杠命令全表)
10. [内置工具清单](#10-内置工具清单)
11. [权限系统](#11-权限系统)
12. [上下文与记忆](#12-上下文与记忆)
13. [子代理与并行](#13-子代理与并行)
14. [Skills 技能系统](#14-skills-技能系统)
15. [Hooks 钩子系统](#15-hooks-钩子系统)
16. [MCP 外部工具接入](#16-mcp-外部工具接入)
17. [插件系统](#17-插件系统)
18. [本机已装插件详解](#18-本机已装插件详解)
19. [值得安装的官方插件](#19-值得安装的官方插件)
20. [会话管理](#20-会话管理)
21. [Git / PR / CI 集成](#21-git--pr--ci-集成)
22. [无头模式与脚本化](#22-无头模式与脚本化)
23. [配置体系](#23-配置体系)
24. [故障排查](#24-故障排查)
25. [本机环境速查表](#25-本机环境速查表)
26. [上手路线](#26-上手路线)

---

## 1. 它是什么：定位与设计哲学

Claude Code 是 Anthropic 的**终端原生的编程代理（coding agent）**，不是代码补全插件。

核心心智模型：

> **你给它一个目标，它自己决定读哪些文件、跑哪些命令、改哪些代码，直到目标达成。**

这意味着它同时具备三种能力，而传统补全工具只有第一种：

| 能力 | 说明 |
|---|---|
| 生成 | 写代码、写文档、写测试 |
| 观察 | 读文件、grep、列目录、浏览网页、看截图 |
| 行动 | 执行 shell 命令、跑测试、git 提交、装依赖 |

因为具备"行动"能力，它必须有一套**权限系统**；因为具备"观察"能力，它需要**上下文管理**；因为长期运行，它需要**会话持久化**。这三件事构成了 Claude Code 的主体复杂度——也是它学习曲线陡的来源。

### 官方文档

- 主站：`https://code.claude.com/docs`
- 版本说明：会话内 `/release-notes`

---

## 2. 和 Copilot 的本质差异

| 维度 | Claude Code | GitHub Copilot |
|---|---|---|
| 形态 | 终端 TUI（主）+ IDE 插件 | IDE 插件（主）+ CLI |
| 交互单位 | **任务**（"把这个模块重构成异步"） | **代码片段**（"补全这一行"） |
| 执行能力 | 可跑命令、跑测试、装依赖、提交 git | 默认不执行；Agent 模式有限 |
| 上下文 | 主动检索，可递归读整个仓库 | 以当前文件 + 打开的文件为主 |
| 权限 | 显式分级，每次敏感操作需批准 | 基本无（只写文件时确认） |
| 可脚本化 | 强（`-p` 无头模式 + JSON 输出） | 中 |
| 可扩展 | 插件 / Skills / Hooks / MCP / 子代理 | 扩展 API / MCP |
| 上手成本 | 高（要懂终端、权限、上下文） | 低（装完即用） |
| 失控风险 | 较高（能跑 `rm`、能 `git push`） | 低 |

**结论**：Copilot 是"随身的打字助手"，Claude Code 是"可以派活的工程师"。前者胜在顺手，后者胜在能闭环。

---

## 3. 安装、升级与自检

### 安装

```powershell
npm i -g @anthropic-ai/claude-code
```

本机实际入口：`C:\Users\heju_tian\AppData\Roaming\npm\claude.ps1` → 指向 `node_modules\@anthropic-ai\claude-code\bin\claude.exe`（原生二进制，非 node 脚本）。包体积较大（`claude.exe` 约 260 MB），因为内含完整运行时与 JS bundle。

### 版本与安装管理

```powershell
claude --version                 # 2.1.296 (Claude Code)
claude install                   # 安装原生构建
claude install stable            # 指定通道：stable / latest / 具体版本号
claude update                    # 检查并安装更新（等价 upgrade）
```

会话内也可：

```
/version      # 当前会话版本（自动更新可能已有更新版）
/upgrade      # 升级订阅/能力
/install      # 安装原生构建
```

### 健康检查

```powershell
claude doctor
```

检查：安装完整性、settings 文件合法性、MCP 连接、凭据、Node 版本等。当前目录下运行时**不需要**经过信任确认弹窗。

会话内的 `/doctor` 功能更全（可自动修复）。

### Node 版本

`package.json` 声明要求 Node ≥ 22；本机为 v20.14.0，会打印 `EBADENGINE` 警告，但实测可运行（原生 exe 不依赖本机 Node 也能跑）。

---

## 4. 模型与网关配置

### 三种配置来源（优先级从高到低）

1. 命令行参数（`--model`、`--settings`）
2. 环境变量
3. `~/.claude/settings.json` 的 `env` 字段

### 官方推荐配置：VSCode + Claude Code for VSCode + CLI（AI Gateway 手册 §3.2）

> 来源：公司 Confluence《Introduction and Quick User Manual of AI Gateway》第 3.2 节（RECOMMENDED 方案）。
> 网关地址：`https://llm-api.fuxinsoft.cn`，模型：`glm-5.x`。

**Step 1 — 安装 Claude Code CLI**

```powershell
npm i -g @anthropic-ai/claude-code
claude --version
```

**Step 2 — 配置环境变量注入 CLI，连接网关**

编辑 `C:\Users\<用户名>\.claude\settings.json`（不存在则新建）：

```jsonc
{
  "env": {
    "ANTHROPIC_AUTH_TOKEN": "your-api-key",          // ← 替换为 AI Gateway 发放的 API Key，勿外传
    "ANTHROPIC_BASE_URL": "https://llm-api.fuxinsoft.cn",
    "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
    "ANTHROPIC_MODEL": "glm-5.x",
    "ANTHROPIC_SMALL_FAST_MODEL": "glm-5.x",
    "ANTHROPIC_DEFAULT_HAIKU_MODEL": "glm-5.x",
    "ANTHROPIC_DEFAULT_SONNET_MODEL": "glm-5.x",
    "ANTHROPIC_DEFAULT_OPUS_MODEL": "glm-5.x",
    "CLAUDE_CODE_SUBAGENT_MODEL": "glm-5.x",
    "CLAUDE_CODE_AUTO_COMPACT_WINDOW": "500000",
    "CLAUDE_AUTOCOMPACT_PCT_OVERRIDE": "80",
    "CLAUDE_CODE_ATTRIBUTION_HEADER": "0",
    "CLAUDE_CODE_DISABLE_1M_CONTEXT": "1"
  },
  "model": "glm-5.x"
}
```

关键字段说明：

| 字段 | 作用 |
|---|---|
| `ANTHROPIC_AUTH_TOKEN` / `ANTHROPIC_BASE_URL` | 网关认证与地址 |
| `ANTHROPIC_MODEL` + `ANTHROPIC_DEFAULT_*_MODEL` | 主模型及 haiku/sonnet/opus 三档别名全部指向 `glm-5.x` |
| `CLAUDE_CODE_SUBAGENT_MODEL` | 子代理模型 |
| `CLAUDE_CODE_AUTO_COMPACT_WINDOW` / `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` | 上下文窗口按 50 万计，用量达 80% 触发自动压缩 |
| `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` | 关闭遥测等非必要外联（内网环境必设） |
| `CLAUDE_CODE_DISABLE_1M_CONTEXT` | 禁用 1M 上下文特性 |
| `CLAUDE_CODE_ATTRIBUTION_HEADER` | 关闭提交署名头 |

**Step 3 — 跳过首次启动引导**

编辑 `C:\Users\<用户名>\.claude.json`，确保：

```json
{ "hasCompletedOnboarding": true }
```

（若文件已有其他字段，只需把 `hasCompletedOnboarding` 改为 `true`，不要覆盖整个文件。）

**Step 4 — 安装 VS Code 扩展**

在扩展市场安装 **Claude Code for VS Code**（`anthropic.claude-code`），即可在 VS Code 内使用 Claude Code CLI（侧边栏面板，与终端会话共享配置）。

**Step 5（可选）— 命令行使用**

在项目目录执行 `claude` 启动交互式会话。

**Step 6（可选）— 安装 HACA 人机协作工作流插件**

```powershell
claude plugin marketplace add git@github.com:binhua-jiang/haca-workflow.git
claude plugin install haca-workflow@ai-coding-plugin-marketplace
```

详见 `https://github.com/binhua-jiang/haca-workflow`。

> 本机（`C:\Users\Administrator`）已按上述 §3.2 完成 Step 1–4：CLI v2.1.92、`settings.json` 已写入（API Key 待填）、`hasCompletedOnboarding=true`、扩展已安装。

### 本机配置（脱敏）

`C:\Users\heju_tian\.claude\settings.json`：

```jsonc
{
  "env": {
    "ANTHROPIC_AUTH_TOKEN": "sk-****",              // ← 已脱敏，勿外传
    "ANTHROPIC_BASE_URL": "https://llm-api.fuxinsoft.cn",
    "ANTHROPIC_MODEL": "glm-5.x-fx",
    "ANTHROPIC_SMALL_FAST_MODEL": "glm-5.x-fx",
    "ANTHROPIC_DEFAULT_HAIKU_MODEL": "glm-5.x-fx",
    "ANTHROPIC_DEFAULT_SONNET_MODEL": "glm-5.x",
    "ANTHROPIC_DEFAULT_OPUS_MODEL": "glm-5.1",
    "CLAUDE_CODE_SUBAGENT_MODEL": "glm-5.x-fx",
    "CLAUDE_CODE_AUTO_COMPACT_WINDOW": "500000",
    "CLAUDE_AUTOCOMPACT_PCT_OVERRIDE": "80",
    "CLAUDE_CODE_ATTRIBUTION_HEADER": "0",
    "CLAUDE_CODE_DISABLE_1M_CONTEXT": "1",
    "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1"
  },
  "model": "sonnet",
  "modelSettings": {
    "glm-5.x-fx": { "effortLevel": "xhigh" },
    "glm-5.x":    { "effortLevel": "xhigh" },
    "glm-5.1":    { "effortLevel": "xhigh" }
  },
  "enabledPlugins": {
    "haca-workflow@ai-coding-plugin-marketplace": true,
    "superpowers@claude-plugins-official": true
  }
}
```

### 模型别名映射机制

Claude Code 内部使用 `haiku` / `sonnet` / `opus` 三个代表不同档位的别名。通过 `ANTHROPIC_DEFAULT_*_MODEL` 可以把它们改指向任意模型：

| 别名 | 映射到 | 用途 |
|---|---|---|
| `haiku` | `glm-5.x-fx` | 后台小任务、快速命令生成 |
| `sonnet` | `glm-5.x` | 主对话（`"model": "sonnet"` 即默认走这里） |
| `opus` | `glm-5.1` | 最强推理 |

会话内切换：

```
/model            # 打开选择器
/model haiku      # 直接用别名切
/model glm-5.1    # 直接指定模型名
```

启动时临时指定：

```powershell
claude --model opus
```

### 其他有用参数

| 参数 | 作用 |
|---|---|
| `--fallback-model <m1,m2>` | 主模型过载时依次降级 |
| `--effort low\|medium\|high\|xhigh\|max` | 推理强度 |
| `--advisor`（`/advisor`） | 关键时刻咨询更强模型 |
| `--betas <betas...>` | 启用 beta 特性（仅 API Key 用户） |

---

## 5. 四种使用形态

### ① 交互式 TUI（默认，主战场）

```powershell
cd G:\github\Digital-Image-Processing
claude
```

进入后是一个持续会话：你说话，它动手，你审阅，继续。**Ctrl+D 退出**。

### ② 无头 / 脚本模式

```powershell
claude -p "解释 scripts/md_to_pdf.py 的流程"
claude -p "列出所有 TODO" --output-format json
Get-Content build.log | claude -p "找出所有 error 行"
```

适合：CI、批量处理、嵌到自己脚本里。

#### 三条命令分别在做什么

`-p`（`--print`）的含义是**"问完就走"**：跑完一轮就打印结果并退出，不进入 TUI、不保留交互会话。不写 `-p` 时 `claude` 默认进入第 ① 种交互模式。

| 命令 | 输入从哪来 | 输出长什么样 | 典型用途 |
|---|---|---|---|
| `claude -p "解释 scripts/md_to_pdf.py 的流程"` | 提示词字符串 | 纯文本（默认 `--output-format text`），只有最终回答，**没有**工具调用的中间过程 | 人看的一次性提问 |
| `claude -p "列出所有 TODO" --output-format json` | 提示词字符串 | 一条 JSON 对象，便于 `ConvertFrom-Json` 或 `jq` 解析 | 脚本里取结果 |
| `Get-Content build.log \| claude -p "找出所有 error 行"` | 管道 stdin + 提示词 | 纯文本 | 把大文件/日志喂进来 |

注意三点的细节：

1. **工作目录就是上下文范围。** `-p` 模式把**当前所在目录**当工作区。第一条命令要在仓库根目录 `G:\github\Digital-Image-Processing` 下执行，否则会答"找不到文件"。想换目录：先 `cd`，或用 `--add-dir <path>` 追加。
2. **JSON 里有什么。** `--output-format json` 返回一轮会话结束后的结果对象，常见字段：`type`、`subtype`、`is_error`、`result`（回答正文）、`session_id`、`total_cost_usd`、`duration_ms`、`num_turns`。真正要取的是 `.result`：

   ```powershell
   $r = claude -p "列出所有 TODO" --output-format json | ConvertFrom-Json
   $r.result          # 回答正文
   $r.total_cost_usd  # 本次花了多少美元
   if ($r.is_error) { Write-Error $r.result }
   ```

3. **管道模式把 stdin 当资料。** `Get-Content build.log | claude -p "..."` 中，日志内容被拼成用户消息的一部分，提示词是指令。数据量大时注意 token 消耗；几百 MB 的日志应先 `Select-String "error"` 粗筛。

#### 退出码与重定向

无头模式遵守脚本约定：**结果写 stdout，报错写 stderr，退出码非零表示失败**。脚本里判断成败请用退出码，而不是匹配输出文本：

```powershell
claude -p "运行 python scripts/validate_mermaid.py 并总结失败项" --output-format json | Out-File run.json
if ($LASTEXITCODE -ne 0) { Write-Host "Claude 运行失败，见 run.json" }
```

#### 无头模式里"能不能动手"由谁决定

`-p` 模式下没人能点"允许"，要它真的改文件必须显式授权：

```powershell
claude -p "..." --permission-mode acceptEdits          # 自动接受文件编辑
claude -p "..." --allowedTools "Read,Grep,Bash(python scripts/md_to_pdf.py *)"  # 只放行白名单
claude -p "..." --permission-prompts none              # 该问的全拒绝，CI 用，保证不卡住
```

最稳妥的批量姿势：**先给白名单、再设预算上限**（`--max-budget-usd`），既不会卡在弹窗上，也不会失控烧钱。

### ③ IDE 集成

- VS Code 扩展：**`Anthropic.claude-code`**（侧边栏面板，与终端会话共享）
- `claude --ide`：启动时自动连接唯一可用 IDE
- 会话内 `/ide`：查看/管理连接状态
- `--chrome` / `--no-chrome`：Claude in Chrome 浏览器代理
- `--desktop`：在 Claude Desktop 应用打开（配合 `--continue` / `--resume`）

#### VS Code 面板（GUI）和终端 TUI 的命令一样吗？

**不一样。面板是同一套引擎之上的图形界面，但斜杠命令只支持一个子集。** 标「未验证」的是文档没有明说、按实际版本自行确认。

**两者共享**：会话历史（面板里的会话可 `claude --resume` 接回终端，反之亦然）、`settings.json`、`CLAUDE.md`、MCP 配置、hooks、skills、插件市场。同一会话不能同时在两处打开。

| 功能 | 终端 TUI | VS Code 面板 |
|---|---|---|
| 斜杠命令与 skills | 全部 | **子集**（输入 `/` 看当前可用的） |
| `!` 直接跑 shell | ✅ | ❌ |
| Tab 补全 | ✅ | ❌ |
| 权限模式切换 | `Shift+Tab` 循环 | 点输入框下方的模式指示器 |
| 回退 | `Esc Esc` / `/rewind` | `/rewind`，或悬停消息 → 回退按钮 |
| `@` 引用文件 | ✅（带 Tab 补全） | ✅（模糊匹配）+ `Alt+K` 插入选区引用 `@file.ts#5-10` |
| 编辑差异审阅 | 终端内 diff | **并排 diff + Accept / Reject 按钮** |
| 计划模式 | 文本 | 以 Markdown 文档打开，可直接批注 |
| 后台任务 | `Ctrl+B` 转后台 | 工具调用下方的「Run in background」按钮，`/tasks` 查看 |
| 外部编辑器 | `Ctrl+G` | 未验证 |
| Vim 模式 / 自定义键位 / `/theme` | ✅ | 未验证 |
| 数学公式渲染 | 否 | ✅（终端模式下不渲染） |
| 会话列表 | `-r` 选择器 | 侧边栏会话历史，支持搜索、重命名、归档 |

面板**有而 TUI 没有**的：可视化 diff 审阅、`@terminal:` 引用终端输出、右键「Add to Chat」、语音听写、界面化设置。

> **结论**：TUI 的命令**并非**都能在面板用。面板适合日常看 diff、改代码、审计划；`!`、Tab 补全、vim、自定义键位、`/terminal-setup` 这类终端特性，请用「终端里跑 `claude`」，或把扩展设为终端模式（Command Palette → "Open in Terminal"，或设置 `useTerminal: true`）。

### ④ 后台 / 云会话

这一节回答三个问题：**为什么要用**、**在哪里跑**、**怎么管**。

#### 先搞清楚三种"不占当前终端"的方式

| 方式 | 在哪里跑 | 上下文 | 适合什么 |
|---|---|---|---|
| `/fork` | 本机，同一进程内派生的后台 agent | **继承**当前完整对话 | 长任务，想继续聊别的 |
| `claude --bg` | **本机**独立后台会话 | 新会话，默认 `bgIsolation: worktree` | 关掉终端也要继续跑；脚本里批量起会话 |
| `claude --cloud` | **云端**沙箱 | 新会话，在 claude.ai 上可见 | 本机关机/网络不通也想推进；从别的设备接手 |

一句话：**`/fork` 共享你的上下文，`--bg` 在本机另起炉灶，`--cloud` 把工作移到云端。**

#### 本机后台会话（`--bg`）

```powershell
claude --bg "任务描述"      # 启动：立即返回，打印一个短 id（如 a3f2）
claude agents               # 看有哪些会话在跑（--json 供脚本解析，--all 含已完成）
claude logs a3f2            # 看它在干什么，不接管
claude attach a3f2          # 接管：接到当前终端，恢复完整交互
claude stop a3f2            # 停止：会话和对话都保留，之后还能 attach 回来
claude rm a3f2              # 完全删除：连同它的 worktree 一起清掉
claude respawn --all        # 升级 CLI 后让所有后台会话用新版本重启
```

完整生命周期：**`--bg` 启动 → `agents` 找到 id → `logs` 观察进展 → 需要介入时 `attach` → 完事 `stop`（保留）/ `rm`（清理）**。

后台会话默认 `bgIsolation: worktree`，在自己的 worktree 里干活，**在调用 `EnterWorktree` 之前不能改主工作区**（见 21.1）。配合 `--resume <session-id>` 时在同一 ID 下续跑；若该会话正在运行，会改成启动一个副本并提示。

#### 云端会话（`--cloud` / `--teleport`）

```powershell
claude --cloud "描述"                # 云端新建
claude --cloud <session_id>          # 附着已有云会话
claude --cloud <claude.ai/code 链接>  # 也可以用 URL 附着
claude --environment <ccpool_...>    # 建云会话并跑在指定的自托管环境上
claude --teleport [session]          # 恢复一个 teleport 会话
```

方向要分清：

| 命令 | 方向 |
|---|---|
| 会话内 `/teleport` | 把**当前本地会话推到云端**，或从 claude.ai **拉回本地**（双向） |
| `claude --cloud "描述"` | **云端新建** |
| `claude --cloud <id或URL>` | **附着**已有云会话 |
| `claude --teleport` | 恢复一个 teleport 会话 |

相关的斜杠命令（见第 9 章「云端 / 远程」）：`/remote-env`、`/web-setup`、`/cloud-plugins`、`/ultraplan` / `/ultrareview` / `/autofix-pr`。

#### 怎么选

```
任务很长，但我想在同一对话里继续追问结果？   → /fork
任务很长，我想关掉终端下班？                → claude --bg
任务很长，而且我本机根本跑不动/要出差？      → claude --cloud
只是问一句旁支问题，不想污染主线？          → /btw
```

---

## 6. 启动参数全表

以下为 `claude --help` 实测输出整理，按用途分组。

### 会话与续接

| 参数 | 说明 |
|---|---|
| `-c, --continue` | 续接当前目录最近一次会话 |
| `-r, --resume [id\|关键词]` | 按 ID 恢复，或打开交互式选择器 |
| `--fork-session` | 恢复时新建 session ID（原会话保留） |
| `--session-id <uuid>` | 指定会话 ID |
| `--from-pr [number\|url]` | 恢复与某个 PR 关联的会话 |
| `-n, --name <name>` | 会话显示名（提示框、resume 列表、终端标题） |
| `--no-session-persistence` | 不落盘（仅 `--print`），不可恢复 |
| `--tmux` / `--tmux=classic` | 为 worktree 建 tmux 会话 |

### 工作目录与工具授权

| 参数 | 说明 |
|---|---|
| `--add-dir <dirs...>` | 追加允许访问的目录 |
| `--tools <names...>` | 限定可用工具；`""` 全禁，`"default"` 全开 |
| `--disallowedTools <names...>` | 禁用的工具（支持 `Bash(git *)` 这类模式） |
| `--restricted` | 受限模式：剥离所有能执行命令/代码的工具 + WebFetch，忽略 user/project/local settings，文件工具限制在工作目录 |
| `--dangerously-skip-permissions` | 跳过全部权限检查（仅离线沙箱） |
| `--permission-mode <mode>` | `acceptEdits` / `auto` / `bypassPermissions` / `manual` / `dontAsk` / `plan` |
| `--permission-prompts host\|none` | `--print` 时由谁应答权限请求 |

### 模型

| 参数 |
|---|
| `--model <model>` |
| `--fallback-model <m...>` |
| `--effort <low\|medium\|high\|xhigh\|max>` |

### 输出与脚本化（配合 `-p`）

| 参数 | 说明 |
|---|---|
| `-p, --print` | 输出结果后退出 |
| `--output-format text\|json\|stream-json` | 输出格式 |
| `--input-format text\|stream-json` | 输入格式（stream-json 可实时流式输入） |
| `--json-schema <schema>` | 用 JSON Schema 约束结构化输出 |
| `--max-budget-usd <amount>` | 花费上限（仅 `--print`） |
| `--include-partial-messages` | 输出增量 token 块 |
| `--include-hook-events` | 输出完整 hook 生命周期事件 |
| `--replay-user-messages` | 回显 stdin 的用户消息 |
| `--forward-subagent-text` | 转发子代理的文本与思考块 |
| `--brief` | 启用 SendUserMessage（代理主动向你发消息） |
| `--prompt-suggestions` | 每轮后预测下一句提示 |

### 配置与自定义

| 参数 | 说明 |
|---|---|
| `--settings <file-or-json>` | 加载额外设置 |
| `--setting-sources user,project,local` | 选择加载哪些设置源 |
| `--system-prompt <prompt>` | 覆盖系统提示 |
| `--append-system-prompt <prompt>` | 追加系统提示 |
| `--system-prompt-file` / `--append-system-prompt-file` | 从文件读 |
| `--system-prompt-snapshot on\|off` | 每会话记录一次系统提示并原样复用 |
| `--exclude-dynamic-system-prompt-sections` | 把 cwd/env/memory/git 状态移出系统提示，提高跨用户缓存命中 |
| `--mcp-config <json...>` | 从 JSON 加载 MCP 服务器 |
| `--strict-mcp-config` | 只用 `--mcp-config` 里的 MCP |
| `--plugin-dir <path...>` | 加载本地插件（目录或 .zip） |
| `--plugin-url <url...>` | 从 URL 拉插件 .zip |
| `--agents <json>` | 内联定义子代理 |
| `--agent <agent>` | 指定会话使用的 agent |
| `--safe-mode` | 关闭**所有**自定义（CLAUDE.md、skills、插件、hooks、MCP、命令、agent、主题、键位），用于排障 |
| `--setting-sources` / `--settings` | 见上 |
| `--disallowedTools` | 见上 |
| `--disable-slash-commands` | 禁用全部 skills |

### 调试

| 参数 |
|---|
| `-d, --debug [filter]`（如 `api,hooks` 或 `!1p,!file`） |
| `--debug-file <path>` |
| `--verbose` |

### 其它

| 参数 | 说明 |
|---|---|
| `--ide` | 自动连接唯一可用 IDE |
| `--chrome` / `--no-chrome` | Claude in Chrome |
| `--desktop` | 在桌面应用打开 |
| `--remote-control [name]` | 开启远程控制（手机/网页遥控本机会话） |
| `--cloud [...]` | 云会话 |
| `--environment <id>` | 自托管云环境（`ccpool_...`） |
| `--file <file_id:path...>` | 启动时下载文件资源 |
| `-w, --worktree [name]` | 为会话新建 git worktree |
| `--restricted` | 见上 |
| `--betas <betas...>` | beta 头 |
| `-v, --version` / `-h, --help` | — |

### 顶层子命令

```
agents          管理后台代理
attach          把后台会话接到本终端
auth            管理认证
auto-mode       查看/重置 auto 模式分类器配置
doctor          安装健康检查
gateway         运行企业级 auth/telemetry 网关
import          从其他 AI 编码代理导入配置
install         安装原生构建
logs            查看后台会话输出
mcp             管理 MCP 服务器
plugin|plugins  管理插件
purge           删除某项目的全部 Claude Code 状态
respawn         重启后台会话
rm              删除后台会话及其 worktree
setup-token     设置长期有效令牌
stop|kill       停止后台会话
ultrareview     云端多代理代码审查（当前分支 / PR / base）
update|upgrade  检查并安装更新
```

---

## 7. 交互式界面详解

### 7.1 输入框的四种前缀

这是整个工具最高频的四个入口，务必记住：

| 前缀 | 名称 | 作用 | 示例 |
|---|---|---|---|
| `/` | 斜杠命令 | 调用内置命令或 skill | `/compact`、`/haca-workflow:haca` |
| `@` | 文件引用 | 把文件/目录内容直接塞进上下文 | `@scripts/md_to_pdf.py 这个脚本做了什么` |
| `!` | Bash 模式 | **直接执行**命令，结果进上下文，不经过模型 | `! git status` |
| `#` | 记忆模式 | 写入 CLAUDE.md（长期记忆） | `# 本项目统一用 4 空格缩进` |

> `!` 与让模型"去跑命令"不同：`!` 是你自己执行，输出给模型看，**不消耗模型决策**。

### 7.2 输入区操作

| 操作 | 方式 |
|---|---|
| 换行（不提交） | `Ctrl+J`（Windows 上 `Shift+Enter` 需终端支持） |
| 提交 | `Enter` |
| 队列提交 | `Ctrl+X` 然后 `Enter` —— 当前回合还在跑时排队 |
| 立即发送 | `Ctrl+Enter` 或 `Ctrl+X Ctrl+S` |
| 撤销输入 | `Ctrl+_` / `Ctrl+-` / `Ctrl+Shift+-` |
| 清空输入框 | `Ctrl+L` |
| 清屏 | `Ctrl+K`（macOS cmd+k） |
| 外部编辑器 | `Ctrl+G` 或 `Ctrl+X Ctrl+E` —— 用 `$EDITOR` 写长 prompt |
| 暂存草稿 | `Ctrl+S`（stash） |
| 粘贴图片 | **`Alt+V`**（Windows；macOS/Linux 为 `Ctrl+V`） |
| 上传附件游走 | `←` / `→` 在附件间切换 |
| 历史命令 | `↑` / `↓` |
| 历史搜索 | `Ctrl+R`（`Ctrl+S` 切换搜索范围） |
| 中止当前回合 | `Esc` 或 `Ctrl+C` |
| 杀死所有子 agent | `Ctrl+X Ctrl+K` |
| 退出 | `Ctrl+D` |

### 7.3 权限模式循环

**`Shift+Tab`**（老终端降级为 `Ctrl+M`）循环切换：

```
manual → acceptEdits → plan → auto → …
```

- `manual`：每一步都问
- `acceptEdits`：自动接受文件编辑，命令仍需确认（**日常最常用**）
- `plan`：只读规划，不改文件
- `auto`：按分类器自动决策
- `bypassPermissions`：全放行（危险）

### 7.4 模型与思考

| 快捷键 | 作用 |
|---|---|
| `Ctrl+P` | 模型选择器 |
| `Ctrl+Y` | 切到更新的模型 |
| `Ctrl+T` | 切换 thinking（是否显示/使用扩展思考） |
| `Ctrl+O` | 切换 fast mode |
| `Ctrl+W` | 切换 workflow 关键字 |
| 输入框左下角 | 显示当前模型、effort、上下文占用 |

### 7.5 视图控制

| 快捷键 | 作用 |
|---|---|
| `Ctrl+O` | 打开 transcript（完整历史；`Ctrl+E` 显示全部，`q`/`Esc` 退出） |
| `Ctrl+T` | 切换 todo 列表 |
| `Ctrl+Shift+B` | Brief 模式（只留摘要） |
| `Ctrl+]` | 打开 artifact |
| `Ctrl+U` / `Ctrl+D` | 半页上/下滚 |
| `Ctrl+B` / `Ctrl+F` | 整页上/下滚 |
| `Ctrl+Home` / `Ctrl+End` | 到顶/到底 |
| `Ctrl+B`（Task 上下文） | 把任务转后台 |

### 7.6 特殊交互

- **`/btw`**：问一个不打断主线的旁支问题（"顺便问一下…"）
- **`/copy [N]`**：复制模型第 N 条最近回复到剪贴板
- **`/focus`**：聚焦视图，只显示你的提问、摘要和回答
- **`/recap`**：立刻生成一句话会话摘要
- **`Ctrl+S`**：把当前草稿暂存起来（不是斜杠命令）
- **`/goal`**：设定完成标准，模型每轮自查是否达成
- **`/powerup`**：交互式入门小课，边玩边学功能

---

## 8. 快捷键全表

从 `claude.exe` 内嵌的默认绑定表实测提取（`context` 为生效场景）。

### Global

| 键 | 动作 |
|---|---|
| `Ctrl+C` | 中断 |
| `Ctrl+D` | 退出 |
| `Ctrl+T` | 切换 Todo |
| `Ctrl+O` | 切换 Transcript |
| `Ctrl+Shift+B` | 切换 Brief |
| `Ctrl+R` | 历史搜索 |
| `Ctrl+↑` / `Ctrl+↓` | 上/下一个改动文件 |
| `Ctrl+]` | 打开 Artifact |

### Chat（输入框）

| 键 | 动作 |
|---|---|
| `Esc` | 取消 |
| `Ctrl+L` | 清空输入 |
| `Ctrl+K` | 清屏 |
| `Ctrl+X Ctrl+K` | 杀掉所有 agent |
| `Shift+Tab`（或 `Ctrl+M`） | 循环权限模式 |
| `Ctrl+P` | 模型选择器 |
| `Ctrl+O` | fast mode |
| `Ctrl+Y` | 切到更新模型 |
| `Ctrl+T` | thinking 开关 |
| `Ctrl+W` | workflow 关键字开关 |
| `Enter` | 提交 |
| `Ctrl+X Enter` | 排队提交 |
| `Ctrl+X Ctrl+S` / `Ctrl+Enter` | 立即发送 |
| `Ctrl+J` | 换行 |
| `↑` / `↓` | 历史上/下 |
| `Ctrl+_` / `Ctrl+-` | 撤销 |
| `Ctrl+X Ctrl+E` / `Ctrl+G` | 外部编辑器 |
| `Ctrl+X Ctrl+A` | 切换 abovePrompt |
| `Ctrl+S` | 暂存草稿 |
| `Alt+V` | 粘贴图片（Windows） |
| `Space` | 按住说话（voice 模式） |

### Transcript（历史视图）

| 键 | 动作 |
|---|---|
| `Ctrl+E` | 显示全部/折叠 |
| `q` / `Esc` / `Ctrl+C` | 退出 |
| `j`/`k`、`↑`/`↓`、`Ctrl+N`/`Ctrl+P` | 行滚动 |
| `Space`/`b`、`Ctrl+U`/`Ctrl+D` | 页滚 |
| `g` / `Shift+G` | 到顶 / 到底 |

### 确认弹窗

| 键 | 动作 |
|---|---|
| `Enter` / `Esc` | 是 / 否 |
| `↑`/`↓`、`Tab` | 切换选项/字段 |
| `Space` | 切换勾选 |
| `Shift+Tab` | 循环模式 |

### 自定义键位

```
/keybindings
```

打开 `~/.claude/keybindings.json`。格式与默认表同构（`context` + `bindings`），本机当前**尚未创建**该文件。

---

## 9. 斜杠命令全表

以下按用途分类。带 ⭐ 的是高频命令。

### 会话与上下文

| 命令 | 说明 |
|---|---|
| ⭐ `/clear` | 清空对话历史 |
| ⭐ `/compact` | 压缩历史（摘要化）以腾出上下文 |
| `/autocompact` | 设置上下文多满时自动压缩 |
| ⭐ `/context` | 用彩色网格可视化上下文占用 |
| `/usage` | token 用量与花费（旧版叫 `/cost`） |
| `/usage-credits` | 额度配置 |
| `/effort` | 设置推理强度 |
| ⭐ `/model` | 切模型 |
| `/fast` | 快速模式 |
| `/thinking` | 思考模式 |
| ⭐ `/rewind` | 回退到之前某个点（可撤销代码改动） |
| ⭐ `/resume` | 恢复历史会话 |
| `/branch` | 从当前点分叉出新对话 |
| `/fork` | 派一个继承完整上下文的**后台 agent** |
| `/subtask` | 派子代理，结果回到本对话 |
| `/btw` | 旁支提问，不污染主线 |
| `/export` | 导出对话到文件或剪贴板 |
| `/recap` | 一句话摘要 |
| `/focus` | 聚焦视图 |
| `/copy [N]` | 复制第 N 条最近回复 |
| `/goal` | 设定完成目标（模型自查是否达成） |
| `/brief` | 只输出摘要模式 |
| `/loop`（`/loops`） | 循环任务（list/create/delete） |

### 项目与记忆

| 命令 | 说明 |
|---|---|
| ⭐ `/init` | 生成项目 `CLAUDE.md`，把代码库结构、命令、约定写进去 |
| ⭐ `/memory` | 编辑 CLAUDE.md 与记忆设置 |
| `/add-dir` | 增加可访问的工作目录 |
| `/cd` | 把会话切到别的目录 |
| `/files` | 指定要分析的文件/目录 |
| `/import` | 从其他 AI 编码代理导入配置 |
| `/team-onboarding` | 根据你的使用记录生成上手指南 |

### 权限与安全

| 命令 | 说明 |
|---|---|
| ⭐ `/permissions` | 查看/编辑允许与拒绝规则 |
| `/security-review` | 对当前改动做安全审查 |
| `/privacy-settings` | 隐私设置 |
| `/sandbox` | 沙箱设置 |
| `/auto-mode-setup` | 教 auto 模式认识你的环境 |
| `/hooks` | 查看各个工具事件上挂的 hook |
| `/plugin` | 插件管理 |

### 工具与集成

| 命令 | 说明 |
|---|---|
| ⭐ `/mcp` | MCP 服务器管理 |
| ⭐ `/skills` | 列出所有可用 skill |
| `/reload-plugins` | 激活插件改动（**装完插件必须执行**） |
| `/reload-skills` | 重新加载磁盘上变化的 skill |
| `/skill-doctor` | 显示哪些 skill 从未被用过、白吃上下文 |
| `/ide` | IDE 集成状态 |
| `/chrome` | Claude in Chrome 设置 |
| `/voice` | 语音模式开关 |
| `/install-github-app` | 给仓库装 Claude GitHub Actions |
| `/install-slack-app` | 装 Slack 应用 |
| `/design-login` / `/design-consent` / `/design-revoke` | 设计系统访问授权 |

### 云端 / 远程

| 命令 | 说明 |
|---|---|
| `/teleport` | 把会话推到云端，或从 claude.ai 恢复 |
| `claude --cloud`（CLI） | 建云会话 / 附着已有云会话 |
| `/remote-env` | 云 agent 默认环境 |
| `/ultraplan` | 云端起草计划，你可编辑批准 |
| ⭐ `/ultrareview` | 云端多代理审查当前分支 |
| `/autofix-pr` | 监视并自动修复当前 PR 的问题 |
| `/web-setup` | 用 GitHub 账号配置云会话 |
| `/cloud-plugins` | 云会话是否使用本机插件 |

### 界面与个性化

| 命令 | 说明 |
|---|---|
| `/config` | 打开设置 |
| `/theme` | 主题 |
| `/color` | 提示栏颜色 |
| `/tui` | 终端渲染器（`default` / `fullscreen`） |
| `/scroll-speed` | 滚轮速度 |
| `/keybindings` | 键位文件 |
| `/terminal-setup` | 终端集成配置 |
| `/statusline` | 状态行 |
| `/alias` | 命令别名 |
| `/output-style` | 输出风格 |

### 元信息与排障

| 命令 | 说明 |
|---|---|
| ⭐ `/help` | 帮助与命令列表 |
| `/doctor` | 完整体检（可修复） |
| `/status` | 状态 |
| `/version` | 版本 |
| `/release-notes` | 版本说明 |
| `/bug` / `/feedback` | 反馈或报 bug（会附带对话） |
| `/powerup` | 交互式功能小课 |
| `/upgrade` | 升级订阅 |
| `/stickers`、`/radio` | 彩蛋 |

> 命令集合随版本变化，**以会话内 `/help` 为最终准绳**。

---

## 10. 内置工具清单

这些是模型可调用的"手"。理解它们能预判它会做什么，也能在 `--tools` / `--disallowedTools` 里精确限制。

| 工具 | 作用 | 风险 |
|---|---|---|
| `Read` | 读文件（支持图片、PDF、notebook） | 低 |
| `Write` | 写文件 | 中 |
| `Edit` | 精确字符串替换 | 中 |
| `MultiEdit` | 一次多处替换 | 中 |
| `NotebookRead` / `NotebookEdit` | Jupyter 单元格操作 | 中 |
| `Glob` | 按文件名模式查找 | 低 |
| `Grep` | 内容检索（底层 ripgrep） | 低 |
| `LS` | 列目录 | 低 |
| `Bash` | 执行 shell 命令 | **高** |
| `PowerShell` | 执行 PowerShell 命令（Windows 专用） | **高** |
| `REPL` | 交互式代码执行 | **高** |
| `Task` | 派子代理 | 中 |
| `TaskOutput` | 读子代理输出 | 低 |
| `BashOutput` / `KillShell` | 读后台 shell 输出 / 杀掉它 | 中 |
| `WebFetch` | 抓取网页并转 markdown | 中（出网） |
| `WebSearch` | 联网搜索 | 中（出网） |
| `TodoWrite` | 维护任务清单 | 低 |
| `ExitPlanMode` | 退出计划模式 | 低 |
| `Skill` | 调用技能 | 低 |
| `SlashCommand` | 调用斜杠命令 | 低 |
| `AskUserQuestion` | 反问你 | 低 |
| `SendUserMessage` | 主动给你发消息（`--brief`） | 低 |
| `StructuredOutput` | 结构化输出 | 低 |
| `ListMcpResources` / `ReadMcpResource` | 读 MCP 资源 | 低 |

### 精确禁用示例

```powershell
# 禁止一切 git 写操作，禁止联网
claude --disallowedTools "Bash(git push*)" "Bash(git reset --hard*)" WebFetch WebSearch

# 只读审计
claude --tools "Read,Grep,Glob,LS"
```

---

## 11. 权限系统

### 11.1 五种模式

| 模式 | 行为 | 适用 |
|---|---|---|
| `manual` | 每个敏感操作都问 | 首次接触陌生仓库 |
| `acceptEdits` | 改文件自动放行，命令仍需确认 | **日常推荐** |
| `plan` | 只读，只出计划不动手 | 大改动前 |
| `auto` | 分类器判定，安全自动过 | 熟练后 |
| `bypassPermissions` | 全放行 | **仅离线沙箱** |
| `dontAsk` | 不问直接拒 | CI 严格模式 |

切换：`Shift+Tab` 循环，或 `--permission-mode`。

### 11.2 规则语法

在 `settings.json` 里：

```jsonc
{
  "permissions": {
    "allow": [
      "Bash(npm run test:*)",
      "Bash(git status)",
      "Bash(git diff:*)",
      "Read(//g/github/**)",
      "mcp__github__get_issue"
    ],
    "deny": [
      "Bash(rm -rf:*)",
      "Bash(git push --force:*)",
      "Read(./.env)",
      "Read(./secrets/**)",
      "WebFetch"
    ],
    "ask": [
      "Bash(npm publish:*)"
    ]
  }
}
```

规则形态：`工具名(参数模式)`。`:*` 表示前缀匹配（注意冒号）。`ask` 表示强制确认（优先级高于 allow）。

### 11.3 分层的设置文件

| 位置 | 作用域 | 是否入库 |
|---|---|---|
| `~/.claude/settings.json` | 用户级，所有项目 | 否 |
| `<repo>/.claude/settings.json` | 项目级 | **是**（团队共享） |
| `<repo>/.claude/settings.local.json` | 项目本地 | 否（加入 .gitignore） |
| 企业托管策略 | 最高优先级 | — |

### 11.4 安全底线

**务必知道**：
- `bypassPermissions` + 联网 = 模型可执行任意命令
- `--restricted` 是目前最实用的保底开关，它会剥离所有执行类工具
- CI 场景用 `--permission-prompts none`，任何本该询问的操作直接拒绝

---

## 12. 上下文与记忆

### 12.1 CLAUDE.md 三级结构

```
~/.claude/CLAUDE.md              # 全局：所有项目共享的偏好
<repo>/CLAUDE.md                 # 项目：构建命令、结构、约定（应入库）
<repo>/sub/dir/CLAUDE.md         # 子目录：局部约定
```

启动时按 cwd 自动向上发现并加载。用 `/init` 自动生成项目级文件。

**`@import` 语法**（在 CLAUDE.md 中引用其他文件）：

```markdown
见 @docs/architecture.md 了解架构
见 @~/.claude/rules/python.md 了解 Python 规范
```

支持相对路径、绝对路径、`~`。最多递归 5 层。

### 12.2 上下文管理

```
/context      # 彩色网格看每部分占多少
/compact      # 立刻压缩
/autocompact  # 设置自动压缩阈值
```

本机已配置：

```jsonc
"CLAUDE_CODE_AUTO_COMPACT_WINDOW": "500000",
"CLAUDE_AUTOCOMPACT_PCT_OVERRIDE": "80"
```

含义：上下文窗口按 500k 计，用到 80% 自动压缩。

### 12.3 提升上下文效率的技巧

1. **别让它自己找**：用 `@path/to/file` 精确喂
2. **先 `/clear` 再换话题**：跨话题残留会互相干扰
3. **长任务用 `/compact` 手动踩点**，别等自动触发
4. **`/skill-doctor`** 找出白占上下文的 skill
5. **`/brief`** 减少输出噪声
6. **`/rewind`** 回退错误分支，而不是在错误上下文里继续纠缠

---

## 13. 子代理与并行

这是 Claude Code 相对 Copilot 的最大结构性优势。

### 13.1 三种派生方式

| 命令 | 行为 | 上下文 |
|---|---|---|
| `/subtask` | 派子代理干活，结果回到本对话 | 继承你的完整上下文 |
| `/fork` | 派**后台 agent**，独立长时间运行 | 继承完整上下文 |
| `/btw` | 问旁支问题，答案不进入主历史 | 轻量 |

模型也会在需要时**自动**用 `Task` 工具派子代理（比如并行搜索多个方向）。

### 13.2 自定义子代理

放在 `.claude/agents/<name>.md`：

```markdown
---
name: security-auditor
description: 审查代码中的注入、越权与密钥泄露。只读，不改代码。
tools: Read, Grep, Glob
model: opus
---

你是安全审计员。对给定范围的代码：
1. 找出所有外部输入进入执行路径的位置
2. 检查是否有未过滤的 SQL / shell / 路径拼接
3. 检查硬编码凭据
输出：文件:行 → 风险等级 → 修复建议
```

调用：`/agents` 查看；或在 prompt 里说"用 security-auditor 审一下"。

`tools` 字段能做**工具级降权**，这是给子代理安全的正确做法，比事后检查靠谱。

### 13.3 后台会话管理

```powershell
claude agents                   # TUI 查看
claude agents --json            # 脚本化
claude agents --all --json      # 含已完成
claude attach a3f2              # 接管
claude logs a3f2
claude stop a3f2
claude respawn --all            # 全部用新版本重启
```

### 13.4 并行化实战

```
# 三个后台 agent 同时干三件事
/fork 遍历 src/ 下所有 .ts 文件，列出所有 any 类型
/fork 检查所有测试是否还在 30 秒内跑完
/fork 把 docs/ 里过期的 API 示例找出来
```

`Ctrl+B` 可把正在跑的任务转后台。

---

## 14. Skills 技能系统

### 14.1 是什么

Skill = **可被自动触发的方法论包**。跟 slash command 的区别：

| | Slash Command | Skill |
|---|---|---|
| 触发 | 你手动打 `/name` | 模型判断相关时**自动**加载 |
| 内容 | 一条指令 | 一整套流程 + 参考文档 + 脚本 |
| 上下文成本 | 常驻少量 | 按需加载详情 |

### 14.2 目录结构

```
~/.claude/skills/<skill-name>/
  SKILL.md          # 必须：frontmatter + 主指令
  references/       # 可选：细则文档，按需读
  scripts/          # 可选：可执行脚本
```

`SKILL.md` 的 frontmatter：

```markdown
---
name: pdf-bookmarks
description: 为 PDF 生成目录书签。当用户需要给 PDF 加书签、修复书签时使用。
allowed-tools: Read, Bash
---

# 步骤
1. 解析 MD 标题层级
2. ...
```

**`description` 决定触发率**——写不好就不会被用。

### 14.3 管理命令

```
/skills           # 列出
/reload-skills    # 磁盘改动后重载
/skill-doctor     # 找出从未使用的 skill
```

用 `claude plugin init <name>` 可脚手架一个新 skill。

---

## 15. Hooks 钩子系统

Hook = 在工具事件前后**强制执行**的动作。它不依赖模型"记得"，是硬约束。

### 15.1 配置位置

`~/.claude/settings.json` 或项目 `.claude/settings.json`：

```jsonc
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "python .claude/hooks/guard.py"
          }
        ]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Edit|Write|MultiEdit",
        "hooks": [
          { "type": "command", "command": "npx prettier --write $CLAUDE_FILE_PATHS" }
        ]
      }
    ],
    "Stop": [
      { "hooks": [ { "type": "command", "command": "echo done" } ] }
    ]
  }
}
```

### 15.2 主要事件

| 事件 | 时机 | 典型用途 |
|---|---|---|
| `PreToolUse` | 工具执行前 | 拦截危险命令、强制路径白名单 |
| `PostToolUse` | 工具执行后 | 自动格式化、自动 lint、自动跑测试 |
| `UserPromptSubmit` | 你提交 prompt 时 | 注入额外上下文 |
| `Notification` | 需要你注意时 | 桌面提醒、发消息 |
| `Stop` | 模型停止时 | 收尾、记录 |
| `SubagentStop` | 子代理停止时 | 汇总 |
| `PreCompact` | 压缩前 | 备份完整历史 |
| `SessionStart` / `SessionEnd` | 会话起止 | 环境准备、清理 |

### 15.3 退出码语义

- `0`：放行
- `2`：**阻断**，stderr 内容回给模型（可用于"你必须先做 X"）
- 其他：报错但不阻断

### 15.4 查看

```
/hooks      # 列出所有工具事件上挂的 hook
```

---

## 16. MCP 外部工具接入

MCP（Model Context Protocol）让 Claude Code 接入外部系统的工具。

### 16.1 添加服务器

```powershell
# HTTP
claude mcp add --transport http sentry https://mcp.sentry.dev/mcp

# HTTP + 认证头
claude mcp add --transport http corridor https://app.corridor.dev/api/mcp --header "Authorization: Bearer xxx"

# stdio + 环境变量
claude mcp add my-server -e API_KEY=xxx -- npx my-mcp-server

# stdio + 子进程参数
claude mcp add my-server -- my-command --some-flag arg1

# 直接给 JSON
claude mcp add-json weather '{"command":"npx","args":["-y","@modelcontextprotocol/server-weather"]}'
```

### 16.2 管理

```powershell
claude mcp list                     # 列表（未批准的 .mcp.json 显示 ⏸ Pending）
claude mcp get <name>               # 详情（含健康检查）
claude mcp login <name>             # OAuth 登录
claude mcp logout <name>
claude mcp remove <name>
claude mcp reset-project-choices    # 重置本项目的批准/拒绝记录
claude mcp add-from-claude-desktop  # 从 Claude Desktop 导入（Mac/WSL）
claude mcp serve                    # 反向：把 Claude Code 当 MCP 服务器
```

会话内：`/mcp`。

### 16.3 作用域

| 作用域 | 存储位置 | 共享 |
|---|---|---|
| `local` | 本机私有 | 否 |
| `project` | `<repo>/.mcp.json` | **是**（需逐个批准） |
| `user` | 用户级 | 全项目 |

`.mcp.json` 首次使用会提示批准，未批准的不会连接。

### 16.4 工具命名

MCP 工具在权限规则里写作 `mcp__<server>__<tool>`，例如：

```jsonc
"allow": ["mcp__github__get_issue", "mcp__playwright__*"]
```

---

## 17. 插件系统

插件是最外层的打包单位：**一个插件可以同时包含 commands + skills + agents + hooks + MCP 配置**。

### 17.1 概念关系

```
Marketplace（市场，一个 git 仓库或内置目录）
   └── Plugin（插件）
         ├── commands/   → 斜杠命令
         ├── skills/     → 技能
         ├── agents/     → 子代理
         ├── hooks/      → 钩子
         └── .mcp.json   → MCP 服务器
```

### 17.2 市场管理

```powershell
claude plugin marketplace list
claude plugin marketplace add <url|repo>            # 加市场
claude plugin marketplace remove <name>             # 移除（连带卸载其下插件）
claude plugin marketplace update <name>             # 更新市场清单
```

支持三种来源：
- `github`：`anthropics/claude-plugins-official`
- `git`：`https://github.com/binhua-jiang/haca-workflow.git`
- 内置：`anthropic-plugin-directory`

> **坑**：`claude plugin marketplace add git@github.com:...`（SSH）会因 host key 未信任失败，改用 HTTPS。

### 17.3 插件管理

```powershell
claude plugin list                          # 已安装
claude plugin install <name>[@marketplace]  # 安装
claude plugin uninstall <name>              # 卸载
claude plugin enable / disable <name>       # 启停
claude plugin update <name>                 # 更新（需重启生效）
claude plugin details <name>                # 组件清单 + 预估 token 成本 ⭐
claude plugin configure <name>              # 查看/设置插件选项
claude plugin validate <path>               # 校验 manifest / 组件
claude plugin init <name>                   # 脚手架新插件
claude plugin tag [path]                    # 创建 {name}--v{version} tag
claude plugin prune                         # 清理不再需要的自动依赖
claude plugin eval [target]                 # 跑插件的评测集
claude plugin test [dir]                    # 跑插件测试
```

会话内：`/plugin` 打开交互式管理器；**装完必须 `/reload-plugins`**。

### 17.4 `details` 是个被低估的命令

```
claude plugin details superpowers
```

它会告诉你这个插件塞了多少 command / skill / agent，以及**每个大致占多少常驻 token**。装插件前跑一下，能避免上下文被悄悄吃掉。

---

## 18. 本机已装插件详解

### 18.1 `superpowers@claude-plugins-official` v6.4.1

**定位**：一套完整的软件开发方法论，建立在可组合的 skill 之上。

核心理念（摘自其 README）：

> 当你开始构建东西时，它**不**直接跳去写代码。它退一步，先问你到底想做成什么。把 spec 从对话里挤出来之后，分块展示给你看——块足够短，你真的能读完。

它包含 15 个 skill：

| Skill | 作用 |
|---|---|
| `brainstorming` | 结构化头脑风暴，把模糊想法收敛成方案 |
| `writing-plans` | 写可执行计划 |
| `executing-plans` | 按计划执行 |
| `test-driven-development` | TDD 强制循环（红→绿→重构） |
| `systematic-debugging` | 系统化排障：先复现，再二分，再假设验证 |
| `receiving-code-review` | 如何**接受**代码评审意见（不盲从） |
| `requesting-code-review` | 如何**发起**评审请求 |
| `verification-before-completion` | 宣布完成前必须做的验证 |
| `subagent-driven-development` | 用子代理并行开发 |
| `dispatching-parallel-agents` | 并行调度多个代理 |
| `using-git-worktrees` | 用 worktree 隔离分支工作 |
| `finishing-a-development-branch` | 收尾：清理、合并、删分支 |
| `writing-skills` | 写自己的 skill |
| `using-superpowers` | 元技能：怎么用这套东西 |
| `diagnosing-superpowers` | 排障：为什么某个 skill 没触发 |

**体感**：它把 Claude Code 从"聪明的实习生"变成"有流程的工程师"。代价是**明显变慢**——每一步都要过一遍流程。适合正式项目，不适合改个错字。

同时提供 hooks（`hooks/` 目录），用于在关键节点注入提醒。

### 18.2 `haca-workflow@ai-coding-plugin-marketplace` v0.1.0

**定位**：HACA（Human-AI Collaborative Programming Workflow），**人在循环的四步协议**。

四步 + 三道证据门：

```
Step 1 需求澄清  ──证据门──▶
Step 2 方案设计  ──证据门──▶
Step 3 任务分解  ──证据门──▶
Step 4 构建
```

适用：模糊需求、评审类任务、需要人工分阶段确认的工作。

命令：

| 命令 | 作用 |
|---|---|
| `/haca-workflow:haca` | 从头进入 Step 1 |
| `/haca-workflow:haca-step1` | 直接进 Step 1 需求澄清 |
| `/haca-workflow:haca-step2` | Step 2 方案设计 |
| `/haca-workflow:haca-step3` | Step 3 任务分解 |
| `/haca-workflow:haca-step4` | Step 4 构建 |
| `/commit-message` | 按规范生成提交信息 |

配套 skill：

| Skill | 作用 |
|---|---|
| `clarify-requirements` | 需求澄清 |
| `risk-identification` | 风险识别 |
| `task-decomposition` | 任务分解 |
| `tdd-loop` | TDD 循环 |
| `evidence-gate` | 证据门校验 |
| `commit-message-rules` | 提交信息规范 |

**依赖**：需要 `superpowers`（官方市场提供）。

**安装/更新**：

```powershell
claude plugin marketplace add https://github.com/binhua-jiang/haca-workflow.git
claude plugin install haca-workflow@ai-coding-plugin-marketplace
# 更新
claude plugin marketplace update ai-coding-plugin-marketplace
claude plugin install haca-workflow@ai-coding-plugin-marketplace
```

安装后在会话内 `/reload-plugins`。

### 18.3 两个插件的关系

```
superpowers  ←── 方法论底座（TDD、调试、评审、并行）
      ↑
haca-workflow ── 业务协议层（四步澄清 + 证据门）
```

HACA 的 step 会**调用** superpowers 的 skill 来落地。所以两者一起装是合理的，单独装 HACA 会缺底座。

---

## 19. 值得安装的官方插件

官方市场 `claude-plugins-official` 提供了 50+ 插件。按价值排序的推荐：

### 第一优先（通用、直接提效）

| 插件 | 作用 |
|---|---|
| `commit-commands` | `/commit`、`/commit-push-pr` 等一套 git 提交命令 |
| `code-review` | 结构化代码审查流程 |
| `pr-review-toolkit` | 针对 PR 的完整评审工具集 |
| `skill-creator` | 交互式创建自己的 skill |
| `plugin-dev` | 开发自己的插件 |
| `claude-md-management` | CLAUDE.md 的维护与优化 |
| `session-report` | 生成会话报告 |

### 语言服务器（LSP，强烈推荐）

这些插件让 Claude Code 获得**精确的符号级导航**（跳转定义、找引用、类型检查），比纯 grep 强一个量级：

| 插件 | 语言 |
|---|---|
| `pyright-lsp` | Python |
| `typescript-lsp` | TypeScript / JavaScript |
| `gopls-lsp` | Go |
| `rust-analyzer-lsp` | Rust |
| `clangd-lsp` | C / C++ |
| `csharp-lsp` | C# |
| `jdtls-lsp` | Java |
| `kotlin-lsp` | Kotlin |
| `lua-lsp` | Lua |
| `php-lsp` | PHP |
| `ruby-lsp` | Ruby |
| `swift-lsp` | Swift |

### 质量与安全

| 插件 | 作用 |
|---|---|
| `code-simplifier` | 精简代码 |
| `code-modernization` | 现代化改造（旧语法迁移） |
| `claude-security` | 安全扫描 |
| `security-guidance` | 安全编码指导 |
| `hookify` | 把建议快速变成 hook |
| `verification-before-completion`（superpowers 内） | 完成前验证 |

### 工作流与设计

| 插件 | 作用 |
|---|---|
| `feature-dev` | 完整特性开发流程 |
| `frontend-design` | 前端设计 |
| `ralph-loop` | 循环迭代开发 |
| `brainstorming`（superpowers 内） | 方案发散 |
| `mcp-server-dev` | 开发 MCP 服务器 |
| `mcp-tunnels` | MCP 隧道 |
| `agent-sdk-dev` | Agent SDK 开发 |
| `claude-code-setup` | 初始配置向导 |

### 外部集成（`external_plugins/`）

| 插件 | 集成对象 |
|---|---|
| `github` | GitHub |
| `gitlab` | GitLab |
| `linear` | Linear |
| `asana` | Asana |
| `discord` | Discord |
| `telegram` | Telegram |
| `imessage` | iMessage |
| `playwright` | 浏览器自动化 |
| `context7` | 实时库文档 |
| `serena` | 语义代码检索 |
| `firebase` | Firebase |
| `terraform` | Terraform |
| `laravel-boost` | Laravel |

### 输出风格类

| 插件 | 作用 |
|---|---|
| `explanatory-output-style` | 边做边解释 |
| `learning-output-style` | 以学习为目的（引导你自己写） |

### 对本项目（Python + Markdown）的建议组合

```powershell
claude plugin install pyright-lsp@claude-plugins-official
claude plugin install commit-commands@claude-plugins-official
claude plugin install code-review@claude-plugins-official
claude plugin install skill-creator@claude-plugins-official
claude plugin install context7@claude-plugins-official
```

装完 `/reload-plugins`。

---

## 20. 会话管理

### 20.1 恢复与分叉

| 操作 | 命令 |
|---|---|
| 续最近一次 | `claude -c` |
| 挑一个恢复 | `claude -r`（交互选择器） |
| 按 ID 恢复 | `claude -r <session-id>` |
| 按关键词搜 | `claude -r "pdf书签"` |
| 恢复但新建 ID | `claude -r <id> --fork-session` |
| 恢复并开新 worktree | `claude -r <id> --worktree` |
| 关联 PR 的会话 | `claude --from-pr 123` |
| 命名会话 | `claude -n "重构导出模块"` |

会话内：`/resume`、`/branch`。

### 20.2 回退

```
/rewind
```

可回退到历史任一节点，**并可选撤销该点之后的文件改动**。这是纠错的第一手段——比在错误分支上继续解释有效得多。

### 20.3 导出

```
/export              # 交互选择导出到文件或剪贴板
```

### 20.4 存储位置

```
~/.claude/projects/<encoded-cwd>/    # 会话 transcript
~/.claude/history.jsonl              # 输入历史
~/.claude/file-history/              # 文件改动快照
~/.claude/sessions/                  # 会话元数据
```

### 20.5 清理

```powershell
claude purge <path>                  # 删除某项目的全部状态
claude purge --dry-run <path>        # 先看会删什么
```

---

## 21. Git / PR / CI 集成

### 21.1 Worktree 隔离

```powershell
claude -w "feature-auth"             # 新建 worktree 并在其中开会话
claude -w "fix" --tmux               # 配 tmux 会话
```

好处：多个 Claude Code 会话并行工作互不干扰。配合 `using-git-worktrees` skill 使用。

### 21.2 PR 相关

```
/install-github-app      # 给仓库装 Claude GitHub Actions
/ultrareview             # 云端多代理审查当前分支
/autofix-pr              # 监视并自动修 PR 问题
```

```powershell
claude ultrareview                   # 审查当前分支
claude ultrareview 123               # 审查 PR #123
claude ultrareview main              # 与 main 对比
claude --from-pr 123                 # 恢复该 PR 的会话
```

`ultrareview` 是多代理并行找 bug 并**验证**，比单轮 review 更靠谱。

### 21.3 常用 git 组合

```
你：把 src/ 下的同步 IO 全部改成异步，然后提交
Claude：（读代码）→（改 14 个文件）→（跑测试）→（git diff 自查）→（commit）
```

配合 `commit-commands` 插件可获得 `/commit`、`/commit-push-pr`。

---

## 22. 无头模式与脚本化

### 22.1 基础

```powershell
claude -p "这个仓库用了什么测试框架"
claude -p "把 README 里的 TODO 提取成清单"
```

### 22.2 结构化输出

```powershell
claude -p "统计每个 .py 文件的函数数量" --output-format json
```

返回单条 JSON 结果，含 `result`、`cost_usd`、`duration_ms` 等。

用 schema 强制字段：

```powershell
claude -p "分析 scripts/ 下每个脚本" `
  --json-schema '{"type":"object","properties":{"scripts":{"type":"array","items":{"type":"object","properties":{"file":{"type":"string"},"purpose":{"type":"string"}},"required":["file","purpose"]}}},"required":["scripts"]}'
```

### 22.3 流式

```powershell
claude -p "重构这个文件" --output-format stream-json --include-partial-messages
```

每个事件一行 JSON，便于实时解析。

### 22.4 管道

```powershell
Get-Content build.log | claude -p "列出所有编译错误的行号和原因"
git diff | claude -p "用中文写一段 commit message"
```

### 22.5 预算控制

```powershell
claude -p "大范围重构" --max-budget-usd 1.5
```

超预算自动停。**批量任务必用**。

### 22.6 CI 中的安全姿势

```powershell
claude -p "运行 lint 并修复可自动修复的问题" `
  --permission-mode acceptEdits `
  --permission-prompts none `
  --max-budget-usd 0.5 `
  --output-format json
```

`--permission-prompts none` 让任何本该询问的操作**直接拒绝**，避免 CI 卡住。

### 22.7 非交互模式的注意事项

- workspace 信任弹窗**会跳过**（因为不交互）
- 设置文件校验失败会**静默忽略**
- 因此务必在**信任的目录**里跑

---

## 23. 配置体系

### 23.1 文件层级与优先级

```
企业托管策略（最高）
  ↓
--settings / --setting-sources（命令行）
  ↓
<repo>/.claude/settings.local.json（个人本地）
  ↓
<repo>/.claude/settings.json（项目，入库）
  ↓
~/.claude/settings.json（用户级）
  ↓
内置默认（最低）
```

用 `--setting-sources user,project,local` 可显式选择只加载哪几层。

### 23.2 settings.json 常用字段

```jsonc
{
  "model": "sonnet",
  "env": { "KEY": "value" },

  "permissions": {
    "allow": [], "deny": [], "ask": [],
    "defaultMode": "acceptEdits",
    "additionalDirectories": ["G:/other-project"]
  },

  "hooks": { "PreToolUse": [], "PostToolUse": [] },

  "enabledPlugins": { "name@marketplace": true },
  "extraKnownMarketplaces": { "name": { "source": {...} } },

  "modelSettings": { "<model>": { "effortLevel": "xhigh" } },

  "mcpServers": {},

  "includeCoAuthoredBy": false,       // git 提交是否加 Co-Authored-By
  "cleanupPeriodDays": 30,            // 历史保留天数
  "statusLine": { "type": "command", "command": "..." },
  "outputStyle": "default",
  "autoCompactEnabled": true,
  "theme": "dark"
}
```

### 23.3 常用环境变量

| 变量 | 作用 |
|---|---|
| `ANTHROPIC_API_KEY` / `ANTHROPIC_AUTH_TOKEN` | 认证 |
| `ANTHROPIC_BASE_URL` | 网关地址 |
| `ANTHROPIC_MODEL` | 默认模型 |
| `ANTHROPIC_DEFAULT_{HAIKU,SONNET,OPUS}_MODEL` | 别名映射 |
| `ANTHROPIC_SMALL_FAST_MODEL` | 小任务用的快模型 |
| `CLAUDE_CODE_SUBAGENT_MODEL` | 子代理模型 |
| `CLAUDE_CODE_AUTO_COMPACT_WINDOW` | 自动压缩窗口 |
| `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` | 自动压缩百分比 |
| `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` | 关闭非必要遥测 |
| `CLAUDE_CODE_DISABLE_1M_CONTEXT` | 关闭 1M 上下文 |
| `CLAUDE_CODE_ATTRIBUTION_HEADER` | 归属头 |
| `MAX_MCP_OUTPUT_TOKENS` | MCP 输出上限 |
| `BASH_MAX_TIMEOUT_MS` | 命令超时 |
| `DISABLE_AUTOUPDATER` | 关闭自动更新 |
| `EDITOR` / `VISUAL` | `Ctrl+G` 用的编辑器 |

---

## 24. 故障排查

### 24.1 分层诊断

| 症状 | 手段 |
|---|---|
| 整体不对劲 | `/doctor` |
| 怀疑配置坏了 | `claude --safe-mode` 启动（关掉所有自定义） |
| 某个 hook 不触发 | `/hooks` → `claude -d hooks` |
| API 报错 | `claude -d api` |
| 文件工具读不到 | `/context` → 检查 cwd 与 `--add-dir` |
| MCP 不连 | `claude mcp list` / `claude mcp get <name>` |
| 插件不生效 | `/reload-plugins`；`claude plugin details <name>` |
| 上下文爆掉 | `/compact` → `/skill-doctor` → 卸无关插件 |
| 内存暴涨 | `/heapdump` |

### 24.2 常见坑

**① 网关 IP 白名单**
本机网关 `https://llm-api.fuxinsoft.cn` 仅福昕办公网可访问。离开内网会全部 403/超时。

**② SSH 加市场失败**
```
claude plugin marketplace add git@github.com:...   ❌ host key 未信任
claude plugin marketplace add https://github.com/...  ✅
```

**③ 装完插件没反应**
必须 `/reload-plugins`，或者重启会话。

**④ Node 版本警告**
`EBADENGINE` 是警告不是错误，原生 exe 不依赖本机 Node。

**⑤ `unrecognized_model` 噪音**
网关对非白名单模型的报错。白名单只有 `glm-5.1` / `glm-5.x` / `glm-5.x-fx`。报错信息会回显白名单，可直接用来探测。

**⑥ 中文乱码**
```powershell
[Console]::OutputEncoding = [Text.Encoding]::UTF8
```

### 24.3 干净重置

```powershell
claude purge <project-path>          # 只清某个项目
```

彻底重装：

```powershell
npm uninstall -g @anthropic-ai/claude-code
Remove-Item -Recurse $env:USERPROFILE\.claude
npm i -g @anthropic-ai/claude-code
```

> 注意：`Remove-Item ~/.claude` 会删掉**所有会话历史、插件、技能、键位**。先备份。

---

## 25. 本机环境速查表

| 项目 | 值 |
|---|---|
| 版本 | 2.1.296 |
| 可执行入口 | `C:\Users\heju_tian\AppData\Roaming\npm\claude.ps1` |
| 实际二进制 | `...\node_modules\@anthropic-ai\claude-code\bin\claude.exe`（~260 MB） |
| 配置目录 | `C:\Users\heju_tian\.claude\` |
| 主配置 | `.claude\settings.json` |
| 网关 | `https://llm-api.fuxinsoft.cn`（Anthropic 风格）；OpenAI 风格为 `/v1` |
| 默认模型 | `sonnet` → `glm-5.x` |
| 已装插件 | `haca-workflow@ai-coding-plugin-marketplace` 0.1.0 |
| | `superpowers@claude-plugins-official` 6.4.1 |
| 已配市场 | `anthropic-plugin-directory`（内置） |
| | `ai-coding-plugin-marketplace`（Git: binhua-jiang/haca-workflow） |
| | `claude-plugins-official`（GitHub: anthropics/claude-plugins-official） |
| MCP 服务器 | 无 |
| 自定义键位 | 无（用默认） |
| 自动压缩 | 窗口 500k，80% 触发 |
| Effort | `xhigh` |
| IDE 扩展 | `Anthropic.claude-code` |
| Node | v20.14.0（低于建议的 22，仅警告） |
| 常用 Python 环境 | `G:\paddleocrtable\.venv\Scripts\python.exe` |

### 日常最常用的 12 个动作

```powershell
claude                                  # 进入会话
claude -c                               # 续上次
claude -r                               # 挑一个恢复
claude -p "<任务>"                       # 一次性
claude plugin details <name>            # 装插件前看成本
claude doctor                           # 出问题先跑
```

```
@file 精确喂上下文
! cmd 自己执行命令
# 写进记忆
/compact 腾上下文
/context 看占用
/rewind 回退纠错
Shift+Tab 切权限模式
```

---

## 26. 上手路线

### 第 1 天：建立肌肉记忆

- 只用三件事：`claude` 进会话、`@` 引文件、`Shift+Tab` 切权限
- 目标：习惯"描述任务"而不是"描述代码"

### 第 1 周：学会控上下文

- `/init` 生成本项目的 `CLAUDE.md`
- 每次换话题前 `/clear`
- 感觉变慢或变笨时 `/compact`
- 学会 `/rewind`

### 第 2 周：上工具链

- 装 `pyright-lsp`（本项目是 Python）
- 装 `commit-commands`
- 写第一个自己的 skill（比如把 `md_to_pdf.py` 的流程封装）
- 用 `-p` 把某个重复劳动脚本化

### 第 3 周：上方法论

- 试 `superpowers` 的 `test-driven-development`
- 试 `haca-workflow` 的 `/haca-workflow:haca` 走一遍四步
- 二选一作为主流程，别同时开

### 第 4 周：控风险

- 写 `.claude/settings.json` 的 `deny` 规则
- 加一个 `PreToolUse` hook 拦截危险命令
- 用 `--restricted` 试一次不可信仓库

---

## 附录 A：与 Copilot 的取舍建议

**用 Copilot**：
- 写单个函数、补全、重命名
- 快速查 API
- 不想离开编辑器
- 团队里只有它

**用 Claude Code**：
- 跨多文件的系统性改动
- 需要跑测试验证的重构
- 一次性脚本化任务
- 从零搭项目骨架
- 需要 git 操作的收尾工作

**同时用**：
- Copilot 负责"手"，Claude Code 负责"腿"
- 或者：Claude Code 里开着 VS Code 扩展（`--ide`），改完直接在编辑器看 diff

---

## 附录 B：本文档的可信度说明

| 内容 | 来源 |
|---|---|
| 版本号、全部 CLI 参数、子命令 | `claude --help` 实测 |
| 快捷键与默认绑定 | `claude.exe` 内嵌默认键位表提取 |
| 斜杠命令及描述 | `claude.exe` 内嵌命令表提取 |
| 内置工具清单 | `claude.exe` 工具名提取 |
| 插件清单与版本 | `claude plugin list` / `marketplace list` 实测 |
| 本机配置 | `~/.claude/settings.json` 实读（令牌已脱敏） |
| 插件功能描述 | 插件仓库 README 原文 |
| 权限模式、hooks、MCP 用法 | CLI help + 官方文档结构 |

**未能实测的部分**（标注为"应为"或省略）：云会话、远程控制、企业 gateway、部分 beta 参数——本机环境无对应凭据或服务。

---

*文档生成于 2026-11-19，基于 Claude Code v2.1.296。版本迭代较快，命令集请以 `/help` 为准。*