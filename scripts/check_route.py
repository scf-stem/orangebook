"""Check PDF page limit, route links and optional prior document. Use 1-based physical pages."""
import argparse, json
from pathlib import Path
import pymupdf as pdf

def measure(file):
    with pdf.open(file) as d:
        return dict(pages=len(d), characters=sum(len(''.join(p.get_text().split())) for p in d))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('pdf',type=Path)
    p.add_argument('route',type=int,nargs='+')
    p.add_argument('--before',type=Path)
    p.add_argument('--limit',type=int)
    a=p.parse_args()
    result=measure(a.pdf)
    if a.before:
        result['before']=measure(a.before)
    errors=[]
    limit=a.limit or result.get('before',{}).get('pages')
    if limit and result['pages']>limit:
        errors.append('超出页数预算')
    with pdf.open(a.pdf) as d:
        links={}
        for i,page in enumerate(d,1):
            links[i]=[l.get('page',-1)+1 for l in page.get_links() if l['kind']==pdf.LINK_GOTO]
            if any(not 1<=x<=len(d) for x in links[i]):
                errors.append(f'第 {i} 页跳转越界')
        if any(k not in links for k in a.route):
            errors.append('路线中有无效页码')
        for u,v in zip(a.route,a.route[1:]):
            if v not in links.get(u,[]):
                errors.append(f'找不到 {u} 到 {v} 的直接跳转')
        result.update(route=a.route,internal_links=sum(map(len,links.values())),errors=errors)
    print(json.dumps(result,ensure_ascii=False))
    if errors:
        raise SystemExit(1)

if __name__=='__main__':
    main()
