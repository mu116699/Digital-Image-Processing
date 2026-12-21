# -*- coding: utf-8 -*-
"""为**已有 PDF 书籍**添加目录书签：解析书自带的印刷目录页，再映射到 PDF 页码。

与 add_pdf_bookmarks.py 的区别：
  - add_pdf_bookmarks.py 面向「由 Markdown 生成的笔记」，靠字号猜标题层级；
  - 本脚本面向真正的电子书：直接读「Contents」页的条目 + 印刷页码，
    再用页眉/页脚推算的偏移量换算成物理页码，并逐条验证标题确实出现在该页。

依赖：pip install pypdf

用法：
    python scripts/add_bookmarks_from_contents.py <pdf> [选项]

选项：
    --toc-pages 3-7      印刷目录所在的物理页范围（1 基，含端点）
    --offset 14          阿拉伯页码偏移：物理页 = 印刷页 + offset
    --roman-end 14       前 14 页为罗马数字页码（物理页 i..xiv）
    --dry                只预览，不写入
    --no-verify          跳过标题存在性校验

注意：
    - 原地更新 PDF（先写 .tmp 再替换），重复运行不会叠加旧书签。
    - Windows 控制台默认 GBK，需先执行
      `[Console]::OutputEncoding=[Text.Encoding]::UTF8`。
"""
import argparse
import io
import os
import re
import sys
import unicodedata
from pathlib import Path
from pypdf import PdfReader, PdfWriter

ROOT = Path(__file__).resolve().parent.parent


def ensure_repo_path(path_str: str, label: str) -> str:
    """解析路径并限制在仓库根目录内，拒绝 ../ 或仓库外路径。"""
    resolved = Path(path_str).resolve()
    if resolved.parent != ROOT.resolve():
        print(f"错误：{label} 必须在仓库根目录内: {path_str}")
        sys.exit(1)
    return str(resolved)

LIGATURES = {"\ufb00": "ff", "\ufb01": "fi", "\ufb02": "fl", "\ufb03": "ffi", "\ufb04": "ffl"}


def norm(s: str) -> str:
    """归一化：展开连字、去重音、统一引号破折号、只保留小写字母数字。"""
    for k, v in LIGATURES.items():
        s = s.replace(k, v)
    s = unicodedata.normalize("NFKD", s)
    s = s.replace("\u2019", "'").replace("\u2013", "-").replace("\u2014", "-")
    return re.sub(r"[^0-9a-z]+", "", s.lower())


ROMAN = {"i": 1, "ii": 2, "iii": 3, "iv": 4, "v": 5, "vi": 6, "vii": 7, "viii": 8,
         "ix": 9, "x": 10, "xi": 11, "xii": 12, "xiii": 13, "xiv": 14, "xv": 15, "xvi": 16}

# 目录行：行尾的页码（阿拉伯或罗马）
RE_SECTION = re.compile(r"^\s*[\u2217*]?\s*(\d+\.\d+)\s+(.*?)\s*(?:\u2026|\.\s*\.)*\s*(\d+|[ivxlcdm]+)\s*$")
RE_CHAPTER = re.compile(r"^\s*[\u2217*]?\s*(\d+)\s+([A-Za-z\u00c0-\uffff].*?)\s*(?:\u2026|\.\s*\.)*\s*(\d+|[ivxlcdm]+)\s*$")
RE_PART = re.compile(r"^\s*([IVX]+)\s+([A-Z][A-Za-z ,-]+?)\s*(?:\u2026|\.\s*\.)*\s*(\d+|[ivxlcdm]+)\s*$")
RE_FRONT = re.compile(r"^\s*([A-Z][A-Za-z ]+?)\s*(?:\u2026|\.\s*\.)+\s*([ivxlcdm]+)\s*$")
RE_HEADER = re.compile(r"^\s*(?:\d*\s*)?(?:CONTENTS|Contents)\s*$|^\s*(?:iii|iv|v|vi|vii|viii)\s*$")


def to_page(tok: str, offset: int) -> int:
    """页码 token -> 物理页序号（0 基）。罗马页码直接当物理页，阿拉伯页码加偏移。"""
    if tok.isdigit():
        return int(tok) - 1 + offset
    return ROMAN[tok] - 1


def parse_contents(reader: PdfReader, first: int, last: int, offset: int):
    """把目录页解析成 [(level, title, physical_page, printed)]。"""
    lines = []
    for i in range(first - 1, last):
        for ln in (reader.pages[i].extract_text() or "").splitlines():
            if RE_HEADER.match(ln):
                continue
            # 同一行里挤了两条条目（如 "… viiiSeries Forward … xii"）
            m = re.search(r"([ivxlcdm]{1,7})(?=[A-Z][a-z])", ln)
            parts = ln.split()
            if m and sum(1 for t in parts if re.fullmatch(r"\d+|[ivxlcdm]+", t)) >= 2:
                ln = ln[: m.start() + len(m.group(1))] + "\n" + ln[m.start() + len(m.group(1)):]
            lines.extend(ln.splitlines())

    entries = []
    for ln in lines:
        if not ln.strip():
            continue
        m = RE_SECTION.match(ln)
        if m:
            entries.append((2, f"{m.group(1)} {m.group(2).strip()}", to_page(m.group(3), offset), m.group(3)))
            continue
        m = RE_PART.match(ln)
        if m:
            entries.append((0, f"Part {m.group(1)} {m.group(2).strip()}", to_page(m.group(3), offset), m.group(3)))
            continue
        m = RE_CHAPTER.match(ln)
        if m:
            entries.append((1, f"{m.group(1)} {m.group(2).strip()}", to_page(m.group(3), offset), m.group(3)))
            continue
        m = RE_FRONT.match(ln)
        if m:
            entries.append((1, m.group(1).strip(), to_page(m.group(2), offset), m.group(2)))
            continue
        # 折行：续接到上一条标题
        if entries:
            lvl, title, page, printed = entries[-1]
            entries[-1] = (lvl, f"{title} {ln.strip()}".strip(), page, printed)
    return entries


def verify(reader: PdfReader, entries, window=4):
    """用正文校验页码：标题（去掉编号）应出现在目标页附近。返回修正后的条目与警告。"""
    cache = {}

    def page_text(p):
        if p not in cache:
            cache[p] = norm(reader.pages[p].extract_text() or "") if 0 <= p < len(reader.pages) else ""
        return cache[p]

    fixed, warns = [], []
    for lvl, title, page, printed in entries:
        core = norm(re.sub(r"^(?:Part\s+)?[IVX]+\.?\s+|^\d+(?:\.\d+)?\s+", "", title))
        hit = None
        if core:
            order = [page] + [page + d for d in (-1, 1, -2, 2, -3, 3, -window, window)]
            for p in order:
                if core in page_text(p):
                    hit = p
                    break
        if hit is None:
            warns.append(f"未校验: p{page + 1} {title}")
            fixed.append((lvl, title, page))
        else:
            if hit != page:
                warns.append(f"修正: {title} p{page + 1} -> p{hit + 1}")
            fixed.append((lvl, title, hit))
    return fixed, warns


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--toc-pages", default="3-7")
    ap.add_argument("--offset", type=int, default=14)
    ap.add_argument("--roman-end", type=int, default=14)
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--no-verify", action="store_true")
    a = ap.parse_args()

    pdf_path = ensure_repo_path(a.pdf, "PDF 文件")
    first, last = (int(x) for x in a.toc_pages.split("-"))
    reader = PdfReader(pdf_path)
    entries = parse_contents(reader, first, last, a.offset)
    print(f"解析到 {len(entries)} 条目录条目")
    if not a.no_verify:
        entries, warns = verify(reader, entries)
        for w in warns:
            print("  " + w)
        print(f"校验完成，修正 {sum(1 for w in warns if w.startswith('修正'))} 条，"
              f"未校验 {sum(1 for w in warns if w.startswith('未校验'))} 条")

    for lvl, title, page in entries[:15]:
        print(f"{'  ' * lvl}{title}  ->  p{page + 1}")
    if a.dry:
        return

    writer = PdfWriter(clone_from=pdf_path)
    parents = {}
    for lvl, title, page in entries:
        if page < 0 or page >= len(writer.pages):
            print(f"跳过越界条目: {title} p{page + 1}")
            continue
        parent = None
        for up in range(lvl - 1, -1, -1):
            if up in parents:
                parent = parents[up]
                break
        item = writer.add_outline_item(title, page, parent=parent)
        parents[lvl] = item
        for deeper in [k for k in parents if k > lvl]:
            del parents[deeper]

    # 页面标签：前 roman_end 页用罗马数字，其余从 1 开始，阅读器右上角显示印刷页码
    from pypdf.generic import DictionaryObject, NameObject, NumberObject, ArrayObject
    labels = DictionaryObject()
    nums = ArrayObject([
        NumberObject(0), DictionaryObject({
            NameObject("/S"): NameObject("/r"),
            NameObject("/St"): NumberObject(1),
        }),
        NumberObject(a.roman_end), DictionaryObject({
            NameObject("/S"): NameObject("/D"),
            NameObject("/St"): NumberObject(1),
        }),
    ])
    labels[NameObject("/Nums")] = nums
    writer._root_object[NameObject("/PageLabels")] = writer._add_object(labels)

    buf = io.BytesIO()
    writer.write(buf)
    tmp = ensure_repo_path(pdf_path + ".tmp", "临时 PDF")
    Path(tmp).write_bytes(buf.getvalue())
    os.replace(tmp, pdf_path)
    print(f"已写入 {pdf_path}：{len(entries)} 条书签")


if __name__ == "__main__":
    sys.exit(main())