# -*- coding: utf-8 -*-
# [手機端共用] 手機端下一版直接 import／內聯，不另寫一份；改這裡要同步手機版。
"""資料層：讀庫、建索引、基礎評分。渲染與組裝一律不放這裡（改評分口徑只動本檔）。"""
import json, os, re, base64, itertools
import html as H
from collections import Counter
from functools import lru_cache
from . import skill_style as _skill_style
from .levels import cap_of as _cap_of

from .paths import BASE

hs = json.load(open(os.path.join(BASE, "馬娘庫.json"), encoding="utf-8"))["horses"]
# 全量馬娘，依覺醒等級由高到低（同級維持原順序）
ALL = sorted(hs, key=lambda h: -(h.get("awaken_lv") or 0))
sk = json.load(open(os.path.join(BASE, "支援卡庫.json"), encoding="utf-8"))
# Q128：台服週年後不再看實際等級，自有卡等級一律跟凸數走（0～4凸＝Lv30/35/40/45/50，
# 受稀有度上限限制：SSR 50／SR 45／R 40）。只在執行時正規化，不改寫原始 JSON。
for _arr in sk.values():
    if not isinstance(_arr, list):
        continue
    for _c in _arr:
        if not isinstance(_c, dict) or not _c.get("名稱"):
            continue
        try:
            _cx = int(_c.get("凸數") or 0)
        except Exception:
            _cx = 0
        _c["目前等級"] = "Lv%d" % _cap_of(_c.get("稀有"), _cx)
sup = json.load(open(os.path.join(BASE, "gametora_data", "supports.json"), encoding="utf-8"))

# 技能庫（顏色分類與描述）
SKILLS_RAW = json.load(open(os.path.join(BASE, "gametora_data", "skills.json"), encoding="utf-8"))
CHARS_RAW = json.load(open(os.path.join(BASE, "gametora_data", "characters.json"), encoding="utf-8"))
CHAR_BY_ID = {}
for _c in CHARS_RAW:
    if _c.get("card_id"):
        CHAR_BY_ID[_c["card_id"]] = _c
_DICT_PATH = os.path.join(BASE, "基礎字典.json")
DICT = json.load(open(_DICT_PATH, encoding="utf-8"))
_GUIDE_PATH = os.path.join(BASE, "副本指南.json")
GUIDE = json.load(open(_GUIDE_PATH, encoding="utf-8"))["scenarios"]
SCEN = GUIDE
GRADE = json.load(open(os.path.join(BASE, "評分標準.json"), encoding="utf-8"))
_TEND_PATH = os.path.join(BASE, "_tendency.json")
TEND = json.load(open(_TEND_PATH, encoding="utf-8")) if os.path.exists(_TEND_PATH) else {}
SKMAP = {}
for _s in SKILLS_RAW:
    _rec = {"desc": _s.get("desc") or "", "rarity": _s.get("rarity"), "cost": _s.get("cost"),
            "id": _s.get("id"), "name": _s.get("name"), "iconid": _s.get("iconid"),
            "condition_groups": _s.get("condition_groups") or []}
    SKMAP[_s["name"]] = _rec
    SKMAP.setdefault(_s["name"].rstrip("○◎×"), _rec)

CON_KEYS = ("場地", "賽場", "晴天", "陰天", "雨天", "下雪", "雪", "沙浴", "賽馬娘",
            "閘位", "內側", "外側", "彎道", "直線", "上坡", "下坡", "坡", "距離",
            "檔位", "腳質", "跑法", "季節", "天氣")
DEB_KEYS = ("焦躁", "遲疑", "奪取", "變得不擅長", "牽制", "干擾", "束縛", "使盡", "下降", "妨害")


def skill_cat(s, uni=False):
    """技能類型（顏色與評分共用同一把尺）：統一走 _skill_style，勿另建副本。"""
    return _skill_style.cat_of(s, uni=uni)


def skcolor(s):
    """保留給模擬器 payload 的入口；顏色與評分已同一把尺，直接轉呼叫 skill_cat。"""
    return skill_cat(s)


def awaken_map(h):
    """覺醒等級→技能映射；舊資料無此欄位時，按 Lv2 起每級一個回退。"""
    m = h.get("awaken_skills_lv")
    if isinstance(m, dict) and m:
        return {int(k): v for k, v in m.items() if str(v).strip()}
    return {i + 2: n for i, n in enumerate(h.get("skills_awaken") or [])}


def awaken_unlocked(h):
    """目前覺醒等級已解鎖的覺醒技能（依等級升冪）。"""
    lv = int(h.get("awaken_lv") or 0)
    return [n for l, n in sorted(awaken_map(h).items()) if l <= lv]


ICON_DIR = os.path.join(BASE, "icons")
POS_ICON = {p["key"]: p["icon"] for p in DICT["position"]}


def icon_uri(name):
    try:
        return "data:image/png;base64," + base64.b64encode(
            open(os.path.join(ICON_DIR, name + ".png"), "rb").read()).decode()
    except Exception:
        return ""

CARD_IDX = {}
for s in sup:
    CARD_IDX.setdefault((s.get("name"), s.get("title")), s)

GROUPS = [p["key"] for p in DICT["position"]]
pool = {g: [] for g in GROUPS}
for g in GROUPS:
    for c in sk[g]:
        s = CARD_IDX.get((c["名稱"], c["卡名"]))
        if not s:
            continue
        c2 = dict(c)
        c2["_pos"] = g
        c2["_id"] = s["id"]
        c2["_rel"] = s.get("release_zh_tw") or ""
        pool[g].append(c2)

DIST_ORDER = ["短距離", "一哩", "中距離", "長距離"]

def short_d(x):
    return (x.replace("短距離", "短距").replace("中距離", "中距")
             .replace("長距離", "長距"))

def parse_scene(scene):
    scene = scene or ""
    head, _, tail = scene.partition("・")
    ground = ""
    m = re.search(r"（(.+?)）", tail)
    if m:
        ground = m.group(1)
        tail = tail.replace(m.group(0), "")
    dl = [x for x in re.split(r"[／/]", head) if x]
    dist = dl[0] if dl else "中距離"
    sl = [x for x in re.split(r"[／/]", tail) if x]
    style = sl[0] if sl else "前列"
    return dist, style, ground

def parse_multi(scene):
    scene = scene or ""
    head, _, tail = scene.partition("・")
    m = re.search(r"（(.+?)）", tail)
    if m:
        tail = tail.replace(m.group(0), "")
    dl = [x.strip() for x in re.split(r"[／/]", head) if x.strip()]
    sl = [x.strip() for x in re.split(r"[／/]", tail) if x.strip()]
    return dl, sl

def num(v):
    if isinstance(v, (int, float)):
        return float(v)
    if not v:
        return 0.0
    m = re.search(r"(\d+(?:\.\d+)?)", str(v))
    return float(m.group(1)) if m else 0.0

def bonus(c, key):
    return num((c.get("加成") or {}).get(key))

STYLE_ID2 = {x["name"]: int(x["key"]) for x in DICT["style"]}
DIST_ID2 = {x["name"]: int(x["key"]) for x in DICT["distance"]}
GID = 1  # 生成方案一律草地；沙地走 OVERRIDE 特例
BAND_BY_STYLE = {"領頭": (0.0, 20.0), "前列": (15.0, 45.0),
                 "居中": (40.0, 80.0), "後追": (60.0, 100.0)}


@lru_cache(maxsize=None)
def sk_cond(name):
    """技能自身的硬條件：跑法集合、距離集合、場地集合、名次區間（百分比）。"""
    s = SKMAP.get(name) or {}
    sts, dts, gts = set(), set(), set()
    lo, hi = 0.0, 100.0
    for g in (s.get("condition_groups") or []):
        cc = str(g.get("condition") or "") + " " + str(g.get("precondition") or "")
        sts |= {int(x) for x in re.findall(r"running_style==(\d)", cc)}
        dts |= {int(x) for x in re.findall(r"distance_type==(\d)", cc)}
        gts |= {int(x) for x in re.findall(r"ground_type==(\d)", cc)}
        for m in re.finditer(r"order_rate>=(\d+)", cc):
            lo = max(lo, float(m.group(1)))
        for m in re.finditer(r"order_rate<=(\d+)", cc):
            hi = min(hi, float(m.group(1)))
        for m in re.finditer(r"order_rate_in(\d+)_cont", cc):
            hi = min(hi, float(m.group(1)))
        for m in re.finditer(r"order_rate_out(\d+)_cont", cc):
            lo = max(lo, float(m.group(1)))
    return sts, dts, gts, lo, hi


def horse_band(h, sty):
    """該馬在該跑法下的常態名次區間（%）：跑法預設，再用自帶技能的名次條件／位置傾向收窄。"""
    lo, hi = BAND_BY_STYLE.get(sty, (15.0, 60.0))
    pts = []
    for nm in list(h.get("unique") or []) + list(awaken_unlocked(h)) \
            + list(h.get("skills_innate") or []):
        _, _, _, l, u = sk_cond(nm)
        if (l, u) != (0.0, 100.0):
            pts.append((l, u))
    if pts:
        l2 = sum(p[0] for p in pts) / len(pts)
        h2 = sum(p[1] for p in pts) / len(pts)
        lo = max(lo, min(l2, hi))
        hi = min(hi, max(h2, lo))
    tag = ((TEND.get(str(h.get("card_id") or "")) or TEND.get(h.get("name")) or {})
           .get("tag"))
    shift = {"偏前": -8.0, "偏後": 8.0}.get(tag, 0.0)
    if shift:
        lo = max(0.0, min(100.0, lo + shift))
        hi = max(0.0, min(100.0, hi + shift))
        if hi - lo < 18:
            hi = min(100.0, lo + 18)
    return lo, hi


HINT_MAP = {}
for _s in sup:
    HINT_MAP.setdefault((_s.get("name"), _s.get("title")), _s.get("hint_skills") or [])
    HINT_MAP.setdefault((_s.get("name"), None), _s.get("hint_skills") or [])

# ── 距離／腳質標籤：一律由卡面靈感技能實際條件推導（自有卡與總庫卡同一套規則，不手改）──
_DIST_NM = {1: "短距", 2: "一哩", 3: "中距", 4: "長距"}
_STYLE_NM = {1: "領頭", 2: "前列", 3: "居中", 4: "後追"}


def _tag_from(cnt, min_n=2, min_share=0.75):
    tot = sum(cnt.values())
    if not tot:
        return "通用"
    top, n = cnt.most_common(1)[0]
    if n >= min_n and n / tot >= min_share:
        return top
    return "通用"


def derive_tags(key):
    dd, ss = Counter(), Counter()
    for h in (HINT_MAP.get(key) or []):
        cc = " ".join(str(x.get("condition", "")) + " " + str(x.get("precondition", ""))
                      for x in (h.get("conditions") or []))
        for d in re.findall(r"distance_type==(\d)", cc):
            dd[_DIST_NM.get(int(d), "")] += 1
        for s in re.findall(r"running_style==(\d)", cc):
            ss[_STYLE_NM.get(int(s), "")] += 1
    return _tag_from(dd), _tag_from(ss)


CARD_TAGS = {}
for _k in list(HINT_MAP.keys()):
    CARD_TAGS[_k] = derive_tags(_k)

# 自有卡庫已標的 61 張優先（人工核過），其餘總庫卡一律用靈感技能推導
_OWN_TAGS = {}
for _pos, _cs in sk.items():
    if not isinstance(_cs, list):
        continue
    for _c in _cs:
        if isinstance(_c, dict) and _c.get("名稱"):
            _dd = str(_c.get("距離") or "").strip()
            _ss = str(_c.get("腳質") or "").strip()
            if _dd or _ss:          # 留空的（新增卡）交給靈感技能推導，不覆蓋成「通用」
                _OWN_TAGS[(_c["名稱"], _c.get("卡名"))] = (_dd or "通用", _ss or "通用")
for _k, _v in _OWN_TAGS.items():
    if _k in CARD_TAGS:
        CARD_TAGS[_k] = _v


def card_tags(c):
    """卡片的（距離, 腳質）標籤，兩邊同源。"""
    return CARD_TAGS.get((c.get("名稱"), c.get("卡名")),
                         CARD_TAGS.get((c.get("名稱"), None), ("通用", "通用")))

# ── 卡面效果還原：以 GameTora 等級曲線為準（卡庫『加成』常缺項，會低估新卡）──
SUP_BY_KEY = {}
EFF_ID_NAME = {}
for _s0 in sup:
    SUP_BY_KEY[(_s0.get("name"), _s0.get("title"))] = _s0
    for _e0 in (_s0.get("effects") or []):
        EFF_ID_NAME.setdefault(_e0.get("id"), _e0.get("name"))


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
    if "支援" in nm:
        return "支援協力"
    return None


def _lv_val(e, lv):
    lvs = e.get("levels") or {}
    v = lvs.get(str(int(lv)))
    if v is None:
        ks = sorted(int(k) for k in lvs if str(k).isdigit() and int(k) <= int(lv))
        v = lvs.get(str(ks[-1])) if ks else 0
    return float(v or 0)


_BONUS_CACHE = {}

# ── 固有效果：完整類型名表（總庫 _data/support_effects.json，id→台服名）──
EFFECT_META = {}
try:
    for _e in json.load(open(os.path.join(BASE, "gametora_data", "_data", "support_effects.json"),
                             encoding="utf-8")):
        EFFECT_META[_e.get("id")] = _e.get("name_tw") or _e.get("name_en")
except Exception:
    pass


def _eff_field(eid):
    """固有效果裡的效果 id → 面板欄位（與卡面加成同一套 canon）。"""
    nm = EFFECT_META.get(eid) or EFF_ID_NAME.get(eid)
    return canon_eff(nm)


def _uq_add(out, uq, lv):
    """把已解鎖的固有加成按實際數值併入效果字典。
    101 型＝情誼量條達標時獲得 效果（數值），取 value_1/value_2 與 value_3/value_4；
    其餘類型若有明確數值，按該類型對應欄位計入。"""
    if not uq or lv < float(uq.get("level") or 0):
        return
    for r in (uq.get("raw") or []):
        if r.get("type") == 101:
            for tf, vf in ((r.get("value_1"), r.get("value_2")),
                           (r.get("value_3"), r.get("value_4"))):
                k = _eff_field(tf)
                if k and vf:
                    out[k] = out.get(k, 0.0) + float(vf)
            continue
        k = _eff_field(r.get("type"))
        if k and r.get("value"):
            out[k] = out.get(k, 0.0) + float(r.get("value") or 0)


def bonus_at(c):
    """該卡『目前等級』下的實際支援效果（GameTora 曲線＋固有）；查無此卡才回退卡庫加成。"""
    key = (c.get("名稱"), c.get("卡名"), str(c.get("目前等級")))
    if key in _BONUS_CACHE:
        return _BONUS_CACHE[key]
    out = {}
    s = SUP_BY_KEY.get((c.get("名稱"), c.get("卡名")))
    lv = int(num(c.get("目前等級")))
    if s and lv:
        for e in (s.get("effects") or []):
            k = canon_eff(e.get("name"))
            if k:
                out[k] = out.get(k, 0.0) + _lv_val(e, lv)
        _uq_add(out, s.get("unique") or {}, lv)
    if not out:
        for k, v in (c.get("加成") or {}).items():
            ck = canon_eff(k)
            if ck:
                out[ck] = out.get(ck, 0.0) + num(v)
    _BONUS_CACHE[key] = out
    return out


_BKEY_CACHE = {}


def bkey(c, key):
    k = (c.get("名稱"), c.get("卡名"), str(c.get("目前等級")), key)
    v = _BKEY_CACHE.get(k)
    if v is None:
        v = bonus_at(c).get(canon_eff(key), 0.0)
        _BKEY_CACHE[k] = v
    return v


# ── 左側列表（導覽列）資料 ────────────────────────────────────────────
# 頁面左列不再寫死：生成器與 _serve.py 的 /api/horse-list 都走這裡，
# 確保靜態 HTML 與執行時讀庫的結果完全一致。

GR = {"S": 5, "A": 4, "B": 3, "C": 2, "D": 1, "E": 0, "F": -1, "G": -1}
DKEYS = ("短距離", "一哩", "中距離", "長距離")
SKEYS = ("領頭", "前列", "居中", "後追")
GKEYS = ("草地", "沙地")


def gr(v):
    return GR.get(v, -9)


def nav_row(h):
    """一匹馬娘在左列的完整描述（純資料，不含 HTML）。"""
    a = h.get("aptitude") or {}
    dist, style, ground = parse_scene(h.get("scene"))
    d_show = [d for d in DKEYS if gr(a.get(d)) >= 3]
    s_show = [s for s in SKEYS if gr(a.get(s)) >= 3]
    g_show = [x for x in GKEYS if gr(a.get(x)) >= 3]
    d_list = d_show or [dist]
    s_list = s_show or [style]
    g_list = g_show or [ground or "草地"]
    try:
        aw = int(h.get("awaken_lv") or 0)
    except Exception:
        aw = 0
    return {
        "sid": "uma_%s" % h.get("card_id", ""),
        "name": h.get("name") or "",
        "full": h.get("full_name") or "",
        "card_id": h.get("card_id") or "",
        "aw": aw,
        "dist": d_show, "style": s_show, "grd": g_show,
        "pd": [(short_d(d), a.get(d) or "-") for d in d_list],
        "ps": [(s, a.get(s) or "-") for s in s_list],
        "pg": [(x, a.get(x) or "-") for x in g_list],
    }


def nav_rows():
    """每次重新讀庫，保證覺醒／新增改完立刻反映（排序：覺醒高到低）。"""
    data = json.load(open(os.path.join(BASE, "馬娘庫.json"), encoding="utf-8"))["horses"]
    data = sorted(data, key=lambda h: -(h.get("awaken_lv") or 0))
    return [nav_row(h) for h in data]


def stat_at(base, s5, sb, star):
    """才能開花後的當前面板（舊法：只用初始星與★5 兩點等比插值）。
    保留給沒有 ★4 錨點的場合；有 characters_stats.json 時請改用 stat_at_id。"""
    try:
        base, s5, sb, star = float(base or 0), float(s5 or 0), int(sb or 1), int(star or 0)
    except Exception:
        return int(base or 0)
    if base <= 0:
        return int(round(s5))
    if star <= sb:
        return int(round(base))
    if star >= 5:
        return int(round(s5))
    return int(round(base * ((s5 / base) ** ((star - sb) / (5.0 - sb)))))


def horse_base_stats(h):
    """角色的初始星級面板（characters.json 的 base_stats），缺失時退回 ★5 面板。"""
    c = CHAR_BY_ID.get(h.get("card_id")) or {}
    b = c.get("base_stats") or {}
    s5 = h.get("stats_5star") or {}
    return {k: (b.get(k) or s5.get(k) or 0) for k in ("速度", "持久力", "力量", "意志力", "智力")}


# ── 綻放（才能開花）分段面板：初始星 / ★4 / ★5 三個真錨點 ──────────────
# 資料來源 gametora_data/characters_stats.json（GameTora itemData 的
# base_stats / four_star_stats / five_star_stats）。★4 是實測值，不是插值。
_CHAR_STAT = {}
try:
    for _r in json.load(open(os.path.join(BASE, "gametora_data", "characters_stats.json"),
                             encoding="utf-8")).get("items", []):
        if _r.get("base") and _r.get("five"):
            _CHAR_STAT[_r.get("card_id")] = _r
except Exception:
    _CHAR_STAT = {}

_DIMS5 = ("速度", "持久力", "力量", "意志力", "智力")


def stat_at_id(card_id, star=None, h=None):
    """回傳該馬在指定綻放等級（1–5）的五維；缺 ★4 錨點時退回舊的兩點等比插值。
    分段：初始星→★4 一段、★4→★5 一段，各自線性。"""
    r = _CHAR_STAT.get(card_id) or {}
    b, f, v = r.get("base"), r.get("four"), r.get("five")
    if not (b and v):
        h = h or {}
        bb = horse_base_stats(h)
        s5 = h.get("stats_5star") or {}
        st = int(star if star is not None else (h.get("star_now") or 3))
        return {k: stat_at(bb.get(k), s5.get(k), h.get("star_base"), st) for k in _DIMS5}
    sb = int(r.get("rarity") or 3)
    st = int(star if star is not None else (h.get("star_now") if h else 0) or sb)
    st = max(1, min(5, st))
    out = {}
    for i, k in enumerate(_DIMS5):
        if st <= sb:
            val = b[i]
        elif st <= 4:
            val = b[i] + (f[i] - b[i]) * (st - sb) / float(max(1, 4 - sb))
        else:
            val = f[i] + (v[i] - f[i]) * (st - 4)
        out[k] = int(round(val))
    return out


def horse_stats(h, star=None):
    """便捷入口：直接用馬娘庫的一筆記錄取當前（或指定）綻放等級面板。"""
    return stat_at_id(h.get("card_id"), star if star is not None else h.get("star_now"), h)


def bloom_anchors(card_id):
    """回傳 (初始面板, ★4 面板, ★5 面板, 初始綻放等級) 的五維列表；缺資料時 None。"""
    r = _CHAR_STAT.get(card_id) or {}
    return r.get("base"), r.get("four"), r.get("five"), int(r.get("rarity") or 3)
