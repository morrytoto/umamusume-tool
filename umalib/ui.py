# -*- coding: utf-8 -*-
# [手機端共用] 手機端下一版直接 import／內聯，不另寫一份；改這裡要同步手機版。
"""HTML 前端標準的唯一入口：讀 UI標準.json，生成時內聯注入。

用法：
    import _ui
    html = _ui.apply(html)
提供：
    root_css()   色板與別名變數
    frame_css()  稀有度卡圖框（.cov / .thw 同值）
    grade_css()  評級徽章
    apt_css()    適性標籤
"""

import json
import os
import re

from .paths import BASE
CFG_PATH = os.path.join(BASE, "UI標準.json")
_cache = None


def load():
    global _cache
    if _cache is None:
        with open(CFG_PATH, encoding="utf-8") as f:
            _cache = json.load(f)
    return _cache


def root_css():
    c = load()
    p = c["palette"]
    pairs = [("--" + k, v) for k, v in p.items()]
    for a, t in c["alias"].items():
        pairs.append(("--" + a, p[t]))
    for k, v in c["attr"].items():
        pairs.append(("--" + k, v))
    for k, v in c["grade_text"].items():
        name = "splus" if k == "S+" else k.lower()
        pairs.append(("--" + name, v))
    return ":root{" + ";".join("%s:%s" % (k, v) for k, v in pairs) + "}"


def frame_css():
    c = load()
    pad = c["card"]["frame_pad"]
    rad = c["radius"]["card"]
    out = [".cov,.thw{display:inline-block;padding:%s;border-radius:%s;background:%s}"
           % (pad, rad, c["rarity_frame"]["R"])]
    for key in ("SR", "SSR"):
        out.append(".cov.%s,.thw.%s{background:%s}" % (key.lower(), key.lower(), c["rarity_frame"][key]))
    out.append(".cov img,.thw img{border-radius:%s}" % c["card"]["cover_radius"])
    return "\n".join(out)


def grade_css():
    c = load()
    out = []
    for k, v in c["grade_badge"].items():
        sel = ".grade.g%s,.grade.g%sp" % (k, k) if k == "S" else ".grade.g%s" % k
        body = "color:%s" % v["fg"] + (";background:%s" % v["bg"] if v["bg"] else "")
        out.append("%s{%s}" % (sel, body))
    return "\n".join(out)


def apt_css():
    c = load()
    return "\n".join(
        ".apt.%s{color:%s;background:%s;border-color:%s;font-weight:800}"
        % (k, v["fg"], v["bg"], v["border"]) for k, v in c["aptitude"].items())


def facet_css():
    """資質篩選列：全站一套（行名 + 定寬膠囊）。三頁 class 名不同，這裡分組一次蓋齊。"""
    c = load()
    f = c.get("facet") or {}
    p = c["palette"]
    lw = f.get("label_width", "46px")
    bw = f.get("btn_min_width", "74px")
    bh = f.get("btn_height", "26px")
    rg = f.get("row_gap", "8px")
    rm = f.get("row_margin", "10px")
    fs = f.get("font", "12px")
    lv = f.get("lv_width", "28px")
    return "\n".join([
        ".frow{display:flex;align-items:center;flex-wrap:wrap;gap:%s;margin:0 0 %s}" % (rg, rm),
        ".frow+.frow{margin-top:0}",
        ".btns{display:flex;align-items:center;flex-wrap:wrap;gap:%s}" % rg,
        (".flabel,.flab,.bl{flex:0 0 auto;width:%s;min-width:%s;font-size:%s;font-weight:700;"
         "color:%s;letter-spacing:1.2px;border-left:2px solid %s;padding-left:7px;line-height:1.3;"
         "white-space:nowrap}") % (lw, lw, fs, p["dim"], p["gold"]),
        (".fb,.fbtn,.btns button{min-width:%s;height:%s;padding:0 10px;border-radius:999px;"
         "border:1px solid %s;background:%s;color:#c8d0de;font-size:%s;font-family:inherit;"
         "cursor:pointer;display:inline-flex;align-items:center;justify-content:center;gap:5px;"
         "line-height:1;white-space:nowrap}") % (bw, bh, p["line"], p["panel2"], fs),
        ".fb i,.fbtn i,.btns button i{font-style:normal;font-size:11px;color:#7d8698;margin-left:0}",
        ".fb:hover,.fbtn:hover,.btns button:hover{border-color:#4a5570;color:#fff}",
        (".fb.on,.fbtn.on,.fbtn[data-k].on,.btns button.on{"
         "background:linear-gradient(180deg,#3c3118,#2a2412);border-color:%s;color:#ffe6b0;"
         "font-weight:700}") % p["gold"],
        ".fb.lv{min-width:%s;width:%s;padding:0}" % (lv, lv),
        # 資質＋等級：值級門檻徽標（見 UI標準.json → facet.rank_per_value）
        (".fb .vb,.fbtn .vb{display:none;margin-left:5px;padding:0 5px;border-radius:5px;"
         "font-style:normal;font-size:10.5px;font-weight:700;line-height:15px;"
         "background:rgba(232,195,119,.22);border:1px solid rgba(232,195,119,.5);"
         "color:#ffe6b0;font-variant-numeric:tabular-nums;cursor:pointer}"),
        ".fb.on .vb,.fbtn.on .vb{display:inline-block}",
        '.fb .vb[data-lv=""],.fbtn .vb[data-lv=""]{opacity:.4;border-style:dashed;background:none}',
        ".fsplit{width:1px;height:16px;background:%s;margin:0 2px}" % p["line"],
        ".flvtag{font-size:11.5px;color:#7d879a;letter-spacing:.5px}",
    ])


def home_css():
    return (".homebtn{position:fixed;top:14px;right:14px;z-index:99999;display:inline-flex;"
            "align-items:center;gap:5px;padding:6px 11px;border-radius:999px;"
            "background:rgba(16,19,24,.88);border:1px solid #2a323e;color:#e8edf5;"
            "font-size:12.5px;line-height:1;text-decoration:none;font-family:inherit;"
            "backdrop-filter:blur(8px);box-shadow:0 4px 14px rgba(0,0,0,.35)}"
            ".homebtn:hover,.homebtn:focus{border-color:#e8c377;color:#e8c377;outline:none}")


HOME_HTML = '<a class="homebtn" href="index.html" title="回到資料庫首頁">← 首頁</a>\n'

def _cfg(name, defaults):
    """取 UI標準.json 的組件參數；缺鍵用預設，_note 之類的下劃線鍵忽略。"""
    out = dict(defaults)
    got = load().get(name) or {}
    for k, v in got.items():
        if not k.startswith("_"):
            out[k] = v
    return out


def toast_css():
    d = _cfg("toast", {"bg": "#241d10", "border": "#4a3a15", "fg": "#f0d9a0",
                       "radius": "9px", "padding": "9px 16px", "font": "13px",
                       "bottom": "40px", "z": "100000",
                       "shadow": "0 8px 24px rgba(0,0,0,.45)"})
    return (".uitoast{position:fixed;left:50%%;bottom:%(bottom)s;transform:translateX(-50%%) translateY(6px);"
            "background:%(bg)s;border:1px solid %(border)s;color:%(fg)s;padding:%(padding)s;"
            "border-radius:%(radius)s;font-size:%(font)s;line-height:1.5;z-index:%(z)s;opacity:0;"
            "transition:opacity .2s,transform .2s;pointer-events:none;max-width:80vw;"
            "text-align:center;box-shadow:%(shadow)s}"
            ".uitoast.on{opacity:1;transform:translateX(-50%%) translateY(0)}" % d)


def modal_css():
    d = _cfg("modal", {"mask": "rgba(6,9,13,.74)", "radius": "14px",
                       "shadow": "0 24px 60px rgba(0,0,0,.62)", "fade": ".16s"})
    return (".md,.facmd,.addmask,.awpick,#svm,#simpick{background:%(mask)s}"
            ".addbox,.awpick .box{border-radius:%(radius)s;box-shadow:%(shadow)s}"
            "@keyframes uifade{from{opacity:0}to{opacity:1}}"
            ".md,.facmd,.addmask,.awpick.on,#svm,#simpick.on{animation:uifade %(fade)s ease-out}" % d)


def empty_css():
    d = _cfg("empty", {"fg": "#7d879a", "big_fg": "#5f6a7d", "size": "13px",
                       "big_size": "20px", "sm_size": "11.5px", "pad": "24px 0",
                       "big_pad": "30px 0", "sm_pad": "12px 0",
                       "mobile_big_size": "14px", "mobile_break": "760px"})
    return (".uiempty{color:%(fg)s;text-align:center;padding:%(pad)s;font-size:%(size)s;"
            "letter-spacing:.5px;line-height:1.6}"
            ".uiempty.big{font-size:%(big_size)s;color:%(big_fg)s;padding:%(big_pad)s}"
            ".uiempty.sm{font-size:%(sm_size)s;padding:%(sm_pad)s}"
            ".uiempty.left{text-align:left;padding:2px 0}"
            "@media(max-width:%(mobile_break)s){.uiempty.big{font-size:%(mobile_big_size)s;"
            "padding:20px 0}}" % d)


def skill_tip_css():
    """懸停說明浮層 #skpop：全站唯一定義（技能說明與支援效果術語共用），見 SKILL_TIP_JS。"""
    c = load()
    p = c["palette"]
    t = c.get("skill_tip") or {}
    mw = t.get("max_width", "340px")
    return "\n".join([
        ("#skpop{position:fixed;z-index:9999;display:none;pointer-events:none;max-width:%s;"
         "background:%s;border:1px solid %s;border-radius:10px;padding:9px 12px;"
         "box-shadow:0 12px 30px rgba(0,0,0,.6)}") % (mw, p["panel"], p["line"]),
        "#skpop b{display:block;font-size:13px;color:%s;margin-bottom:4px;font-weight:700}" % p["gold"],
        "#skpop span{display:block;font-size:12.5px;color:#c3cfdf;line-height:1.6}",
        "#skpop span.none{color:%s}" % p["dim"],
        "[data-desc]{cursor:help}",
    ])


def interact_css():
    d = _cfg("interact", {"chip_anim": ".2s", "chip_scale": ".93",
                          "press_scale": ".96", "busy_opacity": ".62"})
    return ("@keyframes uichip{0%%{transform:scale(1)}40%%{transform:scale(%(chip_scale)s)}"
            "100%%{transform:scale(1)}}"
            ".fb.on,.fbtn.on,.chip.on,.sfb.on{animation:uichip %(chip_anim)s ease-out}"
            ".fb:active,.fbtn:active,.chip:active,.sfb:active{transform:scale(%(press_scale)s)}"
            ".busy{opacity:%(busy_opacity)s;pointer-events:none}" % d)


# 全站唯一 toast：頁面只准呼叫 UI.toast(msg)
TOAST_JS = """<script id="ui-toast">
window.UI=window.UI||{};
UI.toast=function(msg,ms){
  var el=document.getElementById('uitoast');
  if(!el){el=document.createElement('div');el.id='uitoast';el.className='uitoast';
    document.body.appendChild(el);}
  el.textContent=msg==null?'':String(msg);
  el.classList.add('on');
  clearTimeout(el._t);
  el._t=setTimeout(function(){el.classList.remove('on');},ms||__MS__);
};
</script>
""".replace("__MS__", str(_cfg("toast", {"ms": 2200}).get("ms") or 2200))


SKILL_TIP_JS = """<script id="ui-skilltip">
(function(){
  if(window.__UITIP)return;window.__UITIP=1;
  function boot(){
    var pop=document.getElementById('skpop');
    if(!pop){pop=document.createElement('div');pop.id='skpop';document.body.appendChild(pop);}
    if(!pop.querySelector('b')){pop.innerHTML='<b></b><span></span>';}
    var pb=pop.querySelector('b'),ps=pop.querySelector('span'),cur=null;
    function hide(){cur=null;pop.style.display='none';}
    function show(t){
      var nm=(t.dataset.nm||t.textContent||'').replace('\u2605','').trim();
      var ty=t.dataset.t||'';
      var gold=t.classList.contains('gold');
      var sfx=ty?('\uFF08'+ty+(gold?'\u30FB\u91d1':'')+'\uFF09'):(gold?'\uFF08\u91d1\uFF09':'');
      var d=t.dataset.desc||'';
      pb.textContent=nm+sfx;
      ps.textContent=d||'\uFF08\u7121\u6548\u679C\u8AAA\u660E\uFF09';
      ps.className=d?'':'none';
      pop.style.display='block';
      var r=t.getBoundingClientRect(),w=pop.offsetWidth,h=pop.offsetHeight;
      var x=Math.min(Math.max(8,r.left),window.innerWidth-w-8);
      var y=r.bottom+8;
      if(y+h>window.innerHeight-8)y=Math.max(8,r.top-h-8);
      pop.style.left=x+'px';pop.style.top=y+'px';
    }
    /* 懸停即顯示；點擊一律留給芯片所在容器的原交互 */
    document.addEventListener('mouseover',function(e){
      var t=e.target.closest?e.target.closest('[data-desc]'):null;
      if(!t)return;
      if(t!==cur){cur=t;show(t);}
    });
    document.addEventListener('mouseout',function(e){
      var t=e.target.closest?e.target.closest('[data-desc]'):null;
      if(!t)return;
      var to=e.relatedTarget;
      if(to&&t.contains(to))return;
      hide();
    });
    window.addEventListener('scroll',hide,true);
    window.addEventListener('resize',hide);
  }
  if(document.body)boot();else document.addEventListener('DOMContentLoaded',boot);
})();
</script>
"""


UICF_CSS = """
.uicf-mask{position:fixed;inset:0;z-index:9999;background:rgba(8,10,13,.62);display:flex;
  align-items:center;justify-content:center;padding:20px}
.uicf{width:min(420px,100%);background:var(--panel,#181d25);border:1px solid var(--line,#2b3440);
  border-radius:14px;padding:16px 18px;box-shadow:0 18px 50px rgba(0,0,0,.5);
  animation:uicfIn .12s ease-out}
@keyframes uicfIn{from{transform:translateY(6px);opacity:0}to{transform:none;opacity:1}}
.uicf-t{font-size:14px;font-weight:600;color:var(--txt,#dfe5ee);margin-bottom:6px}
.uicf-m{font-size:12.8px;line-height:1.8;color:var(--dim,#8b96a5);white-space:pre-line}
.uicf-b{display:flex;justify-content:flex-end;gap:8px;margin-top:14px}
.uicf-b button{height:30px;padding:0 14px;border-radius:8px;font-family:inherit;font-size:12.5px;cursor:pointer}
.uicf-no{border:1px solid var(--line,#2b3440);background:transparent;color:var(--dim,#8b96a5)}
.uicf-no:hover{color:var(--txt,#dfe5ee)}
.uicf-yes{border:1px solid var(--gold,#e8c377);background:rgba(232,195,119,.16);color:var(--gold,#e8c377)}
.uicf-yes:hover{background:rgba(232,195,119,.28)}
"""

UICF_JS = """<script id="ui-confirm">
window.uiConfirm=function(msg,onYes,opt){
  opt=opt||{};
  var mask=document.createElement('div');
  mask.className='uicf-mask';
  mask.innerHTML='<div class="uicf"><div class="uicf-t">'+(opt.title||'確認')+'</div>'
    +'<div class="uicf-m">'+msg+'</div><div class="uicf-b">'
    +'<button class="uicf-no">'+(opt.no||'取消')+'</button>'
    +'<button class="uicf-yes">'+(opt.yes||'確定')+'</button></div></div>';
  document.body.appendChild(mask);
  function close(){ if(mask.parentNode) mask.parentNode.removeChild(mask); document.removeEventListener('keydown',key); }
  function key(e){ if(e.key==='Escape') close(); if(e.key==='Enter'){ close(); if(onYes) onYes(); } }
  mask.querySelector('.uicf-no').onclick=function(e){ e.stopPropagation(); close(); if(opt.onNo) opt.onNo(); };
  mask.querySelector('.uicf-yes').onclick=function(e){ e.stopPropagation(); close(); if(onYes) onYes(); };
  mask.addEventListener('click',function(e){ if(e.target===mask) close(); });
  document.addEventListener('keydown',key);
  mask.querySelector('.uicf-yes').focus();
};
</script>"""


def block():
    c = load()
    return ('<style id="ui-standard">\n%s\n%s\n%s\n%s\n%s\n%s\n%s\n%s\n%s\n%s\n%s\n'
            'body{font-family:%s}\n%s\n</style>\n'
            % (root_css(), frame_css(), grade_css(), apt_css(), facet_css(), home_css(),
               toast_css(), empty_css(), modal_css(), interact_css(), skill_tip_css(),
               c["font"]["stack"], UICF_CSS))


def apply(html):
    """移除上次注入的標準塊與首頁鈕，重新插到 </head> 前；可重複執行不累積。"""
    html = re.sub(r'<style id="ui-standard">[\s\S]*?</style>\n?', "", html)
    # 舊版注入把 UICF_CSS 漏在 </style> 外的殘留：整段原樣清掉，否則會渲染成頁面頂部的文字
    if UICF_CSS.strip():
        html = html.replace(UICF_CSS, "")
        html = html.replace(UICF_CSS.strip(), "")
    html = re.sub(r'<a class="homebtn"[\s\S]*?</a>\n?', "", html)
    html = re.sub(r'<script id="ui-toast">[\s\S]*?</script>\n?', "", html)
    html = re.sub(r'<script id="ui-skilltip">[\s\S]*?</script>\n?', "", html)
    # ui-confirm 之前漏清：讀舊頁再寫回的頁面（支援卡庫總覽）每重出一次累積一份，
    # 累到 88 份、96KB。移除要放在重建之前，否則永遠清不掉。
    html = re.sub(r'<script id="ui-confirm">[\s\S]*?</script>\n?', "", html)
    # 篩選值的懸停解釋（場地／距離／腳質／覺醒／稀有度）由 _glossary 統一補上
    try:
        from . import glossary as _glossary
        html = _glossary.mark_facets(html)
    except Exception:
        pass
    i = html.find("</head>")
    if i < 0:
        return html
    html = html[:i] + block() + html[i:]
    j = html.rfind("</body>")
    if j >= 0:
        html = html[:j] + HOME_HTML + TOAST_JS + SKILL_TIP_JS + UICF_JS + html[j:]
    return html
