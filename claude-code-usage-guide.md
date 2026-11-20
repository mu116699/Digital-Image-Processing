# Claude Code 使用手册（快速掌握版）

> 基于本机实测 **Claude Code v2.1.296**（Windows / PowerShell）。
> 目标：**一小时上手，一周熟练**。每节末尾都有可直接敲的例子，全部围绕本仓库的真实文件。
> 想查更细的参数、工具清单或按主题深入，见留档的 [完整版（claude-code-usage-guide-full.md）](claude-code-usage-guide-full.md)。

---

## 目录

1. [十分钟入门：最小可用命令集](#1-十分钟入门最小可用命令集)
2. [斜杠命令速查（按"我想干嘛"查）](#2-斜杠命令速查按我想干嘛查)
3. [快捷键速查](#3-快捷键速查)
4. [对接网关、模型与四种使用形态](#4-对接网关模型与四种使用形态)
5. [权限、工具与安全姿势](#5-权限工具与安全姿势)
6. [上下文与记忆](#6-上下文与记忆)
7. [子代理、后台会话与云会话](#7-子代理后台会话与云会话)
8. [技能、钩子、MCP、插件](#8-技能钩子mcp插件)
9. [Git、回退与会话管理](#9-git回退与会话管理)
10. [无头模式与脚本化](#10-无头模式与脚本化)
11. [配置与排障](#11-配置与排障)
12. [好用清单与 30 天路线](#12-好用清单与-30-天路线)
13. [完整参考（进阶查阅）](#13-完整参考进阶查阅)

---

## 0. 先看这一页

### 0.1 它是什么

Claude Code 是一个**能在你仓库里干活**的终端代理：你描述目标，它自己读文件、跑命令、改代码、提交 git，直到目标达成。

和 Copilot 的区别一句话：

| | Copilot | Claude Code |
|---|---|---|
| 你给它的 | 一段代码的上下文 | 一个任务 |
| 它能做的 | 补全、建议 | 读多个文件、跑测试、装依赖、提交 |
| 心智负担 | 少 | 多（需要权限、上下文管理） |

所以掌握 Claude Code，本质是掌握四件事：**怎么给它任务、怎么控制它动手、怎么管上下文、怎么控制成本与风险**。本手册就按这四件事组织。

### 0.2 贯穿全书的练习任务

下面所有例子都服务于同一个任务，并且都用得到本仓库的真实文件：

> **任务**：给 `feature-descriptors-notes.md` 新增一节「ORB 描述子」→ 校验 → 生成带书签的 PDF → 提交。

这个仓库的约定（见 `CLAUDE.md`）刚好覆盖了全部要点：每篇笔记有 `.md / .html / .pdf` 三个文件、PDF 必须带书签、公式不能含未转义的 `< > &`。

### 0.3 开始之前

```powershell
cd G:\github\Digital-Image-Processing
git switch -c learn-claude-code     # 建学习分支，练坏了一键丢弃
claude --version                    # 应 ≥ 2.1.296
```

> 练习结束：`git switch main` 后 `git branch -D learn-claude-code`，学习分支上的所有改动全部丢弃。

---

## 1. 十分钟入门：最小可用命令集

记住下面这张表就能开始用。

| 你要做的 | 怎么做 | 说明 |
|---|---|---|
| 进入会话 | `claude` | 在当前目录开交互会话 |
| 续上次 | `claude -c` | 同一目录最近一次 |
| 挑一个恢复 | `claude -r` | 列表选择器 |
| 一次性提问 | `claude -p "问题"` | 答完退出，适合脚本 |
| 把文件喂给它 | 输入 `@路径` | 如 `@scripts/md_to_pdf.py` |
| 自己跑命令 | 输入 `! 命令` | 如 `! git status`，输出进上下文，不消耗模型决策 |
| 让它记住 | 输入 `# 一句话` | 写进 `CLAUDE.md` |
| 切权限模式 | `Shift+Tab` | `manual → acceptEdits → plan → auto` |
| 看上下文占用 | `/context` | 彩色网格 |
| 腾上下文 | `/compact` | 立刻压缩 |
| 改错了撤回 | `/rewind` | 对话和文件一起回退 |
| 退出 | `Ctrl+D` | — |

### 🔧 例 1：第一次对话

```powershell
cd G:\github\Digital-Image-Processing
claude
```

进入后**一条一条**输入（不要一次粘贴）：

```
@scripts/md_to_pdf.py 这个脚本的流程是什么？它依赖哪些本地模块？
```

**你应该看到**：它会自己再去读 `scripts/add_pdf_bookmarks.py`（被 import 的那个），然后说明流程是 MD → HTML → headless Edge 打印 → 写书签。

```
! git status
```

**你应该看到**：命令输出直接出现，**没有**模型回复——它没参与。

```
# 本仓库的 PDF 必须带书签；改完 MD 必须重新生成 HTML 和 PDF
```

**你应该看到**：确认已写入记忆，下次启动也生效。

```
/context
```

**你应该看到**：彩色网格，能看到刚才 `@` 进来的文件占了多大一块。

### 🔧 例 2：让它按你的意思干活

```
参照 feature-descriptors-notes.md 里 SIFT 那一节的写法，给我一段 ORB 描述子的提纲，只列标题。
```

**你应该看到**：一段标题列表，**没有改文件**。继续让它写：

```
按提纲写正文。公式里的 < > & 要转义。写完告诉我改了哪几处。
```

第一次写文件时会**请求授权**。想省掉后续同类确认：先 `Shift+Tab` 切到 `acceptEdits`。

### 🔧 例 3：发现改错后一键回退

```
把 feature-descriptors-notes.md 里所有关于 SIFT 的内容删掉
```

等它删完，用 `! git diff --stat` 确认删多了，然后：

```
/rewind
```

选择**删除之前**的节点，并勾选"同时撤销文件改动"。**你应该看到**：`git diff` 重新变空，对话里那条错误指令也消失了。

### 十条最值得背的规则

1. **描述任务，不描述代码**："把导出改成异步并跑通测试"，而不是"在第 42 行加 await"。
2. **上下文用 `@` 精确喂**，别让它到处翻文件。
3. **先 `plan` 模式看方案，再放行执行**。
4. **换话题前 `/clear`**，同一话题变大就 `/compact`。
5. **要它查/看/总结**用 `/subtask`：答案回到主对话，过程不进上下文。
6. **长任务放后台**：`claude --bg "..."` 或会话内 `Ctrl+B`。
7. **写坏了 `/rewind`**，不要在错误上下文里继续解释。
8. **提交前让它自己 `git diff` 自查**。
9. **只有只读需求就用只读工具**：`--tools "Read,Grep,Glob"` 或 `plan` 模式。
10. **成本要看得见**：`/usage` 看花费，`-p` 批量任务加 `--max-budget-usd`。

---

## 2. 斜杠命令速查（按"我想干嘛"查）

不用背全部，按需求查这张表即可。`⭐` 是高频。命令集合以会话内 `/help` 为准。

### 2.1 控制上下文

| 我想 | 命令 | 例子 |
|---|---|---|
| 看里面装了什么 | ⭐ `/context` | 对话长了先看一眼，哪个文件吃掉了 token |
| 压缩 | ⭐ `/compact` | 讨论完设计、开始写代码前压一次 |
| 清空重来 | ⭐ `/clear` | 换话题时 |
| 省输出 | `/brief` | 只要摘要时 |
| 看花了多少 | `/usage` | 跑完一批 `-p` 任务后 |

### 2.2 出错了 / 走偏了

| 我想 | 命令 | 例子 |
|---|---|---|
| 撤回 | ⭐ `/rewind` | 删错文件、改错范围 |
| 从某处分叉 | `/branch` | 想换方案但保留原路 |
| 一句话总结 | `/recap` | 离开一阵回来时 |
| 问个旁支问题 | `/btw` | "顺便问一下，这个函数真是 O(n) 吗？"（答案不进主历史） |
| 复制上一条回答 | `/copy` | 需要粘到别处时 |

### 2.3 让它知道更多

| 我想 | 命令 | 例子 |
|---|---|---|
| 给项目建档 | ⭐ `/init` | 给本仓库生成 `CLAUDE.md`（已有则更新） |
| 派个搜索 | `/subtask` | "列出 scripts/ 下每个脚本的职责" |
| 派个后台 agent | `/fork` | 长时间探索，主对话继续聊 |
| 设完成标准 | `/goal` | "完成标准：PDF 生成成功且书签正确" |
| 定时重复 | `/loop` | "每 10 分钟检查一次 CI" |

### 2.4 工具与集成

| 我想 | 命令 | 例子 |
|---|---|---|
| 看 MCP | `/mcp` | 查看/管理外部工具服务器 |
| 看插件 | `/plugins` | 列出已装插件 |
| 看技能 | `/skills` | 列出可用 skills |
| 看钩子 | `/hooks` | 查看各事件挂的 hook |
| 用浏览器 | `/chrome` | 打开浏览器代理 |
| 上 git 平台 | `/install-github-app` | 给仓库装 GitHub Actions |

### 2.5 会话、模型与账号

| 我想 | 命令 | 例子 |
|---|---|---|
| 换模型 | ⭐ `/model` | `/model sonnet` → `glm-5.x` |
| 设推理强度 | `/effort` | `/effort xhigh` |
| 恢复历史 | ⭐ `/resume` | 或直接 `claude -r` |
| 导出 | `/export` | 导出到文件或剪贴板 |
| 体检 | ⭐ `/doctor` | 出问题先跑这个 |
| 状态 | `/status` | 模型、权限、MCP 连接 |
| 反馈 | `/bug` | 附带当前对话 |

### 🔧 例 4：五分钟把高频命令用一遍

在会话里依次执行，每做完一条看一眼结果：

```
/context
```
→ 网格图，当前谁占得多。

```
/compact
```
→ 历史被摘要化，再看 `/context` 已经腾出空间。

```
/goal 完成标准：feature-descriptors-notes.md 末尾多出"ORB 描述子"一节；之后能成功运行 python scripts/md_to_pdf.py feature-descriptors-notes.md
```
→ 它记住标准，每轮自查。

```
/btw 本仓库里哪几篇笔记用了 Mermaid？
```
→ 回答完，主对话像没发生过一样。

```
/model
```
→ 弹出模型选择器（本机映射到 `glm-5.x` / `glm-5.1`）。

---

## 3. 快捷键速查

只需背**加粗**的几个，其余按需查。

| 键 | 作用 | 使用场景 |
|---|---|---|
| **`Enter`** | 提交 | — |
| **`Esc`** | 打断当前回合 | 发现它在乱改 |
| **`Shift+Tab`** | 循环权限模式 | 切 `acceptEdits` / `plan` |
| **`Esc Esc`** / `/rewind` | 回退 | 改错了 |
| **`Ctrl+C`** | 中断 | — |
| **`Ctrl+D`** | 退出 | — |
| **`Ctrl+J`** | 换行不提交 | 写多行 prompt |
| **`↑` / `↓`** | 历史输入 | — |
| **`Ctrl+R`** | 搜历史 | "上次那条命令怎么写的" |
| `Ctrl+G` | 外部编辑器 | 长 prompt |
| `Ctrl+O` | 完整历史视图 | 往回翻 |
| `Ctrl+K` | 清屏 | — |
| `Alt+V` | 粘贴图片 | Windows |
| `Ctrl+B` | 任务转后台 | 长任务 |
| `Ctrl+X Enter` | 排队发送 | 它在跑时先排好下一句 |
| `Ctrl+P` | 模型选择器 | — |
| `Ctrl+T` | 切换 thinking | 复杂问题 vs 简单问题 |

自定义键位：`/keybindings`，写入 `~/.claude/keybindings.json`。

### 🎯 真正用起来的三件事

1. **`Alt+V` 粘截图**：报错弹窗、界面问题，截图比描述快。
2. **`Ctrl+X Enter` 排队**：它在跑长任务时，先把"接下来做什么"排上。
3. **`Ctrl+B` 转后台**：测试跑很久时，先转后台再开下一个话题。

---

## 4. 对接网关、模型与四种使用形态

### 4.1 安装与自检

```powershell
npm i -g @anthropic-ai/claude-code
claude --version          # 2.1.296 (Claude Code)
claude doctor             # 安装完整性、配置合法性、MCP
claude install stable     # 重装原生构建（doctor 报损坏时）
```

Node 版本低于 22 会打印 `EBADENGINE`，这是警告不是错误。

### 4.2 网关配置（公司 AI Gateway）

编辑 `C:\Users\<用户名>\.claude\settings.json`：

```jsonc
{
  "env": {
    "ANTHROPIC_AUTH_TOKEN": "你的 API Key",            // 勿外传
    "ANTHROPIC_BASE_URL": "https://llm-api.fuxinsoft.cn",
    "ANTHROPIC_MODEL": "glm-5.x",
    "ANTHROPIC_SMALL_FAST_MODEL": "glm-5.x",
    "ANTHROPIC_DEFAULT_HAIKU_MODEL": "glm-5.x",
    "ANTHROPIC_DEFAULT_SONNET_MODEL": "glm-5.x",
    "ANTHROPIC_DEFAULT_OPUS_MODEL": "glm-5.x",
    "CLAUDE_CODE_SUBAGENT_MODEL": "glm-5.x",
    "CLAUDE_CODE_AUTO_COMPACT_WINDOW": "500000",
    "CLAUDE_AUTOCOMPACT_PCT_OVERRIDE": "80",
    "CLAUDE_CODE_ATTRIBUTION_HEADER": "0",
    "CLAUDE_CODE_DISABLE_1M_CONTEXT": "1",
    "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1"
  },
  "model": "sonnet"
}
```

并在 `C:\Users\<用户名>\.claude.json` 中设 `"hasCompletedOnboarding": true`。

**三个别名决定大部分行为**：

| 别名 `--model` | 本机映射 | 用途 |
|---|---|---|
| `haiku` | `glm-5.x-fx` | 小任务、后台 |
| `sonnet` | `glm-5.x` | 日常主对话 |
| `opus` | `glm-5.1` | 最难的问题 |

配置优先级：命令行 > 环境变量 > `settings.json` 的 `env`。

### 4.3 四种使用形态，怎么选

| 形态 | 进入方式 | 适合 | 不适合 |
|---|---|---|---|
| **交互式 TUI** | `claude` | 主战场：边聊边改 | 脚本化 |
| **无头模式** | `claude -p "..."` | 一次性问题、CI、管道 | 需要反复确认的任务 |
| **VS Code 面板** | 侧边栏图标 | 看 diff、点按钮审批、看计划文档 | `!`、Tab 补全等终端特性 |
| **后台 / 云** | `claude --bg` / `--cloud` | 长时间任务、关终端继续跑 | 需要实时盯着的任务 |

**VS Code 面板 vs 终端 TUI（高频问题）**：两者共享会话历史和配置，但**面板只支持一部分斜杠命令**。`!` 执行 shell、Tab 补全、Vim、自定义键位、`/theme` 只有 TUI 有；面板强在并排 diff + Accept/Reject 按钮、`Alt+K` 插入选区引用、数学公式渲染。要用终端特性：终端里跑 `claude`，或设 `useTerminal: true`。

### 🔧 例 5：确认配置生效

```powershell
Get-Content $HOME\.claude\settings.json -Raw | Select-String 'BASE_URL|ANTHROPIC_MODEL'
claude -p "只回答你当前使用的模型名" --output-format json
```

**你应该看到**：第二条返回 JSON，`.result` 是模型名。若 `is_error: true`，多半是 Key 错了或不在办公网。

### 🔧 例 6：四种形态跑同一句话

```powershell
# ① 交互式
claude
#   输入：读 feature-descriptors-notes.md，列出所有二级标题

# ② 无头
claude -p "读 feature-descriptors-notes.md，列出所有二级标题"

# ③ 后台
claude --bg "读 feature-descriptors-notes.md，列出所有二级标题，写进 orb-headings.md"
claude agents --json          # 找 id
claude logs <id>              # 看进展
claude stop <id>              # 停掉（保留会话）
claude rm <id>                # 删除
```

④ VS Code 面板：在侧边栏输入同一句话即可。

---

## 5. 权限、工具与安全姿势

### 5.1 五种权限模式

`Shift+Tab` 循环切换，或启动时 `--permission-mode <模式>`。

| 模式 | 文件修改 | 命令执行 | 什么时候用 |
|---|---|---|---|
| `manual` | 问 | 问 | 陌生仓库，第一次 |
| `acceptEdits` | **自动** | 问 | **日常默认** |
| `plan` | 只读 | 只读 | 大改动前看方案 |
| `auto` | 分类器判断 | 分类器判断 | 熟练之后 |
| `bypassPermissions` | 全放 | 全放 | **只限离线沙箱** |
| `dontAsk` | 直接拒 | 直接拒 | CI 严格模式 |

### 5.2 工具就是权限边界

| 风险 | 工具 |
|---|---|
| 低（只读） | `Read` `Glob` `Grep` `LS` `TodoWrite` |
| 中（改文件/出网） | `Edit` `Write` `MultiEdit` `WebFetch` `WebSearch` `Task` |
| **高（任意命令）** | `Bash` `PowerShell` `REPL` |

```powershell
# 只读勘察
claude --tools "Read,Grep,Glob"
# 禁止 push 和联网
claude --disallowedTools "Bash(git push*)" WebFetch WebSearch
```

### 5.3 规则写在设置里

```jsonc
// .claude/settings.json （项目级，入库，团队共享）
{
  "permissions": {
    "allow": ["Bash(git status)", "Bash(git diff:*)", "Bash(python scripts/md_to_pdf.py:*)"],
    "deny":  ["Bash(git push --force:*)", "Read(./.env)", "Read(./secrets/**)"],
    "ask":   ["Bash(git push:*)"]
  }
}
```

写法 `工具名(参数模式)`，`:*` 是前缀匹配，`ask` 优先于 `allow`。**密钥放用户级，规则放项目级。**

### 5.4 三条安全底线

1. `bypassPermissions` + 联网 = 它能做任何事。
2. `--restricted` 是最实用的保底开关：剥离所有能执行代码的工具。
3. CI 用 `--permission-prompts none`：该问的一律拒绝，不会卡住。

### 🔧 例 7：先只读勘察，再放行修改

```powershell
claude -p "读 feature-descriptors-notes.md，建议 ORB 一节放在哪个标题后、包含哪些子标题" `
  --tools "Read,Grep,Glob" --output-format json

Get-Item feature-descriptors-notes.md | Select LastWriteTime   # 没变 → 它确实只读了

claude -p "按建议在 feature-descriptors-notes.md 中只写 ORB 小节的标题骨架"
```

第二个会话里观察它的工具调用：只有 `Read/Grep/Glob/Edit`，没有 `Bash`。

### 🔧 例 8：用 `plan` 模式试一次"想改但不改"

在 `claude` 里按 `Shift+Tab` 切到 `plan`，然后：

```
把 feature-descriptors-notes.md 里所有二级标题改成三级，先给计划。
```

**你应该看到**：它给计划、**不动文件**；即使你说"直接改"，plan 模式也不会写。切到 `acceptEdits` 后 `Edit` 不再逐个问，但 `Bash` 仍会问。

---

## 6. 上下文与记忆

### 6.1 上下文是唯一稀缺资源

模型读到的所有东西都算钱、都占窗口。三条铁律：

1. **能 `@` 就 `@`**，别让它猜要找哪个文件。
2. **结论留下，过程清掉**：大搜索用 `/subtask`，主对话只收结论。
3. **换话题 `/clear`**，同话题过长 `/compact`。

### 6.2 `CLAUDE.md`：每次对话自动加载的项目说明

| 位置 | 作用域 |
|---|---|
| `~/.claude/CLAUDE.md` | 所有项目（个人偏好） |
| `<repo>/CLAUDE.md` | 本项目（入库，团队共享） |
| `<repo>/<子目录>/CLAUDE.md` | 局部约定 |

`/init` 自动生成；`# 一句话` 会追加进去；支持 `@import` 引用其他文件（最多 5 层）。

### 6.3 记忆怎么用

- 记**反复用到的约定**（提交风格、编码注意事项）。
- 不要记一次性信息——它每次对话都要占 token。
- 查看/管理：VS Code 面板的 Memory 菜单；TUI 里直接看 `CLAUDE.md`。

### 🔧 例 9：把写作约定做成记忆

```
# 新增技术笔记小节时：先写公式，公式下方逐项解释符号，再跟一张 Mermaid，最后写适用场景与局限
```

开新会话验证：

```powershell
claude -p "简述新增技术笔记小节的写作步骤"
```

**你应该看到**：回答按"公式 → 符号 → Mermaid → 场景/局限"组织，而你没在提示词里说——说明记忆被自动加载了。

### 🔧 例 10：用 `/subtask` 不污染主上下文

```
/subtask 列出 scripts/ 下每个 .py 的职责、输入、输出，引用关键行号
```

**你应该看到**：主对话里只多出一张表；子代理中间的几十次 `Read` 都没进来。

---

## 7. 子代理、后台会话与云会话

### 7.1 四种"不占当前终端"的方式

| 方式 | 在哪里跑 | 上下文 | 适合 |
|---|---|---|---|
| `/subtask` | 本进程内，结果回主对话 | **不继承**，只拿你写的任务描述 | 搜索、总结：只要结论 |
| `/fork` | 本进程内后台 agent | **继承**完整对话 | 长任务，想继续聊别的 |
| `claude --bg` | 本机独立会话 | 新会话，默认在 worktree 里（不碰主工作区） | 关终端也要继续跑 |
| `claude --cloud` | 云端 | 新会话，claude.ai 可见 | 本机跑不动 / 出差 |
| `/btw` | 本进程 | 不继承，答案不进历史 | 问个不想留下痕迹的小问题 |

一句话：**`/subtask` 只要结论，`/fork` 延续上下文，`--bg` 在本机另起炉灶，`--cloud` 把活搬到云端。**

### 7.2 后台会话生命周期

```powershell
claude --bg "任务描述"     # 启动，打印短 id
claude agents              # 列出（--json 供脚本，--all 含已完成）
claude logs <id>           # 看输出，不接管
claude attach <id>         # 接管到当前终端
claude stop <id>           # 停止，保留会话
claude rm <id>             # 删除，连 worktree 一起
claude respawn --all       # 升级后全部用新版本重启
```

会话内按 `Ctrl+B` 也能把正在跑的任务转后台。

### 7.3 云会话

```powershell
claude --cloud "任务描述"       # 云端新建
claude --cloud <id或URL>        # 附着
claude --teleport [session]     # 恢复 teleport 会话
```

会话内 `/teleport` 是**双向**的：把本地会话推上云，或从 claude.ai 拉回本地。

### 7.4 什么时候不用子代理

- 任务需要**你正在看的上下文**：子代理看不到，你得重述一遍。
- 任务很小：派出去的开销大于自己干。

### 🔧 例 11：两路并行收集素材

```
/fork 读 feature-descriptors-notes.md 中 SIFT 那节，总结它的段落结构，5 条以内
/fork 在 cnn-transformer-notes.md 里找找有没有提到 BRIEF / ORB / FAST
/subtask 列出 scripts/ 下每个 .py 的职责，一句话一个
```

**你应该看到**：两个 `/fork` 不阻塞主对话，结果稍后回来；`/subtask` 结果立刻回。你的主上下文没有被两个大文件撑大。

### 🔧 例 12：把"检查所有笔记"放后台

```powershell
claude --bg "检查根目录所有 .md 的代码块是否闭合，把有问题的列成清单写到 check-report.md"
claude agents --json
claude logs <id>
```

**你应该看到**：`--bg` 立即返回 id；`agents --json` 能查到状态和名称；`logs` 输出它最近的步骤。

---

## 8. 技能、钩子、MCP、插件

四样都是"给 Claude 加能力"，区别在于**谁触发**：

| 机制 | 触发者 | 一句话 |
|---|---|---|
| **Skill** | 模型判断相关时**自动**加载 | 方法论包：怎么做某种事 |
| **斜杠命令** | 你手动 `/name` | 一条指令 |
| **Hook** | 工具事件**强制**执行 | 不依赖模型"记得"的硬约束 |
| **MCP** | 模型调用其工具 | 接入外部系统（GitHub、数据库……） |
| **Plugin** | 打包分发上述所有 | 一个插件 = commands + skills + agents + hooks + MCP |

### 8.1 Skill

```
~/.claude/skills/<name>/SKILL.md     # 或 <repo>/.claude/skills/
```

```markdown
---
name: new-note-section
description: 在本仓库笔记中新增技术小节。当用户要求"给某篇笔记加一节 XX"时使用。
---

# 步骤
1. 先读该文件末尾同级小节，提取写法
2. 只写骨架，用户确认后再填正文
3. 不生成 HTML/PDF，提醒用户运行 md_to_pdf.py
```

**`description` 写得好不好，决定它会不会被触发。** 管理：`/skills`、`/reload-skills`、`/skill-doctor`。

### 8.2 Hook

```jsonc
{
  "hooks": {
    "PostToolUse": [
      { "matcher": "Edit|Write",
        "hooks": [{ "type": "command", "command": "python .claude/hooks/check.py" }] }
    ]
  }
}
```

退出码：`0` 放行，`2` 阻断（stderr 会回给模型），其他报错不阻断。常用事件：`PreToolUse`（拦截）、`PostToolUse`（格式化/lint）、`SessionStart`、`Stop`、`UserPromptSubmit`。查看：`/hooks`。

### 8.3 MCP

```powershell
claude mcp add --transport http context7 https://mcp.context7.com/mcp
claude mcp list
claude mcp get context7
```

权限里写作 `mcp__<server>__<tool>`，可用 `mcp__context7__*` 通配放行。作用域：`local`（私有）/ `project`（`.mcp.json`，入库）/ `user`（所有项目）。

### 8.4 插件

```powershell
claude plugin marketplace add <仓库>
claude plugin details <name>     # 看它塞了多少命令/技能、占多少 token —— 装之前必看
claude plugin install <name>
```

装完 `/reload-plugins`。**推荐**：`superpowers`（系统化流程，慢但靠谱）、`pyright-lsp`（Python 符号导航）、`commit-commands`（`/commit`、`/commit-push-pr`）。

### 🔧 例 13：写一个 skill，看它自动触发

在学习分支上建 `.claude\skills\new-note-section\SKILL.md`（内容用上面 8.1 那段），然后：

```
/reload-skills
给 feature-descriptors-notes.md 加一节"ORB 描述子"
```

**你应该看到**：回复里会提到正在使用 `new-note-section`，并按"先骨架后正文"推进。把 `description` 改成无关文字再试，就不会自动触发了。

### 🔧 例 14：给命令加一道硬约束

新建 `.claude\hooks\check-math-escape.py`：

```python
import json, re, sys
data = json.load(sys.stdin)
path = data.get("tool_input", {}).get("file_path", "")
if not path.endswith(".md"):
    sys.exit(0)
text = open(path, encoding="utf-8").read()
bad = re.findall(r"\$\$?[^$]*?[^\\][<>&][^$]*?\$\$?", text)
if bad:
    print(f"公式里有未转义的 < > &（{len(bad)} 处），PDF 会渲染失败", file=sys.stderr)
    sys.exit(2)
sys.exit(0)
```

挂到 `.claude\settings.json` 的 `PostToolUse`（写法见 8.2），然后让它写一个含 `<` 的公式。

**你应该看到**：写入后 Claude 收到那条 stderr，会**自动修正**再写一次，而不是当作成功。

### 🔧 例 15：接 MCP 查资料

```powershell
claude mcp add --transport http context7 https://mcp.context7.com/mcp
claude mcp list
```

```
/mcp
用 MCP 查 ORB (Oriented FAST and Rotated BRIEF) 原始论文标题与年份
```

**你应该看到**：工具调用里出现 `mcp__context7__...`，而不是 `WebFetch`。该服务不可用时换任意只读 HTTP MCP，步骤一样。

---

## 9. Git、回退与会话管理

### 9.1 回退：`/rewind` 是纠错第一手段

可以回到历史任一节点，**并可选择同时撤销之后的所有文件改动**。比在错误分支上继续纠偏高效得多。

### 9.2 worktree：隔离改动

```powershell
claude -w "orb-section"     # 启动即建 worktree，会话在其中干活
```

后台会话（`--bg`）默认就在 worktree 里跑。手工管理用 `git worktree add/remove`。注意默认分叉点是 `origin/main`（**不含**你本地未推送的提交），要改：`"worktree": {"baseRef": "head"}`。

**进 worktree 后第一件事**：重装依赖、跑一遍基线（这里：随便生成一篇 PDF），确认环境没坏再动代码。

### 9.3 会话管理

| 我想 | 命令 |
|---|---|
| 续最近 | `claude -c` |
| 挑一个 | `claude -r`（`-r 关键词` 可搜） |
| 恢复后新建 ID | `claude -r <id> --fork-session` |
| 从 PR 恢复 | `claude --from-pr 123` |
| 命名 | `claude -n "修书签"` |
| 清理某项目 | `claude purge --dry-run <path>` |

### 🔧 例 16：一次完整提交

改完 ORB 小节后，在会话里：

```
先 git diff 自查：只改了 feature-descriptors-notes.md 吗？公式里的 < > & 转义了吗？
然后运行 python scripts/md_to_pdf.py feature-descriptors-notes.md 并确认成功。
成功后按本仓库风格（docs: 前缀、中文）写提交信息，只提交 .md / .html / .pdf 三个文件。
```

**你应该看到**：它先报告 diff 范围，再生成 PDF（退出码 0、写入若干书签），最后提交。PDF 在阅读器里打开着时会报占用——先关掉。

---

## 10. 无头模式与脚本化

### 10.1 基本用法

| 写法 | 用途 |
|---|---|
| `claude -p "问题"` | 一次性，纯文本输出 |
| `claude -p "..." --output-format json` | 一条 JSON：`.result` `.total_cost_usd` `.duration_ms` `.is_error` |
| `Get-Content x.log \| claude -p "..."` | stdin 当资料 |
| `claude -p "..." --json-schema '{...}'` | 强制 `.result` 的结构 |
| `claude -p "..." --max-budget-usd 1` | 花钱上限 |
| `claude -p "..." --output-format stream-json` | 逐事件一行 JSON |

`-p` 常用配套：`--permission-mode acceptEdits`、`--allowedTools`、`--permission-prompts none`、`--tools`。**判断成败看退出码，不要匹配输出文本。**

### 🔧 例 17：最简单的一次无头调用

```powershell
$r = claude -p "列出根目录所有笔记的标题" --output-format json | ConvertFrom-Json
$r.result
$r.total_cost_usd
```

### 🔧 例 18：批量检查所有笔记

```powershell
claude -p "检查根目录每个 .md：代码块是否闭合、公式中是否有未转义的 < > &、末尾是否有结论或速查表类二级标题。只输出问题，一行一条；全合格输出 OK。" `
  --output-format json --max-budget-usd 1
```

### 🔧 例 19：管道 + 结构化

```powershell
python scripts/check_diagram_coverage.py | claude -p "解释哪些论文缺 Mermaid 架构图，列出论文名"
```

### 🔧 例 20：CI 里安全地跑

```powershell
claude -p "运行 lint 并修复可自动修复的问题" `
  --permission-mode acceptEdits `
  --permission-prompts none `
  --max-budget-usd 0.5 `
  --output-format json
```

**你应该看到**：`.is_error` 为 false、`.result` 是总结；任何需要询问的操作会直接失败而不是等待。

---

## 11. 配置与排障

### 11.1 配置层级（优先级从高到低）

```
企业托管策略 → 命令行 --settings → .claude/settings.local.json → .claude/settings.json → ~/.claude/settings.json → 内置默认
```

`--setting-sources user,project,local` 可选加载哪几层。

### 11.2 常用环境变量

| 变量 | 作用 |
|---|---|
| `ANTHROPIC_AUTH_TOKEN` / `ANTHROPIC_BASE_URL` | 认证与网关 |
| `ANTHROPIC_MODEL` / `ANTHROPIC_DEFAULT_*_MODEL` | 模型与别名 |
| `CLAUDE_CODE_AUTO_COMPACT_WINDOW` / `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` | 自动压缩 |
| `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` | 内网必设 |
| `BASH_MAX_TIMEOUT_MS` | 命令超时 |
| `EDITOR` | `Ctrl+G` 用的编辑器 |

### 11.3 排障顺序

| 症状 | 先试 |
|---|---|
| 整体不对劲 | `/doctor` → `claude --safe-mode`（关掉所有自定义） |
| hook 不触发 | `/hooks` → `claude -d hooks` |
| API 报错 | `claude -d api` |
| MCP 不连 | `claude mcp list` |
| 插件没反应 | `/reload-plugins` |
| 上下文爆掉 | `/compact` → `/skill-doctor` → 卸插件 |
| 网关 403 | 不在办公网（`llm-api.fuxinsoft.cn` 仅内网可达） |
| 中文乱码 | `[Console]::OutputEncoding = [Text.Encoding]::UTF8` |
| 模型未识别 | 白名单只有 `glm-5.1` / `glm-5.x` / `glm-5.x-fx` |

### 🔧 例 21：故意制造故障再按层次排查

```powershell
Start-Process claude-code-usage-guide.pdf        # 占住 PDF
# 会话里运行：python scripts/md_to_pdf.py claude-code-usage-guide.md
```

**你应该看到**：脚本以非零退出码退出并提示文件被占用，先关阅读器再重试。这就是"先分层定位"：这是文件系统层，不是安装层。若是"找不到命令"→ `claude doctor`；认证错误 → `claude -d api` 看状态码。

---

## 12. 好用清单与 30 天路线

### 12.1 强烈推荐先用的 10 个功能

| 功能 | 为什么好用 | 怎么用 |
|---|---|---|
| `@` 引用 | 省 token、更准 | `@path 问题` |
| `!` 直接跑命令 | 不消耗模型 | `! git log -5` |
| `/subtask` | 大搜索不进主上下文 | 派活时写全上下文 |
| `Shift+Tab` → plan | 改动前先看方案 | 大改前 |
| `/rewind` | 一键撤销对话 + 文件 | 改错了 |
| `#` 记忆 | 约定只写一次 | `# 提交用中文` |
| `claude -p --output-format json` | 能嵌进任何脚本 | 第 10 章 |
| 后台会话 `--bg` | 关终端也继续跑 | 长任务 |
| VS Code 面板 diff 审批 | 逐条 Accept/Reject | 看清改了哪里 |
| Skill | 把重复流程固化 | 8.1 |

### 12.2 30 天路线

| 阶段 | 目标 | 具体做什么 |
|---|---|---|
| 第 1 天 | 肌肉记忆 | 只练三样：`claude`、`@`、`Shift+Tab`；完成例 1–3 |
| 第 1 周 | 控上下文 | `/init` 生成本仓库 `CLAUDE.md`；换话题 `/clear`；变慢 `/compact`；学会 `/rewind`；完成例 9–10 |
| 第 2 周 | 工具链 | 装 `pyright-lsp`；写第一个 skill（例 13）；做例 18 的批量检查；完成例 11–12 |
| 第 3 周 | 方法论 | 用 `superpowers` 的 `systematic-debugging` 修一个真实小 bug；用 `haca-workflow` 走一遍四步；二选一作为主流程 |
| 第 4 周 | 控风险 | 写 `.claude/settings.json` 的 deny 规则；加一个 `PostToolUse` hook（例 14）；用 `--restricted` 试一个陌生仓库 |

### 12.3 和 Copilot 怎么配合

- **Copilot** 管"手"：写单函数、补全、重命名、查 API。
- **Claude Code** 管"腿"：跨文件改动、跑测试验证、一次性脚本化、git 收尾。
- 同时用：在本仓库里开 VS Code 面板改完，直接看 diff 再提交。

---

## 13. 完整参考（进阶查阅）

以下内容适合**用到时再查**，不必通读。

### 13.1 启动参数速查

| 分组 | 参数 |
|---|---|
| 会话 | `-c/--continue` `-r/--resume [id]` `--fork-session` `--from-pr` `-n/--name` `--session-id` |
| 权限与工具 | `--permission-mode` `--permission-prompts` `--allowedTools` `--disallowedTools` `--tools` `--restricted` `--dangerously-skip-permissions` `--allow-dangerously-skip-permissions` |
| 模型 | `--model` `--fallback-model m1,m2` `--effort low\|medium\|high\|xhigh\|max` `--betas` `--advisor` |
| 上下文 | `--add-dir` `--append-system-prompt` `--system-prompt` `--autocompact auto\|tokens` |
| 输出与脚本 | `-p/--print` `--output-format text\|json\|stream-json` `--input-format` `--json-schema` `--max-budget-usd` `--include-partial-messages` `--include-hook-events` `--no-session-persistence` `--replay-user-messages` `--brief` `--prompt-suggestions` |
| 隔离与环境 | `-w/--worktree` `--tmux` `--bare` `--safe-mode` `--settings` `--setting-sources` `--mcp-config` `--strict-mcp-config` |
| 形态与集成 | `--ide` `--chrome/--no-chrome` `--desktop` `--cloud` `--environment` `--remote-control` `--bg` |
| 其他 | `--file` `--plugin-dir` `--plugin-url` `--agents` `--agent` `--verbose` `-d/--debug` `--debug-file` `--ax-screen-reader` `--help` `--version` |

以 `claude --help` 为准。

### 13.2 子命令

```
agents          管理后台代理          attach        接管后台会话
auth            管理认证              auto-mode     查看/重置 auto 分类器
doctor          健康检查              gateway       企业 auth/telemetry 网关
import          从其他代理导入配置     install       安装原生构建
logs            后台会话输出          mcp           管理 MCP
plugin(s)       管理插件              purge         删除项目状态
respawn         重启后台会话          rm            删除后台会话
setup-token     长期令牌              stop/kill     停止后台会话
ultrareview     云端多代理代码审查     update        更新
```

### 13.3 内置工具完整清单

| 工具 | 作用 | 风险 |
|---|---|---|
| `Read` | 读文件（含图片、PDF、notebook） | 低 |
| `Glob` / `Grep` / `LS` | 按名找 / 按内容找 / 列目录 | 低 |
| `Write` / `Edit` / `MultiEdit` | 写 / 精确替换 / 多处替换 | 中 |
| `NotebookRead` / `NotebookEdit` | Jupyter | 中 |
| `Bash` / `PowerShell` / `REPL` | 执行命令 | **高** |
| `Task` / `TaskOutput` | 派子代理 / 读其输出 | 中 / 低 |
| `BashOutput` / `KillShell` | 读后台 shell / 杀它 | 中 |
| `WebFetch` / `WebSearch` | 抓网页 / 联网搜索 | 中（出网） |
| `TodoWrite` / `ExitPlanMode` | 任务清单 / 退出 plan | 低 |
| `Skill` / `SlashCommand` | 调技能 / 斜杠命令 | 低 |
| `AskUserQuestion` / `SendUserMessage` | 反问你 / 主动发消息 | 低 |
| `EnterWorktree` / `ExitWorktree` | 进出隔离目录 | 低 |
| `ListMcpResources` / `ReadMcpResource` | 读 MCP 资源 | 低 |

### 13.4 Hook 事件与退出码

| 事件 | 时机 |
|---|---|
| `PreToolUse` | 工具执行前（拦截） |
| `PostToolUse` | 工具执行后（格式化/lint/测试） |
| `UserPromptSubmit` | 提交 prompt 时（注入上下文） |
| `Notification` | 需要人注意时 |
| `Stop` / `SubagentStop` | 模型 / 子代理停止 |
| `PreCompact` | 压缩前（备份） |
| `SessionStart` / `SessionEnd` | 会话起止 |

退出码：`0` 放行，`2` 阻断并把 stderr 回给模型，其他报错不阻断。

### 13.5 设置与路径

```
~/.claude/settings.json             # 用户级（密钥放这里）
<repo>/.claude/settings.json        # 项目级（规则，入库）
<repo>/.claude/settings.local.json  # 本地（gitignore）
~/.claude.json                      # 全局状态（hasCompletedOnboarding 等）
~/.claude/projects/<cwd>/           # 会话 transcript
~/.claude/keybindings.json          # 自定义键位
~/.claude/skills/<name>/SKILL.md    # 用户级技能
```

### 13.6 本机环境

| 项目 | 值 |
|---|---|
| 版本 | 2.1.296 |
| 配置目录 | `C:\Users\heju_tian\.claude\` |
| 网关 | `https://llm-api.fuxinsoft.cn`（仅办公网） |
| 默认模型 | `sonnet` → `glm-5.x`；`opus` → `glm-5.1`；`haiku` → `glm-5.x-fx` |
| Effort | `xhigh` |
| 自动压缩 | 窗口 500k，80% 触发 |
| 已装插件 | `superpowers` 6.4.1、`haca-workflow` 0.1.0 |
| 插件市场 | `claude-plugins-official`、`ai-coding-plugin-marketplace` |
| MCP | 无 |
| Node | v20.14.0（警告，不影响） |

### 13.7 本机已装插件详解

**`superpowers` v6.4.1**：把 Claude Code 从"聪明的实习生"变成"有流程的工程师"。常用 skills：`brainstorming`、`writing-plans`、`executing-plans`、`systematic-debugging`、`test-driven-development`、`using-git-worktrees`、`verification-before-completion`、`dispatching-parallel-agents`。代价是**明显变慢**。

**`haca-workflow` v0.1.0**：人在循环的四步协议（需求澄清 → 方案设计 → 任务分解 → 构建），每步有证据门。命令：`/haca-workflow:haca`、`/haca-workflow:haca-step1`…`-step4`、`/commit-message`。依赖 `superpowers`。

两者一起装：HACA 的 step 调用 superpowers 的 skill 落地。

### 13.8 可信度说明

| 内容 | 来源 |
|---|---|
| CLI 参数、子命令 | `claude --help` 实测 |
| 快捷键、斜杠命令、工具名 | `claude.exe` 内嵌表提取 |
| 插件清单与版本 | `claude plugin list` / `marketplace list` |
| 本机配置 | `~/.claude/settings.json` 实读（已脱敏） |
| 云会话细节 | 官方文档；本机无云凭据，**未实测** |

---

*基于 Claude Code v2.1.296，2026-11-20 整理。版本迭代较快，命令集以 `/help` 为准。*
