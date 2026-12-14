# -*- coding: utf-8 -*-
"""mcp_cad_server.py —— 把 cad_tool.py 包成 MCP 工具（跨客户端复用）

需要：pip install mcp
注册：本目录的 .mcp.json（type 必须显式写 "stdio"，缺 type 会被当成 stdio，url 写法则静默失效）

设计上与 Agent 版保持一致：所有工具都只是对 cad_tool.py 的薄包装，
不在这里拼 LISP —— 唯一通路原则。
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / "scripts" / "cad" / "cad_tool.py"
PY = os.environ.get("CAD_PYTHON", sys.executable)

try:
    from mcp.server.fastmcp import FastMCP
except ImportError:  # 没装 mcp 时给出清晰提示，而不是一屏 traceback
    sys.stderr.write("mcp 未安装：pip install mcp\n")
    raise SystemExit(1)

mcp = FastMCP("cad")


def _run(*args: str) -> str:
    """调用 cad_tool.py 并原样返回它的 JSON（模型能直接读到 ok / problems）。"""
    proc = subprocess.run([PY, str(TOOL), *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace", cwd=str(ROOT))
    out = (proc.stdout or "").strip()
    if not out:
        return json.dumps({"ok": False, "error": "NO_OUTPUT",
                           "stderr": (proc.stderr or "")[-800:]}, ensure_ascii=False)
    return out


@mcp.tool()
def cad_list(dwg: str) -> str:
    """列出图纸里的全部实体（句柄/类型/几何参数）。"""
    return _run("list", "--dwg", dwg)


@mcp.tool()
def cad_init(dwg: str, force: bool = False) -> str:
    """从 acad.dwt 模板新建一张空白图纸。"""
    return _run("init", "--dwg", dwg, *(["--force"] if force else []))


@mcp.tool()
def cad_insert_rect(dwg: str, x: float, y: float, w: float, h: float) -> str:
    """在图纸里画一个矩形（左下角 x,y，宽 w，高 h）。"""
    return _run("insert", "--dwg", dwg, "--shape", "rect",
                "--x", str(x), "--y", str(y), "--w", str(w), "--h", str(h))


@mcp.tool()
def cad_insert_circle(dwg: str, cx: float, cy: float, r: float) -> str:
    """在图纸指定位置画一个圆。"""
    return _run("insert", "--dwg", dwg, "--shape", "circle",
                "--cx", str(cx), "--cy", str(cy), "--r", str(r))


@mcp.tool()
def cad_move(dwg: str, handle: str, x: float, y: float) -> str:
    """按句柄移动实体（圆移动圆心，多段线移动首顶点）。"""
    return _run("move", "--dwg", dwg, "--handle", handle, "--x", str(x), "--y", str(y))


@mcp.tool()
def cad_delete(dwg: str, handle: str) -> str:
    """按句柄删除实体（危险：调用前请先 cad_list 确认）。"""
    return _run("delete", "--dwg", dwg, "--handle", handle)


@mcp.tool()
def cad_verify(dwg: str, expect: str = "") -> str:
    """三层验证（进程 / 产物 / 语义）。expect 用分号分隔多条断言，
    例如 "count=2;circle:100,100,100;tangent:left,bottom,top"。
    注意分隔符是分号：断言内部（坐标、相切边）本身就用逗号。"""
    args = ["verify", "--dwg", dwg]
    for expr in [e.strip() for e in expect.split(";") if e.strip()]:
        args += ["--expect", expr]
    return _run(*args)


if __name__ == "__main__":
    mcp.run()
