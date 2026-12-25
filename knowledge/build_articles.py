"""Генератор статей S-Hub. Python 3, без внешних зависимостей."""
import json, html, re
from pathlib import Path
from urllib.parse import urlparse
import argparse

def esc(s):
    return html.escape(s, quote=True)

def render(a, body):
    title=esc(body["title"])
    paragraphs="".join("<p>"+esc(p)+"</p>" for p in body["paragraphs"])
    source=esc(a["source_url"])
    return f'''<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} — S-Hub</title><style>body{{font:18px/1.65 system-ui,sans-serif;color:#233c49;background:#f3f6f7;margin:0}}main{{max-width:760px;margin:auto;padding:24px}}article{{background:white;padding:clamp(16px,4vw,36px);border-radius:12px}}a{{color:#365563}}h1{{line-height:1.2}}</style></head><body><main><nav><a href="../../index.html">База знаний</a></nav><article><h1>{title}</h1>{paragraphs}<footer><a href="{source}">Первоначальная публикация в Дзене</a></footer></article></main></body></html>'''

def build(manifest, output):
    data=json.loads(manifest.read_text(encoding="utf-8"))
    ready=[]; seen=set()
    for a in data["articles"]:
        slug=a["slug"]
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*",slug) or slug in seen:
            raise ValueError("Invalid or duplicate slug: "+slug)
        seen.add(slug)
        if a.get("publish") is not True: continue
        if a.get("body_reviewed") is not True: raise ValueError("Unreviewed article: "+slug)
        url=urlparse(a.get("source_url") or "")
        if url.scheme!="https" or url.hostname not in {"dzen.ru","www.dzen.ru"}: raise ValueError("Invalid source URL: "+slug)
        body=json.loads((manifest.parent/"sources"/(slug+".json")).read_text(encoding="utf-8"))
        if body.get("registry_id")!=a["registry_id"] or not isinstance(body.get("title"),str) or not body["title"].strip() or not isinstance(body.get("paragraphs"),list) or not body["paragraphs"] or not all(isinstance(p,str) and p.strip() for p in body["paragraphs"]):
            raise ValueError("Invalid article body: "+slug)
        ready.append((slug,render(a,body)))
    if output.exists(): raise ValueError("Output must be a new directory")
    output.mkdir(parents=True)
    for slug,page in ready:
        target=output/slug/"index.html"; target.parent.mkdir(); target.write_text(page,encoding="utf-8")
    return len(ready)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("manifest",type=Path);p.add_argument("output",type=Path)
    args=p.parse_args();print("Generated:",build(args.manifest,args.output))
