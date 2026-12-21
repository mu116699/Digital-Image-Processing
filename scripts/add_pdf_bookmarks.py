# -*- coding: utf-8 -*-
"""为笔记 PDF 添加目录书签（PDF outline / bookmarks）。

思路：
1. 从同名 Markdown 源文件解析 1~4 级标题，得到「干净的标题文本 + 层级」。
   标题里的行内公式（如 `$\varepsilon_b$`）会展平为纯文本（`ε`）：
   PDF 渲染后公式是真实字符、下标则不参与标题行，不展平会对不上。
2. 从 PDF 中按**行**识别标题：先按 y 坐标把文本片段聚成行，
   再判定该行的标题层级（CSS 22/16/14/12pt → PDF 29.3/21.3/18.7/16.0）。
   标题里可能混入不同字号的片段：
   - 行内代码为标题字号的 0.85 倍（h3 里的 `xxx` 为 11.9pt）；
   - 行内公式约为标题字号的 1.21 倍（h4 里的 $R_b$ 会撑大行内最大字号）。
   因此判定规则为：**优先取行内最大字号**（行内代码比标题小，不影响最大值）；
   若最大字号不是基准字号，说明是行内公式把字号撑大了，
   此时**回退到字符数最多的字号**（公式通常比标题文字短）。
   两种情形举例：
   - h3「6.1 composite_curve」：max=18.7（基准）→ h3；
   - h4「1. $R_b$：理论动态范围」：max 被公式撑大（非基准）→ 回退众数 16.0 → h4。
3. 两者按顺序对齐并校验；标题在 PDF 中折行时自动合并续行。
   校验不比较字符串顺序，而比较**归一化后的字符多重集**：
   headless Chrome/Edge 生成的 PDF 在「中英混排」行上，pypdf 取词顺序
   未必等于视觉顺序（如「归纳偏置（Inductive Bias）」被取成
   「InductiveBias)归纳偏置(」），若按字符串严格比对会大面积误判，
   进而导致折行标题无法合并、后续书签页码整体错位。
4. 用 pypdf 把标题树写入 PDF 的 outline。

依赖：
    pip install pypdf

用法：
    python scripts/add_pdf_bookmarks.py <markdown> <pdf> [--dry]

    --dry  只预览前 15 个书签，不写入文件

示例：
    python scripts/add_pdf_bookmarks.py cnn-transformer-notes.md cnn-transformer-notes.pdf
    python scripts/add_pdf_bookmarks.py feature-descriptors-notes.md feature-descriptors-notes.pdf --dry

注意：
    - 脚本会**原地**更新 PDF（先写 <pdf>.tmp 再替换），重复运行不会叠加旧书签。
    - Windows 控制台默认 GBK，标题含生僻字时需先执行
      `[Console]::OutputEncoding=[Text.Encoding]::UTF8`，否则打印可能乱码。
    - 字号约定（h1=22, h2=16, h3=14, h4=12 CSS pt）需与 Markdown → PDF 的导出样式一致，
      若导出工具不同，请相应调整 HEADING_CSS_PT / SIZE_TO_LEVEL。
"""
import io
import os
import re
import sys
import unicodedata
from collections import Counter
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

# 字号 -> 标题层级
# 当前 md_to_pdf.py 的 CSS 约定：h1=22, h2=16, h3=14, h4=12（CSS pt）。
# headless Chrome/Edge 按 96/72 DPI 把 CSS pt 放大 4/3 倍：
#   h1=29.3, h2=21.3, h3=18.7, h4=16.0
# 旧版 CSS（h1=36 h2=28 h3=24 h4=20）的两种取值一并保留，
# 以便给历史 PDF 补书签时仍能识别。
CSS_TO_PDF = 4.0 / 3.0
HEADING_CSS_PT = {1: 22.0, 2: 16.0, 3: 14.0, 4: 12.0}   # 须与 md_to_pdf.py 的 CSS 同步
LEGACY_CSS_PT = {1: 36.0, 2: 28.0, 3: 24.0, 4: 20.0}    # 旧版 CSS，仅用于兼容

SIZE_TO_LEVEL = {}
for _lvl, _pt in HEADING_CSS_PT.items():
    SIZE_TO_LEVEL[round(_pt * CSS_TO_PDF, 1)] = _lvl
for _lvl, _pt in LEGACY_CSS_PT.items():
    SIZE_TO_LEVEL[round(_pt, 1)] = _lvl                    # wkhtmltopdf
    SIZE_TO_LEVEL[round(_pt * CSS_TO_PDF, 1)] = _lvl       # headless Chrome/Edge

# 字号匹配容差：吸收 4/3 换算与 pypdf 取值的舍入误差。
# 取 0.5 而非更大值，避免把正文（10.5pt→14.0）误判成 h4（12pt→16.0）。
SIZE_TOLERANCE = 0.5
# 同一行内文本片段的 y 坐标容差
Y_TOLERANCE = 3.0

# CJK 部首补充区（U+2E80~U+2EFF）的兼容字符：NFKC 不会归一化，需手工映射
RADICAL_MAP = str.maketrans({
    "⻆": "角", "⻅": "见", "⻋": "车", "⻓": "长", "⻔": "门",
    "⻘": "青", "⻜": "飞", "⻢": "马", "⻥": "鱼", "⻦": "鸟",
    "⻩": "黄", "⻮": "齿", "⻰": "龙", "⻳": "龟", "⻄": "西",
    "⻉": "贝", "⻒": "金", "⻝": "食", "⻟": "飠", "⻤": "鬼",
    "⻣": "骨", "⻚": "页", "⻛": "风", "⻞": "食", "⻡": "首",
    "⻢": "马", "⻧": "卤", "⻪": "黾", "⻫": "齐", "⻬": "齐",
})


def norm(s: str) -> str:
    """归一化：NFKC（还原康熙部首等兼容字符）+ 手工映射 CJK 部首补充区 + 去空白。"""
    s = unicodedata.normalize("NFKC", s)
    s = s.translate(RADICAL_MAP)
    return "".join(s.split())


def char_counts(s: str) -> Counter:
    """归一化后各字符的计数（多重集）。

    不比较字符顺序：pypdf 对中英混排行的取词顺序可能与视觉顺序不同，
    严格逐字比对会把「内容相同、顺序不同」误判为不匹配。
    """
    return Counter(norm(s))


def same_text(a: str, b: str) -> bool:
    """字符多重集相同即视为同一标题（容忍取词乱序）。"""
    return char_counts(a) == char_counts(b)


def is_part_of(part: str, whole: str) -> bool:
    """part 的字符多重集是否为 whole 的子集（用于判断折行续行）。"""
    return not (char_counts(part) - char_counts(whole))


# LaTeX 命令 → Unicode（标题的行内公式只需覆盖常见希腊字母）
LATEX_SYMBOLS = {
    "\\varepsilon": "ε", "\\epsilon": "ϵ", "\\mu": "μ", "\\nu": "ν",
    "\\lambda": "λ", "\\sigma": "σ", "\\alpha": "α", "\\beta": "β",
    "\\gamma": "γ", "\\theta": "θ", "\\pi": "π", "\\omega": "ω",
}


def strip_math(text: str) -> str:
    """把标题里的行内公式 `$...$` 展平为纯文本。

    PDF 渲染后公式会变成真实字符，而下标会单独成为小字号片段（不参与标题行）。
    因此展平规则为：希腊字母换成 Unicode、去掉 $ 与反斜杠/花括号、去掉上下标标记。
    例如「$\\varepsilon_b$」→「ε」，「$R_b$」→「R」，与 PDF 取出的标题文本一致。
    """
    def repl(m):
        s = m.group(1)
        for cmd, ch in LATEX_SYMBOLS.items():
            s = s.replace(cmd, ch)
        s = re.sub(r"[_^]\{[^}]*\}", "", s)  # 上下标（花括号形式）
        s = re.sub(r"[_^]\w+", "", s)          # 上下标（单标记形式）
        return re.sub(r"[\\${}]", "", s)

    return re.sub(r"\$([^$]*)\$", repl, text)


def clean_md_title(text: str) -> str:
    """去掉 Markdown 行内标记与公式源码，得到纯文本标题。"""
    text = strip_math(text)  # 行内公式先展平（含 $ 与下标）
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)  # 链接
    text = text.replace("**", "").replace("__", "")
    text = text.replace("`", "")
    return text.strip()


def parse_md_headings(md_path: str):
    """返回 [(level, title), ...]。

    跳过围栏代码块（``` 或 ~~~）和缩进代码块内的行，
    避免将代码中的 # 注释误识别为 Markdown 标题。
    """
    out = []
    in_fence = False
    fence_marker = None
    with io.open(md_path, encoding="utf-8") as f:
        for line in f:
            stripped = line.strip()
            # 检测围栏代码块的开始/结束
            if stripped.startswith("```") or stripped.startswith("~~~"):
                marker = stripped[:3]
                if not in_fence:
                    in_fence = True
                    fence_marker = marker
                elif marker == fence_marker:
                    in_fence = False
                    fence_marker = None
                continue
            if in_fence:
                continue
            # 跳过缩进代码块（4+ 空格或 tab 开头，且非列表项）
            if (line.startswith("    ") or line.startswith("\t")) and not re.match(r'^\s*[-*+\d]', line):
                continue
            m = re.match(r"^(#{1,4})\s+(.+?)\s*$", line)
            if m:
                out.append((len(m.group(1)), clean_md_title(m.group(2))))
    return out


def level_for_size(fs):
    """字号 → 标题层级；不是标题字号时返回 None。

    先精确匹配，再按 SIZE_TOLERANCE 取最近邻，容忍 4/3 换算的舍入误差。
    """
    if fs in SIZE_TO_LEVEL:
        return SIZE_TO_LEVEL[fs]
    best = None
    for size, lvl in SIZE_TO_LEVEL.items():
        d = abs(size - fs)
        if d <= SIZE_TOLERANCE and (best is None or d < best[0]):
            best = (d, lvl)
    return best[1] if best else None


def line_font_size(runs):
    """判定该行的标题字号（见模块 docstring 第 2 条）。

    优先取行内最大字号；若它不是基准字号（被行内公式撑大），
    则回退到字符数最多的字号。
    """
    max_fs = max(r[1] for r in runs)
    if level_for_size(max_fs) is not None:
        return max_fs
    counts = {}
    for _, fs, t in runs:
        counts[fs] = counts.get(fs, 0) + len(t)
    return max(counts.items(), key=lambda kv: (kv[1], kv[0]))[0]


def extract_pdf_headings(pdf_path: str):
    """返回 [(page_index0, level, text), ...]。

    先按 y 坐标把文本片段聚成行，再取行内众数字号判定标题层级。
    """
    reader = PdfReader(pdf_path)
    result = []
    for pno, page in enumerate(reader.pages):
        runs = []

        def visitor(text, cm, tm, font_dict, font_size):
            if not text.strip():
                return
            runs.append((tm[5], tm[4], round(font_size, 1), text))

        page.extract_text(visitor_text=visitor)

        # 按 y 升序（PDF 中 y 向下增大）聚成行
        lines = []
        for y, x, fs, t in sorted(runs, key=lambda r: (r[0], r[1])):
            for ln in lines:
                if abs(ln["y"] - y) <= Y_TOLERANCE:
                    ln["runs"].append((x, fs, t))
                    break
            else:
                lines.append({"y": y, "runs": [(x, fs, t)]})

        for ln in lines:
            fs = line_font_size(ln["runs"])
            lvl = level_for_size(fs)
            if lvl is not None:
                text = "".join(r[2] for r in sorted(ln["runs"], key=lambda r: r[0]))
                if text.strip():
                    result.append((pno, lvl, text))
    return result


def build_outline(md_headings, pdf_headings):
    """把 md 标题与 pdf 标题对齐，返回 [(level, title, page_index0), ...]。

    以 md 标题为准逐项消费 pdf 标题；若某个标题在 PDF 中折成多行，
    则把后续行拼接进来，直到字符多重集与 md 标题一致（拼不出则不合并）。
    """
    n_pdf = len(pdf_headings)
    items = []
    mismatches = 0
    i = 0
    for md_level, md_title in md_headings:
        if i >= n_pdf:
            print(f"  ! PDF 标题已用尽，无法定位：{md_title}")
            break
        page, _pdf_level, pdf_text = pdf_headings[i]

        # 折行标题：向后拼接续行，仅当能拼出与 md 一致的文本（字符多重集相等）
        # 时才合并；拼接过程中要求当前累积文本仍是 md 标题的子集，避免误并。
        acc = pdf_text
        if not same_text(acc, md_title):
            j = i
            while j + 1 < n_pdf and is_part_of(acc, md_title):
                cand = acc + pdf_headings[j + 1][2]
                if not is_part_of(cand, md_title):
                    # 下一行已不属于该标题（例如标题含 LaTeX 公式时），停止拼接
                    break
                j += 1
                acc = cand
                if same_text(acc, md_title):
                    i = j
                    break

        if not same_text(acc, md_title):
            mismatches += 1
            if mismatches <= 10:
                print(f"  ! 第 {i} 项不匹配：\n      md : {md_title}\n      pdf: {norm(acc)}")
        items.append((md_level, md_title, page))
        i += 1

    if i < n_pdf:
        print(f"  ! PDF 中还有 {n_pdf - i} 个标题未被使用")
    if mismatches:
        print(f"  ! 共 {mismatches} 项文本不匹配（仍按顺序对齐）")
    return items


def write_bookmarks(pdf_path: str, items, out_path: str):
    reader = PdfReader(pdf_path)
    writer = PdfWriter()
    # import_outline=False：丢弃源 PDF 已有的书签，保证重复运行不会叠加
    writer.append(reader, import_outline=False)

    stack = []  # [(level, outline_ref)]
    for level, title, page in items:
        while stack and stack[-1][0] >= level:
            stack.pop()
        parent = stack[-1][1] if stack else None
        ref = writer.add_outline_item(title, page, parent=parent)
        stack.append((level, ref))

    buf = io.BytesIO()
    writer.write(buf)
    Path(ensure_repo_path(out_path, "输出 PDF")).write_bytes(buf.getvalue())


def main():
    # Windows 控制台默认 GBK，标题里的生僻字/兼容字符会导致打印报错
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry = "--dry" in sys.argv
    if len(args) < 2:
        print(__doc__)
        sys.exit(1)
    md_path = ensure_repo_path(args[0], "Markdown 文件")
    pdf_path = ensure_repo_path(args[1], "PDF 文件")
    print(f"处理：{os.path.basename(pdf_path)}")
    md_headings = parse_md_headings(md_path)
    pdf_headings = extract_pdf_headings(pdf_path)
    print(f"  md 标题 {len(md_headings)} 个，pdf 标题 {len(pdf_headings)} 个")
    items = build_outline(md_headings, pdf_headings)

    if dry:
        print("  [dry-run] 前 15 个书签：")
        for level, title, page in items[:15]:
            print(f"    {'  ' * (level - 1)}L{level} p{page + 1}  {title}")
        return

    tmp = pdf_path + ".tmp"
    write_bookmarks(pdf_path, items, tmp)
    os.replace(tmp, pdf_path)
    print(f"  已写入 {len(items)} 个书签 -> {os.path.basename(pdf_path)}")


if __name__ == "__main__":
    main()
