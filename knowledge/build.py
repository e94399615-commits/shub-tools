"""Сборка проверенных статей. Python 3, без внешних зависимостей."""
import json, html, re
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
def esc(s): return html.escape(str(s), quote=True)
def build(root=ROOT):
    manifest=json.loads((root/"cycle-01.json").read_text(encoding="utf-8"))
    pages={}
    seen=set()
    for a in manifest["articles"]:
        slug=a["slug"]
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*",slug) or slug in seen:
            raise ValueError("Некорректный или повторный адрес")
        seen.add(slug)
        if a["publish"] is not True: continue
        if a["body_reviewed"] is not True: raise ValueError("Текст не проверен: "+slug)
        src=json.loads((root/"originals"/(slug+".json")).read_text(encoding="utf-8"))
        if src["registry_id"] != a["registry_id"]: raise ValueError("Несовпадение ID")
        title=src["title"]
        paragraphs=src["paragraphs"]
        if not isinstance(title,str) or not title.strip() or not isinstance(paragraphs,list) or not paragraphs or not all(isinstance(p,str) and p.strip() for p in paragraphs):
            raise ValueError("Пустой или некорректный оригинал")
        url=a.get("source_url")
        if url and (urlsplit(url).scheme!="https" or urlsplit(url).hostname!="dzen.ru"):
            raise ValueError("Некорректный источник")
        body="".join("<p>"+esc(p)+"</p>" for p in paragraphs)
        source=('<p><a href="'+esc(url)+'">Первоначальная публикация в Дзене</a></p>') if url else ""
        pages[slug]=(title,body+source)
    out=root/"generated"
    out.mkdir(exist_ok=True)
    def page(title,body):
        return '<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>'+esc(title)+' — S-Hub</title><style>body{font:18px/1.65 system-ui;color:#233c49;background:#f3f6f7;margin:0}main{max-width:780px;margin:auto;padding:24px}a{color:#365563}article{background:white;padding:24px;border-radius:12px}h1{line-height:1.2}</style></head><body><main>'+body+'</main></body></html>'
    for slug,(title,body) in pages.items():
        related="".join('<li><a href="'+s+'.html">'+esc(t)+'</a></li>' for s,(t,_) in pages.items() if s!=slug)
        (out/(slug+".html")).write_text(page(title,'<nav><a href="index.html">База знаний</a></nav><article><h1>'+esc(title)+'</h1>'+body+'</article><h2>Связанные материалы цикла</h2><ul>'+related+'</ul>'),encoding="utf-8")
    links="".join('<li><a href="'+s+'.html">'+esc(t)+'</a></li>' for s,(t,_) in pages.items())
    (out/"index.html").write_text(page("База знаний",'<h1>База знаний</h1><p>Проверенные материалы цикла.</p><ul>'+links+'</ul>'),encoding="utf-8")
    for p in out.glob("*.html"):
        if p.name!="index.html" and p.stem not in pages: p.unlink()
    return len(pages)

if __name__=="__main__":
    print("Собрано статей:",build())
