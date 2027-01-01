# -*- coding: utf-8 -*-
"""自有馬娘庫總覽生成器：馬娘庫.json → 自有馬娘庫.html

- 查閱：適性、五★面板、成長率、固有／覺醒／初期技能（含效果說明）
- 修改：覺醒等級直接寫回 馬娘庫.json（POST /api/set-awaken，與配卡百科同一支 API）
- 篩選：場地／距離／腳質／覺醒／關鍵詞
- 術語：全檔台服繁中（速度／持久力／力量／意志力／智力；領頭／前列／居中／後追）
"""
import json, os, html as H
from umalib import skill_style as _skill_style
from umalib import search as _search

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "自有馬娘庫.html")

DB = json.load(open(os.path.join(BASE, "馬娘庫.json"), encoding="utf-8"))
HS = DB["horses"]
try:  # 位置傾向：優先用庫裡的 tendency（由傾向生成器寫入），否則回退 _tendency.json
    TEND_FALLBACK = json.load(open(os.path.join(BASE, "_tendency.json"), encoding="utf-8"))
except Exception:
    TEND_FALLBACK = {}
SKILLS = {s.get("name"): s for s in json.load(
    open(os.path.join(BASE, "gametora_data", "skills.json"), encoding="utf-8"))}
CHARS = {c.get("card_id"): c for c in json.load(
    open(os.path.join(BASE, "gametora_data", "characters.json"), encoding="utf-8"))
    if c.get("card_id")}

ATTRS = ["速度", "持久力", "力量", "意志力", "智力"]
APT_TOP = ["草地", "沙地"]
APT_DIST = ["短距離", "一哩", "中距離", "長距離"]
APT_STYLE = ["領頭", "前列", "居中", "後追"]
GR = {"S": 5, "A": 4, "B": 3, "C": 2, "D": 1, "E": 0, "F": -1, "G": -1}


def esc(s):
    return H.escape("" if s is None else str(s), quote=True)


def gcls(v):
    v = v or "C"
    return "g" + v.lower() if v in "SABCDEFG" else "gc"


def skill_chip(name, locked=False, uni=False, awlv=None):
    s = SKILLS.get(name) or SKILLS.get((name or "").rstrip("○◎×")) or {}
    desc = s.get("desc") or "（無效果說明）"
    cat, gold = _skill_style.cat_of(s, uni=uni)
    cls = "sk c-%s%s%s" % (cat, " gold" if gold else "", " lock" if locked else "")
    a = ' data-awl="%d"' % awlv if awlv else ""      # 覺醒解鎖等級，供前端改 Lv 後即時刷新鎖定態
    return ('<span class="%s"%s data-t="%s" data-desc="%s">%s</span>'
            % (cls, a, _skill_style.label_of(cat), esc(desc), esc(name)))


def apt_row(keys, apt, lname=""):
    out = []
    if lname:
        out.append('<span class="aplb">%s</span>' % esc(lname))
    for k in keys:
        v = apt.get(k) or "-"
        lb = {"短距離": "短", "一哩": "一哩", "中距離": "中", "長距離": "長"}.get(k, k[:2])
        out.append('<span class="apt %s"><i>%s</i><b>%s</b></span>' % (gcls(v), esc(lb), esc(v)))
    return "".join(out)


def stat_at(base, s5, sb, star):
    """以「初始星級面板」與「★5 面板」兩點等比插值出當前面板。"""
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


def base_stats_of(h):
    c = CHARS.get(h.get("card_id")) or {}
    b = c.get("base_stats") or {}
    s5 = h.get("stats_5star") or {}
    return {k: (b.get(k) or s5.get(k) or 0) for k in ATTRS}


def stat_row(st5, base, sb=1, star=5, card_id=None):
    out = []
    piecewise = None
    if card_id is not None:
        try:
            from umalib.deck_io import stat_at_id
            piecewise = stat_at_id(card_id, star)
        except Exception:
            piecewise = None
    for k in ATTRS:
        v = piecewise[k] if piecewise else stat_at(base.get(k), st5.get(k), sb, star)
        pct = max(4, min(100, round(v / 130.0 * 100)))
        out.append('<div class="st"><i>%s</i><b>%d</b><span class="sbar"><u style="width:%d%%"></u></span></div>'
                   % (esc(k), v, pct))
    return "".join(out)


def growth_row(g):
    """成長率：與上方五維同為 5 欄，逐列對齊，顏色取對應屬性色。"""
    out = []
    for k in ATTRS:
        v = int(g.get(k) or 0)
        cls = {"速度": "gs", "持久力": "gt", "力量": "gp", "意志力": "gg", "智力": "gw2"}[k]
        out.append('<span class="gw %s" title="%s 成長率 %s">%s</span>'
                   % (cls, esc(k), ("+%d%%" % v) if v else "無", ("+%d%%" % v) if v else "—"))
    return "".join(out)


def tend_row(h):
    """位置傾向（非官方推測標籤）：先讀庫內 tendency，回退 _tendency.json。"""
    t = h.get("tendency")
    if not t:
        t = TEND_FALLBACK.get(str(h.get("card_id") or ""))
        if not t:
            for v in TEND_FALLBACK.values():
                if v.get("name") == h.get("name"):
                    t = v
                    break
    if not t:
        return ""
    tag = t.get("tag") or "均衡"
    cls = {"偏前": "tq", "偏後": "th", "中段": "tm"}.get(tag, "te")
    why = ('依「%s」：%s' % (t.get("src"), t.get("why"))) if t.get("src") else (t.get("why") or "")
    return ('<div class="tend" title="非官方推測：依固有／覺醒／初期技能描述推定，僅供個人參考">'
            '<em>位置傾向</em><b class="ttag %s">%s</b>'
            '<i class="twhy" title="%s">%s</i><span class="tnote">非官方・僅參考</span></div>'
            % (cls, esc(tag), esc(why), esc(why)))


def card_html(h):
    apt = h.get("aptitude") or {}
    st5 = h.get("stats_5star") or {}
    aw = int(h.get("awaken_lv") or 0)
    awmap = h.get("awaken_skills_lv") or {}
    title = (h.get("title") or "").strip()
    if title.startswith("[") and title.endswith("]"):
        title = title[1:-1]

    aw_sk = []
    for lv in sorted(awmap, key=lambda x: int(x)):
        nm = awmap[lv]
        aw_sk.append(skill_chip(nm, locked=int(lv) > aw, awlv=int(lv)))
    if not aw_sk:
        aw_sk.append('<span class="nosk">無覺醒技能</span>')

    sb = int(h.get("star_base") or 1)
    sn = int(h.get("star_now") or sb)
    bs = base_stats_of(h)
    uniq = h.get("unique") or []
    if len(uniq) >= 2:  # 一匹只有一個固有；第二筆是同技能的進化版
        evo = SKILLS.get(uniq[1]) or {}
        uni = skill_chip(uniq[0], uni=True) + (
            '<span class="sk evo" data-desc="%s">進化</span>'
            % esc("進化版：%s｜%s" % (uniq[1], evo.get("desc") or "（無效果說明）")))
    else:
        uni = "".join(skill_chip(x, uni=True) for x in uniq) or '<span class="nosk">無</span>'
    inn = "".join(skill_chip(x) for x in (h.get("skills_innate") or [])) or '<span class="nosk">無</span>'

    aptjson = json.dumps({k: (apt.get(k) or "-") for k in APT_TOP + APT_DIST + APT_STYLE},
                         ensure_ascii=False)

    return """
<article class="hcard" data-name="%(name)s" data-full="%(full)s"
         data-apt='%(aptjson)s' data-aw="%(aw)s">
  <div class="hd">
    <img class="face" src="uma_assets/%(cid)s.png" alt="%(name)s" loading="lazy">
    <div class="who">
      <div class="nm">%(name)s<button class="starbtn" data-full="%(full)s" data-star="%(sn)d" data-base="%(sb)d" title="點擊修改才能開花星級">★%(sn)d</button></div>
      <div class="tt">%(title)s</div>
      <div class="scene">%(scene)s</div>
    </div>
    <div class="awcol">
      <button class="awbtn a%(aw)s" data-full="%(full)s" data-lv="%(aw)s" title="點擊修改覺醒等級">覺醒 Lv%(aw)s/5</button>
      <a class="deckbtn" href="配卡百科.html#uma_%(cid)s" title="到配卡百科模擬配卡">模擬配卡</a>
    </div>
  </div>
  <div class="apts">
    <div class="apline">%(apt_top)s</div>
    <div class="apline">%(apt_dist)s</div>
    <div class="apline">%(apt_style)s</div>
  </div>
  %(tend)s
  <div class="stats" data-base='%(bsjson)s' data-s5='%(s5json)s' data-sb="%(sb)d" data-star="%(sn)d">%(stats)s</div>
  <div class="grow">%(growth)s</div>
  <div class="sks">
    <div class="skl"><em>固有</em><span class="cs">%(uni)s</span></div>
    <div class="skl"><em>覺醒</em><span class="cs">%(awsk)s</span></div>
    <div class="skl"><em>初期</em><span class="cs">%(inn)s</span></div>
  </div>
</article>""" % {
        "name": esc(h.get("name")), "full": esc(h.get("full_name")),
        "cid": esc(h.get("card_id")), "sn": sn, "sb": sb,
        "title": esc(title), "scene": esc(h.get("scene")),
        "aw": aw,
        "aptjson": esc(aptjson),
        "apt_top": apt_row(APT_TOP, apt, "場地"), "apt_dist": apt_row(APT_DIST, apt, "距離"),
        "apt_style": apt_row(APT_STYLE, apt, "腳質"),
        "bsjson": esc(json.dumps(bs, ensure_ascii=False)),
        "s5json": esc(json.dumps(st5, ensure_ascii=False)),
        "stats": stat_row(st5, bs, sb, sn, h.get("card_id")), "growth": growth_row(h.get("growth") or {}),
        "uni": uni, "awsk": "".join(aw_sk), "inn": inn, "tend": tend_row(h),
    }


CARDS = "\n".join(card_html(h) for h in sorted(
    HS, key=lambda x: (-(x.get("awaken_lv") or 0), str(x.get("card_id")))))

CSS = """
:root{
  --bg:#101218; --panel:#181b23; --panel2:#1e222c; --line:#2b303c;
  --text:#e8eaf0; --muted:#8b93a5; --gold:#e8c46a;
  --speed:#4fc3f7; --stamina:#7cb8ff; --power:#ff9f5a; --guts:#ff7a9c; --wit:#5ad1a5;
}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);
  font-family:"Microsoft JhengHei","PingFang TC","Noto Sans TC",system-ui,sans-serif;
  font-size:14px;line-height:1.6;-webkit-font-smoothing:antialiased}
.wrap{max-width:1560px;margin:0 auto;padding:30px 24px 70px}
header{border-bottom:1px solid var(--line);padding-bottom:18px;margin-bottom:18px}
h1{margin:0 0 6px;font-size:26px;letter-spacing:.5px}
h1 span{color:var(--gold)}
.sub{color:var(--muted);font-size:13px}
.chips{display:flex;flex-wrap:wrap;gap:10px;margin-top:14px}
.chip{background:var(--panel);border:1px solid var(--line);border-radius:9px;padding:7px 13px;font-size:13px}
.chip b{color:var(--gold);font-size:16px;margin-right:4px}

.bar{position:sticky;top:0;z-index:30;background:rgba(16,18,24,.94);
  backdrop-filter:blur(10px);border-bottom:1px solid var(--line);padding:12px 0 10px;margin-bottom:18px}
.frow{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:10px}
.frow:last-child{margin-bottom:0}
.flabel{flex:0 0 auto;min-width:52px;font-size:14px;font-weight:700;color:#e9f0fb;letter-spacing:1.5px;
  border-left:3px solid var(--gold);padding-left:9px;line-height:1.25}
.fb{background:var(--panel);border:1px solid var(--line);color:#c8d0de;border-radius:7px;
  padding:3px 11px;font-size:12.5px;cursor:pointer;font-family:inherit}
.fb:hover{border-color:#46536b;color:#fff}
.fb.on{background:#2b3648;border-color:var(--gold);color:#ffe6b0}
.fb.lv{min-width:27px;padding:3px 0;text-align:center;font-weight:700;font-variant-numeric:tabular-nums}
.fb.lv.on{background:#3a2f16;border-color:#f0d189;color:#ffe6b0;box-shadow:0 0 8px rgba(232,195,119,.28)}
.fsplit{width:1px;height:18px;background:#333c4c;margin:0 3px}
.flvtag{font-size:11.5px;color:#7d879a;letter-spacing:.5px}
/* 值標籤：選中後右側出現等級小徽標，點它循環 −→G→…→A（逐項門檻） */
.fb .vb{display:none;margin-left:6px;padding:0 5px;border-radius:5px;font-style:normal;
  font-size:10.5px;font-weight:700;line-height:15px;background:rgba(232,195,119,.22);
  border:1px solid rgba(232,195,119,.5);color:#ffe6b0;font-variant-numeric:tabular-nums}
.fb.on .vb{display:inline-block}
.fb .vb[data-lv=""]{opacity:.4;border-style:dashed;background:none}
.fsum{font-size:12px;color:#cbb98e;margin-left:2px}
.fsum b{color:#ffe6b0;font-weight:700}
.freset{align-self:stretch;display:inline-flex;align-items:center;justify-content:center;
  min-width:96px;padding:0 22px;background:#221d16;border:1px solid #6b5a34;color:#e8c46a;
  border-radius:8px;font-size:13.5px;font-weight:700;cursor:pointer;font-family:inherit;
  letter-spacing:1px;flex:0 0 auto}
.freset:hover{background:#332a1a;border-color:#a98f52;color:#ffe6b0}
input#fq{flex:0 1 520px;min-width:220px;background:var(--panel);border:1px solid var(--line);border-radius:8px;
  color:var(--text);padding:6px 11px;font-size:13px;outline:none;font-family:inherit}
input#fq:focus{border-color:#5d6f8c}
.fcount{font-size:12.5px;color:var(--muted);margin-left:auto}

.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(392px,1fr));gap:14px}
.hcard{background:var(--panel);border:1px solid var(--line);border-radius:13px;padding:14px 15px 12px;
  display:flex;flex-direction:column;gap:10px}
.hcard:hover{border-color:#3b475c}
.hd{display:flex;gap:12px;align-items:flex-start}
.face{width:66px;height:66px;border-radius:50%;object-fit:cover;background:#0c0e13;flex:0 0 auto;
  border:1px solid #333a49}
.who{flex:1;min-width:0}
.nm{font-size:19px;font-weight:700;letter-spacing:.3px;display:flex;align-items:baseline;gap:7px}
.starbtn{font:inherit;font-size:inherit;color:var(--gold);font-weight:800;background:none;border:0;
  padding:0;margin-left:6px;cursor:pointer;letter-spacing:.5px;white-space:nowrap;line-height:1.1}
.starbtn:hover{color:#fff;text-shadow:0 0 10px rgba(232,195,119,.8)}
.starbtn::after{content:"✎";font-size:11px;margin-left:3px;opacity:.55;vertical-align:2px}
.tt{font-size:12.5px;color:#b9c2d2;margin-top:1px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.scene{font-size:11.5px;color:var(--muted);margin-top:2px}
.awbtn{flex:0 0 auto;border:1px solid #4a4335;background:#2b2618;color:#ffdf9e;border-radius:7px;
  font-size:11.5px;font-weight:700;padding:3px 8px;cursor:pointer;font-family:inherit;letter-spacing:.3px}
.awbtn:hover{background:#3a3320;border-color:#7a6a45}
.awbtn.a5{background:linear-gradient(180deg,#ffeaa6,#dfab44);color:#2a1c00;border-color:#f0d189;
  box-shadow:0 0 9px rgba(232,195,119,.35)}
.awbtn.a0,.awbtn.a1{color:#98a3b2;background:#242a35;border-color:#333c4c}
.awcol{flex:0 0 auto;display:flex;flex-direction:column;gap:5px;align-items:stretch}
.awcol .awbtn{width:100%;box-sizing:border-box;white-space:nowrap;height:21px;padding:0 8px;
  display:flex;align-items:center;justify-content:center}
.deckbtn{display:flex;width:100%;box-sizing:border-box;white-space:nowrap;height:21px;padding:0 8px;
  align-items:center;justify-content:center;text-align:center;
  border:1px solid #2b4a63;background:#152533;color:#8ecbff;border-radius:7px;font-size:11.5px;
  font-weight:700;cursor:pointer;font-family:inherit;letter-spacing:.3px;text-decoration:none}
.deckbtn:hover{background:#1d3446;border-color:#3f7396;color:#c9e8ff}

.apts{display:flex;flex-direction:column;gap:9px;margin-top:3px}
.apline{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.aplb{flex:0 0 32px;width:32px;font-size:10.5px;color:#7f8da1;letter-spacing:.6px;white-space:nowrap}
.tend{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px;margin-top:7px;padding:6px 8px;
  min-height:88px;align-content:flex-start;
  border-radius:7px;background:#161b23;border:1px dashed #2f3846}
.tend em{font-style:normal;font-size:11.5px;color:#7f8da1;flex:0 0 auto}
.tend .ttag{font-size:11.5px;font-weight:800;border-radius:5px;padding:0 7px;line-height:1.65;flex:0 0 auto}
.tend .ttag.tq{color:#2a1d05;background:linear-gradient(135deg,#ffe08a,#e8c377)}
.tend .ttag.th{color:#08192a;background:#6ea8fe}
.tend .ttag.tm{color:#04150e;background:#7ee2a8}
.tend .ttag.te{color:#cfd8e4;background:#3a4452}
.tend .twhy{font-style:normal;font-size:11.5px;color:#8b97a8;line-height:1.55;flex:1 1 120px;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.tend .tnote{font-size:10.5px;color:#6d798a;border:1px solid #2f3846;border-radius:4px;
  padding:0 4px;flex:0 0 auto}
.apt{display:inline-flex;align-items:center;justify-content:center;gap:5px;border-radius:999px;
  padding:1px 0;width:74px;flex:0 0 74px;box-sizing:border-box;
  font-size:11.5px;border:1px solid #333c4c;background:#20262f}
.apt i{font-style:normal;color:var(--muted);font-size:11px}
.apt b{font-weight:800;font-size:11.5px}
.apt.gs{color:#f7c948;background:rgba(247,201,72,.13);border-color:rgba(247,201,72,.45)}
.apt.ga{color:#ff5f6d;background:rgba(255,95,109,.13);border-color:rgba(255,95,109,.45)}
.apt.gb{color:#3ddc97;background:rgba(61,220,151,.13);border-color:rgba(61,220,151,.45)}
.apt.gc{color:#5aa9ff;background:rgba(90,169,255,.13);border-color:rgba(90,169,255,.45)}
.apt.gd,.apt.ge,.apt.gf,.apt.gg{color:#6c7686}

.stats{display:grid;grid-template-columns:repeat(5,1fr);gap:9px}
.st{display:grid;grid-template-columns:1fr auto;gap:2px 5px;align-items:center}
.st i{font-style:normal;font-size:10.5px;color:var(--muted);letter-spacing:.3px;white-space:nowrap}
.st b{font-size:12.5px;font-variant-numeric:tabular-nums;text-align:right}
.st .sbar{grid-column:1/3;display:block;height:4px;background:#232a35;border-radius:2px;overflow:hidden}
.st .sbar u{display:block;height:100%;background:linear-gradient(90deg,#5a7ba6,#8fb6e0);border-radius:2px}
.st:nth-child(1) .sbar u{background:linear-gradient(90deg,#2f6f8c,#4fc3f7)}
.st:nth-child(2) .sbar u{background:linear-gradient(90deg,#3d5f8c,#7cb8ff)}
.st:nth-child(3) .sbar u{background:linear-gradient(90deg,#8c5a30,#ff9f5a)}
.st:nth-child(4) .sbar u{background:linear-gradient(90deg,#8c4055,#ff7a9c)}
.st:nth-child(5) .sbar u{background:linear-gradient(90deg,#2f7a62,#5ad1a5)}

.grow{display:grid;grid-template-columns:repeat(5,1fr);gap:9px;font-size:12.5px;
  font-variant-numeric:tabular-nums;text-align:right}
.grow .gw{color:#5f6879}
.grow .gw.gs{color:#4fc3f7;font-weight:700}
.grow .gw.gt{color:#7cb8ff;font-weight:700}
.grow .gw.gp{color:#ff9f5a;font-weight:700}
.grow .gw.gg{color:#ff7a9c;font-weight:700}
.grow .gw.gw2{color:#5ad1a5;font-weight:700}

.sks{display:flex;flex-direction:column;gap:5px;border-top:1px solid #232a35;padding-top:9px}
.skl{display:flex;gap:8px;align-items:flex-start}
.skl em{flex:0 0 28px;font-style:normal;font-size:11.5px;color:var(--muted);padding-top:2px}
.skl .cs{display:flex;flex-wrap:wrap;gap:4px;min-width:0}
.sk{display:inline-block;position:relative;font-size:11px;line-height:1.7;padding:0 7px 0 19px;border-radius:5px;
  background:#232b38;color:#cfd8e8;border:1px solid #313b4c;cursor:help;white-space:nowrap}
.sk::before{content:"";position:absolute;left:2px;top:50%;width:13px;height:13px;margin-top:-6.5px;
  background:var(--ic,none) center/contain no-repeat}
.sk:hover{border-color:#5d6f8c;color:#fff;filter:brightness(1.06)}
.sk.lock{opacity:.4;border-style:dashed}
.sk.gold{padding-right:12px}
.sk.evo{background:#332a16;border-color:#7d6836;color:#f0d9a0;padding:0 6px;font-weight:700}
.nosk{font-size:11.5px;color:#5f6879;padding-top:2px}


#awmask{position:fixed;inset:0;background:rgba(5,7,11,.72);z-index:900;display:none;
  align-items:center;justify-content:center}
#awmask.on{display:flex}
.awbox{background:#161b24;border:1px solid #3a4457;border-radius:14px;padding:18px 20px 16px;
  width:min(420px,92vw);box-shadow:0 24px 60px rgba(0,0,0,.6)}
.awbox h3{margin:0 0 4px;font-size:15px;color:#ffe6b0;letter-spacing:.5px}
.awbox p{margin:0 0 12px;font-size:12px;color:var(--muted)}
.awrow{display:flex;gap:7px}
.awopt{flex:1;background:#1f2632;border:1px solid #33404f;color:#cfd8e8;border-radius:9px;
  padding:10px 0;font-size:13px;cursor:pointer;font-family:inherit}
.awopt:hover{border-color:#8fb0d0;color:#fff}
.awopt.on{background:#2f4a63;border-color:var(--gold);color:#ffe6b0;font-weight:700}
.awfoot{display:flex;justify-content:flex-end;margin-top:12px}
.awfoot button{background:none;border:1px solid #3a4757;color:#a8bacd;border-radius:8px;
  padding:5px 14px;font-size:12.5px;cursor:pointer;font-family:inherit}

#toast{position:fixed;left:50%;bottom:34px;transform:translateX(-50%) translateY(14px);
  background:#1d2531;border:1px solid #46536b;border-radius:9px;padding:8px 16px;font-size:13px;
  color:#e6eefb;opacity:0;pointer-events:none;transition:.25s;z-index:1000}
#toast.on{opacity:1;transform:translateX(-50%)}
footer{margin-top:38px;padding-top:14px;border-top:1px solid var(--line);color:#6d7688;font-size:12px}
@media(max-width:560px){.grid{grid-template-columns:1fr}.stats{grid-template-columns:repeat(5,1fr)}}
"""

JS = r"""
(function(){
  var API='http://127.0.0.1:8472';
  var KS=['grd','dist','style'];
  var KEYS={grd:['草地','沙地'],dist:['短距離','一哩','中距離','長距離'],
            style:['領頭','前列','居中','後追']};
  var RANK={S:8,A:7,B:6,C:5,D:4,E:3,F:2,G:1};
  var fsel={grd:{},dist:{},style:{}}, fmin={grd:'',dist:'',style:''}, faw='';
  var ORD=['','G','F','E','D','C','B','A'];
  var q=document.getElementById('fq'), fc=document.getElementById('fcount'), fs=document.getElementById('fsum');
  var grid=document.getElementById('grid');
  function cards(){return [].slice.call(document.querySelectorAll('.hcard'));}
  function apt(el){
    if(!el._apt){try{el._apt=JSON.parse(el.dataset.apt||'{}');}catch(e){el._apt={};}}
    return el._apt;
  }
  // 逐項門檻：選中的每個值各自比等級（短距離≥B 且 一哩≥A 可同時表達）
  // 沒選值時，行尾等級按鈕退化為「任一值達此等級」
  function ok(el,kw,soft){
    var a=apt(el),i,j,k,thr,need,keys,any;
    for(i=0;i<KS.length;i++){
      k=KS[i];thr=RANK[fmin[k]]||0;keys=Object.keys(fsel[k]);
      if(keys.length){
        for(j=0;j<keys.length;j++){
          need=RANK[fsel[k][keys[j]]]||1;
          if((RANK[a[keys[j]]]||0)<need)return false;
        }
      }else if(thr){
        any=false;
        for(j=0;j<KEYS[k].length;j++){if((RANK[a[KEYS[k][j]]]||0)>=thr){any=true;break;}}
        if(!any)return false;
      }
    }
    var fs0=[el.dataset.name||'',el.dataset.full||''];
    var okq=soft?(window.__HITS_ANY?window.__HITS_ANY(kw,fs0):true)
               :(window.__HITS2?window.__HITS2(kw,fs0):true);
    return (!faw||(el.dataset.aw||'')===faw)&&(!kw||okq);
  }
  function summary(){
    var out=[];
    KS.forEach(function(k){
      Object.keys(fsel[k]).forEach(function(v){
        var lv=fsel[k][v];
        out.push('<b>'+v+'</b>'+(lv?' ≥'+lv:''));
      });
      if(!Object.keys(fsel[k]).length&&fmin[k])out.push('<b>'+({grd:'場地',dist:'距離',style:'腳質'}[k]||k)+'</b> 任一 ≥'+fmin[k]);
    });
    fs.innerHTML=out.length?('且 '+out.join(' ・ ')):'';
  }
  function apply(){
    var kw=(q.value||'').trim(),n=0,soft=false;
    var multi=kw.split(/\s+/).filter(function(x){return !!x;}).length>1;
    function run(sf){var c=0;cards().forEach(function(el){
      var o=ok(el,kw,sf); el.style.display=o?'':'none'; if(o)c++;}); return c;}
    n=run(false);
    if(!n&&multi){ n=run(true); soft=true; }
    fc.textContent='顯示 '+n+' / '+cards().length+' 匹'+
      (soft?'（多詞沒有同時命中，已放寬為任一詞）':'');
    summary();
  }
  function setLv(b,lv){
    var vb=b.querySelector('.vb');
    if(vb){vb.dataset.lv=lv;vb.textContent=lv||'−';}
  }
  document.querySelectorAll('.fb').forEach(function(b){
    if(b.classList.contains('lv'))return;
    b.addEventListener('click',function(e){
      var g=b.dataset.g,v=b.dataset.v;
      var group=[].slice.call(document.querySelectorAll('.fb[data-g="'+g+'"]'));
      if(g==='aw'){group.forEach(function(x){x.classList.remove('on');});b.classList.add('on');faw=v;apply();return;}
      if(!v){                                  // 「全部」＝清空本行
        group.forEach(function(x){x.classList.remove('on');});
        b.classList.add('on');fsel[g]={};
        group.forEach(setLvNa);
        fmin[g]='';
        document.querySelectorAll('.fb.lv[data-g="'+g+'"]').forEach(function(x){x.classList.remove('on');});
        apply();return;
      }
      var vb=b.querySelector('.vb');
      if(vb&&(e.target===vb||vb.contains(e.target))){   // 點等級徽標＝循環
        var cur=vb.dataset.lv||'';
        var nx=ORD[(ORD.indexOf(cur)+1)%ORD.length];
        fsel[g][v]=nx;setLv(b,nx);apply();return;
      }
      var all=group.filter(function(x){return !x.dataset.v;})[0];
      if(v in fsel[g]){delete fsel[g][v];b.classList.remove('on');setLv(b,'');}
      else{fsel[g][v]='';b.classList.add('on');setLv(b,'');}
      if(all){all.classList.toggle('on',!Object.keys(fsel[g]).length);}
      apply();
    });
  });
  function setLvNa(x){var vb=x.querySelector('.vb');if(vb){vb.dataset.lv='';vb.textContent='−';}}
  q.addEventListener('input',apply);

  // 復位：所有篩選回到「全部」
  document.getElementById('freset').addEventListener('click',function(){
    fsel.grd={};fsel.dist={};fsel.style={};
    fmin.grd='';fmin.dist='';fmin.style='';faw='';
    document.querySelectorAll('.fb').forEach(function(b){
      if(b.classList.contains('lv')){b.classList.remove('on');return;}
      b.classList.toggle('on',!b.dataset.v);
      setLvNa(b);
    });
    q.value='';
    apply();
  });

  // 行尾等級按鈕：有選取值＝一鍵套用到這些值；沒選值＝任一值達此等級
  document.querySelectorAll('.fb.lv').forEach(function(b){
    b.addEventListener('click',function(){
      var g=b.dataset.g,lv=b.dataset.lv;
      var group=[].slice.call(document.querySelectorAll('.fb.lv[data-g="'+g+'"]'));
      var keys=Object.keys(fsel[g]);
      if(keys.length){
        keys.forEach(function(v){
          fsel[g][v]=lv;
          var t=document.querySelector('.fb[data-g="'+g+'"][data-v="'+v+'"]');
          if(t)setLv(t,lv);
        });
        fmin[g]='';group.forEach(function(x){x.classList.remove('on');});
      }else if(fmin[g]===lv){fmin[g]='';b.classList.remove('on');}
      else{group.forEach(function(x){x.classList.remove('on');});fmin[g]=lv;b.classList.add('on');}
      apply();
    });
  });

  // 技能說明浮層由 _ui 統一注入（懸停顯示，見 UI標準.json → skill_tip）

  // 覺醒／才能開花 修改（共用一個彈層）
  var mask=document.getElementById('awmask'), row=document.getElementById('awrow'),
      title=document.getElementById('awtitle'), curBtn=null, curMode='aw';
  var ATTRS=['速度','持久力','力量','意志力','智力'];
  function paintStats(card,star){
    var box=card.querySelector('.stats'); if(!box)return;
    var base=JSON.parse(box.dataset.base||'{}'), s5=JSON.parse(box.dataset.s5||'{}'),
        sb=+box.dataset.sb||1;
    box.dataset.star=star;
    box.querySelectorAll('.st').forEach(function(st,i){
      var k=ATTRS[i], b=+base[k]||0, t=+s5[k]||0, v;
      if(b<=0)v=t; else if(star<=sb)v=Math.round(b);
      else if(star>=5)v=Math.round(t);
      else v=Math.round(b*Math.pow(t/b,(star-sb)/(5-sb)));
      st.querySelector('b').textContent=v;
      st.querySelector('.sbar u').style.width=Math.max(4,Math.min(100,Math.round(v/130*100)))+'%';
    });
  }
  function open(el,mode){
    curBtn=el;curMode=mode;
    var star=(mode==='star');
    title.textContent=el.dataset.full+' · '+(star?'才能開花星級':'覺醒等級');
    var lo=star?(+el.dataset.base||1):1;
    var cur=+el.dataset[star?'star':'lv'];
    row.innerHTML='';
    for(var i=lo;i<=5;i++){(function(i){
      var b=document.createElement('button');
      b.className='awopt'+(i===cur?' on':'');
      b.dataset.v=i;
      b.textContent=star?('★'+i):('Lv'+i);
      row.appendChild(b);
    })(i);}
    mask.classList.add('on');
  }
  document.querySelectorAll('.awbtn').forEach(function(b){
    b.addEventListener('click',function(){open(b,'aw')});
  });
  document.querySelectorAll('.starbtn').forEach(function(b){
    b.addEventListener('click',function(){open(b,'star')});
  });
  row.addEventListener('click',function(e){
    var o=e.target.closest?e.target.closest('.awopt'):null;
    if(!o||!curBtn)return;
    var v=o.dataset.v, el=curBtn, mode=curMode;
    var oldTxt=el.textContent, oldCls=el.className;
    mask.classList.remove('on');
    el.classList.add('busy'); el.textContent='儲存中…';
    var url=mode==='star'?'/api/set-star':'/api/set-awaken';
    var body={name:el.dataset.full};
    if(mode==='star')body.star=+v; else body.lv=+v;
    fetch(API+url,{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify(body)})
      .then(function(r){return r.json()})
      .then(function(j){
        if(!j.ok)throw new Error(j.err||'fail');
        if(mode==='star'){
          el.classList.remove('busy');
          el.dataset.star=v;el.innerHTML='★'+v;
          paintStats(el.closest('.hcard'),+v);
          toast('已儲存 才能開花 ★'+v+'；面板已更新，約 20 秒後重建配卡');
        }else{
          el.dataset.lv=v;el.className='awbtn a'+v;
          el.textContent='覺醒 Lv'+v+'/5';
          var card=el.closest('.hcard');
          card.dataset.aw=v;
          // 覺醒技能鎖定態按新 Lv 即時刷新（原本只改按鈕文字，技能還是鎖著的樣子）
          card.querySelectorAll('.sk[data-awl]').forEach(function(sk){
            sk.classList.toggle('lock',(+sk.dataset.awl)> (+v));
          });
          apply();                       // 只更新篩選結果，不整卡重排，免得卡片跳走
          toast('已儲存 覺醒 Lv'+v+'；解鎖的技能已即時變亮，約 20 秒後重建配卡');
        }
      })
      .catch(function(){
        el.className=oldCls; el.textContent=oldTxt;
        toast('寫入失敗：本頁可能不是用 _serve 開啟');
      });
  });
  mask.addEventListener('click',function(e){
    if(e.target===mask||(e.target.dataset&&e.target.dataset.x))mask.classList.remove('on');
  });

  // 改覺醒後不再即時重排（原本按覺醒降序 sort，卡片會突然跳到別處，看起來像沒改成功）；
  // 20 秒後重建時頁面會按新資料自然歸位。

  var tt=null;
  function toast(msg){
    if(window.UI&&UI.toast){UI.toast(msg,2400);return;}
    var t=document.getElementById('toast');
    if(!t){return;}
    t.textContent=msg;t.classList.add('on');
    clearTimeout(tt);tt=setTimeout(function(){t.classList.remove('on');},2400);
  }
  apply();
})();
"""

HTML = """<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>自有馬娘庫｜賽馬娘 繁中服</title>
<style>%(css)s</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>自有<span>馬娘庫</span></h1>
    <div class="sub">馬娘庫.json 直讀｜適性・五維面板・成長率・固有／覺醒／初期技能｜點★改才能開花、點覺醒徽章改覺醒，皆即時寫回資料庫且五維同步更新</div>
    <div class="chips">
      <span class="chip"><b>%(n)s</b>匹馬娘</span>
      <span class="chip">覺醒滿 <b>%(aw5)s</b>匹</span>
      <span class="chip">沙地 B 以上 <b>%(sand)s</b>匹</span>
      <span class="chip">一哩 A 以上 <b>%(mile)s</b>匹</span>
    </div>
  </header>

  <div class="bar">
    <div class="frow">
      <span class="flabel">場地</span>
      <button class="fb on" data-g="grd" data-v="">全部</button>
      <button class="fb" data-g="grd" data-v="草地"><span>草地</span><i class="vb" data-lv="" title="等級：− 不限｜點一下循環 G→A">−</i></button>
      <button class="fb" data-g="grd" data-v="沙地"><span>沙地</span><i class="vb" data-lv="" title="等級：− 不限｜點一下循環 G→A">−</i></button>
      <span class="fsplit"></span><span class="flvtag">等級</span>
      <button class="fb lv" data-g="grd" data-lv="G" title="已選項目一鍵套用 G；未選值時＝任一值達 G">G</button>
      <button class="fb lv" data-g="grd" data-lv="F" title="已選項目一鍵套用 F；未選值時＝任一值達 F">F</button>
      <button class="fb lv" data-g="grd" data-lv="E" title="已選項目一鍵套用 E；未選值時＝任一值達 E">E</button>
      <button class="fb lv" data-g="grd" data-lv="D" title="已選項目一鍵套用 D；未選值時＝任一值達 D">D</button>
      <button class="fb lv" data-g="grd" data-lv="C" title="已選項目一鍵套用 C；未選值時＝任一值達 C">C</button>
      <button class="fb lv" data-g="grd" data-lv="B" title="已選項目一鍵套用 B；未選值時＝任一值達 B">B</button>
      <button class="fb lv" data-g="grd" data-lv="A" title="已選項目一鍵套用 A；未選值時＝任一值達 A">A</button>
    </div>
    <div class="frow">
      <span class="flabel">距離</span>
      <button class="fb on" data-g="dist" data-v="">全部</button>
      <button class="fb" data-g="dist" data-v="短距離"><span>短距離</span><i class="vb" data-lv="" title="等級：− 不限｜點一下循環 G→A">−</i></button>
      <button class="fb" data-g="dist" data-v="一哩"><span>一哩</span><i class="vb" data-lv="" title="等級：− 不限｜點一下循環 G→A">−</i></button>
      <button class="fb" data-g="dist" data-v="中距離"><span>中距離</span><i class="vb" data-lv="" title="等級：− 不限｜點一下循環 G→A">−</i></button>
      <button class="fb" data-g="dist" data-v="長距離"><span>長距離</span><i class="vb" data-lv="" title="等級：− 不限｜點一下循環 G→A">−</i></button>
      <span class="fsplit"></span><span class="flvtag">等級</span>
      <button class="fb lv" data-g="dist" data-lv="G" title="已選項目一鍵套用 G；未選值時＝任一值達 G">G</button>
      <button class="fb lv" data-g="dist" data-lv="F" title="已選項目一鍵套用 F；未選值時＝任一值達 F">F</button>
      <button class="fb lv" data-g="dist" data-lv="E" title="已選項目一鍵套用 E；未選值時＝任一值達 E">E</button>
      <button class="fb lv" data-g="dist" data-lv="D" title="已選項目一鍵套用 D；未選值時＝任一值達 D">D</button>
      <button class="fb lv" data-g="dist" data-lv="C" title="已選項目一鍵套用 C；未選值時＝任一值達 C">C</button>
      <button class="fb lv" data-g="dist" data-lv="B" title="已選項目一鍵套用 B；未選值時＝任一值達 B">B</button>
      <button class="fb lv" data-g="dist" data-lv="A" title="已選項目一鍵套用 A；未選值時＝任一值達 A">A</button>
    </div>
    <div class="frow">
      <span class="flabel">腳質</span>
      <button class="fb on" data-g="style" data-v="">全部</button>
      <button class="fb" data-g="style" data-v="領頭"><span>領頭</span><i class="vb" data-lv="" title="等級：− 不限｜點一下循環 G→A">−</i></button>
      <button class="fb" data-g="style" data-v="前列"><span>前列</span><i class="vb" data-lv="" title="等級：− 不限｜點一下循環 G→A">−</i></button>
      <button class="fb" data-g="style" data-v="居中"><span>居中</span><i class="vb" data-lv="" title="等級：− 不限｜點一下循環 G→A">−</i></button>
      <button class="fb" data-g="style" data-v="後追"><span>後追</span><i class="vb" data-lv="" title="等級：− 不限｜點一下循環 G→A">−</i></button>
      <span class="fsplit"></span><span class="flvtag">等級</span>
      <button class="fb lv" data-g="style" data-lv="G" title="已選項目一鍵套用 G；未選值時＝任一值達 G">G</button>
      <button class="fb lv" data-g="style" data-lv="F" title="已選項目一鍵套用 F；未選值時＝任一值達 F">F</button>
      <button class="fb lv" data-g="style" data-lv="E" title="已選項目一鍵套用 E；未選值時＝任一值達 E">E</button>
      <button class="fb lv" data-g="style" data-lv="D" title="已選項目一鍵套用 D；未選值時＝任一值達 D">D</button>
      <button class="fb lv" data-g="style" data-lv="C" title="已選項目一鍵套用 C；未選值時＝任一值達 C">C</button>
      <button class="fb lv" data-g="style" data-lv="B" title="已選項目一鍵套用 B；未選值時＝任一值達 B">B</button>
      <button class="fb lv" data-g="style" data-lv="A" title="已選項目一鍵套用 A；未選值時＝任一值達 A">A</button>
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
    <div class="frow">
      <span class="flabel">搜尋</span>
      <input id="fq" placeholder="馬娘名／衣裝名（空白分隔多詞：先全含，沒結果自動放寬為任一詞）">
      <button class="freset" id="freset" title="清除所有篩選，回到全部">復位</button>
      <span class="fsum" id="fsum"></span>
      <span class="fcount" id="fcount"></span>
    </div>
  </div>

  <div class="grid" id="grid">
%(cards)s
  </div>

  <footer>
    資料來源：馬娘庫.json ・ gametora 資料庫｜每項可各自設等級（點標籤上的小等級循環 −→G→…→A）｜覺醒／才能開花修改即時寫回，配卡百科重新生成後套用到配卡計算
  </footer>
</div>

<div id="skpop"></div>
<div id="awmask"><div class="awbox">
  <h3 id="awtitle">覺醒等級</h3>
  <p>選一個數值，立即寫回 馬娘庫.json</p>
  <div class="awrow" id="awrow"></div>
  <div class="awfoot"><button data-x="1">取消</button></div>
</div></div>
<div id="toast"></div>

%(searchjs)s
<script>%(js)s</script>
</body>
</html>"""


def cnt(pred):
    return sum(1 for h in HS if pred(h))


html_out = HTML % {
    "css": CSS + "\n" + _skill_style.rules(".sk") + "\n.sk.gold::after{top:-3px;right:-3px}\n"
           + _skill_style.icon_rules(),
    "js": JS, "cards": CARDS, "searchjs": _search.js(),
    "n": len(HS),
    "aw5": cnt(lambda h: int(h.get("awaken_lv") or 0) >= 5),
    "sand": cnt(lambda h: GR.get((h.get("aptitude") or {}).get("沙地"), -9) >= 3),
    "mile": cnt(lambda h: GR.get((h.get("aptitude") or {}).get("一哩"), -9) >= 4),
}

from umalib import ui as _ui
html_out = _skill_style.attach_icons(html_out)
html_out = _ui.apply(html_out)
open(OUT, "w", encoding="utf-8").write(html_out)
print("written", OUT, len(html_out), "bytes; horses", len(HS))
