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
