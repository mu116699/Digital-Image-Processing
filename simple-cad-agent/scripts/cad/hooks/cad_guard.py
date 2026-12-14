# -*- coding: utf-8 -*-
"""cad_guard.py —— PreToolUse Hook：拦下危险或违规的 CAD 调用

约定：退出码 0 放行，2 阻断（stderr 会回灌给模型）。
只关心含 cad_tool.py 的命令，其余一律放行。
Hook 自身出错（读不了 stdin、JSON 坏）时必须 exit 0，避免误伤别的工具。
"""
import json
import os
import re
import sys
from pathlib import Path

TOOL = "cad_tool.py"
ALLOWED_DWG_ROOT = Path(os.environ.get("CAD_WORKDIR") or "D:/cad-work").resolve()


def block(reason: str) -> None:
    print(reason, file=sys.stderr)
    sys.exit(2)


def main() -> None:
    # 兜底：stdin 读不到内容（某些客户端没有传 payload）时也要能解析
    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
    except Exception:
        sys.exit(0)          # Hook 自身出错时不阻断，避免误伤

    cmd = str((payload.get("tool_input") or {}).get("command", ""))
    if TOOL not in cmd:
        # 规则 3 放在前面：想直连引擎的命令里通常也没有 cad_tool.py
        if "accoreconsole" in cmd:
            block("[cad_guard] 拒绝：请通过 cad_tool.py 调用，不要直连 accoreconsole")
        sys.exit(0)          # 与 CAD 无关

    tokens = cmd.split()

    # 规则 1：图纸路径必须在白名单目录内
    for m in re.finditer(r"--dwg\s+\"?([^\"\s]+)", cmd):
        raw = m.group(1)
        p = Path(raw).resolve()
        if ALLOWED_DWG_ROOT not in p.parents and p != ALLOWED_DWG_ROOT:
            block(f"[cad_guard] 拒绝：图纸必须位于 {ALLOWED_DWG_ROOT}，收到 {p}")

    # 规则 2：删除前必须已经查过实体
    # 注意不能用 " delete " in cmd：命令常写成 "cad_tool.py delete --dwg ..."，
    # 子命令前面是空格但不是两个；用 token 判断才可靠。
    if "delete" in tokens and "list" not in tokens:
        block("[cad_guard] 拒绝：删除前必须先执行 list 获取句柄"
              "（先把 cad_tool.py list 跑一遍确认句柄，再单独发 delete）")

    sys.exit(0)


if __name__ == "__main__":
    main()
