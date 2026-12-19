"""Add permanent light-yellow emphasis to exact, unique PDF text selections."""
import argparse
import json
import itertools
from pathlib import Path
import pymupdf as pdf


def rectangles(page, phrases):
    chars = [(i, c) for i, line in enumerate(
        line for b in page.get_text("rawdict", flags=0)["blocks"] for line in b["lines"]
    ) for span in line["spans"] for c in span["chars"] if not c["c"].isspace()]
    text = "".join(c["c"] for _, c in chars)
    used = set()
    for phrase in phrases:
        key = "".join(phrase.split())
        a = text.find(key)
        if not key or a < 0 or text.find(key, a+1) >= 0:
            raise ValueError(f"第 {page.number+1} 页找不到唯一匹配，请核对原文或补足上下文：{phrase}")
        b = a + len(key)
        if used.intersection(range(a,b)):
            raise ValueError("选句重叠，请合并或删去重复部分")
        used.update(range(a,b))
        last = None
        for _, group in itertools.groupby(chars[a:b], key=lambda v:v[0]):
            boxes = [pdf.Rect(c["bbox"]) for _, c in group]
            r = pdf.Rect(boxes[0])
            for box in boxes[1:]:
                if box.x0-r.x1 > 1.6*r.height:
                    raise ValueError("选句跨越空白，请按栏拆分")
                r |= box
            if last and (r.y0 < last.y0 or r.y0-last.y0 > 2.5*last.height):
                raise ValueError("选句跨栏或跨段，请分成独立短句")
            last = r
            yield r & page.rect


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for key in ("source","selections","output"):
        ap.add_argument(key,type=Path)
    args = ap.parse_args()
    if args.output.exists():
        ap.error("请选择新的输出路径，避免覆盖原稿")
    data = json.loads(args.selections.read_text(encoding="utf-8"))
    if not isinstance(data,dict) or not data:
        ap.error("需要非空的页码与句子列表映射")
    with pdf.open(args.source) as doc:
        for k, phrases in data.items():
            if not k.isdecimal() or not 1 <= int(k) <= len(doc) or str(int(k)) != k:
                ap.error(f"无效页序 {k}")
            if not isinstance(phrases,list) or not phrases or not all(isinstance(q,str) for q in phrases):
                ap.error("各页选句应为非空字符串列表")
            page = doc[int(k)-1]
            if page.rotation:
                ap.error("请先处理旋转页面或在源稿内标记")
            overlay = pdf.open()
            layer = overlay.new_page(width=page.rect.width,height=page.rect.height)
            for r in rectangles(page, phrases):
                layer.draw_rect(r,color=None,fill=(1,.82,.14),width=0,fill_opacity=.47)
            resources = overlay.xref_get_key(layer.xref,"Resources")
            if resources[0] == "xref":
                root,path=int(resources[1].split()[0]),"ExtGState"
            else:
                root,path=layer.xref,"Resources/ExtGState"
            keys=overlay.xref_get_key(root,path)[1]
            import re
            names=re.findall(r"/(fitzca\w+)\s*<<",keys)
            if not names:
                raise RuntimeError("当前 PyMuPDF 未提供透明度资源，请在源稿内标记")
            for name in names:
                overlay.xref_set_key(root,path+"/"+name+"/BM","/Multiply")
            page.show_pdf_page(page.rect,overlay,0)
            overlay.close()
        doc.save(args.output,deflate=True,garbage=3)
    print(f"{len(data)} 页，{sum(map(len,data.values()))} 处。请渲染复核。")


if __name__ == "__main__":
    main()
