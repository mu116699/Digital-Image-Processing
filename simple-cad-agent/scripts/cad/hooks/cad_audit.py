# -*- coding: utf-8 -*-
"""cad_audit.py —— PostToolUse Hook：把每次 CAD 调用写进审计日志

只记账，不改行为。日志落在本目录的 logs/cad-audit.jsonl。
"""
import datetime
import json
import sys
from pathlib import Path

LOG = Path(__file__).resolve().parents[3] / "logs" / "cad-audit.jsonl"


def main() -> None:
    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
    except Exception:
        sys.exit(0)
    cmd = str((payload.get("tool_input") or {}).get("command", ""))
    if "cad_tool.py" not in cmd:
        sys.exit(0)
    resp = payload.get("tool_response")
    text = json.dumps(resp, ensure_ascii=False) if not isinstance(resp, str) else resp
    ok = None
    try:
        # cad_tool.py 的 stdout 是 JSON，里面的 "ok" 字段就是这次调用的结论
        start = text.find("{")
        if start >= 0:
            ok = json.loads(text[start:text.rfind("}") + 1]).get("ok")
    except Exception:
        ok = None
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps({
            "ts": datetime.datetime.now().isoformat(timespec="seconds"),
            "cmd": cmd,
            "ok": ok,
        }, ensure_ascii=False) + "\n")
    sys.exit(0)


if __name__ == "__main__":
    main()
