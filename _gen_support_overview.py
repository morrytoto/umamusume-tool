# -*- coding: utf-8 -*-
"""從 支援卡庫.json 重出 支援卡庫總覽.html（保留 verdict/legend/尾段靜態區塊）。
用法：python _gen_support_overview.py
"""
import json, os, re, sys, shutil, base64
from umalib import skill_style as _skill_style
from umalib import search as _search
from umalib import glossary as glide
from umalib.levels import cap_of, RAR_BASE, RAR_CAP
from umalib.adapters import gametora

BASE = os.path.dirname(os.path.abspath(__file__))


def thumb_src(cid, kind="supports"):
    """小卡槽一律走 webp 縮圖（_gen_thumbs.py 產生）；缺圖時退回原 PNG。"""
    if not cid:
        return ""
    t = "uma_assets/supports_t/%s.webp" % cid
    o = "uma_assets/supports/%s.png" % cid
    if os.path.exists(os.path.join(BASE, t)):
        return t
    if os.path.exists(os.path.join(BASE, o)):
        return o
    return "icons/placeholder.png"
LIB = os.path.join(BASE, "支援卡庫.json")
PAGE = os.path.join(BASE, "支援卡庫總覽.html")
TEMPLATE = os.path.join(BASE, "支援卡庫總覽_模板.html")
SUP = os.path.join(BASE, "gametora_data", "supports.json")
SKILLS = os.path.join(BASE, "gametora_data", "skills.json")
KC = os.path.join(BASE, "_kc.json")
SUPP_DIR = os.path.join(BASE, "uma_assets", "supports")

GROUPS = [
    ("速度", "t-speed", "速度加成與技能取向"),
    ("力量", "t-power", "力量加成與技能取向"),
    ("持久力", "t-stamina", "持久力加成與技能取向"),
    ("意志力", "t-guts", "意志力加成與技能取向"),
    ("智力", "t-wit", "智力加成與技能取向"),
    ("友人團體", "t-friend", "友人／團體卡效果與培育支援"),
]
TITLE = {"速度": "速度", "力量": "力量", "持久力": "持久力", "意志力": "意志力", "智力": "智力", "友人團體": "友人・團體"}

# 類型圖示：直接使用遊戲原生屬性圖示（GameTora utx_ico_obtain_0x.png）
TYPE_ICONS = {
    "速度": ["obtain_00"],
    "力量": ["obtain_02"],
    "持久力": ["obtain_01"],
    "意志力": ["obtain_03"],
    "智力": ["obtain_04"],
    "友人團體": ["obtain_05", "obtain_06"],
}
ICON_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icons")


def icon_uri(name):
    """圖示以 base64 內嵌，雲端只放 html 也不會缺圖"""
    p = os.path.join(ICON_DIR, name + ".png")
    try:
        return "data:image/png;base64," + base64.b64encode(open(p, "rb").read()).decode()
    except Exception:
        return ""

# 篩選標籤（值, 顯示名）；值以「包含」比對，故「中距・長距」會同時命中中距與長距
DIST_FACETS = [("短距", "短距離"), ("一哩", "一哩"), ("中距", "中距離"), ("長距", "長距離"), ("通用", "通用")]
POS_FACETS = [("領頭", "領頭"), ("前列", "前列"), ("居中", "居中"), ("後追", "後追"), ("通用", "通用")]
# 場地：台服 572 張裡只有 24 張的支援靈感帶 ground_type==2（沙地），沒有 ground_type==1（草地），
# 其餘 548 張不帶場地條件＝草地沙地都通用。所以只出「沙地／通用」兩檔，草地併入通用。
GND_FACETS = [("沙地", "沙地"), ("通用", "通用")]

FILTER_CSS = '''
<style id="filter-css">
  .filters{margin-top:16px;background:var(--panel);border:1px solid var(--line);border-radius:12px;
           padding:12px 16px;display:flex;gap:16px;align-items:flex-start}
  .fmain{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;gap:9px}
  .fsum{flex:0 0 288px;border-left:1px solid var(--line);padding-left:14px;position:sticky;top:12px}
  .fsum-h{color:var(--muted);font-size:11.5px;letter-spacing:.6px;margin-bottom:6px}
  .fsum .fstat{border-top:0;padding-top:0;color:#e6edf7;font-size:13px;margin-bottom:8px}
  .fsum .dim{font-size:12px;line-height:1.95;color:#c9d3e0}
  .fsum .dim b{display:inline-block;min-width:40px;color:#8291a6;font-weight:600;font-size:11.5px;
               margin-right:6px;letter-spacing:.5px}
  .fsum .dim span{display:inline-block;margin-right:9px;white-space:nowrap}
  .fsum .dim i{font-style:normal;color:#7f8ea3;font-size:11px;margin-left:3px}
  .fsum .dim.empty{color:#7f8ea3}
  .chipmlb span{color:var(--muted);font-size:11.5px;margin-right:5px}
  .chip.chipmlb.t-speed{background:rgba(79,195,247,.13);border-color:rgba(79,195,247,.42)}
  .chip.chipmlb.t-stamina{background:rgba(124,184,255,.13);border-color:rgba(124,184,255,.42)}
  .chip.chipmlb.t-power{background:rgba(255,159,90,.13);border-color:rgba(255,159,90,.42)}
  .chip.chipmlb.t-guts{background:rgba(255,122,156,.13);border-color:rgba(255,122,156,.42)}
  .chip.chipmlb.t-wit{background:rgba(90,209,165,.13);border-color:rgba(90,209,165,.42)}
  .chip.chipmlb.t-friend{background:rgba(201,164,255,.13);border-color:rgba(201,164,255,.42)}
  .chipmlb.t-speed b{color:#69cdfa}
  .chipmlb.t-stamina b{color:#9cc9ff}
  .chipmlb.t-power b{color:#ffb478}
  .chipmlb.t-guts b{color:#ff9ab3}
  .chipmlb.t-wit b{color:#6fdcb4}
  .chipmlb.t-friend b{color:#d9bcff}
  #fclear{background:#3a1a20;border-color:#b8555f;color:#ffb9c0;font-weight:700}
  #fclear:hover{background:#4d2028;border-color:#d97580;color:#fff}
  @media (max-width:1180px){.filters{flex-wrap:wrap}.fsum{flex:1 1 100%;border-left:0;
    border-top:1px dashed var(--line);padding-left:0;padding-top:10px;position:static}}
  .frow{display:flex;align-items:center;flex-wrap:wrap;gap:7px}
  .flab{flex:0 0 44px;color:var(--muted);font-size:12.5px;letter-spacing:.5px}
  .fbtn{cursor:pointer;background:#20242f;border:1px solid var(--line);color:#c8cfdd;border-radius:20px;
        padding:4px 12px;font-size:12.5px;font-family:inherit;line-height:1.4;transition:.15s}
  .fbtn:hover{border-color:#4a5570;color:#fff}
  .fbtn i{font-style:normal;color:#7d8698;font-size:11.5px;margin-left:4px}
  .fbtn.on{font-weight:700;color:#fff}
  .fbtn[data-k="type"].on{background:#2c2547;border-color:#7a5fc0;color:#ddd0ff}
  .fbtn[data-k="rar"].on{background:#3a2f1b;border-color:#c9a24a;color:#f2cd83}
  .fbtn[data-k="dist"].on{background:#1d3448;border-color:#4a86c8;color:#bfe4ff}
  .fbtn[data-k="pos"].on{background:#3a2c18;border-color:#c8934a;color:#ffdfae}
  .fbtn.on i{color:#fff;opacity:.75}
  .fstat{color:var(--muted);font-size:12px;border-top:1px dashed var(--line);padding-top:8px}
  .lv{font-size:11px;padding:1px 6px;border-radius:5px;background:#20242f;border:1px solid #3a4258;
      color:#98a2b6;white-space:nowrap;font-variant-numeric:tabular-nums}
  .lv.mid{color:#7ad3a0;border-color:#2e5341}
  .lv.hi{color:#e8c46a;border-color:#5b4720;background:#241d0e}
  /* 表格收緊：列多時避免右側被裁 */
  table{min-width:1040px}
  th,td{padding:11px 9px}
  td.small.gex{max-width:206px;white-space:normal}
  td.skc{max-width:206px}
  section:not(.allsec) td:nth-child(2):not(.grade){min-width:56px}
  section.allsec td.rar2,section.allsec th.rar2{width:54px;min-width:54px;text-align:center;
    padding-left:4px;padding-right:4px}
  section.allsec td.pos,section.allsec td.dist{white-space:normal;line-height:1.4;max-width:88px}
  section.allsec td.pos{max-width:74px}
  section.allsec td.gcx,section.allsec th.gcx{padding-left:6px;padding-right:6px}
  section.allsec .gcx button{padding:2px 6px;margin-right:2px}
  section.allsec td.glv,section.allsec th.glvth{padding-left:6px;padding-right:6px}
  /* 固定列寬：窄屏（1200 左右）也不橫滾、不裁右側
     兩表共用同一套欄位順序：卡片｜評級(or評分)｜腳質｜距離｜場地｜凸｜友情｜幹勁｜訓練｜其他加成｜技能方向
     自有表在尾部多「升級建議」「關鍵凸」 */
  .cmeta{min-width:0;flex:1 1 auto;display:flex;flex-direction:column;align-items:flex-start}
  .cmeta .cardname,.cmeta .cardchar,.cmeta .c-uni{display:block}
  .cmeta .typetag{margin-top:4px;align-self:flex-start}
  .cardname{white-space:normal;word-break:break-word;line-height:1.35}
  section:not(.allsec) table{table-layout:fixed}
  section:not(.allsec) thead th:nth-child(1){width:21.5%}
  section:not(.allsec) thead th:nth-child(2){width:4.5%}
  section:not(.allsec) thead th:nth-child(3),
  section:not(.allsec) thead th:nth-child(4){width:6.5%}
  section:not(.allsec) thead th:nth-child(5){width:5%}
  section:not(.allsec) thead th:nth-child(6){width:8%}
  section:not(.allsec) thead th:nth-child(7),
  section:not(.allsec) thead th:nth-child(8),
  section:not(.allsec) thead th:nth-child(9){width:4.5%}
  section:not(.allsec) thead th:nth-child(10){width:10.5%}
  section:not(.allsec) thead th:nth-child(11){width:12.5%}
  section:not(.allsec) thead th:nth-child(12){width:7%}
  section:not(.allsec) thead th:nth-child(13){width:4.5%}
  section.allsec table{table-layout:fixed}
  section.allsec thead th:nth-child(1){width:23.5%}
  section.allsec thead th:nth-child(2){width:5%}
  section.allsec thead th:nth-child(3),
  section.allsec thead th:nth-child(4){width:6.5%}
  section.allsec thead th:nth-child(5){width:5.5%}
  section.allsec thead th:nth-child(6){width:8%}
  section.allsec thead th:nth-child(7),
  section.allsec thead th:nth-child(8),
  section.allsec thead th:nth-child(9){width:5%}
  section.allsec thead th:nth-child(10){width:15%}
  section.allsec thead th:nth-child(11){width:15.5%}
  td.skc{white-space:normal;overflow-wrap:anywhere}
  td.gnd{white-space:nowrap;text-align:center;font-size:12.5px;color:#9fb0c6}
  section td.pos,section td.dist{white-space:normal;line-height:1.35}
  td.gnd.sand{color:#f0cf8c}
  .scnum{font-variant-numeric:tabular-nums;font-weight:700;color:#c8b6ff}
  th[data-sort="sc"]{cursor:pointer;user-select:none}
  th[data-sort="sc"]:hover{color:#ffe6b0}
  th[data-sort="sc"] i{font-style:normal;opacity:.5;margin-left:3px;font-size:10px}
  th[data-sort="sc"].asc i,th[data-sort="sc"].desc i{opacity:1;color:#ffd28f}
</style>
'''

CARD_CSS = '''
<style id="card-css">
  .ticon{display:inline-block;vertical-align:-7px;margin-left:7px;width:27px;height:27px;
         filter:drop-shadow(0 1px 2px rgba(0,0,0,.5))}
  .thw{display:inline-block;flex:0 0 auto;border-radius:11px;padding:4px;background:#3a4258;
       box-shadow:0 2px 8px rgba(0,0,0,.5)}
  .thw.sr{background:linear-gradient(180deg,#ffe9b0,#dfae45 52%,#8f6a1d);
          box-shadow:0 0 14px rgba(240,200,110,.45),0 2px 8px rgba(0,0,0,.5)}
  .thw.ssr{background:linear-gradient(135deg,#ff8ec0,#ffd75e 20%,#8ce8b4 45%,#5ed0ff 70%,#d2a8ff 92%);
           box-shadow:0 0 18px rgba(255,190,120,.55),0 0 6px rgba(255,255,255,.3),0 2px 8px rgba(0,0,0,.5)}
  .thw img{display:block;width:76px;height:101px;object-fit:cover;border-radius:8px;background:#0c0e13}
  .thumb{border:0!important;box-shadow:none!important}
  .cardname{font-size:14px!important}
  .cardchar{font-size:12.5px!important}
  td:has(.cwrap){min-width:0}
  td.grade,th.grade{text-align:center;white-space:nowrap}
  td.rcx,th.rcx{white-space:nowrap}
  td.rcx .mlb,td.rcx .lv{display:inline-block;white-space:nowrap;margin-top:2px}
  td.kc,th.kc{text-align:center;white-space:nowrap}
  .kcx{display:inline-block;padding:1px 8px;border-radius:6px;background:#241d0e;
       border:1px solid #5b4720;color:#e8c46a;font-size:11.5px;font-weight:700;
       white-space:nowrap;font-variant-numeric:tabular-nums}
  .kcx.none{background:#20242c;border-color:#333a48;color:#6d798a;font-weight:600}
  .gb{display:inline-block;min-width:38px;padding:2px 10px;border-radius:999px;font-weight:800;
      font-size:13.5px;line-height:1.5;border:1px solid transparent}
  .gb[data-g="S+"]{background:linear-gradient(135deg,#ffeeb4,#e8a33c);color:#2a1a00;border-color:#f7d78f;
                  box-shadow:0 0 10px rgba(240,190,110,.45)}
  .gb[data-g="S"]{background:#e8c377;color:#1b1300}
  .gb[data-g="A"]{background:#63d29a;color:#031a10}
  .gb[data-g="B+"]{background:#8fc4ff;color:#04121f}
  .gb[data-g="B"]{background:#6ea8fe;color:#04121f}
  .gb[data-g="C"]{background:#3a4452;color:#c8d1e0}
  .gb[data-g="—"]{background:#20242c;color:#6d798a;font-weight:700}
  td.skc{min-width:0;max-width:none}
  .skl{position:relative;display:inline-block;margin:0 4px 4px 0;padding:1px 6px;border-radius:5px;
       font-size:11px;line-height:1.75;white-space:nowrap}
  .skl.gold::after{content:"★";position:absolute;top:-7px;right:-5px;font-size:10px;line-height:1;
       color:#ffd54a;text-shadow:0 0 3px #000,0 0 5px rgba(255,190,60,.85)}
  .skl.c-spd{background:#f6f9ff;color:#141a26;border:1px solid #d3dced}
  .skl.c-acc{background:linear-gradient(180deg,#ffe28f,#efb838);color:#3a2400;border:1px solid #ffdc7d}
  .skl.c-rec{background:linear-gradient(180deg,#aed9ff,#5aa5ef);color:#04203a;border:1px solid #c4e6ff}
  .skl.c-con{background:linear-gradient(180deg,#abeec5,#4cc084);color:#03291a;border:1px solid #bcf3d2}
  .skl.c-deb{background:linear-gradient(180deg,#ffb4b4,#e36a6a);color:#3a0505;border:1px solid #ffc6c6}
  .skl.c-vw{background:linear-gradient(180deg,#dcbfff,#a87ce7);color:#1f0a3a;border:1px solid #e6d0ff}
  .skl.c-uni{background:linear-gradient(180deg,#ffeec2,#d9a53c);color:#2b1a00;border:1px solid #ffe3a8;
            box-shadow:0 0 8px rgba(255,205,110,.35)}
  .cmeta .skl.c-uni{display:inline-block;margin:5px 0 0;font-size:10.5px;line-height:1.6;padding:1px 7px}
  .noskill{color:#6d7688;font-size:12.5px}
  .sk-legend{align-items:center;gap:7px}
  .sk-legend b{color:#fff;margin-right:4px}
  .sk-legend .skl{margin:0}
  .sk-tip{color:#6d7688;font-size:12px}
</style>
'''


FILTER_JS = '''
<script id="filter-js">
(function(){
  var st={type:'all',dist:'all',pos:'all',gnd:'all',rar:'all',cx:'all',lv:'all',q:''};
  var rows=Array.prototype.slice.call(document.querySelectorAll('tbody tr[data-dist]'));
  if(!rows.length) return;
  var stat=document.getElementById('fstat');
  var qin=document.getElementById('fq');
  function inAll(tr){var s=tr.closest?tr.closest('section'):null;return !!(s&&s.classList.contains('allsec'));}
  function match(tr,soft){
    var tp=tr.getAttribute('data-type')||'';
    var d=tr.getAttribute('data-dist')||'通用', p=tr.getAttribute('data-pos')||'通用';
    var gd=tr.getAttribute('data-gnd')||'通用';
    var rr=tr.getAttribute('data-rar')||'';
    var cx=tr.getAttribute('data-cx')||'';
    var lv=parseInt(tr.getAttribute('data-lv'),10)||0;
    var cap=parseInt(tr.getAttribute('data-cap'),10)||50;
    if(st.type!=='all'&&tp!==st.type) return false;
    if(st.rar!=='all'&&rr!==st.rar) return false;
    if(st.dist!=='all'&&d.indexOf(st.dist)<0) return false;
    if(st.pos!=='all'&&p.indexOf(st.pos)<0) return false;
    /* 場地：只有「沙地」是正向條件；沒帶條件的卡草地沙地都能跑，歸「通用」 */
    if(st.gnd!=='all'&&gd.indexOf(st.gnd)<0) return false;
    if(st.cx!=='all'&&cx!==st.cx) return false;
    if(st.lv!=='all'){
      if(st.lv==='top'){ if(lv<cap) return false; }
      else if(lv>parseInt(st.lv,10)) return false;
    }
    if(st.q){
      /* 多詞：先要求全部命中；0 條時走軟模式（任一詞命中） */
      var okq=soft?(window.__HITS_ANY&&window.__HITS_ANY(st.q,[tr.textContent]))
                  :(window.__HITS2&&window.__HITS2(st.q,[tr.textContent]));
      if(!okq) return false;
    }
    return true;
  }
  var DIMS=[
    ['type','data-type','類型',['速度','力量','持久力','意志力','智力','友人團體'],{}],
    ['rar','data-rar','稀有',['SSR','SR','R'],{}],
    ['cx','data-cx','凸數',['0','1','2','3','4'],{'0':'0凸','1':'1凸','2':'2凸','3':'3凸','4':'滿破'}],
    ['dist','data-dist','距離',['短距','一哩','中距','長距','通用'],{}],
    ['pos','data-pos','腳質',['領頭','前列','居中','後追','通用'],{}],
    ['gnd','data-gnd','場地',['沙地','通用'],{}]
  ];
  function summarize(){
    var box=document.getElementById('fsumBody'); if(!box) return;
    var mode=document.body.classList.contains('mode-all'), vis=[];
    rows.forEach(function(tr){ if(tr.style.display!=='none'&&inAll(tr)===mode) vis.push(tr); });
    if(!vis.length){ box.innerHTML='<div class="dim empty">無符合條件的卡</div>'; return; }
    var html='';
    DIMS.forEach(function(d){
      var m={}, i, j, v;
      for(i=0;i<vis.length;i++){
        v=vis[i].getAttribute(d[1])||'通用';
        var vs=(d[0]==='dist'||d[0]==='pos')?v.split(/[／・]/):[v];   // 多條件卡分別計入
        for(j=0;j<vs.length;j++){ var k=vs[j]||'通用'; m[k]=(m[k]||0)+1; }
      }
      var extra=Object.keys(m).filter(function(k){return d[3].indexOf(k)<0}).sort();
      var keys=d[3].filter(function(k){return m[k]}).concat(extra);
      if(!keys.length) return;
      html+='<div class="dim"><b>'+d[2]+'</b>'+keys.map(function(k){
        return '<span>'+(d[4][k]||k)+'<i>'+m[k]+'</i></span>';
      }).join('')+'</div>';
    });
    box.innerHTML=html;
  }
  function apply(){
    var mode=document.body.classList.contains('mode-all'), n=0, soft=false;
    var multi=(st.q||'').split(/\\s+/).filter(function(x){return !!x;}).length>1;
    function run(sf){var tot=0,c=0;rows.forEach(function(tr){
      var ok=match(tr,sf); tr.style.display=ok?'':'none';
      if(ok){ tot++; if(inAll(tr)===mode) c++; }}); return {tot:tot,n:c};}
    var r=run(false);
    if(!r.tot&&multi){ r=run(true); soft=true; }
    n=r.n;
    document.querySelectorAll('section').forEach(function(sec){
      if(sec.classList.contains('allsec')) return;
      var own=sec.querySelectorAll('tbody tr[data-dist]');
      if(!own.length) return;
      var c=0;
      own.forEach(function(t){ if(t.style.display!=='none') c++; });
      sec.style.display=c?'':'none';
    });
    if(stat) stat.textContent='顯示 '+n+' / '+rows.length+' 張'+
      (soft?'（多詞沒有同時命中，已放寬為任一詞）':'');
    summarize();
  }
  Array.prototype.forEach.call(document.querySelectorAll('.fbtn'),function(b){
    if(!b.getAttribute('data-k')) return;
    b.addEventListener('click',function(){
      var k=b.getAttribute('data-k'), v=b.getAttribute('data-v');
      st[k]=v;
      Array.prototype.forEach.call(document.querySelectorAll('.fbtn[data-k="'+k+'"]'),function(x){
        x.classList.toggle('on', x===b);
      });
      apply();
    });
  });
  if(qin){
    var tmr=null;
    qin.addEventListener('input',function(){
      clearTimeout(tmr); tmr=setTimeout(function(){ st.q=qin.value.trim(); apply(); },120);
    });
  }
  Array.prototype.forEach.call(document.querySelectorAll('.modesw .fb'),function(b){
    b.addEventListener('click',function(){
      var m=b.getAttribute('data-mode');
      document.body.classList.toggle('mode-all', m==='all');
      Array.prototype.forEach.call(document.querySelectorAll('.modesw .fb'),function(x){
        x.classList.toggle('on', x===b);
      });
      apply();
    });
  });
  /* 清除篩選：恢復預設 */
  var clr=document.getElementById('fclear');
  if(clr) clr.addEventListener('click',function(){
    st.type='all';st.dist='all';st.pos='all';st.gnd='all';st.rar='all';st.cx='all';st.lv='all';st.q='';
    if(qin) qin.value='';
    Array.prototype.forEach.call(document.querySelectorAll('.fbtn[data-k]'),function(x){
      x.classList.toggle('on', x.getAttribute('data-v')==='all');
    });
    apply();
  });
  window.__FILTER_APPLY=apply;

  /* 技能說明浮層由 _ui 統一注入（懸停顯示） */
  apply();
})();
</script>
'''


EDIT_CSS = '''
<style id="edit-css">
.mlb.edcx{cursor:pointer;border-bottom:1px dashed rgba(255,255,255,.3)}
.mlb.edcx:hover{color:#ffe6b0;border-bottom-color:#ffe6b0}
.edpop{position:fixed;z-index:200;background:#151b23;border:1px solid #3a4657;border-radius:10px;
  padding:10px 12px;box-shadow:0 10px 28px rgba(0,0,0,.55);min-width:210px}
.edhd{font-size:11.5px;color:#9fb0c6;margin-bottom:8px;letter-spacing:.5px}
.edrow{display:flex;gap:6px;flex-wrap:wrap;align-items:center}
.edbtn{background:#1d2530;border:1px solid #3a4657;color:#cfd8e3;border-radius:6px;
  padding:4px 9px;font-size:12px;cursor:pointer}
.edbtn:hover{border-color:#6f8aa8}
.edbtn.on{background:#2f3d4f;border-color:#8fb0d0;color:#ffe6b0}
.edsel{background:#1d2530;border:1px solid #3a4657;color:#cfd8e3;border-radius:6px;
  padding:4px 6px;font-size:12px}
#edtoast{position:fixed;left:50%;bottom:34px;transform:translateX(-50%) translateY(12px);
  background:rgba(24,32,42,.96);border:1px solid #40506a;color:#e6eef8;border-radius:9px;
  padding:9px 16px;font-size:12.5px;letter-spacing:.4px;opacity:0;pointer-events:none;
  transition:opacity .2s,transform .2s;z-index:400;box-shadow:0 10px 26px rgba(0,0,0,.5)}
#edtoast.on{opacity:1;transform:translateX(-50%)}
</style>
'''

EDIT_JS = '''
<script id="edit-js">
(function(){
  var MAT=window.CARDMAT||{}, box=null, cur=null;
  function el(t,cls,txt){var d=document.createElement(t);if(cls)d.className=cls;if(txt!=null)d.textContent=txt;return d;}
  function toast(msg){
    if(window.UI&&UI.toast){UI.toast(msg,2600);return;}
    var t=document.getElementById('edtoast');
    if(!t){t=el('div');t.id='edtoast';document.body.appendChild(t);}
    t.textContent=msg;t.className='on';
    clearTimeout(t._t);t._t=setTimeout(function(){t.className='';},2600);
  }
  function close(){if(box){box.remove();box=null;cur=null;}}
  function cxAnchor(a){
    if(a&&a.dataset&&a.dataset.rcap)return a;
    var tr=a&&a.closest?a.closest('tr'):null;
    return tr?tr.querySelector('.edcx'):null;
  }
  function rcapOf(a){var m=cxAnchor(a);return m&&m.dataset.rcap?parseInt(m.dataset.rcap,10):50;}
  function rbaseOf(a){var m=cxAnchor(a);return m&&m.dataset.rbase?parseInt(m.dataset.rbase,10):30;}
  function capOf(a,cx){return Math.min(rbaseOf(a)+5*(cx|0), rcapOf(a));}
  function lvOf(a){
    var m=cxAnchor(a);
    return capOf(a,m?(parseInt(m.dataset.cx,10)||0):0);
  }
  function cxOf(a){var m=cxAnchor(a);return m?(parseInt(m.dataset.cx,10)||0):0;}
  function paint(tr,key,lv,cx){
    var mlb=tr.querySelector('.edcx'), lvsp=tr.querySelector('.lv');
    var cap=capOf(mlb||lvsp,cx), use=cap;
    if(mlb){mlb.dataset.cx=cx;mlb.dataset.cap=cap;mlb.textContent=(cx===4?'滿破':cx+'凸');}
    if(lvsp){
      lvsp.dataset.lv=cap;lvsp.dataset.cap=cap;lvsp.textContent='Lv'+cap;
      lvsp.className='lv';
    }
    tr.dataset.cx=cx;tr.dataset.lv=cap;tr.dataset.cap=cap;
    var tab=MAT[key]||{}, best=null;
    for(var k in tab){var n=parseInt(k,10);if(n<=use&&(best===null||n>best))best=n;}
    var b=(best!==null?tab[best]:{})||{};
    /* 欄位序：0卡片 1評級 2腳質 3距離 4場地 5稀有/凸 6友情 7幹勁 8訓練 … */
    [['友情',6,30],['幹勁',7,30],['訓練效果',8,8]].forEach(function(p){
      var td=tr.children[p[1]]; if(!td)return;
      var v=b[p[0]];
      if(v==null||!v){td.className='num dim';td.textContent='–';return;}
      var n=Math.round(v*100)/100;
      td.className='num'+(n>=p[2]?' hi':'');
      td.textContent=(''+n);
    });
  }
  function save(anchor,lv,cx,force){
    var key=anchor.dataset.key||'';
    var parts=key.split('|');
    var tr=anchor.closest('tr');
    /* Q128：等級自動跟隨凸數，寫回一律送凸數對應等級 */
    var cap=capOf(anchor,cx); lv=cap;
    var tag='Lv'+lv+'·'+(cx===4?'滿破':cx+'凸');
    var done=function(){paint(tr,key,lv,cx);};
    if(!window.fetch){done();close();toast('已寫回 '+tag);return;}
    window.fetch('http://127.0.0.1:8472/api/set-card',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({name:parts[0]||'',title:parts[1]||'',lv:lv,cx:cx,force:!!force})})
      .then(function(r){return r.json();}).then(function(j){
        if(j&&j.ok===false){toast('未寫回：'+(j.err||'服務拒絕'));return;}
        done();
        if(j&&j.busy){
          if(window.confirm('已有重建在跑。\\n是否中止目前的重建，按最新狀態重跑？（最多等 60 秒）')){
            save(anchor,lv,cx,true);
          }else{
            close();toast('已寫回 '+tag+'；目前重建繼續，這次改動稍後生效');
          }
          return;
        }
        close();
        if(j&&j.aborted){toast('已中止目前重建，正在按最新狀態重跑…');return;}
        if(j&&j.no_rebuild){toast('已寫回 '+tag+'；'+(j.reason||'未達重建條件'));return;}
        if(j&&j.rebuilding){toast('已寫回 '+tag+'；已觸發重建（約 15 秒）');return;}
        toast('已寫回 '+tag);
      }).catch(function(e){done();close();toast('已寫回 '+tag+'（本地預覽；連不上服務）');});
  }
  function open(anchor){
    close(); cur=anchor;
    box=el('div','edpop');
    box.appendChild(el('div','edhd','設定凸數（目前 '+anchor.dataset.cx+'）'));
    var row=el('div','edrow');
    var pick=parseInt(anchor.dataset.cx,10)||0, btns=[];
    var hint=el('div',null,'');
    hint.style.cssText='padding:6px 2px 0;font-size:12.5px;color:#8b97a8';
    var refresh=function(){
      for(var j=0;j<btns.length;j++) btns[j].className='edbtn'+(j===pick?' on':'');
      var cap=capOf(anchor,pick);
      hint.textContent='Lv'+cap+'（'+(pick===4?'滿破':pick+'凸')+'）　等級自動跟隨，不可手改';
    };
    for(var i=0;i<=4;i++){
      (function(v){
        var b=el('button','edbtn',v===4?'滿破':v+'凸');
        b.onclick=function(){pick=v;refresh();};
        btns.push(b); row.appendChild(b);
      })(i);
    }
    var okcx=el('button','edbtn on','套用');
    okcx.onclick=function(){
      save(anchor,capOf(anchor,pick),pick);
    };
    row.appendChild(okcx);
    box.appendChild(row);
    box.appendChild(hint);
    refresh();
    document.body.appendChild(box);
    var r=anchor.getBoundingClientRect();
    box.style.left=Math.max(8,Math.min(r.left,window.innerWidth-box.offsetWidth-8))+'px';
    box.style.top=(r.bottom+6)+'px';
  }
  document.addEventListener('click',function(e){
    var t=e.target.closest?e.target.closest('.edcx'):null;
    if(!t){ if(box&&!e.target.closest('.edpop'))close(); return; }
    if(t===cur){close();return;}
    open(t);
    e.stopPropagation();
  });
  window.addEventListener('scroll',close,{passive:true});
})();
</script>
'''




def search_row():
    """搜尋框：沿用配卡百科選卡彈窗的比對口徑（__HIT：簡繁歸一＋跳字）。"""
    return ('<div class="frow"><span class="flab">搜尋</span>'
            '<input class="fsearch" id="fq" autocomplete="off" '
            'placeholder="卡名／馬娘名／技能／加成（空白分隔多詞：先全含，沒結果自動放寬為任一詞，如：小栗帽 歌劇）"></div>')


def _fbtn(kind, tok, disp):
    return '<button class="fbtn" data-k="%s" data-v="%s">%s</button>' % (kind, tok, disp)


def cx_row():
    out = ['<div class="frow"><span class="flab">凸數</span>'
           '<button class="fbtn on" data-k="cx" data-v="all">全部</button>']
    for i in range(5):
        out.append(_fbtn("cx", str(i), "滿破" if i == 4 else "%d凸" % i))
    out.append('</div>')
    return "".join(out)


def lv_row():
    out = ['<div class="frow"><span class="flab">等級</span>'
           '<button class="fbtn on" data-k="lv" data-v="all">全部</button>']
    # 檔位對齊凸數上限（R 20起／SR 25起／SSR 30起，每凸 +5，滿級 R40／SR45／SSR50）
    for n in (20, 25, 30, 35, 40, 45):
        out.append(_fbtn("lv", str(n), str(n)))
    out.append(_fbtn("lv", "top", "滿級") + '</div>')
    return "".join(out)


def facet_row(kind, label, facets, cards_):
    out = ['<button class="fbtn on" data-k="%s" data-v="all">全部</button>' % kind]
    for tok, disp in facets:
        out.append(_fbtn(kind, tok, disp))
    return '<div class="frow"><span class="flab">%s</span>%s</div>' % (label, "".join(out))


def type_row(lib):
    out = ['<button class="fbtn on" data-k="type" data-v="all">全部</button>']
    for key, _, _ in GROUPS:
        out.append(_fbtn("type", key, TITLE[key]))
    # 清除鈕靠右，與類型標籤同一行
    out.append('<button class="fbtn" id="fclear" style="margin-left:auto">清除篩選・恢復預設</button>')
    return '<div class="frow"><span class="flab">類型</span>%s</div>' % "".join(out)


def rarity_row(cards_):
    out = ['<button class="fbtn on" data-k="rar" data-v="all">全部</button>']
    for r in ("SSR", "SR", "R"):
        out.append(_fbtn("rar", r, r))
    return '<div class="frow"><span class="flab">稀有</span>%s</div>' % "".join(out)


def pct(v):
    if v is None or v == "":
        return None
    s = str(v).strip()
    m = re.search(r"-?\d+(?:\.\d+)?", s)
    return float(m.group(0)) if m else None


# ── 支援效果按 GameTora 等級曲線還原（與配卡百科同口徑）──
_sup_all = []
try:
    _sup_all = json.load(open(SUP, encoding="utf-8"))
except Exception:
    _sup_all = []
SUP_BY_KEY = {}
EFF_ID_NAME = {}
for _s0 in _sup_all:
    SUP_BY_KEY[(_s0.get("name"), _s0.get("title"))] = _s0
    for _e0 in (_s0.get("effects") or []):
        EFF_ID_NAME.setdefault(_e0.get("id"), _e0.get("name"))

# 效果 id→台服名（完整表，供固有加成換算）
EFFECT_META = {}
try:
    for _m0 in json.load(open(os.path.join(BASE, "gametora_data", "_data", "support_effects.json"),
                              encoding="utf-8")):
        EFFECT_META[_m0.get("id")] = _m0.get("name_tw") or _m0.get("name_en")
except Exception:
    pass


def canon_eff(nm):
    nm = str(nm or "")
    if not nm:
        return None
    if "訓練效果" in nm:
        return "訓練效果"
    if "友情" in nm:
        return "友情"
    if "幹勁" in nm:
        return "幹勁"
    if "擅長" in nm or "得意" in nm:
        return "擅長率"
    if "靈感" in nm and "Lv" in nm:
        return "靈感Lv"
    if "靈感" in nm:
        return "靈感"
    if "初期情誼" in nm or "羈絆" in nm:
        return "初期情誼"
    if "競賽" in nm:
        return "競賽"
    if "粉絲" in nm:
        return "粉絲"
    if "初期技能Pt" in nm:
        return "初期技能Pt"
    if "Pt" in nm:
        return "技能Pt"
    if "初期" in nm:
        return "初期屬性"
    if any(x in nm for x in ("速度", "持久", "力量", "意志", "智力")) and "加成" in nm:
        return "屬性加成"
    return None


def _lv_val(e, lv):
    lvs = e.get("levels") or {}
    v = lvs.get(str(int(lv)))
    if v is None:
        ks = sorted(int(k) for k in lvs if str(k).isdigit() and int(k) <= int(lv))
        v = lvs.get(str(ks[-1])) if ks else 0
    return float(v or 0)


_BONUS_CACHE = {}


def bonus_at(c):
    """該卡『目前等級』下的實際支援效果；查無此卡才回退卡庫加成。"""
    key = (c.get("名稱"), c.get("卡名"), str(c.get("目前等級")))
    if key in _BONUS_CACHE:
        return _BONUS_CACHE[key]
    lv = 0
    m = re.search(r"(\d+)", str(c.get("目前等級") or ""))
    if m:
        lv = int(m.group(1))
    s = SUP_BY_KEY.get((c.get("名稱"), c.get("卡名")))
    out = {}
    if s and lv:
        for e in (s.get("effects") or []):
            k = canon_eff(e.get("name"))
            if k:
                out[k] = out.get(k, 0.0) + _lv_val(e, lv)
        # 固有：按實際數值併入（101 型取達標時獲得的效果與數值）
        uq = s.get("unique") or {}
        if lv >= float(uq.get("level") or 0):
            for r in (uq.get("raw") or []):
                if r.get("type") == 101:
                    for tf, vf in ((r.get("value_1"), r.get("value_2")),
                                   (r.get("value_3"), r.get("value_4"))):
                        eid = tf
                        nm = EFFECT_META.get(eid) or EFF_ID_NAME.get(eid)
                        k = canon_eff(nm)
                        if k and vf:
                            out[k] = out.get(k, 0.0) + float(vf)
                    continue
                nm = EFFECT_META.get(r.get("type")) or EFF_ID_NAME.get(r.get("type"))
                k = canon_eff(nm)
                if k and r.get("value"):
                    out[k] = out.get(k, 0.0) + float(r.get("value") or 0)
    if not out:
        for k, v in (c.get("加成") or {}).items():
            ck = canon_eff(k)
            if ck:
                out[ck] = out.get(ck, 0.0) + pct(v)
    _BONUS_CACHE[key] = out
    return out


def num_cell(v, hi_at):
    n = pct(v)
    if n is None:
        return '<td class="num dim">–</td>'
    txt = ("%g" % n)
    cls = "num hi" if n >= hi_at else "num"
    return f'<td class="{cls}">{txt}</td>'


def load_skills():
    """技能名 -> {cost, rarity, id}；含去 ○◎× 的別名"""
    m = {}
    try:
        data = json.load(open(SKILLS, encoding="utf-8"))
    except Exception as e:
        print("skills.json 讀取失敗", e)
        return m
    for s in data:
        nm = s.get("name")
        if not nm:
            continue
        rec = {"cost": s.get("cost"), "rarity": s.get("rarity"), "id": s.get("id"),
               "desc": s.get("desc") or "", "name": nm, "iconid": s.get("iconid")}
        m[nm] = rec
        m.setdefault(nm.rstrip("○◎×"), rec)
    return m


# 技能底色 = 遊戲內效果類型（不是稀有度）；稀有度另用右上角金星表示
CON_KEYS = ("場地", "賽場", "晴天", "陰天", "雨天", "下雪", "雪", "沙浴", "賽馬娘",
            "閘位", "內側", "外側", "彎道", "直線", "上坡", "下坡", "坡", "距離",
            "檔位", "腳質", "跑法", "季節", "天氣")
DEB_KEYS = ("焦躁", "遲疑", "奪取", "變得不擅長", "牽制", "干擾", "束縛", "使盡", "下降", "妨害")


def skill_cat(sk):
    """技能類型：統一走 _skill_style，勿在本檔另建副本。"""
    return _skill_style.cat_of(sk)
def esc(s):
    return (s or "").replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;")


def skill_chips(text, smap):
    t = (text or "").strip()
    if not t:
        return ""
    if t == "無支援靈感技能":
        return '<span class="noskill">無支援靈感技能</span>'
    out = []
    for raw in re.split(r"[／/、]", t):
        nm = raw.strip()
        if not nm:
            continue
        sk = smap.get(nm) or smap.get(nm.rstrip("○◎×"))
        cat, gold = skill_cat(sk)
        cls = "skl c-%s%s" % (cat, " gold" if gold else "")
        out.append('<span class="%s" data-t="%s" data-desc="%s">%s</span>'
                   % (cls, _skill_style.label_of(cat), esc((sk or {}).get("desc", "")), nm))
    return "".join(out)


def build_id_map():
    m = {}
    try:
        data = json.load(open(SUP, encoding="utf-8"))
    except Exception:
        return m
    for x in data:
        nm = x.get("name")
        ti = (x.get("title") or "").strip()
        if nm:
            m[(nm, ti)] = x.get("id")
            m.setdefault((nm, ""), x.get("id"))
    return m


def card_id(c, imap):
    nm = c.get("名稱", "")
    ti = (c.get("卡名") or "").strip()
    if (nm, ti) in imap:
        return imap[(nm, ti)]
    # 模糊：同角色同稀有度、title 去掉符號後相同
    key = re.sub(r"[\[\]【】☆♪～~！!？?・\s]", "", ti)
    for (n2, t2), i2 in imap.items():
        if n2 == nm and t2 and re.sub(r"[\[\]【】☆♪～~！!？?・\s]", "", t2) == key:
            return i2
    return None


def ensure_cover(cid):
    if not cid:
        return None
    p = os.path.join(SUPP_DIR, f"{cid}.png")
    if os.path.exists(p) and os.path.getsize(p) > 2000:
        return cid
    data = gametora.fetch_support_cover(cid, timeout=30, min_size=2000)
    if not data:
        print("cover fail", cid, "no data")
        return None
    try:
        os.makedirs(SUPP_DIR, exist_ok=True)
        open(p, "wb").write(data)
        return cid
    except Exception as e:
        print("cover fail", cid, e)
        return None


def extra_bonus(c):
    """其餘支援效果（擅長／靈感／情誼／競賽／粉絲／Pt／屬性），與配卡百科同口徑。"""
    b = bonus_at(c)
    out = []
    if b.get("擅長率"):
        out.append("擅長+%g" % b["擅長率"])
    if b.get("靈感"):
        out.append("靈感%g%%" % b["靈感"])
    if b.get("靈感Lv"):
        out.append("靈感Lv%g" % b["靈感Lv"])
    if b.get("初期情誼"):
        out.append("情誼+%g" % b["初期情誼"])
    if b.get("競賽"):
        out.append("競賽%g%%" % b["競賽"])
    if b.get("粉絲"):
        out.append("粉絲%g%%" % b["粉絲"])
    if b.get("技能Pt"):
        out.append("Pt+%g" % b["技能Pt"])
    if b.get("初期技能Pt"):
        out.append("初Pt+%g" % b["初期技能Pt"])
    if b.get("初期屬性"):
        out.append("初屬+%g" % b["初期屬性"])
    if b.get("屬性加成"):
        out.append("屬性+%g" % b["屬性加成"])
    return "　".join(out)


_SKIP_MARKS = ("才", "條", "滿破", "半血", "僅", "須", "仍", "不", "會")
_LV_NOTE = re.compile(r"Lv\s*\d*\s*(起|開|才|為)")
_TOKEN_RE = re.compile(
    r"^(友情加成|幹勁效果|訓練效果|擅長率|擅長|初期情誼|初期速度|初期持久|初期力量|初期意志|初期智力"
    r"|靈感Lv|靈感率|靈感|競賽加成|競賽|粉絲加成|粉絲|技能Pt|初期技能Pt|初期屬性|屬性加成|支援協力|羈絆"
    r"|速度加成|持久力加成|力量加成|意志力加成|智力加成)"
    r"(量條|提升|量|開放)*(提升)?[0-9+\.%％]*$")


def effects_text(c):
    """按還原後的支援效果拼一行數值摘要（與左側三欄＋其他加成同源）。"""
    b = bonus_at(c)
    out = []

    def add(k, fmt):
        v = b.get(k)
        if v:
            out.append(fmt % v)

    add("訓練效果", "訓練效果%g%%")
    add("友情", "友情加成%g%%")
    add("幹勁", "幹勁效果%g%%")
    return "、".join(out)


def _is_num_summary(t):
    """判斷是否為可重算的純數值摘要（含手寫說明的一律不動）。"""
    if not t or not re.search(r"\d", t):
        return False
    if any(m in t for m in _SKIP_MARKS) or _LV_NOTE.search(t):
        return False
    # 「固有Lv30開」這類說明要保留；「（+固有10%）」只是拆解寫法，可重算
    if "固有" in t and not re.search(r"固有[^）)]*[）)]", t):
        return False
    toks = [re.sub(r"[（(][^）)]*[）)]", "", x) for x in re.split(r"[、／，,/]", t) if x]
    return bool(toks) and all(_TOKEN_RE.match(x) for x in toks)


def use_text(c):
    """用途欄：描述保留，末尾數值摘要改用 GameTora 還原值，避免與左側欄位對不上。"""
    txt = (c.get("用途") or "").strip()
    if not txt:
        return effects_text(c)
    parts = txt.split("；")
    if len(parts) < 2:
        return effects_text(c) if _is_num_summary(txt) else txt
    head, tail = "；".join(parts[:-1]), parts[-1]
    if _is_num_summary(tail):
        new = effects_text(c)
        return (head + "；" + new) if new else head
    return txt


def uni_name(c):
    """固有加成名稱＝卡名（遊戲內固有效果以卡名顯示，去掉 []）。"""
    return re.sub(r"^[\[【]|[\]】]$", "", (c.get("卡名") or "").strip())


def uni_chip(c):
    s = SUP_BY_KEY.get((c.get("名稱"), c.get("卡名")))
    uq = (s or {}).get("unique") or {}
    nm = uni_name(c)
    txt = (uq.get("text") or "").strip()
    if not txt:
        return '<span class="noskill">–</span>'
    lv = uq.get("level")
    desc = ("Lv%g 解鎖｜" % lv if lv else "") + txt
    return '<span class="skl c-uni" data-desc="%s">%s</span>' % (esc(desc), nm)


def card_matrix(c):
    """等級階梯 → 支援效果分項；凸數只決定等級上限，因此按等級存一份即可。"""
    if not SUP_BY_KEY.get((c.get("名稱"), c.get("卡名"))):
        return {}
    out = {}
    for lv in (1, 10, 20, 30, 35, 40, 45, 50):
        tmp = dict(c)
        tmp["目前等級"] = "Lv%d" % lv
        try:
            b = bonus_at(tmp)
        except Exception:
            b = {}
        out[str(lv)] = {k: round(v, 2) for k, v in b.items() if v}
    return out


def _kc_txt(c, kcmap):
    """關鍵凸：由 _kc.json 取值，4 → 滿破，0–3 → N凸，查不到 → —。"""
    if not kcmap:
        return "—"
    name = c.get("名稱") or ""
    title = (c.get("卡名") or "").strip()
    keys = [name + "|" + title]
    if title.startswith("[") and title.endswith("]"):
        keys.append(name + "|" + title[1:-1])
    else:
        keys.append(name + "|[" + title + "]")
    v = None
    for k in keys:
        if k in kcmap:
            v = kcmap[k]
            break
    try:
        n = int(v)
    except Exception:
        return "—"
    if n < 0:
        return "—"
    return "滿破" if n == 4 else "%d凸" % n


def _ground_of(s):
    """由支援靈感的條件反推場地；沒有 ground_type 條件的視為通用（草地沙地都能跑）。"""
    g = set()
    for sk in (s.get("hint_skills") or []):
        cc = ""
        for c in (sk.get("conditions") or []):
            cc += " %s %s" % (c.get("condition") or "", c.get("precondition") or "")
        for x in re.findall(r"ground_type==(\d)", cc):
            g.add(int(x))
    lab = {1: "草地", 2: "沙地"}
    return "／".join(lab[x] for x in sorted(g) if x in lab) if g else "通用"


def _panel_score(b, price):
    """支援效果 → 面板分（單價表取自 評分標準.json 的 effect_price）。"""
    p = 0.0
    for k, x in (b or {}).items():
        if not x:
            continue
        r = price.get(k)
        if not r:
            continue
        if r["type"] == "linear":
            p += x * r["rate"]
        else:
            prev = 0.0
            for cap, w in r["bands"]:
                if x <= prev:
                    break
                p += (min(x, cap) - prev) * w
                prev = cap
            if x > prev:
                p += (x - prev) * r["bands"][-1][1]
    return p


def row_html(c, imap, smap, kcmap=None, typ="", gmap=None, tcls=""):
    cid = card_id(c, imap)
    cid = ensure_cover(cid) or cid
    rar = c.get("稀有", "")
    bcls = "thw ssr" if rar == "SSR" else "thw sr"
    img = (f'<span class="{bcls}"><img class="thumb" src="{thumb_src(cid, "cards")}" alt="" loading="lazy"></span>'
           if cid else "")
    rcls = "rar ssr" if rar == "SSR" else "rar"
    tam = c.get("凸數", 0) or 0
    tam_txt = "滿破" if tam == 4 else (c.get("凸數文字") or f"{tam}凸")
    # Q128：台服週年後不再看實際等級，自有卡等級一律由凸數換算
    cap_now = cap_of(rar, tam)
    lv_n = cap_now
    lv_cls = "lv"
    _editor_key = esc("%s|%s" % (c.get("名稱", ""), c.get("卡名", "")))
    tam_html = (f'<span class="mlb edcx" data-key="{_editor_key}" data-cx="{tam}"'
                f' data-rbase="{RAR_BASE.get(str(rar).upper(), 30)}"'
                f' data-rcap="{RAR_CAP.get(str(rar).upper(), 50)}"'
                f' title="點擊設定凸數（等級自動跟隨：上限 Lv{cap_now}）">{tam_txt}</span>')
    lv_span = (f' <span class="{lv_cls}" data-key="{_editor_key}" data-lv="{lv_n}"'
               f' data-cap="{cap_now}" title="等級自動跟隨凸數（上限 Lv{cap_now}）">Lv{lv_n}</span>')
    _bc = dict(c); _bc["目前等級"] = "Lv%d" % lv_n
    b = bonus_at(_bc)
    _e = lambda k: (b.get(k) or None)
    g = lambda k: (c.get("評級") or "C")
    grade = c.get("評級") or "C"
    gcls = grade.replace("+", "\\+")
    # 劇本評級：別看兩眼只寫單一 S+——這裡把「其他副本」的檔位一併標在徽章下面
    _sgm = c.get("劇本評級") if isinstance(c.get("劇本評級"), dict) else {}
    gsub = ""
    if _sgm:
        _parts = [("%s %s" % ("其他副本" if _k == "其他" else _k, _v))
                  for _k, _v in _sgm.items() if _v]
        gsub = ('<span style="display:block;font-size:10.5px;color:#8b97a8;margin-top:2px;font-weight:400">'
                '%s</span>' % esc("／".join(_parts)))
    dist = c.get("距離") or "通用"
    pos = c.get("腳質") or "通用"
    kcx = _kc_txt(c, kcmap)
    gnd = (gmap or {}).get("%s|%s" % (c.get("名稱", ""), c.get("卡名", "")), "通用")
    return f'''<tr data-type="{typ}" data-dist="{dist}" data-pos="{pos}" data-gnd="{gnd}" data-rar="{rar}" data-cx="{tam}" data-lv="{lv_n}" data-cap="{cap_now}">
        <td><div class="cwrap">{img}<div class="cmeta"><span class="cardname">{c.get("卡名","")}</span><span class="cardchar">{c.get("名稱","")}</span>{uni_chip(c)}<span class="typetag {tcls}" data-nm="{typ}型" data-desc="{esc(SUP_TYPE_DESC.get(typ, ""))}">{typ}</span></div></div></td>
        <td class="grade"><span class="gb" data-g="{grade or "—"}">{grade or "—"}</span>{gsub}</td>
        <td class="pos">{pos}</td>
        <td class="dist">{dist}</td>
        <td class="gnd{' sand' if '沙地' in gnd else ''}">{gnd}</td>
        <td class="rcx"><span class="{rcls}">{rar}</span><br>{tam_html}{lv_span}</td>
        {num_cell(_e("友情"), 30)}
        {num_cell(_e("幹勁"), 30)}
        {num_cell(_e("訓練效果"), 8)}
        <td class="small">{extra_bonus(c)}</td>
        <td class="skc">{skill_chips(c.get("技能方向",""), smap)}</td>
        <td class="small">{c.get("升級建議","")}</td>
        <td class="kc"><span class="kcx{' none' if kcx == '—' else ''}">{kcx}</span></td>
      </tr>
'''


# ══════════════════════════════════════════════════════════════
# 總庫全部卡庫（SSR／SR／R）：無評級、無升級建議、無關鍵凸
# ══════════════════════════════════════════════════════════════
TYPE_ORDER = ["速度", "持久力", "力量", "意志力", "智力", "友人團體"]
RAR_RANK = {"SSR": 0, "SR": 1, "R": 2}
# 等級起點依稀有度：R 20／SR 25／SSR 30，每凸 +5（上限 R 40／SR 45／SSR 50）
STYLE_NM = {1: "領頭", 2: "前列", 3: "居中", 4: "後追"}
DIST_NM = {1: "短距", 2: "一哩", 3: "中距", 4: "長距"}
# 效果短碼：把 key 壓成 0-13，ALLMAT 體積可減一個量級
EFF_CODE = {"友情": 0, "幹勁": 1, "訓練效果": 2, "擅長率": 3, "靈感": 4, "靈感Lv": 5,
            "初期情誼": 6, "競賽": 7, "粉絲": 8, "技能Pt": 9, "初期技能Pt": 10,
            "初期屬性": 11, "屬性加成": 12, "支援協力": 13}


# ── 術語浮層：支援卡類型與效果欄的定義（懸停即說明，不占版面）──
SUP_TYPE_DESC = {
    "速度": "綁定「速度」訓練。只有在速度訓練時一起練（友情練習）才觸發友情加成。",
    "持久力": "綁定「持久力」訓練。只有在持久力訓練時一起練（友情練習）才觸發友情加成。",
    "力量": "綁定「力量」訓練。只有在力量訓練時一起練（友情練習）才觸發友情加成。",
    "意志力": "綁定「意志力」訓練。只有在意志力訓練時一起練（友情練習）才觸發友情加成。",
    "智力": "綁定「智力」訓練。只有在智力訓練時一起練（友情練習）才觸發友情加成。",
    "友人團體": "友人／團體型：不綁定訓練，價值在情誼事件、幹勁調整與各種增益，通常不計入訓練加成。",
}
EFF_TIP = {"友情": "友情加成", "幹勁": "幹勁效果", "訓練": "訓練效果"}
OTHER_KEYS = ("擅長率", "靈感發生率", "靈感Lv", "初期情誼", "競賽加成",
              "粉絲加成", "技能Pt", "初期屬性", "屬性加成")


def th_tip(cls, key, label=None, style=""):
    """表頭帶術語浮層：data-nm 為全名、data-desc 為定義（文案取自 _glossary）。"""
    if key == "其他加成":
        nm = "其他加成"
        d = "；".join("%s＝%s" % (k, glide.of(k)) for k in OTHER_KEYS)
    else:
        nm = EFF_TIP[key]
        d = glide.of(nm)
    return ('<th class="%s"%s data-nm="%s" data-desc="%s">%s</th>'
            % (cls, (' style="%s"' % style) if style else "", esc(nm), esc(d), label or key))


def _type_nm(t):
    t = (t or "").strip()
    return "友人團體" if t in ("友人", "團體", "团队", "團隊") else t


def _hint_tags(s):
    """由支援靈感的條件反推腳質／距離標籤；沒有條件就是通用。"""
    st, ds = set(), set()
    for sk in (s.get("hint_skills") or []):
        cc = ""
        for c in (sk.get("conditions") or []):
            cc += " %s %s" % (c.get("condition") or "", c.get("precondition") or "")
        for x in re.findall(r"running_style==(\d)", cc):
            st.add(int(x))
        for x in re.findall(r"distance_type==(\d)", cc):
            ds.add(int(x))
    pos = "／".join(STYLE_NM[x] for x in sorted(st)) if st else "通用"
    dis = "／".join(DIST_NM[x] for x in sorted(ds)) if ds else "通用"
    return pos, dis


def bonus_of(s, lv):
    """指定等級下的支援效果（與配卡百科同一套等級曲線與固有換算）。"""
    out = {}
    for e in (s.get("effects") or []):
        k = canon_eff(e.get("name"))
        if k:
            out[k] = out.get(k, 0.0) + _lv_val(e, lv)
    uq = s.get("unique") or {}
    if lv >= float(uq.get("level") or 0):
        for r in (uq.get("raw") or []):
            if r.get("type") == 101:
                for tf, vf in ((r.get("value_1"), r.get("value_2")),
                               (r.get("value_3"), r.get("value_4"))):
                    nm = EFFECT_META.get(tf) or EFF_ID_NAME.get(tf)
                    k = canon_eff(nm)
                    if k and vf:
                        out[k] = out.get(k, 0.0) + float(vf)
                continue
            nm = EFFECT_META.get(r.get("type")) or EFF_ID_NAME.get(r.get("type"))
            k = canon_eff(nm)
            if k and r.get("value"):
                out[k] = out.get(k, 0.0) + float(r.get("value") or 0)
    return out


def extra_text(b):
    out = []
    for k, fmt in (("擅長率", "擅長+%g"), ("靈感", "靈感%g%%"), ("靈感Lv", "靈感Lv%g"),
                   ("初期情誼", "情誼+%g"), ("競賽", "競賽%g%%"), ("粉絲", "粉絲%g%%"),
                   ("技能Pt", "Pt+%g"), ("初期技能Pt", "初Pt+%g"),
                   ("初期屬性", "初屬+%g"), ("屬性加成", "屬性+%g"), ("支援協力", "協力%g%%")):
        v = b.get(k)
        if v:
            out.append(fmt % v)
    return "　".join(out)


def all_cards():
    out = []
    for s in _sup_all:
        if s.get("rarity") not in ("SSR", "SR", "R"):
            continue
        if not (s.get("release_zh_tw") or ""):
            continue            # 台服未實裝的不列
        out.append(s)
    out.sort(key=lambda s: (TYPE_ORDER.index(_type_nm(s.get("type")))
                            if _type_nm(s.get("type")) in TYPE_ORDER else 9,
                            RAR_RANK.get(s.get("rarity"), 9),
                            s.get("release_zh_tw") or ""))
    return out


def all_cap(cx, rar):
    key = str(rar or "SSR").upper()
    return min(RAR_BASE.get(key, 30) + 5 * max(0, min(4, int(cx))), RAR_CAP.get(key, 50))


def uni_chip_s(s):
    """總庫卡的固有加成標籤（與自有卡同款 c-uni）。"""
    uq = s.get("unique") or {}
    nm = re.sub(r"^[\[【]|[\]】]$", "", (s.get("title") or "").strip())
    txt = (uq.get("text") or "").strip()
    if not txt:
        return '<span class="noskill">–</span>'
    lv = uq.get("level")
    desc = ("Lv%g 解鎖｜" % lv if lv else "") + txt
    return '<span class="skl c-uni" data-desc="%s">%s</span>' % (esc(desc), nm)


def row_all_html(s, smap, typ_cls, score=None):
    rar = s.get("rarity")
    typ = _type_nm(s.get("type"))
    pos, dis = _hint_tags(s)
    gnd = _ground_of(s)
    key = esc("%s|%s" % (s.get("name"), s.get("title") or ""))
    # 預設凸數：SSR 4、SR 3、R 2（各自等級上限）
    cx0 = {"SSR": 4, "SR": 3, "R": 2}.get(rar, 4)
    lv0 = all_cap(cx0, rar)
    b = bonus_of(s, lv0)
    skills = [sk.get("name") for sk in (s.get("hint_skills") or []) if sk.get("name")]
    txt = " 、".join(skills[:8]) or "無支援靈感技能"
    btns = []
    for i in range(5):
        off = "" if i <= cx0 else " disabled"
        btns.append('<button data-cx="%d"%s%s>%s</button>'
                    % (i, ' class="on"' if i == cx0 else "", off,
                       "滿" if i == 4 else str(i)))
    name_t = (s.get("title") or "").strip()
    imgcls = "thw ssr" if rar == "SSR" else ("thw sr" if rar == "SR" else "thw")
    thumb = ('<span class="%s"><img class="thumb" src="%s" alt="" loading="lazy"></span>'
             % (imgcls, thumb_src(s.get("id"))))
    _sc = "" if score is None else "%.1f" % score
    return ('<tr data-mkey="%s" data-dist="%s" data-pos="%s" data-gnd="%s" data-rar="%s" data-cx="%d" data-lv="%d" data-cap="%d" data-type="%s" data-sc="%s">'
            '<td><div class="aC">%s'
            '<div class="cmeta"><span class="cardname">%s</span>'
            '<span class="cardchar">%s</span>%s'
            '<span class="typetag %s" data-nm="%s型" data-desc="%s">%s</span></div></div></td>'
            '<td class="sc"><span class="scnum">%s</span></td>'
            '<td class="pos">%s</td><td class="dist">%s</td>'
            '<td class="gnd%s">%s</td>'
            '<td class="gcx">%s<span class="glv">Lv%d</span></td>'
            '%s%s%s<td class="small gex">%s</td><td class="skc">%s</td></tr>'
            % (key, dis, pos, gnd, rar, cx0, lv0, lv0, esc(typ), _sc, thumb, esc(name_t),
               esc(s.get("name")), uni_chip_s(s), typ_cls, esc(typ),
               esc(SUP_TYPE_DESC.get(typ, "")), esc(typ), _sc or "–",
               pos, dis, (' sand' if '沙地' in gnd else ''), gnd, "".join(btns), lv0,
               num_cell(b.get("友情"), 30), num_cell(b.get("幹勁"), 30),
               num_cell(b.get("訓練效果"), 8),
               extra_text(b), skill_chips(txt, smap)))


ALL_CSS = '''
<style id="allmode-css">
  .modesw{display:flex;gap:6px;margin:14px 0 0;align-items:center}
  .modesw .fb{cursor:pointer;background:#20242f;border:1px solid var(--line);color:#c8cfdd;
    border-radius:20px;padding:5px 16px;font-size:13px;font-family:inherit}
  .modesw .fb.on{background:#2c2547;border-color:#7a5fc0;color:#ddd0ff;font-weight:700}
  .modesw .hint{color:var(--muted);font-size:12px;margin-left:8px}
  body:not(.mode-all) section.allsec{display:none!important}
  body.mode-all section[data-type]:not(.allsec){display:none!important}
  body.mode-all #ownOnly{display:none!important}
  .aC{display:flex;gap:10px;align-items:stretch}
  .aC .cmeta{display:flex;flex-direction:column;align-items:flex-start;min-width:0}
  .aC .cmeta .cardname,.aC .cmeta .cardchar,.aC .cmeta .c-uni{display:block}
  .aC .cmeta .typetag{margin-top:4px;align-self:flex-start}
  .athw{flex:0 0 auto;width:64px;height:86px;border-radius:8px;display:flex;align-items:center;
    justify-content:center;background:#1b212b;border:2px solid #3a4258}
  .athw.r-ssr{border-color:#e0b6ff;background:linear-gradient(160deg,#33204a,#1b212b 60%)}
  .athw.r-sr{border-color:#d8b25a;background:linear-gradient(160deg,#3a2f14,#1b212b 60%)}
  .athw.r-r{border-color:#7f8ea3;background:#1b212b}
  .athw em{font-style:normal;font-size:12px;font-weight:800;color:#cfd8e3;letter-spacing:1px}
  .typetag{display:inline-block;margin-top:4px;font-size:11px;padding:1px 7px;border-radius:5px;
    background:#20242f;border:1px solid #333c4c;color:#a9b6c6}
  .typetag.t-speed{color:#4fc3f7;border-color:rgba(79,195,247,.4);background:rgba(79,195,247,.10)}
  .typetag.t-stamina{color:#7cb8ff;border-color:rgba(124,184,255,.4);background:rgba(124,184,255,.10)}
  .typetag.t-power{color:#ff9f5a;border-color:rgba(255,159,90,.4);background:rgba(255,159,90,.10)}
  .typetag.t-guts{color:#ff7a9c;border-color:rgba(255,122,156,.4);background:rgba(255,122,156,.10)}
  .typetag.t-wit{color:#5ad1a5;border-color:rgba(90,209,165,.4);background:rgba(90,209,165,.10)}
  .typetag.t-friend{color:#c9a4ff;border-color:rgba(201,164,255,.4);background:rgba(201,164,255,.10)}
  .gcx{white-space:nowrap}
  .gcx button{background:#1d2530;border:1px solid #3a4657;color:#cfd8e3;border-radius:6px;
    padding:2px 8px;margin-right:3px;font-size:12px;cursor:pointer;font-family:inherit}
  .gcx button:hover{border-color:#6f8aa8}
  .gcx button.on{background:#3a2f14;border-color:#7a6326;color:#f0cf8c;font-weight:700}
  .gcx button:disabled{opacity:.3;cursor:not-allowed}
  td.glv{white-space:nowrap;color:#9fb0c6;font-size:12.5px}
  .gcx .glv{display:block;margin-top:4px}
  td.rar2{white-space:nowrap}
  .fbtn[data-k="cx"].on{background:#2c2547;border-color:#7a5fc0;color:#ddd0ff}
  .fbtn[data-k="lv"].on{background:#1d3448;border-color:#4a86c8;color:#bfe4ff}
  .fsearch{flex:1;min-width:240px;background:#12161c;border:1px solid #35404f;border-radius:7px;
    color:#e8edf5;font-size:13px;padding:6px 10px;outline:none;font-family:inherit}
  .fsearch:focus{border-color:#4a5570}
</style>
'''

ALL_JS = '''
<script id="allmode-js">
(function(){
  var M=window.ALLMAT||{}, RB={"SSR":30,"SR":25,"R":20}, RC={"SSR":50,"SR":45,"R":40};
  var NAMES=["友情","幹勁","訓練效果","擅長率","靈感","靈感Lv","初期情誼","競賽","粉絲","技能Pt","初期技能Pt","初期屬性","屬性加成","支援協力"];
  var EX=[["3","擅長+%g"],["4","靈感%g%"],["5","靈感Lv%g"],["6","情誼+%g"],["7","競賽%g%"],["8","粉絲%g%"],["9","Pt+%g"],["10","初Pt+%g"],["11","初屬+%g"],["12","屬性+%g"],["13","協力%g%"]];
  function fmt(v){return Math.round(v*100)/100;}
  function extra(b){var o=[],i,k,x;for(i=0;i<EX.length;i++){k=EX[i][0];x=b[k];
    if(x){o.push(EX[i][1].replace("%g",fmt(x)));}}return o.join("　")||"–";}
  function paint(tr,cx){
    var rar=tr.getAttribute("data-rar")||"SSR", cap=Math.min((RB[rar]||30)+5*cx, RC[rar]||50);
    var key=tr.getAttribute("data-mkey")||"";
    var tab=M[key]||{}, b=tab[String(cap)]||{};
    tr.setAttribute("data-cx",cx); tr.setAttribute("data-lv",cap); tr.setAttribute("data-cap",cap);
    var lv=tr.querySelector(".glv"); if(lv)lv.textContent="Lv"+cap;
    var btns=tr.querySelectorAll(".gcx button");
    for(var i=0;i<btns.length;i++){btns[i].classList.toggle("on",+btns[i].getAttribute("data-cx")===cx);}
    function cell(i,v,hi){var td=tr.children[i]; if(!td)return;
      if(v==null||!v){td.className="num dim";td.textContent="–";return;}
      var n=fmt(v); td.className="num"+(n>=hi?" hi":""); td.textContent=""+n;}
    cell(6,b["0"],30); cell(7,b["1"],30); cell(8,b["2"],8);
    var gx=tr.querySelector(".gex"); if(gx)gx.textContent=extra(b);
  }
  var rows=[].slice.call(document.querySelectorAll('section.allsec tbody tr'));
  rows.forEach(function(tr){var k=tr.getAttribute("data-mkey"); if(k){var t=M[k]; if(t){}}});
  document.addEventListener("click",function(e){
    var b=e.target.closest?e.target.closest(".gcx button"):null;
    if(!b||b.disabled)return;
    var tr=b.closest("tr"); if(!tr)return;
    paint(tr,+b.getAttribute("data-cx"));
    e.stopPropagation();
  });
  // 初始值由後端直接寫好；這裡只在切換時補算，避免首屏閃動
  /* 單卡評分欄：點表頭切換升／降冪（同一節表格內排序） */
  var scth=document.querySelector('section.allsec th[data-sort="sc"]');
  if(scth){
    scth.addEventListener('click',function(){
      var tb=scth.closest('table').tBodies[0]; if(!tb)return;
      var dir=scth.classList.contains('desc')?'asc':'desc';
      scth.classList.remove('asc','desc'); scth.classList.add(dir);
      var icon=scth.querySelector('i'); if(icon)icon.textContent=dir==='asc'?'↑':'↓';
      var rs=[].slice.call(tb.rows);
      rs.sort(function(a,b){
        var x=parseFloat(a.getAttribute('data-sc'))||0, y=parseFloat(b.getAttribute('data-sc'))||0;
        return dir==='asc'?x-y:y-x;
      });
      rs.forEach(function(r){tb.appendChild(r);});
      if(window.__FILTER_APPLY)window.__FILTER_APPLY();
    });
  }
})();
</script>
'''


def main():
    lib = json.load(open(LIB, encoding="utf-8"))
    html = open(PAGE if os.path.exists(PAGE) else TEMPLATE, encoding="utf-8").read()
    html = re.sub(r'<div class="legend sk-legend" id="sklegend">[\s\S]*?</div>\n?', '', html)
    imap = build_id_map()
    smap = load_skills()
    try:
        kcmap = json.load(open(KC, encoding="utf-8"))
    except Exception:
        kcmap = {}

    allc = []
    for k, _, _ in GROUPS:
        allc += lib.get(k, [])
    n_all = len(allc)
    n_ssr = sum(1 for c in allc if c.get("稀有") == "SSR")
    n_sr = n_all - n_ssr
    n_mlb = sum(1 for c in allc if (c.get("凸數") or 0) == 4)
    sp_mlb = sum(1 for c in lib.get("速度", []) if (c.get("凸數") or 0) == 4)
    rule = (lib.get("兌換池備註", {}) or {}).get("規則", "")
    mt = re.search(r"現餘\s*(\d+)\s*券", rule)
    tickets = mt.group(1) if mt else "?"

    _mlb = {k: sum(1 for c in lib.get(k, []) if (c.get("凸數") or 0) == 4) for k, _, _ in GROUPS}
    _tcls = {"速度": "t-speed", "力量": "t-power", "持久力": "t-stamina",
             "意志力": "t-guts", "智力": "t-wit", "友人團體": "t-friend"}
    chips = f'''<div class="chips">
    <div class="chip"><b>{n_all}</b>張在庫（SSR {n_ssr}／SR {n_sr}）</div>
    <div class="chip"><b>{n_mlb}</b>張已滿破</div>
    <div class="chip chipmlb {_tcls["速度"]}"><span>速度</span><b>{_mlb["速度"]}</b></div>
    <div class="chip chipmlb {_tcls["力量"]}"><span>力量</span><b>{_mlb["力量"]}</b></div>
    <div class="chip chipmlb {_tcls["持久力"]}"><span>持久力</span><b>{_mlb["持久力"]}</b></div>
    <div class="chip chipmlb {_tcls["意志力"]}"><span>意志力</span><b>{_mlb["意志力"]}</b></div>
    <div class="chip chipmlb {_tcls["智力"]}"><span>智力</span><b>{_mlb["智力"]}</b></div>
    <div class="chip chipmlb {_tcls["友人團體"]}"><span>友人・團體</span><b>{_mlb["友人團體"]}</b></div>
  </div>
'''

    allc_all = all_cards()
    # 場地對照：自有卡的支援卡庫沒有 hint_skills，靠總庫同卡（名稱＋卡名）反查
    gmap = {"%s|%s" % (s.get("name"), s.get("title") or ""): _ground_of(s) for s in allc_all}
    # 單卡評分（Q6）：滿破滿級面板分 → 全庫百分位 0–100，同庫可比、不隨 filter 變
    try:
        _price = json.load(open(os.path.join(BASE, "評分標準.json"), encoding="utf-8"))["effect_price"]
    except Exception:
        _price = {}
    _pan = {}
    for _s in allc_all:
        _rar = _s.get("rarity")
        _cx = {"SSR": 4, "SR": 3, "R": 2}.get(_rar, 4)
        _pan["%s|%s" % (_s.get("name"), _s.get("title") or "")] = _panel_score(
            bonus_of(_s, all_cap(_cx, _rar)), _price)
    _order = sorted(_pan.items(), key=lambda kv: kv[1])
    _n = max(len(_order) - 1, 1)
    scmap = {k: 100.0 * i / _n for i, (k, _v) in enumerate(_order)}

    secs = []
    for key, tcls, note in GROUPS:
        arr = lib.get(key, [])
        cnt = len(arr)
        mlb = sum(1 for c in arr if (c.get("凸數") or 0) == 4)
        _tcls_own = {"速度": "t-speed", "力量": "t-power", "持久力": "t-stamina",
                     "意志力": "t-guts", "智力": "t-wit", "友人團體": "t-friend"}
        rows = "".join(row_html(c, imap, smap, kcmap, key, gmap, _tcls_own.get(key, "")) for c in arr)
        icons = "".join(f'<img class="ticon" src="{icon_uri(n)}" alt="">' for n in TYPE_ICONS[key])
        secs.append(f'''<section data-type="{key}">
  <div class="sechead"><div class="bar {tcls}"></div><h2>{TITLE[key]}{icons}</h2><span class="tag">{cnt} 張・滿破 {mlb} 張｜{note}</span></div>
  <div class="scroll">
  <table>
    <thead><tr>
      <th style="min-width:196px">卡片</th><th class="grade">評級</th><th class="num" style="color:#ffd28f">腳質</th><th class="num" style="color:#8fd3ff">距離</th><th class="num" style="color:#a9d7a0">場地</th><th class="rcx">稀有／凸</th>{th_tip('num','友情')}{th_tip('num','幹勁')}{th_tip('num','訓練','訓練')}{th_tip('','其他加成',None,'min-width:150px')}
      <th style="min-width:150px" title="滑鼠懸停技能方塊：看效果與技能類型">技能方向</th><th style="min-width:96px">升級建議</th><th class="kc">關鍵凸</th>
    </tr></thead>
    <tbody>
{rows}    </tbody>
  </table>
  </div>
</section>

''')

    # 切分原頁（先剝掉上次注入的總庫段與尾段包裹，保證可重入）
    html = re.sub(r'<!--ALLSEC-->[\s\S]*?<!--/ALLSEC-->\n?', '', html)
    # 只剝掉尾段包裹標籤，內容（優先級／核查／footer）必須原樣保留
    html = re.sub(r'<!--OWNONLY--><div id="ownOnly">\n', '', html)
    html = re.sub(r'\n</div><!--/OWNONLY-->\n?', '', html)
    if "</body>" not in html:
        html = html.rstrip() + "\n</body>\n</html>\n"
    i_chip = html.index('<div class="chips">')
    i_head_end = html.index('</header>')
    i_attr = html.index('<section')
    i_verdict = html.find('<div class="verdict">')
    if i_verdict < 0 or i_verdict > i_attr:
        i_verdict = i_attr
    head = html[:i_chip]
    mid = html[i_head_end:i_verdict]  # </header>\n\n
    mid2 = html[i_verdict:i_attr]    # verdict + legend    # 屬性區之後：第 6 個 </section>
    rest = html[i_attr:]
    pos = 0
    for _ in range(len(GROUPS)):
        pos = rest.index("</section>", pos) + len("</section>")
    tail = rest[pos:]

    # header 副標日期
    head = re.sub(r"・\d{4}-\d{2}-\d{2} 更新", "", head, count=1)
    head = head.replace("<span>／無人島・總卡池</span>", "<span>／自有卡庫・台服總庫</span>")
    head = head.replace("凸數取自卡池庫", "凸數取自支援卡庫")
    head = head.replace("／自有卡庫・總庫卡池", "／自有卡庫・台服總庫")
    n_full = sum(1 for c in allc if (c.get("凸數") or 0) == 4)
    tail = re.sub(r"共 \d+ 張建檔，滿破 \d+ 張", "共 %d 張建檔，滿破 %d 張" % (n_all, n_full), tail)
    
    _tp_cls = {"速度": "t-speed", "持久力": "t-stamina", "力量": "t-power",
               "意志力": "t-guts", "智力": "t-wit", "友人團體": "t-friend"}
    all_rows = "".join(row_all_html(s, smap, _tp_cls.get(_type_nm(s.get("type")), "t-speed"),
                                    scmap.get("%s|%s" % (s.get("name"), s.get("title") or "")))
                       for s in allc_all)
    nA = len(allc_all)
    nA_ssr = sum(1 for s in allc_all if s.get("rarity") == "SSR")
    nA_sr = sum(1 for s in allc_all if s.get("rarity") == "SR")
    nA_r = sum(1 for s in allc_all if s.get("rarity") == "R")
    allsec = (f'''<section class="allsec" data-type="all">
  <div class="sechead"><div class="bar t-wit"></div><h2>總庫全部卡庫</h2><span class="tag">{nA} 張（SSR {nA_ssr}／SR {nA_sr}／R {nA_r}）｜凸數可調，數值隨等級上限即時重算</span></div>
  <div class="scroll">
  <table>
    <thead><tr>
      <th style="min-width:196px">卡片</th><th class="sc" data-sort="sc" title="滿破滿級面板分在台服全庫的百分位，點兩下切換排序">評分<i>↕</i></th><th class="num" style="color:#ffd28f">腳質</th><th class="num" style="color:#8fd3ff">距離</th><th class="num" style="color:#a9d7a0">場地</th><th class="gcx">凸數</th>{th_tip('num','友情')}{th_tip('num','幹勁')}{th_tip('num','訓練','訓練')}{th_tip('','其他加成',None,'min-width:150px')}
      <th style="min-width:150px" title="滑鼠懸停技能方塊：看效果與技能類型">技能方向</th>
    </tr></thead>
    <tbody>
{all_rows}    </tbody>
  </table>
  </div>
</section>

''')
    modesw = ('<div class="modesw"><button class="fb on" data-mode="own">自有卡庫</button>'
              '<button class="fb" data-mode="all">總庫全部</button>'
              '<span class="hint">總庫模式：台服已實裝的 SSR／SR／R 全量；無評級、升級建議、關鍵凸</span></div>\n')

    filters = ('<div class="filters">\n<div class="fmain">\n'
               + search_row() + "\n"
               + type_row(lib) + "\n"
               + rarity_row(allc) + "\n"
               + facet_row("dist", "距離", DIST_FACETS, allc) + "\n"
               + facet_row("pos", "腳質", POS_FACETS, allc) + "\n"
               + facet_row("gnd", "場地", GND_FACETS, allc) + "\n"
               + cx_row() + "\n"
               + lv_row() + "\n"
               + '</div>\n'
               + '<aside class="fsum">\n<div class="fsum-h">篩選結果</div>\n'
               + f'<div class="fstat" id="fstat">顯示 {n_all} / {n_all} 張</div>\n'
               + '<div id="fsumBody"></div>\n</aside>\n</div>\n')

    sk_legend = ""   # 技能配色圖例已下線：類型改由懸停浮層標示（見 UI標準.json → skill_tip）

    _i = tail.rfind("</body>")
    if _i >= 0:
        _tail = tail[:_i].lstrip("\n").rstrip("\n")
        _suffix = "\n" + tail[_i:]
    else:
        _tail = tail.lstrip("\n").rstrip("\n")
        _suffix = "\n</body>\n</html>\n"
    out = (head.rstrip() + "\n" + chips + modesw + filters + "</header>\n\n"
           + sk_legend + "".join(secs)
           + '<!--ALLSEC-->' + allsec + '<!--/ALLSEC-->'
           + '<!--OWNONLY--><div id="ownOnly">\n' + _tail
           + '\n</div><!--/OWNONLY-->\n' + _suffix)
    # 清掉上次注入的篩選 CSS/JS，再重新注入，避免重跑累積
    out = re.sub(r'<style id="filter-css">[\s\S]*?</style>\n?', '', out)
    out = re.sub(r'<style id="card-css">[\s\S]*?</style>\n?', '', out)
    out = re.sub(r'<script id="filter-js">[\s\S]*?</script>\n?', '', out)
    out = re.sub(r'<style id="edit-css">[\s\S]*?</style>\n?', '', out)
    out = re.sub(r'<script id="edit-js">[\s\S]*?</script>\n?', '', out)
    out = re.sub(r'<style id="add-css">[\s\S]*?</style>\n?', '', out)
    out = re.sub(r'<script id="add-js">[\s\S]*?</script>\n?', '', out)
    out = re.sub(r'<script id="cardmat-js">[\s\S]*?</script>\n?', '', out)
    # 搜尋核心與 toast 屬「整頁一份」，重跑前先全部清掉，否則會逐次累積
    out = re.sub(r'<script id="search-core">[\s\S]*?</script>\n?', '', out)
    out = re.sub(r'<div id="edtoast"></div>\n?', '', out)
    out = re.sub(r'<style id="allmode-css">[\s\S]*?</style>\n?', '', out)
    out = re.sub(r'<script id="allmode-js">[\s\S]*?</script>\n?', '', out)
    out = re.sub(r'<script id="allmat-js">[\s\S]*?</script>\n?', '', out)
    out = out.replace("</head>", _search.js() + "\n" + ALL_CSS.strip() + "\n" + CARD_CSS.strip() + "\n"
                      + FILTER_CSS.strip() + "\n" + EDIT_CSS.strip() + "\n</head>", 1)
    _cmat = {}
    for _c in allc:
        _m = card_matrix(_c)
        if _m:
            _cmat["%s|%s" % (_c.get("名稱", ""), _c.get("卡名", ""))] = _m
    _cmat_js = ('<script id="cardmat-js">window.CARDMAT='
                + json.dumps(_cmat, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
                + ';</script>\n')
    _amat = {}
    for _s in allc_all:
        _k = "%s|%s" % (_s.get("name"), _s.get("title") or "")
        _d = {}
        for _cx in range(5):
            _lv = all_cap(_cx, _s.get("rarity"))
            _b = bonus_of(_s, _lv)
            _d[str(_lv)] = {str(EFF_CODE[k]): round(v, 2) for k, v in _b.items()
                            if k in EFF_CODE and v}
        _amat[_k] = _d
    _amat_js = ('<script id="allmat-js">window.ALLMAT='
                + json.dumps(_amat, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
                + ';</script>\n')
    out = out.replace("</body>", _amat_js + _cmat_js + FILTER_JS.strip() + "\n" + ALL_JS.strip() + "\n"
                      + EDIT_JS.strip() + "\n" + '<div id="edtoast"></div>\n' + "</body>", 1)

    from umalib import skill_style as _skill_style
    from umalib import ui as _ui
    out = _skill_style.apply(out)
    out = _ui.apply(out)
    open(PAGE, "w", encoding="utf-8").write(out)
    print(f"written {PAGE} {len(out.encode('utf-8'))} bytes; {n_all} cards")


if __name__ == "__main__":
    sys.exit(main())
