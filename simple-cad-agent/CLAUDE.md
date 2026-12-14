# CAD Agent（AutoCAD 无头自动化）

> 本目录是示例 Agent 的**完整封装**：用 `agent-customization-and-cad-agent.md` 第 3 章的六种机制
> （记忆文件 / Command / Skill / Agent / Hook / MCP）把「用 Agent 驱动 AutoCAD 画图」做成可运行实例。
> 它**不属于图像处理主线**，是把该章方法落地的样板，便于整体拷贝到新项目。

## 使用前提

- 用编辑器把**本目录**（`simple-cad-agent/`）作为工作目录打开，Claude Code 才会读到这里的
  `.claude/`、`.mcp.json` 与本文。
- 下文的 `scripts/cad/...` 都是相对**本目录**的路径。

## 唯一通路

**改 dwg 只能通过唯一通路**，不要手写 `.scr`、不要直连 `accoreconsole`：

```bash
python scripts/cad/cad_tool.py init   --dwg D:/cad-work/plan.dwg [--force]
python scripts/cad/cad_tool.py insert --dwg D:/cad-work/plan.dwg --shape rect|circle ...
python scripts/cad/cad_tool.py move   --dwg D:/cad-work/plan.dwg --handle <句柄> --x .. --y ..
python scripts/cad/cad_tool.py delete --dwg D:/cad-work/plan.dwg --handle <句柄>
python scripts/cad/cad_tool.py list   --dwg D:/cad-work/plan.dwg
python scripts/cad/cad_tool.py verify --dwg D:/cad-work/plan.dwg --expect "circle:100,100,100"
```

## 关键约定

- 引擎：`D:\Program Files\Autodesk\AutoCAD 2022\accoreconsole.exe`（在 **D 盘**）；模板 `acad.dwt` 在 `%LOCALAPPDATA%\Autodesk\AutoCAD 2022\R24.1\chs\Template\`（31540 字节）。路径都自动探测，可用 `CAD_ENGINE` / `CAD_TEMPLATE` / `CAD_WORKDIR` 覆盖。
- 图纸白名单目录：`D:/cad-work`（`cad_guard.py` 会拒绝越界路径）。
- 输出一律 JSON，错误码大写：`DWG_NOT_FOUND` / `HANDLE_NOT_FOUND` / `NO_SIZE_CHANGE` / `ASSERT_FAILED: ...`。
- 判成功看产物和读回结果，**不看 returncode**（`/i` 指向不存在的 dwg 也返回 0）。`move`/`delete` 可能不改变 dwg 字节数，改由 L3 语义断言判定。
- 机制文件：`.claude/agents/cad.md`（子代理）、`.claude/skills/autocad-headless/`（现场手册 + entmake 速查）、`.claude/commands/cad-*.md`、`.claude/settings.json`（Hook）、`.mcp.json` + `scripts/cad/mcp_cad_server.py`（MCP 包装，需 `pip install mcp`）。
- 审计日志：`simple-cad-agent/logs/cad-audit.jsonl`；临时 `.scr` 在 `%TEMP%\cad-agent-scr\`。
- 改工具后跑一遍自检：`python scripts/cad/selfcheck.py`（离线断言 + 端到端七项验收）。

## Hook 路径

`.claude/settings.json` 里的 Hook 命令写的是**绝对路径**，指向本目录下的
`scripts/cad/hooks/`。把这份 agent 拷到别处时，必须同步改那里的绝对路径，
否则 Hook 找不到文件会非零退出，导致客户端拒掉所有命令。
