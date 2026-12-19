"""Render all pages for review and inventory link targets. Requires PyMuPDF."""
import argparse
import json
from pathlib import Path
import pymupdf as pdf


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file",type=Path)
    ap.add_argument("folder",type=Path)
    args=ap.parse_args()
    args.folder.mkdir(parents=True,exist_ok=True)
    if any(args.folder.iterdir()):
        ap.error("请用空目录，避免混入旧预览")
    pages=[]
    with pdf.open(args.file) as doc:
        toc=doc.get_toc()
        for p in doc:
            n=p.number+1
            warnings=[]
            if not p.get_text().strip():
                warnings.append("未提取文字，检查是否为纯图页")
            targets=[]
            for link in p.get_links():
                if link["kind"]==pdf.LINK_GOTO:
                    target=link.get("page",-1)+1
                    targets.append(target)
                    if not 1<=target<=len(doc):
                        warnings.append("跳转页越界")
                elif link["kind"] in (pdf.LINK_NAMED,pdf.LINK_NONE):
                    warnings.append("请人工核对命名目标或未解析链接")
            area=p.rect + (-1,-1,1,1)
            for span in p.get_texttrace():
                if not area.contains(pdf.Rect(span["bbox"])*p.rotation_matrix):
                    warnings.append("文字可能超出页面")
                    break
            p.get_pixmap(matrix=pdf.Matrix(2,2)).save(str(args.folder/f"{n:03}.png"))
            pages.append(dict(page=n,targets=targets,warnings=warnings))
        report=dict(pages=pages,bookmarks=toc,invalid_bookmarks=[e for e in toc if not 1<=e[2]<=len(doc)])
        (args.folder/"audit.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(len(pages),"页",sum(len(p['targets']) for p in pages),"条页内跳转",sum(bool(p['warnings']) for p in pages),"页需关注。请对照渲染图检查内容。")


if __name__=="__main__":
    main()
