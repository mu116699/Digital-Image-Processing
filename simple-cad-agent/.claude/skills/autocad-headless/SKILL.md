---
name: autocad-headless
description: 用 accoreconsole.exe 无头驱动 AutoCAD（2022 中文版实测）。当需要绘制、编辑、删除 dwg 实体，或排查"脚本不执行 / 未知命令 / 退出码 0 但没效果"时使用。
---

# AutoCAD 无头自动化现场手册

## 环境事实（本机实测）

| 项目 | 值 |
|---|---|
| 引擎 | `D:\Program Files\Autodesk\AutoCAD 2022\accoreconsole.exe`（`S.51.0.0`，**在 D 盘**） |
| 图纸版本 | `ACADVER = 24.1`（保存后为 AutoCAD 2018 格式） |
| 界面语言 | 中文（zh-CN）——**多数失败根源** |
| `acad.dwt` | `%LOCALAPPDATA%\Autodesk\AutoCAD 2022\R24.1\chs\Template\acad.dwt`（31540 字节），**不在安装目录** |
| 脚本目录 | `%TEMP%\cad-agent-scr\<图纸名>\`（可用 `CAD_SCR_DIR` 覆盖） |

全部路径都由 `cad_tool.py` 自动探测，也可用环境变量 `CAD_ENGINE` / `CAD_TEMPLATE` 覆盖。

## 六个必踩的坑

### 坑 1：`exit code 0` 不等于成功

`/i` 指向不存在的 dwg 时，程序照样返回 0。
**判据必须换成**：产物存在 + 大小变化 + 能读回。

### 坑 2：`.scr` 必须 CRLF，而且末行必须有换行

LF 换行会被**整段沉默忽略**；单行 entmake 若没有结尾换行，同样被忽略（"执行成功但没效果"）。
→ `cad_make_scr.write_scr()` 已强制 CRLF 并补末行换行，别绕过它手写 `.scr`。

### 坑 3：改完必须显式 `(command "_.QSAVE")`

accoreconsole 退出**不自动存盘**。不 QSAVE，`entmake` / `entdel` 只活在内存里，dwg 字节数不变。
→ 所有修改类脚本都以 `QSAVE` 收尾（`ms.QSAVE`）。

### 坑 4：中文版选项字母不可靠

`_-LAYER` 的 `生成(M)` / `设置(S)` 在**单独一行输入**时会被当作未知命令。
→ **不要走命令行交互，直接 `entmake` 写数据。**

### 坑 5：`(princ "文字")` 会污染命令流

裸 `princ` 输出到 stdout，会被随后的 `_.QSAVE` 当成文件名，凭空生成 `SAVED.dwg`。
→ **所有调试输出写文件句柄**，结尾只 `(princ)`；`cad_verify` 会检查 `SAVED.dwg` 是否凭空出现。

### 坑 6：AutoLISP 的局部变量会互相遮蔽

`cad-pt` 和 `cad-line` 都用 `i` 当循环变量时，内层 `setq i` 会把外层的 `i` 改掉，循环提前结束（表现为"只读回了第一个实体"）。
→ 每个 `defun` 的局部变量表要**互不重名**；能内联就别拆函数。

### 坑 7：Hook 用相对路径会把整个 shell 堵死

`.claude/settings.json` 里写 `python scripts/cad/hooks/cad_guard.py`，
一旦在**没有 `scripts/` 目录**的地方开 Claude Code 会话（例如只拷了 `.claude/` 的项目），
Hook 找不到文件 → 非零码退出 → 客户端判定"Hook 出错" → **所有 Bash/PowerShell 命令被拒**，
连 `Get-ChildItem`、`Find files` 都跑不了，现象是"工具全挂、连 Python 都执行不了"。

→ Hook 的 command 一律写**绝对路径**，且每份副本只指向自己：

| 副本 | Hook 路径 |
|---|---|
| 本示例 agent（本仓库内） | `G:/github/Digital-Image-Processing/simple-cad-agent/scripts/cad/hooks/` |
| 拷到别处 | 该目录下的 `scripts/cad/hooks/`（绝对路径重写） |

→ `cad_guard.py` / `cad_audit.py` 自身必须容忍**空 stdin**（有些调用不传 payload，`json.load(sys.stdin)` 会抛异常）。
→ 装到一个新目录时，`.claude/` 和 `scripts/cad/` 必须**一起**安装，只拷 `.claude/` 会踩这个坑。

### 附加：`(ssget "_X" '((410 . "Model")))` 会返回 nil

本机模型空间标识是 `"Model"`（`S=ACAD_MODEL`）。按类型过滤最稳：
`(ssget "_X" '((0 . "CIRCLE,LWPOLYLINE,LINE,ARC,POINT,TEXT,MTEXT")))`。

## 成功判据怎么定（按命令区分）

| 命令 | L2 产物层 | L3 语义层 |
|---|---|---|
| `init` | 文件存在且字节数 == 模板 | 模板自带实体已清空（`cleared` / `remaining`） |
| `insert` | `size_after != size_before` | 新句柄出现在 `list` 中，且几何等于入参 |
| `move` | 字节数**可能不变**（只改组码 10） | 同句柄的 P10 变了且等于目标坐标 |
| `delete` | 字节数**可能不变** | 句柄消失、`count` 减 1 |
| `list` | `entities.txt` 存在且有行 | `COUNT=` 与逐行记录一致 |

## entmake 速查

需要具体组码时读 `reference/entmake-cheatsheet.md`（不要凭记忆写组码）。
