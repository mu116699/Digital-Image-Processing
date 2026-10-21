# -*- coding: utf-8 -*-
"""临时脚本：验证 PDF 目录页内容与书签页码（用完即删）。"""
import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from pypdf import PdfReader

pdf = sys.argv[1]
r = PdfReader(pdf)
print("总页数:", len(r.pages))

for i in (0, 1):
    if i < len(r.pages):
        print(f"\n===== 第 {i + 1} 页文本 =====")
        print(r.pages[i].extract_text())

items = []


def walk(objs):
    for o in objs:
        if isinstance(o, list):
            walk(o)
        else:
            items.append(o)


walk(r.outline)
print(f"\n===== 书签 {len(items)} 项 =====")
for it in items:
    print(f"p{r.get_destination_page_number(it) + 1:>3}  {it.title}")