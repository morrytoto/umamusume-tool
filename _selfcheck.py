# -*- coding: utf-8 -*-
"""公版自檢：資料、圖片、頁面、API、文件與敏感殘留。

用法：
    python _selfcheck.py              # 全部檢查（含 API smoke、瀏覽器圖片解碼）
    python _selfcheck.py --first-run  # 首次更新流程使用（全部檢查）
    python _selfcheck.py --quick      # 略過啟動服務與瀏覽器
"""
import argparse
import glob
import html as htmlmod
import json
import os
import re
import socket
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

RESULTS = []


def add(level, name, detail=""):
    RESULTS.append((level, name, detail))
    print("[%s] %s%s" % (level, name, ("：" + detail) if detail else ""), flush=True)


def ok(name, detail=""):
    add("PASS", name, detail)


def fail(name, detail):
    add("FAIL", name, detail)


def warn(name, detail):
    add("WARN", name, detail)


def check_required():
    files = [
        "VERSION", "requirements.txt", "LICENSE", "THIRD_PARTY_NOTICES.md", "README.md",
        "docs/API.md", "docs/OCR.md", "启动.bat", "首次运行更新资料.bat",
        "_serve.py", "_build_steps.py", "_update_check.py", "_gen_thumbs.py", "_gen_index.py",
        "_gen_deckbook.py", "_gen_tendency.py", "_gen_horse_library.py", "_gen_parents.py",
        "_gen_gap.py", "_gen_inherit_bor.py", "_gen_factor_score.py", "_gen_factor_page.py",
        "_gen_support_overview.py", "_ocr.ps1", "_ocr2.ps1", "_ocr_check.py",
        "gametora_data/_finalize.py", "gametora_data/_index.py", "gametora_data/更新总库.py",
        "gametora_data/_gen_relation.py", "gametora_data/_download_assets.py",
        "gametora_data/characters_stats.json", "gametora_data/skills_i18n.json",
        "gametora_data/_gt_rel.json", "gametora_data/_gt_relmem.json",
        "馬娘庫.json", "支援卡庫.json", "父母庫.json", "種馬評級.json", "我的方案存檔.json",
        "UI標準.json", "基礎字典.json", "技能配色.json", "評分標準.json", "配卡結構規則.json",
        "副本指南.json", "_t2s.json", "_kc.json", "index.html", "支援卡庫總覽_模板.html",
        "icons/placeholder.png", "theme_assets", "assets", "umalib/__init__.py",
    ]
    missing = [f for f in files if not os.path.exists(os.path.join(BASE, f))]
    if missing:
        fail("必要檔案", "缺少 " + ", ".join(missing))
    else:
        ok("必要檔案", "%d 項存在" % len(files))


def check_runtime():
    need = ["characters.json", "supports.json", "skills.json", "characters_stats.json",
            "skills_i18n.json", "相性關係.json"]
    miss = [f for f in need if not os.path.exists(os.path.join(BASE, "gametora_data", f))]
    if miss:
        fail("執行期資料", "缺少 gametora_data/" + ", ".join(miss))
    else:
        try:
            c = json.load(open(os.path.join(BASE, "gametora_data", "characters.json"), encoding="utf-8"))
            s = json.load(open(os.path.join(BASE, "gametora_data", "supports.json"), encoding="utf-8"))
            k = json.load(open(os.path.join(BASE, "gametora_data", "skills.json"), encoding="utf-8"))
            rel = json.load(open(os.path.join(BASE, "gametora_data", "相性關係.json"), encoding="utf-8"))
            if not (c and s and k and rel.get("groups")):
                fail("執行期資料", "資料為空")
            else:
                ok("執行期資料", "角色 %d、支援卡 %d、技能 %d、相性組 %d" % (len(c), len(s), len(k), len(rel["groups"])))
        except Exception as e:
            fail("執行期資料", "讀取失敗：" + str(e))
    icons = glob.glob(os.path.join(BASE, "gametora_data", "icons", "*.png"))
    if len(icons) >= 50:
        ok("技能圖示", "%d 張" % len(icons))
    else:
        fail("技能圖示", "數量不足：%d" % len(icons))


def check_personal():
    try:
        h = json.load(open(os.path.join(BASE, "馬娘庫.json"), encoding="utf-8"))
        s = json.load(open(os.path.join(BASE, "支援卡庫.json"), encoding="utf-8"))
        p = json.load(open(os.path.join(BASE, "父母庫.json"), encoding="utf-8"))
        t = json.load(open(os.path.join(BASE, "種馬評級.json"), encoding="utf-8"))
        d = json.load(open(os.path.join(BASE, "我的方案存檔.json"), encoding="utf-8"))
        assert isinstance(h.get("horses"), list)
        for k in ("速度", "力量", "持久力", "意志力", "智力", "友人團體"):
            assert isinstance(s.get(k), list)
        assert isinstance(p.get("parents"), list)
        assert isinstance(t.get("horses"), list)
        assert isinstance(d.get("decks"), dict)
        ok("個人庫格式", "馬娘 %d、父母 %d、方案 %d" % (len(h["horses"]), len(p["parents"]), len(d["decks"])))
    except Exception as e:
        fail("個人庫格式", str(e))


def check_images():
    chars = glob.glob(os.path.join(BASE, "uma_assets", "*.png"))
    supps = sorted(glob.glob(os.path.join(BASE, "uma_assets", "supports", "*.png")))
    th = glob.glob(os.path.join(BASE, "uma_assets", "supports_t", "*.webp"))
    if len(chars) < 100 or len(supps) < 100 or len(th) < 100:
        fail("圖片素材", "角色頭像 %d、支援卡封面 %d、縮圖 %d" % (len(chars), len(supps), len(th)))
    else:
        ok("圖片素材", "角色頭像 %d、支援卡封面 %d、縮圖 %d" % (len(chars), len(supps), len(th)))
    bad = []
    from PIL import Image
    for f in chars:
        try:
            im = Image.open(f)
            if im.size != (128, 128):
                bad.append("%s 尺寸 %s" % (os.path.basename(f), im.size))
            elif ("A" not in im.mode and "transparency" not in im.info):
                bad.append(os.path.basename(f) + " 無透明")
        except Exception as e:
            bad.append(os.path.basename(f) + " " + str(e))
    if bad:
        fail("角色頭像規格", "; ".join(bad[:5]))
    else:
        ok("角色頭像規格", "%d 張皆 128×128 透明 PNG" % len(chars))
    bad = []
    for f in supps:
        try:
            im = Image.open(f)
            if im.size != (450, 600):
                bad.append("%s 尺寸 %s" % (os.path.basename(f), im.size))
        except Exception as e:
            bad.append(os.path.basename(f) + " " + str(e))
    if bad:
        fail("支援卡封面規格", "; ".join(bad[:5]))
    else:
        ok("支援卡封面規格", "%d 張皆 450×600" % len(supps))
    bad = []
    for f in th:
        try:
            im = Image.open(f)
            if im.size != (160, 213):
                bad.append("%s 尺寸 %s" % (os.path.basename(f), im.size))
        except Exception as e:
            bad.append(os.path.basename(f) + " " + str(e))
    if bad:
        fail("縮圖規格", "; ".join(bad[:5]))
    else:
        ok("縮圖規格", "%d 張皆 160×213 webp" % len(th))


PAGES = ["index.html", "配卡百科.html", "自有馬娘庫.html", "支援卡庫總覽.html", "種馬配型庫.html", "因子評分.html"]


def check_pages():
    from html.parser import HTMLParser
    class _P(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.refs = []
        def handle_starttag(self, tag, attrs):
            if tag in ("script", "style", "meta", "link", "base"):
                if tag == "link":
                    for k, v in attrs:
                        if k == "href" and v:
                            self.refs.append(v)
                return
            for k, v in attrs:
                if k in ("src", "href") and v:
                    self.refs.append(v)
    missing = [p for p in PAGES if not os.path.exists(os.path.join(BASE, p))]
    if missing:
        fail("頁面生成", "缺少 " + ", ".join(missing))
        return []
    refs = set()
    broken = []
    for p in PAGES:
        txt = open(os.path.join(BASE, p), encoding="utf-8", errors="ignore").read()
        parser = _P()
        try:
            parser.feed(txt)
        except Exception:
            pass
        for u in parser.refs:
            u = u.strip()
            if not u or u.startswith(("#", "http://", "https://", "data:", "mailto:", "javascript:")):
                continue
            if "'" in u or "+" in u or "{" in u or "}" in u or " " in u:
                continue
            u = u.split("#", 1)[0].split("?", 1)[0]
            if not u:
                continue
            path = urllib.parse.unquote(u).lstrip("/")
            if not os.path.exists(os.path.join(BASE, path)):
                broken.append("%s → %s" % (p, u))
            elif path.lower().endswith((".png", ".webp", ".jpg", ".jpeg", ".gif", ".svg")):
                refs.add(path)
        if p == "index.html" and "checkUpdateBtn" not in txt:
            broken.append("index.html 缺少檢查更新按鈕")
        if p == "index.html" and "versionInfo" not in txt:
            broken.append("index.html 缺少版本顯示")
    if broken:
        fail("頁面引用", "; ".join(broken[:8]))
    else:
        ok("頁面引用", "%d 頁、%d 個本機圖片引用皆存在" % (len(PAGES), len(refs)))
    return sorted(refs)

def check_routes_and_docs():
    try:
        from umalib.api import API_SPECS, find_api
        from umalib.adapters import ADAPTER_SPECS
        import _serve
        bad = []
        for sp in API_SPECS:
            if not hasattr(_serve.Handler, sp.handler):
                bad.append("Handler 缺少 " + sp.handler)
        for a in ADAPTER_SPECS:
            if not os.path.exists(os.path.join(BASE, a.implementation)):
                bad.append("Adapter 檔案不存在：" + a.implementation)
        if bad:
            fail("南北向契約", "; ".join(bad[:6]))
        else:
            ok("南北向契約", "北向 %d 條、南向 %d 個，Handler／檔案皆對齊" % (len(API_SPECS), len(ADAPTER_SPECS)))
        docp = os.path.join(BASE, "docs", "API.md")
        if os.path.exists(docp):
            doc = open(docp, encoding="utf-8").read()
            undoc = [("%s %s" % (sp.method, sp.path)) for sp in API_SPECS
                     if sp.path not in doc or sp.method not in doc]
            if undoc:
                warn("API 文件覆蓋", "文件未列出：" + ", ".join(undoc[:5]))
            else:
                ok("API 文件覆蓋", "%d 條端點皆有文件" % len(API_SPECS))
        for removed in ("/api/decide-status", "/api/queue-status", "/api/accept-status",
                        "/api/accept", "/api/queue", "/api/decide"):
            if find_api("GET", removed) or find_api("POST", removed):
                fail("內部路由移除", removed)
        ok("內部路由移除", "工作流路由不存在")
    except Exception as e:
        fail("南北向契約", str(e))


def check_sensitive():
    pats = [
        (r"G:\\\\|G:/", "本機 G 盤路徑"),
        (r"C:\\\\Users", "本機使用者路徑"),
        (r"_sync_memory|_tools\\b|mem_account|_gen_changelog|_gen_account|_gen_voucher|_gen_mobile|_gen_accept|_serve_boot", "內部模組或工具"),
        (r"內部文件|驗收清單|開工佇列|決策回覆|更新日誌|帳號資料", "內部檔案或頁面"),
        (r"morrytoto/uma-musume-db", "私有倉路徑"),
        (r"127\\.0\\.0\\.1:10808", "本機代理"),
    ]
    skip_dirs = {".git", "__pycache__", "backup", "uma_assets", "assets", "theme_assets", "icons"}
    hits = []
    for root, dirs, fs in os.walk(BASE):
        dirs[:] = [d for d in dirs if d not in skip_dirs and d not in ("_data", "raw")]
        relroot = os.path.relpath(root, BASE).replace("\\", "/")
        if relroot.startswith("gametora_data") and relroot != "gametora_data":
            continue
        for f in fs:
            if not f.endswith((".py", ".js", ".json", ".html", ".md", ".bat", ".ps1", ".txt")):
                continue
            if f in ("_selfcheck.py", "characters_stats.json", "skills_i18n.json", "_gt_rel.json", "_gt_relmem.json", "_t2s.json", "支援卡庫總覽_模板.html"):
                continue
            p = os.path.join(root, f)
            if os.path.getsize(p) > 3_500_000:
                continue
            try:
                txt = open(p, encoding="utf-8", errors="ignore").read()
            except Exception:
                continue
            for pat, name in pats:
                if re.search(pat, txt):
                    hits.append("%s：%s" % (os.path.relpath(p, BASE), name))
    if hits:
        fail("敏感殘留", "; ".join(sorted(set(hits))[:8]))
    else:
        ok("敏感殘留", "無本機路徑、私有倉、內部檔案或記憶體工具殘留")


def check_api():
    # 跑一個臨時服務做 smoke（不改任何資料）
    try:
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
        s.close()
        env = dict(os.environ, PYTHONUTF8="1")
        flags = 0x08000000 if os.name == "nt" else 0
        p = subprocess.Popen([sys.executable, os.path.join(BASE, "_serve.py"), str(port)],
                             cwd=BASE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                             creationflags=flags)
        base = "http://127.0.0.1:%d" % port
        ready = False
        for _ in range(50):
            try:
                urllib.request.urlopen(base + "/api/version", timeout=1).read()
                ready = True
                break
            except Exception:
                time.sleep(0.15)
        if not ready:
            fail("API smoke", "服務未啟動")
            return
        tests = [
            ("/api/version", lambda d: d.get("ok") and d.get("version")),
            ("/api/decks", lambda d: d.get("ok")),
            ("/api/cards-state", lambda d: d.get("ok")),
            ("/api/horse-list", lambda d: d.get("ok")),
            ("/api/catalog?kind=horse", lambda d: d.get("ok")),
            ("/api/catalog?kind=card", lambda d: d.get("ok")),
            ("/api/parents", lambda d: d.get("ok")),
            ("/api/build-status", lambda d: d.get("ok")),
            ("/api/ocr/status", lambda d: "available" in d),
            ("/api/mem/status", lambda d: d.get("ok") is False and d.get("configured") is False),
            ("/api/mem/resources", lambda d: d.get("ok") is False and d.get("configured") is False),
        ]
        bad = []
        for path, fn in tests:
            try:
                raw = urllib.request.urlopen(base + path, timeout=10).read()
                d = json.loads(raw.decode("utf-8"))
                if not fn(d):
                    bad.append(path + " 回應不符")
            except Exception as e:
                bad.append(path + " " + str(e))
        # 已下線路由需 404
        for path in ("/api/decide-status", "/api/queue-status", "/api/accept-status"):
            try:
                urllib.request.urlopen(base + path, timeout=3).read()
                bad.append(path + " 仍存在")
            except urllib.error.HTTPError as e:
                if e.code != 404:
                    bad.append(path + " 回 %d" % e.code)
            except Exception:
                pass
        if bad:
            fail("API smoke", "; ".join(bad[:6]))
        else:
            ok("API smoke", "%d 個 GET 端點與 stub／404 行為正常" % len(tests))
    except Exception as e:
        fail("API smoke", str(e))
    finally:
        try:
            p.terminate()
            p.wait(timeout=5)
        except Exception:
            try:
                p.kill()
            except Exception:
                pass


def find_browser():
    cands = [
        os.path.join(os.environ.get("ProgramFiles", ""), "Google", "Chrome", "Application", "chrome.exe"),
        os.path.join(os.environ.get("ProgramFiles(x86)", ""), "Google", "Chrome", "Application", "chrome.exe"),
        os.path.join(os.environ.get("ProgramFiles(x86)", ""), "Microsoft", "Edge", "Application", "msedge.exe"),
        os.path.join(os.environ.get("ProgramFiles", ""), "Microsoft", "Edge", "Application", "msedge.exe"),
    ]
    for p in cands:
        if p and os.path.exists(p):
            return p
    return None


def check_browser(refs):
    br = find_browser()
    if not br:
        warn("瀏覽器圖片解碼", "找不到 Chrome／Edge，略過 naturalWidth 檢查")
        return
    # 從頁面引用挑所有本機圖片，加上 placeholder；以無頭瀏覽器載入檢查 naturalWidth
    import random
    imgs = sorted(set(refs))
    if os.path.exists(os.path.join(BASE, "icons", "placeholder.png")):
        imgs.append("icons/placeholder.png")
    if not imgs:
        warn("瀏覽器圖片解碼", "頁面未引用圖片")
        return
    tmp = os.path.join(BASE, "_selfcheck_images.html")
    try:
        parts = ["<!DOCTYPE html><meta charset='utf-8'><body>"]
        for u in imgs:
            full = os.path.join(BASE, u.replace("/", os.sep))
            url = "file:///" + urllib.parse.quote(full.replace("\\", "/"))
            parts.append('<img data-src="%s" src="%s">' % (u.replace('"', "&quot;"), htmlmod.escape(url)))
        parts.append("""<script>
window.addEventListener('load', function(){
  setTimeout(function(){
    var imgs=[].slice.call(document.images);
    var bad=imgs.filter(function(i){return !(i.complete && i.naturalWidth>0);}).map(function(i){return i.getAttribute('data-src');});
    var d=document.createElement('div'); d.id='selfcheck-out';
    d.textContent='TOTAL='+imgs.length+';BAD='+bad.length+';'+bad.slice(0,8).join('|');
    document.body.appendChild(d);
  }, 1200);
});
</script></body>""")
        open(tmp, "w", encoding="utf-8").write("".join(parts))
        flags = 0x08000000 if os.name == "nt" else 0
        r = subprocess.run([br, "--headless=new", "--disable-gpu", "--no-sandbox",
                            "--allow-file-access-from-files", "--virtual-time-budget=8000",
                            "--dump-dom", "file:///" + urllib.parse.quote(tmp.replace("\\", "/"))],
                           capture_output=True, timeout=90, creationflags=flags)
        out = (r.stdout or b"").decode("utf-8", "ignore")
        m = re.search(r'TOTAL=(\d+);BAD=(\d+);(.*?)(?:</div>|<)', out, re.S)
        if not m:
            warn("瀏覽器圖片解碼", "無頭瀏覽器未回傳結果")
        elif int(m.group(2)) == 0:
            ok("瀏覽器圖片解碼", "naturalWidth>0：%s 張全部通過" % m.group(1))
        else:
            fail("瀏覽器圖片解碼", "%s／%s 張載入失敗：%s" % (m.group(2), m.group(1), m.group(3).strip()[:200]))
    except Exception as e:
        warn("瀏覽器圖片解碼", "檢查失敗：" + str(e))
    finally:
        try:
            os.remove(tmp)
        except OSError:
            pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--first-run", action="store_true")
    ap.add_argument("--quick", action="store_true")
    a = ap.parse_args()
    check_required()
    check_runtime()
    check_personal()
    check_images()
    refs = check_pages()
    check_routes_and_docs()
    check_sensitive()
    if not a.quick:
        check_api()
        check_browser(refs)
    fails = [x for x in RESULTS if x[0] == "FAIL"]
    warns = [x for x in RESULTS if x[0] == "WARN"]
    print("\n自檢結果：PASS %d、WARN %d、FAIL %d" % (len(RESULTS) - len(fails) - len(warns), len(warns), len(fails)))
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
