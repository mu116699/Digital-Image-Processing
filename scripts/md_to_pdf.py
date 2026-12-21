# -*- coding: utf-8 -*-
"""将 Markdown 文件转换为带目录的 PDF。

流程：
1. Markdown → HTML（Python markdown 库 + mermaid.js + KaTeX CDN）
2. HTML → PDF（headless Edge/Chrome，--virtual-time-budget 等待 JS 渲染）
3. PDF 添加书签目录（add_pdf_bookmarks.py，阅读器左侧大纲）

用法：
    python scripts/md_to_pdf.py [markdown_file] [--toc]

    不带参数时默认处理 deep-learning-papers-principles.md
    带参数时处理指定的 Markdown 文件，如：
    python scripts/md_to_pdf.py morphological-image-processing.md

    --toc  在正文前插入一页**可视目录**（标题 + 点线 + 真实页码）。
           页码通过「先渲染无目录版正文 → 探测每个标题所在页 →
           按目录页数整体后移」得到，因此插入目录后仍与实际页一致。
           不加 --toc 时行为与原来完全相同（只有书签大纲）。
"""
import markdown
import io
import re
import os
import sys
import subprocess
import argparse
from pathlib import Path

from pypdf import PdfReader, PdfWriter

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT = SCRIPT_DIR.parent
# 让 add_pdf_bookmarks.py 可被 import（复用其中的标题解析/定位逻辑）
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

# ── 解析命令行参数 ───────────────────────────────────────────────────────────
parser = argparse.ArgumentParser(description="Markdown → PDF（带目录）")
parser.add_argument(
    "md_file",
    nargs="?",
    default="deep-learning-papers-principles.md",
    help="Markdown 文件名（位于仓库根目录），默认: deep-learning-papers-principles.md",
)
parser.add_argument(
    "--toc",
    action="store_true",
    help="在正文前插入一页可视目录（带页码）；书签大纲始终会写入",
)
args = parser.parse_args()

def resolve_repo_file(name: str) -> Path:
    """只接受仓库根目录下的文件名，拒绝目录、../ 或仓库外路径。"""
    if name != os.path.basename(name):
        print(f"错误：只接受仓库根目录下的文件名，不能包含目录: {name}")
        sys.exit(1)
    resolved = (ROOT / name).resolve()
    if resolved.parent != ROOT.resolve():
        print(f"错误：路径必须在仓库根目录内: {name}")
        sys.exit(1)
    return resolved


MD_FILE = resolve_repo_file(args.md_file)
if not MD_FILE.exists():
    print(f"错误：文件不存在: {MD_FILE}")
    sys.exit(1)

STEM = os.path.splitext(os.path.basename(str(MD_FILE)))[0]
HTML_FILE = ROOT / f"{STEM}.html"
PDF_FILE = ROOT / f"{STEM}.pdf"

# ── CSS ──────────────────────────────────────────────────────────────────────
# 标题字号（pt）须与 add_pdf_bookmarks.py 的 SIZE_TO_LEVEL 一致：
#   h1=22  h2=16  h3=14  h4=12
# headless Chrome/Edge 按 96/72 DPI 把 CSS pt 放大 4/3 倍，PDF 里实际是
#   29.3 / 21.3 / 18.7 / 16.0
CSS = r"""
@page {
    margin: 20mm 18mm 20mm 18mm;
    size: A4;
}
* { box-sizing: border-box; }
body {
    /* 正文用宋体五号（10.5pt），与常见中文排版一致 */
    font-family: "SimSun", "宋体", "Songti SC", "Noto Serif CJK SC", "Source Han Serif SC", serif;
    font-size: 10.5pt;
    line-height: 1.6;
    color: #000;
    margin: 0;
    padding: 0;
    text-align: justify;
    orphans: 2;
    widows: 2;
}

/* ── 标题 ── */
h1 {
    font-size: 22pt;
    font-weight: bold;
    text-align: center;
    border-bottom: 1.5pt solid #000;
    padding-bottom: 8pt;
    margin: 0 0 6pt 0;
    page-break-after: avoid;
}
h2 {
    font-size: 16pt;
    font-weight: bold;
    border-bottom: 0.75pt solid #888;
    padding-bottom: 4pt;
    margin: 0 0 10pt 0;
    page-break-before: always;
    page-break-after: avoid;
}
h2:first-of-type { page-break-before: avoid; }
h3 {
    font-size: 14pt;
    font-weight: bold;
    margin: 14pt 0 6pt 0;
    page-break-after: avoid;
}
h4 {
    font-size: 12pt;
    font-weight: bold;
    margin: 10pt 0 4pt 0;
    page-break-after: avoid;
}

/* ── 段落 ── */
p { margin: 0 0 6pt 0; text-align: justify; }

/* 粗体段落标记（核心思想、关键设计等）独占一行时加大加粗。
   注意：不能用 :only-child —— 它只统计元素兄弟节点、不统计文本节点，
   会把 <p><strong>标签</strong>：</p> 里的 <strong> 误判为唯一子元素，
   导致 display:block 生效、结尾的冒号被挤到下一行。
   因此改由 md_to_html() 给「整段只有粗体标签」的段落打上 class="label"。 */
p.label > strong {
    display: block;
    font-weight: bold;
    color: #000;
    margin-top: 8pt;
    margin-bottom: 2pt;
}

/* ── 列表 ── */
ul, ol { margin: 0 0 6pt 0; padding-left: 2em; }
li { margin: 2pt 0; }

/* ── 代码 ── */
code {
    font-family: "Consolas", "Courier New", monospace;
    font-size: 9.5pt;
    background-color: #f2f2f2;
    padding: 0 2px;
    border-radius: 2px;
}
pre {
    background-color: #f7f7f7;
    border: 0.5pt solid #ddd;
    border-radius: 2px;
    padding: 6pt 8pt;
    white-space: pre-wrap;
    word-wrap: break-word;
    page-break-inside: auto;
    margin: 6pt 0;
}
pre code {
    background-color: transparent;
    padding: 0;
    font-size: 9pt;
    line-height: 1.45;
}

/* ── Mermaid 图 ── */
pre.mermaid, .mermaid {
    text-align: center;
    background-color: white;
    border: none;
    padding: 6pt 0;
    page-break-inside: avoid;
}
/* 限制高度，保证单张图能落在一页内，避免整块被推到下一页留下大片空白。
   Mermaid 会给 <svg> 写内联 style="max-width:…px"，故需 !important 覆盖。 */
.mermaid svg {
    max-width: 100% !important;
    max-height: 200mm !important;
    height: auto !important;
}

/* ── 表格 ── */
table {
    border-collapse: collapse;
    width: 100%;
    margin: 6pt 0;
    font-size: 9.5pt;
    line-height: 1.45;
    page-break-inside: auto;   /* 允许跨页，否则长表整块被推到下一页 */
}
thead { display: table-header-group; }  /* 跨页时每页重复表头 */
tr { page-break-inside: avoid; }
th, td { border: 0.5pt solid #999; padding: 3pt 5pt; text-align: left; vertical-align: top; }
td { overflow-wrap: break-word; }
td code, th code { overflow-wrap: anywhere; }  /* 长代码标识符可断行，避免挤压其他列 */
th { background-color: #eee; font-weight: bold; }
tr:nth-child(even) { background-color: #fafafa; }

/* ── 引用 ── */
blockquote {
    border-left: 2pt solid #999;
    background-color: #f7f7f7;
    padding: 6pt 10pt;
    margin: 6pt 0;
    color: #333;
    page-break-inside: auto;
}
blockquote p { margin: 0 0 3pt 0; }

/* ── 链接 / 分隔线 ── */
a { color: #000; text-decoration: none; }
hr { border: none; border-top: 0.5pt solid #ccc; margin: 10pt 0; }

/* ── 打印优化 ── */
h2, h3, h4 { page-break-after: avoid; }

/* ── 目录页（--toc） ── */
.doc-body { page-break-before: always; }
.toc-page h2.toc-title {
    font-size: 17pt;          /* 刻意避开 22/16/14/12，避免被书签脚本误判为标题 */
    font-weight: bold;
    text-align: center;
    border-bottom: 0.75pt solid #888;
    padding-bottom: 4pt;
    margin: 0 0 10pt 0;
    page-break-before: avoid;
    page-break-after: avoid;
}
ul.toc { list-style: none; padding: 0; margin: 0; }
ul.toc li {
    display: flex;
    align-items: baseline;
    margin: 1pt 0;
    font-size: 10pt;
    line-height: 1.4;
}
ul.toc li .t { flex: 0 1 auto; }
ul.toc li .dots {
    flex: 1 1 auto;
    min-width: 24px;
    margin: 0 6px;
    border-bottom: 1px dotted #b8b8b8;
    transform: translateY(-3px);
}
ul.toc li .p {
    flex: 0 0 auto;
    color: #444;
    font-variant-numeric: tabular-nums;
}
ul.toc li.lvl1 { font-size: 11pt; font-weight: bold; margin-top: 6pt; }
ul.toc li.lvl2 { font-weight: bold; }
ul.toc li.lvl3 { padding-left: 1.1em; }
ul.toc li.lvl4 { padding-left: 2.2em; font-size: 9pt; color: #666; }
ul.toc a { color: inherit; text-decoration: none; }
"""

# ── HTML 模板 ────────────────────────────────────────────────────────────────
HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>__TITLE__</title>
    <style>__CSS__</style>
</head>
<body>
__BODY__

<!-- KaTeX -->
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.css">
<script src="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/contrib/auto-render.min.js"></script>
<!-- Mermaid -->
<script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>

<script>
document.addEventListener('DOMContentLoaded', function() {
    // KaTeX 渲染
    if (typeof renderMathInElement !== 'undefined') {
        renderMathInElement(document.body, {
            delimiters: [
                {left: '$$', right: '$$', display: true},
                {left: '$', right: '$', display: false}
            ],
            throwOnError: false
        });
    }
    // Mermaid 渲染
    if (typeof mermaid !== 'undefined') {
        mermaid.initialize({
            startOnLoad: false,
            theme: 'default',
            // 图内文字固定 15px。默认 16px 在 PDF 里正好等于 h4（12pt→16.0），
            // 会让书签脚本把图里的节点文字误判成标题，导致大纲错位。
            themeVariables: { fontSize: '15px' }
        });
        mermaid.run();
    }
});
</script>
</body>
</html>
"""


# ── 转换函数 ────────────────────────────────────────────────────────────────

def preprocess_markdown(md_text):
    """确保独占一行的 **粗体** 标记后面有空行，使其成为独立段落。"""
    return re.sub(
        r'^(\*\*[^\n]+\*\*)\n(?!\n)',
        r'\1\n\n',
        md_text,
        flags=re.MULTILINE,
    )


# 围栏代码块（``` 或 ~~~），用于把代码块排除在数学保护之外
_FENCE_RE = re.compile(
    r'(^[ \t]*(?:```|~~~).*?^[ \t]*(?:```|~~~)[ \t]*$)',
    re.DOTALL | re.MULTILINE,
)


def protect_math(md_text):
    r"""把 $$...$$ 与 $...$ 数学环境替换为占位符，返回 (文本, 数学列表)。

    为什么需要：Python-Markdown 不认识 $$ 数学环境，会把公式里的
    `_` 当成斜体、`*` 当成粗体，导致公式被撕碎（例如
    `\mathcal{N}_i^{\text{tgt}}` 里的 `_i^..._l` 被配对成 <em>）。
    因此先把数学环境换成无特殊字符的占位符，转换完再原样还原。

    围栏代码块内的内容不处理，避免代码里的 $ 与正文配对。
    """
    store = []

    def repl(m):
        store.append(m.group(0))
        return f"@@MATH{len(store) - 1}@@"

    def protect_segment(seg):
        # 先块级 $$...$$（可跨行），再行内 $...$（不跨行、不跨 $）
        seg = re.sub(r'\$\$.+?\$\$', repl, seg, flags=re.DOTALL)
        seg = re.sub(r'(?<![\\$])\$(?!\$)[^\n$]+?\$(?!\$)', repl, seg)
        return seg

    out = []
    pos = 0
    for m in _FENCE_RE.finditer(md_text):
        out.append(protect_segment(md_text[pos:m.start()]))
        out.append(m.group(0))  # 代码块原样保留
        pos = m.end()
    out.append(protect_segment(md_text[pos:]))
    return "".join(out), store


def _escape_math(s):
    """对数学文本做 HTML 转义（& < >）。

    为什么需要：数学里的 `<`（如 `0<d\\le 2`）若原样写入 HTML，浏览器会在
    KaTeX 运行之前把它当成标签起始符解析掉（`<d\\le 2$` 被当作未知标签丢弃），
    导致 `$...$` 不配对、公式无法渲染，PDF 里残留原始 LaTeX。
    转义后浏览器渲染出正确的 `<`，KaTeX 读取 textContent 仍得到原始 LaTeX。
    """
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def restore_math(html, store):
    """把占位符还原为原始数学环境文本（对 & < > 做 HTML 转义）。"""
    for i, math_text in enumerate(store):
        html = html.replace(f"@@MATH{i}@@", _escape_math(math_text))
    return html


def md_to_html(md_text, with_ids=False):
    """Markdown → HTML，并将 mermaid 代码块转为 <pre class="mermaid">。

    with_ids=True 时额外启用 toc 扩展，给每个标题加上 id，
    供目录页的超链接（#id）使用。
    """
    # 先保护数学环境，避免 _ ^ * 等被 Markdown 当作标记解析
    md_text, math_store = protect_math(md_text)
    exts = ['fenced_code', 'tables', 'attr_list', 'def_list']
    if with_ids:
        exts.append('toc')
    md = markdown.Markdown(extensions=exts)
    html = md.convert(md_text)
    # 还原数学环境（必须在 mermaid / label 处理之前，保证后续正则看到真实内容）
    html = restore_math(html, math_store)
    # <pre><code class="language-mermaid">…</code></pre> → <pre class="mermaid">…</pre>
    html = re.sub(
        r'<pre><code class="language-mermaid">(.*?)</code></pre>',
        r'<pre class="mermaid">\1</pre>',
        html,
        flags=re.DOTALL,
    )
    # 整段只有粗体标签（可带结尾冒号）→ 加 class="label"，配合 CSS 放大为小标题。
    # 用 (?:(?!</p>).)*? 保证不跨越段落边界，避免把「标签：正文」误判为标签。
    # 结尾冒号必须一并放进 <strong> 内，否则 display:block 会把冒号挤到下一行。
    html = re.sub(
        r'<p><strong>((?:(?!</p>).)*?)</strong>([：:]?)</p>',
        r'<p class="label"><strong>\1\2</strong></p>',
        html,
        flags=re.DOTALL,
    )
    return html


def find_browser():
    """查找可用的浏览器（Edge 优先于 Chrome）。"""
    candidates = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ]
    for p in candidates:
        if os.path.exists(p):
            return p
    return None


def check_pdf_writable(path):
    """检查 PDF 是否可写（未被阅读器占用）。

    返回 None 表示可写；否则返回错误说明字符串。
    浏览器在文件被占用时只会打印一行 stderr 就退出，
    脚本若不预检就会误报“PDF 已保存”，因此这里提前拦截。
    """
    if not path.exists():
        return None
    try:
        with open(path, "r+b"):
            pass
    except PermissionError:
        return "文件正被其他程序占用（请关闭 PDF 阅读器后重试）"
    except OSError as e:
        return f"无法写入：{e}"
    return None


def render_pdf(browser, html_file, pdf_file):
    """把 HTML 渲染为 PDF，返回是否成功。

    含两道防线：写入前预检文件是否被阅读器占用；写入后比对 mtime，
    避免浏览器静默失败时误报成功。
    """
    # 预检：PDF 被阅读器占用时浏览器无法写入，提前报错避免“假成功”
    problem = check_pdf_writable(pdf_file)
    if problem:
        print(f"      错误：{pdf_file.name} {problem}")
        return False
    mtime_before = pdf_file.stat().st_mtime if pdf_file.exists() else None

    cmd = [
        browser,
        '--headless',
        '--disable-gpu',
        '--no-sandbox',
        '--disable-extensions',
        '--hide-scrollbars',
        '--no-pdf-header-footer',
        f'--print-to-pdf={pdf_file}',
        '--virtual-time-budget=180000',
        html_file.as_uri(),
    ]
    try:
        subprocess.run(cmd, check=True, timeout=600)
    except subprocess.CalledProcessError as e:
        print(f"      PDF 生成失败: {e}")
        return False
    except subprocess.TimeoutExpired:
        print("      PDF 生成超时（5 分钟）")
        return False

    if not pdf_file.exists():
        print("      错误：PDF 文件未生成")
        return False
    # 校验：浏览器写入失败时只会打印 stderr 就退出，文件时间戳不会变
    if mtime_before is not None and pdf_file.stat().st_mtime == mtime_before:
        print("      错误：PDF 未被更新（浏览器写入失败，文件可能仍被占用）")
        return False
    return True


def _escape_html(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def build_toc_html(items, offset, ids=None):
    """生成目录页 HTML。

    items:  [(level, title, page_index0)]，由 add_pdf_bookmarks.build_outline 产出
    offset: 目录页占用的页数（正文页码需整体后移这么多页）
    ids:    与 items 一一对应的标题 id；提供时目录项可点击跳转（仅 HTML 生效）
    """
    rows = []
    for idx, (level, title, page) in enumerate(items):
        text = _escape_html(title)
        if ids and idx < len(ids):
            text = f'<a href="#{_escape_html(ids[idx])}">{text}</a>'
        rows.append(
            f'<li class="lvl{min(max(level, 1), 4)}">'
            f'<span class="t">{text}</span>'
            f'<span class="dots"></span>'
            f'<span class="p">{page + 1 + offset}</span></li>'
        )
    return (
        '<div class="toc-page">\n'
        '<h2 class="toc-title">目录</h2>\n'
        '<ul class="toc">\n' + "\n".join(rows) + "\n</ul>\n"
        '</div>\n'
    )


def add_bookmarks(md_file, pdf_file):
    """调用 add_pdf_bookmarks.py 写入书签大纲，返回是否成功。"""
    bookmark_script = SCRIPT_DIR / "add_pdf_bookmarks.py"
    try:
        result = subprocess.run(
            [sys.executable, str(bookmark_script), str(md_file), str(pdf_file)],
            check=True,
            timeout=120,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        # 打印书签脚本输出
        if result.stdout:
            for line in result.stdout.strip().splitlines():
                print(f"      {line}")
        return True
    except subprocess.CalledProcessError as e:
        print("      书签添加失败（PDF 已生成，可手动添加）:")
        if e.stdout:
            for line in e.stdout.strip().splitlines()[:10]:
                print(f"      {line}")
        return False
    except subprocess.TimeoutExpired:
        print("      书签添加超时（PDF 已生成）")
        return False


def main():
    # 1. 读取 Markdown
    print(f"[1/4] 读取: {MD_FILE.name}")
    md_text = MD_FILE.read_text(encoding="utf-8")
    md_text = preprocess_markdown(md_text)

    # 2. 转换为 HTML
    print("[2/4] 转换 Markdown → HTML ...")
    html_body = md_to_html(md_text, with_ids=args.toc)
    # 从 Markdown 第一行 # 标题 提取文档标题
    title_match = re.search(r'^#\s+(.+?)\s*$', md_text, re.MULTILINE)
    doc_title = title_match.group(1) if title_match else STEM

    # 正文区块；--toc 时包一层 .doc-body，使其另起一页排在目录页之后
    body_section = (f'<div class="doc-body">\n{html_body}\n</div>'
                    if args.toc else html_body)

    def render_html(section):
        return (HTML_TEMPLATE
                .replace("__CSS__", CSS)
                .replace("__TITLE__", doc_title)
                .replace("__BODY__", section))

    # 3. 查找浏览器
    browser = find_browser()
    if not browser:
        print("错误：未找到 Edge 或 Chrome，请安装后重试。")
        sys.exit(1)

    # ── 默认路径：只生成正文 + 书签（行为与旧版一致） ──
    if not args.toc:
        full_html = render_html(body_section)
        HTML_FILE.write_text(full_html, encoding="utf-8")
        print(f"      HTML 已保存: {HTML_FILE.name} ({len(full_html) // 1024} KB)")

        print(f"[3/4] 生成 PDF（{Path(browser).name}，等待 Mermaid + KaTeX 渲染）...")
        if not render_pdf(browser, HTML_FILE, PDF_FILE):
            sys.exit(1)
        size_mb = PDF_FILE.stat().st_size / (1024 * 1024)
        print(f"      PDF 已保存: {PDF_FILE.name} ({size_mb:.1f} MB)")

        print("[4/4] 添加 PDF 书签目录 ...")
        if not add_bookmarks(MD_FILE, PDF_FILE):
            print(f"\n⚠️  PDF 已生成但书签未写入: {PDF_FILE}")
            sys.exit(1)
        print(f"\n✅ 完成！PDF: {PDF_FILE}")
        return

    # ── --toc：在正文前插入一页可视目录 ──
    body_html_file = ROOT / f"{STEM}.__body.html"
    body_pdf = ROOT / f"{STEM}.__body.pdf"
    toc_html_file = ROOT / f"{STEM}.__toc.html"
    toc_pdf = ROOT / f"{STEM}.__toc.pdf"
    temps = [body_html_file, body_pdf, toc_html_file, toc_pdf]

    try:
        # 3a. 先渲染"无目录"版正文，用于探测每个标题的真实页码
        print(f"[3/5] 渲染正文以探测标题页码（{Path(browser).name}）...")
        body_html_file.write_text(render_html(body_section), encoding="utf-8")
        if not render_pdf(browser, body_html_file, body_pdf):
            sys.exit(1)

        import add_pdf_bookmarks as apb
        md_headings = apb.parse_md_headings(str(MD_FILE))
        pdf_headings = apb.extract_pdf_headings(str(body_pdf))
        items = apb.build_outline(md_headings, pdf_headings)
        if not items:
            print("      错误：未从 PDF 中识别到任何标题，无法生成目录")
            sys.exit(1)
        body_pages = len(PdfReader(body_pdf).pages)
        print(f"      识别到 {len(items)} 个标题，正文 {body_pages} 页")

        # 提取标题 id（供目录项跳转）；数量对不上则不生成链接
        id_list = [m[1] for m in re.findall(r'<h([1-4]) id="([^"]+)">', html_body)]
        toc_ids = id_list if len(id_list) == len(items) else None

        # 3b. 渲染目录页；目录页数会影响正文页码，故迭代到收敛
        offset = 1
        toc_section = ""
        for _ in range(3):
            toc_section = build_toc_html(items, offset, toc_ids)
            toc_html_file.write_text(render_html(toc_section), encoding="utf-8")
            if not render_pdf(browser, toc_html_file, toc_pdf):
                sys.exit(1)
            n_toc = len(PdfReader(toc_pdf).pages)
            if n_toc == offset:
                break
            print(f"      目录占 {n_toc} 页，按 {n_toc} 页重新计算页码 ...")
            offset = n_toc
        else:
            print("      警告：目录页数未收敛，页码可能不准")

        # 3c. 合并「目录页 + 正文」为最终 PDF
        print("[4/5] 合并目录页与正文 ...")
        problem = check_pdf_writable(PDF_FILE)
        if problem:
            print(f"      错误：{PDF_FILE.name} {problem}")
            sys.exit(1)
        writer = PdfWriter()
        writer.append(PdfReader(toc_pdf))
        writer.append(PdfReader(body_pdf))
        buf = io.BytesIO()
        writer.write(buf)
        PDF_FILE.write_bytes(buf.getvalue())
        size_mb = PDF_FILE.stat().st_size / (1024 * 1024)
        print(f"      PDF 已保存: {PDF_FILE.name} ({size_mb:.1f} MB)"
              f"（目录 {offset} 页 + 正文 {body_pages} 页）")

        # 最终 HTML（目录 + 正文），便于在浏览器里阅读
        HTML_FILE.write_text(render_html(toc_section + body_section), encoding="utf-8")
        print(f"      HTML 已保存: {HTML_FILE.name}")

        # 5. 添加书签
        print("[5/5] 添加 PDF 书签目录 ...")
        if not add_bookmarks(MD_FILE, PDF_FILE):
            print(f"\n⚠️  PDF 已生成但书签未写入: {PDF_FILE}")
            sys.exit(1)
    finally:
        for t in temps:
            try:
                t.unlink()
            except OSError:
                pass

    print(f"\n✅ 完成！PDF: {PDF_FILE}")


if __name__ == "__main__":
    main()
