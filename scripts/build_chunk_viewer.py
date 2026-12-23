#!/usr/bin/env python3
"""Build one offline HTML file for reading color-separated legal chunks."""

import hashlib
import json
from datetime import datetime
from pathlib import Path
from urllib.parse import quote
from zoneinfo import ZoneInfo


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUTPUT = DATA / "review/chunk_color_viewer.html"


def rows(path):
    return [json.loads(line) for line in path.open(encoding="utf-8") if line.strip()]


def main():
    paths = sorted((DATA / "interim/chunks_by_document").glob("*.jsonl"))
    documents = {row["document_id"]: row for row in rows(DATA / "processed/documents.jsonl")}
    files = {row["file_id"]: row for row in rows(DATA / "manifests/files.jsonl")}
    accepted = {row["chunk_id"] for row in rows(DATA / "processed/chunks_legal.jsonl")}
    chunks = []
    digest = hashlib.sha256()
    for path in paths:
        digest.update(path.read_bytes())
        for row in rows(path):
            links = []
            seen = set()
            for span in row["source_spans"]:
                key = span["file_id"], span["page_number"]
                if key in seen:
                    continue
                seen.add(key)
                source = files[span["file_id"]]
                relative = Path(source["raw_relative_path"]).relative_to(DATA.name)
                url = "../" + quote(str(relative), safe="/")
                if span["page_number_basis"] == "pdf_physical":
                    url += f"#page={span['page_number']}"
                label = (f"{source['original_filename']} · trang {span['page_number']}"
                         if span["page_number_basis"] == "pdf_physical"
                         else f"{source['original_filename']} · DOC không phân trang")
                links.append({"label": label,
                              "url": url})
            chunks.append({
                "id": row["chunk_id"], "doc": row["document_id"],
                "number": row.get("document_number"), "article": row.get("article_number"),
                "article_title": row.get("article_title"),
                "clause": row.get("clause"), "type": row["chunk_type"],
                "status": "accepted" if row["chunk_id"] in accepted else "needs_review",
                "reason": row.get("review_reason"), "text": row["text"], "sources": links,
            })
    digest.update((DATA / "processed/chunks_legal.jsonl").read_bytes())
    if len(chunks) != 6405 or len({row["id"] for row in chunks}) != len(chunks):
        raise ValueError("Unexpected candidate chunk count or duplicate IDs")
    if accepted - {row["id"] for row in chunks}:
        raise ValueError("Accepted chunk has no candidate")
    labels = {key: f"{value.get('document_number') or key} · {key}"
              for key, value in documents.items()}
    payload = json.dumps({"chunks": chunks, "labels": labels}, ensure_ascii=False,
                         separators=(",", ":")).replace("<", "\\u003c")
    html = TEMPLATE.replace("__PAYLOAD__", payload)
    html = html.replace("__BUILD__", datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).strftime("%d/%m/%Y %H:%M"))
    html = html.replace("__DIGEST__", digest.hexdigest()[:16])
    temporary = OUTPUT.with_suffix(".html.tmp")
    temporary.write_text(html, encoding="utf-8")
    temporary.replace(OUTPUT)
    print(f"Wrote {OUTPUT}: {len(chunks)} chunks, {len(accepted)} accepted, {OUTPUT.stat().st_size:,} bytes")


TEMPLATE = r'''<!doctype html>
<html lang="vi">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Đọc chunk văn bản pháp luật</title>
<style>
:root{font:16px/1.55 system-ui,sans-serif;color:#1b2630;background:#f7f8fa}
*{box-sizing:border-box}body{margin:0}header{background:#fff;border-bottom:1px solid #d9e0e6;padding:20px max(20px,calc((100vw - 1100px)/2))}
h1{font-size:1.6rem;margin:0 0 4px}p{margin:4px 0}.sub{color:#526272;font-size:.92rem}
.controls{position:sticky;top:0;z-index:2;background:#fff;border-bottom:1px solid #d9e0e6;padding:12px max(20px,calc((100vw - 1100px)/2));display:flex;flex-wrap:wrap;gap:10px;align-items:end}
label{font-size:.82rem;font-weight:650;display:grid;gap:3px}select,input{font:inherit;border:1px solid #aab8c4;border-radius:7px;padding:7px 9px;background:#fff;max-width:100%}
#doc{min-width:260px;max-width:390px}#query{min-width:230px;flex:1}main{max-width:1100px;margin:auto;padding:18px 20px 36px}
.summary{color:#435467;margin:0 0 14px}.card{border:1px solid #d9e0e6;border-left:7px solid var(--accent);border-radius:10px;background:var(--tint);margin:0 0 15px;padding:16px 18px;box-shadow:0 2px 7px #1625350d}
.tone0{--accent:#b14b6b;--tint:#fff3f6}.tone1{--accent:#4579ba;--tint:#f1f7ff}.tone2{--accent:#43876b;--tint:#f0faf4}.tone3{--accent:#ab742d;--tint:#fff8ed}
.tone4{--accent:#865bb7;--tint:#f8f3ff}.tone5{--accent:#267f92;--tint:#effaff}.tone6{--accent:#a05445;--tint:#fff4ef}.tone7{--accent:#71892f;--tint:#f8faed}
.card h2{font-size:1rem;margin:0;overflow-wrap:anywhere}.meta{color:#4b5967;font-size:.88rem;margin:5px 0 10px;display:flex;flex-wrap:wrap;gap:6px 12px}.badge{font-weight:700;border-radius:5px;padding:1px 6px;background:#fff;border:1px solid #c9d2da}
.accepted{color:#17683b;border-color:#80b895}.pending{color:#71531a;border-color:#d0b46d}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:15px/1.7 ui-monospace,SFMono-Regular,Consolas,monospace;margin:0}
.sources{margin-top:12px;font-size:.86rem}.sources a{color:#164c87;margin-right:14px}.pager{display:flex;gap:10px;align-items:center;justify-content:center;margin:22px 0}button{font:inherit;border:1px solid #8da0b1;border-radius:6px;background:#fff;padding:7px 12px;cursor:pointer}button:disabled{opacity:.45;cursor:default}
@media(max-width:650px){.controls{position:static}#doc,#query{min-width:100%;max-width:100%}.card{padding:12px}}
</style>
<header><h1>Đọc chunk văn bản pháp luật</h1><p class="sub">Màu nền phân biệt các chunk liền nhau; màu không biểu thị hiệu lực pháp lý. Dùng bộ lọc để đọc từng văn bản.</p><p class="sub">Tạo lúc __BUILD__ · bản dữ liệu __DIGEST__ · mở trực tiếp, không cần mạng.</p></header>
<div class="controls">
<label>Văn bản<select id="doc"></select></label>
<label>Tình trạng<select id="status"><option value="">Tất cả</option><option value="accepted">Accepted</option><option value="needs_review">Chờ duyệt</option></select></label>
<label>Loại chunk<select id="type"><option value="">Tất cả</option><option value="article_candidate">Điều</option><option value="article_intro">Dẫn nhập</option><option value="clause_candidate">Khoản</option></select></label>
<label id="query">Tìm ID hoặc nội dung<input id="search" type="search" placeholder="Điều, số hiệu, từ khóa..."></label>
</div>
<main><p class="summary" id="summary"></p><div id="cards"></div><div class="pager"><button id="prev">Trang trước</button><span id="page"></span><button id="next">Trang sau</button></div></main>
<script id="chunk-data" type="application/json">__PAYLOAD__</script>
<script>
const {chunks,labels}=JSON.parse(document.getElementById('chunk-data').textContent);
const doc=document.getElementById('doc'), status=document.getElementById('status'), type=document.getElementById('type'), search=document.getElementById('search');
const cards=document.getElementById('cards'), summary=document.getElementById('summary'), pageLabel=document.getElementById('page');
const prev=document.getElementById('prev'), next=document.getElementById('next');
const PAGE_SIZE=50; let page=0, matched=[];
function option(value,label){const node=document.createElement('option');node.value=value;node.textContent=label;return node}
doc.append(option('','Tất cả văn bản'));
for(const key of Object.keys(labels).sort())doc.append(option(key,labels[key]));
doc.value='resolution_254_2025';
function filter(){
 const term=search.value.trim().toLocaleLowerCase('vi');
 matched=chunks.filter(c=>(!doc.value||c.doc===doc.value)&&(!status.value||c.status===status.value)&&(!type.value||c.type===type.value)&&(!term||(c.id+' '+c.text).toLocaleLowerCase('vi').includes(term)));
 page=0;render();
}
function render(){
 const pages=Math.max(1,Math.ceil(matched.length/PAGE_SIZE));page=Math.max(0,Math.min(page,pages-1));
 summary.textContent=`${matched.length.toLocaleString('vi-VN')} / ${chunks.length.toLocaleString('vi-VN')} chunk · ${chunks.filter(c=>c.status==='accepted').length} accepted toàn bộ`;
 pageLabel.textContent=`Trang ${page+1} / ${pages}`;prev.disabled=page===0;next.disabled=page>=pages-1;
 const shown=matched.slice(page*PAGE_SIZE,(page+1)*PAGE_SIZE);
 cards.replaceChildren(...shown.map((c,i)=>{
  const article=document.createElement('article');article.className='card tone'+(i%8);
  const title=document.createElement('h2');title.textContent=c.id;article.append(title);
  const meta=document.createElement('div');meta.className='meta';
  const location=document.createElement('span');location.textContent=[c.number||c.doc,c.article?'Điều '+c.article:'',c.article_title,c.clause?'Khoản '+c.clause:'',c.type].filter(Boolean).join(' · ');meta.append(location);
  const badge=document.createElement('span');badge.className='badge '+(c.status==='accepted'?'accepted':'pending');badge.textContent=c.status==='accepted'?'Accepted':'Chờ duyệt';meta.append(badge);
  if(c.reason){const reason=document.createElement('span');reason.textContent='Cờ: '+c.reason;meta.append(reason)}
  article.append(meta);
  const body=document.createElement('pre');body.textContent=c.text;article.append(body);
  const sources=document.createElement('div');sources.className='sources';
  for(const source of c.sources){const link=document.createElement('a');link.href=source.url;link.textContent=source.label;link.target='_blank';link.rel='noopener';sources.append(link)}
  article.append(sources);return article;
 }));
}
for(const element of [doc,status,type])element.addEventListener('change',filter);
let timer;search.addEventListener('input',()=>{clearTimeout(timer);timer=setTimeout(filter,180)});
prev.addEventListener('click',()=>{page--;render();window.scrollTo(0,0)});
next.addEventListener('click',()=>{page++;render();window.scrollTo(0,0)});
filter();
</script>
</html>
'''


if __name__ == "__main__":
    main()
