# -*- coding: utf-8 -*-
"""本地服務：靜態頁 + 馬娘覺醒／支援卡等級凸數寫回 + 新增馬娘／支援卡。

啟動：pythonw _serve.py 8472
頁面：http://127.0.0.1:8472/配卡百科.html
"""
import http.server, json, os, re, subprocess, sys, threading, time, urllib.request
import glob, shutil

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
from umalib.levels import cap_of, level_text
from umalib.rebuild_rule import need_rebuild, key_cx
from umalib.api import find_api
from umalib.adapters import gametora
from umalib import card_bind as _card_bind
DB = os.path.join(BASE, "馬娘庫.json")
CARD_DB = os.path.join(BASE, "支援卡庫.json")
PARENT_FILE = "父母庫.json"
DECKS_FILE = "我的方案存檔.json"
CHARS = os.path.join(BASE, "gametora_data", "characters.json")

_CHARS_DATA = None


def _char_skills():
    """card_id → characters.json 條目（惰性載入）。"""
    global _CHARS_DATA
    if _CHARS_DATA is None:
        try:
            _CHARS_DATA = {str(c.get("card_id")): c
                           for c in json.load(open(CHARS, encoding="utf-8")) if c.get("card_id")}
        except Exception:
            _CHARS_DATA = {}
    return _CHARS_DATA


def _is_readonly_parent(rec):
    """父母庫紀錄是否為唯讀匯入資料（不可修改／刪除）。"""
    if not isinstance(rec, dict):
        return False
    if rec.get("trained_chara_id") is not None:
        return True
    src = rec.get("來源")
    if isinstance(src, dict) and src.get("實讀"):
        return True
    return bool(re.match(r"^M\d+$", str(rec.get("id") or "")))


def _search_text(rec):
    """父母庫紀錄的搜尋文本：該卡技能名＋描述＋這匹的因子名＋固有／備註。"""
    out = []
    c = _char_skills().get(str(rec.get("card_id") or ""))
    if c:
        for k in ("skills_innate", "skills_awakening"):
            for s in (c.get(k) or []):
                if s.get("name"):
                    out.append(s["name"])
                if s.get("desc"):
                    out.append(s["desc"])
    fac = rec.get("因子") or {}
    for x in (fac.get("青") or []):
        if isinstance(x, dict) and x.get("項"):
            out.append(x["項"])
    if isinstance(fac.get("赤"), dict) and fac["赤"].get("項"):
        out.append(fac["赤"]["項"])
    for x in (fac.get("白") or []):
        if isinstance(x, dict) and x.get("名"):
            out.append(x["名"])
    if rec.get("固有"):
        out.append(rec["固有"])
    if rec.get("備註"):
        out.append(rec["備註"])
    return " ".join(out)

SUPPS = os.path.join(BASE, "gametora_data", "supports.json")
BUILD_LOG = os.path.join(BASE, "_build.log")
OVERVIEW = os.path.join(BASE, "_gen_support_overview.py")
try:
    PORT = int(sys.argv[1]) if len(sys.argv) > 1 and str(sys.argv[1]).isdigit() else 8472
except Exception:
    PORT = 8472

LOCK = threading.Lock()
BUILD = {"proc": None, "kind": ""}

GROUP_OF = {"友人": "友人團體", "團體": "友人團體"}
RANK = {"S+": 9, "S": 8, "A": 7, "B": 6, "C": 5, "D": 4, "E": 3, "F": 2, "G": 1}


def _load(p):
    return json.load(open(p, encoding="utf-8"))


def _save(p, obj):
    json.dump(obj, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def _find_card(db, name, title):
    for _k, arr in db.items():
        if not isinstance(arr, list):
            continue
        for c in arr:
            if isinstance(c, dict) and c.get("名稱") == name and c.get("卡名") == title:
                return c
    return None


def _decks_load():
    """自訂配卡方案存檔：{"version":1,"decks":{馬娘名:[{name,slots,sig,t}]}}"""
    try:
        o = _load(os.path.join(BASE, DECKS_FILE))
        d = o.get("decks") if isinstance(o, dict) else None
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def _card_state():
    db = _load(CARD_DB)
    out = {}
    for _k, arr in db.items():
        if not isinstance(arr, list):
            continue
        for c in arr:
            if not isinstance(c, dict) or not c.get("名稱"):
                continue
            m = re.search(r"(\d+)", str(c.get("目前等級") or ""))
            out["%s|%s" % (c["名稱"], c.get("卡名") or "")] = {
                "lv": int(m.group(1)) if m else 1,
                "cx": int(c.get("凸數") or 0),
            }
    return out


# ── 新增：由總庫元資料生成一筆記錄 ──────────────────────────────

def _best(apt, keys):
    best, bs = None, -1
    for k in keys:
        s = RANK.get(str(apt.get(k) or "").upper(), -1)
        if s > bs:
            bs, best = s, k
    return best


def _horse_record(c, awaken=1, star=None):
    apt = c.get("aptitude") or {}
    dist = _best(apt, ["短距離", "一哩", "中距離", "長距離"]) or "中距離"
    style = _best(apt, ["領頭", "前列", "居中", "後追"]) or "前列"
    ground = _best(apt, ["草地", "沙地"]) or "草地"
    aw = [x.get("name") for x in (c.get("skills_awakening") or []) if x.get("name")]
    inn = [x.get("name") for x in (c.get("skills_innate") or []) if x.get("name")]
    uni = [x.get("name") for x in (c.get("skills_unique") or []) if x.get("name")]
    _full = c.get("full_name") or ""
    _title = c.get("title") or ""
    _name = c.get("name") or ""
    if _title and not _full.startswith(_title):
        _full = _title + _name
    base_star = int(c.get("rarity") or 3)
    star_now = base_star if star is None else max(base_star, min(5, int(star)))
    awaken_lv = max(1, min(5, int(awaken or 1)))
    note = "由總庫新增；適性／成長率／技能為角色固定資料"
    if star_now != base_star or awaken_lv != 1:
        note += "；加入時設定★%d・覺醒 Lv%d" % (star_now, awaken_lv)
    rec = {
        "card_id": c.get("card_id"),
        "name": _name,
        "title": _title,
        "full_name": _full,
        "star_now": star_now,
        "star_base": base_star,
        "awaken_lv": awaken_lv,
        "awaken_max": 5,
        "aptitude": apt,
        "growth": c.get("growth") or {},
        "stats_5star": c.get("stats_5star") or {},
        "unique": uni,
        "skills_awaken": aw[:4],
        "skills_innate": inn,
        "scene": "%s・%s（%s）" % (dist, style, ground),
        "advice": ("加入時設定★%d・覺醒 Lv%d" % (star_now, awaken_lv)
                   if (star_now != base_star or awaken_lv != 1) else "新加入，覺醒未設定"),
        "release_zh_tw": c.get("release_zh_tw") or "",
        "source": c.get("source") or "",
        "note": note,
        "awaken_skills_lv": {str(i + 2): n for i, n in enumerate(aw[:4])},
    }
    # 位置傾向：新加入的馬娘也自動帶上（規則在 _tendency.py，與批次腳本同一套）
    try:
        from umalib import tendency as _tendency
        rec["tendency"] = _tendency.guess(rec)
    except Exception:
        pass
    return rec


def _card_record(s, cx=0):
    try:
        cx = int(cx)
    except (TypeError, ValueError):
        cx = 0
    if not 0 <= cx <= 4:
        raise ValueError("凸數必須 0–4，收到 %r" % (cx,))
    eff = {e.get("name"): e.get("max") for e in (s.get("effects") or [])}
    bonus = {}
    for nm, mx in eff.items():
        if mx is None:
            continue
        if "友情" in nm:
            bonus["友情加成"] = "%s%%" % mx
        elif "幹勁" in nm:
            bonus["幹勁效果"] = "%s%%" % mx
        elif "訓練效果" in nm:
            bonus["訓練效果"] = "%s%%" % mx
        elif "擅長" in nm:
            bonus["擅長率"] = mx
        elif "競賽" in nm:
            bonus["競賽加成"] = "%s%%" % mx
        elif "初期情誼" in nm or "初期羈絆" in nm:
            bonus["初期情誼"] = mx
    hints = [h.get("name") for h in (s.get("hint_skills") or []) if h.get("name")]
    _kc = key_cx(s.get("name"), s.get("title"))
    kc_txt = "—" if _kc < 0 else ("滿破" if _kc == 4 else "%d凸" % _kc)
    rar = s.get("rarity") or "SSR"
    rec = {
        "名稱": s.get("name"),
        "卡名": s.get("title"),
        "稀有": rar,
        "凸數": cx,
        "凸數文字": "滿破" if cx == 4 else "%d凸" % cx,
        "加成": bonus,
        "技能方向": "／".join(hints[:8]),
        "用途": "%s卡｜%s" % (s.get("type") or "", "／".join(hints[:3])),
        "升級建議": "新加入，待練",
        "關鍵凸": kc_txt,
        "評級": "",
        "距離": "",
        "腳質": "",
        "目前等級": level_text(rar, cx),
    }
    _card_bind.settle(rec)
    return rec


def _catalog_horses():
    db = _load(DB)
    have = {h.get("card_id") for h in db.get("horses", [])}
    out = []
    for c in _load(CHARS):
        if c.get("card_id") in have:
            continue
        if not c.get("release_zh_tw"):      # 台服未實裝的不列，避免日文原名混進庫
            continue
        out.append({
            "id": c.get("card_id"),
            "name": c.get("name"),
            "title": c.get("title"),
            "rarity": c.get("rarity"),
            "release": c.get("release_zh_tw") or "",
        })
    out.sort(key=lambda x: (-(x.get("rarity") or 0), x.get("release") or "", x.get("name") or ""))
    return out


def _catalog_cards():
    lib = _load(CARD_DB)
    have = set()
    for _k, arr in lib.items():
        if isinstance(arr, list):
            for c in arr:
                if isinstance(c, dict):
                    have.add(c.get("名稱") + "|" + str(c.get("卡名")))
    out = []
    for s in _load(SUPPS):
        key = (s.get("name") or "") + "|" + (s.get("title") or "")
        if key in have:
            continue
        if not s.get("release_zh_tw"):      # 台服未實裝
            continue
        out.append({
            "id": s.get("id"),
            "name": s.get("name"),
            "title": s.get("title"),
            "rarity": s.get("rarity"),
            "type": s.get("type"),
            "release": s.get("release_zh_tw") or "",
        })
    out.sort(key=lambda x: (x.get("type") or "", x.get("rarity") or "", x.get("name") or ""))
    return out


# ---------- 圖片識別（本地 OCR 比對卡池） ----------
OCR_PS = os.path.join(BASE, "_ocr.ps1")

# 日文新字體／異體字 → 繁體正字（OCR 兩引擎常輸出日文異體）
_VAR = {
    "絶": "絕", "説": "說", "対": "對", "伝": "傳", "図": "圖", "転": "轉", "実": "實",
    "変": "變", "応": "應", "気": "氣", "楽": "樂", "戦": "戰", "単": "單", "団": "團",
    "沢": "澤", "広": "廣", "辺": "邊", "悪": "惡", "圧": "壓", "医": "醫", "鉄": "鐵",
    "稲": "稻", "顔": "顏", "験": "驗", "発": "發", "経": "經", "総": "總", "関": "關",
    "剣": "劍", "検": "檢", "様": "樣", "権": "權", "観": "觀", "訳": "譯", "読": "讀",
    "絵": "繪", "児": "兒", "亜": "亞", "竜": "龍", "宝": "寶", "国": "國", "黒": "黑",
    "徳": "德", "県": "縣", "闘": "鬥", "雰": "氛", "囲": "圍", "覚": "覺", "悪": "惡",
    "恵": "惠", "勲": "勳", "園": "園", "円": "圓", "縁": "緣", "塩": "鹽", "扇": "扇",
}


def _ocr_norm(s):
    s = (s or "").upper()
    out = []
    for ch in s:
        if ("\u4e00" <= ch <= "\u9fff") or ("\u3040" <= ch <= "\u30ff") or ch.isalnum():
            out.append(_VAR.get(ch, ch))
    return "".join(out)


def _cov(needle, hay):
    a = set(needle)
    if not a:
        return 0.0
    return len(a & set(hay)) / float(len(a))


def _lcs(needle, hay):
    if not needle:
        return 0.0
    if needle in hay:
        return 1.0
    from difflib import SequenceMatcher
    sm = SequenceMatcher(None, hay, needle, autojunk=False)
    m = sm.find_longest_match(0, len(hay), 0, len(needle))
    return m.size / float(len(needle))


def _ps_exe():
    """powershell.exe 的絕對路徑；某些進程環境的 PATH 被裁剪，裸名會 WinError 2。"""
    p = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"),
                     r"System32\WindowsPowerShell\v1.0\powershell.exe")
    return p if os.path.exists(p) else "powershell.exe"


def _require_ocr():
    try:
        import _ocr_check
        if not _ocr_check.is_available():
            raise ValueError(_ocr_check.status().get("message") or "Windows 繁體中文 OCR 不可用")
    except ValueError:
        raise
    except Exception as e:
        raise ValueError("無法檢查 Windows OCR：" + str(e))


def _run_ocr(path):
    r = subprocess.run([_ps_exe(), "-NoProfile", "-ExecutionPolicy", "Bypass",
                        "-File", OCR_PS, "-Path", path],
                       capture_output=True, timeout=90,
                       creationflags=(0x08000000 if os.name == "nt" else 0))
    return (r.stdout or b"").decode("utf-8", "ignore")


def _ocr_text(raw):
    seen, out = set(), []
    for ln in (raw or "").splitlines():
        s = ln.strip()
        if not s or s.startswith("===") or s in seen:
            continue
        seen.add(s)
        out.append(s)
    return "\n".join(out)


# 圖片裡的覺醒標註：OCR 可能出「覺醒Lv3」「覺醒 3/5」「覚醒Lv3」「覺醒等級 3」「覺 醒 4」
_AW_RE = re.compile(r"[覺覚觉][\s:：]*醒\s*(?:等\s*級?)?\s*(?:LV|lv|Lv)?\s*[:：]?\s*([1-5])\s*(?:[/／]\s*5)?")


def _ocr_awaken(text):
    """從 OCR 全文抓覺醒等級（1–5）；抓不到回 None。"""
    if not text:
        return None
    for m in _AW_RE.finditer(text):
        try:
            v = int(m.group(1))
        except (TypeError, ValueError):
            continue
        if 1 <= v <= 5:
            return v
    return None


def _ocr_candidates(text, kind):
    """依 OCR 文字在整個卡池裡排候選；exists 標記是否已在自有庫。"""
    txt = _ocr_norm(text)
    if not txt:
        return []
    pool = []
    if kind == "card":
        db = _load(CARD_DB)
        have = set()
        for _k, arr in db.items():
            if isinstance(arr, list):
                for c in arr:
                    if isinstance(c, dict):
                        have.add((c.get("名稱") or "") + "|" + str(c.get("卡名") or ""))
        for s in _load(SUPPS):
            if not s.get("release_zh_tw"):
                continue
            nm = _ocr_norm(s.get("name"))
            tt = _ocr_norm((s.get("title") or "").strip("[]（） ()"))
            rough = max(_cov(nm, txt), _cov(tt, txt))
            if rough < 0.34:
                continue
            pool.append((rough, s.get("id"), s.get("name"), s.get("title"),
                         s.get("type"), s.get("rarity"),
                         (s.get("name") or "") + "|" + (s.get("title") or ""), nm, tt))
        pool.sort(key=lambda x: -x[0])
        pool = pool[:90]
        out = []
        for rough, cid, nm0, tt0, typ, rar, key, nm, tt in pool:
            sn = 0.62 * _lcs(nm, txt) + 0.38 * _cov(nm, txt)
            st = 0.62 * _lcs(tt, txt) + 0.38 * _cov(tt, txt)
            score = 0.55 * sn + 0.45 * st
            out.append({"id": cid, "name": nm0, "title": tt0, "type": typ or "",
                        "rarity": rar or "", "score": round(score, 3),
                        "exists": key in have, "kind": "card"})
    else:
        db = _load(DB)
        have = {h.get("card_id") for h in db.get("horses", [])}
        for c in _load(CHARS):
            if not c.get("release_zh_tw"):
                continue
            nm = _ocr_norm(c.get("name"))
            tt = _ocr_norm((c.get("title") or "").strip("[]（） ()"))
            rough = max(_cov(nm, txt), _cov(tt, txt))
            if rough < 0.34:
                continue
            pool.append((rough, c.get("card_id"), c.get("name"), c.get("title"),
                         c.get("rarity"), nm, tt))
        pool.sort(key=lambda x: -x[0])
        pool = pool[:90]
        out = []
        for rough, cid, nm0, tt0, rar, nm, tt in pool:
            sn = 0.62 * _lcs(nm, txt) + 0.38 * _cov(nm, txt)
            st = 0.62 * _lcs(tt, txt) + 0.38 * _cov(tt, txt)
            score = 0.55 * sn + 0.45 * st
            out.append({"id": cid, "name": nm0, "title": tt0, "rarity": rar or 0,
                        "score": round(score, 3), "exists": cid in have, "kind": "horse"})
    out.sort(key=lambda x: -x["score"])
    return out[:8]


BUILD_STEPS = os.path.join(BASE, "_build_steps.py")
ABORT_FLAG = os.path.join(BASE, "_abort.flag")
ABORT_HARD = 60          # 優雅中止超過這個秒數就硬殺進程樹


def _clear_abort():
    try:
        os.remove(ABORT_FLAG)
    except OSError:
        pass


def _start_build(kind):
    """kind: 'overview' 只重出支援卡總覽；其餘（full／touch／cards／horses）走全鏈。"""
    with LOCK:
        if BUILD.get("running"):
            BUILD["pending"] = True
            return False
        _clear_abort()
        BUILD["running"] = True
        BUILD["kind"] = kind
        BUILD["started"] = time.time()
        BUILD["aborting"] = None
        flags = 0x08000000 if os.name == "nt" else 0

        def finish():
            BUILD["proc"] = None
            BUILD["running"] = False
            BUILD["aborting"] = None
            BUILD["ended"] = time.time()
            if BUILD.pop("pending", False):
                _start_build("pending")

        def run():
            try:
                p = subprocess.Popen(
                    [sys.executable, BUILD_STEPS, "overview" if kind == "overview" else "full"],
                    cwd=BASE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                    creationflags=flags)
                BUILD["proc"] = p
                while p.poll() is None:
                    ab = BUILD.get("aborting")
                    if ab and time.time() - ab > ABORT_HARD:
                        subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)],
                                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                       creationflags=flags)
                        break
                    time.sleep(0.25)
            except Exception:
                pass
            finally:
                finish()

        threading.Thread(target=run, daemon=True).start()
        return True


def _abort_build():
    """寫中止旗標：流水線在下一步開始前退出；超過 60 秒由 run() 硬殺進程樹。"""
    with LOCK:
        if not BUILD.get("running"):
            return False
        try:
            open(ABORT_FLAG, "w").write(str(time.time()))
        except OSError:
            pass
        BUILD["aborting"] = time.time()
        BUILD["pending"] = True
        return True


DEBOUNCE = {"timer": None}


def _touch_build(delay=20):
    """馬娘星級／覺醒：延遲重建，連點只跑最後一次。"""
    with LOCK:
        t = DEBOUNCE.get("timer")
        if t:
            t.cancel()

        def fire():
            with LOCK:
                DEBOUNCE["timer"] = None
            _start_build("touch")

        nt = threading.Timer(delay, fire)
        nt.daemon = True
        DEBOUNCE["timer"] = nt
        nt.start()
    return delay


COVER_DIRS = [os.path.join(BASE, "uma_assets", "supports")]
_COVER_MEM = {}
_COVER_FAIL = set()
_COVER_LOCK = threading.Lock()


def _cover_bytes(cid):
    """支援卡封面：先查本機，缺則向 gametora 抓一次並存檔。"""
    with _COVER_LOCK:
        if cid in _COVER_MEM:
            return _COVER_MEM[cid]
    for d in COVER_DIRS:
        p = os.path.join(d, cid + ".png")
        try:
            if os.path.exists(p) and os.path.getsize(p) > 2000:
                with open(p, "rb") as f:
                    b = f.read()
                with _COVER_LOCK:
                    _COVER_MEM[cid] = b
                return b
        except Exception:
            pass
    with _COVER_LOCK:
        if cid in _COVER_FAIL:
            return None
    b = gametora.fetch_support_cover(
        cid,
        timeout=8,
        proxies=[None, {}],
        min_size=2000,
    )
    if not b:
        with _COVER_LOCK:
            _COVER_FAIL.add(cid)
        return None
    try:
        os.makedirs(COVER_DIRS[0], exist_ok=True)
        with open(os.path.join(COVER_DIRS[0], cid + ".png"), "wb") as f:
            f.write(b)
    except Exception:
        pass
    with _COVER_LOCK:
        _COVER_MEM[cid] = b
    return b


def _build_status():
    running = bool(BUILD.get("running"))
    tail = ""
    try:
        with open(BUILD_LOG, encoding="utf-8", errors="replace") as f:
            tail = f.read()[-400:]
    except Exception:
        pass
    return {"running": running, "done": ("[DONE]" in tail) and not running,
            "kind": BUILD.get("kind") or "", "tail": tail[-160:]}


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=BASE, **kw)

    def log_message(self, fmt, *args):
        pass

    def do_OPTIONS(self):
        self.send_response(204)
        self.end_headers()

    def _qs(self):
        return self.path.split("?", 1)[1] if "?" in self.path else ""

    def _dispatch_api(self, method):
        path = self.path.split("?")[0]
        spec = find_api(method, path)
        if not spec:
            return False
        getattr(self, spec.handler)()
        return True

    def do_GET(self):
        if self._dispatch_api("GET"):
            return
        super().do_GET()

    def do_POST(self):
        if self._dispatch_api("POST"):
            return
        self.send_error(404)

    # ---- 北向 GET handlers（由 umalib.api.registry 分發） ----
    def _api_decks(self):
        try:
            self._json(200, {"ok": True, "decks": _decks_load()})
        except Exception as e:
            self._json(500, {"ok": False, "err": str(e)})

    def _api_cards_state(self):
        try:
            self._json(200, {"ok": True, "cards": _card_state()})
        except Exception as e:
            self._json(500, {"ok": False, "err": str(e)})

    def _api_horse_list(self):
        try:
            import hashlib
            if BASE not in sys.path:
                sys.path.insert(0, BASE)
            from umalib import deck_io as _deck_io
            from umalib import deck_view as _deck_view
            rows = _deck_io.nav_rows()
            html = _deck_view.nav_html(rows)
            sig = hashlib.md5(html.encode("utf-8")).hexdigest()[:10]
            self._json(200, {"ok": True, "count": len(rows), "sig": sig, "html": html})
        except Exception as e:
            self._json(500, {"ok": False, "err": str(e)})

    def _api_catalog(self):
        try:
            kind = "card" if "kind=card" in self._qs() else "horse"
            items = _catalog_cards() if kind == "card" else _catalog_horses()
            self._json(200, {"ok": True, "kind": kind, "items": items})
        except Exception as e:
            self._json(500, {"ok": False, "err": str(e)})

    def _api_cover(self):
        try:
            cid = re.search(r"id=(\d+)", self._qs())
            cid = cid.group(1) if cid else ""
            data = _cover_bytes(cid) if cid else None
            if not data:
                self.send_response(404); self.end_headers(); return
            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.send_header("Cache-Control", "max-age=604800")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(data)
        except Exception:
            try:
                self.send_response(404); self.end_headers()
            except Exception:
                pass

    def _api_parents(self):
        try:
            _p = os.path.join(BASE, PARENT_FILE)
            par = (json.load(open(_p, encoding="utf-8")).get("parents") or []) if os.path.exists(_p) else []
            for _r in par:
                _r["_st"] = _search_text(_r)
            # own/bor 保留空壳，兼容尚未更新的旧页面
            self._json(200, {"ok": True, "parents": par, "n": len(par), "own": [], "bor": []})
        except Exception as e:
            self._json(500, {"ok": False, "err": str(e)})

    def _mem_stub(self):
        self._json(200, {"ok": False, "configured": False, "error": "未配置讀取器"})

    def _api_mem_status(self): self._mem_stub()
    def _api_mem_resources(self): self._mem_stub()
    def _api_mem_horses_preview(self): self._mem_stub()
    def _api_mem_cards_preview(self): self._mem_stub()
    def _api_mem_parents_preview(self): self._mem_stub()

    def _api_version(self):
        v = "dev"
        try:
            v = open(os.path.join(BASE, "VERSION"), encoding="utf-8").read().strip() or v
        except Exception:
            pass
        self._json(200, {"ok": True, "version": v, "api_version": "v1"})

    def _api_check_update(self):
        try:
            import _update_check as UC
            self._json(200, UC.check_for_update())
        except Exception as e:
            self._json(200, {"ok": False, "error": str(e)})

    def _api_ocr_status(self):
        try:
            import _ocr_check
            self._json(200, _ocr_check.status())
        except Exception as e:
            self._json(200, {"ok": True, "available": False, "language": "zh-Hant-TW",
                             "message": "無法偵測 OCR 語言包：" + str(e)})

    def _api_build_status(self):
        self._json(200, {"ok": True, **_build_status()})

    # ---- 北向 POST handlers（其餘直接指向既有方法） ----
    def _api_add_horses(self):
        return self._add_horses("nobuild=1" not in self.path)

    def _api_add_cards(self):
        return self._add_cards("nobuild=1" not in self.path)

    def _api_mem_switch(self): self._mem_stub()
    def _api_mem_read(self): self._mem_stub()
    def _api_mem_horses_apply(self): self._mem_stub()
    def _api_mem_cards_apply(self): self._mem_stub()
    def _api_mem_parents_apply(self): self._mem_stub()

    PARENT_DB = {"parents": PARENT_FILE}

    def _backup_db(self, which, fn):
        """寫入前先複製一份帶時間戳的備份到 backup/父母庫備份/，每個庫保留最近 40 份。"""
        try:
            if not os.path.exists(fn):
                return ""
            bdir = os.path.join(BASE, "backup", "父母庫備份")
            os.makedirs(bdir, exist_ok=True)
            stem = self.PARENT_DB[which].replace(".json", "")
            dst = os.path.join(bdir, "%s_%s_%03d.json" % (
                stem, time.strftime("%Y%m%d_%H%M%S"), int(time.time() * 1000) % 1000))
            shutil.copy2(fn, dst)
            olds = sorted(glob.glob(os.path.join(bdir, stem + "_*.json")))
            for p in olds[:-40]:
                try:
                    os.remove(p)
                except Exception:
                    pass
            return dst
        except Exception:
            return ""

    def _save_parent(self):
        try:
            data = self._body()
            which = "parents"
            fn = os.path.join(BASE, self.PARENT_DB[which])
            rec = {k: v for k, v in data.items() if k != "庫"}
            with LOCK:
                self._backup_db(which, fn)
                if os.path.exists(fn):
                    db = json.load(open(fn, encoding="utf-8"))
                else:
                    db = {"_meta": {"庫": self.PARENT_DB[which].replace(".json", ""),
                                    "建立": time.strftime("%Y-%m-%d %H:%M"),
                                    "說明": "培育結果紀錄，供種馬配型庫當父母／祖父母選用"}, "parents": []}
                arr = db.setdefault("parents", [])
                rec["id"] = "P%s-%03d" % (time.strftime("%Y%m%d"), len(arr) + 1)
                arr.append(rec)
                db.setdefault("_meta", {})["筆數"] = len(arr)
                db["_meta"]["更新"] = time.strftime("%Y-%m-%d %H:%M")
                json.dump(db, open(fn, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            self._json(200, {"ok": True, "count": len(arr), "id": rec["id"], "file": self.PARENT_DB[which]})
        except Exception as e:
            self._json(500, {"ok": False, "err": str(e)})

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(n) or b"{}")

    def _set_awaken(self):
        try:
            data = self._body()
            name = (data.get("name") or "").strip()
            lv = int(data.get("lv"))
            if not 1 <= lv <= 5:
                raise ValueError("lv must be 1-5")
            with LOCK:
                db = _load(DB)
                hit = [h for h in db["horses"]
                       if h.get("full_name") == name or h.get("name") == name]
                if len(hit) != 1:
                    raise LookupError("horse not found or ambiguous")
                hit[0]["awaken_lv"] = lv
                _save(DB, db)
            wait = _touch_build()
            self._json(200, {"ok": True, "name": name, "lv": lv, "rebuild_in": wait})
        except Exception as e:
            self._json(400, {"ok": False, "err": str(e)})

    def _set_star(self):
        """才能開花星級：寫回 star_now（綻放等級，即是否開過花的唯一依據）。"""
        try:
            data = self._body()
            name = (data.get("name") or "").strip()
            star = int(data.get("star"))
            with LOCK:
                db = _load(DB)
                hit = [h for h in db["horses"]
                       if h.get("full_name") == name or h.get("name") == name]
                if len(hit) != 1:
                    raise LookupError("horse not found or ambiguous")
                base = int(hit[0].get("star_base") or 1)
                if not base <= star <= 5:
                    raise ValueError("star must be %d-5" % base)
                hit[0]["star_now"] = star
                _save(DB, db)
            wait = _touch_build()
            self._json(200, {"ok": True, "name": name, "star": star,
                             "base": base, "rebuild_in": wait})
        except Exception as e:
            self._json(400, {"ok": False, "err": str(e)})

    def _set_card(self):
        try:
            data = self._body()
            name = (data.get("name") or "").strip()
            title = (data.get("title") or "").strip()
            cx = int(data.get("cx"))
            force = bool(data.get("force"))
            if not 0 <= cx <= 4:
                raise ValueError("凸數必須 0–4，收到 %d" % cx)
            with LOCK:
                db = _load(CARD_DB)
                c = _find_card(db, name, title)
                if not c:
                    raise LookupError("card not found")
                # Q128：台服週年後等級一律跟凸數走，忽略前端送來的 lv（舊頁面仍可能送舊值）
                cap = cap_of(c.get("稀有"), cx)
                lv = cap
                m = re.search(r"Lv\s*(\d+)", c.get("目前等級") or "")
                old_lv = int(m.group(1)) if m else 1
                old_cx = int(c.get("凸數") or 0)
                c["目前等級"] = "Lv%d" % lv
                c["凸數"] = cx
                c["凸數文字"] = "滿破" if cx == 4 else "%d凸" % cx
                _card_bind.settle(c)   # 評級綁定：凸數變了，評級同步換檔（方案 2）
                _save(CARD_DB, db)

            need, reason, _kind = need_rebuild(name, title, old_lv, old_cx, lv, cx)
            body = {"ok": True, "name": name, "title": title, "lv": lv, "cx": cx,
                    "cap": cap, "reason": reason, "grade": c.get("評級") or ""}

            # 使用者已在彈窗確認：無條件中止當前重建並按最新狀態重跑
            if force and BUILD.get("running"):
                body["aborted"] = _abort_build()
                body["rebuilding"] = False
                self._json(200, body)
                return

            if not need:
                # 未達觸發條件：只刷總覽，若正在重建則排隊補刷
                body["no_rebuild"] = True
                body["overview"] = _start_build("overview")
                self._json(200, body)
                return

            if BUILD.get("running"):
                if force:
                    body["aborted"] = _abort_build()
                body["busy"] = not force
                body["rebuilding"] = False
                self._json(200, body)
                return

            body["rebuilding"] = _start_build("touch")
            self._json(200, body)
        except Exception as e:
            self._json(400, {"ok": False, "err": str(e)})

    def _add_horses(self, build=True):
        try:
            body = self._body()
            ids = set(int(x) for x in (body.get("ids") or []))
            if not ids:
                raise ValueError("ids empty")
            aw_map = body.get("awaken") or {}   # {"<card_id>": 3} 覺醒等級
            star_map = body.get("star") or {}   # {"<card_id>": 5} 才能開花星級
            meta = {c.get("card_id"): c for c in _load(CHARS)}
            with LOCK:
                db = _load(DB)
                have = {h.get("card_id") for h in db["horses"]}
                added = []
                for i in sorted(ids):
                    if i in have or i not in meta:
                        continue
                    raw_aw = aw_map.get(str(i)) if str(i) in aw_map else aw_map.get(i)
                    try:
                        aw = int(raw_aw) if raw_aw not in (None, "") else 1
                    except (TypeError, ValueError):
                        aw = 1
                    if not 1 <= aw <= 5:
                        raise ValueError("覺醒等級必須 1–5，收到 %r" % (raw_aw,))
                    base = int(meta[i].get("rarity") or 3)
                    raw_st = star_map.get(str(i)) if str(i) in star_map else star_map.get(i)
                    try:
                        st = int(raw_st) if raw_st not in (None, "") else base
                    except (TypeError, ValueError):
                        st = base
                    if not base <= st <= 5:
                        raise ValueError("綻放星級必須 %d–5，收到 %r" % (base, raw_st))
                    rec = _horse_record(meta[i], aw, st)
                    db["horses"].append(rec)
                    added.append(meta[i].get("full_name"))
                db["數量"] = len(db["horses"])
                _save(DB, db)
            started = _start_build("horses") if (added and build) else False
            self._json(200, {"ok": True, "added": added, "count": len(added),
                             "rebuilding": started})
        except Exception as e:
            self._json(400, {"ok": False, "err": str(e)})

    def _add_cards(self, build=True):
        try:
            body = self._body()
            ids = set(int(x) for x in (body.get("ids") or []))
            if not ids:
                raise ValueError("ids empty")
            cx_map = body.get("cx") or {}       # {"<id>": 3} 加入時的凸數
            meta = {s.get("id"): s for s in _load(SUPPS)}
            out_cards = []
            with LOCK:
                db = _load(CARD_DB)
                added = []
                newrecs = []
                for i in sorted(ids):
                    s = meta.get(i)
                    if not s:
                        continue
                    grp = GROUP_OF.get(s.get("type") or "", s.get("type") or "速度")
                    if grp not in db or not isinstance(db[grp], list):
                        grp = "速度"
                    if _find_card(db, s.get("name"), s.get("title")):
                        continue
                    raw_cx = cx_map.get(str(i)) if str(i) in cx_map else cx_map.get(i)
                    try:
                        cx = int(raw_cx) if raw_cx not in (None, "") else 0
                    except (TypeError, ValueError):
                        cx = 0
                    if not 0 <= cx <= 4:
                        raise ValueError("凸數必須 0–4，收到 %r" % (raw_cx,))
                    rec = _card_record(s, cx)
                    db[grp].append(rec)
                    newrecs.append(rec)
                    out_cards.append({"id": i, "cx": rec.get("凸數"),
                                      "lv": rec.get("目前等級"),
                                      "grade": rec.get("評級") or ""})
                    added.append("%s %s" % (s.get("name"), s.get("title")))
                _save(CARD_DB, db)
            # 0 凸新卡（Lv30）只重出總覽；有凸數則走全鏈重建配卡百科
            fresh = any(int(r.get("凸數") or 0) > 0 for r in newrecs)
            started = False
            note = ""
            if added and build:
                if fresh:
                    started = _start_build("cards")
                else:
                    started = _start_build("overview")
                    note = "新卡為 Lv30・0凸：卡庫總覽約 2 秒後刷新可見，配卡百科暫不重建；改凸數後會自動重建"
            self._json(200, {"ok": True, "added": added, "count": len(added),
                             "cards": out_cards, "rebuilding": started, "note": note})
        except Exception as e:
            self._json(400, {"ok": False, "err": str(e)})

    def _ocr_match(self):
        try:
            _require_ocr()
            d = self._body()
            raw = d.get("img") or ""
            _k = d.get("kind") or "horse"
            kind = "all" if _k == "all" else ("card" if _k == "card" else "horse")
            m = re.match(r"^data:[^;]+;base64,(.+)$", raw, re.S)
            b64 = (m.group(1) if m else raw).strip()
            import base64
            pad = "=" * (-len(b64) % 4)
            blob = base64.b64decode(b64 + pad)
            if len(blob) > 12 * 1024 * 1024:
                raise ValueError("圖片過大（上限 12MB）")
            tmp = os.path.join(BASE, "_tmp_ocr_%d.png" % int(time.time() * 1000))
            with open(tmp, "wb") as f:
                f.write(blob)
            try:
                text = _ocr_text(_run_ocr(tmp))
            finally:
                try:
                    os.remove(tmp)
                except OSError:
                    pass
            if kind == "all":
                items = _ocr_candidates(text, "horse")[:5] + _ocr_candidates(text, "card")[:6]
                items.sort(key=lambda x: -x["score"])
                items = items[:10]
            else:
                items = _ocr_candidates(text, kind)
            self._json(200, {"ok": True, "text": text, "items": items,
                             "awaken": _ocr_awaken(text)})
        except Exception as e:
            self._json(400, {"ok": False, "err": str(e)})

    def _update_parent(self):
        """按 id 覆寫一筆培育紀錄（整條替換，保留原 id 與培育日）。

        用於「父母庫管理」裡改七匹因子後回寫，不會新增紀錄。
        """
        try:
            d = self._body()
            pid = (d.get("id") or "").strip()
            if not pid:
                raise ValueError("缺少 id")
            rec = {k: v for k, v in d.items() if k not in ("庫", "id", "_st")}
            fn = os.path.join(BASE, self.PARENT_DB["parents"])
            with LOCK:
                if not os.path.exists(fn):
                    raise ValueError("庫檔案不存在")
                db = json.load(open(fn, encoding="utf-8"))
                arr = db.get("parents") or []
                hit = [i for i, r in enumerate(arr) if str(r.get("id") or "") == pid]
                if not hit:
                    raise ValueError("找不到這筆紀錄：" + pid)
                old = arr[hit[0]]
                if _is_readonly_parent(old):
                    raise PermissionError("唯讀匯入資料，不可修改")
                self._backup_db("parents", fn)
                rec["id"] = old.get("id") or pid
                if not rec.get("培育日") and old.get("培育日"):
                    rec["培育日"] = old["培育日"]
                arr[hit[0]] = rec
                db["parents"] = arr
                db.setdefault("_meta", {})["筆數"] = len(arr)
                db["_meta"]["更新"] = time.strftime("%Y-%m-%d %H:%M")
                json.dump(db, open(fn, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            self._json(200, {"ok": True, "id": pid, "count": len(arr)})
        except PermissionError as e:
            self._json(403, {"ok": False, "err": str(e)})
        except Exception as e:
            self._json(500, {"ok": False, "err": str(e)})

    def _del_parent(self):
        """刪除父母庫中的一筆培育紀錄（依 id）。"""
        try:
            d = self._body()
            which = "parents"
            pid = (d.get("id") or "").strip()
            if not pid:
                raise ValueError("缺少 id")
            fn = os.path.join(BASE, self.PARENT_DB[which])
            with LOCK:
                if not os.path.exists(fn):
                    raise ValueError("庫檔案不存在")
                db = json.load(open(fn, encoding="utf-8"))
                arr = db.get("parents") or []
                n0 = len(arr)
                hit = [r for r in arr if (r.get("id") or "") == pid]
                if not hit:
                    raise ValueError("找不到這筆紀錄：" + pid)
                if _is_readonly_parent(hit[0]):
                    raise PermissionError("唯讀匯入資料，不可刪除")
                self._backup_db(which, fn)
                arr = [r for r in arr if (r.get("id") or "") != pid]
                db["parents"] = arr
                db.setdefault("_meta", {})["筆數"] = len(arr)
                db["_meta"]["更新"] = time.strftime("%Y-%m-%d %H:%M")
                json.dump(db, open(fn, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            self._json(200, {"ok": True, "count": len(arr), "id": pid})
        except PermissionError as e:
            self._json(403, {"ok": False, "err": str(e)})
        except Exception as e:
            self._json(400, {"ok": False, "err": str(e)})

    def _ocr_factors(self):
        """因子截圖識別：接受多張 base64，回傳因子清單（類別/星級/名稱）。"""
        try:
            _require_ocr()
            d = self._body()
            imgs = d.get("imgs")
            if not imgs:
                imgs = [d.get("img")] if d.get("img") else []
            if not imgs:
                raise ValueError("沒有圖片")
            if len(imgs) > 8:
                raise ValueError("一次最多 8 張")
            import base64
            from umalib import ocr_factors as OF
            all_items, meta = [], []
            for i, raw in enumerate(imgs):
                m = re.match(r"^data:[^;]+;base64,(.+)$", raw or "", re.S)
                b64 = (m.group(1) if m else (raw or "")).strip()
                if not b64:
                    meta.append({"i": i, "ok": False, "err": "空圖片", "n": 0})
                    continue
                pad = "=" * (-len(b64) % 4)
                blob = base64.b64decode(b64 + pad)
                if len(blob) > 12 * 1024 * 1024:
                    raise ValueError("圖片過大（上限 12MB）")
                tmp = os.path.join(BASE, "_tmp_of_%d_%d.png" % (int(time.time() * 1000), i))
                with open(tmp, "wb") as f:
                    f.write(blob)
                try:
                    r = OF.analyze_file(tmp)
                finally:
                    try:
                        os.remove(tmp)
                    except OSError:
                        pass
                items = r.get("items") or []
                meta.append({"i": i, "ok": bool(r.get("ok")), "err": r.get("err"),
                             "n": len(items), "head": bool(r.get("head")), "uma": r.get("uma"),
                             "factorLike": bool(r.get("factorLike"))})
                for it in items:
                    it["img"] = i
                    all_items.append(it)
            seen, out = {}, []
            for it in all_items:
                nm = it.get("name") or ""
                k = (it.get("img"), it.get("kind"), nm if nm else ("__unnamed_%s__" % (it.get("cell"),)))
                if k in seen:
                    if it.get("star", 0) > seen[k].get("star", 0):
                        seen[k]["star"] = it.get("star", 0)
                    seen[k]["dup"] = True
                    continue
                seen[k] = it
                out.append(it)
            self._json(200, {"ok": True, "items": out, "meta": meta, "total": len(all_items)})
        except Exception as e:
            self._json(400, {"ok": False, "err": str(e)})

    def _decks_save(self):
        """整隻馬娘的方案清單覆蓋寫回存檔檔（前端每次存/刪都整份推上來）"""
        try:
            d = self._body()
            uma = (d.get("uma") or "").strip()
            lst = d.get("decks")
            if not uma or not isinstance(lst, list):
                raise ValueError("缺少 uma 或 decks")
            with LOCK:
                db = _decks_load()
                if lst:
                    db[uma] = lst
                else:
                    db.pop(uma, None)
                _save(os.path.join(BASE, DECKS_FILE),
                      {"version": 1, "saved_at": time.strftime("%Y-%m-%d %H:%M"), "decks": db})
            self._json(200, {"ok": True, "n": len(lst), "umas": len(db)})
        except Exception as e:
            self._json(400, {"ok": False, "err": str(e)})

    def _json(self, code, obj):
        b = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        # 圖片／字型長快取（縮圖改版用檔名新檔即可），頁面與 API 一律不快取
        if not any(b"Cache-Control" in x for x in getattr(self, "_headers_buffer", [])):
            p = (self.path or "").split("?")[0].lower()
            if p.endswith((".png", ".webp", ".jpg", ".jpeg", ".gif", ".svg", ".ico", ".woff2")):
                self.send_header("Cache-Control", "public, max-age=604800")
            else:
                self.send_header("Cache-Control", "no-store")
        super().end_headers()


if __name__ == "__main__":
    _want_open = "open" in sys.argv[2:]

    def _browse():
        try:
            import urllib.parse
            url = "http://127.0.0.1:%d/%s" % (PORT, urllib.parse.quote("index.html"))
        except Exception:
            return
        try:
            os.startfile(url)
            return
        except Exception:
            pass
        try:
            import webbrowser
            webbrowser.open(url)
        except Exception:
            pass

    try:
        srv = http.server.ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    except OSError:
        if _want_open:
            _browse()
        sys.exit(0)
    if _want_open:
        threading.Timer(0.6, _browse).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
