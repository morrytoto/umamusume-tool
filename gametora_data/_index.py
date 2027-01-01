# -*- coding: utf-8 -*-
"""生成自包含 索引.html（数据内联，离线可用）"""
import os, json, sys
BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(BASE))
from umalib import search as _search
S = json.load(open(os.path.join(BASE, "supports.json"), encoding="utf-8"))
C = json.load(open(os.path.join(BASE, "characters.json"), encoding="utf-8"))
K = json.load(open(os.path.join(BASE, "skills.json"), encoding="utf-8"))

ss = [{"id": s["id"], "n": s["full_name"], "r": s["rarity"], "t": s["type"], "ob": s["obtained"],
       "tw": s["release_zh_tw"], "jp": s["release_jp"],
       "e": [f"{e['name']} {e['max']}" + ("%" if e["symbol"] == "percent" else "") for e in s["effects"]],
       "u": (s["unique"] or {}).get("text"),
       "h": [x["name"] for x in s["hint_skills"]], "ev": [x["name"] for x in s["event_skills"]],
       "src": s["source"]} for s in S]
cc = [{"id": c["card_id"], "n": c["full_name"], "r": c["rarity"], "tw": c["release_zh_tw"],
       "apt": c["aptitude"], "g": c["growth"], "st": c["stats_5star"],
       "uq": [x["name"] for x in c["skills_unique"]],
       "sk": [x["name"] for x in c["skills_innate"] + c["skills_awakening"]],
       "src": c["source"]} for c in C]
kk = [{"id": k["id"], "n": k["name"], "d": k["desc"], "c": k["cost"]} for k in K]

tpl = r"""<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>GameTora 本地總庫索引</title>
<style>
:root{--bg:#f6f4ef;--card:#fff;--line:#e3ddd2;--ink:#2b2620;--sub:#8a8071;--acc:#7a5c3e}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.65 "Microsoft JhengHei","PingFang TC",sans-serif}
header{padding:18px 22px;background:var(--card);border-bottom:1px solid var(--line);position:sticky;top:0;z-index:9}
h1{font-size:18px;margin:0 0 4px}p.sub{margin:0;color:var(--sub);font-size:12px}
.tabs{display:flex;gap:8px;margin-top:12px;flex-wrap:wrap;align-items:center}
button{border:1px solid var(--line);background:#fff;border-radius:6px;padding:5px 14px;cursor:pointer;color:var(--ink)}
button.on{background:var(--acc);color:#fff;border-color:var(--acc)}
input,select{border:1px solid var(--line);border-radius:6px;padding:6px 10px;background:#fff;color:var(--ink);font-size:13px}
#q{width:260px;max-width:100%}
main{padding:16px 22px 60px}
table{border-collapse:collapse;width:100%;background:var(--card);font-size:13px}
th,td{padding:7px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
th{background:#efe9de;position:sticky;top:118px;font-size:12px;white-space:nowrap}
tr.row{cursor:pointer}tr.row:hover{background:#faf6ee}
.det{display:none;background:#fbf9f4;color:#4a4237;font-size:12px}
.det.show{display:table-row}
.tag{display:inline-block;padding:0 6px;border-radius:4px;font-size:11px;margin-right:4px}
.SSR{background:#f3e2c7}.SR{background:#e2e6f0}.R{background:#e8e8e8}
.count{color:var(--sub);font-size:12px;margin:8px 0}
a{color:var(--acc)}
@media(max-width:760px){th{position:static}#q{width:100%}main{padding:10px}}
</style></head><body>
<header><h1>GameTora 本地總庫索引</h1>
<p class="sub">支援卡 __NS__ 張（SSR/SR/R）・角色卡 __NC__ 張・技能 __NK__ 個｜資料日期 __DATE__｜台服繁中術語</p>
<div class="tabs">
<button data-v="s" class="on">支援卡</button><button data-v="c">角色卡</button><button data-v="k">技能</button>
<input id="q" placeholder="搜尋名稱／技能／效果／ID">
<select id="ft"><option value="">全部類型</option><option>速度</option><option>持久力</option><option>力量</option><option>意志力</option><option>智力</option><option>友人</option><option>團體</option></select>
<select id="fr"><option value="">全部稀有度</option><option>SSR</option><option>SR</option><option>R</option></select>
</div></header>
<main><div class="count" id="cnt"></div><div id="out"></div></main>
__SEARCHJS__
<script>
const S=__DATA_S__, C=__DATA_C__, K=__DATA_K__;
let view='s';
const $=x=>document.querySelector(x);
function esc(x){return (x??'').toString().replace(/[&<>"]/g,m=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[m]))}
function render(){
 const q=$('#q').value, ft=$('#ft').value, fr=$('#fr').value;
 let html='', n=0, soft=false;
 function PK(q, list, fn){
   if(window.__FILTER){var r=window.__FILTER(q,list,fn);soft=soft||r.soft;return r.list;}
   return list.filter(x=>window.__HITS2(q,fn(x)));
 }
 if(view==='s'){
  const rows=PK(q, S.filter(s=>(!ft||s.t===ft)&&(!fr||s.r===fr)),
    s=>[s.n,s.h.join(' '),s.ev.join(' '),s.e.join(' '),s.id,s.u||'']);
  n=rows.length;
  html='<table><tr><th>ID</th><th>卡名</th><th>類型</th><th>台服推出</th><th>滿破主要數值</th></tr>'+rows.map((s,i)=>
   `<tr class="row" data-i="${S.indexOf(s)}"><td>${s.id}</td><td><span class="tag ${s.r}">${s.r}</span>${esc(s.n)}</td><td>${s.t}</td><td>${s.tw||'—'}</td><td>${s.e.slice(0,4).map(esc).join('、')}</td></tr>
    <tr class="det" id="d${S.indexOf(s)}"><td colspan="5"><b>全部滿破數值</b>：${s.e.map(esc).join('、')}<br><b>固有</b>：${esc(s.u||'無')}<br><b>靈感技能</b>：${s.h.map(esc).join('、')}<br><b>事件技能</b>：${s.ev.map(esc).join('、')}<br><b>日服推出</b>：${s.jp}｜<b>取得</b>：${s.ob}<br><a href="${s.src}" target="_blank">GameTora 原始頁</a>｜本地明細：raw/supports/${s.id}-*.json</td></tr>`).join('')+'</table>';
 }else if(view==='c'){
  const rows=PK(q, C.filter(c=>(!fr||(c.r===3?'SSR':c.r===2?'SR':'R')===fr)),
    c=>[c.n,c.uq.join(' '),c.sk.join(' '),c.id]);
  n=rows.length;
  html='<table><tr><th>ID</th><th>角色</th><th>適性</th><th>成長率</th><th>固有技能</th></tr>'+rows.map(c=>
   `<tr class="row" data-i="${C.indexOf(c)}"><td>${c.id}</td><td>${esc(c.n)}</td><td>${Object.entries(c.apt).filter(([k,v])=>v==='A').map(([k])=>k).join('・')}</td><td>${Object.entries(c.g).filter(([k,v])=>v).map(([k,v])=>k+'+'+v+'%').join('、')}</td><td>${c.uq.map(esc).join('、')}</td></tr>
    <tr class="det" id="dc${C.indexOf(c)}"><td colspan="5"><b>適性</b>：${Object.entries(c.apt).map(([k,v])=>k+v).join('　')}<br><b>五星數值</b>：${Object.entries(c.st).map(([k,v])=>k+v).join('、')}<br><b>持有技能</b>：${c.sk.map(esc).join('、')}<br><b>台服推出</b>：${c.tw||'—'}<br><a href="${c.src}" target="_blank">GameTora 原始頁</a></td></tr>`).join('')+'</table>';
 }else{
  const rows=PK(q, K, k=>[k.n,k.d,k.id]);
  n=rows.length;
  html='<table><tr><th>ID</th><th>技能</th><th>說明</th><th>Pt</th></tr>'+rows.slice(0,400).map(k=>
   `<tr><td>${k.id}</td><td>${esc(k.n)}</td><td>${esc(k.d)}</td><td>${k.c??''}</td></tr>`).join('')+'</table>'+(rows.length>400?'<p class="count">僅顯示前 400 筆，請縮小搜尋範圍</p>':'');
 }
 $('#cnt').textContent='共 '+n+' 筆（點列展開明細）'+(soft?'　多詞沒有同時命中，已放寬為任一詞':'');
 $('#out').innerHTML=html;
 document.querySelectorAll('tr.row').forEach(tr=>tr.onclick=()=>{
  const id=(view==='c'?'#dc':'#d')+tr.dataset.i; const el=$(id); if(el)el.classList.toggle('show');});
}
document.querySelectorAll('button[data-v]').forEach(b=>b.onclick=()=>{
 view=b.dataset.v;document.querySelectorAll('button[data-v]').forEach(x=>x.classList.toggle('on',x===b));
 $('#ft').style.display=view==='s'?'':'none';render();});
['#q','#ft','#fr'].forEach(s=>$(s).addEventListener('input',render));
render();
</script></body></html>"""

import datetime
html = (tpl.replace("__NS__", str(len(S))).replace("__NC__", str(len(C))).replace("__NK__", str(len(K)))
        .replace("__DATE__", datetime.date.today().isoformat())
        .replace("__SEARCHJS__", _search.js())
        .replace("__DATA_S__", json.dumps(ss, ensure_ascii=False, separators=(",", ":")))
        .replace("__DATA_C__", json.dumps(cc, ensure_ascii=False, separators=(",", ":")))
        .replace("__DATA_K__", json.dumps(kk, ensure_ascii=False, separators=(",", ":"))))
open(os.path.join(BASE, "索引.html"), "w", encoding="utf-8").write(html)
print("索引.html", os.path.getsize(os.path.join(BASE, "索引.html")))
