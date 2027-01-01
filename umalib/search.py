# -*- coding: utf-8 -*-
# [手機端共用] 手機端下一版直接 import／內聯，不另寫一份；改這裡要同步手機版。
"""搜尋共用元件（前端唯一真源）：簡繁歸一 + 空白多詞 + 連續/段切/跳字模糊。

規則（同步記在 UI標準.json → search）：
1. 簡繁歸一：查詢字串與被搜文字都先逐字轉簡（映射表 _t2s.json，繁→簡），
   使用者打簡體或繁體都能命中。
2. 空白分詞：__HITS2 預設多詞 AND（每個詞都要命中同一列的某一欄）；
   便利比較時用 __FILTER / __HITS_ANY 走「0 條自動放寬為任一詞命中」。
3. 三層模糊，任一成立即命中：
   - 連續：關鍵詞原樣出現在文本裡（最快、最準）
   - 段切：長詞（≥4 字）拆成兩段各 ≥2 字、兩段都出現即算命中
     （例：「持久力回復」與「回復持久力」互為倒序都能命中）
   - 跳字（子序列）：字序一致即可，中間可跳過字

標準用法（所有頁面／彈層的搜尋框一律如此，新頁面照抄）：
    import _search
    html_out["searchjs"] = _search.js()      # 內聯成一頁一份，html 保持自包含
前端只准呼叫 window.__HITS2(q, [欄位1, 欄位2, ...])：
    window.__HITS2(q, arr)      → 標準入口，跨欄位多詞 AND（等價 window.__SEARCH）
    window.__HITS_ANY(q, arr)   → 多詞任一命中即 true（比較多張卡時用）
    window.__HITN(q, arr)       → 回傳命中了幾個詞（0＝沒中），供排序／放寬判斷
    window.__FILTER(q, 陣列, fn) → 標準放寬流程：先 AND，0 條且多詞時自動退 OR
                                  fn(item) 要回傳欄位陣列；回 {list, soft}
    window.__HIT(q, text)       → 單欄位版（已含多詞 + 三層模糊）
    window.__HITS(q, arr)       → 任一欄位整體命中即 true（舊寫法，勿再用於新頁）
    window.__NORM(s)            → 歸一後字串
"""

import json
import os

from .paths import BASE
MAP_PATH = os.path.join(BASE, "_t2s.json")

_cache = None


def table():
    """繁→簡對照表（帶快取）。"""
    global _cache
    if _cache is None:
        with open(MAP_PATH, encoding="utf-8") as f:
            _cache = json.load(f)
    return _cache


def norm(s):
    """Python 側的歸一化（與前端 __NORM 同口徑）。"""
    t = table()
    return "".join(t.get(ch, ch) for ch in str(s or "")).lower()


def sub(part, text):
    """跳字（子序列）比對：字序一致即可，中間可跳過字。"""
    i = 0
    for ch in text:
        if i < len(part) and ch == part[i]:
            i += 1
    return i >= len(part)


def seg(part, text):
    """段切比對：長詞拆兩段（各 ≥2 字）都出現即命中。"""
    n = len(part)
    if n <= 2:
        return part in text
    for i in range(2, n - 1):
        if part[:i] in text and part[i:] in text:
            return True
    return False


def one(part, text):
    """單詞三層模糊：連續 → 段切 → 跳字。"""
    return part in text or seg(part, text) or sub(part, text)


def hit(q, text):
    """Python 側的比對（與前端 __HIT 同口徑），便於產生器自檢。"""
    nq = norm(q).strip()
    if not nq:
        return True
    t = norm(text)
    return all(one(p, t) for p in nq.split())


def score(q, fields):
    """命中幾個詞（與前端 __HITN 同口徑），供排序／放寬判斷。"""
    ps = norm(q).split()
    if not ps:
        return 0
    arr = [norm(f) for f in fields]
    n = 0
    for p in ps:
        if any(one(p, a) for a in arr):
            n += 1
    return n


def any_hit(q, fields):
    """多詞任一命中（與前端 __HITS_ANY 同口徑）。"""
    ps = norm(q).split()
    if not ps:
        return True
    return score(q, fields) > 0


_TEMPLATE = """<script id="search-core">(function(){
var T2S=__T2S__;
function norm(s){s=(s==null?'':String(s));var o='',i,c;
for(i=0;i<s.length;i++){c=s.charAt(i);o+=(T2S[c]||c);}return o.toLowerCase();}
function sub(p,t){var i=0,j;for(j=0;j<t.length&&i<p.length;j++){if(t.charAt(j)===p.charAt(i)){i++;}}
return i>=p.length;}
function seg(p,t){var n=p.length,i;if(n<=2){return t.indexOf(p)>=0;}
for(i=2;i<=n-2;i++){if(t.indexOf(p.substring(0,i))>=0&&t.indexOf(p.substring(i))>=0){return true;}}
return false;}
function one(p,t){return t.indexOf(p)>=0||seg(p,t)||sub(p,t);}
function parts(q){var nq=norm(q).replace(/^\\s+|\\s+$/g,'');return nq?nq.split(/\\s+/):[];}
window.__NORM=norm;
window.__T2S=T2S;
window.__HIT=function(q,text){var ps=parts(q),i,t;if(!ps.length){return true;}t=norm(text);
for(i=0;i<ps.length;i++){if(!one(ps[i],t)){return false;}}return true;};
window.__HITN=function(q,arr){var ps=parts(q),i,j,n=0;if(!ps.length){return 0;}
for(j=0;j<ps.length;j++){for(i=0;i<arr.length;i++){
if(one(ps[j],norm(arr[i]==null?'':arr[i]))){n++;break;}}}return n;};
window.__HITS=function(q,arr){var ps=parts(q),i;if(!ps.length){return true;}
for(i=0;i<arr.length;i++){if(window.__HIT(q,arr[i])){return true;}}return false;};
window.__HITS2=function(q,arr){var ps=parts(q);if(!ps.length){return true;}
return window.__HITN(q,arr)>=ps.length;};
window.__HITS_ANY=function(q,arr){var ps=parts(q);if(!ps.length){return true;}
return window.__HITN(q,arr)>0;};
window.__NTOK=function(q){return parts(q).length;};
window.__FILTER=function(q,items,fieldsFn){var out=[],i,f,n=window.__NTOK(q);
for(i=0;i<items.length;i++){f=fieldsFn(items[i]);if(window.__HITS2(q,f)){out.push(items[i]);}}
if(!out.length&&n>1){out=[];
for(i=0;i<items.length;i++){f=fieldsFn(items[i]);if(window.__HITS_ANY(q,f)){out.push(items[i]);}}
return {list:out,soft:true};}
return {list:out,soft:false};};
window.__SEARCH=window.__HITS2;
})();</script>"""


def js():
    """回傳可內聯的 <script> 片段（含映射表）。"""
    tbl = json.dumps(table(), ensure_ascii=False, separators=(",", ":"))
    return _TEMPLATE.replace("__T2S__", tbl)
