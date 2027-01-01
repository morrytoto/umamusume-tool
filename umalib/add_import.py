# -*- coding: utf-8 -*-
"""新增資料彈層（馬娘／支援卡，含圖片導入）。

三個入口共用同一份 CSS/JS：
    add_js("both")   總入口 index.html —— 一個彈層、兩個分類頁籤、貼圖自動判型
    add_js("horse")  只做馬娘（保留單類能力）
    add_js("card")   只做支援卡

圖片導入：選圖／Ctrl+V 貼上 → 壓到 1600px → POST /api/ocr-match
→ 本機 Windows OCR 兩引擎（zh-Hans / ja）→ 在整個卡池模糊比對
→ 候選標記類型與是否已在庫；已在庫一律不可選（防呆）。
"""
import json

ADD_CSS = '''
<style id="add-css">
.addbtn{display:flex;align-items:center;justify-content:center;gap:8px;
  width:100%;max-width:240px;margin:6px 0 10px;padding:12px 16px;border-radius:12px;
  background:linear-gradient(180deg,#31465e,#1f2c3b);border:1px solid #55708c;color:#ffe6b0;
  font-size:14.5px;font-weight:600;cursor:pointer;letter-spacing:2px;
  box-shadow:0 3px 12px rgba(0,0,0,.4),inset 0 1px 0 rgba(255,255,255,.08)}
.addbtn:hover{background:linear-gradient(180deg,#3d5877,#26364a);border-color:#8fb0d0;color:#fff3cf}
.addbtn:active{transform:translateY(1px)}
.addbtn.horse{letter-spacing:1px;
  background:linear-gradient(180deg,#5b3f7a,#3a2650);border:1px solid #a07dc8;color:#f4e6ff;
  box-shadow:0 4px 16px rgba(140,90,200,.35),inset 0 1px 0 rgba(255,255,255,.12)}
.addbtn.horse:hover{background:linear-gradient(180deg,#6d4d92,#452c60);border-color:#c6a5ef;color:#fff}
.addmask{position:fixed;inset:0;background:rgba(6,9,13,.72);z-index:900;display:flex;
  align-items:center;justify-content:center;padding:20px}
.addbox{width:min(900px,96vw);max-height:88vh;display:flex;flex-direction:column;
  background:#161d26;border:1px solid #38455a;border-radius:14px;overflow:hidden;
  box-shadow:0 24px 60px rgba(0,0,0,.6)}
.addhd{display:flex;align-items:center;gap:10px;padding:14px 18px;border-bottom:1px solid #2c3746;
  font-size:16px;color:#ffe6b0;letter-spacing:1px}
.addsub{font-size:11.5px;color:#8296ad;letter-spacing:0}
.addhd .imgbtn{margin-left:auto;display:inline-flex;align-items:center;gap:6px;flex:0 0 auto;
  background:linear-gradient(180deg,#3b2f55,#241d33);border:1px solid #7d6aa8;color:#e6d6ff;
  border-radius:8px;padding:7px 13px;font-size:12.5px;cursor:pointer;letter-spacing:.5px}
.addhd .imgbtn:hover{border-color:#a891d8;color:#fff;background:linear-gradient(180deg,#4a3a6b,#2c2440)}
.addhd .imgbtn b{font-weight:700}
.addtabs{display:flex;gap:8px;padding:10px 18px 0;border-bottom:1px solid #2c3746;background:#141b24}
.addtabs button{background:#1a222d;border:1px solid #35414f;border-bottom:none;color:#9db0c6;
  border-radius:9px 9px 0 0;padding:7px 20px;font-size:13px;cursor:pointer;letter-spacing:1px}
.addtabs button.on{background:#243244;border-color:#8fb0d0;color:#ffe6b0;font-weight:600}
.addtabs .cnt{font-size:11px;color:#7f92a8;margin-left:6px}
.imppanel{display:none;gap:12px;padding:12px 18px;border-bottom:1px solid #2c3746;background:#121821}
.imppanel.on{display:flex}
.imppv{flex:0 0 auto;max-width:240px;max-height:158px;border-radius:8px;border:1px solid #3a4757;
  object-fit:contain;background:#0c0e13}
.impbody{flex:1;min-width:0;display:flex;flex-direction:column;gap:6px}
.impst{font-size:12px;color:#9db0c6}
.impst.bad{color:#ff8f8f}
.impst.ok{color:#7ee0a8}
.imptext{font-size:11.5px;color:#7f92a8;max-height:46px;overflow:auto;line-height:1.65;
  white-space:pre-wrap;word-break:break-all}
.impawrow{display:flex;align-items:center;gap:7px;font-size:11.5px;color:#9db0c6;flex-wrap:wrap}
.impawrow select{background:#0f141b;border:1px solid #33404f;color:#dfe8f3;border-radius:6px;
  padding:2px 6px;font-size:12px;outline:none}
.impawrow select:focus{border-color:#6f8aa8}
.impawrow .impawtip{color:#6f8399;font-size:11px}
.impcands{display:flex;flex-direction:column;gap:4px;max-height:196px;overflow:auto}
.impcand{display:flex;align-items:center;gap:8px;padding:5px 8px;border-radius:7px;
  cursor:pointer;border:1px solid transparent}
.impcand:hover{background:#1c2531}
.impcand.on{border-color:#8fb0d0;background:#202c3b}
.impcand.bad{opacity:.55;cursor:not-allowed}
.impcand img{width:26px;height:34px;border-radius:4px;object-fit:cover;background:#0c0e13;flex:0 0 auto}
.impcand b{font-size:12.5px;color:#eaf1f8;font-weight:600;white-space:nowrap}
.impcand span{font-size:11.5px;color:#9db0c6;flex:1;min-width:0;overflow:hidden;
  text-overflow:ellipsis;white-space:nowrap}
.impcand i{font-size:11px;font-style:normal;color:#7f92a8;white-space:nowrap}
.impcand i.bad{color:#ff8f8f;font-weight:600}
.kt{flex:0 0 auto;font-size:10.5px;line-height:1.6;padding:0 6px;border-radius:5px;font-style:normal}
.kt.horse{color:#c9a4ff;border:1px solid #6a5892;background:#241d33}
.kt.card{color:#8fb0d0;border:1px solid #4a6480;background:#1b2733}
.addtools{display:flex;gap:8px;padding:10px 18px;border-bottom:1px solid #2c3746;flex-wrap:wrap}
.addtools input{flex:1;min-width:160px;background:#0f141b;border:1px solid #33404f;border-radius:8px;
  color:#dfe8f3;padding:6px 10px;font-size:13px;outline:none}
.addtools input:focus{border-color:#6f8aa8}
.addtools button{background:#1d2632;border:1px solid #3a4757;color:#cfe0f2;border-radius:8px;
  padding:6px 10px;font-size:12px;cursor:pointer}
.addtools button.on{border-color:#8fb0d0;color:#ffe6b0;background:#243244}
.addtools button:hover{border-color:#8fb0d0}
.addlist{overflow:auto;padding:6px 10px;flex:1}
.addrow{display:flex;align-items:center;gap:9px;padding:7px 9px;border-radius:8px;cursor:pointer}
.addrow:hover{background:#1e2836}
.addrow input{width:15px;height:15px;accent-color:#e8c377;flex:0 0 auto}
.addrow img{width:34px;height:45px;border-radius:5px;object-fit:cover;background:#0c0e13;flex:0 0 auto}
.addrow b{font-size:13.5px;color:#eaf1f8;font-weight:600;white-space:nowrap}
.addrow span{font-size:12px;color:#9db0c6;flex:1;min-width:0;overflow:hidden;
  text-overflow:ellipsis;white-space:nowrap}
.addrow i{font-size:11px;color:#7f92a8;font-style:normal;white-space:nowrap}
.addrow .opt{display:none;gap:5px;align-items:center;flex:0 0 auto;flex-wrap:wrap}
.addrow.on .opt{display:flex}
.addrow .opt label{font-size:10.5px;color:#8ea1b8;display:flex;align-items:center;gap:3px;white-space:nowrap}
.addrow .opt select{background:#0f141b;border:1px solid #33404f;color:#dfe8f3;border-radius:6px;
  padding:2px 4px;font-size:11px;outline:none;max-width:118px}
.addrow .opt select:focus{border-color:#6f8aa8}
.addfoot{display:flex;align-items:center;gap:12px;padding:12px 18px;border-top:1px solid #2c3746}
.addfoot .st{flex:1;font-size:12px;color:#9db0c6}
.addfoot .go{background:#2f4a63;border:1px solid #6f93b5;color:#ffe6b0;border-radius:9px;
  padding:8px 18px;font-size:13px;cursor:pointer;letter-spacing:1px}
.addfoot .go:disabled{opacity:.45;cursor:default}
.addfoot .cl{background:none;border:1px solid #3a4757;color:#a8bacd;border-radius:9px;
  padding:8px 14px;font-size:13px;cursor:pointer}
</style>
'''

_JS = r'''
<script id="add-js">
(function(){
  var API='http://127.0.0.1:8472';
  var CFG=__CFG__;
  var btn=document.getElementById(CFG.btn);
  if(!btn)return;
  var mask=null, file=null, cur=0, q='', tp='';
  var data={}, sel={}, opt={}, lastImp=null, impPick=null;   /* opt：每項加入設定（馬娘覺醒／開花、支援卡凸數） */
  var HIT=function(q,arr){                    /* 一律走 _search.py 標準模組 */
    if(!window.__HITS2){ console.warn('search-core 未載入'); return true; }
    return window.__HITS2(q,arr); };
  function el(t,c,x){var d=document.createElement(t);if(c)d.className=c;if(x!=null)d.textContent=x;return d;}
  function close(){ if(mask){ mask.remove(); mask=null; } }
  function cat(){ return CFG.cats[cur]; }
  function rowsOf(k){ return (data[k]&&data[k].rows)||[]; }
  function selOf(k){ if(!sel[k]) sel[k]={}; return sel[k]; }
  function optOf(k,it){
    if(!opt[k]) opt[k]={};
    var o=opt[k][it.id];
    if(!o){
      if(k==='horse') o=opt[k][it.id]={aw:1, star:(parseInt(it.rarity,10)||3)};
      else o=opt[k][it.id]={cx:0};
    }
    if(k==='horse'){
      var b=parseInt(it.rarity,10)||3;
      o.aw=Math.max(1,Math.min(5,parseInt(o.aw,10)||1));
      o.star=Math.max(b,Math.min(5,parseInt(o.star,10)||b));
    }else{
      o.cx=Math.max(0,Math.min(4,parseInt(o.cx,10)||0));
    }
    return o;
  }
  function capOf(rar,cx){
    var cap=[30,35,40,45,50][Math.max(0,Math.min(4,cx|0))]||30;
    var rc=(rar==='SSR'||rar===3)?50:((rar==='SR'||rar===2)?45:40);
    return Math.min(cap,rc);
  }
  function status(t){ var s=document.querySelector('.addfoot .st'); if(s)s.textContent=t; }
  function thumbOf(c,it){ return c.thumb.replace('__ID__', it.id); }
  function metaOf(c,it){
    var s = it.type ? (it.type+' · ') : '';
    s += (it.rarity ? ((typeof it.rarity==='number')?('★'+it.rarity):it.rarity) : '');
    if(it.release) s += (' · '+it.release);
    return s;
  }
  function match(c,it){
    if(tp && (it.type||'')!==tp && !(tp==='友人團體' && (it.type==='友人'||it.type==='團體'))) return false;
    if(!HIT(q,[it.name||'',it.title||''])) return false;
    return true;
  }
  function render(){
    if(!mask)return;
    var c=cat(), k=c.kind, s=selOf(k);
    var list=mask.querySelector('.addlist'); list.innerHTML='';
    var n=0;
    rowsOf(k).forEach(function(it){
      if(!match(c,it))return;
      n++;
      var lab=el('label','addrow'+(s[it.id]?' on':''));
      var cb=el('input'); cb.type='checkbox'; cb.value=it.id; cb.checked=!!s[it.id];
      cb.onchange=function(){
        if(cb.checked){ s[it.id]=1; optOf(k,it); lab.classList.add('on'); }
        else{ delete s[it.id]; lab.classList.remove('on'); }
        upd();
      };
      lab.appendChild(cb);
      var im=document.createElement('img'); im.src=thumbOf(c,it); im.alt=''; im.loading='lazy';
      im.onerror=function(){ im.style.visibility='hidden'; };
      lab.appendChild(im);
      lab.appendChild(el('b',null,it.name||''));
      lab.appendChild(el('span',null,it.title||''));
      lab.appendChild(el('i',null,metaOf(c,it)));
      var ct=el('div','opt');
      if(k==='horse'){
        var base=parseInt(it.rarity,10)||3, o=optOf('horse',it);
        var ah=''; for(var a=1;a<=5;a++) ah+='<option value="'+a+'"'+(o.aw===a?' selected':'')+'>Lv'+a+'</option>';
        var sh=''; for(var st=base;st<=5;st++) sh+='<option value="'+st+'"'+(o.star===st?' selected':'')+'>★'+st+(st===base?' 基礎':'')+'</option>';
        ct.innerHTML='<label>覺醒 <select data-oaw="'+it.id+'">'+ah+'</select></label>'
          +'<label>開花 <select data-ost="'+it.id+'">'+sh+'</select></label>';
        var ael=ct.querySelector('[data-oaw]'), sel2=ct.querySelector('[data-ost]');
        ael.onclick=function(e){e.stopPropagation();};
        ael.onchange=function(){ optOf('horse',it).aw=parseInt(ael.value,10)||1; };
        sel2.onclick=function(e){e.stopPropagation();};
        sel2.onchange=function(){ optOf('horse',it).star=parseInt(sel2.value,10)||base; };
      }else{
        var oc=optOf('card',it), ch='';
        for(var x=0;x<=4;x++){
          var cap=capOf(it.rarity,x);
          ch+='<option value="'+x+'"'+(oc.cx===x?' selected':'')+'>'
            +(x===4?('4凸·滿破 Lv'+cap):(x+'凸 Lv'+cap))+'</option>';
        }
        ct.innerHTML='<label>凸數 <select data-ocx="'+it.id+'">'+ch+'</select></label>';
        var cel=ct.querySelector('[data-ocx]');
        cel.onclick=function(e){e.stopPropagation();};
        cel.onchange=function(){ optOf('card',it).cx=parseInt(cel.value,10)||0; };
      }
      lab.appendChild(ct);
      list.appendChild(lab);
    });
    if(!n) list.appendChild(el('div','addrow','沒有符合的項目'));
    upd();
  }
  function upd(){
    var c=cat(), s=selOf(c.kind), k=Object.keys(s).length, go=mask.querySelector('.addfoot .go');
    go.disabled=!k;
    go.textContent='加入'+(k?('（'+k+'）'):'');
  }
  function submit(){
    var c=cat(), s=selOf(c.kind);
    var ids=Object.keys(s).map(function(x){return parseInt(x,10);});
    if(!ids.length)return;
    var body={ids:ids};
    var rows=rowsOf(c.kind), byId={};
    rows.forEach(function(it){ byId[String(it.id)]=it; });
    if(c.kind==='horse'){
      body.awaken={}; body.star={};
      ids.forEach(function(id){
        var it=byId[String(id)]; if(!it)return;
        var o=optOf('horse',it);
        body.awaken[String(id)]=o.aw;
        body.star[String(id)]=o.star;
      });
    }else{
      body.cx={};
      ids.forEach(function(id){
        var it=byId[String(id)]; if(!it)return;
        var o=optOf('card',it);
        body.cx[String(id)]=o.cx;
      });
    }
    var go=mask.querySelector('.addfoot .go'); go.disabled=true;
    status('寫入中…');
    fetch(API+c.add,{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify(body)})
      .then(function(r){return r.json();})
      .then(function(j){
        if(!j.ok){ status('失敗：'+(j.err||'')); go.disabled=false; return; }
        if(!j.count){ status('這些已經在庫裡了，無法重複加入'); go.disabled=false; return; }
        status('已加入 '+j.count+' '+c.unit+'。'+(j.note||c.done));
        go.style.display='none';
        if(j.rebuilding) poll(0);
      })
      .catch(function(e){ status('連不上本地服務：'+e.message); go.disabled=false; });
  }
  function poll(n){
    if(n>90){ status('重建時間偏長，請稍後手動刷新頁面'); return; }
    fetch(API+'/api/build-status',{cache:'no-store'}).then(function(r){return r.json();}).then(function(j){
      if(j&&j.done){ status('重建完成，刷新頁面即可看到新增內容'); return; }
      setTimeout(function(){ poll(n+1); },5000);
    }).catch(function(){ setTimeout(function(){ poll(n+1); },5000); });
  }

  /* ---------- 分類頁籤 ---------- */
  function paintTabs(){
    var tabs=mask.querySelector('.addtabs'); if(!tabs)return;
    var bs=tabs.querySelectorAll('button');
    for(var i=0;i<bs.length;i++) bs[i].className=(i===cur?'on':'');
  }
  function switchCat(i, keepStatus){
    if(i<0||i>=CFG.cats.length)return;
    cur=i; tp='';
    paintTabs();
    if(data[cat().kind]){
      render();
      if(!keepStatus) status('共 '+rowsOf(cat().kind).length+' '+cat().unit+'可加入｜點右上「圖片導入」貼圖自動找');
    }else{
      status('載入中…');
      load(cur, function(){
        render();
        status('共 '+rowsOf(cat().kind).length+' '+cat().unit+'可加入｜點右上「圖片導入」貼圖自動找');
      });
    }
  }
  function load(i, cb){
    var c=CFG.cats[i];
    if(data[c.kind]){ if(cb)cb(); return; }
    fetch(API+c.catalog,{cache:'no-store'})
      .then(function(r){return r.json();})
      .then(function(j){
        if(!j.ok){ status('讀取失敗：'+(j.err||'')); return; }
        data[c.kind]={rows:j.items||[]};
        if(cb)cb();
      })
      .catch(function(e){ status('連不上本地服務：'+e.message); });
  }

  /* ---------- 圖片導入 ---------- */
  function showImp(src){
    var p=mask.querySelector('.imppanel');
    p.classList.add('on');
    p.querySelector('.imppv').src=src;
    p.querySelector('.impcands').innerHTML='';
    var st=p.querySelector('.impst'); st.className='impst'; st.textContent='識別中…';
    p.querySelector('.imptext').textContent='';
  }
  function impStatus(t, cls){
    var p=mask.querySelector('.imppanel'); if(!p)return;
    var st=p.querySelector('.impst'); st.className='impst'+(cls?(' '+cls):''); st.textContent=t;
  }
  function applyImpOpt(it, aw){
    if(it && it.kind==='horse' && aw){
      optOf('horse',it).aw=aw;
    }
  }
  function kindLabel(k){ for(var i=0;i<CFG.cats.length;i++) if(CFG.cats[i].kind===k) return CFG.cats[i].label; return k; }
  function idxOfKind(k){ for(var i=0;i<CFG.cats.length;i++) if(CFG.cats[i].kind===k) return i; return -1; }
  function renderImp(j){
    var p=mask.querySelector('.imppanel');
    var aw=parseInt(j.awaken,10)||0;            /* 圖片裡讀到的覺醒等級，0=沒讀到 */
    impPick=null;
    p.querySelector('.imptext').textContent=j.text?('識別文字：'+j.text.replace(/\n/g,'  ')):'識別文字：（空）';
    var asel0=p.querySelector('#impaw'); if(asel0) asel0.value=String(aw||1);
    var box=p.querySelector('.impcands'); box.innerHTML='';
    var items=j.items||[];
    lastImp=items;
    if(!items.length){
      impStatus('沒認出可對應的資料，請改用下方搜尋手動選擇','bad');
      return;
    }
    var top=items[0];
    items.forEach(function(it,idx){
      var c=CFG.cats[idxOfKind(it.kind)]||cat();
      var row=el('div','impcand'+(idx===0?' on':'')+(it.exists?' bad':''));
      row.appendChild(el('i','kt '+it.kind, kindLabel(it.kind)));
      var im=document.createElement('img'); im.src=thumbOf(c,it); im.alt='';
      im.onerror=function(){ im.style.visibility='hidden'; };
      row.appendChild(im);
      row.appendChild(el('b',null,it.name||''));
      row.appendChild(el('span',null,it.title||''));
      row.appendChild(el('i', it.exists?'bad':'', it.exists?'已在庫，無法新增':('吻合 '+Math.round(it.score*100)+'%')));
      if(!it.exists){
        row.onclick=function(){
          var els=box.querySelectorAll('.impcand');
          for(var i=0;i<els.length;i++) els[i].className=els[i].className.replace(' on','');
          row.className=row.className+' on';
          var ti=idxOfKind(it.kind);
          if(ti>=0 && ti!==cur) switchCat(ti, true);
          sel={}; sel[it.kind]={}; sel[it.kind][it.id]=1;
          applyImpOpt(it, aw);
          impPick={kind:it.kind,id:it.id,aw:aw};
          render();
          impStatus('已選定：['+kindLabel(it.kind)+'] '+(it.name||'')+' '+(it.title||'')
            +(it.kind==='horse'&&aw?('｜識別到 覺醒 Lv'+aw+'，可在列上調整'):'')
            +'，按右下「加入」寫入','ok');
        };
      }
      box.appendChild(row);
    });
    var ti=idxOfKind(top.kind);
    if(ti>=0 && ti!==cur){ switchCat(ti, true); }
    if(top.exists && top.score>=0.68){
      impStatus('這張已經在庫裡了（'+kindLabel(top.kind)+'：'+top.name+' '+top.title+'），無法重複新增','bad');
      return;
    }
    if(top.score<0.4){
      impStatus('識別把握不高，請點下面候選確認，或改用搜尋手動選擇','bad');
      return;
    }
    if(!top.exists){
      sel={}; sel[top.kind]={}; sel[top.kind][top.id]=1;
      applyImpOpt(top, aw);
      impPick={kind:top.kind,id:top.id,aw:aw};
      render();
      impStatus('認到 ['+kindLabel(top.kind)+']：'+top.name+' '+(top.title||'')+'（吻合 '+Math.round(top.score*100)+'%）'
        +(top.kind==='horse'?(aw?('，識別到 覺醒 Lv'+aw+'（可在列上調整）'):'，覺醒預設 Lv1（可在列上調整）'):'')
        +'，已自動選中，按右下「加入」寫入','ok');
      return;
    }
    impStatus('認到：'+top.name+' '+(top.title||'')+'（吻合 '+Math.round(top.score*100)+'%）'
      +(aw?('，識別到 覺醒 Lv'+aw):'')+'，點候選可改選','ok');
  }
  function impStart(f){
    if(!f)return;
    if(!/^image\//.test(f.type||'')){ impStatus('請選擇圖片檔','bad'); return; }
    var rd=new FileReader();
    rd.onload=function(){
      var img=new Image();
      img.onload=function(){
        var sc=Math.min(1, 1600/Math.max(img.width,img.height));
        var cv=document.createElement('canvas');
        cv.width=Math.max(1,Math.round(img.width*sc));
        cv.height=Math.max(1,Math.round(img.height*sc));
        cv.getContext('2d').drawImage(img,0,0,cv.width,cv.height);
        var dat=cv.toDataURL('image/jpeg',0.9);
        showImp(dat);
        impStatus('本機 OCR 識別中…（約 3–10 秒）');
        fetch(API+'/api/ocr-match',{method:'POST',headers:{'Content-Type':'application/json'},
          body:JSON.stringify({img:dat,kind:CFG.mode==='both'?'all':cat().kind})})
          .then(function(r){return r.json();})
          .then(function(j){
            if(!j.ok){ impStatus('識別失敗：'+(j.err||''),'bad'); return; }
            renderImp(j);
          })
          .catch(function(e){ impStatus('連不上本地服務：'+e.message,'bad'); });
      };
      img.onerror=function(){ impStatus('圖片讀取失敗','bad'); };
      img.src=rd.result;
    };
    rd.readAsDataURL(f);
  }
  document.addEventListener('paste',function(e){
    if(!mask)return;
    var it=e.clipboardData&&e.clipboardData.items;
    if(!it)return;
    for(var i=0;i<it.length;i++){
      if(it[i].type&&it[i].type.indexOf('image')===0){
        e.preventDefault(); impStart(it[i].getAsFile()); return;
      }
    }
  });

  /* ---------- 開窗 ---------- */
  function open(){
    close();
    mask=el('div','addmask');
    var box=el('div','addbox');
    var hd=el('div','addhd',CFG.title);
    hd.appendChild(el('span','addsub',CFG.sub));
    var ib=el('button','imgbtn');
    ib.innerHTML='<b>圖</b>圖片導入';
    ib.title='選圖片或直接 Ctrl+V 貼上截圖';
    ib.onclick=function(){ file.click(); };
    hd.appendChild(ib);
    box.appendChild(hd);

    file=document.createElement('input');
    file.type='file'; file.accept='image/*'; file.style.display='none';
    file.onchange=function(){ if(file.files&&file.files[0]) impStart(file.files[0]); file.value=''; };
    box.appendChild(file);

    if(CFG.cats.length>1){
      var tabs=el('div','addtabs');
      CFG.cats.forEach(function(c,i){
        var b=el('button', i===0?'on':'', c.label);
        b.onclick=function(){ switchCat(i); };
        tabs.appendChild(b);
      });
      box.appendChild(tabs);
    }

    var panel=el('div','imppanel');
    var pv=document.createElement('img'); pv.className='imppv'; pv.alt='';
    panel.appendChild(pv);
    var pb=el('div','impbody');
    pb.appendChild(el('div','impst',''));
    var awrow=el('div','impawrow');
    awrow.appendChild(el('span',null,'覺醒 Lv'));
    var awsel=document.createElement('select'); awsel.id='impaw';
    for(var ai=1;ai<=5;ai++){ var ao=document.createElement('option'); ao.value=String(ai); ao.textContent=(ai===5)?'5（滿）':String(ai); awsel.appendChild(ao); }
    awsel.onchange=function(){
      if(impPick && impPick.kind==='horse'){
        var it=rowsOf('horse').filter(function(x){return String(x.id)===String(impPick.id);})[0];
        if(it){ optOf('horse',it).aw=parseInt(awsel.value,10)||1; impPick.aw=optOf('horse',it).aw; render(); }
      }
    };
    awrow.appendChild(awsel);
    awrow.appendChild(el('span','impawtip','圖片有讀到會自動帶入，可手改；只套用在圖片認出的那匹馬娘'));
    pb.appendChild(awrow);
    pb.appendChild(el('div','imptext',''));
    pb.appendChild(el('div','impcands',''));
    panel.appendChild(pb);
    box.appendChild(panel);

    var tools=el('div','addtools');
    var inp=el('input'); inp.placeholder='搜尋名稱或卡名…（也可直接貼圖）';
    inp.oninput=function(){ q=inp.value.trim(); render(); };
    tools.appendChild(inp);
    var all=el('button',null,'全選目前結果');
    all.onclick=function(){ var s=selOf(cat().kind); rowsOf(cat().kind).forEach(function(it){ if(match(cat(),it)){ s[it.id]=1; optOf(cat().kind,it); } }); render(); };
    tools.appendChild(all);
    var none=el('button',null,'清空選擇');
    none.onclick=function(){ sel[cat().kind]={}; opt[cat().kind]={}; render(); };
    tools.appendChild(none);
    box.appendChild(tools);

    box.appendChild(el('div','addlist'));
    var ft=el('div','addfoot');
    ft.appendChild(el('div','st','載入中…'));
    var cl=el('button','cl','關閉'); cl.onclick=close;
    var go=el('button','go','加入'); go.disabled=true; go.onclick=submit;
    ft.appendChild(cl); ft.appendChild(go);
    box.appendChild(ft);
    mask.appendChild(box);
    mask.onclick=function(e){ if(e.target===mask)close(); };
    document.body.appendChild(mask);

    var first=CFG.cats[0];
    load(0, function(){
      status('共 '+rowsOf(first.kind).length+' '+first.unit+'可加入｜點右上「圖片導入」貼圖自動找');
      render();
    });
  }
  btn.addEventListener('click',open);
})();
</script>
'''

_HORSE_CAT = {
    "kind": "horse",
    "label": "馬娘",
    "catalog": "/api/catalog?kind=horse",
    "add": "/api/add-horses",
    "thumb": "uma_assets/__ID__.png",
    "done": "正在重建（約 20 秒）…",
    "unit": "匹",
    "poll": True,
}
_CARD_CAT = {
    "kind": "card",
    "label": "支援卡",
    "catalog": "/api/catalog?kind=card",
    "add": "/api/add-cards",
    "thumb": "http://127.0.0.1:8472/api/cover?id=__ID__",
    "done": "改凸數後會自動重建（約 20 秒）",
    "unit": "張",
    "poll": False,
}

_PRESET = {
    "both": {
        "btn": "addDataBtn",
        "mode": "both",
        "title": "新增資料",
        "sub": "貼圖自動判斷是馬娘還是支援卡",
        "cats": [_HORSE_CAT, _CARD_CAT],
    },
    "horse": {
        "btn": "addHorseBtn",
        "mode": "single",
        "title": "新增馬娘",
        "sub": "取自總馬娘庫，只列還沒加入自有庫的",
        "cats": [_HORSE_CAT],
    },
    "card": {
        "btn": "addCardBtn",
        "mode": "single",
        "title": "新增支援卡",
        "sub": "取自總卡池，只列還沒加入自有庫的",
        "cats": [_CARD_CAT],
    },
}


def add_js(kind):
    cfg = _PRESET["card" if kind == "card" else ("both" if kind == "both" else "horse")]
    return _JS.replace("__CFG__", json.dumps(cfg, ensure_ascii=False, separators=(",", ":")))
