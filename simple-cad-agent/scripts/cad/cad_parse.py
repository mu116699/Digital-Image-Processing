# -*- coding: utf-8 -*-
"""cad_parse.py —— 把 LISP 写出的纯文本读回成结构化数据。"""

from __future__ import annotations

from pathlib import Path


def _floats(text: str) -> list[float]:
    """PTS 的值形如 "0.0000,0.0000;300.0000,0.0000;..."：外层用 ; 分点，内层用 , 分 xy。"""
    out = []
    for part in text.replace(";", ",").split(","):
        part = part.strip()
        if not part:
            continue
        try:
            out.append(float(part))
        except ValueError:
            pass
    return out


def parse_entities(path: Path) -> list[dict]:
    """解析 entities.txt。

    格式（与文档一致）：
        COUNT=2
        HANDLE=1A3 TYPE=CIRCLE LAYER=0 CX=100.0000 CY=100.0000 R=100.0000
        HANDLE=1A4 TYPE=LWPOLYLINE LAYER=0 N=4 CLOSED=1 PTS=0,0;300,0;300,200;0,200
        END COUNT=2
    """
    if not path.exists():
        return []
    entities: list[dict] = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line.startswith("HANDLE="):
            continue
        rec: dict = {}
        # PTS 的值内部含逗号与分号，单独取出后其余按 "KEY=VALUE" 拆
        core, _, pts = line.partition("PTS=")
        for token in core.split():
            if "=" in token:
                k, v = token.split("=", 1)
                rec[k] = v
        etype = rec.get("TYPE", "")
        try:
            if etype == "CIRCLE":
                rec.update(cx=float(rec["CX"]), cy=float(rec["CY"]), r=float(rec["R"]))
            elif etype in ("LWPOLYLINE", "LINE"):
                if pts:
                    pts = pts.split("PTS=")[-1]
                    flat = _floats(pts.strip())
                    rec["pts"] = [(flat[i], flat[i + 1]) for i in range(0, len(flat) - 1, 2)]
                if etype == "LWPOLYLINE":
                    rec["n"] = int(rec.get("N", "0") or 0)
                    rec["closed"] = rec.get("CLOSED", "0") == "1"
                if rec["pts"]:
                    xs = [p[0] for p in rec["pts"]]
                    ys = [p[1] for p in rec["pts"]]
                    rec["bbox"] = [min(xs), min(ys), max(xs), max(ys)]
        except (KeyError, ValueError):
            # 解析不了就保留原始字段，交给 verify 报 P10_PARSE 之类的问题
            rec.setdefault("parse_error", True)
        entities.append(rec)
    return entities


def parse_status(path: Path) -> dict:
    """解析 move / delete 的状态文件：MOVED / DELETED / NOTFOUND / NOGTYPE。"""
    if not path.exists():
        return {}
    text = path.read_text(encoding="utf-8", errors="replace").strip()
    first = text.splitlines()[0] if text else ""
    words = first.split()
    return {"status": words[0] if words else "", "raw": text, "tokens": words}


def parse_count(path: Path) -> int | None:
    """从 entities.txt 的 END 行读实体数。"""
    if not path.exists():
        return None
    for line in reversed(path.read_text(encoding="utf-8", errors="replace").splitlines()):
        if line.startswith("END COUNT="):
            try:
                return int(line.split("=", 1)[1])
            except ValueError:
                return None
    return None
