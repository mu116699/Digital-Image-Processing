# -*- coding: utf-8 -*-
"""cad_verify.py —— 三层验证。

accoreconsole 的退出码不可信（/i 指向不存在的 dwg 时也返回 0）；
所以每次调用都按三层判成功：

  L1 进程层：进程跑完、有输出（只作参考，绝不单独作为判据）
  L2 产物层：dwg 存在、字节数变化、没有凭空冒出 SAVED.dwg / entities.txt.missing
  L3 语义层：再跑一次 list，按几何断言核对（数量、类型、坐标、相切……）

本模块同时是命令行工具：
    python scripts/cad/cad_verify.py --dwg D:/cad-work/plan.dwg --expect-count 2
    python scripts/cad/cad_verify.py --dwg D:/cad-work/plan.dwg --expect "count=2" \
        --expect "type:CIRCLE=1" --expect "circle:100,100,100"
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from cad_parse import parse_entities


# ---------------------------------------------------------------- 几何断言

def tangent_to_rect(circle: dict, rect: list[float], eps: float = 0.01) -> list[str]:
    """圆与矩形（轴对齐 bbox）的四个边界逐个判相切，返回相切的边标签。"""
    cx, cy, r = circle["cx"], circle["cy"], circle["r"]
    x0, y0, x1, y1 = rect
    hits = []
    if abs((cx - r) - x0) <= eps:
        hits.append("left")
    if abs((cx + r) - x1) <= eps:
        hits.append("right")
    if abs((cy - r) - y0) <= eps:
        hits.append("bottom")
    if abs((cy + r) - y1) <= eps:
        hits.append("top")
    return hits


def _check_one(expr: str, entities: list[dict]) -> tuple[bool, str]:
    """断言表达式：
    count=N                     实体总数（也接受 count:N）
    type:CIRCLE=N               某类型数量
    circle:cx,cy,r              存在圆心/半径匹配的圆
    rect:x0,y0,x1,y1            存在 bbox 匹配的闭合多段线
    tangent:left,right,top      某个圆同时与这些边相切（配合 rect 使用）
    handle:H1,H2                句柄必须存在
    absent:H1                   句柄必须不存在
    """
    if "=" in expr and ":" not in expr.split("=", 1)[0]:
        kind, _, val = expr.partition("=")          # 兼容 count=2 这种写法
    else:
        kind, _, val = expr.partition(":")
    kind = kind.strip().lower()
    val = val.strip()

    if kind == "count":
        return len(entities) == int(val), f"count {len(entities)} == {val}"
    if kind == "type":
        etype, _, want = val.partition("=")
        n = sum(1 for e in entities if e.get("TYPE", "").upper() == etype.upper())
        return n == int(want or 0), f"TYPE={etype.upper()} 数量 {n} == {want}"
    if kind == "circle":
        cx, cy, r = (float(v) for v in val.split(","))
        for e in entities:
            if e.get("TYPE") == "CIRCLE" and abs(e["cx"] - cx) < 1e-3 \
                    and abs(e["cy"] - cy) < 1e-3 and abs(e["r"] - r) < 1e-3:
                return True, f"CIRCLE({cx},{cy},R={r}) 存在 [handle={e['HANDLE']}]"
        return False, f"CIRCLE({cx},{cy},R={r}) 未找到"
    if kind == "rect":
        x0, y0, x1, y1 = (float(v) for v in val.split(","))
        for e in entities:
            bb = e.get("bbox")
            if bb and max(abs(a - b) for a, b in zip(bb, (x0, y0, x1, y1))) < 1e-3:
                return True, f"矩形 bbox({x0},{y0})-({x1},{y1}) 存在 [handle={e['HANDLE']}]"
        return False, f"矩形 bbox({x0},{y0})-({x1},{y1}) 未找到"
    if kind == "tangent":
        want = [s.strip().lower() for s in val.split(",") if s.strip()]
        rects = [e for e in entities if e.get("TYPE") == "LWPOLYLINE" and e.get("bbox")]
        if not rects:
            return False, "图纸里没有可作为参照的矩形"
        rect = rects[0]["bbox"]
        circles = [e for e in entities if e.get("TYPE") == "CIRCLE"]
        if not circles:
            return False, "图纸里没有圆"
        best = max((tangent_to_rect(c, rect) for c in circles), key=len, default=[])
        return sorted(best) == sorted(want), f"相切边 {sorted(best)} vs 期望 {sorted(want)}"
    if kind == "handle":
        have = {e["HANDLE"] for e in entities}
        want = [s.strip().upper() for s in val.split(",") if s.strip()]
        missing = [h for h in want if h not in have]
        return not missing, f"句柄 {want} 全部存在" if not missing else f"缺少句柄 {missing}"
    if kind == "absent":
        have = {e["HANDLE"] for e in entities}
        want = [s.strip().upper() for s in val.split(",") if s.strip()]
        gone = [h for h in want if h not in have]
        return len(gone) == len(want), f"句柄 {want} 均已不存在" if len(gone) == len(want) \
            else f"句柄仍在: {[h for h in want if h in have]}"
    return False, f"未知断言 '{expr}'"


# ---------------------------------------------------------------- 三层

def verify(dwg: Path, size_before: int | None, expect: list[str],
           entities: list[dict] | None = None, extra_problems: list[str] | None = None,
           require_size_change: bool = True) -> dict:
    """组装 L1/L2/L3 结果。

    require_size_change：
      * insert / delete 一定会改变 dwg 字节数 —— 没变就是失败；
      * move 只是改组码 10，字节数可能不变 —— 这时成功判据必须落到语义层
        （同一句柄的 P10 变了）。文档里"判成功看 size 变化"的规则要按命令分别落地。
    """
    problems: list[str] = list(extra_problems or [])
    l1 = True                              # 能走到这里，进程层已经跑完

    l2_checks: list[str] = []
    size_after = dwg.stat().st_size if dwg.exists() else 0
    if not dwg.exists():
        problems.append("DWG_MISSING")
        l2_checks.append("dwg 不存在")
    else:
        l2_checks.append(f"dwg 存在（{size_after} 字节）")
        if size_before is not None and size_after == size_before:
            if require_size_change:
                problems.append("NO_SIZE_CHANGE")
                l2_checks.append(f"大小未变化（{size_before} -> {size_after}）")
            else:
                l2_checks.append(f"大小未变化（{size_before} -> {size_after}），本命令不要求字节变化，以 L3 为准")
        elif size_before is not None:
            l2_checks.append(f"大小变化 {size_before} -> {size_after}")
    side = dwg.parent / "SAVED.dwg"
    if side.exists():
        problems.append("STRAY_SAVED_DWG")
        l2_checks.append("凭空出现 SAVED.dwg（princ 污染命令流）")

    l3_checks: list[tuple[bool, str]] = []
    if entities is not None:
        for expr in expect:
            ok, msg = _check_one(expr, entities)
            l3_checks.append((ok, msg))
            if not ok:
                problems.append(f"ASSERT_FAILED: {expr}")
    elif expect:
        problems.append("NO_ENTITIES_READBACK")
        l3_checks.append((False, "没有可用的读回结果，无法做语义断言"))

    ok = l1 and not problems and all(c[0] for c in l3_checks)
    return {
        "ok": ok,
        "L1_process": {"ok": l1, "note": "只要进程有输出就算过；退出码不作判据"},
        "L2_product": {"ok": not any(p in ("DWG_MISSING", "NO_SIZE_CHANGE", "STRAY_SAVED_DWG")
                                     for p in problems), "checks": l2_checks},
        "L3_semantic": {"ok": all(c[0] for c in l3_checks) if l3_checks else None,
                        "checks": [{"ok": o, "text": m} for o, m in l3_checks]},
        "problems": problems,
    }


def summary_line(entities: list[dict]) -> str:
    """一行摘要，方便终端里肉眼看。"""
    if not entities:
        return "图纸为空"
    kinds: dict[str, int] = {}
    for e in entities:
        kinds[e.get("TYPE", "?")] = kinds.get(e.get("TYPE", "?"), 0) + 1
    return f"{len(entities)} 个实体: " + ", ".join(f"{k}×{v}" for k, v in sorted(kinds.items()))


def main() -> None:
    ap = argparse.ArgumentParser(description="cad_verify —— 单独执行三层验证（会自己起一次引擎读回实体）")
    ap.add_argument("--dwg", required=True, type=Path)
    ap.add_argument("--expect", action="append", default=[], help="几何断言，可重复")
    ap.add_argument("--expect-count", type=int, default=None, help="简写：--expect count=N")
    args = ap.parse_args()

    from cad_tool import run_list  # 延迟导入，避免循环依赖

    if args.expect_count is not None:
        args.expect = [f"count={args.expect_count}"] + args.expect
    read = run_list(args.dwg.resolve())
    result = verify(args.dwg.resolve(), None, args.expect,
                    entities=read.get("entities"), extra_problems=read.get("problems", []))
    result["summary"] = summary_line(read.get("entities", []))
    result["entities"] = read.get("entities", [])
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["ok"] else 1)


if __name__ == "__main__":
    main()
