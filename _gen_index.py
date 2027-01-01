# -*- coding: utf-8 -*-
"""把「新增資料」入口與彈層注入 index.html（總入口）。

幂等：每次執行先刪除上次注入的區塊，再重新插一份，
所以改完 _add_import.py 只要重跑這支即可。
"""
import io, os, re
from umalib.add_import import ADD_CSS, add_js
from umalib import search as _search

BASE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(BASE, "index.html")

ENTRY_CSS = '''<style id="add-entry-css">
.card.addcard{width:100%;text-align:left;font:inherit;cursor:pointer;appearance:none;
  border-style:dashed;border-color:rgba(242,193,78,.30)}
.card.addcard:hover{border-style:solid;border-color:rgba(242,193,78,.55)}
.card.addcard .no{font-size:17px;letter-spacing:0;opacity:.85}
.card.factorcard{border-color:rgba(232,195,119,.26);text-decoration:none;color:inherit}
.card.factorcard:hover{border-style:solid;border-color:rgba(232,195,119,.55)}
.card.factorcard .no{color:#e8c377}
</style>
'''

ENTRY = '''    <!--ADD-ENTRY-START-->
    <button type="button" class="card addcard fade" id="addDataBtn" style="animation-delay:.44s">
      <span class="no">＋</span>
      <div class="txt">
        <h2>新增資料</h2>
        <p>貼圖或搜尋，把還沒入庫的馬娘／支援卡補進來</p>
      </div>
      <span class="arw">↗</span>
    </button>
    <a class="card addcard factorcard fade" href="因子評分.html" style="animation-delay:.47s">
      <span class="no">★</span>
      <div class="txt">
        <h2>因子評分</h2>
        <p>種馬算分、因子推薦、培育四選一</p>
      </div>
      <span class="arw">↗</span>
    </a>
    <!--ADD-ENTRY-END-->
'''

UPDATE_JS = r'''<script id="update-js">
(function(){
  var v=document.getElementById('versionInfo'), b=document.getElementById('checkUpdateBtn');
  if(v && window.fetch){ fetch('/api/version').then(function(r){return r.json();}).then(function(d){ if(d&&d.version) v.textContent='版本 '+d.version; }).catch(function(){}); }
  if(!b) return;
  b.addEventListener('click', function(e){
    e.preventDefault();
    if(b.dataset.busy) return;
    b.dataset.busy='1'; var old=b.textContent; b.textContent='檢查中…';
    fetch('/api/check-update').then(function(r){return r.json();}).then(function(d){
      b.dataset.busy=''; b.textContent=old;
      if(d && d.ok && d.has_update){
        if(window.confirm('發現新版本 '+d.latest+'（目前 '+d.current+'）\n是否開啟 GitHub Release 頁面自行下載完整包？')) window.open(d.release_url,'_blank');
      } else if(d && d.ok){
        alert('目前已是最新版本（'+d.current+'）');
      } else {
        alert('檢查更新失敗：'+((d&&(d.error||d.err))||'未知錯誤'));
      }
    }).catch(function(){ b.dataset.busy=''; b.textContent=old; alert('檢查更新失敗，請確認網路連線或稍後再試'); });
  });
})();
</script>
'''
s = io.open(P, encoding="utf-8").read()

# 清舊
s = re.sub(r'[ \t]*<!--ADD-ENTRY-START-->[\s\S]*?<!--ADD-ENTRY-END-->\n?', '', s)
s = re.sub(r'<style id="add-entry-css">[\s\S]*?</style>\n?', '', s)
s = re.sub(r'<style id="add-css">[\s\S]*?</style>\n?', '', s)
s = re.sub(r'<script id="add-js">[\s\S]*?</script>\n?', '', s)
s = re.sub(r'<script id="search-core">[\s\S]*?</script>\n?', '', s)

# 插入口（四張卡片之後、</nav> 之前）
if "</nav>" not in s:
    raise SystemExit("index.html 找不到 </nav>")
s = s.replace("  </nav>", ENTRY + "  </nav>", 1)

# 插 CSS 與 JS
s = s.replace("</head>", _search.js() + "\n" + ENTRY_CSS + ADD_CSS + "</head>", 1)
s = s.replace("</body>", add_js("both").lstrip("\n") + UPDATE_JS + "</body>", 1)
s = re.sub(r"\n{3,}", "\n\n", s)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("written", P, len(s.encode("utf-8")), "bytes")
print("addDataBtn:", s.count("addDataBtn"), "add-js:", s.count('id="add-js"'), "entry:", s.count("ADD-ENTRY-START"))
