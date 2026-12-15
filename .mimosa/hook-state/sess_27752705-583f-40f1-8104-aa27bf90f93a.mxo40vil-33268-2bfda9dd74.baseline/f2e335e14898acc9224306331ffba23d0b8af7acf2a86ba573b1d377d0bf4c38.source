# -*- coding: utf-8 -*-
"""临时脚本：渲染若干页为 PNG 并检查 mermaid 是否渲染（用完即删）。"""
import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from pypdf import PdfReader
import pypdfium2 as pdfium

pdf = sys.argv[1]
r = PdfReader(pdf)
p3 = r.pages[3].extract_text()
print("第 4 页是否残留 mermaid 源码:", "flowchart" in p3 or "graph TD" in p3)

doc = pdfium.PdfDocument(pdf)
for pno in (0, 1, 3):
    page = doc[pno]
    page.render(scale=1.5).to_pil().save(f"_page{pno + 1}.png")
    print("saved", f"_page{pno + 1}.png")