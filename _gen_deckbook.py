# -*- coding: utf-8 -*-
# 配卡百科生成器：支援卡庫.json / 馬娘庫.json 更新後重跑本檔
# 用法：python _gen_deckbook.py
import json, re, os, html as H, base64, itertools, time
T0 = time.time()
def _T(label):
    if os.environ.get("TIMING"):
        print("[T] %-16s %.1f" % (label, time.time() - T0))
from umalib import skill_style as _skill_style
from collections import Counter
from datetime import date, timedelta

BASE = os.path.dirname(os.path.abspath(__file__))
_VCNT = [0]
from umalib.deck_io import *
from umalib.deck_io import (_lv_val, _uq_add, _eff_field, _tag_from, _DIST_NM, _STYLE_NM,
                      _BONUS_CACHE, _BKEY_CACHE, _OWN_TAGS)
_T("data-ready")


from umalib.deck_view import *
from umalib import search as _search
from umalib import glossary as glide
from umalib.adapters import gametora

# ── 配卡搜尋結果快取 ───────────────────────────────────────────────
# 只快取「馬娘×距離×腳質」的最終選卡，不快取算分。
# 指紋＝下列輸入庫的 size+mtime；任一庫更新自動失效。改算分/搜尋邏輯時把版本號 +1。
_DECK_CACHE_VER = "2026-12-24a"
_DECK_SIGFILES = [
    "支援卡庫.json", "馬娘庫.json", "評分標準.json", "副本指南.json", "基礎字典.json",
    os.path.join("gametora_data", "supports.json"),
    os.path.join("gametora_data", "skills.json"),
    os.path.join("gametora_data", "characters.json"),
    os.path.join("gametora_data", "_data", "support_effects.json"),
    "馬娘傾向.json",
]


def _deck_sig():
    import hashlib
    hh = hashlib.md5()
    for f in _DECK_SIGFILES:
        p = os.path.join(BASE, f)
        try:
            st = os.stat(p)
            hh.update(("%s|%d|%d;" % (f, st.st_size, int(st.st_mtime))).encode())
        except OSError:
            hh.update((f + "|missing;").encode())
    return _DECK_CACHE_VER + ":" + hh.hexdigest()


_DECK_SIG = _deck_sig()
_DECK_CACHE_PATH = os.path.join(BASE, "_deck_cache.json")
_DECK_CACHE = {}
try:
    _dcj = json.load(open(_DECK_CACHE_PATH, encoding="utf-8"))
    if _dcj.get("sig") == _DECK_SIG:
        _DECK_CACHE = _dcj.get("d") or {}
except Exception:
    _DECK_CACHE = {}

def skill_hits(c, dl, sl):
    hs = HINT_MAP.get((c.get("名稱"), c.get("卡名"))) or []
    sids = [STYLE_ID2.get(x, 0) for x in sl]
    dids = [DIST_ID2.get(x, 0) for x in dl]
    hit = gen = 0
    for h in hs:
        cc = " ".join(str(x.get("condition", "")) + " " + str(x.get("precondition", ""))
                      for x in (h.get("conditions") or []))
        rs = [int(x) for x in re.findall(r"running_style==(\d)", cc)]
        dt = [int(x) for x in re.findall(r"distance_type==(\d)", cc)]
        if rs and not any(x in sids for x in rs):
            continue
        if dt and not any(x in dids for x in dt):
            continue
        if rs or dt:
            hit += 1
        else:
            gen += 1
    return hit, gen

def score(c, dist, style):
    S = GRADE["card_score"]
    s = 0.0
    dl = dist if isinstance(dist, (list, tuple)) else [dist]
    sl = style if isinstance(style, (list, tuple)) else [style]
    d = short_d(card_tags(c)[0])
    if d == "通用":
        s += S["distance"]["general"]
    elif any(short_d(x) in d for x in dl):
        s += S["distance"]["match"]
    else:
        i1 = DIST_ORDER.index(dl[0]) if dl[0] in DIST_ORDER else 2
        adj = []
        if i1 > 0: adj.append(short_d(DIST_ORDER[i1 - 1]))
        if i1 < 3: adj.append(short_d(DIST_ORDER[i1 + 1]))
        if any(a in d for a in adj):
            s += S["distance"]["adjacent"]
        elif "短距" in d or "一哩" in d or "中距" in d or "長距" in d:
            s += S["distance"]["mismatch"]
    st = card_tags(c)[1]
    if st == "通用":
        s += S["style"]["general"]
    elif any(x in st for x in sl):
        s += S["style"]["match"]
    elif any(x in st for x in ["領頭", "前列", "居中", "後追"]):
        s += S["style"]["mismatch"]
    if d == "通用" or st == "通用":
        s += S["general_bonus"]
    s += S["grade"].get(c.get("評級", "C"), 0) * S["grade_factor"]
    _sup = CARD_IDX.get((c.get("名稱"), c.get("卡名")))
    tam = c.get("凸數")
    lv = num(c.get("目前等級"))
    # 等級上限受凸數限制：上限 = 滿級 - 20 + 5×凸（SSR 30/35/40/45/50、SR 45、R 40 封頂）。
    # 表導出時帶 _raw_lv，按原始等級取面板，不受此夾緊影響。
    if _sup and not c.get("_raw_lv"):
        _cap = int(_sup.get("max_level") or 50) - 20 + 5 * (int(tam) if str(tam or "").isdigit() else 0)
        if _cap > 0 and lv > _cap:
            lv = _cap
            c = dict(c)
            c["目前等級"] = "Lv%d" % lv   # bkey / bonus_at 也按夾緊後的等級取效果
    if _sup:
        # 面板一律按「這張卡目前的等級」取值；漏這一項會讓 Lv1 的卡吃滿 Lv50 面板
        s += panel_sup(_sup, lv or 50) * S["panel_shared"]
    else:
        _fb = S["panel_fallback"]
        s += bkey(c, "訓練效果") / _fb["訓練效果"] + bkey(c, "友情加成") / _fb["友情加成"]
    _hit, _gen = skill_hits(c, dl, sl)
    s += _hit * S["skill"]["hit"] + _gen * S["skill"]["general"]
    s += bkey(c, "靈感發生率") / S["inspiration_rate_div"]
    s += bkey(c, "靈感Lv") * S["inspiration_lv"]
    s += S["limit_break"].get(str(tam), 0)
    _hi, _hiv = S["level"]["high"]
    _mid, _midv = S["level"]["mid"]
    _lo, _lov = S["level"]["low"]
    if lv >= _hi:
        s += _hiv
    elif lv >= _mid:
        s += _midv
    elif lv >= _lo:
        s += _lov
    else:
        s += S["level"]["floor"]
    return s

def playable(c):
    """Q56：准入門檻已撤銷，任何自有卡都參與比較。
    決定一張卡價值的只有它「現在的數據」——面板、訓練效果、友情、幹勁、技能，
    全部按實際凸數與等級取值；等級低只是數據低，不是資格問題。
    保留函式與 `評分標準.json → eligibility.min_level`（現為 0）以便日後若要重新設限。"""
    if os.environ.get("PLAYALL"):
        return True
    return num(c.get("目前等級")) >= GRADE["eligibility"]["min_level"]

from umalib import deck_rule as _DR
# 副本必帶友人：唯一真源＝配卡結構規則.json（friend_lock），這裡只讀不另寫
_LOCK_LIST = _DR.friend_lock("無人島")
LOCK = {"友人團體": tuple(_LOCK_LIST[0])} if _LOCK_LIST else {}
# 無人島只鎖友人團體（塔可拜茵）；力量位不再硬鎖玉藻十字，交由 score 依距離/腳質/面板排序，
# 卡庫更新（出現更強的短距離・一哩力卡等）後重跑即可自動換人，無需改模板。

_TMPL = GUIDE["無人島"]["deck_rule"]["template"]
TEMPLATES = {d["name"]: list(_TMPL) for d in DICT["distance"]}

STAT = GUIDE["無人島"]["targets"]

def rank_cls(v):
    return {"S": "s", "A": "a", "B": "b", "C": "c", "D": "d", "E": "e", "F": "f", "G": "g"}.get(v, "x")

def card_html(pos, c, swap_note=None):
    img = "uma_assets/supports/%s.png" % c["_id"]
    rar = c.get("稀有") or (CARD_IDX.get((c.get("名稱"), c.get("卡名"))) or {}).get("rarity") or "SSR"
    cov_cls = "cov ssr" if str(rar).upper() == "SSR" else "cov sr"
    bd_txt = bonus_text(c)
    grade = c.get("評級", "C")
    tier = c.get("_tier")
    tier_html = ('<span class="grade g%s">%s</span>' % (tier, tier)) if tier else ""
    reason_html = ('<div class="creason">%s</div>' % H.escape(c.get("_reason", ""))) if c.get("_reason") else ""
    _bcls = ""
    if grade == "借":
        tg = c.get("_tag") or "借卡"
        cls = "borrow" if tg in ("首選", "借卡") else "alt"
        grade_html = '<span class="tag %s">%s</span>' % (cls, H.escape(tg))
    else:
        grade_html = '<span class="grade g%s">%s</span>' % (grade.replace("+", "p"), H.escape(grade))
    pico = pos
    tot_v = c.get("_total")
    tot_html = ""
    if tot_v is not None:
        _gn = float(c.get("_gain") or 0.0)
        _cls = "hi" if _gn >= 18 else ("mid" if _gn >= 6 else "low")
        tot_html = ('<div class="btot %s"><span>新六卡總評</span><b>%.1f</b><i>%+.1f</i></div>'
                    % (_cls, float(tot_v), _gn))
    swap_html = ('<div class="swapbadge">%s</div>' % H.escape(swap_note)) if swap_note else ""
    return """
      <div class="card%s">
        %s<div class="postop"><span class="pico p-%s"></span><span class="pname">%s</span>%s%s</div>
        <div class="cbody">
          <span class="%s"><img class="cover" src="%s" loading="lazy" alt="%s"></span>
          <div class="cinfo">
            <div class="cname">%s<span class="ctitle">%s</span></div>
            <div class="cmeta"><span class="tag %s">%s · %s</span></div>
            <div class="cbonus">%s</div>
            <div class="cskill">%s</div>%s
          </div>
        </div>%s
      </div>""" % (
        (" swp" if swap_note else "") + _bcls,
        swap_html,
        pico, H.escape(pos), grade_html, tier_html,
        cov_cls, img, H.escape(c["名稱"]),
        H.escape(c["名稱"]), H.escape(c["卡名"]),
        "full" if c.get("凸數") == 4 else "part",
        H.escape(c.get("凸數文字", "")), H.escape(c.get("目前等級", "Lv1")),
        H.escape(bd_txt), skill_chips(c.get("技能方向", "")), reason_html,
        tot_html,
    )

AG_LABEL = [("訓練效果", "訓練效果"), ("友情", "友情加成"), ("幹勁", "幹勁效果"),
            ("擅長率", "擅長率"), ("靈感", "靈感發生率"), ("靈感Lv", "靈感Lv"),
            ("初期情誼", "初期情誼"), ("競賽", "競賽加成"), ("粉絲", "粉絲加成"),
            ("技能Pt", "技能Pt"), ("初期技能Pt", "初期技能Pt"), ("初期屬性", "初期屬性"),
            ("支援協力", "支援協力"), ("屬性加成", "屬性加成")]
AG_PCT = ("訓練效果", "友情", "幹勁", "競賽", "粉絲", "靈感")


def bonus_text(c):
    b = bonus_at(c)
    out = []
    for k, lb in AG_LABEL:
        v = b.get(k) or 0
        if not v:
            continue
        if k in AG_PCT:
            out.append("%s %g%%" % (lb, v))
        elif k == "靈感Lv":
            out.append("%s Lv%g" % (lb, v))
        else:
            out.append("%s %+g" % (lb, v))
    return "　".join(out)


def card_html_kwargs_check():
    return None


# 無人島建設：兩套排法，每期格數 4/5/6/6/8（合計 29 格）
# 2200m 以下：速/力/智三線，持久只 Lv2、意志只 Lv1
BUILD_NEAR = GUIDE["無人島"]["build"]["near"]
# 2400m 以上：速度／持久力雙本能全開滿，力量與意志力各到本能全開 Lv3
BUILD_FAR = GUIDE["無人島"]["build"]["far"]


def _build_row(b):
    return "<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % tuple(b)


build_rows = (
    '<tr class="bgrp" style="background:#232d3c"><td colspan="4" '
    'style="font-weight:700;text-align:left;color:#ffd479">2200m 以下（短距離・一哩・中距離）</td></tr>'
    + "\n".join(_build_row(b) for b in BUILD_NEAR)
    + '<tr class="bgrp" style="background:#232d3c"><td colspan="4" '
    'style="font-weight:700;text-align:left;color:#ffd479">2400m 以上（長距離）</td></tr>'
    + "\n".join(_build_row(b) for b in BUILD_FAR)
)


def _pt_of(x):
    """屬性值 → 評價點折算。1200 以下用官方換算表線性插值，以上用二次外推。"""
    if not x:
        return 0
    _C = GRADE["points"]
    _T = _C["bands"]
    if x <= _C["cap"]:
        for i in range(1, len(_T)):
            if x <= _T[i][0]:
                x0, y0 = _T[i - 1]
                x1, y1 = _T[i]
                return int(round(y0 + (y1 - y0) * (x - x0) / (x1 - x0)))
        return _T[-1][1]
    _E = _C["extrapolate"]
    d = x - _E["pivot"]
    return int(round(_E["a"] * d ** 2 + _E["b"] * d + _E["c"]))

sections = []
nav = []
need_ids = set()
_T("pre-sections")

def sup_id(name, title):
    s = CARD_IDX.get((name, title))
    return s["id"] if s else None

def mk_override(name, title, pos, lv, grade, bonus, skills, borrowed=False):
    return {
        "名稱": name, "卡名": title, "凸數": 4 if lv >= 50 else 3,
        "凸數文字": "滿破" if lv >= 50 else "3凸", "目前等級": "Lv%d" % lv,
        "評級": grade, "加成": bonus, "技能方向": skills,
        "_id": sup_id(name, title), "_pos": pos,
    }

OVERRIDE = {}   # 已清空：黃金船改用與其他馬娘相同的自動配卡（六卡全自有，借卡另列）
_OLD_OVERRIDE = {
    "[La mode 564]黃金船": [
        ("友人團體", mk_override("塔可拜茵", "[本能有在咆哮嗎！？]", "友人團體", 50, "S+",
            {"幹勁效果": "30%", "持久力加成": 1, "意志力加成": 1}, "無支援靈感技能")),
        ("速度", mk_override("夢之旅", "[如夢似幻的誘惑]", "速度", 50, "借",
            {"友情加成": "35%", "幹勁效果": "30%", "訓練效果": "15%", "速度加成": 1},
            "進攻時機超群／後追彎道○／提前進攻／沸騰血潮／推力十足／毫無保留／踏影而行／捕捉")),
        ("持久力", mk_override("超級小溪", "[一顆的安適感]", "持久力", 50, "S",
            {"友情加成": "35%", "訓練效果": "15%", "擅長率": 55, "競賽加成": "10%"},
            "良好場地○／彎道回復○／加速步調／尾段加速／使前列遲疑")),
        ("力量", mk_override("玉藻十字", "[宛如白色閃電]", "力量", 50, "S+",
            {"友情加成": "40%", "持久力加成": 1, "力量加成": 1},
            "尾段加速／豎起尾巴／破格／快速／一步一步向前／無與倫比／強健腳力／避開力竭賽馬娘")),
        ("意志力", mk_override("採珠", "[世界的珍珠，其名為]", "意志力", 45, "S",
            {"友情加成": "30%", "幹勁效果": "40%", "擅長率": 50, "技能Pt加成": 1},
            "良好場地○／維持步調／觀察情勢／短距離直線○／不服輸／短途檔位")),
        ("智力", mk_override("美妙姿勢", "[滿溢的感謝之情]", "智力", 50, "S",
            {"友情加成": "21%", "智力加成": 1, "訓練效果": "11%"},
            "順時針○／秋賽馬娘○／擅長外側閘位○／直線加速／避開力竭賽馬娘")),
    ],
}

TODAY = date.today().isoformat()

# 特殊配卡：不參與自動版本生成，僅按人工確認的方案額外掛一組。
# 統一格式 —— 新增方案只要補齊下面欄位，其餘全自動生成：
#   dist / style / ground / tmpl：決定載入模擬器的距離、腳質、場地與六格排序
#   cards：六格自有卡（位置, 名稱, 卡名）；沙地／專項卡不放這裡，由借卡位讓出
# 自動生成：① 載入到模擬器 ② 六卡卡面（含借卡位）③ 借卡候選按新六卡總評排序
SPECIAL = {
    "[星光躍動]小栗帽": {
        "label": "沙地 · 一哩 · 前列",
        "dist": "一哩",
        "style": "前列",
        "ground": "沙地",
        "tmpl": ["速度", "持久力", "力量", "意志力", "智力", "友人團體"],
        "note": ("<div class=\"dnote\"><b>特殊方案，非默認版本</b>沙地適性 <i>B</i>、速度成長 "
                 "<i>+20%</i>，走六色單速。六格裡讓一格給沙地專卡（借滿破），其餘五格自有；"
                 "力量優先頂上限，沙地技能全部靠借卡位補。</div>"),
        "cards": [
            ("速度", "房一潘朵拉", "[絕對☆天才傳說]"),
            ("持久力", "琵琶晨光", "[烏托邦設計師]"),
            ("力量", "玉藻十字", "[宛如白色閃電]"),
            ("意志力", "萊茵實力", "[后冠所描繪出的能量線]"),
            ("智力", "美妙姿勢", "[滿溢的感謝之情]"),
            ("友人團體", "塔可拜茵", "[本能有在咆哮嗎！？]"),
        ],
        "stat": {
            "速度": "1800–1900（沙地取 1900）",
            "持久力": "1250–1350",
            "力量": "1600–1700（頂上限）",
            "意志力": "1150–1250",
            "智力": "1250–1300（頂格）",
        },
    },
}

def special_html(full, deck_attr="", cards_html="", borrow_html=""):
    sp = SPECIAL.get(full)
    if not sp:
        return ""
    st = "".join("<div class='st'><span>%s</span><b>%s</b></div>" % (H.escape(k), H.escape(v))
                 for k, v in sp["stat"].items())
    load = ('<span class="simload" data-deck="%s">載入到模擬器</span>'
            % deck_attr) if deck_attr else ""
    body = ('<div class="cards spcards">%s</div>' % cards_html) if cards_html else ""
    return ('<h3 class="sph3"><span class="spflag">★ 特殊配卡</span>'
            '<span class="sph3t">%s</span></h3><div class="dver special">'
            '<div class="dverhd"><b>特殊方案</b>%s</div>%s%s'
            '<div class="sttl">屬性目標</div><div class="stgrid">%s</div>%s</div>'
            % (H.escape(sp["label"]), load, sp["note"], body, st, borrow_html))

POS_TYPES = {"速度": ["速度"], "力量": ["力量"], "持久力": ["持久力"],
             "意志力": ["意志力"], "智力": ["智力"], "友人團體": ["友人", "團體"]}
BORROW = {p: [] for p in GROUPS}
for s in sup:
    rel = s.get("release_zh_tw") or ""
    if not rel or rel > TODAY:
        continue
    # 2026-12-15：借卡池改與總庫同口徑＝台服已實裝全稀有度（SSR／SR／R），
    # 不再只收 SSR；SR／R 按各自滿級取值，排序自然落後於強 SSR。
    for p, ts in POS_TYPES.items():
        if s.get("type") in ts:
            BORROW[p].append(s)

def eff(s, name):
    for e in s.get("effects", []):
        if name in (e.get("name") or ""):
            return float(e.get("max") or 0)
    return 0.0

STYLE_ID = STYLE_ID2
DIST_ID = DIST_ID2

def hint_hits(s, dist, style):
    dls = dist if isinstance(dist, (list, tuple)) else [dist]
    sls = style if isinstance(style, (list, tuple)) else [style]
    sids = [STYLE_ID.get(x, 0) for x in sls]
    dids = [DIST_ID.get(x, 0) for x in dls]
    hs = hd = 0
    for sk in s.get("hint_skills", []):
        cc = " ".join(str(c.get("condition") or "") + " " + str(c.get("precondition") or "")
                      for c in (sk.get("conditions") or []))
        rs = [int(x) for x in re.findall(r"running_style==(\d)", cc)]
        dt = [int(x) for x in re.findall(r"distance_type==(\d)", cc)]
        if rs and not any(x in sids for x in rs):
            continue
        if dt and not any(x in dids for x in dt):
            continue
        if rs:
            hs += 1
        if dt:
            hd += 1
    return hs, hd

def borrow_score(s, dist, style):
    hs, hd = hint_hits(s, dist, style)
    return (hs * 2.2 + hd * 1.7 + eff(s, "訓練效果") / 3.5 + eff(s, "友情加成") / 12
            + eff(s, "幹勁效果") / 25 + eff(s, "擅長率") / 25)

def hint_names(s, dist, style):
    dls = dist if isinstance(dist, (list, tuple)) else [dist]
    sls = style if isinstance(style, (list, tuple)) else [style]
    sids = [STYLE_ID.get(x, 0) for x in sls]
    dids = [DIST_ID.get(x, 0) for x in dls]
    out = []
    for sk in s.get("hint_skills", []):
        cc = " ".join(str(c.get("condition") or "") + " " + str(c.get("precondition") or "")
                      for c in (sk.get("conditions") or []))
        rs = [int(x) for x in re.findall(r"running_style==(\d)", cc)]
        dt = [int(x) for x in re.findall(r"distance_type==(\d)", cc)]
        if rs and not any(x in sids for x in rs):
            continue
        if dt and not any(x in dids for x in dt):
            continue
        nm = sk.get("name") or ""
        if nm and nm not in out:
            out.append(nm)
    return out

def sand_hits(s):
    """該卡提供的沙地／砂塵系提示技能數量。"""
    return sum(1 for h in (HINT_MAP.get((s.get("name"), s.get("title"))) or [])
               if h.get("name") and ("沙地" in h["name"] or "砂" in h["name"]))


def bonus_brief(s):
    parts = []
    for e in s.get("effects", []):
        nm = e.get("name") or ""
        mx = e.get("max")
        if mx is None:
            continue
        if "訓練效果" in nm:
            parts.append("訓練%s%%" % mx)
        elif "友情" in nm:
            parts.append("友情%s%%" % mx)
        elif "擅長率" in nm:
            parts.append("擅長%s" % mx)
        elif "幹勁" in nm and len(parts) < 3:
            parts.append("幹勁%s%%" % mx)
    return " ".join(parts[:4])

def to_bcard(s, pos, tag="借卡", tier=None, reason=None):
    b = {}
    for e in s.get("effects", []):
        nm = e.get("name") or ""
        mx = e.get("max")
        if not nm or mx is None:
            continue
        if "友情" in nm: b["友情加成"] = "%s%%" % mx
        elif "幹勁" in nm: b["幹勁效果"] = "%s%%" % mx
        elif "訓練效果" in nm: b["訓練效果"] = "%s%%" % mx
        elif "擅長率" in nm: b["擅長率"] = mx
        elif "競賽" in nm: b["競賽加成"] = "%s%%" % mx
        elif "初期情誼" in nm or "初期羈絆" in nm: b["初期情誼"] = mx
    skills = "／".join([h.get("name", "") for h in s.get("hint_skills", [])][:8])
    return {"名稱": s["name"], "卡名": s["title"], "凸數": 4, "凸數文字": "滿破",
            "目前等級": "Lv50", "評級": "借", "加成": b, "技能方向": skills,
            "_id": s["id"], "_pos": pos, "_tag": tag, "_tier": tier, "_reason": reason}

OWN_KEYS = {(c["名稱"], c["卡名"]) for g in GROUPS for c in sk[g]}
OWN_STATE = {}
for _g in GROUPS:
    for _c in sk[_g]:
        OWN_STATE[(_c["名稱"], _c["卡名"])] = _c


def borrowed_worth(k):
    """自有但沒滿破的卡，仍值得借朋友的滿破版；滿破自有卡不必借。"""
    c = OWN_STATE.get(k)
    if not c:
        return None
    if num(c.get("凸數")) >= 4:
        return False
    return c

def panel_of_bonus(b):
    p = 0.0
    for k, v in (b or {}).items():
        if "訓練效果" in k:
            p += num(v) * (0.7 if ("羈絆" in k or "羁绊" in k or "Hint" in k) else 1.0)
        elif "友情" in k:
            p += num(v) * 0.3
        elif "幹勁" in k:
            p += num(v) * 0.12
        elif "擅長率" in k:
            p += num(v) * 0.1
        elif "得意率" in k:
            p += num(v) * 0.06
    return p

GRADE_W = {"S+": 3.5, "S": 3.0, "A": 2.2, "B+": 1.6, "B": 1.2, "C": 0.4}

def weakness_of(c):
    w = panel_own(c)
    w += GRADE_W.get(c.get("評級", "C"), 0.0) * 0.45
    w += {4: 1.2, 3: 0.4, 2: -0.2, 1: -0.8, 0: -1.3}.get(c.get("凸數"), 0)
    lv = num(c.get("目前等級"))
    w += 0.8 if lv >= 50 else (0.3 if lv >= 45 else (-1.2 if lv >= 30 else -3.5))
    return w

def _tier(v, tiers):
    """分檔計分：每段不同單價，越往後越便宜（邊際遞減）。"""
    out = 0.0
    prev = 0.0
    for cap, w in tiers:
        if v <= prev:
            break
        out += (min(v, cap) - prev) * w
        prev = cap
    if v > prev:
        out += (v - prev) * tiers[-1][1]
    return out


def _score_bonus(b):
    """支援效果字典 → 面板分（自有卡與借卡共用同一套欄位與單價）。"""
    P = GRADE["effect_price"]
    p = 0.0
    for k, x in (b or {}).items():
        if not x:
            continue
        r = P.get(k)
        if not r:
            continue
        if r["type"] == "linear":
            p += x * r["rate"]
        else:
            p += _tier(x, r["bands"])
    return p


def panel_own(c):
    """自有卡按『目前等級』的實際支援效果分檔計分，不看等級本身。"""
    return _score_bonus(bonus_at(c))


def _bonus_at_lv(s, lv=50):
    """總庫卡在指定等級（預設滿破 Lv50）的支援效果字典，含滿級解鎖的固有加成。"""
    out = {}
    for e in (s.get("effects") or []):
        k = canon_eff(e.get("name"))
        if k:
            out[k] = out.get(k, 0.0) + _lv_val(e, lv)
    _uq_add(out, s.get("unique") or {}, lv)
    return out


def panel_sup(s, lv=50):
    """借卡面板：與自有卡同一套欄位與單價，差別只在等級固定為滿破。"""
    return _score_bonus(_bonus_at_lv(s, lv))


def panel_sup_old(s):
    p = 0.0
    for e in s.get("effects", []):
        nm = e.get("name") or ""
        mx = float(e.get("max") or 0)
        if "訓練效果" in nm:
            p += _tier(mx, [(10, 1.4), (15, 1.2), (999, 1.0)])
        elif "友情" in nm:
            p += _tier(mx, [(25, 0.35), (35, 0.22), (999, 0.15)])
        elif "幹勁" in nm:
            p += _tier(mx, [(20, 0.22), (30, 0.14), (999, 0.08)])
        elif "擅長" in nm or "得意" in nm:
            p += _tier(mx, [(40, 0.08), (60, 0.05), (999, 0.03)])
        elif "靈感" in nm or "Hint" in nm:
            p += _tier(mx, [(30, 0.10), (45, 0.06), (999, 0.04)])
        elif "初期情誼" in nm:
            p += _tier(mx, [(20, 0.10), (30, 0.06), (999, 0.04)])
        elif "競賽" in nm:
            p += mx * 0.06
        elif "粉絲" in nm:
            p += _tier(mx, [(10, 0.05), (20, 0.03), (999, 0.015)])
    return p


# === 評分導出（EXPORT_SCORES=1 時只算分、不生成頁面） ===
if os.environ.get("EXPORT_SCORES"):
    import json as _j
    _out = []
    _db = _j.load(open(os.path.join(BASE, "支援卡庫.json"), encoding="utf-8"))
    for _grp, _lst in _db.items():
        if not isinstance(_lst, list):
            continue
        for _c in _lst:
            _d, _s = card_tags(_c)
            _act = score(_c, _d, _s)
            _c2 = dict(_c); _c2["凸數"] = 4; _c2["目前等級"] = 50
            _max = score(_c2, _d, _s)
            _out.append({"屬性": _grp, "名稱": _c.get("名稱"), "卡名": _c.get("卡名"),
                         "評級": _c.get("評級"), "凸數": _c.get("凸數"), "等級": num(_c.get("目前等級")),
                         "實際分": round(_act, 2), "滿破滿級分": round(_max, 2)})
    _j.dump(_out, open(os.path.join(BASE, "_card_scores.json"), "w", encoding="utf-8"),
            ensure_ascii=False, indent=1)
    print("EXPORT", len(_out))
    raise SystemExit(0)


# === 分值總表（EXPORT_TABLE=1 時只出表、不生成頁面） ===
if os.environ.get("EXPORT_TABLE"):
    import json as _tj
    _S = GRADE["card_score"]
    _LB = _S["limit_break"]
    _LVL = [0, 1, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50]
    _db = _tj.load(open(os.path.join(BASE, "支援卡庫.json"), encoding="utf-8"))
    _dists = ["短距離", "一哩", "中距離", "長距離"]
    _styles = ["領頭", "前列", "居中", "後追"]
    _tg = [(d, s) for d in _dists for s in _styles]

    def _dlb(tam):
        return float(_LB.get(str(tam), 0)) - float(_LB.get("0", 0))

    _cards = {}
    _rows = 0
    for _grp, _lst in _db.items():
        if not isinstance(_lst, list):
            continue
        for _c in _lst:
            _k = "%s|%s" % (_c.get("名稱"), _c.get("卡名"))
            if _k in _cards:
                continue
            _c0 = dict(_c)
            _c0["凸數"] = 0
            _c0["_raw_lv"] = True          # 表按宣稱等級取面板，不受凸數上限夾緊
            _lvrows = []
            for _lv in _LVL:
                _c0["目前等級"] = "Lv%d" % _lv
                _lvrows.append([round(score(_c0, d, s), 4) for d, s in _tg])
            _cards[_k] = {"n": _c.get("名稱"), "t": _c.get("卡名"),
                          "r": _c.get("評級"), "v": _grp, "s": _lvrows}
            _rows += 1

    # 自檢 1：錨點等級 × 全部凸 必須與 score() 實算完全一致
    # 等級超過「滿級-20+5×凸」時 score() 會夾緊，故預測值取夾緊後的錨點列
    _mx = 0.0
    _bad = []
    _MAXL = {}
    for _grp, _lst in _db.items():
        if not isinstance(_lst, list):
            continue
        for _c in _lst:
            _k = "%s|%s" % (_c.get("名稱"), _c.get("卡名"))
            if _k not in _cards:
                continue
            _ml = int((CARD_IDX.get((_c.get("名稱"), _c.get("卡名"))) or {}).get("max_level") or 50)
            for _li, _lv in enumerate(_LVL):
                for _tam in range(5):
                    _cap = _ml - 20 + 5 * _tam
                    _li2 = _LVL.index(min(_lv, _cap)) if _cap in _LVL else _li
                    _cx = dict(_c)
                    _cx["凸數"] = _tam
                    _cx["目前等級"] = "Lv%d" % _lv
                    for _i, (_d, _s) in enumerate(_tg):
                        _real = score(_cx, _d, _s)
                        _pred = _cards[_k]["s"][_li2][_i] + _dlb(_tam)
                        _e = abs(_real - _pred)
                        if _e > _mx:
                            _mx = _e
                        if _e > 1e-6 and len(_bad) < 4:
                            _bad.append((_k, _d, _s, _tam, _lv, round(_real, 4), round(_pred, 4)))

    # 自檢 2：等級效果本身是階梯函數（GameTora 只在 0/1/5/…/50 解鎖），
    # 查表一律取「不大於該等級的最大錨點」，不做插值；此處驗證落檔誤差為 0。
    _imax = 0.0
    _isum = 0.0
    _icnt = 0
    for _grp, _lst in _db.items():
        if not isinstance(_lst, list):
            continue
        for _c in _lst:
            _k = "%s|%s" % (_c.get("名稱"), _c.get("卡名"))
            if _k not in _cards:
                continue
            for _lv in (3, 7, 12, 18, 22, 28, 33, 37, 42, 47):
                _lo = max(x for x in _LVL if x <= _lv)
                _a = _LVL.index(_lo)
                _cx = dict(_c)
                _cx["凸數"] = 4
                _cx["目前等級"] = "Lv%d" % _lv
                for _i, (_d, _s) in enumerate(_tg):
                    _pred = _cards[_k]["s"][_a][_i] + _dlb(4)
                    _e = abs(score(_cx, _d, _s) - _pred)
                    _imax = max(_imax, _e)
                    _isum += _e
                    _icnt += 1

    # 借卡候選表：全庫 572 張，走同一個 score()（凸4、Lv50），與自有卡同一把尺子。
    # 外部卡沒有使用者評級（評級是自庫主觀欄位），故借卡分不含評級項；
    # 比較時自有卡也扣掉評級項（見 _nogr），兩邊才等價。
    _braw = _tj.load(open(os.path.join(BASE, "gametora_data", "supports.json"), encoding="utf-8"))
    _TODAY = date.today()

    def _tw_of(_s):
        """台服實裝日：有 release_zh_tw 用它，缺則按日服 +488 天推算並標 ~。"""
        _tw = _s.get("release_zh_tw")
        if _tw:
            try:
                return date.fromisoformat(_tw), False
            except Exception:
                pass
        _jp = _s.get("release_jp")
        if _jp:
            try:
                return date.fromisoformat(_jp) + timedelta(days=488), True
            except Exception:
                pass
        return None, False

    _borrow = {}
    for _s in _braw:
        _bk = "%s|%s" % (_s.get("name"), _s.get("title"))
        if _bk in _borrow:
            continue
        _bc = {"名稱": _s.get("name"), "卡名": _s.get("title"),
               "凸數": 4, "目前等級": "Lv50"}
        _twd, _est = _tw_of(_s)
        _borrow[_bk] = {"n": _s.get("name"), "t": _s.get("title"),
                        "r": _s.get("rarity"), "v": _s.get("type"), "id": _s.get("id"),
                        "tw": ("~" if _est else "") + _twd.isoformat() if _twd else None,
                        "ok": 1 if (_twd and _twd <= _TODAY) else 0,
                        "b": [round(score(_bc, d, st), 4) for d, st in _tg]}

    _tj.dump({"_meta": {"version": 6, "updated": "2026-12-11",
                        "note": "配卡分值總表：每卡 × 16 目標（4 距離×4 腳質）× 12 個等級錨點（0/1/5/…/50）的基礎分，"
                                "基準為凸0。實際分＝等級查表（取不大於該等級的最大錨點；等級效果是階梯函數，不插值）"
                                "的 s ＋ (limit_break[凸]-limit_break[0])。"
                                "凸數為加法項（已驗證）；面板按卡片自身等級取值（v5 修正：原本漏傳等級，Lv1 卡會吃滿 Lv50 面板）。"
                                "借卡段 v4 起改用同一個 score()（凸4／Lv50），不再走 borrow_score()，"
                                "故借卡分與自有卡分可直接加減；外部卡無評級資料，借卡分不含評級項。"
                                "唯一來源：評分標準.json 與 _gen_deckbook.score()，禁止手改。",
                        "targets": ["%s|%s" % (d, s) for d, s in _tg],
                        "levels": _LVL,
                        "rows": _rows, "borrow_rows": len(_borrow), "max_diff": round(_mx, 9),
                        "floor_max": round(_imax, 6), "floor_avg": round(_isum / max(1, _icnt), 6)},
               "lb": _LB, "cards": _cards, "borrow": _borrow},
              open(os.path.join(BASE, "_評分總表.json"), "w", encoding="utf-8"),
              ensure_ascii=False, separators=(",", ":"))
    print("TABLE cards", _rows, "borrow", len(_borrow), "targets", len(_tg), "levels", len(_LVL),
          "max_diff", round(_mx, 9), "floor_max", round(_imax, 6),
          "floor_avg", round(_isum / max(1, _icnt), 6), "bad", _bad[:2])
    raise SystemExit(0)

def deck_eval(dv, style_all, own_sk, sand=False, band=None, awn=0):
    """六卡總分評估（面板＋技能），借卡替換與特殊方案共用同一口徑。"""
    _bc_cache = {}
    _band = band or BAND_BY_STYLE.get((style_all or ["前列"])[0], (15.0, 60.0))

    def bcinfo(c, pos):
        key = (c["名稱"], c["卡名"], pos)
        if key in _bc_cache:
            return _bc_cache[key]
        if c.get("_borrow"):
            base = c.get("_panel") or 0.0
        else:
            base = panel_own(c)
        base += {"S+": 1.0, "S": 0.6, "A": 0.3, "B": 0.1}.get(c.get("評級", "C"), 0)
        # 面板（友情／訓練效果／擅長率／幹勁）與距離、跑法無關：卡面標籤只影響靈感技能，
        # 技能的適性已在 sk_cond 逐條篩過，這裡不再對整張面板乘 0.55／0.72／1.25。
        _gm = {"速度": "速度", "力量": "力量", "持久力": "持久力",
               "意志力": "意志力", "智力": "智力"}
        gv = float(g.get(_gm.get(pos, "")) or 0)
        base *= 1.0 + max(-0.25, min(0.25, (gv - 10) / 100.0 * 2.0))
        skv = []
        _hl = HINT_MAP.get((c["名稱"], c["卡名"])) or []
        if not c.get("_borrow"):
            # 靈感技能按凸數解放：0凸只給 1 條，每多一凸多 1 條（上限＝該卡 hint 總數）
            _hl = _hl[:1 + min(4, int(num(c.get("凸數")) or 0))]
        for hh in _hl:
            nm2 = hh.get("name")
            sts2, dts2, gts2, olo2, ohi2 = sk_cond(nm2)
            sids2 = [STYLE_ID2.get(y, 0) for y in style_all]
            if sts2 and not any(x in sids2 for x in sts2):
                continue
            if dts2 and DIST_ID2.get(dv, 0) not in dts2:
                continue
            if gts2 and (2 not in gts2 if sand else GID not in gts2):
                continue
            if olo2 > _band[1] or ohi2 < _band[0]:
                continue
            s2 = SKMAP.get(nm2) or {}
            cat2, gold2 = skill_cat(s2)
            v2 = 2.5 if gold2 else 0.9
            if cat2 == "rec":
                v2 += 2.5 if dv == "長距離" else 1.0
            elif cat2 in ("deb", "vw"):
                v2 *= 0.5
            elif cat2 == "con":
                v2 *= 0.75
            elif cat2 == "acc":
                v2 += 0.3
            if sand and ("沙地" in (nm2 or "") or "砂" in (nm2 or "")):
                v2 *= 1.25
            if nm2 in own_sk:
                v2 *= 0.25
            skv.append((nm2, v2))
        skv.sort(key=lambda t: -t[1])
        skv = [(nm2, v2 * (0.95 ** i)) for i, (nm2, v2) in enumerate(skv)]
        _bc_cache[key] = (base, skv)
        return _bc_cache[key]

    def btotal(combo):
        pnl2 = 0.0
        sk2 = 0.0
        tr2 = 0.0
        seen2 = {}
        for _p2, _c2 in combo:
            b2, skv2 = bcinfo(_c2, _p2)
            pnl2 += b2
            tr2 += (_c2.get("_tr") or 0.0) if _c2.get("_borrow") else bkey(_c2, "訓練效果")
            for nm3, v3 in skv2:
                if v3 > seen2.get(nm3, -1.0):
                    seen2[nm3] = v3
        sk2 = sum(seen2.values())
        need2 = {"短距離": 30, "一哩": 34, "中距離": 40, "長距離": 50}.get(dv, 40)
        k2 = min(1.0, tr2 / need2) if need2 else 1.0
        sk2 *= 0.5 + 0.5 * k2
        return pnl2 + sk2 + awn * 1.5

    return bcinfo, btotal

GR = {"S": 5, "A": 4, "B": 3, "C": 2, "D": 1, "E": 0, "F": -1, "G": -1}
RANK = {"S+": 5, "S": 4, "A": 3, "B+": 2, "B": 1, "C": 0}
DKEYS = ("短距離", "一哩", "中距離", "長距離")
SKEYS = ("領頭", "前列", "居中", "後追")
GKEYS = ("草地", "沙地")


def gr(v):
    return GR.get(v, -9)


def _best_apt(a, keys):
    """Q126：預設場景按馬娘適性取最高，同級按 keys 既定順序（與手機版 bestDist／bestStyle／bestGround 同口徑）。"""
    best, bv = keys[0], -99
    for k in keys:
        v = gr((a or {}).get(k))
        if v > bv:
            best, bv = k, v
    return best


STYLE_NAMES = {1: "領頭", 2: "前列", 3: "居中", 4: "後追"}


def _skill_style_ids(items):
    out = []
    for s in items or []:
        for cg in (s.get("conditions") or []):
            cc = (cg.get("precondition") or "") + "&" + (cg.get("condition") or "")
            for m in re.findall(r"running_style==(\d)", cc):
                if int(m) not in out:
                    out.append(int(m))
    return out


def style_decision(h, style_ap):
    """依固有＋覺醒＋初期技能的腳質條件決定配卡腳質；無條件時沿用 A 適性。"""
    c = CHAR_BY_ID.get(h.get("card_id")) or {}
    src = []
    for s in (c.get("skills_unique") or []):
        src.append(("固有", s))
    _aw_map = awaken_map(h)
    _aw_ok = {n for l, n in _aw_map.items() if l <= int(h.get("awaken_lv") or 0)}
    for s in (c.get("skills_awakening") or []):
        if not _aw_map or s.get("name") in _aw_ok:
            src.append(("覺醒", s))
    for s in (c.get("skills_innate") or []):
        src.append(("初期", s))
    hit, tags = [], []
    for tag, s in src:
        for i in _skill_style_ids([s]):
            nm = STYLE_NAMES.get(i)
            if nm in style_ap and nm not in hit:
                hit.append(nm)
                if tag not in tags:
                    tags.append(tag)
    if not hit:
        return list(style_ap), ""
    return [x for x in SKEYS if x in hit], "+".join(tags)


for i, h in enumerate(ALL):
    dist, style, ground = parse_scene(h.get("scene"))
    a = h["aptitude"]
    g = h.get("growth") or {}
    st5 = h.get("stats_5star") or {}
    dist_ap = [d for d in DKEYS if gr(a.get(d)) >= 4]
    dist_b = [d for d in DKEYS if gr(a.get(d)) >= 3]
    style_ap = [s for s in SKEYS if gr(a.get(s)) >= 4]
    style_b = [s for s in SKEYS if gr(a.get(s)) >= 3]
    grnd_b = [x for x in GKEYS if gr(a.get(x)) >= 3]
    dist_all = dist_ap or [dist]
    style_all = style_ap or [style]
    style_use, style_src = style_decision(h, style_all)
    # 全腳質 A 都出方案：自帶技能契合的排前面，其餘（技能吃不到）照 A 適性補齊並降評級
    style_use = [s for s in SKEYS if s in style_use] + [s for s in style_all if s not in style_use]
    if not style_use:
        style_use = list(style_all or [style])
    spd_g0 = int(float(g.get("速度") or 0))

    own_sk = set(h.get("unique") or []) | set(awaken_unlocked(h)) \
             | set(h.get("skills_innate") or [])

    _char = CHAR_BY_ID.get(h.get("card_id")) or {}
    _aw_names = set(awaken_unlocked(h))
    _src_sk = [("固有", s) for s in (_char.get("skills_unique") or [])] \
              + [("覺醒", s) for s in (_char.get("skills_awakening") or [])
                 if s.get("name") in _aw_names] \
              + [("初期", s) for s in (_char.get("skills_innate") or [])]
    # 技能排行要多吃一份馬娘劇情事件技能（培育中觸發、要花 SP，但不屬於覺醒／初期）
    _rank_sk = _src_sk + [("事件", s) for s in (_char.get("skills_event") or [])]

    def own_fit(sty, dv):
        """本馬自帶技能在該腳質×距離可觸發幾條（無條件的技能算可觸發）。"""
        sidn, didn = STYLE_ID2.get(sty, 0), DIST_ID2.get(dv, 0)
        hit, total, miss = 0, 0, []
        for tag, s in _src_sk:
            ids = _skill_style_ids([s])
            dts = []
            for cg in (s.get("conditions") or []):
                cc = (cg.get("precondition") or "") + "&" + (cg.get("condition") or "")
                dts += [int(x) for x in re.findall(r"distance_type==(\d)", cc)]
            total += 1
            ok = True
            if ids and sidn not in ids:
                ok = False
            if dts and didn not in dts:
                ok = False
            if ok:
                hit += 1
            else:
                miss.append(s.get("name") or s.get("title") or "")
        return hit, total, miss

    AG_KEYS = ("訓練效果", "友情", "幹勁", "擅長率", "靈感", "靈感Lv", "初期情誼",
               "競賽", "粉絲", "技能Pt", "初期屬性", "屬性加成")

    def agg_cards(picks):
        tot = dict((k, 0.0) for k in AG_KEYS)
        _alias = {"初期技能Pt": "技能Pt", "支援協力": "屬性加成"}
        for pos, c in picks:
            for k, x in bonus_at(c).items():
                if not x:
                    continue
                k = _alias.get(k, k)
                if k in tot:
                    tot[k] += x
        return tot

    AG_TH = {"訓練效果": (50, 58, 65), "友情": (160, 170, 180), "幹勁": (80, 95, 110),
             "擅長率": (270, 290, 305), "靈感": (90, 100, 110), "靈感Lv": (5, 6, 7),
             "初期情誼": (130, 150, 165), "競賽": (30, 35, 45), "粉絲": (60, 70, 80),
             "技能Pt": (25, 31, 33), "初期屬性": (150, 165, 180), "屬性加成": (6, 7, 8)}

    def ag_cls(k, v):
        ok, gold, hi = AG_TH.get(k, (0, 1e9, 1e9))
        if v >= hi:
            return "ag-hi"
        if v >= gold:
            return "ag-gold"
        if v >= ok:
            return "ag-ok"
        return "ag-lo"

    def agg_html(picks, panel, skill, tr):
        t = agg_cards(picks)
        items = [
            ("訓練效果", "訓練效果", "+%g%%" % t["訓練效果"], t["訓練效果"]),
            ("友情", "友情加成", "+%g%%" % t["友情"], t["友情"]),
            ("幹勁", "幹勁效果", "+%g%%" % t["幹勁"], t["幹勁"]),
            ("擅長率", "擅長率", "+%g" % t["擅長率"], t["擅長率"]),
            ("靈感", "靈感發生率", "+%g%%" % t["靈感"], t["靈感"]),
            ("靈感Lv", "靈感Lv", "%.1f" % t["靈感Lv"], t["靈感Lv"]),
            ("初期情誼", "初期情誼", "+%g" % t["初期情誼"], t["初期情誼"]),
            ("競賽", "競賽加成", "+%g%%" % t["競賽"], t["競賽"]),
            ("粉絲", "粉絲加成", "+%g%%" % t["粉絲"], t["粉絲"]),
            ("技能Pt", "技能Pt", "+%g" % t["技能Pt"], t["技能Pt"]),
            ("初期屬性", "初期屬性", "+%g" % t["初期屬性"], t["初期屬性"]),
            ("屬性加成", "屬性加成", "+%g" % t["屬性加成"], t["屬性加成"]),
        ]
        cells = "".join(
            '<div class="%s" data-nm="%s" data-desc="%s（本欄門檻：及格 %g｜強 %g｜破格 %g）">'
            '<span>%s</span><b>%s</b></div>'
            % (ag_cls(k, v), lb, glide.of(lb) or "六卡合計後的支援效果。",
               AG_TH[k][0], AG_TH[k][1], AG_TH[k][2], lb, tx)
            for k, lb, tx, v in items
            if tx not in ("+0%", "+0", "0.0"))
        return ('<div class="aggr">%s</div>'
                '<div class="agsum">六卡合計 <b>%.1f</b>（支援效果 %.1f ＋ 技能 %.1f）'
                '｜訓練效果合計 <b>%g%%</b>／本距離門檻 %d%%</div>'
                % (cells, panel + skill, panel, skill, tr,
                   {"短距離": 30, "一哩": 34, "中距離": 40, "長距離": 50}.get(dv, 40)))

    def build(dv, sty=None):
        _sa = [sty] if sty else style_all
        _band = horse_band(h, (_sa or ["前列"])[0])
        tmpl = TEMPLATES.get(dv, TEMPLATES["中距離"])
        if h.get("full_name") in OVERRIDE:
            _ov = OVERRIDE[h["full_name"]]
            _pn = sum(panel_own(c) for _, c in _ov)
            return tmpl, _ov, (_pn, 0.0, 0.0)
        _cache = {}

        GMAT = {"速度": "速度", "力量": "力量", "持久力": "持久力",
                "意志力": "意志力", "智力": "智力"}

        def cinfo(c, pos):
            key = (c["名稱"], c["卡名"])
            if key in _cache:
                return _cache[key]
            base = panel_own(c)
            base += {"S+": 1.0, "S": 0.6, "A": 0.3, "B": 0.1}.get(c.get("評級", "C"), 0)
            # 面板不乘距離／跑法倍率（理由同 bcinfo）：標籤只管靈感技能，技能已逐條按條件篩。
            gv = float(g.get(GMAT.get(pos, "")) or 0)
            base *= 1.0 + max(-0.25, min(0.25, (gv - 10) / 100.0 * 2.0))
            skv = []
            _hl = (HINT_MAP.get(key) or [])[:1 + min(4, int(num(c.get("凸數")) or 0))]
            for hh in _hl:
                nm = hh.get("name")
                sts, dts, gts, olo, ohi = sk_cond(nm)
                sids = [STYLE_ID2.get(y, 0) for y in _sa]
                if sts and not any(x in sids for x in sts):
                    continue
                if dts and DIST_ID2.get(dv, 0) not in dts:
                    continue
                if gts and GID not in gts:
                    continue
                if olo > _band[1] or ohi < _band[0]:
                    continue
                s = SKMAP.get(nm) or {}
                cat, gold = skill_cat(s)
                v = 2.5 if gold else 0.9
                if cat == "rec":
                    v += 2.5 if dv == "長距離" else 1.0
                elif cat in ("deb", "vw"):
                    v *= 0.5
                elif cat == "con":
                    v *= 0.75
                elif cat == "acc":
                    v += 0.3
                if nm in own_sk:
                    v *= 0.25
                skv.append((nm, v))
            skv.sort(key=lambda t: -t[1])
            skv = [(nm, v * (0.95 ** i)) for i, (nm, v) in enumerate(skv)]
            _cache[key] = (base, skv)
            return _cache[key]

        # 結果快取：輸入庫沒變就沿用上次搜尋結果（口徑見 _DECK_CACHE_VER）
        _ck = "%s|%s|%s" % (h.get("full_name") or h["name"], dv, sty or "")
        _cv = _DECK_CACHE.get(_ck)
        if _cv and _cv.get("p"):
            _pk = []
            for _pp, _nm, _tt in _cv["p"]:
                _cc = next((x for x in pool.get(_pp, [])
                            if x["名稱"] == _nm and x["卡名"] == _tt), None)
                if _cc is None:
                    _pk = None
                    break
                _pk.append((_pp, _cc))
            if _pk and len(_pk) == len(_cv["p"]):
                _pk.sort(key=lambda pc: ((0, 0) if pc[0] == "友人團體"
                                         else (1, -RANK.get(pc[1].get("評級", "C"), 0),
                                               -num(pc[1].get("目前等級")))))
                # 面板/技能/培訓效果照原公式重算（只 6 張卡），避免四捨五入走位
                _pnl = 0.0
                _tr = 0.0
                _seen = {}
                for _pp, _cc in _pk:
                    _b2, _skv2 = cinfo(_cc, _pp)
                    _pnl += _b2
                    _tr += bkey(_cc, "訓練效果")
                    for _nm2, _v2 in _skv2:
                        if _v2 > _seen.get(_nm2, -1.0):
                            _seen[_nm2] = _v2
                _need2 = {"短距離": 30, "一哩": 34, "中距離": 40, "長距離": 50}.get(dv, 40)
                _k2 = min(1.0, _tr / _need2) if _need2 else 1.0
                _sk2 = sum(_seen.values()) * (0.5 + 0.5 * _k2)
                return tmpl, _pk, (_pnl, _sk2, _tr)

        groups = []
        for pos in dict.fromkeys(tmpl):
            n = tmpl.count(pos)
            cands = [c for c in pool[pos] if c["名稱"] != h["name"] and playable(c)]
            if len(cands) < n:
                cands = [c for c in pool[pos] if c["名稱"] != h["name"]]
            if pos == "友人團體":
                _fl = [x[0] for x in _DR.friend_lock("無人島")]
                lk = [c for c in cands if c["名稱"] in _fl]
                if lk:
                    cands = lk
            # 每位候選先把「面板／訓練效果／技能」算好存成 tuple，
            # 讓後面的分支限界只做加減，不再重複呼叫 cinfo/bkey。
            arr = []
            for _c in cands:
                _b, _skv = cinfo(_c, pos)
                arr.append(((_c["名稱"], _c["卡名"]), _c["名稱"], _c, _b,
                            bkey(_c, "訓練效果"), _skv))
            groups.append((pos, n, arr))

        if os.environ.get("DBGPOS") and os.environ.get("DBG") == h["name"]:
            for _p, _n, _arr in groups:
                if _p not in os.environ["DBGPOS"].split(","):
                    continue
                _rows = []
                for _ck, _cn, _c, _b, _t, _sv in _arr:
                    _sk = sum(v for _, v in _sv)
                    _rows.append((_b + _sk, _b, _sk, _c))
                _rows.sort(key=lambda r: -r[0])
                print("POS %s %s %s" % (dv, _p, " | ".join(
                    "%s%s p=%.1f s=%.1f" % (r[3]["名稱"], r[3]["卡名"], r[1], r[2]) for r in _rows[:6])))

        NEED_TR = {"短距離": 30, "一哩": 34, "中距離": 40, "長距離": 50}
        need = NEED_TR.get(dv, 40)

        # 每格上限（用於分支限界，取「最寬鬆」估計，保證不會誤剪）
        # 搜尋順序改成「候選少的格先走」，同樣的組合只是剪枝更早；輸出仍按模板順序還原。
        _gorder = sorted(range(len(groups)), key=lambda _k: len(groups[_k][2]))
        _ubp, _ubs = [], []
        for _k in _gorder:
            _pos, _n, _arr = groups[_k]
            _ps = sorted((t[3] for t in _arr), reverse=True)[:max(1, _n)]
            _ubp.append(sum(_ps))
            _skmax = {}
            for _t in _arr:
                for _nm, _v in _t[5]:
                    if _v > _skmax.get(_nm, 0.0):
                        _skmax[_nm] = _v
            _ubs.append(sum(_skmax.values()))
        _sp = [0.0] * (len(groups) + 1)
        _ss = [0.0] * (len(groups) + 1)
        for _i in range(len(groups) - 1, -1, -1):
            _sp[_i] = _sp[_i + 1] + _ubp[_i]
            _ss[_i] = _ss[_i + 1] + _ubs[_i]
        _tmpn = list(tmpl)
        _pord = {_p: _tmpn.index(_p) for _p in dict.fromkeys(_tmpn)}

        def split_total(combo):
            pnl = 0.0
            sk = 0.0
            tr = 0.0
            seen = {}
            for pos, c in combo:
                b, skv = cinfo(c, pos)
                pnl += b
                tr += bkey(c, "訓練效果")
                for nm, v in skv:
                    if v > seen.get(nm, -1.0):
                        seen[nm] = v
            sk = sum(seen.values())
            k = min(1.0, tr / need) if need else 1.0
            sk *= 0.5 + 0.5 * k
            return pnl, sk, tr

        def total(combo):
            pnl, sk, tr = split_total(combo)
            return pnl + sk

        best = [None, -1e18]

        def dfs(i, chosen, used_cards, used_uma, pnl, tr, seen, sks):
            if i == len(groups):
                k = min(1.0, tr / need) if need else 1.0
                sc = pnl + sks * (0.5 + 0.5 * k)
                if best[0] is None or sc > best[1]:
                    best[0] = (sc, list(chosen))
                    best[1] = sc
                return
            # 上限：面板與技能都取樂觀值（k 取 1），不可能超過就剪
            if (pnl + _sp[i]) + (sks + _ss[i]) <= best[1] + 1e-9:
                return
            pos, n, arr = groups[_gorder[i]]
            avail = [t for t in arr if t[0] not in used_cards and t[1] not in used_uma]
            for pick in itertools.combinations(avail, n):
                undo = []
                _pnl, _tr, _sks = pnl, tr, sks
                for _ck, _cn, _c, _b, _t, _skv in pick:
                    used_cards.add(_ck)
                    used_uma.add(_cn)
                    _pnl += _b
                    _tr += _t
                    for _nm, _v in _skv:
                        _old = seen.get(_nm)
                        if _old is None or _v > _old:
                            seen[_nm] = _v
                            _sks += _v - (_old if _old is not None else 0.0)
                            undo.append((_nm, _old))
                chosen.extend((pos, t[2]) for t in pick)
                dfs(i + 1, chosen, used_cards, used_uma, _pnl, _tr, seen, _sks)
                del chosen[-n:]
                for _ck, _cn, _c, _b, _t, _skv in pick:
                    used_cards.discard(_ck)
                    used_uma.discard(_cn)
                for _nm, _old in reversed(undo):
                    if _old is None:
                        seen.pop(_nm, None)
                    else:
                        seen[_nm] = _old

        dfs(0, [], set(), set(), 0.0, 0.0, {}, 0.0)
        if best[0]:
            # 搜尋順序≠模板順序，這裡排回模板順序（同格內保持原相對次序）
            best[0] = (best[0][0], sorted(best[0][1], key=lambda _pc: _pord.get(_pc[0], 99)))

        if os.environ.get("SCOREDUMP"):
            print("[SCORE] %s|%s|%.4f" % (h.get("full_name") or h["name"], dv, best[1]))

        if os.environ.get("VERIFY"):
            _VCNT[0] += 1
            if _VCNT[0] <= int(os.environ["VERIFY"]):
                _bf = [None, -1e18]

                def _bfdfs(k, ch, uc, uu):
                    if k == len(groups):
                        sc = total(ch)
                        if _bf[0] is None or sc > _bf[1]:
                            _bf[0] = (sc, list(ch))
                            _bf[1] = sc
                        return
                    _pos, _n, _cd = groups[k]
                    _av = [t[2] for t in _cd
                           if t[0] not in uc and t[1] not in uu]
                    for _pk in itertools.combinations(_av, _n):
                        for c in _pk:
                            uc.add((c["名稱"], c["卡名"]))
                            uu.add(c["名稱"])
                        ch.extend((_pos, c) for c in _pk)
                        _bfdfs(k + 1, ch, uc, uu)
                        del ch[-_n:]
                        for c in _pk:
                            uc.discard((c["名稱"], c["卡名"]))
                            uu.discard(c["名稱"])

                _tv = time.time()
                _bfdfs(0, [], set(), set())
                print("[VERIFY] %s|%s brute=%.4f fast=%.4f %s (%.1fs)" % (
                    h["name"], dv, _bf[1], best[1],
                    "OK" if abs(_bf[1] - best[1]) < 1e-6 else "MISMATCH", time.time() - _tv))

        picks = best[0][1] if best[0] else []
        if os.environ.get("DBG") == h["name"]:
            _pp, _ss, _tt = split_total(picks)
            print("DBG %s %s panel=%.1f skill=%.1f tr=%.0f total=%.1f | %s" % (
                h["name"], dv, _pp, _ss, _tt, _pp + _ss,
                " ".join(c["名稱"] for _, c in picks)))
        picks.sort(key=lambda pc: ((0, 0) if pc[0] == "友人團體"
                                   else (1, -RANK.get(pc[1].get("評級", "C"), 0),
                                         -num(pc[1].get("目前等級")))))
        _pt = split_total(picks)
        _DECK_CACHE[_ck] = {"v": round(best[1], 4), "p": [[p, c["名稱"], c["卡名"]] for p, c in picks],
                            "pnl": round(_pt[0], 4), "sk": round(_pt[1], 4), "tr": round(_pt[2], 4)}
        return tmpl, picks, _pt

    _swap_cache = {}

    def swap_targets(picks_v, dv, style=None, sand=False, force_pos=None, only_sand=False,
                     min_gain=0.5):
        """六卡中每一格換成借卡後的最高增益；回傳 ([(gain, idx, pos, card, cands)], base_total)。"""
        _ckey = (tuple((p, c.get("名稱"), c.get("卡名")) for p, c in picks_v),
                 dv, style, sand, tuple(force_pos or ()), only_sand)
        if _ckey in _swap_cache:
            return _swap_cache[_ckey]
        dl_v = [dv]
        st_v = [style] if style else style_all
        _slots = []
        for _i, (_pos, _c) in enumerate(picks_v):
            if _pos == "友人團體" or _c.get("評級") == "借":
                continue
            if force_pos and _pos not in force_pos:
                continue
            _slots.append((_i, _pos, _c))
        _awn = len(awaken_unlocked(h))
        bcinfo, btotal = deck_eval(dv, st_v, own_sk, sand=sand,
                                   band=horse_band(h, (st_v or ["前列"])[0]),
                                   awn=_awn)
        _base_total = btotal(picks_v)
        out = []
        for _i, _pos, _c in _slots:
            cands = []
            for s in BORROW.get(_pos, []):
                if s["name"] == h["name"]:
                    continue
                if any(pc.get("名稱") == s["name"] for _, pc in picks_v):
                    continue        # 同一馬娘的支援卡不能再借一張（六卡已有一張）
                if only_sand and sand_hits(s) <= 0:
                    continue
                _ow = borrowed_worth((s["name"], s["title"]))
                if _ow is False:
                    continue
                pnl = panel_sup(s)
                _names = hint_names(s, dl_v, st_v)
                _sh = sand_hits(s) if sand else 0
                _trv = 0.0
                for _e in (s.get("effects") or []):
                    if "訓練效果" in (_e.get("name") or ""):
                        _trv = float(_e.get("max") or 0)
                _dts = card_tags({"名稱": s["name"], "卡名": s["title"]})
                _bc_card = {"名稱": s["name"], "卡名": s["title"],
                            "目前等級": "Lv50", "距離": _dts[0], "腳質": _dts[1],
                            "_panel": pnl, "_borrow": True, "_tr": _trv}
                _nt = btotal([(p2, _bc_card if j == _i else c2)
                              for j, (p2, c2) in enumerate(picks_v)])
                _gain = _nt - _base_total
                _tier = "S+" if _gain >= 50 else ("S" if _gain >= 28 else ("A" if _gain >= 18 else "B"))
                _bc_card["評級"] = _tier
                cands.append((0 if _sh else 1, -_nt, _tier, pnl, _nt, _gain,
                              s, _names, _sh, _ow))
            cands.sort(key=lambda x: (x[0], x[1]))
            cands = [x for x in cands if x[5] > min_gain]
            if cands:
                out.append((cands[0][5], _i, _pos, _c, cands))
        out.sort(key=lambda t: -t[0])
        _swap_cache[_ckey] = (out, _base_total)
        return out, _base_total

    _DIDX = {"短距離": 1, "一哩": 2, "中距離": 3, "長距離": 4}

    def _deck_json(picks_v, dv, sty, tmpl_v, sand=False, only_sand=False, force_b=None):
        rest = list(picks_v)
        own_k = []
        _skip = (force_b[2]["名稱"], force_b[2]["卡名"]) if force_b else None
        for _pos in tmpl_v:
            _hit = -1
            for _j, (_p, _c) in enumerate(rest):
                if _p == _pos:
                    _hit = _j
                    break
            if _hit < 0:
                own_k.append(None)
                continue
            _p, _c = rest.pop(_hit)
            if _skip and _c["名稱"] == _skip[0] and _c["卡名"] == _skip[1]:
                own_k.append(None)
            else:
                own_k.append([_c["名稱"], _c["卡名"]])
        while len(own_k) < len(tmpl_v):
            own_k.append(None)
        fb = None
        if force_b:
            _s, _p, _old = force_b
            fb = [_s["name"], _s["title"], _p, _old["名稱"], _old["卡名"]]
        elif h["full_name"] not in OVERRIDE:
            try:
                _sb, _ = swap_targets(picks_v, dv, sty, sand, None, only_sand)
                if _sb:
                    _g, _i, _p, _c, _cd = _sb[0]
                    _best = _cd[0][6]
                    fb = [_best["name"], _best["title"], _p,
                          _c["名稱"], _c["卡名"]]
            except Exception:
                fb = None
        return H.escape(json.dumps({"d": _DIDX.get(dv, 3), "s": sty, "t": list(tmpl_v),
                                    "own": own_k, "b": fb}, ensure_ascii=False), quote=True)

    vers = []
    for dv in dist_all:
      for sty in style_use:
        tmpl, picks, _pst = build(dv, sty)
        for _, c in picks:
            if c.get("_id"):
                need_ids.add(c["_id"])
        _swp, _ = swap_targets(picks, dv, sty)
        _swp_i = _swp[0][1] if _swp else -1
        _swp_name = _swp[0][4][0][6]["name"] if _swp else ""
        _swp_gain = _swp[0][0] if _swp else 0.0
        _swp_note = ("建議換借卡：%s（%+.1f）" % (_swp_name, _swp_gain)) if _swp else None
        _bshort = ""
        if _swp:
            _sg, _spos, _scard = _swp[0][0], _swp[0][2], _swp[0][3]
            _spnl = panel_own(_scard)
            _scx = int(num(_scard.get("凸數")) or 0)
            _slv = int(num(_scard.get("目前等級")) or 1)
            _sgr = _scard.get("評級") or "-"
            _bshort = ('<div class="bshort">短板卡 <b>%s</b>%s'
                       '<span>%s位 · 評級 %s · %d凸 Lv%d · 面板 %.1f → 換成下方借卡 %+.1f</span></div>'
                       % (H.escape(_scard["名稱"]), H.escape(_scard["卡名"]), H.escape(_spos),
                          H.escape(_sgr), _scx, _slv, _spnl, _sg))
        vcards = "\n".join(
            card_html(p, c, _swp_note if _idx == _swp_i else None)
            for _idx, (p, c) in enumerate(picks))
        vnote = ""
        if tmpl.count("速度") >= 2:
            vnote = ('<div class="dnote"><b>雙速，不是六色</b>本馬速度成長 <i>%d%%</i>、五★速度 '
                     '<i>%s</i>，速度基本靠支援卡撐 —— 兩張速度卡才推得上 1800+ 區間；'
                     '換成六色均衡會直接掉速度，其他屬性補不回來。</div>'
                     % (spd_g0, st5.get("速度", "-")))
        _p, _s, _t = _pst
        _awn = len(awaken_unlocked(h))
        _fn, _ft, _fmiss = own_fit(sty, dv)
        vers.append({"dist": dv, "style": sty,
                     "label": "%s・%s" % (dv, sty),
                     "tmpl": tmpl, "picks": picks,
                     "cards": vcards, "note": vnote, "short": _bshort,
                     "agg": agg_html(picks, _p, _s, _t),
                     "total": _p + _s + _awn * 1.5, "tr": _t,
                     "fit": (_fn, _ft), "miss": _fmiss,
                     "rate": "C", "cmt": "", "score": 0.0,
                     "stat": STAT.get(dv, STAT["中距離"])})
    # 綜合評分＝六卡總分 × 自帶技能契合度；依此排序並給評級／簡評
    for v in vers:
        _fn, _ft = v["fit"]
        _fr = (float(_fn) / _ft) if _ft else 1.0
        v["score"] = (v["total"] or 0) * (0.86 + 0.14 * _fr)
    vers.sort(key=lambda v: -(v.get("score") or 0))
    _best = (vers[0].get("score") or 0) or 1.0
    for _vi, v in enumerate(vers):
        _r = (v.get("score") or 0) / _best
        _fn, _ft = v["fit"]
        _rate = "S" if _vi == 0 else ("A" if _r >= 0.93 else ("B" if _r >= 0.89 else "C"))
        v["rate"] = _rate
        if _vi == 0:
            v["cmt"] = ("主推：綜合評分 %.1f（六卡 %.1f，自帶技能 %d/%d 可觸發）"
                        % (v["score"], v["total"], _fn, _ft))
        elif _fn == 0:
            v["cmt"] = ("自帶技能 0/%d 條吃不到（%s），技能分只能靠支援卡撐，優先度下移"
                        % (_ft, "、".join([x for x in v["miss"][:2] if x]) or "腳質／距離條件不符"))
        else:
            v["cmt"] = ("綜合評分比主推低 %.1f（六卡 %.1f）；自帶技能 %d/%d 可觸發，作備選"
                        % (_best - v["score"], v["total"], _fn, _ft))
    picks = vers[0]["picks"]

    borrow_html = ""
    def borrow_block(picks_v, dv, sand=False, force_pos=None, only_sand=False,
                     label=None, style=None):
        dl_v = [dv]
        st_v = [style] if style else style_all
        if h["full_name"] in OVERRIDE and not force_pos:
            return '<div class="btip">速度位已是借卡（夢之旅），本套不再重複佔借位。</div>'
        own_c = [(pos, c) for pos, c in picks_v if pos != "友人團體" and c.get("評級") != "借"]
        core = [pc for pc in own_c
                if not (str(pc[1].get("評級", "")).startswith("S+") and pc[1].get("凸數") == 4)]
        slot_best, _base_total = swap_targets(picks_v, dv, style, sand, force_pos, only_sand)
        if os.environ.get("DBGB") == h["name"]:
            print("DBGB %s %s base=%.1f" % (h["name"], dv, _base_total))
            _all = [(x[4], _po, _cc["名稱"], x[6]["name"]) for _g, _ii, _po, _cc, _cd in slot_best for x in _cd]
            _all.sort(key=lambda t: -t[0])
            for _t, _po, _ccn, _nm in _all[:12]:
                print("   RANK %-6s <- %-8s %-10s total %.1f (%+.1f)" % (_po, _ccn, _nm, _t, _t - _base_total))
            for _g, _ii, _po, _cc, _cd in slot_best:
                print("   %-6s <- %-8s  best %-10s %+.1f | top: %s" % (
                    _po, _cc["名稱"], _cd[0][6]["name"], _g,
                    ", ".join("%s%+.1f" % (x[6]["name"], x[5]) for x in _cd[:4])))
                if os.environ.get("DBGD"):
                    for x in _cd[:4]:
                        print("      %-10s pnl=%.1f total=%.1f gain=%+.1f hit=%s" % (
                            x[6]["name"], x[3], x[4], x[5], "、".join(x[7][:5])))
        slot_best.sort(key=lambda t: -t[0])
        def _mk_card(wpos, s, pnl, _nt, _gain, _names, _sh, _ow, tag, _tier):
            _reason = "面板 %.1f｜%s" % (pnl, bonus_brief(s))
            if _ow:
                _reason += "｜自有 %g凸 Lv%d，借滿破" % (
                    num(_ow.get("凸數")), int(num(_ow.get("目前等級"))))
            if _sh:
                _reason += "｜沙地技能 %d 條" % _sh
            if _names:
                _reason += "｜對口 %d 條：%s" % (len(_names), "、".join(_names[:4]))
            else:
                _reason += "｜無對口技能"
            b = to_bcard(s, wpos, tag, _tier, _reason)
            b["_total"] = _nt
            b["_gain"] = _gain
            if b["_id"]:
                need_ids.add(b["_id"])
            return card_html(wpos, b)

        blocks = []
        if force_pos:
            used_ids = set()
            for _bg, _bi, wpos, wcard, cands in slot_best[:2]:
                cards = []
                for _sr, _neg, _tier, pnl, _nt, _gain, s, _names, _sh, _ow in cands:
                    if len(cards) >= 2:
                        break
                    if s["id"] in used_ids:
                        continue
                    used_ids.add(s["id"])
                    cards.append(_mk_card(wpos, s, pnl, _nt, _gain, _names, _sh, _ow,
                                          "首選" if not cards else "備選%d" % len(cards), _tier))
                if not cards:
                    continue
                blocks.append('<div class="btip">%s：<b>%s</b>位的 <b>%s</b>（%s）→ 換一張同位置借卡；'
                              '首選借不到就往下用備選。</div><div class="cards">%s</div>'
                              % (label or "沙地取向", wpos, H.escape(wcard["名稱"]),
                                 H.escape(wcard.get("目前等級", "")), "".join(cards)))
        else:
            flat = []
            for _bg, _bi, wpos, wcard, cands in slot_best:
                for x in cands:
                    flat.append((x[4], x[5], wpos, wcard, x))
            flat.sort(key=lambda t: -t[0])
            used_ids, cards, rank = set(), [], 0
            for _tot, _gain, wpos, wcard, x in flat:
                if len(cards) >= 5:
                    break
                s = x[6]
                if s["id"] in used_ids:
                    continue
                used_ids.add(s["id"])
                rank += 1
                cards.append(_mk_card(wpos, s, x[3], _tot, _gain, x[7], x[8], x[9],
                                      "首選" if rank == 1 else "第%d名" % rank, x[2]))
            if cards:
                blocks.append('<div class="btip">五個位置全代入總庫、逐張重算後，按<b>新六卡總分</b>取前五'
                              '（塔可拜茵不動、排除同名卡）；每張借卡只頂替<b>同類型</b>那一格，'
                              '智力與劇本友人位不動；雙速僅短／一哩／中距且淨增益過門檻才開。</div>'
                              '<div class="cards">%s</div>' % "".join(cards))
        if blocks:
            return ('<div class="bwrap">%s</div>' % "".join(blocks))
        return ('<div class="bwrap"><div class="btip">'
                '本版六卡面板已足，找不到面板明顯更高、技能又對口的借卡，這一版可以不用借位。</div></div>')

    def sand_ref(picks_v, dv, style=None):
        """沙地適性 A 以上：額外給一組沙地卡借卡參考（沙地技能按對口計）。"""
        if gr(a.get("沙地")) < 4:
            return ""
        pos_ok = []
        for p, _c in picks_v:
            if p in ("力量", "智力", "意志力") and p not in pos_ok:
                pos_ok.append(p)
        if not pos_ok:
            return ""
        return ('<h4 class="subhd">沙地取向借卡（參考用・沙地技能按對口計）</h4>'
                '<div class="btip">沙地適性 <b>%s</b>：沙地卡只能從 %s 位換，面板會低於原卡；'
                '本區塊把沙地系技能按對口計（×1.25），其餘版本口徑不變，看的是總分變化。</div>'
                % (H.escape(str(a.get("沙地"))), "、".join(pos_ok))
                + borrow_block(picks_v, dv, sand=True, force_pos=pos_ok,
                               only_sand=True, label="沙地取向", style=style))

    def _stg(d):
        return "".join("<div class='st'><span>%s</span><b>%s</b></div>" % (k, x)
                       for k, x in d.items())

    # 配卡方案區已移除（Q34）：靜態 123 組方案過時且同塊兩套分數打架，
    # 改由模擬器進頁自動推薦六卡（推薦模式）作為基準；特殊配卡另存 sp_html。
    six_title = ""
    six_html = ""

    def _sp_block(sp):
        """特殊方案統一生成：六卡解析 → 讓一格給專卡 → (deck, 六卡HTML, 借卡對比HTML)。"""
        _picks = []
        for _pos, _nm, _ti in sp["cards"]:
            _c = next((x for x in pool.get(_pos, []) if x["名稱"] == _nm and x["卡名"] == _ti), None)
            if not _c:
                return "", "", ('<div class="btip">特殊方案缺卡：%s %s</div>'
                                % (H.escape(_nm), H.escape(_ti)))
            _picks.append((_pos, _c))
        _poss = [p for p, _ in _picks if p != "友人團體"]
        _is_sand = sp.get("ground") == "沙地"
        _slots, _base = swap_targets(_picks, sp["dist"], sp["style"], sand=_is_sand,
                                     force_pos=_poss, only_sand=True, min_gain=-999)
        _bst = _slots[0] if _slots else None
        _show = []
        for _p, _c in _picks:
            if _bst and _p == _bst[2]:
                _x = _bst[4][0]
                _bc = to_bcard(_x[6], _p, "借卡", _x[2],
                               "面板 %.1f｜%s｜沙地技能 %d 條"
                               % (_x[3], bonus_brief(_x[6]), _x[8]))
                _bc["_total"], _bc["_gain"] = _x[4], _x[5]
                if _bc["_id"]:
                    need_ids.add(_bc["_id"])
                _show.append((_p, _bc))
            else:
                _show.append((_p, _c))
        _cards = "".join(card_html(_p, _c) for _p, _c in _show)
        _flat = []
        for _g2, _i2, _p2, _w2, _cd2 in _slots:
            for _x in _cd2:
                _flat.append((_x[4], _x[5], _p2, _x))
        _flat.sort(key=lambda t: -t[0])
        _used, _bl, _rk = set(), [], 0
        for _tot, _g2, _p2, _x in _flat:
            if len(_bl) >= 6:
                break
            _s2 = _x[6]
            if _s2["id"] in _used:
                continue
            _used.add(_s2["id"])
            _rk += 1
            _b2 = to_bcard(_s2, _p2, "首選" if _rk == 1 else "第%d名" % _rk, _x[2],
                           "面板 %.1f｜%s｜沙地技能 %d 條"
                           % (_x[3], bonus_brief(_s2), _x[8]))
            _b2["_total"], _b2["_gain"] = _tot, _g2
            if _b2["_id"]:
                need_ids.add(_b2["_id"])
            _bl.append(card_html(_p2, _b2))
        _bh = ""
        if _bl:
            _bh = ('<div class="sttl">借卡位取捨（沙地專卡）</div>'
                   '<div class="btip">沙地適性 <b>%s</b>：六卡本身沒有沙地技能，只能讓一格給沙地專卡。'
                   '下表按<b>替換後的新六卡總評</b>排序，其餘五格不動；基準為 %.1f。</div>'
                   '<div class="cards">%s</div>'
                   % (H.escape(str(a.get("沙地"))), _base, "".join(_bl)))
        _fb = (_bst[4][0][6], _bst[2], _bst[3]) if _bst else None
        _deck = _deck_json(_picks, sp["dist"], sp["style"], sp["tmpl"],
                           sand=_is_sand, only_sand=True, force_b=_fb)
        return _deck, _cards, _bh

    _sp = SPECIAL.get(h.get("full_name"))
    _sp_deck, _sp_cards, _sp_bh = _sp_block(_sp) if _sp else ("", "", "")
    sp_html = special_html(h.get("full_name"), _sp_deck, _sp_cards, _sp_bh)
    _uq = h.get("unique") or []
    if len(_uq) >= 2:  # 一匹只有一個固有；第二筆是同技能的進化版
        _evo = SKMAP.get(_uq[1]) or {}
        uni = skill_chips(_uq[0], uni=True) + (
            '<span class="skl evo" data-desc="%s">進化</span>'
            % H.escape("進化版：%s｜%s" % (_uq[1], _evo.get("desc") or "（無效果說明）"), quote=True))
    else:
        uni = "".join(skill_chips(x, uni=True) for x in _uq) or "—"
    awaken = awaken_chips(h)
    innate = "".join(skill_chips(x) for x in (h.get("skills_innate") or [])) or "—"
    prio = hint_prio(h, dist_all, style_all, a, h.get("awaken_lv", 1))
    _td = (TEND.get(str(h.get("card_id") or "")) or TEND.get(h.get("name"))
           or {"tag": "均衡", "src": "", "why": "自有技能無位置描述，依腳質預設"})
    _tdc = {"偏前": "q", "偏後": "h", "中段": "m", "均衡": "e"}.get(_td.get("tag"), "e")
    _tdwhy = ('依「%s」：%s' % (_td.get("src"), _td.get("why"))) if _td.get("src") else _td.get("why", "")
    tend_row = ('<div class="sklrow tendrow"><em title="由固有／覺醒／初期技能描述推測的位置傾向，僅作配卡參考">'
                '位置傾向</em><span class="cs"><b class="tdtag t%s">%s</b><i class="tdwhy">%s</i></span></div>'
                % (_tdc, H.escape(_td.get("tag", "均衡")), H.escape(_tdwhy)))

    def _s5(k, v):
        gw = g.get(k)
        try:
            gw = int(float(gw))
        except Exception:
            gw = 0
        extra = "<u>+%d%%</u>" % gw if gw else ""
        return "<span class='s5'><i>%s</i><b>%s</b>%s</span>" % (H.escape(k), H.escape(str(v)), extra)

    _sb = int(h.get("star_base") or 1)
    _sn = int(h.get("star_now") or _sb)
    _base5 = horse_base_stats(h)
    # 綻放面板：初始星→★4→★5 三段真錨點（characters_stats.json）
    _bc, _fc, _vc, _rc = bloom_anchors(h.get("card_id"))
    _four5 = dict(zip(("速度", "持久力", "力量", "意志力", "智力"), _fc)) if _fc else {}
    _cur5 = horse_stats(h, _sn)
    stats_txt = "".join(_s5(k, _cur5[k]) for k in ("速度", "持久力", "力量", "意志力", "智力"))
    stats_div = ('<div class="stats5" data-base=\'%s\' data-s5=\'%s\' data-four=\'%s\' data-sb="%d" data-g=\'%s\'>'
                 '%s</div>'
                 % (H.escape(json.dumps(_base5, ensure_ascii=False), quote=True),
                    H.escape(json.dumps(st5, ensure_ascii=False), quote=True),
                    H.escape(json.dumps(_four5, ensure_ascii=False), quote=True),
                    _sb,
                    H.escape(json.dumps(g, ensure_ascii=False), quote=True),
                    stats_txt))
    apt_rows = "".join(
        "<span class='apt %s' title='%s'>%s %s</span>" % (rank_cls(a.get(k, "-")), k, k[:1], a.get(k, "-"))
        for k in ["草地", "沙地", "短距離", "一哩", "中距離", "長距離", "領頭", "前列", "居中", "後追"]
    )
    _DID = {"短距離": 1, "一哩": 2, "中距離": 3, "長距離": 4}
    _ddef = _best_apt(a, DKEYS)
    _dopts = "".join('<option value="%d"%s>%s</option>'
                     % (v, " selected" if d == _ddef else "", d) for d, v in _DID.items())
    _sdef = _best_apt(a, SKEYS)
    _style_opts = list(style_use)
    if _sdef not in _style_opts:
        _style_opts.insert(0, _sdef)
    _sopts = "".join('<option value="%s"%s>%s</option>'
                     % (s, " selected" if s == _sdef else "", s) for s in _style_opts)
    _copts = "".join('<option value="%s"%s>%s</option>'
                     % (x, " selected" if x == "無人島" else "", x) for x in
                     ("無人島", "URA決勝系列賽", "青春盃", "巔峰盃", "繁星演唱會", "頂尖大師賽",
                      "凱旋門盃", "U.A.F.", "大豐食祭", "機械賽馬娘", "傳說盃", "全部劇本"))
    _GID = {"全部": 0, "草地": 1, "沙地": 2}
    _gdef = _GID[_best_apt(a, GKEYS)]
    _gopts = "".join('<option value="%d"%s>%s</option>'
                     % (v, " selected" if v == _gdef else "", g) for g, v in _GID.items())
    _gapt = H.escape(json.dumps({"草地": a.get("草地") or "-", "沙地": a.get("沙地") or "-"},
                                ensure_ascii=False), quote=True)
    # 屬性目標（隨副本切換）＋無人島建設：獨立一表，插在「六卡綜合分」與六卡格之間
    _ATTR = ["速度", "持久力", "力量", "意志力", "智力"]
    _sd = "無人島" if "無人島" in SCEN else (next(iter(SCEN)) if SCEN else "")
    _si = SCEN.get(_sd) or {"caps": [0] * 5, "turns": None}
    _scen_js = json.dumps({_k: {"caps": (_v.get("caps") or [])[:5], "turns": _v.get("turns")}
                           for _k, _v in SCEN.items()}, ensure_ascii=False)
    _phead = "".join("<th>%s</th>" % k for k in _ATTR)
    _caprow = "".join("<td>%s</td>" % (v if v else "-") for v in (_si.get("caps") or []))
    _lowrow = "".join("<td>%s</td>" % (format(_pt_of(v), ",") if v else "-") for v in (_si.get("caps") or []))
    _turn_txt = ("%d 回合" % _si["turns"]) if _si.get("turns") else "回合數未反推"
    _plan_html = ('<div class="simplan" data-scen="%s">'
                  '<div class="sphd"><b>屬性目標</b>'
                  '<span class="scnow">%s · %s · 練滿屬性分</span></div>'
                  '<table class="ptab"><thead><tr><th>類型</th>%s</tr></thead><tbody>'
                  '<tr class="pcap"><td class="pdist">軟上限</td>%s</tr>'
                  '<tr class="plow"><td class="pdist">折算分</td>%s</tr>'
                  '</tbody></table>'
                  '<details class="foldbuild"><summary class="sphd scbuild"><b>無人島建設</b>'
                  '<span>兩套排法・每套 5 期 29 格</span><span class="fdtog"></span></summary>'
                  '<table class="build scbuild"><thead><tr><th>次數</th><th>時點</th>'
                  '<th>點選順序</th><th>格數</th></tr></thead><tbody>%s</tbody></table></details></div>'
                  % (H.escape(_scen_js, quote=True), H.escape(_sd), H.escape(_turn_txt),
                     _phead, _caprow, _lowrow, build_rows))
    _band_map = {s: list(horse_band(h, s)) for s in (style_use or [])}
    # 技能排行用：馬娘自帶技能的型別／條件／說明（固有另外標記，前端不列入排行）
    _CAT_IDX = {"spd": 0, "rec": 1, "deb": 2, "acc": 3, "con": 4, "vw": 5, "uni": 6}
    _umask = []
    for _tag, _sd in _rank_sk:
        _nm = _sd.get("name") or ""
        if not _nm:
            continue
        _rec = SKMAP.get(_nm) or _sd
        _cat, _gold = _skill_style.cat_of(_rec, uni=(_tag == "固有"))
        _st, _dt, _gid_set, _lo, _hi = sk_cond(_nm)
        _umask.append([_nm, _tag, _CAT_IDX.get(_cat, 0), 1 if _gold else 0,
                       _rec.get("desc") or "",
                       ",".join(map(str, sorted(_st))), ",".join(map(str, sorted(_dt))),
                       ",".join(map(str, sorted(_gid_set))), _lo, _hi])
    _umask_json = json.dumps(_umask, ensure_ascii=False)
    sim_html = ('<div class="sim" data-tmpl="%s" data-ownsk="%s" data-gapt="%s" data-uma="%s" data-full="%s" data-awlv="%s" data-awmap="%s" data-base="%s" data-grow="%s" data-cur="%s" data-dapt="%s" data-band="%s"'
                ' data-tend="%s" data-tendwhy="%s" data-umask="%s">'
                '<div class="simhd"><b>配卡模擬器</b>'
                '<span class="simtip">1–5 位預設自有卡庫、第6位可切總庫｜'
                '總庫為台服已實裝 %d 張（全稀有度 SSR／SR／R），借卡一律按滿破取值</span>'
                '<div class="simtop"></div></div>'
                '<div class="simctl"><span class="ctlname">模擬場景</span>'
                '<label>距離<select class="simd">%s</select></label>'
                '<label>腳質<select class="sims">%s</select></label>'
                '<label>場地<select class="simg">%s</select></label>'
                '<label>副本<select class="simc">%s</select></label>'
                '<button class="simbtn go" data-act="auto">自動配卡</button>'
                '<button class="simbtn reset" data-act="clear">清空配卡</button>'
                '</div>'
                '<div class="borlock"><span class="brl" title="只換該型那一格；智力與友人位不動；雙速僅短／一哩／中距且淨增益過門檻才開">鎖定借卡類型（只換該型格位）</span>'
                '<button type="button" data-bor="全自有" data-tc="own">全自有</button>'
                                '<button type="button" data-bor="六色" data-tc="six">六色</button>'
                '<button type="button" data-bor="速度" data-tc="speed">速度</button>'
                '<button type="button" data-bor="持久力" data-tc="stam">持久力</button>'
                '<button type="button" data-bor="力量" data-tc="power">力量</button>'
                '<button type="button" data-bor="意志力" data-tc="guts">意志力</button>'
                '<button type="button" data-bor="智力" data-tc="wit">智力</button>'
                '<button type="button" data-bor="友人團體" data-tc="friend">友人</button>'
                '<span class="brsp"></span>'
                '<span class="bordir" hidden></span>'
                '<button type="button" class="brrk" data-act="rank">總分排行</button>'
                '</div>'
                '<div class="mysav"></div>'
                '<div class="borrank" hidden></div>'
                '<div class="simtype"></div>'
                '%s<div class="simslots"></div>'
                '<div class="simsum"></div><div class="simbb"></div><div class="simskill"></div></div>') % (
        H.escape("速度,持久力,力量,意志力,智力,友人團體"),
        H.escape(json.dumps(sorted(set((h.get("unique") or []) + awaken_unlocked(h)
                                      + (h.get("skills_innate") or []))), ensure_ascii=False), quote=True),
        _gapt, H.escape(h.get("name", ""), quote=True),
        H.escape(h.get("full_name", ""), quote=True),
        str(h.get("awaken_lv", 1)),
        H.escape(json.dumps({str(k): v for k, v in awaken_map(h).items()}, ensure_ascii=False), quote=True),
        H.escape(json.dumps(sorted(set((h.get("unique") or []) + (h.get("skills_innate") or []))), ensure_ascii=False), quote=True),
        H.escape(json.dumps(g, ensure_ascii=False), quote=True),
        H.escape(json.dumps(_cur5, ensure_ascii=False), quote=True),
        H.escape(json.dumps({k: a.get(k) or "?" for k in ("短距離", "一哩", "中距離", "長距離")},
                            ensure_ascii=False), quote=True),
        H.escape(json.dumps(_band_map, ensure_ascii=False), quote=True),
        H.escape(_td.get("tag", "均衡"), quote=True), H.escape(_tdwhy, quote=True),
        H.escape(_umask_json, quote=True),
        len([_x for _x in sup if (_x.get("release_zh_tw") or "") and _x["release_zh_tw"] <= TODAY]),
        _dopts, _sopts, _gopts, _copts, _plan_html)
    _nr = nav_row(h)
    sid = _nr["sid"]
    aw = h.get("awaken_lv", 1)
    nav.append(nav_item(_nr))
    sections.append("""
  <section id="%s" class="uma" data-dist="%s" data-style="%s" data-grd="%s" data-name="%s" data-aw="%s">
    <header class="uhead">
      <img class="portrait" src="uma_assets/%s.png" alt="%s" loading="lazy">
      <div class="uinfo">
        <div class="utitle">%s</div>
        <h2>%s <span class="star editable" data-full="%s" data-star="%s" data-base="%s" title="點擊設定才能開花星級">★%s</span><span class="awk a%s editable" data-full="%s" data-lv="%s" title="點擊設定覺醒等級">覺醒 Lv%s/5</span></h2>
        <div class="ubadges">
          <span class="pl pl-g">%s</span><span class="pl pl-d">%s</span><span class="pl pl-s">%s</span>
        </div>
        <div class="apts">%s</div>
        %s
      </div>
    </header>
    <div class="skills">
      <div class="sklrow"><em>固有</em><span class="cs">%s</span></div>
      <div class="sklrow"><em>覺醒</em><span class="cs">%s</span></div>
      <div class="sklrow"><em>初期</em><span class="cs">%s</span></div>
      <div class="sklrow"><em title="按靈感 Lv5 可省下的 SP 排序；灰底虛線為尚未解鎖的覺醒技能">靈感優先</em><span class="cs hprow">%s</span></div>
      %s
    </div>
    %s
    %s
  </section>""" % (
        sid, H.escape("|".join(dist_b)), H.escape("|".join(style_b)), H.escape("|".join(grnd_b)),
        H.escape(h["name"]), aw,
        h.get("card_id", ""), H.escape(h["name"]),
        H.escape(h.get("full_name", "")), H.escape(h["name"]),
        H.escape(h.get("full_name", "")), h.get("star_now") or h.get("star_base") or 3,
        h.get("star_base") or 1, h.get("star_now") or h.get("star_base") or 3,
        aw, H.escape(h.get("full_name", "")), aw, aw,
        H.escape(ground or "草地"), H.escape(dist), H.escape(style),
        apt_rows, stats_div, uni, awaken, innate, prio, tend_row,
        sim_html, sp_html,
    ))

POS_CSS = "\n".join(
    '.pico.p-%s{background-image:url("%s")}' % (g, icon_uri(POS_ICON[g]))
    for g in GROUPS if icon_uri(POS_ICON[g]))

AW_JS = r"""
(function(){
  var CSS='.awpick{position:fixed;inset:0;background:rgba(4,6,10,.62);display:none;align-items:center;justify-content:center;z-index:99999}'
   +'.awpick.on{display:flex}'
   +'.awpick .box{background:#181d25;border:1px solid #2a323e;border-radius:12px;padding:18px 20px;min-width:300px;box-shadow:0 18px 50px rgba(0,0,0,.55)}'
   +'.awpick h4{margin:0 0 3px;font-size:15px;color:#e8edf5}'
   +'.awpick p{margin:0 0 12px;font-size:12px;color:#8b97a8}'
   +'.awpick .lv{display:flex;gap:6px}'
   +'.awpick .lv button{flex:1;padding:8px 0;border:1px solid #2a323e;background:#1e242e;color:#cfd8e6;border-radius:8px;cursor:pointer;font-weight:700;font-size:13px}'
   +'.awpick .lv button:hover{border-color:#e8c377;color:#e8c377}'
   +'.awpick .lv button.cur{background:#e8c377;color:#2a1c00;border-color:#e8c377}'
   +'.awpick .foot{margin-top:12px;text-align:right}'
   +'.awpick .foot button{background:none;border:1px solid #2a323e;color:#8b97a8;border-radius:8px;padding:5px 12px;cursor:pointer;font-size:12px}'
   +'.awk.editable{cursor:pointer}.awk.editable:hover{filter:brightness(1.18)}'
   +'.awk.editable::after{content:"✎";font-size:9px;margin-left:3px;opacity:.75}'
   +'.star.editable{cursor:pointer}.star.editable:hover{color:#fff;text-shadow:0 0 9px rgba(232,195,119,.7)}'
   +'.star.editable::after{content:"✎";font-size:9px;margin-left:2px;opacity:.7}';
  var st=document.createElement('style');st.textContent=CSS;document.head.appendChild(st);
  var ov=document.createElement('div');ov.className='awpick';
  ov.innerHTML='<div class="box"><h4>設定覺醒等級</h4><p class="who"></p><div class="lv"></div><div class="foot"><button data-x>取消</button></div></div>';
  document.body.appendChild(ov);
  function toast(m){ if(window.UI&&UI.toast){ UI.toast(m,2800); } }
  var who=ov.querySelector('.who'),lvbox=ov.querySelector('.lv'),curEl=null,curMode='aw';
  var ATTRS=['速度','持久力','力量','意志力','智力'];
  function paintStats(sec,star){
    var box=sec.querySelector('.stats5');if(!box)return;
    var base=JSON.parse(box.dataset.base||'{}'),s5=JSON.parse(box.dataset.s5||'{}'),
        four=JSON.parse(box.dataset.four||'{}'),
        sb=+box.dataset.sb||1,gg=JSON.parse(box.dataset.g||'{}');
    var hasFour=four&&Object.keys(four).length>0;
    var html=ATTRS.map(function(k){
      var b=+base[k]||0,t=+s5[k]||0,f=+four[k]||0,v;
      if(b<=0)v=t;
      else if(star<=sb)v=Math.round(b);
      else if(hasFour)v=(star<=4)?Math.round(b+(f-b)*(star-sb)/Math.max(1,4-sb)):Math.round(f+(t-f)*(star-4));
      else if(star>=5)v=Math.round(t);
      else v=Math.round(b*Math.pow(t/b,(star-sb)/(5-sb)));
      var gw=+gg[k]||0;
      return "<span class='s5'><i>"+k+"</i><b>"+v+"</b>"+(gw?"<u>+"+gw+"%</u>":"")+"</span>";
    }).join('');
    box.innerHTML=html;
  }
  function open(el,mode){
    curEl=el;curMode=mode||'aw';
    who.textContent=el.dataset.full||'';
    ov.querySelector('h4').textContent=curMode==='star'?'設定才能開花星級':'設定覺醒等級';
    var lo=curMode==='star'?(parseInt(el.dataset.base||'1',10)):1;
    var cur=parseInt(el.dataset[curMode==='star'?'star':'lv']||'0',10);
    lvbox.innerHTML='';
    for(var i=lo;i<=5;i++){(function(i){
      var b=document.createElement('button');
      b.textContent=curMode==='star'?('★'+i):('Lv'+i);
      if(i===cur)b.className='cur';
      b.onclick=function(){save(i)};lvbox.appendChild(b);
    })(i);}
    ov.classList.add('on');
  }
  function apply(el,lv){
    el.dataset.lv=lv;el.className='awk a'+lv+' editable';
    el.textContent='覺醒 Lv'+lv+'/5';
    var sim=window.__SIMBY&&window.__SIMBY[el.dataset.full];
    if(sim&&sim.setAwaken)sim.setAwaken(lv);
    var sec=el.closest('section.uma');
    if(sec){
      sec.dataset.aw=lv;
      sec.querySelectorAll('.awkc').forEach(function(w){
        var b=w.querySelector('.alv');if(!b)return;
        var l=parseInt(b.textContent.replace('Lv',''),10);
        var chip=w.querySelector('.skl');if(!chip)return;
        if(l<=lv)chip.classList.remove('lock');else chip.classList.add('lock');
      });
    }
  }
  function applyStar(el,s){
    el.dataset.star=s;el.textContent='★'+s;
    var sec=el.closest('section.uma');
    if(sec){sec.dataset.star=s;paintStats(sec,s);}
  }
  function save(v){
    var el=curEl,mode=curMode;ov.classList.remove('on');
    var body={name:el.dataset.full||''};
    if(mode==='star')body.star=v;else body.lv=v;
    var url=mode==='star'?'/api/set-star':'/api/set-awaken';
    fetch('http://127.0.0.1:8472'+url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})
      .then(function(r){return r.json()})
      .then(function(j){
        if(!j.ok)throw new Error(j.err||'fail');
        if(mode==='star'){applyStar(el,v);toast('已儲存 才能開花 ★'+v+'；面板已更新，約 20 秒後重建配卡');}
        else{apply(el,v);if(window.__reloadNav)window.__reloadNav();
             toast('已儲存 覺醒 Lv'+v+'；左列已即時重排，約 20 秒後重建配卡');}
      })
      .catch(function(){
        if(mode==='star')applyStar(el,v);else apply(el,v);
        toast('僅本頁預覽：未連上本地服務，資料庫未寫入（請先啟動本地服務）');
      });
  }
  document.querySelectorAll('.star.editable').forEach(function(el){
    el.addEventListener('click',function(e){e.stopPropagation();open(el,'star')});
  });
  document.querySelectorAll('.awk.editable').forEach(function(el){
    el.addEventListener('click',function(e){e.stopPropagation();open(el,'aw')});
  });
  ov.addEventListener('click',function(e){
    if(e.target===ov||(e.target.hasAttribute&&e.target.hasAttribute('data-x')))ov.classList.remove('on');
  });
})();
"""

doc = """<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>配卡百科 · 賽馬娘繁中服</title>
<style>
{{SIMCSS}}
:root{
  --bg:#101318; --panel:#181d25; --panel2:#1e242e; --line:#2a323e;
  --txt:#e8edf5; --dim:#8b97a8; --gold:#e8c377; --accent:#6ea8fe;
}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--txt);
  font-family:"Microsoft JhengHei","Noto Sans TC","PingFang TC",system-ui,sans-serif;font-size:16px}
a{color:inherit;text-decoration:none}
.wrap{display:flex;min-height:100vh}
aside{width:330px;flex:0 0 330px;background:var(--panel);border-right:1px solid var(--line);
  position:sticky;top:0;height:100vh;overflow-y:auto;padding:18px 12px}
.brand{font-size:18px;font-weight:700;letter-spacing:2px;color:var(--gold);margin:0 6px 4px}
.brand small{display:block;font-size:12px;letter-spacing:3px;color:var(--dim);font-weight:400;margin-top:2px}
.count{font-size:13px;color:var(--dim);margin:8px 6px 14px}
.navitem{display:flex;gap:11px;align-items:center;padding:8px 9px;border-radius:11px;margin-bottom:4px}
.navitem:hover{background:var(--panel2)}
.navitem.on{background:#232b36;box-shadow:inset 3px 0 0 var(--gold)}
.navitem.on b{color:#ffe6b0}
.navitem.on img{outline:2px solid rgba(232,195,119,.55);outline-offset:1px}
.navitem img{width:66px;height:66px;border-radius:50%;object-fit:cover;background:#222}
.navitem>span{display:flex;flex-direction:column;min-width:0}
.navitem b{font-size:24px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;letter-spacing:0}
.navitem i{font-size:17px;color:var(--dim);font-style:normal;margin-top:2px;
  white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.awk{display:inline-block;font-style:normal;font-size:10.5px;font-weight:700;letter-spacing:.4px;
  padding:0 6px;border-radius:4px;line-height:1.6;margin:2px 0 0;width:fit-content}
.awk.a5{color:#2a1c00;background:linear-gradient(180deg,#ffeaa6,#dfab44);box-shadow:0 0 8px rgba(232,195,119,.45)}
.awk.a4,.awk.a3,.awk.a2{color:#1d232c;background:linear-gradient(180deg,#f0f4fa,#b6c1cf)}
.awk.a1{color:#98a3b2;background:#2a313c}
h2 .awk{font-size:13px;vertical-align:3px;margin-left:10px;letter-spacing:1px}
.pills{display:flex;flex-direction:column;gap:3px;margin-top:4px;align-items:flex-start;min-width:0}
.plrow{display:flex;flex-wrap:wrap;gap:4px;align-items:flex-start}
.pl{flex:0 0 auto;font-size:11.5px;line-height:1.55;padding:1px 5px;border-radius:4px;border:1px solid rgba(255,255,255,.10);
  white-space:nowrap;font-weight:600;letter-spacing:0}
.pl-d{background:#11263a;color:#85c2f2}
.pl-s{background:#30240e;color:#eec681}
.pl-g{background:#122a1b;color:#93da93}
.ubadges .pl{font-size:12.5px;padding:1px 8px;border-radius:6px;font-weight:400}
.rk{font-weight:800;margin-left:3px}
.pl .rk{font-size:1em;line-height:1;vertical-align:0}
.rk.gS{color:#ffd75e}.rk.gA{color:#7ee2a8}.rk.gB{color:#8fbcff}
.rk.gC,.rk.gD,.rk.gE,.rk.gF,.rk.gG{color:#93a0b2}
.filters{padding:0 4px 10px;border-bottom:1px solid var(--line);margin-bottom:10px}
.fsearch{width:100%;background:#12161c;border:1px solid var(--line);border-radius:8px;color:var(--txt);
  font-size:14px;padding:6px 9px;outline:none;margin-bottom:8px}
.fsearch:focus{border-color:#4a5a72}
.frow{display:flex;flex-wrap:wrap;gap:4px;margin-bottom:6px;align-items:center}
.flabel{font-size:12px;color:#7b8798;letter-spacing:1px;margin-right:1px}
.fb{font-size:12.5px;padding:3px 6px;border-radius:6px;border:1px solid var(--line);
  background:#1b212a;color:#96a3b4;cursor:pointer;font-family:inherit}
.fb:hover{color:#d5deea}
/* 左列篩選：定寬定高，不隨字數／選中態改變，避免換行跳動 */
.filters .frow{display:block;position:relative;padding-left:40px;margin-bottom:6px;line-height:0}
.filters .flabel{position:absolute;left:0;top:5px;width:36px;min-width:36px;height:14px;padding:0;
  border-left:2px solid rgba(255,196,84,.45);font-size:11.5px;line-height:14px;text-align:center;
  margin:0;color:#d9c48f;white-space:nowrap}
.filters .fb{width:56px;min-width:56px;max-width:56px;height:24px;padding:0;font-size:11.5px;
  display:inline-flex;align-items:center;justify-content:center;line-height:1;white-space:nowrap;
  margin:0 4px 4px 0;vertical-align:top}
.fb.on{background:#3a2f14;border-color:#7a6326;color:#f0cf8c}
.fcount{font-size:12px;color:#5f6a79;margin-top:2px}
.fhint{font-size:11px;line-height:1.5;color:#8695a8;background:#161b22;border:1px solid var(--line);
  border-left:3px solid #6b5a2a;border-radius:7px;padding:5px 7px;margin-top:3px;margin-bottom:2px}
.fhint b{color:#e8c377}
.pl.pb{border-style:dashed;border-color:#5d6779}
.dver{margin-bottom:14px}
.dverhd{display:flex;align-items:center;gap:8px;font-size:16px;font-weight:700;color:#e6f0ff;letter-spacing:.6px;
  margin:0 0 10px;padding:8px 13px;border-radius:9px;border-left:5px solid #6fa8ff;
  background:linear-gradient(90deg,rgba(84,140,214,.42),rgba(84,140,214,.10) 62%,rgba(84,140,214,.03));
  box-shadow:inset 0 0 0 1px rgba(120,170,235,.22)}
.dverhd b{color:#d6ebff;font-size:20px;font-weight:800;letter-spacing:.5px;
  text-shadow:0 0 14px rgba(130,190,255,.55)}
.sttl{font-size:12.5px;color:#9fb0c6;letter-spacing:.5px;margin:2px 0 6px}
/* 配卡方案：評級徽章＋簡評 */
.vrate{font-size:12px;font-weight:800;border-radius:6px;padding:1px 8px;line-height:1.8;letter-spacing:0}
.vrate.rS{color:#3a2506;background:linear-gradient(135deg,#ffe08a,#e8c377)}
.vrate.rA{color:#04150e;background:#63d29a}
.vrate.rB{color:#04121f;background:#6ea8fe}
.vrate.rC{color:#cfd8e4;background:#3a4452}
.vcmt{font-size:12.5px;color:#a9b8cc;line-height:1.6;margin:-4px 0 9px;padding-left:12px;
  border-left:2px solid #46536a}
.vlegend{font-size:12px;color:#8d9cb0;margin:-2px 0 10px}
.vlegend b{color:#dbe6f5;font-weight:800;margin-left:2px}
/* 模擬器內：屬性目標＋無人島建設（綜合分與六卡格之間） */
.simplan{margin:0 0 11px;padding:10px 12px;border-radius:11px;background:#161d26;
  border:1px solid #3a4657;box-shadow:inset 0 0 0 1px rgba(255,214,140,.05)}
.sphd{display:flex;align-items:baseline;gap:9px;margin:0 0 7px}
.sphd b{font-size:13px;color:#ffe6b0;letter-spacing:.8px}
.sphd span{font-size:11px;color:#7b8798}
.foldbuild{margin-top:2px;border-top:1px dashed #2f3846;padding-top:6px}
.foldbuild>summary{list-style:none;cursor:pointer;user-select:none;margin:0}
.foldbuild>summary::-webkit-details-marker{display:none}
.foldbuild>summary::marker{content:""}
.foldbuild>summary:hover b{color:#fff3cf}
.foldbuild>summary .fdtog{margin-left:auto;flex:0 0 auto;font-size:11px;color:#8ecbff;
  border:1px solid #2b4a63;background:#152533;border-radius:5px;padding:1px 7px;line-height:1.5}
.foldbuild>summary .fdtog::after{content:"展開 ▾"}
.foldbuild[open]>summary .fdtog::after{content:"收起 ▴"}
.foldbuild[open]>table.build{margin-top:6px}
.ptab{width:100%;border-collapse:collapse;font-size:12px;margin:0 0 10px}
.ptab th{font-size:11px;font-weight:700;color:#cbd9ec;background:#232d3c;text-align:left;padding:5px 8px;
  border-bottom:1px solid #46536a;white-space:nowrap}
.ptab td{padding:5px 8px;border-bottom:1px solid #242c37;color:#dfe9f5}
.ptab td.pdist{color:#ffd479;font-weight:700;white-space:nowrap}
.ptab tbody tr:hover{background:#1b2330}
.subhd{font-size:16.5px;color:#ffe9b8;font-weight:800;letter-spacing:.8px;margin:20px 0 11px;
  padding:8px 13px;border-radius:9px;border-left:5px solid #e8c377;
  background:linear-gradient(90deg,rgba(232,195,119,.30),rgba(232,195,119,.07) 62%,rgba(232,195,119,.02));
  box-shadow:inset 0 0 0 1px rgba(232,195,119,.28)}
.dver.special{margin-top:10px;padding:12px 14px;border:1px dashed #b08a3e;border-radius:12px;
  background:linear-gradient(180deg,rgba(232,195,119,.075),rgba(232,195,119,.015))}
.dver.special .dverhd{border-left-color:#e8c377;
  background:linear-gradient(90deg,rgba(232,195,119,.34),rgba(232,195,119,.08) 62%,rgba(232,195,119,.02));
  box-shadow:inset 0 0 0 1px rgba(232,195,119,.30)}
.dver.special .dverhd b{color:#ffe9b8;text-shadow:0 0 14px rgba(232,195,119,.5)}
.dver.special .spcards{margin-top:12px}
.dver.special .sttl{margin-top:16px;margin-bottom:8px}
h3.sph3{display:flex;align-items:center;gap:9px;border-bottom:1px solid rgba(232,195,119,.45);
  padding-bottom:7px;margin-top:26px}
.spflag{background:linear-gradient(135deg,#ffd75e,#efab3f);color:#3a2506;font-size:11.5px;
  font-weight:800;letter-spacing:.8px;padding:2px 9px;border-radius:999px;
  box-shadow:0 0 12px rgba(232,195,119,.5)}
.sph3t{font-size:14px;color:#e8c377;letter-spacing:.5px}
main{flex:1;min-width:0;padding:26px 30px 60px}
h1{font-size:24px;margin:0 0 4px}
.sub{color:var(--dim);font-size:14px;margin-bottom:24px}
.uma{background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:20px 22px;margin-bottom:22px;
  content-visibility:auto;contain-intrinsic-size:auto 1642px}
.uhead{display:flex;gap:18px;align-items:center;padding-bottom:14px;border-bottom:1px solid var(--line)}
.portrait{width:96px;height:96px;border-radius:14px;object-fit:cover;background:#222;border:1px solid var(--line)}
.uinfo{flex:1;min-width:0}
.utitle{font-size:14px;color:var(--gold);letter-spacing:1px}
h2{font-size:22px;margin:3px 0 8px}
.star{color:var(--gold);font-size:15px}
.ubadges{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:9px}
.bg{font-size:13px;background:var(--panel2);border:1px solid var(--line);border-radius:20px;padding:2px 9px;color:#c7d2e0}
.apts{display:flex;flex-wrap:wrap;gap:4px;margin-bottom:8px}
.apts .apt:nth-child(3){margin-left:12px}
.apt{font-size:12px;padding:2px 6px;border-radius:5px;background:#232a34;color:#93a0b2;border:1px solid #2f3846}
/*APCOLOR*/
.apt.s{color:#f7c948;background:rgba(247,201,72,.14);border-color:rgba(247,201,72,.45);font-weight:800;text-shadow:0 0 8px rgba(247,201,72,.45)}
.apt.a{color:#ff5f6d;background:rgba(255,95,109,.14);border-color:rgba(255,95,109,.45);font-weight:800}
.apt.b{color:#3ddc97;background:rgba(61,220,151,.14);border-color:rgba(61,220,151,.45);font-weight:800}
.apt.c{color:#5aa9ff;background:rgba(90,169,255,.14);border-color:rgba(90,169,255,.45);font-weight:800}
.apt.d{color:#b07cf0;background:rgba(176,124,240,.14);border-color:rgba(176,124,240,.45);font-weight:700}
.apt.e{color:#98a3b6;background:rgba(152,163,182,.14);border-color:rgba(152,163,182,.45);font-weight:600}
.apt.f{color:#7b8596;background:rgba(123,133,150,.14);border-color:rgba(123,133,150,.45);font-weight:600}
.apt.g{color:#5f6a7a;background:rgba(95,106,122,.14);border-color:rgba(95,106,122,.45);font-weight:600}
.stats5{font-size:13px;color:var(--dim);letter-spacing:.4px;display:flex;flex-wrap:wrap;gap:2px 16px;margin-top:2px;padding-left:6px}
.s5{display:inline-flex;align-items:baseline;gap:5px}
.s5 i{font-style:normal;color:#8b97a8;font-size:12.5px}
.s5 b{color:#e6edf7;font-weight:600;font-size:13.5px}
.s5 u{text-decoration:none;color:var(--gold);font-size:12px;font-weight:700}
.skills{margin:14px 0 6px;font-size:13.5px;color:#b9c4d3}
.skills .sklrow{display:flex;gap:10px;align-items:flex-start;padding:4px 0}
.skills em{font-style:normal;color:var(--gold);font-size:12.5px;letter-spacing:1px;flex:0 0 62px;padding-top:2px}
.skills .cs{display:flex;flex-wrap:wrap;gap:4px}
.skills .hprow{flex:1;min-width:0}
.skills .tendrow .cs{flex:1;min-width:0;align-items:baseline;gap:8px}
.tdtag{font-size:12px;font-weight:800;border-radius:6px;padding:1px 8px;line-height:1.7;flex:0 0 auto}
.tdtag.tq{color:#2a1d05;background:linear-gradient(135deg,#ffe08a,#e8c377)}
.tdtag.th{color:#08192a;background:#6ea8fe}
.tdtag.tm{color:#04150e;background:#7ee2a8}
.tdtag.te{color:#cfd8e4;background:#3a4452}
.tdwhy{font-style:normal;font-size:12px;color:#8b97a8;line-height:1.6;
  white-space:normal;word-break:break-word;overflow:visible;text-overflow:clip}
.hprio{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.hp{display:inline-flex;align-items:center;gap:5px;background:#1a2029;border:1px solid #2a3340;
  border-radius:8px;padding:2px 6px 2px 4px}
.hp.top{background:#221d10;border-color:#4a3c18}
.hp.lk{background:#151a21;border-style:dashed;border-color:#2c3440}
.pn{display:inline-flex;width:15px;height:15px;border-radius:50%;background:#2b3441;color:#a7b5c7;
  font-size:10px;font-weight:700;align-items:center;justify-content:center;flex:0 0 15px}
.hp.top .pn{background:linear-gradient(180deg,#ffe6a4,#dfab44);color:#241a06;box-shadow:0 0 6px rgba(232,195,119,.5)}
.hp.lk .pn{background:#20262f;color:#6d798a}
.skl .sv{font-style:normal;font-size:10.5px;font-weight:700;margin-left:5px;padding-left:5px;
  color:rgba(0,0,0,.6);border-left:1px solid rgba(0,0,0,.22)}
.skl .lk{font-style:normal;font-size:9.5px;font-weight:400;color:#95a1b2;margin-left:4px;padding-left:4px;
  border-left:1px dashed rgba(255,255,255,.22)}
.dnote{display:flex;gap:9px;align-items:baseline;flex-wrap:wrap;margin:-2px 0 11px;
  background:linear-gradient(90deg,rgba(232,195,119,.15),rgba(232,195,119,.03));
  border-left:3px solid var(--gold);border-radius:0 9px 9px 0;padding:7px 12px;
  font-size:12.5px;color:#d6c69f;line-height:1.65}
.dnote b{color:#ffd98a;font-size:13px;letter-spacing:.5px;flex:0 0 auto}
.dnote i{font-style:normal;color:#ffe1a3;font-weight:700}
h3{font-size:15px;color:var(--dim);font-weight:600;letter-spacing:1px;margin:18px 0 10px}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:10px}
.aggr{display:flex;flex-wrap:wrap;gap:6px;margin:9px 0 4px}
.aggr>div{background:#1a212b;border:1px solid #2f3a48;border-radius:8px;padding:4px 9px;font-size:12px;color:#97a5b6}
.aggr>div b{margin-left:5px;font-weight:700;color:#e6eef8}
/* 及格＝藍框、不及格＝銀框（與模擬器同一套） */
.aggr>div.ag-ok{border-color:#5aa8ef;background:#18222e}
.aggr>div.ag-ok b{color:#a9d3f8}
.aggr>div.ag-lo{border-color:#c3ccd6;background:#1c222b}
.aggr>div.ag-lo b{color:#eef3f8}
.aggr>div.ag-gold{border-color:#e0b34a;background:#241f14}
.aggr>div.ag-gold b{color:#ffd479}
.aggr>div.ag-hi{border:2px solid transparent;padding:3px 8px;
  background:linear-gradient(#1d1a24,#1d1a24) padding-box,
             linear-gradient(90deg,#ff8ac4,#ffd166,#7ee2a8,#6ea8fe) border-box}
.aggr>div.ag-hi b{background:linear-gradient(90deg,#ff8ac4,#ffd166,#7ee2a8,#6ea8fe);
  -webkit-background-clip:text;background-clip:text;color:transparent}
.agsum{font-size:12px;color:#b9c6d8;margin:2px 0 10px}
.agsum b{color:#ffdf9a}
.card{display:flex;flex-direction:column;gap:8px;background:var(--panel2);border:1px solid var(--line);
  border-radius:12px;padding:9px 10px}
.card.swp{position:relative;background:rgba(255,90,110,.18);border:1px solid rgba(255,132,148,.72);
  box-shadow:0 0 14px rgba(255,90,110,.18) inset}
.swapbadge{font-size:11px;font-weight:700;letter-spacing:.5px;color:#ffd9de;
  background:rgba(255,86,108,.32);border:1px solid rgba(255,120,138,.6);
  border-radius:6px;padding:2px 7px;align-self:flex-start}
.card.swp .pname{color:#ffd9de}
.postop{display:flex;align-items:center;gap:6px;padding-bottom:7px;border-bottom:1px solid rgba(255,255,255,.07)}
.pico{width:20px;height:20px;flex:0 0 20px;display:inline-block;
  background-size:contain;background-repeat:no-repeat;background-position:center}
{{POS_CSS}}
.pname{font-size:13px;font-weight:600;letter-spacing:1px;color:#cdd8e8;margin-right:auto}
.cbody{display:flex;gap:10px;align-items:flex-start}
.cov{flex:0 0 auto;display:inline-block;padding:4px;border-radius:11px;background:#3a4258}
.cov.sr{background:linear-gradient(180deg,#ffe9b0,#dfae45 52%,#8f6a1d);
  box-shadow:0 0 12px rgba(240,200,110,.5),inset 0 0 0 1px rgba(255,255,255,.3)}
.cov.ssr{background:linear-gradient(135deg,#ff8ec0,#ffd75e 20%,#8ce8b4 45%,#5ed0ff 70%,#d2a8ff 92%);
  box-shadow:0 0 16px rgba(255,190,120,.55),inset 0 0 0 1px rgba(255,255,255,.3)}
.cover{display:block;width:76px;height:101px;object-fit:cover;border-radius:7px;background:#0d1015;flex:0 0 76px}
.cinfo{min-width:0;flex:1}
.cname{font-size:15.5px;font-weight:600;line-height:1.25}
.ctitle{display:block;font-size:12.5px;color:var(--gold);font-weight:400;margin-top:1px}
.cmeta{display:flex;gap:6px;align-items:center;margin:6px 0 5px}
.tag{font-size:12px;border-radius:5px;padding:1px 6px;background:#262f3b;color:#a9b6c6}
.tag.full{background:#3a2f14;color:var(--gold)}
.grade{font-size:12px;font-weight:700;border-radius:5px;padding:1px 6px;background:#2b3441}
.grade.gS,.grade.gSp{color:#1b1300;background:#e8c377}
.grade.gA{color:#031a10;background:#63d29a}
.grade.gB,.grade.gBp{color:#04121f;background:#6ea8fe}
.grade.gC{color:#7d8797}
.cbonus{font-size:12.5px;color:#96a3b4;line-height:1.55}
.cskill{display:flex;flex-wrap:wrap;gap:4px;margin-top:5px}
.awkc{display:inline-flex;align-items:center;gap:3px;margin:1px 5px 1px 0;vertical-align:top}
.awkc .alv{font-style:normal;font-size:9.5px;font-weight:700;color:#8e9aab;background:#232a35;
  border:1px solid #333c49;border-radius:4px;padding:0 3px;line-height:14px;letter-spacing:.2px}
.skl{display:inline-block;font-size:11px;line-height:1.45;padding:1px 5px 1px 18px;border-radius:5px;
  background:#eef2f8;color:#1a2230;border:1px solid rgba(0,0,0,.18);cursor:help;position:relative;
  font-weight:600;white-space:nowrap}
.skl::before{content:"";position:absolute;left:2px;top:50%;width:13px;height:13px;margin-top:-6.5px;
  background:var(--ic,none) center/contain no-repeat}
.skl:hover{filter:brightness(1.12)}
.skl.lock{background:#262d37;color:#93a0b2;border:1px dashed #46515f;box-shadow:none}
.skl.lock .sv{color:#8b96a6;border-left-color:rgba(255,255,255,.16)}
.skl.lock .lk{color:#7f8b9b}
.skl.lock:hover{filter:brightness(1.14)}
.skl.c-spd{background:linear-gradient(180deg,#ffe6bb,#f4c07a);color:#3a2408;border-color:#c98f34}
.skl.c-acc{background:linear-gradient(180deg,#ffe0a6,#f0b45e);color:#3a2408;border-color:#c0801f}
.skl.c-vw{background:linear-gradient(180deg,#ffe6bb,#f4c07a);color:#3a2408;border-color:#c98f34}
.skl.c-rec{background:linear-gradient(180deg,#9fd4ff,#5aa8ef);color:#03203a;border-color:#2c74b8}
.skl.c-con{background:linear-gradient(180deg,#a8e6a8,#5ec46a);color:#0a2410;border-color:#2f7a3c}
.skl.c-deb{background:linear-gradient(180deg,#ff9d9d,#e35b5b);color:#2c0505;border-color:#9c2929}
%ICON_CSS%
.skl.gold::after{content:"★";position:absolute;top:-7px;right:-4px;font-size:9px;color:#ffcf4d;
  text-shadow:0 0 3px #000,0 0 2px #000}
.skl.evo{background:#332a16;border-color:#7d6836;color:#f0d9a0;font-weight:700;cursor:help}
.noskill{font-size:12px;color:#6b7686}
.sklegend{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin:8px 0 2px;font-size:12px;color:#8b96a7}
.sklegend .lb{color:#6f7b8c;margin-right:2px}
.lower{display:grid;grid-template-columns:250px 1fr;gap:18px}
.stgrid{display:flex;flex-wrap:wrap;gap:7px}
.st{background:var(--panel2);border:1px solid var(--line);border-radius:9px;padding:7px 10px;min-width:86px}
.st span{display:block;font-size:12px;color:var(--dim)}
.st b{font-size:14.5px;color:#dfe7f2}
.tag.borrow{background:#4a3410;color:#ffd98a;font-weight:700}
.tag.alt{background:#20293a;color:#9fb6d4;font-weight:700}
.prio{font-size:12px;font-weight:800;border-radius:5px;padding:1px 6px;margin-left:3px;letter-spacing:.5px}
.prio.ps{background:#1f4a34;color:#8ff0b8;border:1px solid #4fae7d}
.prio.pa{background:#1d3a52;color:#9fd0ff;border:1px solid #4a8fc4}
.prio.pb{background:#33373d;color:#b3b9c4;border:1px solid #4b515a}
.creason{font-size:12.5px;color:#9fd8ba;margin-top:4px;line-height:1.5}
.btot{display:flex;align-items:baseline;gap:8px;padding:6px 10px;border-radius:9px;
  background:rgba(255,255,255,.035);border:1px solid rgba(255,255,255,.07);font-size:12px;color:#93a2b8}
.btot span{letter-spacing:1px}
.btot b{font-size:19px;font-weight:700;color:#e9eff8;line-height:1;font-variant-numeric:tabular-nums}
.btot i{font-style:normal;font-size:12.5px;color:#8fd8a8;font-variant-numeric:tabular-nums}
.btot.mid{background:rgba(255,205,90,.10);border-color:rgba(255,205,90,.30)}
.btot.mid b{color:#ffd75e}
.btot.hi{background:rgba(255,96,126,.12);border-color:rgba(255,96,126,.36)}
.btot.hi b{color:#ff90a2}.btot.hi i{color:#ffb3a7}
.btot.low i{color:#ff9c9c}
.card.bcard{background:linear-gradient(180deg,#22392c,#1a2b22);border-color:#4f9b78;border-left:3px solid #6dd9a0}
.card.bcard .pos{background:#27493a;color:#b6f2d2}
.card.bcard .cname{color:#d9f7e6}
.card.acard{background:linear-gradient(180deg,#1f3229,#192620);border-color:#3f7a60;border-left:3px solid #58b98a}
.card.acard .pos{background:#1a2c24;color:#9ecfb8}
.cards.borrowonly .card{outline:1px solid rgba(92,201,143,.18);outline-offset:0}
.cards.single{grid-template-columns:1fr;max-width:420px}
.bwrap{margin:4px 0 2px;border:1px solid #2f5f49;background:linear-gradient(180deg,#18211c,#141a17);
  border-radius:12px;padding:12px 12px 10px}
.btip{font-size:14px;color:#a9d8bf;margin-bottom:10px;line-height:1.6}
.btip b{color:var(--gold)}
table.build{width:100%;border-collapse:collapse;font-size:13.5px}
table.build th,table.build td{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left;color:#bcc8d8}
table.build th{color:#cbd9ec;background:#232d3c;font-weight:700;font-size:12.5px;border-bottom:1px solid #46536a}
table.build tr:last-child td{border-bottom:none}
.foot{color:#5f6a79;font-size:13px;text-align:center;margin-top:30px;line-height:1.8}
@media(max-width:980px){
  .wrap{display:block}
  aside{position:static;width:auto;height:auto;border-right:none;border-bottom:1px solid var(--line);
    display:flex;overflow-x:auto;gap:6px;padding:10px}
  .brand,.count{display:none}
  .navitem{flex:0 0 auto}
  .filters{flex:1 0 100%}
  main{padding:16px}
  .lower{grid-template-columns:1fr}
}
</style>
{{SEARCHJS}}
<script>
(function(){
  var m=(location.hash||'').match(/^#uma_([0-9]+)$/);
  if(!m)return;
  try{history.scrollRestoration='manual';}catch(e){}
  var id=m[1];
  var css='html.solo section.uma:not(#uma_'+id+'){display:none!important}'
    +'html.solo .wrap{visibility:hidden}'
    +'html.solo main{padding-top:0}'+'html.solo main>h1{display:none}'
    +'html.solo section#uma_'+id+'{display:block!important;content-visibility:visible;contain-intrinsic-size:none}';
  var st=document.createElement('style');
  st.id='soloCss';
  st.textContent=css;
  document.head.appendChild(st);
  document.documentElement.className+=' solo';
})();
</script>
</head>
<body>
<div class="wrap">
  <aside>
    <div class="brand">配卡百科<small>UMA DECK ENCYCLOPEDIA</small></div>
    <div class="count">自有馬娘 · {{COUNT}} 匹</div>
    <div class="filters">
      <input id="fq" class="fsearch" placeholder="搜尋馬娘名稱">
      <div class="frow">
        <span class="flabel">距離</span>
        <button class="fb on" data-g="dist" data-v="">全部</button>
        <button class="fb" data-g="dist" data-v="短距離">短</button>
        <button class="fb" data-g="dist" data-v="一哩">哩</button>
        <button class="fb" data-g="dist" data-v="中距離">中</button>
        <button class="fb" data-g="dist" data-v="長距離">長</button>
      </div>
      <div class="frow">
        <span class="flabel">腳質</span>
        <button class="fb on" data-g="style" data-v="">全部</button>
        <button class="fb" data-g="style" data-v="領頭">領頭</button>
        <button class="fb" data-g="style" data-v="前列">前列</button>
        <button class="fb" data-g="style" data-v="居中">居中</button>
        <button class="fb" data-g="style" data-v="後追">後追</button>
      </div>
      <div class="frow">
        <span class="flabel">場地</span>
        <button class="fb on" data-g="grd" data-v="">全部</button>
        <button class="fb" data-g="grd" data-v="草地">草地</button>
        <button class="fb" data-g="grd" data-v="沙地">沙地</button>
      </div>
      <div class="frow">
        <span class="flabel">覺醒</span>
        <button class="fb on" data-g="aw" data-v="">全部</button>
        <button class="fb" data-g="aw" data-v="5">Lv5</button>
        <button class="fb" data-g="aw" data-v="4">Lv4</button>
        <button class="fb" data-g="aw" data-v="3">Lv3</button>
        <button class="fb" data-g="aw" data-v="2">Lv2</button>
        <button class="fb" data-g="aw" data-v="1">Lv1</button>
      </div>
      <div class="fhint">距離／腳質／場地可多選，多選時取交集（例：短＋長 = 兩項都 B 以上）<br>
        資質低於 <b>B</b> 的項目不列入篩選，也不顯示在馬娘卡上（虛線框 = 剛好 B）<br>
        配卡版本只按 <b>A 級以上</b>的距離拆分，B 級距離可練但沿用主版本</div>
      <div class="fcount" id="fcount"></div>
    </div>
    <div id="hlist">{{NAV}}</div>
  </aside>
  <main>
    <h1>配卡百科</h1>
    {{SECTIONS}}
    <div class="foot">資料來源：馬娘庫.json ・ 支援卡庫.json ・ gametora 資料庫<br>
    配卡為依適性／腳質／距離的規則推薦，非環境排名；實戰請按賽道微調。</div>
  </main>
</div>
<div id="skpop"><b></b><span></span></div>
</body>
<script>
(function(){
  var fsel={dist:[],style:[],grd:[]}, fa='';
  var sel=[];
  var q=document.getElementById('fq');
  var fc=document.getElementById('fcount');
  var hlist=document.getElementById('hlist');
  var secs=[].slice.call(document.querySelectorAll('.uma'));
  function navItems(){return [].slice.call(document.querySelectorAll('.navitem'));}
  function has(v,f){return (v||'').split('|').indexOf(f)>=0;}
  function grp(el,g){
    var arr=fsel[g];
    for(var i=0;i<arr.length;i++){ if(!has(el.dataset[g],arr[i])) return false; }
    return true;
  }
  function hit(el,kw){
    return grp(el,'dist')&&grp(el,'style')&&grp(el,'grd')
        &&(!fa||(el.dataset.aw||'')===fa)
        &&(!kw||window.__HITS2(kw,[el.dataset.name||'']));
  }
  function sid(el){return (el.getAttribute('href')||'').replace('#','');}
  function apply(){
    var kw=(q.value||'').trim();
    var items=navItems(), n=0;
    items.forEach(function(a){
      var ok=hit(a,kw), id=sid(a), on=sel.indexOf(id)>=0;
      a.style.display=ok?'':'none';
      a.classList.toggle('on',on);
      if(ok)n++;
    });
    secs.forEach(function(s){
      var ok=hit(s,kw), on=sel.indexOf(s.id)>=0;
      s.style.display=(ok&&(!sel.length||on))?'':'none';
    });
    fc.textContent=sel.length?('已選 1 匹（再點一次取消）')
                              :('顯示 '+n+' / '+items.length+' 匹');
  }
  // 左列改由伺服器讀庫即時輸出，不再寫死；file:// 或服務沒開時保留生成時的靜態版本
  function reloadNav(){
    if(!hlist)return;
    fetch('http://127.0.0.1:8472/api/horse-list?t='+Date.now())
      .then(function(r){return r.json()})
      .then(function(j){
        if(!j||!j.ok||!j.html)return;
        if(hlist.getAttribute('data-sig')===j.sig && hlist.getAttribute('data-sig'))return;
        hlist.innerHTML=j.html;
        hlist.setAttribute('data-sig',j.sig);
        navItems().forEach(function(a){
          if(!document.getElementById(sid(a))){
            a.style.opacity=.45;
            a.title='尚未重建：重建後才有這匹馬娘的模擬器';
          }
        });
        apply();
      })
      .catch(function(){});
  }
  window.__reloadNav=reloadNav;
  hlist&&hlist.addEventListener('click',function(e){
    var a=e.target.closest?e.target.closest('.navitem'):null;
    if(!a)return;
    e.preventDefault();
    var id=sid(a);
    sel = (sel.length===1 && sel[0]===id) ? [] : [id];  // 單選：再點同一項取消
    apply();
    if(sel.length===1){
      var t=document.getElementById(id);
      if(t){t.scrollIntoView({block:'start'});}
    }
  });
  [].slice.call(document.querySelectorAll('.fb')).forEach(function(b){
    b.addEventListener('click',function(){
      var g=b.dataset.g, v=b.dataset.v;
      var group=[].slice.call(document.querySelectorAll('.fb[data-g="'+g+'"]'));
      if(g==='aw'){
        group.forEach(function(x){x.classList.remove('on');});
        b.classList.add('on');
        fa=v;
      }else{
        if(!v){
          group.forEach(function(x){x.classList.remove('on');});
          b.classList.add('on');
          fsel[g]=[];
        }else{
          var all=group.filter(function(x){return !x.dataset.v;})[0];
          if(all){all.classList.remove('on');}
          var k=fsel[g].indexOf(v);
          if(k>=0){fsel[g].splice(k,1);b.classList.remove('on');}
          else{fsel[g].push(v);b.classList.add('on');}
          if(!fsel[g].length && all){all.classList.add('on');}
        }
      }
      apply();
    });
  });
  q.addEventListener('input',apply);
  apply();
  reloadNav();
})();
</script>
{{SIMMARKUP}}
<script>window.SIMDATA={{SIMDATA}};</script>
<script id="sim-cold" type="application/json">{{SIMCOLD}}</script>
<script>
{{SIMJS}}
</script>
<script>
{{AWJS}}
</script>
<script>
{{ADDJS}}
</script>
<script>
(function(){
  function solo(){
    var m=(location.hash||'').match(/^#uma_([0-9]+)$/);
    var st=document.getElementById('soloCss');
    if(!m){
      document.documentElement.classList.remove('solo');
      if(st)st.textContent='';
      return null;
    }
    var id=m[1];
    var sec=document.getElementById('uma_'+id);
    if(!sec)return null;
    if(!st){st=document.createElement('style');st.id='soloCss';document.head.appendChild(st);}
    st.textContent='html.solo section.uma:not(#uma_'+id+'){display:none!important}'
      +'html.solo .wrap{visibility:hidden}'
      +'html.solo main{padding-top:0}'+'html.solo main>h1{display:none}'
      +'html.solo section#uma_'+id+'{display:block!important;content-visibility:visible;contain-intrinsic-size:none}';
    document.documentElement.classList.add('solo');
    return sec;
  }
  function reveal(){
    var mn=document.querySelector('.wrap')||document.querySelector('main');
    if(!mn)return;
    if((window.pageYOffset||0)>0){
      try{window.scrollTo({top:0,behavior:'instant'});}
      catch(e){window.scrollTo(0,0);}
    }
    mn.style.visibility='visible';
  }
  document.addEventListener('click',function(e){
    if(!document.documentElement.classList.contains('solo'))return;
    var a=e.target&&e.target.closest?e.target.closest('.navitem'):null;
    if(!a)return;
    var id=(a.getAttribute('href')||'').replace('#','');
    if(!id||!document.getElementById(id))return;
    e.preventDefault();
    e.stopPropagation();
    [].forEach.call(document.querySelectorAll('.navitem'),function(x){x.classList.toggle('on',x===a);});
    try{history.replaceState(null,'','#'+id);}catch(err){location.hash=id;}
    var s=solo();
    reveal();
    if(s)s.scrollIntoView({block:'start'});
  },true);
  solo();
  document.addEventListener('DOMContentLoaded',function(){reveal();});
  setTimeout(reveal,1500);
  window.addEventListener('hashchange',function(){
    var s=solo();
    reveal();
    if(s)s.scrollIntoView({block:'start'});
  });
})();
</script>
</body>
</html>"""

from umalib import sim_assets as _sim_assets
from umalib import achieve as _ACH
SIM_CSS, SIM_MODAL, SIM_JS = _sim_assets.CSS, _sim_assets.MODAL, _sim_assets.JS
# 達成度分母：當前台服卡池的最優六卡倍率（版本級上限）。卡池一膨脹這裡自己變強，
# 舊方案的達成度就自動下降——不需要另存版本快照。
_BM, _BMN = _ACH.best_multi("無人島")
_BMJS = json.dumps({k: _BM[k] for k in _ACH.DIMS}, ensure_ascii=False)

# 劇本專屬技能（讀 副本指南.json 的 scenario_skills）：learn＝要花 SP 學，進排行；grant＝劇本直接發，只列一行
_SCENSK = {}
for _sk_name, _sk_v in (GUIDE or {}).items():
    _ss = (_sk_v or {}).get("scenario_skills") or {}
    if not _ss:
        continue
    def _sklist(_names):
        _out = []
        for _n in (_names or []):
            _r = SKMAP.get(_n) or {}
            _cat, _gold = _skill_style.cat_of(_r, uni=(_r.get("rarity") == 5))
            _out.append([_n, {"spd": 0, "rec": 1, "deb": 2, "acc": 3, "con": 4, "vw": 5, "uni": 6}.get(_cat, 4),
                         1 if _gold else 0])
        return _out
    _SCENSK[_sk_name] = {"learn": _sklist(_ss.get("learn")), "grant": _sklist(_ss.get("grant")),
                         "link": {_lk.get("uma"): _sklist([x for x in (_lk.get("white"), _lk.get("gold")) if x])
                                  for _lk in (_ss.get("link") or []) if _lk.get("uma")}}

# 技能名 → 官方圖標 id（GameTora iconid），供技能晶片與排行掛圖標用
from umalib import skill_icon as _SKI
_SKIC = {}
for _n, _v in SKMAP.items():
    _ic = _v.get("iconid")
    if _ic:
        _SKIC[_n] = str(_ic)
for _sc_v in _SCENSK.values():
    for _grp in (_sc_v.get("learn") or [], _sc_v.get("grant") or []):
        for _it in _grp:
            _nm = _it[0] if isinstance(_it, (list, tuple)) else _it
            _ic = _SKI.icon_of(_nm)
            if _ic and _nm not in _SKIC:
                _SKIC[_nm] = _ic
    for _pair in (_sc_v.get("link") or {}).values():
        for _it in _pair:
            _nm = _it[0] if isinstance(_it, (list, tuple)) else _it
            _ic = _SKI.icon_of(_nm)
            if _ic and _nm not in _SKIC:
                _SKIC[_nm] = _ic
# 三個前端全域一次注入。頁面腳本包在 IIFE 裡，achieve() 讀的是 window.ACHBEST，
# 所以必須在 var ACH 之前掛到 window；用正則匹配，不依賴縮進（曾因縮進變了就整段沒注入，
# 導致分母為 null、所有卡組都顯示 100%）。
import re as _re
_INJ = ("window.ACHBEST=%s;window.SCENSK=%s;window.SKIC=%s;"
        % (_BMJS, json.dumps(_SCENSK, ensure_ascii=False), json.dumps(_SKIC, ensure_ascii=False)))
SIM_JS, _n_inj = _re.subn(r'var ACH=\{', _INJ + 'var ACH={', SIM_JS, count=1)
print("[ach] inject globals:", _n_inj, "ACHBEST=", _BMJS)
_T("inject-globals")
_T("pre-SIMDATA")
SIM_DATA, SIM_COLD = _sim_assets.payload(globals())
_T("post-SIMDATA")

# 關鍵凸表：全量（含 SR／R，自有卡也要用），供 _serve 的觸發判斷讀取
try:
    _kcmap = {}
    for _s in sup:
        _mx = int(_s.get("max_level") or 50)
        _base = max(0, _mx - 20)      # R 20／SR 25／SSR 30 起，每凸 +5，封頂滿級
        _lv5 = [min(_base + 5 * _i, _mx) for _i in range(5)]
        _sc = []
        for _lv in _lv5:
            try:
                _sc.append(_score_bonus(_bonus_at_lv(_s, _lv)))
            except Exception:
                _sc.append(0.0)
        _ds = [round(_sc[_i + 1] - _sc[_i], 2) for _i in range(4)]
        _best = max(_ds) if _ds else 0
        _kcmap[(_s.get("name") or "") + "|" + (_s.get("title") or "")] = (_ds.index(_best) + 1) if _best > 0 else -1
    json.dump(_kcmap, open(os.path.join(BASE, "_kc.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=0)
    _T("kc-dump %d" % len(_kcmap))
except Exception as _e:
    print("kc dump skipped:", _e)

ADD_CSS = """
.addbtn{display:block;width:100%;margin:14px 0 4px;padding:13px 16px;border-radius:12px;
  background:linear-gradient(180deg,#31465e,#1f2c3b);border:1px solid #55708c;
  color:#ffe6b0;font-size:14.5px;font-weight:600;cursor:pointer;letter-spacing:2px;
  box-shadow:0 3px 12px rgba(0,0,0,.4),inset 0 1px 0 rgba(255,255,255,.08)}
.addbtn:hover{background:linear-gradient(180deg,#3d5877,#26364a);border-color:#8fb0d0;color:#fff3cf}
.addbtn:active{transform:translateY(1px)}
.addmask{position:fixed;inset:0;background:rgba(6,9,13,.72);z-index:900;display:flex;
  align-items:center;justify-content:center;padding:20px}
.addbox{width:min(860px,96vw);max-height:86vh;display:flex;flex-direction:column;
  background:#161d26;border:1px solid #38455a;border-radius:14px;overflow:hidden;
  box-shadow:0 24px 60px rgba(0,0,0,.6)}
.addhd{display:flex;align-items:baseline;gap:10px;padding:14px 18px;border-bottom:1px solid #2c3746;
  font-size:16px;color:#ffe6b0;letter-spacing:1px}
.addsub{font-size:11.5px;color:#8296ad;letter-spacing:0}
.addtools{display:flex;gap:8px;padding:10px 18px;border-bottom:1px solid #2c3746;flex-wrap:wrap}
.addtools input{flex:1;min-width:180px;background:#0f141b;border:1px solid #33404f;border-radius:8px;
  color:#dfe8f3;padding:6px 10px;font-size:13px;outline:none}
.addtools input:focus{border-color:#6f8aa8}
.addtools button{background:#1d2632;border:1px solid #3a4757;color:#cfe0f2;border-radius:8px;
  padding:6px 10px;font-size:12px;cursor:pointer}
.addtools button:hover{border-color:#8fb0d0;color:#ffe6b0}
.addlist{overflow:auto;padding:6px 10px;flex:1}
.addrow{display:flex;align-items:center;gap:9px;padding:7px 9px;border-radius:8px;cursor:pointer}
.addrow:hover{background:#1e2836}
.addrow input{width:15px;height:15px;accent-color:#e8c377}
.addrow img{width:34px;height:45px;border-radius:5px;object-fit:cover;background:#0c0e13;flex:0 0 auto}
.addrow b{font-size:13.5px;color:#eaf1f8;font-weight:600;white-space:nowrap}
.addrow span{font-size:12px;color:#9db0c6;flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.addrow i{font-size:11px;color:#7f92a8;font-style:normal;white-space:nowrap}
.addfoot{display:flex;align-items:center;gap:12px;padding:12px 18px;border-top:1px solid #2c3746}
.addfoot .st{flex:1;font-size:12px;color:#9db0c6}
.addfoot .go{background:#2f4a63;border:1px solid #6f93b5;color:#ffe6b0;border-radius:9px;
  padding:8px 18px;font-size:13px;cursor:pointer;letter-spacing:1px}
.addfoot .go:disabled{opacity:.45;cursor:default}
.addfoot .cl{background:none;border:1px solid #3a4757;color:#a8bacd;border-radius:9px;
  padding:8px 14px;font-size:13px;cursor:pointer}
"""

ADD_JS = r"""
(function(){
  var API='http://127.0.0.1:8472';
  var btn=document.getElementById('addHorseBtn');
  if(!btn)return;
  var mask=null, rows=[], sel={}, q='';
  function el(t,c,x){var d=document.createElement(t);if(c)d.className=c;if(x!=null)d.textContent=x;return d;}
  function close(){ if(mask){ mask.remove(); mask=null; } }
  function status(txt){ var s=document.querySelector('.addfoot .st'); if(s)s.textContent=txt; }
  function render(){
    var list=mask.querySelector('.addlist'); list.innerHTML='';
    var n=0;
    rows.forEach(function(it){
      var hay=[it.name||'', it.title||''];
      if(!window.__HITS2(q, hay)) return;
      n++;
      var lab=el('label','addrow');
      var cb=el('input'); cb.type='checkbox'; cb.value=it.id; cb.checked=!!sel[it.id];
      cb.onchange=function(){ if(cb.checked)sel[it.id]=1; else delete sel[it.id]; upd(); };
      lab.appendChild(cb);
      var im=el('img'); im.src='uma_assets/'+(it.id||'')+'.png'; im.alt='';
      im.onerror=function(){ this.style.visibility='hidden'; };
      lab.appendChild(im);
      lab.appendChild(el('b',null,it.name||''));
      lab.appendChild(el('span',null,it.title||''));
      lab.appendChild(el('i',null,(it.rarity?('★'+it.rarity):'')+(it.release?(' · '+it.release):'')));
      list.appendChild(lab);
    });
    if(!n) list.appendChild(el('div','addrow','沒有符合的項目'));
    upd();
  }
  function upd(){
    var k=Object.keys(sel).length;
    var go=mask.querySelector('.go');
    go.disabled=!k;
    go.textContent='加入'+(k?('（'+k+'）'):'');
  }
  function submit(){
    var ids=Object.keys(sel).map(function(x){return parseInt(x,10);});
    if(!ids.length)return;
    var go=mask.querySelector('.go'); go.disabled=true;
    status('寫入中…');
    fetch(API+'/api/add-horses',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({ids:ids})})
      .then(function(r){return r.json();})
      .then(function(j){
        if(!j.ok){ status('失敗：'+(j.err||'')); go.disabled=false; return; }
        if(!j.count){ status('這些已經在庫裡了'); go.disabled=false; return; }
        status('已加入 '+j.count+' 匹，正在重建（約 20 秒）…');
        go.style.display='none';
        poll(0);
      })
      .catch(function(e){ status('連不上本地服務：'+e.message); go.disabled=false; });
  }
  function poll(n){
    if(n>90){ status('重建時間偏長，請稍後手動刷新頁面'); return; }
    fetch(API+'/api/build-status',{cache:'no-store'}).then(function(r){return r.json();}).then(function(j){
      if(j&&j.done){ status('重建完成，刷新頁面即可看到新馬娘'); return; }
      setTimeout(function(){ poll(n+1); },5000);
    }).catch(function(){ setTimeout(function(){ poll(n+1); },5000); });
  }
  function open(){
    close();
    mask=el('div','addmask');
    var box=el('div','addbox');
    var hd=el('div','addhd','新增馬娘');
    hd.appendChild(el('span','addsub','取自總馬娘庫，只列還沒加入自有庫的'));
    box.appendChild(hd);
    var tools=el('div','addtools');
    var inp=el('input'); inp.placeholder='搜尋名稱或卡名…';
    inp.oninput=function(){ q=inp.value.trim(); render(); };
    tools.appendChild(inp);
    var all=el('button',null,'全選目前結果');
    all.onclick=function(){ rows.forEach(function(it){ if(window.__HITS2(q,[it.name||'',it.title||''])) sel[it.id]=1; }); render(); };
    tools.appendChild(all);
    var none=el('button',null,'清空選擇');
    none.onclick=function(){ sel={}; render(); };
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
    fetch(API+'/api/catalog?kind=horse',{cache:'no-store'})
      .then(function(r){return r.json();})
      .then(function(j){
        if(!j.ok){ status('讀取失敗：'+(j.err||'')); return; }
        rows=j.items||[];
        status('共 '+rows.length+' 匹可加入');
        render();
      })
      .catch(function(e){ status('連不上本地服務：'+e.message); });
  }
  btn.addEventListener('click',open);
})();
"""

_T("pre-replace")
_ICON_DIR = os.path.join(BASE, "gametora_data", "icons")
_ICON_CSS = "".join(
    '[data-ic="%s"]{--ic:url("gametora_data/icons/%s.png")}' % (f[:-4], f[:-4])
    for f in sorted(os.listdir(_ICON_DIR)) if f.endswith(".png")) if os.path.isdir(_ICON_DIR) else ""
doc = doc.replace("%ICON_CSS%", _ICON_CSS)
doc = doc.replace("{{SIMCSS}}", "/*SIMCSS-START*/" + SIM_CSS + "/*SIMCSS-END*/").replace("{{SIMMARKUP}}", "<!--SIMMODAL-START-->" + SIM_MODAL + "<!--SIMMODAL-END-->").replace("{{SIMDATA}}", SIM_DATA).replace("{{SIMCOLD}}", SIM_COLD).replace("{{SIMJS}}", "/*SIMJS-START*/" + SIM_JS + "/*SIMJS-END*/").replace("{{AWJS}}", AW_JS).replace("{{ADDJS}}", "")
_T("post-replace1")

doc = doc.replace("{{COUNT}}", str(len(ALL))).replace("{{NAV}}", "\n".join(nav)).replace("{{SECTIONS}}", "\n".join(sections)).replace("{{POS_CSS}}", POS_CSS).replace("{{SEARCHJS}}", _search.js())
_T("post-sections")

out = os.path.join(BASE, "配卡百科.html")
# 全日台服繁中：把日文片假名中点 U+30FB 统一换成中文间隔号 U+00B7
doc = doc.replace("\u30fb", "\u00b7")
from umalib import skill_style as _skill_style
from umalib import ui as _ui
doc = _skill_style.apply(doc)
_T("skill-style")
doc = _ui.apply(doc)
_T("ui-apply")
open(out, "w", encoding="utf-8").write(doc)
_T("written")

# 補齊支援卡封面（只抓缺的；下載走 GameTora 適配器）
cdir = os.path.join(BASE, "uma_assets", "supports")
os.makedirs(cdir, exist_ok=True)
_T("pre-covers")
dl_ok = dl_skip = dl_fail = 0
for cid in sorted(need_ids):
    f = os.path.join(cdir, "%s.png" % cid)
    if os.path.exists(f) and os.path.getsize(f) > 5000:
        dl_skip += 1
        continue
    data = gametora.fetch_support_cover(cid, timeout=30, min_size=5000)
    if data:
        open(f, "wb").write(data)
        dl_ok += 1
    else:
        dl_fail += 1

print("written", out, len(doc), "bytes; horses", len(ALL), "need_ids", len(need_ids),
      "covers new/skip/fail", dl_ok, dl_skip, dl_fail)

# 存回搜尋結果快取（只留本次指紋的資料）
try:
    _old = {}
    if os.path.exists(_DECK_CACHE_PATH):
        try:
            _oj = json.load(open(_DECK_CACHE_PATH, encoding="utf-8"))
            if _oj.get("sig") == _DECK_SIG:
                _old = _oj.get("d") or {}
        except Exception:
            _old = {}
    _old.update(_DECK_CACHE)
    json.dump({"sig": _DECK_SIG, "d": _old}, open(_DECK_CACHE_PATH, "w", encoding="utf-8"),
              ensure_ascii=False)
except Exception as _e:
    print("[CACHE] 寫入失敗：%s" % _e)


