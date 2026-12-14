# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 仓库性质

这不是一个可运行的软件项目，而是**中文技术笔记仓库**：每篇文档是一个主题（颜色空间、描述子、CNN/Transformer、JPEG、形态学、机器学习、图割、深度学习论文、Claude Code 手册），每篇对应**三个同名文件**：

- `<name>.md` —— 唯一的手写源文件（内容改动只改这里）
- `<name>.html` —— 由 `md_to_pdf.py` 生成
- `<name>.pdf` —— 由 `md_to_pdf.py` 生成，必须带书签

三个文件**全部入库**（51 个 tracked 文件），所以改完 MD 后要重新生成 HTML/PDF 并一起提交。

## 常用命令

```bash
pip install pypdf markdown          # HTML/PDF 依赖；校验脚本书签还需 pypdfium2
python scripts/md_to_pdf.py <name>.md          # MD → HTML → PDF，并自动写书签
python scripts/md_to_pdf.py <name>.md --toc    # 额外插入一页可视目录（带真实页码）
python scripts/add_pdf_bookmarks.py <name>.md <name>.pdf --dry   # 只预览书签，不写入
python scripts/add_all_bookmarks.py --dry      # 批量预览所有 MD/PDF 对

# 针对 deep-learning-papers-principles.md 的两个内容校验脚本（路径写死，仅此文件）
python scripts/validate_mermaid.py
python scripts/check_diagram_coverage.py
```

- `md_to_pdf.py` 不带参数时处理 `deep-learning-papers-principles.md`。
- HTML/PDF 渲染依赖本机 Edge/Chrome headless；公式（KaTeX）与图表（Mermaid）走 CDN，首次生成需联网。
- 写入前会检测 PDF 是否被阅读器占用，生成后以非零退出码报告失败。
- 标题字号约定 `h1=36 h2=28 h3=24 h4=20` 在两处硬编码：`md_to_pdf.py` 的 CSS 与 `add_pdf_bookmarks.py` 的 `SIZE_TO_LEVEL`。改其一必须同步另一处，否则书签层级会错。
- Windows 控制台默认 GBK；`add_bookmarks_from_contents.py` 处理含生僻字的标题时需先 `[Console]::OutputEncoding=[Text.Encoding]::UTF8`。

## 示例 Agent：`simple-cad-agent/`

仓库里封装了一个**可整体拷贝的示例 Agent**——`simple-cad-agent/`，它是
`agent-customization-and-cad-agent.md` 第 3 章「实战：做一个 CAD Agent」的可运行落地实现，
用六种机制（记忆文件 / Command / Skill / Agent / Hook / MCP）驱动 AutoCAD 无头出图。

- **它不属于图像处理主线**，也不是本仓库当前生效的配置：`.claude/` 只在
  `simple-cad-agent/` 内部，本仓库根目录没有这些文件，写笔记的流程与它无关。
- 它同时是一个可安装的 Claude Code 插件：根目录 `.claude-plugin/marketplace.json` 是市场清单，
  `simple-cad-agent/.claude-plugin/plugin.json` 是插件清单。改这两个文件后跑
  `claude plugin validate .` 与 `claude plugin validate simple-cad-agent`。
- 要跑它，可以装插件，也可以把 `simple-cad-agent/` 作为工作目录打开；安装地址、用法、目录结构、路径约定见
  [simple-cad-agent/README.md](simple-cad-agent/README.md) 与 [simple-cad-agent/CLAUDE.md](simple-cad-agent/CLAUDE.md)。
- 改 dwg 只能通过 `simple-cad-agent/scripts/cad/cad_tool.py` 这一条通路，不要手写 `.scr`、
  不要直连 `accoreconsole`。
- `.claude/settings.json` 里的 Hook 命令是绝对路径，拷贝到别处必须同步修改。
- 改工具后跑一遍自检：`cd simple-cad-agent; python scripts/cad/selfcheck.py`。

## 脚本职责划分

| 脚本 | 职责 |
|---|---|
| `md_to_pdf.py` | 主编译入口。Markdown → HTML（内联 CSS、KaTeX、Mermaid）→ headless Chrome/Edge 打印 → 调用 `add_pdf_bookmarks.py`。会 import 后者的标题解析逻辑。 |
| `add_pdf_bookmarks.py` | 针对**自定义生成的笔记**：从同名 MD 解析 1–4 级标题，再按 PDF 字号识别标题行，两者对齐后写 outline。原地更新（`.tmp` 后替换）。 |
| `add_bookmarks_from_contents.py` | 针对**真正的电子书**（如 `嵌入式視覺03-JPEG演算法實作.pdf`）：解析印刷 Contents 页 + 印刷页码，加上 `--offset` 换算物理页。笔记不使用此脚本。 |
| `add_all_bookmarks.py` | 扫描根目录所有 MD/PDF 同名对，批量调用 `add_pdf_bookmarks.py`。 |
| `_verify_render.py` / `_verify_toc.py` | 临时校验脚本（注释标注"用完即删"）：前者用 pypdfium2 渲染页面检查 Mermaid 是否渲染；后者打印前两页文本与全部书签页码。 |

## 写作约定（从现有文档归纳）

- 全文中文；标题层级用 `#` ~ `####`，`##` 常作「目录 / 正文大节 / 速查表 / 结论」。
- 公式用 `$...$` / `$$...$$`（KaTeX）；**每个公式后的符号都要逐项解释**。
- 结构图用 ```` ```mermaid ```` 代码块，PDF 中渲染为图。
- 需要比较的关系优先用 Markdown 表格。
- 归档顺序：新增文档后要同步更新 `README.md` 的「文档目录」表格。
- `deep-learning-papers-principles.md` 额外约定：每篇论文的「核心思想」段落后紧跟一张 Mermaid 架构图（`check_diagram_coverage.py` 会检查这一点），并维护按年份 / 按技术脉络的双索引。
- `claude-code-usage-guide.md` 是工具类手册，与图像处理主题无关，但同样遵循 MD → HTML/PDF 流程。

## 提交风格

提交信息以中文为主，可按 `docs:` / `fix(pdf):` 前缀分类，也可用描述性句子。示例：
`docs: 新增图割与谱聚类详解文档`、`fix(pdf): 修复数学公式含 < > & 时无法渲染的问题`。

## 其他

- `论文总览.xlsx` 是 `deep-learning-papers-principles.md` 的原始数据来源，改论文清单时以它为准。
- `scripts/__pycache__/` 已在 `.gitignore` 中忽略；`*.pdf.tmp` 同样忽略。
