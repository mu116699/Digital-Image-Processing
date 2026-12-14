# -*- coding: utf-8 -*-
"""cad_tool.py —— AutoCAD 无头 CLI（Agent 的唯一通路）

    python scripts/cad/cad_tool.py <cmd> --dwg <图纸> [参数...]

    cmd = init    从模板复制一份空白图纸
          insert  写实体（rect / circle）
          move    移动实体（按句柄）
          delete  删除实体（按句柄）
          list    读回全部实体
          verify  三层验证（进程 / 产物 / 语义）

三个写死在工具里的要点（不指望模型每次都记得）：
  1. 写 .scr 之后强制转 CRLF；
  2. 所有 LISP 输出走文件句柄，stdout 只留 (princ)；
  3. 执行完永远做产物校验，returncode 只当参考。

输出一律是 JSON；错误码用大写常量：DWG_NOT_FOUND / NO_OUTPUT / HANDLE_NOT_FOUND /
ENGINE_NOT_FOUND / TEMPLATE_NOT_FOUND / GEOMETRY_MISMATCH …
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import cad_make_scr as ms                    # noqa: E402
import cad_verify as verify_mod              # noqa: E402
from cad_parse import parse_count, parse_entities, parse_status  # noqa: E402

CACHE_ROOT = Path(os.environ.get("CAD_SCR_DIR") or (Path(os.environ.get("TEMP", ".")) / "cad-agent-scr"))

# 绝不高硬编码单个盘符：实测装在 D:\Program Files\Autodesk\AutoCAD 2022
ENGINE_CANDIDATES = [
    r"D:\Program Files\Autodesk\AutoCAD 2022\accoreconsole.exe",
    r"C:\Program Files\Autodesk\AutoCAD 2022\accoreconsole.exe",
]

# acad.dwt 不一定在 Program Files：本机真实位置是
#   %LOCALAPPDATA%\Autodesk\AutoCAD 2022\R24.1\chs\Template\acad.dwt（31540 字节，与文档一致）
# 按顺序探测：acad.dwt / acadiso.dwt 优先；实在找不到才退回安装包里的示例模板
# （示例模板带图框 MTEXT，init 会顺带清空模型空间）。
TEMPLATE_GLOBS = [
    r"AutoCAD 2022/R*/chs/Template/acad.dwt",
    r"AutoCAD 2022/R*/chs/Template/acadiso.dwt",
    r"AutoCAD 2022/R*/enu/Template/acad.dwt",
    r"AutoCAD 2022/R*/enu/Template/acadiso.dwt",
    r"AutoCAD 2022/R*/Template/acad.dwt",
    r"AutoCAD 2022/*/acad.dwt",
    r"AutoCAD 2022/*/acadiso.dwt",
    r"AutoCAD 2022/*/Sample/Sheet Sets/Manufacturing/GSC_ISO_A3.dwt",
    # 少数安装会照文档所说把模板放在程序目录里，这两条放在最后兜底
    r"AutoCAD 2022/Template/acad.dwt",
    r"AutoCAD 2022/*/Template/acad.dwt",
]
TEMPLATE_ROOTS = [
    Path(os.environ.get("LOCALAPPDATA", "")) / "Autodesk",
    Path(os.environ.get("APPDATA", "")) / "Autodesk",
    Path(r"C:\Program Files\Autodesk"),
    Path(r"D:\Program Files\Autodesk"),
    Path(r"C:\Users\Default\AppData\Local\Autodesk"),
]


def emit(data: dict, code: int | None = None) -> None:
    """输出 JSON。stdout 只留这一行，其余全部结构化。

    强制 UTF-8：Windows 控制台默认 GBK，中文（summary 之类）会被写成乱码，
    模型读到的 JSON 就坏了。这里只改本进程的 stdout，不影响全局代码页。
    """
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    print(json.dumps(data, ensure_ascii=False, indent=2))
    raise SystemExit(code if code is not None else (0 if data.get("ok") else 1))


def goals() -> Path:
    return Path(os.environ.get("CAD_WORKDIR") or r"D:\cad-work")


# ---------------------------------------------------------------- 探测

def find_engine() -> Path | None:
    env = os.environ.get("CAD_ENGINE")
    cands = [Path(env)] if env else []
    cands += [Path(c) for c in ENGINE_CANDIDATES]
    for base in (Path(r"D:\Program Files\Autodesk"), Path(r"C:\Program Files\Autodesk")):
        if base.exists():
            cands += sorted(base.glob("AutoCAD */accoreconsole.exe"))
    for c in cands:
        if c and c.exists():
            return c
    return None


def find_template() -> Path | None:
    env = os.environ.get("CAD_TEMPLATE")
    if env and Path(env).exists():
        return Path(env)
    # 先按"模式优先"遍历所有根目录：acad.dwt 永远比示例模板更优先，与盘符无关
    for pattern in TEMPLATE_GLOBS:
        for root in TEMPLATE_ROOTS:
            if not root or not str(root) or not root.exists():
                continue
            for hit in sorted(root.glob(pattern)):
                if hit.exists():
                    return hit
    for base in (Path(r"D:\Program Files\Autodesk"), Path(r"C:\Program Files\Autodesk")):
        if base.exists():
            hits = sorted(base.glob("**/Sample/Sheet Sets/Manufacturing/GSC_ISO_A3.dwt"))
            if hits:
                return hits[0]
    return None


# ---------------------------------------------------------------- 执行

def _decode_console(raw: bytes) -> str:
    """accoreconsole 的 stdout 是 UTF-16LE（带 BOM 或含 NUL 字节），直接 utf-8 解会成乱码，
    塞进 JSON 后模型完全读不了。这里按特征判断后分别解码。"""
    if not raw:
        return ""
    if len(raw) % 2 == 0 and (raw.count(b"\x00") * 4 > len(raw)):
        return raw.decode("utf-16-le", errors="replace").lstrip("\ufeff")
    return raw.decode("utf-8", errors="replace")


def run_lisp(dwg: Path, lisp: str, work: Path, tag: str, quiet: str = "en-US") -> dict:
    """写 .scr（强制 CRLF）再执行，记录执行前后文件大小与耗时。"""
    engine = find_engine()
    if engine is None:
        return {"ok": False, "error": "ENGINE_NOT_FOUND",
                "hint": "设置环境变量 CAD_ENGINE 指向 accoreconsole.exe"}
    work.mkdir(parents=True, exist_ok=True)
    scr = work / f"{tag}.scr"
    # 同一个 .scr 反复覆盖：AutoCAD 偶发读取残留，换新名字最稳
    if scr.exists():
        scr.unlink()
    ms.write_scr(scr, lisp)
    raw = scr.read_bytes()
    crlf = raw.count(b"\r\n")
    lf_only = raw.count(b"\n") - crlf

    before = dwg.stat().st_size if dwg.exists() else 0
    cmd = [str(engine), "/i", str(dwg), "/l", quiet, "/s", str(scr)]
    t0 = time.time()
    try:
        proc = subprocess.run(cmd, capture_output=True, timeout=300, cwd=str(dwg.parent))
        rc = proc.returncode
        out = _decode_console(proc.stdout or b"")
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": "ENGINE_TIMEOUT", "cmd": cmd}
    elapsed = round(time.time() - t0, 2)
    after = dwg.stat().st_size if dwg.exists() else 0
    return {"ok": crlf > 0 and lf_only == 0, "returncode": rc, "elapsed_s": elapsed,   # 只作参考
            "size_before": before, "size_after": after,
            "script": str(scr), "script_bytes": len(raw),
            "script_crlf": crlf, "script_lf_only": lf_only,
            "cmd": cmd, "stdout_tail": out.strip().splitlines()[-8:] if out.strip() else []}


def run_list(dwg: Path, work: Path | None = None) -> dict:
    """读回实体。list 会改 entities.txt 而不改 dwg，所以单独判成功。"""
    if not dwg.exists():
        return {"ok": False, "error": "DWG_NOT_FOUND",
                "hint": "先执行 cad_tool.py init 生成图纸", "entities": []}
    work = work or (CACHE_ROOT / dwg.stem)
    out_file = work / "entities.txt"
    if out_file.exists():
        out_file.unlink()
    r = run_lisp(dwg, ms.lisp_list(out_file), work, "list")
    if not r.get("ok"):
        return {**r, "entities": []}
    problems: list[str] = []
    if not out_file.exists():
        problems.append("NO_OUTPUT")
    else:
        if out_file.stat().st_size == 0:
            problems.append("EMPTY_OUTPUT")
        if r["script_lf_only"]:
            problems.append("SCR_NOT_CRLF")
    entities = parse_entities(out_file)
    return {"ok": not problems and out_file.exists(), "error": problems[0] if problems else None,
            "problems": problems, "count": len(entities), "entities": entities,
            "readback": str(out_file), "engine": r}


def need_engine() -> dict | None:
    if find_engine() is None:
        return {"ok": False, "error": "ENGINE_NOT_FOUND",
                "hint": "未找到 accoreconsole.exe，可设环境变量 CAD_ENGINE", "engine": None}
    return None


# ---------------------------------------------------------------- 命令实现

def cmd_init(args) -> dict:
    dwg = Path(args.dwg).resolve()
    if dwg.exists() and not args.force:
        return {"ok": True, "already": True, "path": str(dwg), "bytes": dwg.stat().st_size,
                "note": "图纸已存在（加 --force 可覆盖）"}
    tpl = find_template()
    if tpl is None:
        return {"ok": False, "error": "TEMPLATE_NOT_FOUND",
                "hint": "acad.dwt 不在常见位置，可用环境变量 CAD_TEMPLATE 指定模板"}
    dwg.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(tpl, dwg)
    size = dwg.stat().st_size
    result = {"ok": dwg.exists() and size == tpl.stat().st_size,
              "path": str(dwg), "bytes": size, "template": str(tpl),
              "template_bytes": tpl.stat().st_size, "cleared": 0}

    # 模板可能自带图框/标题栏（示例模板就有 MTEXT）。"空白图纸"必须真的空白：
    # 读回一次，非空就 entdel 清掉并存盘。
    if result["ok"] and find_engine() is not None:
        work = CACHE_ROOT / dwg.stem
        read = run_list(dwg, work)
        if read.get("ok") and read.get("count"):
            n = read["count"]
            run_lisp(dwg, ms.lisp_clear(), work, "clear")
            after = run_list(dwg, work)
            result["cleared"] = n
            result["remaining"] = after.get("count") if after.get("ok") else None
    return result


def cmd_insert(args) -> dict:
    bad = need_engine()
    if bad:
        return bad
    dwg = Path(args.dwg).resolve()
    if not dwg.exists():
        return {"ok": False, "error": "DWG_NOT_FOUND", "hint": "先执行 cad_tool.py init 生成图纸"}
    if args.shape == "rect":
        if None in (args.x, args.y, args.w, args.h):
            return {"ok": False, "error": "MISSING_ARGS", "hint": "rect 需要 --x --y --w --h"}
        kw = dict(x=args.x, y=args.y, w=args.w, h=args.h)
        expect = [f"rect:{args.x},{args.y},{args.x + args.w},{args.y + args.h}"]
    else:
        if None in (args.cx, args.cy, args.r):
            return {"ok": False, "error": "MISSING_ARGS", "hint": "circle 需要 --cx --cy --r"}
        kw = dict(cx=args.cx, cy=args.cy, r=args.r)
        expect = [f"circle:{args.cx},{args.cy},{args.r}"]
    work = CACHE_ROOT / dwg.stem
    st = _status_file(work, "insert")
    if st.exists():
        st.unlink()
    r = run_lisp(dwg, ms.insert_script(args.shape, st, **kw), work, "insert")
    if not r.get("ok"):
        return r
    status = parse_status(st)
    if status.get("status") != "INSERTED":
        return {**r, "ok": False, "error": status.get("status") or "NO_OUTPUT", "status": status}
    read = run_list(dwg, work)
    v = verify_mod.verify(dwg, r["size_before"], expect, entities=read.get("entities"),
                          extra_problems=read.get("problems", []))
    handle = next((t.split("=", 1)[1] for t in status.get("tokens", []) if t.startswith("HANDLE=")), None)
    if handle:
        v.setdefault("problems", [])
        if not any(e["HANDLE"].upper() == handle.upper() for e in read.get("entities", [])):
            v["ok"] = False
            v["problems"].append("NEW_HANDLE_NOT_IN_LIST")
    return {**r, **v, "handle": handle, "status": status,
            "summary": verify_mod.summary_line(read.get("entities", []))}


def _status_file(work: Path, tag: str) -> Path:
    return work / f"{tag}_status.txt"


def cmd_move(args) -> dict:
    bad = need_engine()
    if bad:
        return bad
    dwg = Path(args.dwg).resolve()
    if not dwg.exists():
        return {"ok": False, "error": "DWG_NOT_FOUND", "hint": "先执行 cad_tool.py init 生成图纸"}
    work = CACHE_ROOT / dwg.stem
    st = _status_file(work, "move")
    before_read = run_list(dwg, work)
    if not before_read.get("ok"):
        return before_read
    old = next((e for e in before_read["entities"] if e["HANDLE"].upper() == args.handle.upper()), None)
    if old is None:
        return {"ok": False, "error": "HANDLE_NOT_FOUND", "handle": args.handle,
                "hint": "句柄不存在，先 list 确认", "entities": before_read["entities"]}
    st.parent.mkdir(parents=True, exist_ok=True)
    if st.exists():
        st.unlink()
    r = run_lisp(dwg, ms.lisp_move(st, args.handle, args.x, args.y), work, "move")
    if not r.get("ok"):
        return r
    status = parse_status(st)
    if status.get("status") not in ("MOVED",):
        return {**r, "ok": False, "error": status.get("status") or "NO_OUTPUT", "status": status}
    after_read = run_list(dwg, work)
    if not after_read.get("ok"):
        return after_read
    new = next((e for e in after_read["entities"] if e["HANDLE"].upper() == args.handle.upper()), None)
    if new is None:
        return {"ok": False, "error": "ENTITY_LOST_AFTER_MOVE", "handle": args.handle}
    changed = json.dumps(old.get("pts") or [old.get("cx"), old.get("cy")]) != \
        json.dumps(new.get("pts") or [new.get("cx"), new.get("cy")])
    reached = False
    if new.get("TYPE") == "CIRCLE":
        reached = abs(new["cx"] - args.x) < 1e-3 and abs(new["cy"] - args.y) < 1e-3
        expect = [f"circle:{args.x},{args.y},{new['r']}"]
    elif new.get("pts"):
        dx, dy = args.x - old["pts"][0][0], args.y - old["pts"][0][1]
        expect = [f"rect:{new['bbox'][0]:.4f},{new['bbox'][1]:.4f},"
                  f"{new['bbox'][2]:.4f},{new['bbox'][3]:.4f}"]
        reached = abs(dx - (new["pts"][0][0] - old["pts"][0][0])) < 1e-3
        del dy
    else:
        expect = []
        reached = True
    v = verify_mod.verify(dwg, r["size_before"], expect,
                          entities=after_read.get("entities"), require_size_change=False)
    # 组码 10 变了才算移动成功（dwg 大小可能不变，所以不能只靠 size）
    v["ok"] = v["ok"] and changed
    v.setdefault("problems", [])
    if not changed:
        v["problems"].append("P10_UNCHANGED")
    return {**r, **v, "handle": args.handle, "before": old, "after": new,
            "status": status, "summary": verify_mod.summary_line(after_read["entities"])}


def cmd_delete(args) -> dict:
    bad = need_engine()
    if bad:
        return bad
    dwg = Path(args.dwg).resolve()
    if not dwg.exists():
        return {"ok": False, "error": "DWG_NOT_FOUND", "hint": "先执行 cad_tool.py init 生成图纸"}
    work = CACHE_ROOT / dwg.stem
    st = _status_file(work, "delete")
    before_read = run_list(dwg, work)
    if not before_read.get("ok"):
        return before_read
    target = next((e for e in before_read["entities"] if e["HANDLE"].upper() == args.handle.upper()), None)
    if target is None:
        return {"ok": False, "error": "HANDLE_NOT_FOUND", "handle": args.handle,
                "hint": "句柄不存在，先 list 确认"}
    if st.exists():
        st.unlink()
    r = run_lisp(dwg, ms.lisp_delete(st, args.handle), work, "delete")
    if not r.get("ok"):
        return r
    status = parse_status(st)
    if status.get("status") != "DELETED":
        return {**r, "ok": False, "error": status.get("status") or "NO_OUTPUT", "status": status}
    after_read = run_list(dwg, work)
    if not after_read.get("ok"):
        return after_read
    still = any(e["HANDLE"].upper() == args.handle.upper() for e in after_read["entities"])
    n_before, n_after = len(before_read["entities"]), len(after_read["entities"])
    # 删除的判成功依据：句柄消失 + 数量减 1（entdel + QSAVE 未必改变字节数，size 只作参考）
    v = verify_mod.verify(dwg, r["size_before"], [f"count={max(n_after, 0)}",
                                                  f"absent:{args.handle}"],
                          entities=after_read.get("entities"),
                          require_size_change=False)
    v["ok"] = v["ok"] and not still and n_after == n_before - 1
    v.setdefault("problems", [])
    if still:
        v["problems"].append("HANDLE_STILL_PRESENT")
    if n_after != n_before - 1:
        v["problems"].append("COUNT_MISMATCH")
    return {**r, **v, "handle": args.handle, "deleted": target,
            "count_before": n_before, "count_after": n_after,
            "summary": verify_mod.summary_line(after_read["entities"])}


def cmd_list(args) -> dict:
    dwg = Path(args.dwg).resolve()
    r = run_list(dwg, CACHE_ROOT / dwg.stem if dwg.exists() else None)
    if not r.get("ok"):
        return r
    return {"ok": True, "path": str(dwg), "count": r["count"], "entities": r["entities"],
            "summary": verify_mod.summary_line(r["entities"]),
            "size": dwg.stat().st_size, "readback": r["readback"]}


def cmd_verify(args) -> dict:
    dwg = Path(args.dwg).resolve()
    if not dwg.exists():
        return {"ok": False, "error": "DWG_NOT_FOUND"}
    expect = list(args.expect or [])
    if args.expect_count is not None:
        expect.insert(0, f"count={args.expect_count}")
    read = run_list(dwg, CACHE_ROOT / dwg.stem)
    v = verify_mod.verify(dwg, None, expect, entities=read.get("entities"),
                          extra_problems=read.get("problems", []))
    return {"path": str(dwg), "size": dwg.stat().st_size,
            "summary": verify_mod.summary_line(read.get("entities", [])), **v}


# ---------------------------------------------------------------- CLI

def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="cad_tool.py", description="AutoCAD 无头 CAD 工具（唯一通路）")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("init", help="从模板复制一份空白图纸")
    p.add_argument("--dwg", required=True)
    p.add_argument("--force", action="store_true", help="已存在时覆盖")
    p.set_defaults(fn=cmd_init)

    p = sub.add_parser("insert", help="写实体（矩形 / 圆）")
    p.add_argument("--dwg", required=True)
    p.add_argument("--shape", required=True, choices=["rect", "circle"])
    p.add_argument("--x", type=float, help="矩形左下角 X")
    p.add_argument("--y", type=float, help="矩形左下角 Y")
    p.add_argument("--w", type=float, help="矩形宽")
    p.add_argument("--h", type=float, help="矩形高")
    p.add_argument("--cx", type=float, help="圆心 X")
    p.add_argument("--cy", type=float, help="圆心 Y")
    p.add_argument("--r", type=float, help="半径")
    p.set_defaults(fn=cmd_insert)

    p = sub.add_parser("move", help="移动实体（按句柄；组码 10 的移动）")
    p.add_argument("--dwg", required=True)
    p.add_argument("--handle", required=True)
    p.add_argument("--x", type=float, required=True, help="新 X")
    p.add_argument("--y", type=float, required=True, help="新 Y")
    p.set_defaults(fn=cmd_move)

    p = sub.add_parser("delete", help="删除实体（按句柄）")
    p.add_argument("--dwg", required=True)
    p.add_argument("--handle", required=True)
    p.set_defaults(fn=cmd_delete)

    p = sub.add_parser("list", help="读回全部实体")
    p.add_argument("--dwg", required=True)
    p.set_defaults(fn=cmd_list)

    p = sub.add_parser("verify", help="三层验证")
    p.add_argument("--dwg", required=True)
    p.add_argument("--expect", action="append", default=[])
    p.add_argument("--expect-count", type=int, default=None)
    p.set_defaults(fn=cmd_verify)
    return ap


def main() -> None:
    args = build_parser().parse_args()
    emit(args.fn(args))


if __name__ == "__main__":
    main()
