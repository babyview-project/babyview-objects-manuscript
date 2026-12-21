#!/usr/bin/env python3
"""Step 3: a local page for a person to check, by eye, every crop that passed the automated screens.

Writes OUT/review/index.html (PRIVATE; crops are read from OUT/full). Serve it on this machine only:
  bash serve_review.sh            # binds 127.0.0.1; prints the ssh tunnel command
On the page, click a crop to reject it (red outline), type your name, and press "Download decisions". Save the file
as OUT/review_decisions.json. build_public_crops.py publishes only crops approved there, and refuses to run if any
screened crop has no decision.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

OUT = Path("<repo>/qwen_explorer_public")

PAGE = """<!doctype html><html><head><meta charset="utf-8"><title>Public explorer: crop review</title>
<meta name="robots" content="noindex,nofollow">
<style>
body{font:14px system-ui,sans-serif;margin:0;background:#f6f6f4;color:#222}
header{position:sticky;top:0;background:#fff;border-bottom:1px solid #ddd;padding:10px 16px;z-index:2}
h2{font-size:15px;margin:18px 16px 6px}
.grid{display:flex;flex-wrap:wrap;gap:6px;padding:0 16px}
.c{width:150px;cursor:pointer;border:3px solid transparent;background:#fff}
.c img{width:150px;height:150px;object-fit:contain;background:#eee;display:block}
.c span{font-size:11px;color:#666;padding:2px 4px;display:block}
.c.rej{border-color:#d33;opacity:.55}
.rule{max-width:900px;color:#444}
</style></head><body>
<header><b>Crop review for the public explorer</b> &mdash; <span id="n"></span>
&nbsp; Reviewer: <input id="who" placeholder="your name">
<button onclick="dl()">Download decisions</button>
<div class="rule">Reject (click) any crop that shows <b>any</b> part of a person (hands, feet, skin, hair, clothing being
worn), a face (including in photos, on screens, on dolls), a reflection, readable personal text (names, addresses,
mail, documents, labels), anything private or intimate, or anything you are unsure about. When in doubt, reject.<br>Also reject a crop that does not show its category (most crops were not crowd-rated) or is too blurry to recognize.</div>
</header><div id="main"></div>
<script>
const ITEMS=__ITEMS__; const KEY='bvx_review_v1';
const st=JSON.parse(localStorage.getItem(KEY)||'{"rej":[],"seen":{},"who":""}');
const rej=new Set(st.rej), seen=st.seen||{};          // seen: category -> crop ids on the page when it was ticked
const ids=c=>ITEMS.filter(i=>i.category===c).map(i=>i.item_id);
const isDone=c=>!!seen[c]&&ids(c).every(x=>seen[c].includes(x));   // new crops in a ticked category untick it
const done={has:isDone,get size(){return [...new Set(ITEMS.map(i=>i.category))].filter(isDone).length;}};
const save=()=>localStorage.setItem(KEY,JSON.stringify({rej:[...rej],seen,who:document.getElementById('who').value}));
const main=document.getElementById('main'); let cur=null, grid=null;
for(const it of ITEMS){ if(it.category!==cur){cur=it.category;
  const h=document.createElement('h2');const cat=cur;h.innerHTML=`${cat} <label style="font-size:13px;font-weight:400"><input type="checkbox" ${done.has(cat)?'checked':''}> category reviewed</label>`;
  h.querySelector('input').onchange=e=>{e.target.checked?(seen[cat]=ids(cat)):delete seen[cat];save();upd();};main.appendChild(h);
  grid=document.createElement('div');grid.className='grid';main.appendChild(grid);}
  const d=document.createElement('div');d.className='c';
  if(rej.has(it.item_id))d.classList.add('rej');
  d.innerHTML=`<img loading="lazy" src="full/${it.item_id}.jpg"><span>${it.item_id} &middot; ${it.qwen_format}</span>`;
  d.onclick=()=>{rej.has(it.item_id)?rej.delete(it.item_id):rej.add(it.item_id);d.classList.toggle('rej');save();upd();};
  grid.appendChild(d);}
const NC=new Set(ITEMS.map(i=>i.category)).size;
function upd(){document.getElementById('n').textContent=`${ITEMS.length} crops, ${rej.size} rejected; ${done.size} of ${NC} categories marked reviewed (saved in this browser)`;}
document.getElementById('who').value=st.who||'';document.getElementById('who').oninput=save;upd();
function dl(){const who=document.getElementById('who').value.trim(); if(!who){alert('Type your name first');return;}
  const out={reviewer:who,date:new Date().toISOString(),
    decisions:Object.fromEntries(ITEMS.map(i=>[i.item_id,rej.has(i.item_id)?'reject':(done.has(i.category)?'approve':'unreviewed')]))};
  const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(out,null,1)],{type:'application/json'}));
  a.download='review_decisions.json';a.click();}
</script></body></html>"""


def main():
    s = pd.read_csv(OUT / "screen.csv")
    s = s[s.keep_auto].sort_values(["category", "item_id"])
    d = OUT / "review"; d.mkdir(exist_ok=True)
    link = d / "full"
    if not link.exists():
        link.symlink_to(OUT / "full")
    items = s[["item_id", "category", "qwen_format"]].to_dict("records")
    (d / "index.html").write_text(PAGE.replace("__ITEMS__", json.dumps(items)))
    print(f"review page: {len(items):,} crops in {s.category.nunique()} categories -> {d / 'index.html'}")


if __name__ == "__main__":
    main()
