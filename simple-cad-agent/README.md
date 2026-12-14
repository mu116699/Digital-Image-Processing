# 示例 Agent：用六种机制驱动 AutoCAD（无头自动化）

> **来源**：本目录是 [《Agent 定制机制与 CAD Agent 实战》](../agent-customization-and-cad-agent.md) 第 3 章
> 「实战：做一个 CAD Agent」的**可运行实现与完整封装**。该章讲方法与原理，这里放代码、配置、现场手册
> 和本机实测踩出来的坑，可以整体拷走当模板。
>
> 它**不属于本仓库的图像处理主线**，也不影响 Markdown → PDF 的笔记流程：仓库根目录没有 `.claude/`、
> `.mcp.json`、`scripts/cad/`，agent 相关文件全部收在本目录内。
>
> 安装地址：`https://github.com/mu116699/Digital-Image-Processing`（一行装见第 2 章）。

## 0. 为什么单独封装成一个目录

Claude Code 只认**工作目录**下的 `.claude/`、`.mcp.json` 与 `CLAUDE.md`。把这套东西收进 `simple-cad-agent/` 后有两个好处：

- 在本仓库写笔记、编译 PDF 时，不会被 CAD 的 Hook（白名单拦截）、子代理与 MCP 服务器干扰；
- 想复用这份 agent，只需拷贝 `simple-cad-agent/` **一个目录**，把工作目录切过去即可，不牵连别的文件。

```powershell
cd G:\github\Digital-Image-Processing\simple-cad-agent
# 在此目录启动 Claude Code，或让编辑器把本目录作为工作区打开
```

## 1. 目录结构与六种机制

```text
simple-cad-agent/
├─ README.md                 本文：来源、结构、安装、用法、验收、坑
├─ CLAUDE.md                 记忆文件：唯一通路 / 白名单 / 判成功口径 / Hook 提醒
├─ cad-agent.cmd             双击入口：跑离线自检 + 端到端探测
├─ .mcp.json                 MCP 服务器注册（显式 "type": "stdio"）
├─ .claude-plugin/
│  └─ plugin.json            插件清单：告诉 Claude Code 这是个可安装的插件
├─ hooks/
│  └─ hooks.json             插件模式用的 Hook 配置（${CLAUDE_PLUGIN_ROOT}，可移植）
├─ .claude/                  工作目录模式用的项目级配置
│  ├─ settings.json          Hook：PreToolUse 护栏 + PostToolUse 审计
│  ├─ agents/cad.md          cad 子代理（铁律 + 流程 + 输出格式，只给 Bash/Read/Glob）
│  ├─ commands/cad-new.md    /cad-new
│  ├─ commands/cad-entities.md  /cad-entities
│  └─ skills/autocad-headless/
│     ├─ SKILL.md            现场手册：七个坑 / 判成功口径
│     └─ reference/entmake-cheatsheet.md  entmake 组码速查（L3）
├─ scripts/cad/
│  ├─ cad_tool.py            唯一通路（init/insert/move/delete/list/verify）
│  ├─ cad_make_scr.py        .scr 生成（强制 CRLF + 末行换行）
│  ├─ cad_parse.py           引擎输出解析
│  ├─ cad_verify.py          三层验证 + 几何断言
│  ├─ mcp_cad_server.py      MCP 包装
│  ├─ selfcheck.py           离线断言 + 端到端七项验收
│  └─ hooks/
│     ├─ cad_guard.py        路径白名单 / 删除前必须 list / 禁止直连引擎
│     └─ cad_audit.py        审计日志 → logs/cad-audit.jsonl
└─ logs/                     运行时产物（审计日志，已在 .gitignore）
```

| 机制 | 文件 | 作用 |
|---|---|---|
| 记忆文件 | `CLAUDE.md` | 每次请求都注入：唯一通路、白名单目录、判成功口径 |
| Command | `.claude/commands/cad-new.md`、`cad-entities.md` | 用户主动触发的固定套路（`/cad-new`、`/cad-entities`） |
| Skill | `.claude/skills/autocad-headless/SKILL.md`（+ `reference/entmake-cheatsheet.md`） | 现场手册：七个坑 / 判成功口径 / entmake 组码 |
| Agent | `.claude/agents/cad.md` | 子代理：铁律 + 流程 + 输出格式；只给 Bash/Read/Glob |
| Hook | `.claude/settings.json`（工作目录模式）/ `hooks/hooks.json`（插件模式）+ `scripts/cad/hooks/` | 强制防线：路径白名单 / 删除前必须 list / 禁止直连引擎；写审计日志 |
| MCP | `.mcp.json` + `scripts/cad/mcp_cad_server.py` | 把工具暴露成 MCP 工具，跨客户端复用 |

`.claude-plugin/plugin.json` 是**打包信息**而不是第七种机制：它把这五种组件（外加 MCP）声明成一个可安装的插件，
插件清单里的 `commands` / `agents` / `skills` / `hooks` / `mcpServers` 直接指向上表的文件，**不复制内容**，
所以两种安装方式共用同一份定义，不会漂移。

## 2. 安装（可以直接从 git 装）

安装地址：`https://github.com/mu116699/Digital-Image-Processing`

### 方式 A：作为 Claude Code 插件安装（推荐，一条命令）

Claude Code **2.1.275+** 支持一行装（会话里直接输入）：

```text
/plugin install simple-cad-agent --marketplace mu116699/Digital-Image-Processing
```

等价的 CLI 两步（老版本或脚本里用）：

```powershell
claude plugin marketplace add mu116699/Digital-Image-Processing
claude plugin install simple-cad-agent@digital-image-processing
```

装完执行 `/reload-plugins`（或重开会话）。核对：

```powershell
claude plugin list
claude plugin details simple-cad-agent    # 应看到 Skills 3 / Hooks 2 / MCP servers 1
```

插件里的组件都带命名空间前缀，子代理是 `simple-cad-agent:cad`，命令是 `/simple-cad-agent:cad-new`。

更新与卸载：

```powershell
claude plugin update simple-cad-agent
claude plugin uninstall simple-cad-agent
claude plugin marketplace remove digital-image-processing
```

> 仓库根的 `.claude-plugin/marketplace.json` 是市场清单，本目录的 `.claude-plugin/plugin.json` 是插件清单。
> 两处都能自检：`claude plugin validate .` 与 `claude plugin validate simple-cad-agent`。
>
> 装之前请确认这两个文件**已经推到 GitHub**（默认分支 `main`），否则 `marketplace add` 会报找不到清单。
> `marketplace add` 会把整个仓库浅克隆到 `~/.claude/plugins/marketplaces/`（含笔记 PDF，工作区约 20 MB）；
> 只想要 agent 代码就用方式 B 的稀疏检出。

### 方式 B：克隆后把本目录当工作目录（完整版，记忆文件也生效）

```powershell
git clone https://github.com/mu116699/Digital-Image-Processing.git
cd Digital-Image-Processing\simple-cad-agent
# 在此目录启动 Claude Code
```

只要这一个目录，也可以稀疏检出（不拉整个笔记仓库）：

```powershell
git clone --filter=blob:none --sparse https://github.com/mu116699/Digital-Image-Processing.git
cd Digital-Image-Processing
git sparse-checkout set simple-cad-agent
cd simple-cad-agent
```

### 两种方式的差别

| 项 | A 插件 | B 工作目录 |
|---|---|---|
| 安装 | 一条命令，`claude plugin update` 升级 | 一次 `git pull` |
| 生效范围 | 所有项目（user scope） | 只在该目录 |
| 记忆文件 `CLAUDE.md` | **不生效**：插件根目录的 CLAUDE.md 不作为项目上下文加载（`claude plugin validate` 会给出这条 warning），约束改由子代理与 Skill 携带 | 生效 |
| 子代理 | `simple-cad-agent:cad` | `cad` |
| Hook 路径 | `hooks/hooks.json` 里的 `${CLAUDE_PLUGIN_ROOT}`，**换机器不用改** | `.claude/settings.json` 里的绝对路径 |
| MCP | 可选，需 `pip install mcp` | 同左 |
| 同时启用 | **不要**：Hook 会跑两遍、MCP 会连两份 | 同左 |

## 3. 它能做什么

| 命令 | 作用 | 例子 |
|---|---|---|
| `init` | 从 `acad.dwt` 复制一张空白图纸（31540 字节） | `init --dwg D:/cad-work/plan.dwg` |
| `insert` | 画矩形 / 圆（entmake，不走命令行交互） | `insert --dwg ... --shape rect --x 0 --y 0 --w 300 --h 200` |
| `move` | 按句柄移动（改组码 10） | `move --dwg ... --handle 1A3 --x 150 --y 100` |
| `delete` | 按句柄删除 | `delete --dwg ... --handle 1A3` |
| `list` | 读回全部实体（句柄/类型/几何） | `list --dwg D:/cad-work/plan.dwg` |
| `verify` | 三层验证 + 几何断言 | `verify --dwg ... --expect "circle:100,100,100"` |

所有命令都输出 JSON，成功判据是**产物**（dwg 字节数变化 + 读回核对），不是退出码。

## 4. 怎么用

### 方式 A：双击入口（推荐给日常画图）

1. 双击本目录下的 **`cad-agent.cmd`** —— 先跑一遍自检（不需要 AutoCAD 的部分），再做一次临时建图 → 画矩形 → 读回的端到端探测。
2. 在本目录启动 Claude Code，直接说：
   > 在 D:/cad-work/plan.dwg 里画一个 300×200 的矩形，再放一个半径 100 的圆，
   > 要求圆与左边竖线和上下两条水平线都相切。改完把实体清单和相切判定发给我。

   主模型会把任务委派给 `cad` 子代理，子代理自己 `list` → `insert` → 再 `list` 核对。

### 方式 B：手动敲命令

```powershell
cd G:\github\Digital-Image-Processing\simple-cad-agent
python scripts/cad/cad_tool.py init   --dwg D:/cad-work/plan.dwg
python scripts/cad/cad_tool.py insert --dwg D:/cad-work/plan.dwg --shape rect --x 0 --y 0 --w 300 --h 200
python scripts/cad/cad_tool.py insert --dwg D:/cad-work/plan.dwg --shape circle --cx 100 --cy 100 --r 100
python scripts/cad/cad_tool.py list   --dwg D:/cad-work/plan.dwg
```

完成后用 AutoCAD 打开 `D:\cad-work\plan.dwg` 就能看到图形（保存为 AutoCAD 2018 格式）。

### 方式 C：MCP（给别的客户端用，比如 Claude Desktop）

本目录已有 `.mcp.json`（显式写了 `"type": "stdio"`）。需要先装依赖：

```powershell
pip install mcp
```

## 5. 怎么验证（已在本机跑通）

```powershell
cd G:\github\Digital-Image-Processing\simple-cad-agent
python scripts/cad/selfcheck.py            # 37 项，含 3.8 的七项验收
python scripts/cad/selfcheck.py --offline  # 不需要 AutoCAD 的 25 项
```

七项验收与实测结果：

| # | 检查项 | 结果 |
|---|---|---|
| 1 | 引擎路径（`init` 返回 ok，31540 字节） | 通过 |
| 2 | CRLF（`list` 有结构化输出） | 通过 |
| 3 | 几何正确（`P10=100.0000,100.0000 R=100.0000`，且与左/下/上三边相切） | 通过 |
| 4 | 编辑生效（`move` 后同句柄 X 由 100 变 150） | 通过 |
| 5 | 删除生效（count 2→1，无 `SAVED.dwg`） | 通过 |
| 6 | Hook 拦截（白名单外路径被 exit 2 拒绝并给理由） | 通过 |
| 7 | 审计（`logs/cad-audit.jsonl` 每次多一行） | 通过 |

## 6. 环境与坑（实测记录）

| 项 | 值 |
|---|---|
| 引擎 | `D:\Program Files\Autodesk\AutoCAD 2022\accoreconsole.exe`（**D 盘**，`S.51.0.0`） |
| 模板 | `%LOCALAPPDATA%\Autodesk\AutoCAD 2022\R24.1\chs\Template\acad.dwt`（31540 字节，**不在安装目录**） |
| 图纸白名单 | `D:\cad-work`（可用环境变量 `CAD_WORKDIR` 改） |

比 PDF 里多踩出来的三个坑（已写进工具和 `SKILL.md`）：

1. **`.scr` 末行必须有换行**：单行 entmake 缺结尾换行会被整段忽略——"执行成功但没效果"。
2. **必须显式 `(command "_.QSAVE")`**：accoreconsole 退出不自动存盘，不 QSAVE 的修改只活在内存里。
3. **AutoLISP 局部变量会互相遮蔽**：两个 `defun` 都用 `i` 做循环变量时，内层会把外层改掉，表现为"只读回第一个实体"。

另外 `(ssget "_X" '((410 . "Model")))` 在本机返回 nil，已改成按实体类型过滤。

## 7. 拷贝到别处要注意

1. **整个目录一起拷**：`.claude/` 与 `scripts/cad/` 必须同时存在。只拷 `.claude/` 会让 Hook 指向不存在的文件，
   Hook 非零退出后客户端会拒掉**所有**命令（连 `Get-ChildItem` 都跑不了）。
2. **Hook 路径二选一**：
   - 当工作目录用 → `.claude/settings.json`，把两条 command 改成新位置的绝对路径；
   - 当插件用 → `hooks/hooks.json` 里的 `${CLAUDE_PLUGIN_ROOT}` 会自动解析到插件根，**不用改**。
3. **新目录即新工作目录**：`.mcp.json` 的 `args` 与 `CLAUDE.md` 里的相对路径都以该目录为基准。
4. **引擎路径可能不同**：`cad_tool.py` 自动探测 `accoreconsole.exe`，探不到时用 `CAD_ENGINE` / `CAD_TEMPLATE` 覆盖。
5. **改完清单要自检**：`claude plugin validate .`（在仓库根）与 `claude plugin validate simple-cad-agent`。

```powershell
# 例：拷到 D:\my-agent
Copy-Item -Recurse G:\github\Digital-Image-Processing\simple-cad-agent D:\my-agent
# 然后把 D:\my-agent\.claude\settings.json 里的两条 Hook 改成 D:/my-agent/scripts/cad/hooks/...
```

## 8. 限制（教学实现，不是生产插件）

- 只支持矩形、圆两种实体；`move` 只改组码 10（多段线只动首顶点，不是整体平移）。
- 没有并发保护：同一个 dwg 不要同时跑两个命令。
- 句柄校验、中文版命令行选项适配、跨平台支持都没做。
