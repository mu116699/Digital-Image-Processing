---
description: 列出图纸里的全部实体
allowed-tools: Bash
argument-hint: <图纸路径>
---

读取 `$ARGUMENTS` 的实体清单：

1. 运行 `python scripts/cad/cad_tool.py list --dwg "$ARGUMENTS"`。
2. 把结果整理成表格：句柄 / 类型 / 关键几何参数。
3. 若 `count` 为 0，明确说明"图纸为空"，不要编造实体。
