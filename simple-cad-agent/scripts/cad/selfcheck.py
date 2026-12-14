# -*- coding: utf-8 -*-
"""selfcheck.py —— CAD Agent 自检：离线断言 + 端到端七项验收

    python scripts/cad/selfcheck.py            # 全部跑（需要本机 AutoCAD）
    python scripts/cad/selfcheck.py --offline  # 只跑不需要引擎的部分

七项验收对应文档 3.8 的清单：
  1 引擎路径   init 成功，返回 ok: true
  2 CRLF       list 有输出（先查 _scr/cmd.scr 的字节）
  3 几何正确   list 里 P10=100.0000,100.0000 R=100.0000
  4 编辑生效   move 后同一句柄的 P10 变了
  5 删除生效   count 减少 1，且没有多出 SAVED.dwg
  6 Hook 拦截  故意写 --dwg 白名单外，应被拒绝并给出理由
  7 审计       logs/cad-audit.jsonl 每次调用多一行
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))

import cad_make_scr as ms              # noqa: E402
import cad_parse as cp                 # noqa: E402
import cad_verify as cv                # noqa: E402
import cad_tool as ct                  # noqa: E402

PY = sys.executable
TOOL = HERE / "cad_tool.py"
GUARD = HERE / "hooks" / "cad_guard.py"
AUDIT = HERE / "hooks" / "cad_audit.py"
LOG = ROOT / "logs" / "cad-audit.jsonl"

results: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    results.append((name, ok, detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))


def run_tool(*args: str) -> dict:
    p = subprocess.run([PY, str(TOOL), *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", cwd=str(ROOT))
    try:
        return json.loads(p.stdout)
    except json.JSONDecodeError:
        return {"ok": False, "error": "BAD_JSON", "stdout": p.stdout[-500:],
                "stderr": p.stderr[-500:]}


# ---------------------------------------------------------------- 离线

def _scratch():
    """临时目录放在本目录的 scripts/cad/_scratch/。

    不要用 tempfile.TemporaryDirectory：它会把目录权限收紧成仅属主，
    在受限令牌下反而写不进去（而且清理时同样被拒）。
    """
    import shutil
    base = HERE / "_scratch"
    if base.exists():
        shutil.rmtree(base, ignore_errors=True)
    base.mkdir(parents=True, exist_ok=True)
    return _Scratch(base)


class _Scratch:
    def __init__(self, path: Path):
        self.path = path

    def __enter__(self) -> Path:
        return self.path

    def __exit__(self, *exc) -> None:
        import shutil
        shutil.rmtree(self.path, ignore_errors=True)


def offline() -> None:
    # .scr 必须 CRLF 且以换行结尾
    with _scratch() as td:
        p = Path(td) / "x.scr"
        ms.write_scr(p, ms.lisp_rect(0, 0, 1, 1))      # 单行 LISP 最易踩坑
        raw = p.read_bytes()
        lf_only = raw.count(b"\n") - raw.count(b"\r\n")
        check("离线：单行脚本强制 CRLF 且末行有换行",
              raw.count(b"\r\n") == 1 and lf_only == 0 and raw.endswith(b"\r\n"),
              f"{raw.count(b'\r\n')} 个 CRLF, {lf_only} 个裸 LF")

    # 解析：文档里的两种记录都能读成结构化数据
    with _scratch() as td:
        p = Path(td) / "entities.txt"
        p.write_text(
            "COUNT=2\n"
            "HANDLE=1A3 TYPE=CIRCLE LAYER=0 CX=100.0000 CY=100.0000 R=100.0000\n"
            "HANDLE=1A4 TYPE=LWPOLYLINE LAYER=0 N=4 CLOSED=1 PTS=0,0;300,0;300,200;0,200\n"
            "END COUNT=2\n", encoding="utf-8")
        ents = cp.parse_entities(p)
        c = ents[0]
        lw = ents[1]
        check("离线：CIRCLE 行解析", c.get("TYPE") == "CIRCLE" and c.get("r") == 100.0, str(c.get("r")))
        check("离线：LWPOLYLINE 四个顶点解析",
              len(lw.get("pts", [])) == 4 and lw.get("n") == 4 and lw.get("closed") is True,
              f"pts={len(lw.get('pts', []))}")
        check("离线：bbox 计算", lw.get("bbox") == [0.0, 0.0, 300.0, 200.0], str(lw.get("bbox")))
        check("离线：parse_count", cp.parse_count(p) == 2)

    # 断言语法
    ents = [{"HANDLE": "A1", "TYPE": "CIRCLE", "cx": 100.0, "cy": 100.0, "r": 100.0},
            {"HANDLE": "A2", "TYPE": "LWPOLYLINE", "closed": True,
             "pts": [(0, 0), (300, 0), (300, 200), (0, 200)], "bbox": [0, 0, 300, 200]}]
    for expr, want in [("count=2", True), ("count:2", True), ("count=3", False),
                       ("circle:100,100,100", True), ("circle:99,100,100", False),
                       ("rect:0,0,300,200", True), ("tangent:left,bottom,top", True),
                       ("tangent:right", False), ("handle:A1,A2", True),
                       ("handle:A9", False), ("absent:A9", True), ("absent:A1", False)]:
        ok, _ = cv._check_one(expr, ents)
        check(f"离线：断言 {expr}", ok == want, "符合预期" if ok == want else "判定相反")

    # 相切几何
    hits = cv.tangent_to_rect(ents[0], (0, 0, 300, 200))
    check("离线：相切计算", sorted(hits) == ["bottom", "left", "top"], str(sorted(hits)))

    # 引擎与模板探测
    eng = ct.find_engine()
    check("离线：探测到 accoreconsole.exe", eng is not None, str(eng))
    tpl = ct.find_template()
    check("离线：探测到 acad.dwt（31540 字节）",
          tpl is not None and tpl.name.lower() == "acad.dwt" and tpl.stat().st_size == 31540,
          f"{tpl} ({tpl.stat().st_size if tpl else 0} 字节)")

    # Hook
    cases = [("python scripts/cad/cad_tool.py init --dwg D:/cad-work/plan.dwg", 0),
             ("python scripts/cad/cad_tool.py delete --dwg D:/cad-work/plan.dwg --handle 1A3", 2),
             ("python scripts/cad/cad_tool.py init --dwg C:/temp/x.dwg", 2),
             ("accoreconsole /i D:/cad-work/plan.dwg /s x.scr", 2),
             ("git status", 0)]
    for cmd, want in cases:
        r = subprocess.run([PY, str(GUARD)], input=json.dumps(
            {"tool_name": "Bash", "tool_input": {"command": cmd}}).encode(),
            capture_output=True, cwd=str(ROOT))
        check(f"离线：guard 判定 {cmd[:52]}", r.returncode == want,
              f"exit={r.returncode} want={want}")


# ---------------------------------------------------------------- 端到端

def end_to_end() -> None:
    work_dir = ct.goals()
    try:
        work_dir.mkdir(parents=True, exist_ok=True)
        probe = work_dir / ".write_probe"
        probe.write_text("x", encoding="utf-8")
        probe.unlink()
    except Exception as exc:                       # noqa: BLE001
        print(f"[SKIP] 端到端验收：{work_dir} 不可写（{exc.__class__.__name__}）。"
              f"沙箱或权限受限时用 --offline，或在 D:\\cad-work 可写的环境里重跑。")
        check("端到端：白名单目录可写", False, str(work_dir))
        return

    dwg = work_dir / "selfcheck.dwg"
    for f in (dwg, dwg.with_suffix(".bak"), work_dir / "SAVED.dwg"):
        if f.exists():
            f.unlink()

    # 1 引擎路径
    r = run_tool("init", "--dwg", str(dwg))
    check("1 引擎路径：init 成功", r.get("ok") is True, f"bytes={r.get('bytes')}")
    check("1b 模板字节数 == 31540", r.get("bytes") == 31540, str(r.get("bytes")))

    # 2 CRLF + list 有输出
    r = run_tool("list", "--dwg", str(dwg))
    check("2 CRLF：list 有结构化输出", r.get("ok") is True and r.get("count") == 0,
          f"count={r.get('count')}")

    # 3 几何正确
    r = run_tool("insert", "--dwg", str(dwg), "--shape", "rect", "--x", "0", "--y", "0",
                 "--w", "300", "--h", "200")
    check("3a 矩形写入并读回一致", r.get("ok") is True, str(r.get("problems")))
    r = run_tool("insert", "--dwg", str(dwg), "--shape", "circle", "--cx", "100",
                 "--cy", "100", "--r", "100")
    check("3b 圆写入并读回一致", r.get("ok") is True, str(r.get("problems")))
    circle_handle = r.get("handle")
    lst = run_tool("list", "--dwg", str(dwg))
    circ = next((e for e in lst.get("entities", []) if e.get("TYPE") == "CIRCLE"), None)
    check("3c 几何正确：P10=100.0000,100.0000 R=100.0000",
          circ is not None and circ["cx"] == 100.0 and circ["cy"] == 100.0 and circ["r"] == 100.0,
          f"count={lst.get('count')}")
    v = run_tool("verify", "--dwg", str(dwg), "--expect", "tangent:left,bottom,top")
    check("3d 圆与左/下/上三条边相切", v.get("ok") is True, str(v.get("problems")))

    # 4 编辑生效
    r = run_tool("move", "--dwg", str(dwg), "--handle", circle_handle, "--x", "150", "--y", "100")
    after = r.get("after") or {}
    check("4 编辑生效：move 后同句柄 P10 变了",
          r.get("ok") is True and after.get("cx") == 150.0,
          f"{r.get('before', {}).get('cx')} -> {after.get('cx')}")

    # 5 删除生效
    lst = run_tool("list", "--dwg", str(dwg))
    rect = next((e for e in lst.get("entities", []) if e.get("TYPE") == "LWPOLYLINE"), None)
    r = run_tool("delete", "--dwg", str(dwg), "--handle", rect["HANDLE"])
    check("5 删除生效：count 减 1", r.get("ok") is True and r.get("count_after") == 1,
          f"{r.get('count_before')} -> {r.get('count_after')}")
    check("5b 没有多出 SAVED.dwg", not (work_dir / "SAVED.dwg").exists())

    # 6 Hook 拦截
    p = subprocess.run([PY, str(GUARD)], input=json.dumps({"tool_name": "Bash", "tool_input": {
        "command": "python scripts/cad/cad_tool.py init --dwg C:/temp/x.dwg"}}).encode(),
        capture_output=True, cwd=str(ROOT))
    reason = p.stderr.decode("utf-8", "replace").strip()
    check("6 Hook 拦截白名单外路径", p.returncode == 2 and "[cad_guard]" in reason, reason)

    # 7 审计
    before = len(LOG.read_text(encoding="utf-8").splitlines()) if LOG.exists() else 0
    subprocess.run([PY, str(AUDIT)], input=json.dumps({
        "tool_name": "Bash",
        "tool_input": {"command": "python scripts/cad/cad_tool.py list --dwg D:/cad-work/plan.dwg"},
        "tool_response": '{"ok": true, "count": 1}'}).encode(), capture_output=True, cwd=str(ROOT))
    after_lines = LOG.read_text(encoding="utf-8").splitlines() if LOG.exists() else []
    check("7 审计日志多一行", len(after_lines) == before + 1, f"{before} -> {len(after_lines)}")


def main() -> None:
    ap = argparse.ArgumentParser(description="CAD Agent 自检")
    ap.add_argument("--offline", action="store_true", help="只跑不需要 AutoCAD 的部分")
    args = ap.parse_args()
    print(f"agent 根目录：{ROOT}")
    print(f"图纸目录  ：{ct.goals()}\n")
    offline()
    if not args.offline:
        print()
        end_to_end()
    fails = [r for r in results if not r[1]]
    print(f"\n汇总：{len(results) - len(fails)}/{len(results)} 通过")
    for name, _, detail in fails:
        print(f"  FAIL {name} {detail}")
    raise SystemExit(1 if fails else 0)


if __name__ == "__main__":
    main()
