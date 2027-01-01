# -*- coding: utf-8 -*-
# [手機端共用] 手機端下一版直接 import／內聯，不另寫一份；改這裡要同步手機版。
"""技能標籤配色與分類的唯一真源。

資料檔：技能配色.json（同目錄）
生成器寫出 html 前呼叫：
    from . import skill_style as _skill_style
    out = _skill_style.apply(out)      # 內聯注入，html 保持自包含
分類（與原三份 skill_cat 行為一致）：
    cat, gold = _skill_style.cat_of(skill_dict)
    cat, gold = _skill_style.cat_of_fields(name, desc, rarity, iconid)
"""

import json
import os
import re

from .paths import BASE
CFG_PATH = os.path.join(BASE, "技能配色.json")

# 技能底色 = 遊戲內效果類型（不是稀有度）；稀有度另用右上角金星表示
CON_KEYS = ("場地", "賽場", "晴天", "陰天", "雨天", "下雪", "雪", "沙浴", "賽馬娘",
            "閘位", "內側", "外側", "彎道", "直線", "上坡", "下坡", "坡", "距離",
            "檔位", "腳質", "跑法", "季節", "天氣")
DEB_KEYS = ("焦躁", "遲疑", "奪取", "變得不擅長", "牽制", "干擾", "束縛", "使盡", "下降", "妨害")

_cache = None


def load():
    """讀入配色配置（帶快取）。"""
    global _cache
    if _cache is None:
        with open(CFG_PATH, encoding="utf-8") as f:
            _cache = json.load(f)
    return _cache


def rules(prefix=".skl"):
    """回傳 .skl.c-*、圖標前綴與 .skl.gold::after 的 CSS 規則字串。"""
    cfg = load()
    out = []
    # 圖標前綴：13px 官方圖標貼在晶片左側，晶片左內距留出位置
    out.append("%s{position:relative;padding-left:20px}" % prefix)
    out.append('%s::before{content:"";position:absolute;left:2px;top:50%%;width:13px;height:13px;'
               "margin-top:-6.5px;background:var(--ic,none) center/contain no-repeat}" % prefix)
    for k in cfg["order"]:
        t = cfg["types"][k]
        s = "%s.c-%s{background:%s;color:%s" % (prefix, k, t["bg"], t["fg"])
        if t.get("border"):
            s += ";border-color:%s" % t["border"]
        out.append(s + "}")
    g = cfg["gold"]
    out.append('%s.gold::after{content:"%s";position:absolute;%s;font-size:%s;color:%s;'
               "text-shadow:0 0 3px #000,0 0 2px #000}"
               % (prefix, g["star"], g["pos"], g["size"], g["color"]))
    return "\n".join(out)


def legend(cls="sklegend", label="技能配色"):
    """回傳圖例區塊 HTML，標籤文字同樣來自配色配置。"""
    cfg = load()
    parts = ['<div class="%s"><span class="lb">%s</span>' % (cls, label)]
    for k in cfg["order"]:
        t = cfg["types"][k]
        parts.append('<span class="skl c-%s">%s</span>' % (k, t["label"]))
    parts.append('<span class="skl c-acc gold">金技能</span></div>')
    return "".join(parts)


_CHIP_RE = re.compile(r'<span class="((?:skl|sk)(?: [^"]*)?)"([^>]*)>([^<]+)</span>')
_ICON_RULE_CACHE = {}


def icon_rules(rel_dir="gametora_data/icons"):
    """[data-ic="xxxxx"]{--ic:url(...)} 規則；檔名清單來自 gametora_data/icons。"""
    key = rel_dir
    if key in _ICON_RULE_CACHE:
        return _ICON_RULE_CACHE[key]
    d = os.path.join(BASE, rel_dir.replace("/", os.sep))
    if not os.path.isdir(d):
        _ICON_RULE_CACHE[key] = ""
        return ""
    out = "".join('[data-ic="%s"]{--ic:url("%s/%s.png")}' % (f[:-4], rel_dir, f[:-4])
                  for f in sorted(os.listdir(d)) if f.endswith(".png"))
    _ICON_RULE_CACHE[key] = out
    return out


def attach_icons(html):
    """給所有技能晶片補 data-ic（官方圖標 id）。固有（c-uni）與「進化」不加。"""
    from .skill_icon import icon_of

    def rep(m):
        cls, attrs, name = m.group(1), m.group(2), m.group(3)
        if "data-ic" in attrs or "c-uni" in cls or "evo" in cls:
            return m.group(0)
        ic = icon_of(name.strip())
        if not ic:
            return m.group(0)
        return '<span class="%s"%s data-ic="%s">%s</span>' % (cls, attrs, ic, name)

    return _CHIP_RE.sub(rep, html)


def apply(html, prefix=".skl"):
    """刪掉頁內舊的配色定義，插入共用的 <style id="skill-color">，可重複執行不累積。"""
    html = re.sub(r'<style id="skill-color">[\s\S]*?</style>\n?', "", html)
    # 只清行首為 .skl 的獨立規則，避免誤刪 .cmeta .skl.c-uni 這類複合選擇器
    html = re.sub(r"^[ \t]*\.skl\.c-[a-z]+\{[^}]*\}\n?", "", html, flags=re.M)
    html = re.sub(r"^[ \t]*\.skl\.gold::after\{[^}]*\}\n?", "", html, flags=re.M)
    html = attach_icons(html)
    i = html.find("</head>")
    if i < 0:
        return html
    block = '<style id="skill-color">\n%s\n%s\n</style>\n' % (rules(prefix), icon_rules())
    return html[:i] + block + html[i:]


def cat_of(s, uni=False):
    """技能 dict → (類型 class, 是否金技能)。uni=True 表示固有技能，固定走彩虹色。"""
    if uni:
        return "uni", False  # 固有技能走彩虹底，不另加金星（彩虹已代表稀有度）
    if not s:
        return "spd", False
    return cat_of_fields(s.get("name") or "", s.get("desc") or "",
                         s.get("rarity") or 0, s.get("iconid"),
                         effects=_effects_of(s))


def _effects_of(s):
    """把 condition_groups 攤平成 [(type, value), ...]。"""
    out = []
    for g in (s.get("condition_groups") or []):
        for e in (g.get("effects") or []):
            try:
                out.append((int(e.get("type")), float(e.get("value") or 0)))
            except Exception:
                pass
    return out


# 效果類型 → (類型 class, 權重)。權重把不同量綱拉到可比較的尺度：
# 速度 2500 與回復 550 是同一級的技能，所以回復乘 8。
EFF_MAP = {
    27: ("spd", 1.0),   # 目標速度
    22: ("spd", 0.6),   # 向前邁進
    31: ("acc", 1.0),   # 加速度
    9:  ("rec", 8.0),   # 持久力回復
    8:  ("vw", 1.0),    # 視野
    21: ("deb", 1.2),   # 對手的負向效果
}
STAT_TYPES = (1, 2, 3, 4, 5, 32, 33, 28, 35, 10, 13, 14, 6, 29, 41, 48, 49, 50, 37, 42)


def _cat_by_effect(effs):
    """按效果量挑主類型；回 None 表示判不出來。"""
    score = {}
    for t, v in effs:
        m = EFF_MAP.get(t)
        if m:
            cat, w = m
            score[cat] = score.get(cat, 0.0) + abs(v) * w
    if score:
        cat = max(score.items(), key=lambda kv: kv[1])[0]
        return cat
    if any(t in STAT_TYPES for t, _ in effs):
        return "con"
    return None


def _cat_by_icon(ic, nm, desc):
    """用官方 iconid 的圖示編碼後備判定（沒有 condition_groups 時才走這裡）。"""
    if len(ic) != 5:
        return None
    head, glyph, tier = ic[0], ic[3], ic[4]
    if head == "3":
        return "deb"
    if head == "1":
        return "con"
    if tier in ("4", "5"):
        return "deb"
    # 5 取位、6 出閘在遊戲裡是橙底普通技能，不可歸條件（否則晶片變綠、和官方圖標打架）
    return {"1": "spd", "2": "rec", "3": "con", "4": "acc",
            "5": "spd", "6": "spd", "9": "vw"}.get(glyph)


def cat_of_fields(nm, desc, rarity, iconid=None, effects=None):
    """欄位版分類：綠／紅底先看 iconid 首位，其餘按效果量判主類型，最後才退回關鍵詞。"""
    gold = (rarity or 0) >= 2
    ic = str(iconid or "")
    if len(ic) == 5:
        # 首位 1＝綠（場地／狀況等被動）、3＝紅（妨害），這兩類優先用官方底色，不看效果量
        if ic[0] == "1":
            return "con", gold
        if ic[0] == "3":
            return "deb", gold
    if effects:
        cat = _cat_by_effect(effects)
        if cat:
            # 橙底（iconid 首位 2）不可能同時是綠「條件」：純屬性／被動折算出來的話，
            # 改看圖示編碼，否則晶片顏色會和官方圖標打架（如「集中力」「取位天賦」）
            if cat == "con" and len(ic) == 5 and ic[0] == "2":
                alt = _cat_by_icon(ic, nm, desc)
                if alt and alt != "con":
                    cat = alt
            return cat, gold
    cat = _cat_by_icon(ic, nm, desc)
    if cat:
        return cat, gold
    if any(k in desc for k in DEB_KEYS) or any(k in nm for k in ("焦躁", "牽制", "干擾", "吞噬者", "使盡")):
        return "deb", gold
    if "回復" in desc or "回復" in nm or "不易疲倦" in desc:
        return "rec", gold
    if "加速" in desc or "加速" in nm:
        return "acc", gold
    if "視野" in desc or "觀察" in desc or nm in ("鷹眼", "觀察情勢", "解讀力"):
        return "vw", gold
    if any(k in nm for k in CON_KEYS) or "賽場" in desc or "場地狀態" in desc:
        return "con", gold
    return "spd", gold


def label_of(cat):
    """類型 class（spd/acc/rec/con/deb/vw/uni）→ 中文類型名。"""
    t = (load().get("types") or {}).get(cat or "")
    return (t or {}).get("label") or ""
