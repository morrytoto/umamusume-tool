# -*- coding: utf-8 -*-
"""組件層：技能 chip、覺醒 chip、靈感優先級等小元件。只吐 HTML 片段，不碰資料與組裝。"""
from . import skill_style as _skill_style
from .deck_io import *
from .skill_icon import icon_of

def esc(s):
    s = "" if s is None else str(s)
    return s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;")


def cat_cn(cat):
    """類型 class → 中文類型名（供技能浮層顯示「技能名（類型）」）。"""
    return _skill_style.label_of(cat)


def _navpill(cls, label, val):
    v = val if val in ("S", "A", "B", "C", "D", "E", "F", "G") else "C"
    bcls = " pb" if v == "B" else ""
    return "<span class='pl %s%s'>%s<b class='rk g%s'>%s</b></span>" % (
        cls, bcls, esc(label), v, esc(val))


def nav_item(r):
    """左列單匹馬娘的連結（r 來自 _deck_io.nav_row）。"""
    drow = "".join(_navpill("pl-d", l, v) for l, v in r["pd"])
    srow = "".join(_navpill("pl-s", l, v) for l, v in r["ps"])
    grow = "".join(_navpill("pl-g", l, v) for l, v in r["pg"])
    return ("<a href='#%s' class='navitem' data-dist='%s' data-style='%s' data-grd='%s'"
            " data-name='%s' data-aw='%s'>"
            "<img src='uma_assets/%s.png' loading='lazy'><span>"
            "<b>%s</b><em class='awk a%s'>覺醒 Lv%s/5</em>"
            "<span class='pills'><span class='plrow'>%s</span><span class='plrow'>%s</span>"
            "<span class='plrow'>%s</span></span>"
            "</span></a>") % (
        esc(r["sid"]), esc("|".join(r["dist"])), esc("|".join(r["style"])),
        esc("|".join(r["grd"])), esc(r["name"]), r["aw"],
        esc(r["card_id"]), esc(r["name"]), r["aw"], r["aw"], drow, srow, grow)


def nav_html(rows=None):
    rows = rows if rows is not None else nav_rows()
    return "\n".join(nav_item(r) for r in rows)


def skill_chips(text, uni=False):
    t = (text or "").strip()
    if not t:
        return ""
    if t == "無支援靈感技能":
        return '<span class="noskill">無支援靈感技能</span>'
    out = []
    parts = [t] if t in SKMAP else re.split(r"[／/、]", t)
    for raw in parts:
        nm = raw.strip()
        if not nm:
            continue
        s = SKMAP.get(nm) or SKMAP.get(nm.rstrip("○◎×"))
        cat, gold = skill_cat(s, uni=uni)
        _ic = "" if uni else (icon_of(nm) or "")
        _ia = ' data-ic="%s"' % _ic if _ic else ""
        out.append('<span class="skl c-%s%s"%s data-t="%s" data-desc="%s">%s</span>'
                   % (cat, " gold" if gold else "", _ia, cat_cn(cat), esc((s or {}).get("desc", "")), nm))
    return "".join(out)


def awaken_chips(h):
    """覺醒技能 chips：標 Lv，未解鎖置灰並註明。"""
    lv = int(h.get("awaken_lv") or 0)
    out = []
    for l, n in sorted(awaken_map(h).items()):
        lock = "" if l <= lv else " lock"
        tip = ("覺醒 Lv%d 解鎖" % l) if l <= lv else ("覺醒 Lv%d 解鎖（目前 Lv%d，未解鎖）" % (l, lv))
        chip = skill_chips(n)
        if l > lv:
            chip = chip.replace('class="skl', 'class="skl lock', 1)
        out.append('<span class="awkc%s" title="%s"><b class="alv">Lv%d</b>%s</span>'
                   % (lock, esc(tip), l, chip))
    return "".join(out) or "—"


CLS_W = {"rec": 4, "acc": 3, "spd": 2, "vw": 1, "con": 0, "deb": -1}
BAD = ("C", "D", "E", "F", "G")


def hint_prio(h, dl, sl, apt, aw):
    """靈感優先順序：初期技能＋已解鎖覺醒技能，按 Lv5 可省 SP 排序"""
    aw = int(aw if aw is not None else 1)
    cand = [(n, 0) for n in (h.get("skills_innate") or [])]
    for _lv, n in sorted(awaken_map(h).items()):
        cand.append((n, _lv))
    rows = []
    for i, (nm, need) in enumerate(cand):
        s = SKMAP.get(nm) or SKMAP.get(nm.rstrip("○◎×")) or {}
        cost = s.get("cost")
        save = int(cost) // 2 if isinstance(cost, (int, float)) else 0
        desc = s.get("desc") or ""
        cat, gold = skill_cat(s)
        compat = (sum(2 for d in dl if d and d in desc)
                  + sum(2 for x in sl if x and x in desc)
                  + (1 if "作戰" in desc else 0))
        for d in ("短距離", "一哩", "中距離", "長距離"):
            if d in desc and d not in dl and apt.get(d, "-") in BAD:
                compat -= 1
        for x in ("領頭", "前列", "居中", "後追"):
            if x in desc and x not in sl and apt.get(x, "-") in BAD:
                compat -= 1
        locked = bool(need and need > aw)
        rows.append((1 if locked else 0, -save, -compat, -CLS_W.get(cat, 2), i,
                     nm, save, locked, need, cat, gold, desc))
    rows.sort()
    if not rows:
        return '<span class="noskill">無可學技能</span>'
    out = []
    for k, r in enumerate(rows):
        _, _, _, _, _, nm, save, locked, need, cat, gold, desc = r
        catc = cat
        sv = '<i class="sv" title="靈感 Lv5 可省 %d SP">省%d</i>' % (save, save) if save else ""
        lk = '<i class="lk">覺醒Lv%d</i>' % need if locked else ""
        _ic = icon_of(nm) or ""
        _ia = ' data-ic="%s"' % _ic if _ic else ""
        out.append('<span class="hp%s"><b class="pn">%d</b><span class="skl c-%s%s%s"%s'
                   ' data-t="%s" data-desc="%s">%s%s%s</span></span>'
                   % (" lk" if locked else (" top" if k == 0 else ""), k + 1, catc,
                      " gold" if gold else "", " lock" if locked else "", _ia,
                      cat_cn(catc), esc(desc), esc(nm), sv, lk))
    return '<div class="hprio">%s</div>' % "".join(out)
