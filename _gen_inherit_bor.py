# -*- coding: utf-8 -*-
import json, os, html, re, sys

BASE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(BASE, "_parents.json"), encoding="utf-8"))
POOL = d.get("pools") or {"own": [], "bor": []}
SIRES = json.load(open(os.path.join(BASE, "種馬評級.json"), encoding="utf-8"))["horses"]
SID = {str(s.get("card_id")): s for s in SIRES}

# 稀有度／才能開花／位置傾向（只讀庫，不另建副本）
_DB = json.load(open(os.path.join(BASE, "馬娘庫.json"), encoding="utf-8"))
_CHARS = {str(c.get("card_id")): c for c in json.load(
    open(os.path.join(BASE, "gametora_data", "characters.json"), encoding="utf-8"))
    if c.get("card_id")}
META = {}
for _h in _DB.get("horses", []):
    _cid = str(_h.get("card_id") or "")
    _ch = _CHARS.get(_cid) or {}
    META[_cid] = {
        "rarity": int(_h.get("rarity") or _ch.get("rarity") or 3),
        "star": int(_h.get("star_now") or _h.get("star_base") or _ch.get("rarity") or 3),
        "tend": _h.get("tendency") or {},
    }
STAR_SIRES = sum(1 for _h in _DB.get("horses", []) if str(_h.get("card_id")) in SID)
# 馬娘庫每匹都必須有種馬評級，缺了直接擋（不再默默留空白）
_MISS_RATE = ["%s %s" % (str(_h.get("card_id")), _h.get("full_name") or _h.get("name") or "")
              for _h in _DB.get("horses", []) if str(_h.get("card_id")) not in SID]
if _MISS_RATE:
    sys.stderr.write("[FAIL] 種馬評級.json 缺 %d 匹，請先補評級再生成：%s\n"
                     % (len(_MISS_RATE), "、".join(_MISS_RATE)))
    sys.exit(1)

# 可借池不在自有庫，tendency 查不到：用固有技能／可繼承技能描述現推（與 _gen_tendency.py 同口徑）
_SKILLS = {s.get("id"): s for s in json.load(
    open(os.path.join(BASE, "gametora_data", "skills.json"), encoding="utf-8"))
    if s.get("id")}
_FRONT = ('位於隊列前方', '位于队列前方', '位於隊列前段', '位于队列前段')
_MID = ('位於隊列中段', '位于队列中段', '位於隊列中間', '位于队列中间')
_BACK = ('位於隊列後方', '位于队列后方', '位於隊列後段', '位于队列后段',
         '從隊列後方', '从队列后方', '由隊列後方', '由队列后方')


def _dir_of(desc):
    if not desc or '前方後方' in desc or '後方前方' in desc or '前方／後方' in desc:
        return None
    hit = [k for k in ('前', '中', '後')
           if any(x in desc for x in (_FRONT if k == '前' else (_MID if k == '中' else _BACK)))]
    return hit[0] if len(hit) == 1 else None


def _guess_tend(c):
    k, src, body = _dir_of(c.get("desc")), c.get("uni") or "", c.get("desc") or ""
    if not k:
        for it in (c.get("sk") or []):
            sid = it[0] if isinstance(it, (list, tuple)) and it else it
            s = _SKILLS.get(sid) or {}
            k = _dir_of(s.get("desc") or "")
            if k:
                src, body = s.get("name") or "", s.get("desc") or ""
                break
    if not k:
        return {"tag": "均衡", "src": "", "why": "技能無位置描述，依預設"}
    return {"tag": {"前": "偏前", "後": "偏後", "中": "均衡"}[k],
            "src": src,
            "why": re.split(r'[＜<]', body.strip())[0].strip().rstrip('，,。；;')}
UPDATED = __import__("datetime").date.today().isoformat()

# GameTora 血統相性（同名角色 → 關係組 → 點數）
RELF = os.path.join(BASE, "gametora_data", "相性關係.json")
REL = json.dumps(json.load(open(RELF, encoding="utf-8")), ensure_ascii=False, separators=(",", ":"))

own, bor = POOL["own"], POOL["bor"]
for c in own: c["own"] = True
for c in bor: c["own"] = False


def decorate(c):
    """卡片顯示所需的庫內欄位（星數／評級／位置傾向），Python 與 JS 共用同一份。"""
    cid = str(c.get("cid") or "")
    s = SID.get(cid) or {}
    m = META.get(cid) or {}
    t = m.get("tend") or _guess_tend(c)
    out = dict(c)
    out["star"] = int(m.get("star") or 0)
    out["tier"] = s.get("tier") or ""
    out["role"] = s.get("role") or ""
    out["tend"] = t.get("tag") or ""
    out["tendWhy"] = t.get("why") or ""
    out["tendSrc"] = t.get("src") or ""
    return out


OWN_D = [decorate(c) for c in own]
BOR_D = [decorate(c) for c in bor]

# SEARCH-SKILL：技能名＋描述併成搜尋文本（簡繁歸一由前端 __HITS 處理）
_SK = d.get("skills") or {}


def _stext(c):
    out = [c.get("uni") or "", c.get("desc") or ""]
    for row in (c.get("sk") or []):
        s = _SK.get(str(row[0]))
        if s:
            out.append(s[0] or "")
            out.append(s[3] or "")
    return " ".join(x for x in out if x)


for _c in OWN_D + BOR_D:
    _c["st"] = _stext(_c)
_SAW = set()
FULL_D = []
for _c in OWN_D + BOR_D:
    if str(_c.get("cid")) in _SAW:
        continue
    _SAW.add(str(_c.get("cid")))
    FULL_D.append(_c)


def uni_pairs(c):
    """固有技能名稱與描述按順序配對（mk() 用「／」「　」join）。"""
    names = [x.strip() for x in (c.get("uni") or "").split("／") if x.strip()]
    descs = [x.strip() for x in (c.get("desc") or "").split("　") if x.strip()]
    return [(n, descs[i] if i < len(descs) else "") for i, n in enumerate(names)]


def tt(t):
    t = (t or "").strip()
    return t[1:-1] if t.startswith("[") and t.endswith("]") else t


def lv(x):
    x = x or "?"
    return f'<b class="al{x}">{x}</b>'


def growth_html(gr):
    """成長率：五維全稱＋對應屬性色（與 UI標準 attr 同色）。"""
    vals = [int(x) for x in (gr or "0/0/0/0/0").split("/")]
    names = ["速度", "持久力", "力量", "意志力", "智力"]
    cls = ["sp", "st", "pw", "gu", "wi"]
    out = []
    for n, v, k in zip(names, vals, cls):
        if v:
            out.append(f'<b class="gw {k}" title="{n}成長率 +{v}%">{n}+{v}%</b>')
    return "".join(out) or '<span class="gw0">無成長加成</span>'


def apt_row(label, items):
    inner = "".join(f"<span>{n}{lv(v)}</span>" for n, v in items)
    return f'<div class="ap"><i>{label}</i><div class="avs">{inner}</div></div>'


def mcard(c, which=""):
    cid = str(c.get("cid") or "")
    star = int(c.get("star") or 0)
    tier = c.get("tier") or ""
    role = c.get("role") or ""
    img = (f'<img class="av" src="uma_assets/{cid}.png" alt="">'
           if cid else '<div class="av ph">?</div>')
    badge = (f'<span class="sire {tier}">{tier} · {role}</span>' if tier
             else ('<span class="sire none">未評級</span>' if which != "bor" else ""))
    tag = c.get("tend") or ""
    tend = ""
    if tag:
        tcls = {"偏前": "tq", "偏後": "th", "中段": "tm"}.get(tag, "te")
        tip = "非官方推測：依自有技能描述推定，僅供個人參考"
        if c.get("tendSrc"):
            tip += f'｜依「{c["tendSrc"]}」：{c.get("tendWhy")}'
        tend = f'<span class="tdt {tcls}" title="{html.escape(tip)}"><i>位置傾向</i>{tag}</span>'
    ups = uni_pairs(c)
    usk = ""
    if ups:
        rows = "".join(f'<div class="uk"><em>{html.escape(n)}</em>'
                       f'<p>{html.escape(dd or "（無描述）")}</p></div>' for n, dd in ups)
        usk = f'<div class="usk"><span class="uskh">固有技能</span>{rows}</div>'
    star_html = ""  # 配型頁不顯示稀有度（與繼承無關）
    return (f'<div class="mc" data-cid="{cid}">'
            f'<div class="avl">{img}{star_html}</div><div class="bd">'
            f'<div class="n">{badge}<b>{html.escape(c["name"])}</b>'
            f'<span class="ti">［{html.escape(tt(c["title"]))}］</span>{tend}</div>'
            + apt_row("場地", [("草地", c["turf"]), ("沙地", c["dirt"])])
            + apt_row("距離", [("短距離", c["d1"]), ("一哩", c["d2"]),
                              ("中距離", c["d3"]), ("長距離", c["d4"])])
            + apt_row("腳質", [("領頭", c["s1"]), ("前列", c["s2"]),
                              ("居中", c["s3"]), ("後追", c["s4"])])
            + f'<div class="ap"><i>成長</i><div class="avs gwv">{growth_html(c["gr"])}</div></div>'
            + usk + '</div></div>')


def bar(label, bid, items):
    return (f'<div class="frow"><span class="bl">{label}</span><div class="btns" id="{bid}">'
            '<button class="on" data-v="all">全部</button>'
            + "".join(f'<button data-v="{v}">{t}</button>' for v, t in items) + '</div></div>')


def filters(prefix):
    src = ""
    sort = ""
    if prefix in ("own", "bor"):
        src = ('<div class="frow"><span class="bl">來源</span><div class="btns" id="' + prefix + 'S">'
               '<button class="on" data-s="all">全服全庫</button>'
               f'<button data-s="db" id="{prefix}Sc">自有庫</button>'
               f'<button data-s="friend" id="{prefix}Fc">朋友庫</button></div></div>')
        sort = ('<div class="frow"><span class="bl">排序</span><div class="btns" id="' + prefix + 'O">'
                '<button class="on" data-v="compat">默契優先</button>'
                '<button data-v="rec">綜合推薦</button>'
                '<button data-v="skill">技能優先</button>'
                '<button data-v="factor">因子優先</button></div></div>')
    return (src + sort
            + bar("距離", prefix + "D", [("d1", "短距離"), ("d2", "一哩"), ("d3", "中距離"), ("d4", "長距離")])
            + bar("腳質", prefix + "R", [("s1", "領頭"), ("s2", "前列"), ("s3", "居中"), ("s4", "後追")])
            + bar("場地", prefix + "F", [("turf", "草地B＋"), ("dirt", "沙地B＋")])
            + bar("評級", prefix + "G", [("S", "S"), ("A", "A"), ("B", "B"), ("C", "C")])
            + f'<div class="frow"><span class="bl">搜尋</span>'
              f'<div class="sinputwrap"><input class="sinput" id="q-{prefix}" type="text" '
              f'placeholder="找馬娘名／衣裝／技能，簡繁皆可、空格分隔多詞" autocomplete="off">'
              f'<button type="button" class="qclr" data-qclear="q-{prefix}" title="清空搜尋" aria-label="清空搜尋">×</button></div></div>')


def modal(which, title, hint, cards):
    """選馬彈層：卡片改成「第一次打開才渲染」（前端 cardHTML 由 DATA 現生），
    不再預先把 219×2＋48 張卡寫進 HTML——那是本站一半體積與七千個 div 的來源。
    cards 仍收，只取張數寫進提示與 data-n，供對帳。"""
    return (f'<div class="md" id="md-{which}"><div class="mbox">'
            f'<div class="mdhead"><h3>{title}</h3><span class="mdhint" id="hit-{which}">{hint}</span>'
            f'<button class="mclose" data-close="{which}">✕ 關閉</button></div>'
            f'<div class="mdfil">{filters(which)}</div>'
            f'<div class="mdlist" id="list-{which}" data-lazy="{which}" data-n="{len(cards)}"></div>'
            f'</div></div>')


def pdb_filters():
    """種馬庫管理的篩選列：來源＋適性（距離／腳質 C 以上、場地 B 以上）＋搜尋範圍＋關鍵詞。"""
    return (bar("來源", "pdbS", [("manual", "手動錄入"), ("mem", "唯讀實讀"), ("friend", "朋友庫")])
            + bar("距離", "pdbD", [("d1", "短距離"), ("d2", "一哩"), ("d3", "中距離"), ("d4", "長距離")])
            + bar("腳質", "pdbR", [("s1", "領頭"), ("s2", "前列"), ("s3", "居中"), ("s4", "後追")])
            + bar("場地", "pdbF", [("turf", "草地B＋"), ("dirt", "沙地B＋")])
            + '<div class="frow"><span class="bl">範圍</span><div class="btns" id="pdbSC">'
              '<button class="on" data-v="self">僅本馬</button>'
              '<button data-v="parents">本馬＋父母</button>'
              '<button data-v="grand">本馬＋祖父母</button>'
              '<button data-v="all">全部血統</button></div></div>'
            + '<div class="frow"><span class="bl">搜尋</span><div class="sinputwrap">'
              '<input class="sinput" id="q-pdb" type="text" '
              'placeholder="僅搜本馬：角色名／衣裝／技能／因子，簡繁皆可；查父母、祖父母請切換上方範圍" autocomplete="off">'
              '<button type="button" class="qclr" data-qclear="q-pdb" title="清空搜尋" aria-label="清空搜尋">×</button>'
              '</div></div>'
            + '<div class="pdbmeta"><span class="pdbcond" id="pdb-cond"></span>'
              '<button type="button" class="pdbreset" id="pdb-reset">重設篩選</button></div>')


modals = (modal("own", "父母A", "點卡片即選為父母A（台服全量 219）", FULL_D)
          + modal("bor", "父母B／祖父母", "點卡片即選；點上方祖父母格子時也用這個列表（台服全量 219）", FULL_D)
          + modal("tgt", "待練馬娘", "點卡片設為育成目標（僅自有庫）", OWN_D)
          + ('<div class="facmd" id="md-pdb"><div class="mbox">'
             '<div class="mh"><h3>種馬庫</h3><span class="mdhint" id="pdb-n">載入中…</span>'
             '<button type="button" class="mclose" data-pdbclose="1">✕ 關閉</button></div>'
             '<div class="mdfil">' + pdb_filters() + '</div>'
             '<div class="mdlist" id="pdbList"></div>'
             '</div></div>'))

DATA = json.dumps({"own": FULL_D, "tgt": OWN_D, "skills": d.get("skills") or {}},
                  ensure_ascii=False, separators=(",", ":"))

HTML = """<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>種馬配型庫 · 三代血統</title>
<style>
  *{box-sizing:border-box;margin:0;padding:0}
  body{background:#0f1115;color:#e8ebf0;font-family:"Noto Sans TC","Microsoft JhengHei","PingFang TC",system-ui,sans-serif;
    padding:40px 28px 80px;line-height:1.55;font-size:22px}
  h1{font-size:40px;font-weight:700}
  h1 span{color:#6ee7a8}
  .sub{color:#8b93a5;font-size:18px;margin-top:10px;max-width:1400px}
  .badge{display:inline-block;background:#1b2230;color:#9fb3d1;font-size:16px;padding:3px 13px;border-radius:999px;margin:0 7px 7px 0}
  .slots{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px;margin:26px 0 8px}
  @media(max-width:1100px){.slots{grid-template-columns:1fr}}
  .plan{background:#131820;border:1px solid #1b2431;border-radius:16px;padding:12px 20px;margin:24px 0 0;
    display:flex;align-items:center;gap:10px 26px;flex-wrap:wrap}
  .plan .pl-t{font-size:17px;color:#8b93a5;white-space:nowrap;font-weight:700}
  .plan .plans{display:flex;gap:8px;flex-wrap:wrap;flex:1 1 0;min-width:0}
  .pchip{display:inline-flex;align-items:baseline;gap:7px;background:#171d27;border:1px solid #232c3a;
    border-radius:11px;padding:4px 11px;cursor:pointer;transition:.14s;font-size:16px;color:#9fb3d1;white-space:nowrap}
  .pchip:hover{border-color:#3a4a63;color:#dbe6f5;background:#1b2330}
  .pchip .pt{font-weight:700;color:#c8d1e0}
  .pchip .ps{font-variant-numeric:tabular-nums;color:#7d879b;font-size:15px}
  .pchip .pg{font-weight:800;font-size:14px;line-height:19px;min-width:19px;text-align:center;
    border-radius:5px;padding:0 5px;background:#2a3343;color:#b9c4d4}
  .pchip.S{border-color:__G_S_BG__;background:#241d12}
  .pchip.S .pg{background:__G_S_BG__;color:__G_S_FG__}
  .pchip.A{border-color:__G_A_BG__;background:#13221a}
  .pchip.A .pg{background:__G_A_BG__;color:__G_A_FG__}
  .pchip.B{border-color:__G_B_BG__;background:#141b26}
  .pchip.B .pg{background:__G_B_BG__;color:__G_B_FG__}
  .pchip.C{border-color:#3d4553;background:#171d27}
  .pchip.C .pg{background:#2a3343;color:__G_C_FG__}
  .pchip.on{outline:2px solid #6ee7a8;outline-offset:1px;border-color:#2f6f52;background:#16281f}
  .pchip.on .pt{color:#8ff2ba}
  .plan .cur{margin-left:auto;font-size:16px;color:#6ee7a8;font-weight:700;white-space:nowrap}
  .plan.off .cur{color:#5f6a7d;font-weight:400}
  .pairline{margin-top:12px;padding-top:12px;border-top:1px dashed #26313f;font-size:18px;color:#9fb3d1;
    display:flex;align-items:baseline;gap:6px;flex-wrap:wrap}
  .pairline i{font-style:normal;font-weight:800;font-size:20px;margin-right:2px}
  .pairline i.r1{color:#ffd76a;font-size:24px}.pairline i.r2{color:#8fe0a4}
  .pairline i.r3{color:#9fb3d1}.pairline i.r4{color:#66707f}
  .pairline .pnote{font-size:15px;color:#5f6a7d;margin-left:6px}
  .pairline.rel{border-top:0;padding-top:0;margin-top:4px;font-size:16px}
  .pairline.rel b{color:#ffdf9a;font-size:18px}
  .pairline.rel .lb{font-size:13px;color:#8b95a4;border:1px solid #3a4a63;border-radius:4px;
    padding:0 5px;margin-left:3px;line-height:17px;vertical-align:1px}
  .md#md-tgt .gd2{display:none;border-color:#2f6f52;background:#13221a;padding:2px 13px}
  .md#md-tgt .gd2 .ai,.md#md-tgt .gd2 .gg{display:none}
  .md#md-tgt .gd2 .sc{font-size:16px;font-weight:700;color:#8ff2ba}
  .slot{background:#131820;border:1px solid #1b2431;border-radius:18px;padding:14px 16px;cursor:pointer;min-height:150px;
    position:relative;transition:.15s;min-width:0;overflow:visible}
  .slot.dup{border-color:#c05a5a !important;box-shadow:0 0 0 1px rgba(192,90,90,.45) inset}
.slot.dup .duptip{font-size:14px;color:#ffb3b3;background:rgba(90,30,30,.35);border:1px solid #7a3838;
  border-radius:8px;padding:3px 8px;margin-top:6px}
.svhint.bad{color:#ff9a9a}
.slot.idup{border-color:#b98a2e !important;box-shadow:0 0 0 1px rgba(185,138,46,.4) inset}
.slot.idup .iduptip{font-size:14px;color:#ffd79a;background:rgba(80,60,20,.35);border:1px solid #7a5c22;
  border-radius:8px;padding:3px 8px;margin-top:6px}
.svhint.warn{color:#ffd79a}
.slot.tgt{background:linear-gradient(180deg,#251d10,#16130e);border-color:#4d3b1c}
  .slot.tgt:hover{border-color:#8a6a2c}
  .slot.own{background:linear-gradient(180deg,#13221a,#111713);border-color:#2b4636}
  .slot.own:hover{border-color:#3f7a60}
  .slot.bor{background:linear-gradient(180deg,#141b26,#11151b);border-color:#2b3a52}
  .slot.bor:hover{border-color:#3d5a80}
  .slot.vacant{border-style:dashed}
  .slot.tgt .sh b{color:#f0d9a8}
  .slot.own .sh b{color:#a8e6c0}
  .slot.bor .sh b{color:#a9c6e8}
  .slot .sh{font-size:19px;color:#8b93a5;margin-bottom:10px;display:flex;justify-content:space-between;align-items:center}
  .slot .sh b{color:#cfd8e6;font-size:21px}
  .slot{position:relative}
  .slot .sh{padding-right:24px}
  .slotclr{position:absolute;top:6px;right:6px;width:21px;height:21px;border-radius:50%;border:1px solid #3a4a63;
    background:#1a2230;color:#9fb3d1;font-size:12px;line-height:1;cursor:pointer;display:flex;opacity:.32;
    align-items:center;justify-content:center;padding:0;z-index:5;transition:.14s}
  .slot:hover .slotclr{opacity:1}
  .slotclr:hover{background:#8a2f3a;border-color:#c15765;color:#fff;opacity:1}
  .sfill{display:flex;gap:14px;align-items:flex-start}
  .sav{width:78px;height:78px;border-radius:50%;object-fit:cover;object-position:top center;border:3px solid #2a3342;background:#0b0e13}
  .sinfo{min-width:0;font-size:17px}
  .sinfo b{font-size:24px;color:#e8ebf0}
  .sinfo .ti2{color:#7d879b;font-size:16px;display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  .sap{display:flex;gap:6px;align-items:baseline;color:#c8d1e0;font-size:15px;margin-top:3px}
  .sap i{font-style:normal;color:#7d879b;flex:0 0 1.1em}
  .sap span{flex:1 1 0;white-space:nowrap;overflow:hidden;text-overflow:clip}
  .sap b{font-size:16px}
  .sap em{font-style:normal;color:#6ee7a8;font-weight:700}
  .res{background:#131820;border:1px solid #1b2431;border-radius:18px;padding:22px 24px;margin-top:22px}
  .rg{display:grid;grid-template-columns:1fr 1fr 1.2fr;gap:24px}
  @media(max-width:1200px){.rg{grid-template-columns:1fr}}
  .rc h4{font-size:20px;color:#cfd8e6;margin-bottom:10px;display:flex;align-items:baseline;gap:10px}
  .rsum{display:flex;gap:22px;flex-wrap:wrap;font-size:18px;color:#9fb3d1;margin-bottom:16px;
    padding-bottom:12px;border-bottom:1px dashed #26313f}
  .rsum b{color:#e8ebf0;font-size:20px}
  .rsum i{font-style:normal;color:#6d778a;font-size:16px;margin-left:4px}
  .rc h4 i{font-style:normal;font-size:16px;color:#6ee7a8;font-weight:700}
  .apt{display:grid;grid-template-columns:4.8em 2.1em 4.8em 2.1em;gap:6px 8px;font-size:18px;align-items:center}
  .apt .an{color:#b9c3d4;white-space:nowrap}
  .apt b{text-align:center;font-size:19px}
  .alS,.alA,.alB,.alC,.alD,.alE,.alF,.alG,.alQ{font-weight:800;font-style:normal}
  /*APCOLOR*/
  .alS{color:#f7c948;font-weight:800;text-shadow:0 0 10px rgba(247,201,72,.5)}
  .alA{color:#ff5f6d;font-weight:800}
  .alB{color:#3ddc97;font-weight:800}
  .alC{color:#5aa9ff;font-weight:800}
  .alD{color:#b07cf0;font-weight:700}
  .alE{color:#98a3b6;font-weight:600}
  .alF{color:#7b8596;font-weight:600}
  .alG{color:#5f6a7a;font-weight:600}
  .alQ{color:#5f6a7d}
  .uplist,.skl{list-style:none;font-size:17px}
  .uplist li{padding:4px 0;color:#c8d1e0}
  .uplist li b{color:#e8c07a}
  .uplist li i{font-style:normal;color:#6ee7a8}
  .uptable{display:grid;gap:4px}
  .uhd,.ur{display:grid;grid-template-columns:5.4em 2.2em 2.2em 2.2em;align-items:center;font-size:18px}
  .uhd{color:#6d778a;font-size:15px;border-bottom:1px solid #26313f;padding-bottom:6px;margin-bottom:4px}
  .uhd span{text-align:center}
  .uhd span:first-child{text-align:left}
  .ur{padding:3px 0;border-bottom:1px dashed rgba(38,49,63,.6)}
  .ur>span{color:#c8d1e0;white-space:nowrap}
  .ur b{text-align:center;font-size:19px}
  .ur b.none{color:#3f4a58}
  .uplist li b.lvS,.uplist li b.lvA,.uplist li b.lvB{color:inherit}
  .skwrap{display:flex;flex-wrap:wrap;gap:8px;max-height:330px;overflow:auto;align-content:flex-start}
  .skl{display:inline-flex;align-items:baseline;gap:6px;font-size:17px;line-height:1.45;padding:3px 10px;border-radius:6px;
    background:#eef2f8;color:#1a2230;border:1px solid rgba(0,0,0,.18);cursor:pointer;font-weight:600;white-space:nowrap;position:relative}
  .skl:hover{filter:brightness(1.12)}
  .skl.c-acc{background:linear-gradient(180deg,#ffe07a,#f2b93c);color:#2a1c00;border-color:#b98a12}
  .skl.c-rec{background:linear-gradient(180deg,#9fd4ff,#5aa8ef);color:#03203a;border-color:#2c74b8}
  .skl.c-con{background:linear-gradient(180deg,#a8e6a8,#5ec46a);color:#0a2410;border-color:#2f7a3c}
  .skl.c-deb{background:linear-gradient(180deg,#ff9d9d,#e35b5b);color:#2c0505;border-color:#9c2929}
  .skl.c-vw{background:linear-gradient(180deg,#dcb4ff,#b177e6);color:#200a33;border-color:#6d3aa0}
  .skl.gold::after{content:"★";position:absolute;top:-8px;right:-5px;font-size:10px;color:#ffcf4d;
    text-shadow:0 0 3px #000,0 0 2px #000}
  .skl .skf{font-style:normal;font-size:13px;opacity:.6;margin-left:2px}
  .note{background:#161b24;border-radius:16px;padding:20px 24px;font-size:18px;color:#aab5c6;margin-top:24px}
  .note li{list-style:none;margin:7px 0}
  .note b{color:#e8ebf0}
  /* modal */
  .md{position:fixed;inset:0;background:rgba(8,10,14,.86);display:none;z-index:100;padding:3vh 2vw}
  .md.on{display:block}
  .mbox{background:#12161d;border:1px solid #232c3a;border-radius:20px;height:94vh;display:flex;flex-direction:column;overflow:hidden}
  .mdhead{display:flex;align-items:baseline;gap:14px;padding:16px 22px;border-bottom:1px solid #1e2733}
  .mdhead h3{font-size:25px;color:#cfd8e6}
  .mdhint{font-size:16px;color:#6d778a}
  .mclose{margin-left:auto;font-family:inherit;font-size:17px;color:#9fb3d1;background:#171d27;border:1px solid #232c3a;
    border-radius:999px;padding:6px 18px;cursor:pointer}
  .mclose:hover{border-color:#3a4a63;color:#dbe6f5}
  .mdfil{padding:10px 22px;border-bottom:1px solid #1e2733;background:#131820}
  .mdlist{flex:1;overflow:auto;padding:16px 22px;display:grid;grid-template-columns:repeat(auto-fill,minmax(560px,1fr));gap:12px;align-content:start}
  @media(max-width:900px){.mdlist{grid-template-columns:1fr}}
  .bar{display:flex;align-items:center;gap:12px;flex-wrap:wrap;margin:6px 0}
  .frow{display:flex;align-items:center;gap:9px;flex-wrap:wrap;margin:5px 0}
  .bl{flex:0 0 44px;color:#6d778a;font-size:16px}
  .btns{display:flex;gap:8px;flex-wrap:wrap}
  .btns button{font-family:inherit;color:#9fb3d1;font-size:17px;cursor:pointer;background:#171d27;
    border:1px solid #232c3a;padding:4px 15px;border-radius:999px;transition:.15s}
  .btns button:hover{border-color:#3a4a63;color:#dbe6f5}
  .btns button.on{background:#1f4d38;border-color:#2f6f52;color:#8ff2ba;font-weight:700}
  .sinput{flex:1 1 260px;max-width:440px;font-family:inherit;font-size:17px;color:#e8ebf0;
    background:#0f141c;border:1px solid #232c3a;border-radius:999px;padding:6px 18px;outline:none;transition:.15s}
  .sinput:focus{border-color:#2f6f52;background:#111a23;box-shadow:0 0 0 3px rgba(47,111,82,.18)}
  .sinput::placeholder{color:#5f6a7d}
  .sinputwrap{position:relative;flex:1 1 260px;max-width:440px;display:flex;align-items:center}
  .sinputwrap .sinput{width:100%;max-width:none;padding-right:30px;flex:1 1 auto}
  .qclr{position:absolute;right:6px;top:50%;transform:translateY(-50%);display:none;align-items:center;justify-content:center;
    width:20px;height:20px;border-radius:50%;border:1px solid #33445c;background:#1a2330;color:#aebbd0;
    font-size:13px;line-height:1;cursor:pointer;padding:0}
  .qclr:hover{border-color:#5c7ba0;color:#fff;background:#243247}
  .sinputwrap.has .qclr{display:inline-flex}
  .pdbmeta{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-top:6px;padding-top:6px;border-top:1px dashed #232c3a}
  .pdbcond{font-size:12px;color:#8b93a5;flex:1;min-width:180px}
  .pdbreset{margin-left:auto;font-size:11.5px;padding:3px 9px;border-radius:6px;border:1px solid #2f3d52;
    background:#151e29;color:#a8c6e6;cursor:pointer}
  .pdbreset:hover{border-color:#4a6a92;color:#dbe9ff;background:#1c2836}
  .mc{position:relative;display:flex;gap:14px;align-items:flex-start;background:#171d27;border:1px solid #202a38;
    border-radius:14px;padding:12px 14px;cursor:pointer;transition:.12s}
  .mc:hover{border-color:#2f6f52;background:#18211c}
  .mc.used{opacity:.45}
  .avw{flex:0 0 70px}
  .av{width:70px;height:70px;border-radius:50%;object-fit:cover;object-position:top center;background:#0b0e13;border:3px solid #2a3342;display:block}
  .ph{width:70px;height:70px;border-radius:50%;background:#0b0e13;border:3px dashed #2a3342;color:#5f6a7d;
    display:flex;align-items:center;justify-content:center;font-size:24px}
  .bd{min-width:0;font-size:17px}
  .n{display:flex;align-items:center;gap:7px;flex-wrap:wrap}
  .n b{font-size:22px;font-weight:700;color:#e8ebf0;white-space:nowrap}
  .n .ti{color:#7d879b;font-size:16px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:300px}
  .gd2{position:absolute;top:-13px;right:-10px;display:inline-flex;align-items:center;gap:6px;
    background:#141b25;border:2px solid #0e1219;border-radius:999px;padding:1px 10px 1px 8px;
    font-size:15px;line-height:24px;white-space:nowrap;box-shadow:0 3px 10px rgba(0,0,0,.45)}
  .gd2 .ai{font-style:normal;font-weight:800;font-size:15px;color:#66707f}
  .gd2 .ai.r1{color:#ffd76a;font-size:24px;line-height:1;text-shadow:0 0 9px rgba(255,215,106,.55)}
  .gd2 .ai.r2{color:#8fe0a4}
  .gd2 .ai.r3{color:#9fb3d1}
  .gd2 .ai.r4{color:#66707f}
  .gd2 .gg{font-weight:800;font-size:16px;color:#8f9bab}
  .gd2.S{border-color:#6b5324;background:#241d12}
  .gd2.S .gg{color:#f0c465}
  .gd2.A{border-color:#2f6f52;background:#13221a}
  .gd2.A .gg{color:#7ee0a0}
  .gd2.B{border-color:#2c3a4d;background:#141b26}
  .gd2.B .gg{color:#7fb3e8}
  .gd2.C{border-color:#3d3048;background:#1d1824}
  .gd2.C .gg{color:#b39cc4}
  .gd2 .sc{font-size:13px;color:#7d879b;font-variant-numeric:tabular-nums}
  .gd2 .rl{font-style:normal;font-size:13px;color:#ffdf9a;font-variant-numeric:tabular-nums;
    padding-left:6px;margin-left:2px;border-left:1px solid #2a3342}
  .gd2 .rl:empty{display:none}
  .gd2.in{position:static;margin-left:9px;vertical-align:2px}
  .ap{color:#c8d1e0;font-size:16px;margin-top:3px;line-height:1.45}
  .ap2{color:#c8d1e0;font-size:16px;line-height:1.45}
  .ap em,.ap2 em,.sap em{font-style:normal;color:#6ee7a8;font-weight:700}
  .gr{color:#6d778a;font-size:15px;margin-left:8px}
  .sire{font-size:14px;padding:0 7px;border-radius:5px;line-height:22px;white-space:nowrap;border:1px solid #2a3342}
  .sire.S{background:#3a2f18;color:#e8c07a;border-color:#6b5324}
  .sire.A{background:#1c3a2c;color:#8ff2ba;border-color:#2f6f52}
  .sire.B{background:#232c3a;color:#9fb3d1;border-color:#2c3a4d}
  .sire.C{background:#2a2230;color:#b39cc4;border-color:#3d3048}
  footer{margin-top:26px;color:#5f6a7d;font-size:17px}
  #toast{position:fixed;left:50%;bottom:40px;transform:translateX(-50%);background:#3a2f18;color:#e8c07a;
    padding:10px 22px;border-radius:999px;font-size:19px;opacity:0;pointer-events:none;transition:.2s;z-index:300}
  #toast.on{opacity:1}
  /* ===== 2026-12-05 對齊 UI標準（字號 16 體系／色板／組件／術語全稱）===== */
  body{background:var(--bg);color:var(--txt);font-size:16px;line-height:1.6;padding:24px 20px 64px}
  h1{font-size:26px;font-weight:800;letter-spacing:.3px}
  h1 span{color:var(--gold)}
  .sub{color:var(--dim);font-size:13px;margin-top:8px;max-width:1400px;line-height:1.75}
  .badge{background:var(--panel2);color:var(--dim);border:1px solid var(--line);font-size:12px;
    padding:1px 9px;line-height:20px;border-radius:999px;margin:0 6px 6px 0}
  .plan{padding:9px 13px;border-radius:11px;gap:10px}
  .pl-t{font-size:12.5px;color:var(--dim)}
  .pchip{font-size:12.5px;padding:2px 8px;border-radius:8px;gap:6px}
  .pchip .pt{white-space:nowrap}
  .pchip .ps{font-size:11px;color:var(--dim)}
  .pchip .pg{font-size:11px;line-height:16px;min-width:16px;border-radius:4px}
  .plan .cur{font-size:12.5px;color:var(--gold)}
  .slots{gap:12px;margin-top:14px}
  .slot{border-radius:11px;padding:12px}
  .slot .sh{font-size:12.5px;color:var(--dim);margin-bottom:8px}
  .slot .sh b{font-size:15px;color:var(--txt)}
  .sinfo{font-size:12.5px}
  .sinfo b{font-size:15px;color:var(--txt)}
  .sinfo .ti2{font-size:11.5px;color:var(--dim)}
  .sav{width:56px;height:72px;border-radius:8px;border:2px solid #3a4258}
  .sap{font-size:11.5px;gap:5px;color:var(--dim);flex-wrap:wrap}
  .sap i{flex:0 0 2.8em;color:#6d798a}
  .sap b{font-size:12.5px}
  .res{border-radius:11px;padding:12px 14px}
  .note{background:var(--panel);border:1px solid var(--line);border-radius:11px;padding:14px 16px;
    font-size:12.5px;color:var(--dim);line-height:1.78;margin-top:18px}
  .note li{margin:5px 0}
  .note b{color:var(--txt)}
  footer{color:#6d798a;font-size:12px;margin-top:16px}
  .md{padding:2vh 1.5vw;background:rgba(8,10,14,.82)}
  .mbox{background:var(--panel);border:1px solid var(--line);border-radius:14px}
  .mdhead{padding:12px 16px;border-bottom:1px solid var(--line);gap:10px}
  .mdhead h3{font-size:17px;color:var(--txt)}
  .mdhint{font-size:12px;color:var(--dim)}
  .mclose{font-size:12px;padding:4px 12px;background:var(--panel2);border:1px solid var(--line);color:var(--dim)}
  .mdfil{padding:8px 16px;background:#141a22;border-bottom:1px solid var(--line)}
  .mdlist{padding:12px 16px;gap:10px;grid-template-columns:repeat(auto-fill,minmax(540px,1fr))}
  .bar{gap:9px;margin:5px 0}
  .bar .bl{flex:0 0 40px;font-size:12px;color:var(--dim)}
  .btns{gap:5px}
  .btns button{font-size:12px;padding:2px 9px;background:var(--panel2);border:1px solid var(--line);color:var(--dim)}
  .btns button.on{background:rgba(99,210,154,.14);border-color:rgba(99,210,154,.55);color:#63d29a}
  .sinput{font-size:12.5px;padding:4px 12px;background:var(--panel2);border:1px solid var(--line);color:var(--txt)}
  .sinput:focus{border-color:#3a4657;background:#1c232d;box-shadow:none}
  .sinput::placeholder{color:#6d798a}
  /* 卡面：彈層與槽位共用同一結構（無支援卡稀有度，只標★） */
  .mc{display:grid;grid-template-columns:56px minmax(0,1fr);gap:10px 12px;
    padding:10px 12px;border-radius:11px;background:var(--panel);border:1px solid var(--line)}
  .mc:hover{border-color:#3a4657;background:#1c232d}
  .avl{position:relative}
  .av{width:56px;height:70px;border-radius:8px;object-fit:cover;object-position:top center;
    display:block;background:#0b0e13;border:1px solid #3a4258}
  .ph{width:56px;height:70px;border-radius:8px;display:flex;align-items:center;justify-content:center;
    color:#6d798a;background:#0b0e13;border:1px dashed #3a4258}
  .stv{position:absolute;left:2px;bottom:2px;font-size:10px;font-weight:800;padding:0 4px;
    border-radius:0 5px 5px 5px;background:rgba(10,14,20,.86);color:var(--gold)}
  .bd{font-size:12.5px;min-width:0}
  .n{display:flex;align-items:center;gap:6px;row-gap:4px;flex-wrap:wrap}
  .n b{font-size:15px;color:var(--txt)}
  .n .ti{font-size:11.5px;color:var(--dim);max-width:240px;white-space:nowrap;
    overflow:hidden;text-overflow:ellipsis}
  .ap{display:grid;grid-template-columns:46px minmax(0,1fr);column-gap:8px;row-gap:6px;
    font-size:11.5px;color:#a9b6c7;margin-top:5px;line-height:1.4;align-items:center}
  .ap i{font-style:normal;width:46px;color:#8b97a8;font-size:11px;letter-spacing:1.2px;
    white-space:nowrap;border-left:2px solid #e8c377;padding-left:6px;line-height:1.3}
  .ap .avs{display:flex;flex-wrap:wrap;gap:6px;min-width:0}
  .ap .avs span{width:74px;height:24px;display:inline-flex;align-items:center;justify-content:center;
    gap:4px;border-radius:999px;border:1px solid #333c4c;background:#20262f;white-space:nowrap;
    box-sizing:border-box;font-size:11.5px;color:#c8d1e0}
  .ap .avs b{font-size:12px;margin-left:0}
  .ap .gwv{column-gap:5px}
  .usk{margin-top:7px;padding-top:6px;border-top:1px dashed rgba(42,50,62,.85)}
  .uskh{display:block;font-size:10px;color:#6d798a;letter-spacing:.08em;margin-bottom:3px}
  .uk{display:block;margin-top:4px}
  .uk em{display:block;font-style:normal;font-size:11.5px;font-weight:700;color:var(--gold)}
  .uk p{margin:1px 0 0;font-size:11.5px;color:#9fabbd;line-height:1.5}
  .slot .mc{grid-template-columns:48px minmax(0,1fr);background:transparent;border:0;
    padding:0;margin-top:8px}
  .slot .mc .av,.slot .mc .ph{width:48px;height:60px}
  .slot .mc .ti{max-width:200px}
  .apt{grid-template-columns:4.2em 1.8em 4.2em 1.8em;gap:4px 8px;font-size:13px}
  .apt .an{font-size:12.5px;color:#8b97a8}
  .apt b{font-size:14px;font-weight:800}
  .uhd,.ur{font-size:13px;grid-template-columns:5em 2em 2em 2em}
  .uhd{font-size:11.5px;padding-bottom:4px;margin-bottom:2px}
  .ur{padding:2px 0}
  .ur b{font-size:14px}
  .rc h4{font-size:13px;color:var(--dim);font-weight:700;margin:0 0 8px}
  .rc h4 i{font-style:normal;color:#6d798a;font-size:11.5px;margin-left:6px}
  .rsum{font-size:13.5px;gap:18px;margin-bottom:12px}
  .rsum b{font-size:15px;color:var(--txt)}
  .rsum i{font-size:12px;color:var(--dim)}
  .gw{font-size:11px;padding:0 4px;border-radius:4px;font-weight:700;border:1px solid transparent}
  .gw.sp{color:#4fc3f7;background:rgba(79,195,247,.12);border-color:rgba(79,195,247,.35)}
  .gw.st{color:#7cb8ff;background:rgba(124,184,255,.12);border-color:rgba(124,184,255,.35)}
  .gw.pw{color:#ff9f5a;background:rgba(255,159,90,.12);border-color:rgba(255,159,90,.35)}
  .gw.gu{color:#ff7a9c;background:rgba(255,122,156,.12);border-color:rgba(255,122,156,.35)}
  .gw.wi{color:#5ad1a5;background:rgba(90,209,165,.12);border-color:rgba(90,209,165,.35)}
  .gw0{font-size:11px;color:#6d798a}
  .tdt{font-size:11px;font-weight:800;padding:0 5px;border-radius:4px;line-height:17px;white-space:nowrap}
  .tdt.tq{color:#2a1d05;background:linear-gradient(135deg,#ffe08a,#e8c377)}
  .tdt.th{color:#08192a;background:#6ea8fe}
  .tdt.tm{color:#04150e;background:#7ee2a8}
  .tdt.te{color:#cfd8e4;background:#3a4452}
  .tdt i{font-style:normal;font-size:9.5px;opacity:.72;margin-right:3px}
  .cmp{display:inline-flex;align-items:center;gap:4px;font-size:11px;font-weight:800;padding:0 7px;
    line-height:19px;border-radius:999px;border:1px solid #2a3546;background:#151b24;color:#9fb3d1;white-space:nowrap}
  .cmp.r1{background:#3a2c12;border-color:#c99a3d;color:#ffd76a}
  .cmp.r2{background:#173225;border-color:#3b8b63;color:#8fe0a4}
  .cmp.r3{background:#1a2230;border-color:#3a4a63;color:#9fb3d1}
  .cmp.r4{color:#66707f;border-color:#26313f}
  .cmp.off{display:none}
  .cmp.in{position:static;margin-left:6px}
  .rsn{display:flex;flex-wrap:wrap;gap:4px;margin-top:5px}
  .rsn:empty{display:none}
  .rsn span{font-size:10.5px;line-height:17px;padding:0 5px;border-radius:4px;
    background:#171d27;border:1px solid #26313f;color:#9fb3d1;white-space:nowrap}
  .rsn span.c1{background:#2c2414;border-color:#6b5324;color:#ffd76a}
  /* 評級徽章改亮底深字（UI標準 grade_badge） */
  .gd2{padding:0 7px 0 5px;line-height:19px;font-size:11.5px;border:1px solid transparent;
    border-radius:999px;background:var(--panel2);box-shadow:none}
  .gd2 .ai,.gd2 .ai.r1,.gd2 .ai.r2,.gd2 .ai.r3,.gd2 .ai.r4{color:inherit;text-shadow:none;font-size:11px}
  .gd2 .gg{font-size:12px;font-weight:800}
  .md .mc .gd2.in{display:none}
  .gd2 .sc{font-size:10.5px}
  .gd2 .rl{font-size:10.5px;border-left:1px solid rgba(0,0,0,.22)}
  .gd2.S{background:#e8c377;border-color:#e8c377}
  .gd2.S .gg,.gd2.S .sc,.gd2.S .rl{color:#1b1300}
  .gd2.A{background:#63d29a;border-color:#63d29a}
  .gd2.A .gg,.gd2.A .sc,.gd2.A .rl{color:#031a10}
  .gd2.B{background:#6ea8fe;border-color:#6ea8fe}
  .gd2.B .gg,.gd2.B .sc,.gd2.B .rl{color:#04121f}
  .gd2.C{background:#20242f;border-color:#3a4258}
  .gd2.C .gg,.gd2.C .sc,.gd2.C .rl{color:#c8d1e0}
  .sire{font-size:11px;line-height:17px;padding:0 5px;border-radius:4px;border:1px solid transparent}
  .sire.S{background:#e8c377;color:#1b1300;border-color:#e8c377}
  .sire.A{background:#63d29a;color:#031a10;border-color:#63d29a}
  .sire.B{background:#6ea8fe;color:#04121f;border-color:#6ea8fe}
  .sire.C{background:#20242f;color:#c8d1e0;border-color:#3a4258}
  .sire.none{background:#1a2029;color:#6d798a;border-color:#2f3846}
  .skl{font-size:12px;padding:2px 7px}
  #toast{font-size:12.5px;padding:7px 14px;background:#3a2f18;color:#e8c377}
  .alS,.alA,.alB,.alC,.alD,.alE,.alF,.alG{font-size:12.5px}
  /* ===== 繼承概率 / 保存 ===== */
  .pvb{margin:16px 0 0;border:1px solid #232c3a;border-radius:14px;background:#131820;padding:15px 18px}
  .pvb h4{margin:0 0 11px;font-size:14px;color:#c8d1e0}
  .pvb h4 i{font-style:normal;color:#6d798a;font-size:11.5px;margin-left:8px}
  .pvgrid{display:flex;flex-wrap:wrap;gap:10px}
  .pvt{flex:0 0 auto;border:1px solid #232c3a;border-radius:10px;background:#171d27;padding:8px 13px;min-width:132px}
  .pvt b{display:block;font-size:11.5px;color:#8b93a5;font-weight:600}
  .pvt em{font-style:normal;font-size:17px;font-weight:800;color:#e8c377}
  .pvt s{display:block;text-decoration:none;font-size:11px;color:#7d879b;margin-top:2px}
  .pvnote{font-size:11.5px;color:#6d798a;margin-top:11px;line-height:1.65}
  .savebar{display:flex;align-items:center;gap:14px;flex-wrap:wrap;margin:16px 0 4px}
  .svbtn{background:#1d3a2a;border:1px solid #3f7a58;color:#8ef0b6;font-size:14px;font-weight:700;
    padding:9px 18px;border-radius:10px;cursor:pointer}
  .svbtn:hover{background:#234934}
  .svbtn:disabled{opacity:.42;cursor:not-allowed}
  .svhint{font-size:12px;color:#6d798a}
  #svm{position:fixed;inset:0;background:rgba(0,0,0,.66);display:none;z-index:90;align-items:center;justify-content:center;padding:24px}
  #svm.on{display:flex}
  #svm .sb{background:#141a23;border:1px solid #2a3546;border-radius:16px;width:min(760px,100%);max-height:88vh;overflow:auto;padding:20px 22px}
  #svm h3{font-size:19px;margin:0 0 5px}
  #svm .sbd{font-size:12.5px;color:#8b93a5;margin-bottom:16px;line-height:1.6}
  .fr{display:grid;grid-template-columns:74px minmax(0,1fr);gap:8px 10px;align-items:center;margin-bottom:9px}
  .fr>label{font-size:12.5px;color:#8b93a5;text-align:right}
  .fr .fg{display:flex;gap:7px;flex-wrap:wrap}
  #svm select,#svm input[type=text]{background:#0f141b;border:1px solid #2a3546;color:#dbe6f5;border-radius:8px;
    font-size:13px;padding:6px 8px;min-width:0}
  #svm input[type=text]{flex:1 1 160px}
  .sfoot{display:flex;justify-content:flex-end;gap:10px;margin-top:18px;padding-top:15px;border-top:1px solid #232c3a}
  .sfoot button{font-size:13.5px;padding:8px 17px;border-radius:9px;cursor:pointer;border:1px solid #2a3546;background:#1a212b;color:#c8d1e0}
  .sfoot .ok{background:#1d3a2a;border-color:#3f7a58;color:#8ef0b6;font-weight:700}

  .svmore{background:#1a212b;border:1px dashed #33445c;color:#9fb3d1;border-radius:8px;
    padding:6px 12px;font-size:12.5px;cursor:pointer}
  .svmore:hover{border-color:#5c7ba0;color:#dbe6f5}
  .svcap{font-size:11.5px;color:#6d798a;margin-left:8px}

  .svimp{display:flex;align-items:center;gap:10px;margin:0 0 12px;flex-wrap:wrap}
  .ocrbox{display:none;margin:0 0 12px;border:1px solid #2a3546;border-radius:12px;background:#0f141b;padding:10px 12px}
  .ocrbox.on{display:block}
  .ocrhead{display:flex;align-items:center;gap:9px;margin-bottom:8px;flex-wrap:wrap}
  .ocrhead b{font-size:13px;color:#e8ebf0}
  .ocrhead span{flex:1;color:#6d798a;font-size:11.5px;min-width:150px}
  .ocrlist{max-height:230px;overflow:auto}
  .ocrow{display:flex;align-items:center;gap:8px;padding:5px 0;border-bottom:1px solid #1b2431}
  .ocrow:last-child{border-bottom:0}
  .ockind{font-size:10.5px;padding:1px 7px;border-radius:5px;min-width:30px;text-align:center;flex:0 0 auto}
  .ocfix{display:flex;align-items:center;color:#8b93a5;font-size:12px;padding:0 6px}
  .ocnm{flex:1;min-width:90px;background:#111823;border:1px solid #26313f;color:#dbe6f5;border-radius:7px;padding:4px 8px;font-size:12.5px}
  .ocrow select{background:#111823;border:1px solid #26313f;color:#dbe6f5;border-radius:7px;padding:4px 6px;font-size:12.5px}

  /*PARFAC*/
  .sfl{display:flex;flex-wrap:wrap;gap:5px;margin:8px 0 0;padding:0 12px}
  .sfc{font-size:10.5px;padding:2px 8px;border-radius:6px;border:1px solid #2a3546;background:#141a23;color:#9fabbd}
  .sfc.q{color:#7fc7ff;border-color:#24476b}
  .sfc.r{color:#ff9ba0;border-color:#5c2a2f}
  .sfc.w{color:#c8d1e0;border-color:#39424f}
  .sfc.g{color:#8ef0b6;border-color:#2c5540}
  .facmd{position:fixed;inset:0;background:rgba(6,9,13,.78);display:none;align-items:center;justify-content:center;z-index:90}
  .facmd.on{display:flex}
  .facmd .mbox{background:#11161d;border:1px solid #263143;border-radius:14px;width:1260px;max-width:96vw;
    max-height:92vh;display:flex;flex-direction:column;overflow:hidden}
  .facmd .mh{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:14px 18px;
    border-bottom:1px solid #1b2431;flex:none}
  .facmd .mh h3{font-size:15px;margin:0;color:#e8ebf0}
  .facmd .mclose{background:#1b2431;border:1px solid #2f3d52;color:#8b93a5;border-radius:7px;
    padding:4px 10px;cursor:pointer}
  .faccols{display:flex;flex-direction:column;gap:12px;padding:14px 16px;overflow:hidden;flex:1;min-height:0}
  .facrow{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;flex:1 1 0;min-height:0}
  .facrow.pair{grid-template-columns:repeat(4,minmax(0,1fr))}
  @media(max-width:1080px){.facrow,.facrow.pair{grid-template-columns:1fr}}
  .faccol{border:1px solid #2a3546;border-radius:12px;display:flex;flex-direction:column;overflow:hidden;min-width:0;min-height:0}
  .faccol.tgt{background:#171207;border-color:#7d5c22}
  .faccol.own{background:#0b151d;border-color:#245266}
  .faccol.bor{background:#160e18;border-color:#5a2f55}
  .fch{display:flex;align-items:center;gap:8px;padding:9px 12px;border-bottom:1px solid rgba(255,255,255,.07);flex:none}
  .fchav{width:24px;height:30px;object-fit:cover;border-radius:5px;flex:none;background:#1a212b}
  .fch b{font-size:12.5px;flex:none}
  .faccol.tgt .fch b{color:#f0c977}
  .faccol.own .fch b{color:#7fc7e8}
  .faccol.bor .fch b{color:#e2a3d8}
  .fch span{font-size:11px;color:#a7b3c3;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;flex:1;min-width:0}
  .fch i{font-style:normal;font-size:10.5px;color:#6d798a;flex:none}
  .fcb{padding:10px 12px;overflow:auto;max-height:none;flex:1 1 auto;min-height:0}
  .fcb .fr{display:flex;flex-direction:column;align-items:stretch;gap:4px;margin:0 0 9px}
  .fcb .fr label{font-size:11px;color:#7f8b9c;text-align:left}
  .fcb .fg{display:flex;gap:6px;width:100%;flex-wrap:nowrap}
  .fcb input[type=text]{flex:1;min-width:0;background:#0b1017;border:1px solid #2a3546;color:#dbe6f5;
    border-radius:7px;padding:5px 8px;font-size:12px}
  .fcb select{background:#0b1017;border:1px solid #2a3546;color:#dbe6f5;border-radius:7px;
    padding:5px 6px;font-size:12px;min-width:0}
  .fcb .addw{margin-top:2px;font-size:11px;background:#141d29;border:1px solid #2c3a4c;color:#8fb3d9;
    border-radius:7px;padding:5px 9px;cursor:pointer;align-self:flex-start}
  .fwbox{position:relative;flex:1;min-width:0;display:block}
  .fwbox input{width:100%}
  .fwc{display:none;position:absolute;z-index:40;left:0;right:0;top:100%;margin-top:3px;max-height:216px;overflow:auto;
    background:#0d131b;border:1px solid #2f3d52;border-radius:8px;box-shadow:0 10px 26px rgba(0,0,0,.55)}
  .fwc.on{display:block}
  .fwc b{display:block;padding:5px 9px;font-size:11.5px;font-weight:400;color:#c8d1e0;cursor:pointer;
    white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  .fwc b:hover{background:#1b2836;color:#8ff2ba}
  .fwc em{font-style:normal;color:#8ff2ba}
  .fcb .addw:hover{border-color:#4a6a92;color:#cfe2ff}
  .facfoot{display:flex;align-items:center;justify-content:space-between;gap:14px;padding:12px 18px;
    border-top:1px solid #1b2431;flex:none}
  .fachtip{font-size:11.5px;color:#6d798a;line-height:1.6}
  .fachtip.warn{color:#e8c377;font-weight:600}
  .facok{background:#2f6b4a;border:1px solid #3f8a5e;color:#d8ffe9;border-radius:8px;padding:7px 18px;
    cursor:pointer;font-size:13px;flex:none}
  .facok:hover{background:#377a55}
  .svbtn.ghost{background:#161f2b;border-color:#33465e;color:#a8c6e6;font-weight:600}
  .svbtn.ghost:hover{background:#1d2937}
  .svbtn.gold{background:#3a2f16;border:1px solid #8a6a2c;color:#f0d9a8;font-weight:700}
  .svbtn.gold:hover{background:#4a3c1c;border-color:#c99b3e}
  .svbtn.gold i{font-style:normal;font-size:11px;background:#8a6a2c;color:#241d10;border-radius:999px;padding:1px 7px;margin-left:5px}
  .pcact{display:flex;gap:6px;margin-top:7px;flex-wrap:wrap}
  .pcact button{font-size:11px;padding:3px 9px;border-radius:6px;border:1px solid #2f3d52;background:#151e29;
    color:#a8c6e6;cursor:pointer}
  .pcact button:hover{border-color:#4a6a92;color:#dbe9ff;background:#1c2836}
  .pcact button[data-pdbact="del"]{border-color:#5a2f38;color:#e2a3a3}
  .pcact button[data-pdbact="del"]:hover{background:#3a1d23;border-color:#8a3f4c;color:#ffb9b9}
  .pcact button[data-pdbact="edit"]{border-color:#3f5a34;color:#b9e2a3}
  .pcact button[data-pdbact="edit"]:hover{background:#22301a;border-color:#5f8a4a;color:#d6ffb9}
  .pcact .pclk{display:inline-flex;align-items:center;gap:3px;font-size:11px;padding:3px 9px;border-radius:6px;
    border:1px dashed #3a4a5f;color:#8fa3b8;background:#101823;cursor:default;user-select:none}

  /*IMP-OCR*/
  .impbox{border:1px solid rgba(201,161,74,.52);background:linear-gradient(180deg,rgba(201,161,74,.085),rgba(201,161,74,.045));
    border-radius:12px;padding:12px 14px;margin:0 0 16px;
    cursor:pointer;outline:none;transition:border-color .18s,background .18s,box-shadow .18s}
  .impbox:hover{border-color:rgba(201,161,74,.82);background:linear-gradient(180deg,rgba(201,161,74,.115),rgba(201,161,74,.065))}
  .impbox.armed{border-color:#c9a14a;background:linear-gradient(180deg,rgba(201,161,74,.16),rgba(201,161,74,.1));box-shadow:0 0 0 3px rgba(201,161,74,.14)}
  .impbox.armed.dragover{border-color:#f0cc6b;background:rgba(201,161,74,.17);box-shadow:0 0 0 4px rgba(240,204,107,.22)}
  .impbox.loaded{border-color:#3fbf9a;background:rgba(63,191,154,.08)}
  .impbox.loaded.armed{border-color:#5fd4b0;background:rgba(63,191,154,.12);box-shadow:0 0 0 3px rgba(63,191,154,.14)}
  .imph{display:flex;align-items:center;gap:9px;flex-wrap:wrap}
  .imph b{font-size:13px;color:#f0e0b8;transition:color .18s}
  .impbox.armed .imph b{color:#f0cc6b}
  .impbox.loaded .imph b{color:#7ee0c0}
  .imph span{flex:1;min-width:180px;font-size:11.5px;color:#a2906c;line-height:1.6;transition:color .18s}
  .impbox.armed .imph span{color:#e3c987}
  .impbox.loaded .imph span{color:#8fd9c2}
  .impbox.armed #imptip::before{content:"";display:inline-block;width:2px;height:12px;background:#f0cc6b;
    margin-right:5px;vertical-align:-1px;border-radius:1px;animation:impcaret 1.05s step-end infinite}
  @keyframes impcaret{0%,49%{opacity:1}50%,100%{opacity:0}}
  .impq{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}
  .impq:empty{display:none}
  .impthumb{position:relative;width:100px;height:62px;border-radius:8px;overflow:hidden;border:1px solid #2a3546;background:#0b1017}
  .impthumb img{width:100%;height:100%;object-fit:cover;display:block}
  .impthumb i{position:absolute;top:3px;right:3px;width:17px;height:17px;border-radius:50%;background:#8a2f3a;
    color:#fff;font-size:12px;line-height:17px;text-align:center;cursor:pointer;font-style:normal}
  .impres{margin-top:12px;display:flex;flex-direction:column;gap:10px}
  .impres:empty{display:none}
  .impg{border:1px solid #2a3546;border-radius:10px;padding:9px 11px;background:#0f141b}
  .pc{display:flex;gap:10px;align-items:flex-start;border:1px solid #2a3546;border-left:3px solid #33445c;
      border-radius:10px;padding:9px 11px;margin-bottom:8px;background:#0f141b;cursor:pointer}
  .pc:hover{border-color:#476b93;background:#131a24}
  .pc[data-src="mem"]{border-left-color:#3f8f63}
  .pc[data-src="manual"]{border-left-color:#c9962f}
  .pc[data-src="friend"]{border-left-color:#d15f96}
  .pcsrc{display:inline-flex;align-items:center;gap:3px;font-size:10.5px;font-weight:700;line-height:17px;
    border-radius:5px;padding:1px 7px;white-space:nowrap;flex:none}
  .pcsrc.mem{color:#9fe8bd;background:#12261b;border:1px solid #2f6a45}
  .pcsrc.manual{color:#f0d9a8;background:#3a2f16;border:1px solid #8a6a2c}
  .pcsrc.friend{color:#ffd1e6;background:#351526;border:1px solid #9a3f6d}
  .slot .sh .pcsrc{font-size:10px;line-height:16px;padding:1px 6px;margin-left:4px;vertical-align:1px}
  .pc .av{width:56px;height:56px;border-radius:8px;object-fit:cover;flex:0 0 auto;background:#1b2431}
  .pc .pcb{min-width:0;flex:1}
  .pc .pcn{display:flex;align-items:baseline;gap:6px;flex-wrap:wrap}
  .pc .pcn b{font-size:14px;color:#e8ebf0}
  .pc .pcn .ti{font-size:11.5px;color:#8e9bb0}
  .pc .pcn em{margin-left:auto;font-style:normal;font-size:11px;color:#6d798a}
  .pc .pcs{display:flex;gap:14px;margin:5px 0 4px;font-size:12px;color:#9fb0c6;flex-wrap:wrap}
  .pc .pcs.gp{color:#b9a06a;font-size:11px;margin:0 0 5px}
  .impgh{display:flex;align-items:center;gap:10px;margin-bottom:8px;flex-wrap:wrap}
  .impu{font-size:11px;font-weight:700;color:#8fb8e8;background:#152131;border:1px solid #2f4a68;
    border-radius:6px;padding:2px 8px;letter-spacing:.4px}
  .impu.ok{color:#9fe8bd;background:#12261b;border-color:#2f6a45}
  .impu.bad{color:#f0a3a3;background:#2a1618;border-color:#6a3038}
  .impgh img{width:92px;height:56px;object-fit:cover;border-radius:6px;border:1px solid #26313f}
  .impgh select{background:#111823;border:1px solid #26313f;color:#dbe6f5;border-radius:7px;padding:4px 8px;font-size:12.5px}
  .impn{font-size:11.5px;color:#6d798a}
  .improws{display:flex;flex-wrap:wrap;gap:6px}
  .impi{font-size:11.5px;padding:3px 9px;border-radius:6px;border:1px solid #2a3546;background:#141a23;
    color:#c8d1e0;cursor:pointer;user-select:none}
  .impi em{font-style:normal;font-weight:600;margin-right:2px}
  .impi.off{opacity:.35;text-decoration:line-through}
  .impfoot{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-top:4px}
  /*IMP-OCR2*/
  .impi{display:inline-flex;align-items:center;gap:4px;cursor:default;user-select:none}
  .impi .imck{margin:0 1px 0 0;cursor:pointer}
  .isn{background:#0b1017;border:1px solid #26313f;color:#dbe6f5;border-radius:6px;padding:2px 5px;font-size:11.5px;width:104px}
  .iss{background:#0b1017;border:1px solid #26313f;color:#dbe6f5;border-radius:6px;padding:2px 4px;font-size:11.5px}
  .isfix{font-size:11.5px;color:#9aa6b6}


.gps{margin-top:12px}
.gph{display:flex;align-items:baseline;gap:10px;margin:0 2px 8px}
.gph b{font-size:13.5px;color:#e8c377;letter-spacing:.04em}
.gph span{font-size:11.5px;color:#7b8494}
.grow{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}
@media(max-width:980px){.grow{grid-template-columns:repeat(2,minmax(0,1fr))}}
.slot.gp{background:rgba(232,195,119,.045);border-color:rgba(232,195,119,.16)}
.slot.gp .sh b{font-size:12.5px}
.slot.gp .sh span{font-size:10.5px}
.slot.gp:hover{border-color:rgba(232,195,119,.42)}
.faccol.g1,.faccol.g2,.faccol.g3,.faccol.g4{background:rgba(232,195,119,.045);border-color:rgba(232,195,119,.18)}

.gpmini{display:flex;gap:9px;align-items:center;padding:2px 0 6px}
.gpmini .av{width:44px;height:44px;border-radius:8px;object-fit:cover;flex:0 0 44px}
.gpn{min-width:0}
.gpn b{display:block;font-size:13px;color:#e6e9f0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.gpn i{display:block;font-size:10.5px;color:#8b93a5;font-style:normal;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.gpnof{font-size:11px;color:#6d7688;padding:2px 0}
.slot.gp .sfl{margin-top:2px}
.slot.gp .sfc{font-size:10px;padding:1px 5px}
</style>__SEARCHJS__</head><body>
<h1>種馬配型<span>庫</span></h1>
<div class="sub">
  <span class="badge">點格子選馬</span><span class="badge">父母取全服 219</span><span class="badge">祖父母手動可改</span><span class="badge">固有＋白技可繼承</span><span class="badge">__UPDATED__</span>
  上方三格：左「待練馬娘」為自有的育成目標，中「父母A」、右「父母B」為雙親（可選台服全量 219 張衣裝）。下方四格是祖父母：祖父1／2 屬父母A，祖父3／4 屬父母B，可手動指定並各自編輯因子。選齊後輸出三代血統相性、可提升適性、可繼承技能與六位因子合計命中率，並把「目標＋父母＋祖父母」整棵血統存進「種馬庫」。
</div>

<div class="plan off" id="plan">
  <span class="pl-t">預定腳質</span>
  <div class="plans" id="plans"></div>
  <span class="cur" id="plcur">未選目標</span>
</div>

<div class="impbox" id="impbox" tabindex="0">
  <div class="imph">
    <b>因子截圖匯入</b>
    <span id="imptip">貼上（Ctrl+V）或選圖，可一次多張：待練馬娘、父母A／B、祖父1–4 各自截一張。貼完按「開始識別」，再確認歸屬。</span>
    <button type="button" class="svmore" id="impfilebtn">選擇圖片</button>
    <input type="file" id="impfile" accept="image/*" multiple hidden>
    <button type="button" class="svmore" id="imprun">開始識別</button>
    <button type="button" class="svmore" id="impclear">清空</button>
  </div>
  <div class="impq" id="impq"></div>
  <div class="impres" id="impres"></div>
</div>
<div class="slots">
  <div class="slot tgt vacant" id="slot-tgt" data-open="tgt"><div class="sh"><b>待練馬娘</b><span>育成目標</span></div><div class="uiempty big">點此選馬</div></div>
  <div class="slot own vacant" id="slot-own" data-open="own"><div class="sh"><b>父母A</b><span>雙親之一</span></div><div class="uiempty big">點此選馬</div></div>
  <div class="slot bor vacant" id="slot-bor" data-open="bor"><div class="sh"><b>父母B</b><span>雙親之一</span></div><div class="uiempty big">點此選馬</div></div>
</div>
<div class="gps">
  <div class="gph"><b>祖父母</b><span>祖父1／2 屬父母A　·　祖父3／4 屬父母B　·　可手動指定，各自編輯因子</span></div>
  <div class="grow">
    <div class="slot gp vacant" id="slot-g1" data-gp="g1"><div class="sh"><b>祖父1</b><span>父母A之父</span></div><div class="uiempty big">點此選馬</div></div>
    <div class="slot gp vacant" id="slot-g2" data-gp="g2"><div class="sh"><b>祖父2</b><span>父母A之母</span></div><div class="uiempty big">點此選馬</div></div>
    <div class="slot gp vacant" id="slot-g3" data-gp="g3"><div class="sh"><b>祖父3</b><span>父母B之父</span></div><div class="uiempty big">點此選馬</div></div>
    <div class="slot gp vacant" id="slot-g4" data-gp="g4"><div class="sh"><b>祖父4</b><span>父母B之母</span></div><div class="uiempty big">點此選馬</div></div>
  </div>
</div>

<div class="res" id="res"><div class="uiempty big">先選「待練馬娘」，再選父母A／父母B</div></div>
<div class="pvb" id="pvb">
  <h4>繼承命中率 <i>公式：基礎率 ×（1＋相性÷100）；祖父母再 ×0.5</i></h4>
  <div class="pvgrid" id="pvgrid"><div class="pvnote">選齊待練馬娘與兩位父母後顯示。</div></div>
  <div class="pvnote" id="pvnote"></div>
</div>
<div class="savebar">
  <button class="svbtn" id="btnsave" disabled>保存培育結果到「種馬庫」</button>
  <button class="svbtn gold" id="btnpdb">🗂 種馬庫管理 <i id="pdbbadge">0</i></button>
  <button class="svbtn ghost" id="btnfac3">✎ 編輯七匹因子</button>
  <span class="svhint" id="svhint">需在本地服務（127.0.0.1:8472）下打開才能寫入資料庫。</span>
</div>

<div id="svm"><div class="sb">
  <h3>保存培育結果</h3>
  <div class="sbd" id="svwho"></div>
  <div class="fr"><label>存入</label><div class="fg"><div class="btns" id="svlib">
    <button type="button" data-lib="own" class="on">自有庫</button>
    <button type="button" data-lib="friend">朋友庫（朋友的種馬）</button>
  </div></div></div>
  <div class="fr"><label>備註</label><div class="fg"><input type="text" id="fnote" placeholder="例：本代只追深呼吸"></div></div>
  <div class="sfoot">
    <button id="svcancel">取消</button>
    <button id="svnew">另存新的一筆</button>
    <button class="ok" id="svgo">寫入資料庫</button>
  </div>
</div></div>


<div class="note">
  <ul>
    <li><b>評級（S/A/B/C）</b>：只算「可提升適性＋可繼承技能」，不含相性。以當前「待練馬娘」與「預定腳質」即時重算，換目標或換腳質評級就會變。目標取自自有庫（47 匹），父母與祖父母取自台服全量（219 張），評級按各自所在池分位現算。</li>
    <li><b>分級方式</b>：改用池內分位，不設絕對分數線。自有庫內部排名，S 取前 10%、A 前 30%、B 前 55%、其餘 C，S 的稀有度不隨目標漂移。</li>
    <li><b>適性提升</b>：只看預定腳質的三項（場地／距離／腳質），差距越大邊際越小（差 1 檔 5 分、2 檔 4 分、3 檔 3 分、4 檔 2 分、5 檔以上 1 分）；目標已是 S 的項不計；把 D 以下補到 B 以上額外加 1 分。</li>
    <li><b>可繼承技能</b>：距離、腳質、場地三種條件都校驗；按單條價值排序，前 6 條計全分，其餘每條封頂 1 分；事件技能按 0.4 倍計（是否可作因子未核實）。</li>
    <li><b>列表排序與符號</b>：選定待練馬娘後，父母候選預設按「默契優先」排：只顯示 ◎／○／△ 圖示（不顯示內部分數）；同檔再按技能契合度與因子排序。自有庫／朋友庫用實際三代血統合計；只選了一位父母時顯示「與最佳搭檔可達」的檔位，選齊兩位後改為完整合計。全服全庫只算角色關係，標「下限」。全部結果不含賽事重疊，僅作選父母排序參考。</li>
    <li><b>排序模式</b>：預設「默契優先」；另可切「綜合推薦」（同默契檔位內先比可繼承技能契合度、再因子）、「技能優先」（先比契合技能分，仍受默契檔位約束）、「因子優先」（先比因子分，仍受默契檔位約束）。頁面不顯示默契分數，分數只在工具內部用來排序。</li>
    <li><b>血統相性（△◯◎）</b>：取自 GameTora 相性關係表，同關係組的馬娘累加組點數；三代相性只算三匹都共通的組分。頁面只顯示 ◎／○／△，不顯示數字，也不含賽事重疊。</li>
    <li><b>預定腳質</b>：選定待練馬娘後，枚舉所有「場地×距離×腳質」適性 C 以上的可行組合（不足時放寬到 D），每種組合單獨算一次全池分數，取其前 5 名的均分作為該腳質的綜合評分——技能條件隨腳質變化，所以技能也會影響排序。按綜合分分檔 S/A/B/C，點任一腳質即切換，全表評級、分數、排序同步重算。</li>
    <li><b>篩選口徑</b>：距離、腳質為該適性 C 以上，場地為草地 B＋／沙地 B＋；評級篩選只有 S/A/B/C 四檔。</li>
  </ul>
</div>
<footer>資料來源：GameTora characters.json（release_zh_tw 判台服實裝）＋ 自有庫 馬娘庫.json __OWNCNT__ 匹；種馬評級覆蓋自有庫 __RATECNT__ 匹。位置傾向為非官方推測：自有庫讀 馬娘庫.json → tendency，全池（含未持有衣裝）按固有技能描述即時推定。</footer>

__MODALS__

<div id="skpop"><b></b><span></span></div>

<script id="DATA" type="application/json">__DATA__</script>
<script id="REL" type="application/json">__REL__</script>
<script>
  const DATA = JSON.parse(document.getElementById('DATA').textContent);
  if (!DATA.bor) DATA.bor = DATA.own;   // bor 與 own 是同一份全量池，只存一份省 510KB
  if (!DATA.tgt) DATA.tgt = DATA.own;
  const RK = {S:7,A:6,B:5,C:4,D:3,E:2,F:1,G:0};
  const DN = {d1:'短距離', d2:'一哩', d3:'中距離', d4:'長距離'};
  const RN = {s1:'領頭', s2:'前列', s3:'居中', s4:'後追'};
  const ST = {own:{src:'all',d:'all',r:'all',f:'all',g:'all',q:'',o:'compat'}, bor:{src:'all',d:'all',r:'all',f:'all',g:'all',q:'',o:'compat'}, tgt:{src:'all',d:'all',r:'all',f:'all',g:'all',q:''}};
  const SORTM = {compat:'默契優先', rec:'綜合推薦', skill:'技能優先', factor:'因子優先'};
  var PARENTS = [];
  var LISTCACHE = {};
  const SEL = {own:null, bor:null, tgt:null, g1:null, g2:null, g3:null, g4:null};
  let GSLOT = null;
  var SLOTNAME = {tgt:'待練馬娘', own:'父母A', bor:'父母B', g1:'祖父1', g2:'祖父2', g3:'祖父3', g4:'祖父4'};

  /* ================= 相對待練馬娘的動態評分 v24 ================= */
  let PLAN = null, PLANS = [];
  let THELD = new Set();

  /* 枚舉可行腳質（場地/距離/腳質適性 C 以上），每種算「該腳質下全池前 5 名單卡均分」 */
  function computePlans(t){
    THELD = new Set((t.sk || []).map(function(s){ return String(s[0]); }));
    function enumAt(min){
      const out = [];
      ['turf', 'dirt'].forEach(function(f){
        if ((RK[t[f]] || 0) < min) return;
        for (let di = 1; di <= 4; di++){
          const dk = 'd' + di;
          if ((RK[t[dk]] || 0) < min) continue;
          for (let ri = 1; ri <= 4; ri++){
            const sk_ = 's' + ri;
            if ((RK[t[sk_]] || 0) < min) continue;
            const pl = {f: f, d: dk, r: sk_}, pm = pmOf(pl), arr = [];
            ['own', 'bor'].forEach(function(w){
              (DATA[w] || []).forEach(function(c){
                if (String(c.ch) === String(t.ch)) return;
                arr.push(rawOf(c, t, pl, pm));
              });
            });
            arr.sort(function(a, b){ return b - a; });
            const top = arr.slice(0, 5);
            const avg = top.reduce(function(a, b){ return a + b; }, 0) / (top.length || 1);
            /* 自身適性為主（能不能跑），父母池質量為輔（能補多少） */
            const self = (RK[t[f]] || 0) + (RK[t[dk]] || 0) + (RK[t[sk_]] || 0);
            out.push({pl: pl, sc: Math.round((self * 3 + avg) * 10) / 10});
          }
        }
      });
      return out;
    }
    let out = enumAt(4);                 // 先要 C 以上
    if (!out.length) out = enumAt(3);    // 沒有就放寬到 D
    out.sort(function(a, b){ return b.sc - a.sc; });
    const n = out.length || 1;
    out.forEach(function(o, i){
      const p = i / n;
      o.g = p < 0.25 ? 'S' : p < 0.50 ? 'A' : p < 0.80 ? 'B' : 'C';
    });
    return out;
  }
  function rebuildPlans(){
    const t = SEL.tgt;
    PLANS = t ? computePlans(t) : [];
    PLAN = PLANS.length ? PLANS[0].pl : null;
  }
  function maskOf(k){ return 1 << (parseInt(k.slice(1), 10) - 1); }
  function pmOf(o){ return [maskOf(o.d), maskOf(o.r), o.f === 'dirt' ? 2 : 1]; }

  /* 適性提升：差距越大邊際越小；目標已 S 無法再升 */
  function aptGain(tv, cv){
    if (tv >= 7 || cv <= tv) return 0;
    const g = cv - tv;
    let s = g === 1 ? 5 : g === 2 ? 4 : g === 3 ? 3 : g === 4 ? 2 : 1;
    if (tv <= 4 && cv >= 5) s += 1;
    return s;
  }
  /* 相性：10 項適性接近度，僅展示，不進評級分 */
  function nearOf(a, b){
    let n = 0;
    ITEMS.forEach(function(it){
      const d = Math.abs((RK[a[it[1]]] || 0) - (RK[b[it[1]]] || 0));
      if (d === 0) n += 2; else if (d === 1) n += 1.2;
    });
    return n;
  }
  function aidOf(n){ return n >= 12 ? ['◎', 'r1'] : n >= 9 ? ['○', 'r2'] : n >= 6 ? ['△', 'r3'] : ['▲', 'r4']; }

  /* ===== GameTora 血統相性（同組累加點數；不含祖父母與賽事重疊） ===== */
  const RELG = (JSON.parse(document.getElementById('REL').textContent).groups) || [];
  const RELC = (JSON.parse(document.getElementById('REL').textContent).cid2char) || {};
  const RELIDX = new Map();
  const RELSET = new Map();
  RELG.forEach(function(g, i){
    g[1].forEach(function(id){
      const k = String(id);
      if (!RELIDX.has(k)) RELIDX.set(k, []);
      RELIDX.get(k).push(i);
    });
  });
  RELIDX.forEach(function(arr, k){ RELSET.set(k, new Set(arr)); });
  function charOf(x){
    if (x == null) return '';
    if (typeof x === 'object') return charOf(x.ch != null ? x.ch : (x.char_id != null ? x.char_id : (x.card_id != null ? x.card_id : '')));
    var s = String(x);
    if (RELC[s] != null) return String(RELC[s]);
    return s;
  }
  function relScore(a, b){
    a = charOf(a); b = charOf(b);
    if (!a || !b || a === b) return 0;
    const ga = RELIDX.get(a), gb = RELSET.get(b);
    if (!ga || !gb) return 0;
    let s = 0;
    for (let i = 0; i < ga.length; i++) if (gb.has(ga[i])) s += RELG[ga[i]][0];
    return s;
  }
  /* 三代相性：只算三匹都共通的組分（不含賽事重疊；任何同名＝0） */
  function relScore3(a, b, c){
    a = charOf(a); b = charOf(b); c = charOf(c);
    if (!a || !b || !c || a === b || a === c || b === c) return 0;
    const ga = RELIDX.get(a), sb = RELSET.get(b), sc = RELSET.get(c);
    if (!ga || !sb || !sc) return 0;
    let s = 0;
    for (let i = 0; i < ga.length; i++) if (sb.has(ga[i]) && sc.has(ga[i])) s += RELG[ga[i]][0];
    return s;
  }
  function relSym(n){ return n > 150 ? ['◎', 'r1'] : n > 50 ? ['○', 'r2'] : ['△', 'r3']; }
  function relRank(n){ return n > 150 ? 3 : n > 50 ? 2 : 1; }

  /* 技能：距離/腳質/場地三重條件；前 6 條計全分，其餘封頂 1；事件技能降權 */
  function skScore(c, pm){
    const dm = pm[0], rm = pm[1], gm = pm[2], arr = [];
    (c.sk || []).forEach(function(s){
      if (THELD.has(String(s[0]))) return;
      const sdm = s[2] || 0, srm = s[3] || 0, sgm = s[4] || 0;
      const fit = (sdm === 0 || (sdm & dm)) && (srm === 0 || (srm & rm)) && (sgm === 0 || (sgm & gm));
      const inf = SKDB[s[0]] || [];
      let v = fit ? (inf[2] ? 10 : 5) : 0;
      if (s[1] === 'u') v += 6;
      if (!fit && v > 1) v = 1;
      if (s[1] === 'e') v = Math.round(v * 0.4);
      arr.push(v);
    });
    arr.sort(function(a, b){ return b - a; });
    let sum = 0;
    arr.forEach(function(v, i){ sum += i < 6 ? v : Math.min(v, 1); });
    return sum;
  }

  function rawOf(c, t, pl, pm){
    if (!t || !c || !pl || String(c.ch) === String(t.ch)) return null;
    let apt = 0;
    [pl.f, pl.d, pl.r].forEach(function(k){ apt += aptGain(RK[t[k]] || 0, RK[c[k]] || 0); });
    return apt + skScore(c, pm);
  }
  /* 評級改池內名次：每庫各自排名，同分同名次，S 固定佔前 10% */
  function gradeByRank(pool){
    const n = pool.length || 1;
    pool.forEach(function(c){
      const p = c._r / n;
      c._g = p < 0.10 ? 'S' : p < 0.30 ? 'A' : p < 0.55 ? 'B' : 'C';
    });
  }

  /* ===== Q169：三代血統相性＋父母/祖父母G1共同勝鞍（培育前）＋默契／技能／因子排序 ===== */
  var FACT_W = {'速度':10, '力量':8, '持久力':6, '意志力':4, '智力':4};
  function g1Overlap(a, b){
    if (!Array.isArray(a) || !Array.isArray(b)) return null;
    var set = {}, i, n = 0;
    for (i = 0; i < b.length; i++) set[String(b[i])] = 1;
    for (i = 0; i < a.length; i++) if (set[String(a[i])]) n++;
    return n * 3;  /* 目前版本：同一場G1重複只算1次，每場 +3 */
  }
  function recParentsChars(rec){
    var b = (rec && rec['血統']) || {}, A = b.A || {}, B = b.B || {};
    return [charOf(A.char_id != null ? A.char_id : A.card_id),
            charOf(B.char_id != null ? B.char_id : B.card_id)];
  }
  function cardParentsChars(c){
    if (!c) return ['', ''];
    if (c._rid){
      var p = parentById(c._rid);
      if (p) return recParentsChars(p);
    }
    var keys = ['own', 'bor'];
    for (var i = 0; i < keys.length; i++){
      var k = keys[i], x = SEL[k];
      if (x && String(x.cid || '') === String(c.cid || '') && String(x._rid || '') === String(c._rid || '')){
        return k === 'own' ? [charOf(SEL.g1), charOf(SEL.g2)] : [charOf(SEL.g3), charOf(SEL.g4)];
      }
    }
    return ['', ''];
  }
  function cardG1Own(c){ return (c && Array.isArray(c._g1)) ? c._g1 : null; }
  function cardG1Anc(c){
    if (c && c === SEL.own) return [SEL.g1 ? cardG1Own(SEL.g1) : null, SEL.g2 ? cardG1Own(SEL.g2) : null];
    if (c && c === SEL.bor) return [SEL.g3 ? cardG1Own(SEL.g3) : null, SEL.g4 ? cardG1Own(SEL.g4) : null];
    return (c && Array.isArray(c._ancG1)) ? c._ancG1 : [];
  }
  function sideCompat(tch, c){
    var ch = charOf(c), pp = cardParentsChars(c), p1 = pp[0], p2 = pp[1];
    var own = cardG1Own(c), anc = cardG1Anc(c);
    var r1 = g1Overlap(own, anc[0]);
    var r2 = g1Overlap(own, anc[1]);
    return {
      score: relScore(tch, ch) + relScore3(tch, ch, p1) + relScore3(tch, ch, p2)
             + (r1 || 0) + (r2 || 0),
      full: !!(p1 && p2 && r1 != null && r2 != null),
      race: (r1 || 0) + (r2 || 0)
    };
  }
  function recCardLite(p){
    return { cid: p.card_id, ch: p.char_id, _rid: p.id, _src: pdbSrc(p), name: p['角色名'] || '',
             _g1: (p['G1勝鞍'] != null ? p['G1勝鞍'] : null),
             _ancG1: [((p['血統'] || {}).A || {})['G1勝鞍'] != null ? ((p['血統'] || {}).A || {})['G1勝鞍'] : null,
                      ((p['血統'] || {}).B || {})['G1勝鞍'] != null ? ((p['血統'] || {}).B || {})['G1勝鞍'] : null] };
  }
  function pairFull(tch, aCard, bCard){
    var sa = sideCompat(tch, aCard), sb = sideCompat(tch, bCard);
    var ps = relScore(charOf(aCard), charOf(bCard));
    var pr = g1Overlap(cardG1Own(aCard), cardG1Own(bCard));
    return { score: sa.score + sb.score + ps + (pr || 0),
             full: sa.full && sb.full && pr != null,
             sideA: sa.score, sideB: sb.score, pair: ps, pairG1: pr };
  }
  function bestPartnerFor(rec, tch){
    var me = recCardLite(rec), best = null;
    PARENTS.forEach(function(q){
      if (!q || String(q.id) === String(rec.id)) return;
      if (charOf(q.char_id) === tch || charOf(q.char_id) === charOf(rec.char_id)) return;
      var r = pairFull(tch, me, recCardLite(q));
      if (!best || r.score > best.score) best = { score: r.score, full: r.full, name: q['角色名'] || '', src: pdbSrc(q), id: q.id };
    });
    return best;
  }
  function factorInfo(rec, pl){
    var f = (rec && rec['因子']) || {}, score = 0, labs = [];
    (f['青'] || []).forEach(function(x){
      if (x && x['項'] && x['★']){
        score += (FACT_W[x['項']] || 4) * (x['★'] || 0);
        labs.push(['青 ' + x['項'] + '★' + x['★'], x['項'] === '速度' ? 10 : (FACT_W[x['項']] || 4)]);
      }
    });
    if (f['赤'] && f['赤']['項'] && f['赤']['★']){
      var rn = f['赤']['項'], rs = f['赤']['★'] || 0;
      var hit = pl && (DN[pl.d] === rn || RN[pl.r] === rn);
      score += rs * (hit ? 8 : 3);
      labs.push(['赤 ' + rn + '★' + rs, hit ? 8 : 2]);
    }
    (f['白'] || []).forEach(function(x){ if (x && x['名'] && x['★']) score += (x['★'] || 0) * 1.5; });
    if (f['綠'] && f['綠']['★']) score += (f['綠']['★'] || 0) * 2;
    labs.sort(function(a, b){ return b[1] - a[1]; });
    return { score: score, labels: labs.slice(0, 2).map(function(x){ return x[0]; }) };
  }
  function skillInfo(card, t, pl, pm){
    if (!card || !t || !pl || !pm) return { score: 0, uni: 0, n: 0 };
    var held = t.sk ? new Set((t.sk || []).map(function(x){ return String(x[0]); })) : new Set();
    var uni = 0, n = 0;
    (card.sk || []).forEach(function(s){
      if (!s || s[0] == null) return;
      if (held.has(String(s[0]))) return;
      n++;
      if (s[1] === 'u') uni++;
    });
    return { score: skScore(card, pm), uni: uni, n: n };
  }
  function candFromEl(which, el){
    if (el.dataset.pid){
      var p = parentById(el.dataset.pid);
      if (!p) return null;
      var c = cardFromRec(p) || {};
      return { type: 'rec', rec: p, card: c, ch: charOf(p.char_id != null ? p.char_id : p.card_id), name: p['角色名'] || '' };
    }
    var card = findCard(which, el.dataset.cid);
    if (!card) return null;
    return { type: 'card', card: card, ch: charOf(card.ch != null ? card.ch : card.cid), name: card.name || '' };
  }
  function scoreFor(which, el){
    var t = SEL.tgt, tch = t ? charOf(t.ch != null ? t.ch : t.cid) : '';
    var c = candFromEl(which, el);
    if (!c) return null;
    var isG = !!GSLOT;
    var peerSlot = (which === 'own') ? 'bor' : 'own';
    var peer = (!isG && SEL[peerSlot] && SEL[peerSlot].ch != null) ? SEL[peerSlot] : null;
    var samePeer = !!(peer && charOf(peer.ch) === c.ch);
    var compatible = !!(t && tch && c.ch && c.ch !== tch && !samePeer);
    var cm = { score: 0, full: false, tier: 0, cls: 'r4', label: '—', title: '' };
    if (compatible){
      if (isG){
        var pslot = (GSLOT === 'g1' || GSLOT === 'g2') ? 'own' : 'bor';
        var pCard = SEL[pslot], pch = pCard ? charOf(pCard.ch != null ? pCard.ch : pCard.cid) : '';
        var v3 = pch ? relScore3(tch, pch, c.ch) : relScore(tch, c.ch);
        cm = { score: v3, full: !!(pch && c.ch), tier: 0, cls: 'r3', label: '三代',
               title: pch ? '三代血統相性' : '尚未選父母，單對血統相性' };
      } else {
        if (peer){
          var pc = sideCompat(tch, peer), cc = sideCompat(tch, c.card);
          var pair = relScore(c.ch, charOf(peer.ch != null ? peer.ch : peer.cid));
          var pairG1 = g1Overlap(cardG1Own(peer), cardG1Own(c.card));
          var total = cc.score + pc.score + pair + (pairG1 || 0);
          var full = cc.full && pc.full && pairG1 != null;
          var sym = relSym(total);
          cm = { score: total, full: full, tier: relRank(total), cls: sym[1],
                 label: sym[0] + (full ? '' : ' 下限'),
                 title: '與已選對側 ' + (peer.name || '') + ' 的雙親合計默契（含三代血統與G1共同勝鞍）' + (full ? '' : '；資料未齊為下限') };
        } else if (c.type === 'rec'){
          var best = bestPartnerFor(c.rec, tch);
          if (best){
            var bsym = relSym(best.score);
            cm = { score: best.score, full: best.full, tier: relRank(best.score), cls: bsym[1],
                   label: bsym[0] + (best.full ? '' : ' 下限'),
                   title: '與' + (best.src === 'friend' ? '朋友庫' : '自有庫') + '最佳搭檔「' + best.name
                     + '」的合計默契（含三代血統與G1共同勝鞍）' + (best.full ? '' : '（資料未齊，下限）') };
          } else {
            var s0 = sideCompat(tch, c.card), sy0 = relSym(s0.score);
            cm = { score: s0.score, full: s0.full, tier: relRank(s0.score), cls: sy0[1],
                   label: sy0[0] + (s0.full ? '' : ' 下限'), title: '單邊相性（含三代血統與G1共同勝鞍）' };
          }
        } else {
          var sc = sideCompat(tch, c.card), sy = relSym(sc.score);
          cm = { score: sc.score, full: sc.full, tier: relRank(sc.score), cls: sy[1],
                 label: sy[0] + (sc.full ? '' : ' 下限'),
                 title: '單邊相性（含三代血統與G1共同勝鞍）' + (sc.full ? '' : '；資料未齊僅下限') };
        }
      }
    }
    var sk = { score: 0, uni: 0, n: 0 };
    if (compatible && PLAN){ sk = skillInfo(c.card, t, PLAN, pmOf(PLAN)); }
    var fac = c.type === 'rec' ? factorInfo(c.rec, PLAN) : { score: 0, labels: [] };
    return { cm: cm, sk: sk, fac: fac, valid: compatible, isG: isG, name: c.name, ch: c.ch, type: c.type };
  }
  function setCardInfo(el, info, mode){
    var b = el.querySelector('[data-cmp]'), r = el.querySelector('[data-rsn]');
    if (b){
      if (!info || !info.valid){ b.className = 'cmp off'; b.textContent = ''; b.title = ''; }
      else { b.className = 'cmp ' + (info.cm.cls || 'r3'); b.textContent = info.cm.label; b.title = info.cm.title || ''; }
    }
    if (r){
      if (!info || !info.valid){ r.innerHTML = ''; return; }
      var chips = [];
      if (!info.isG && info.sk && info.sk.score > 0){
        chips.push('契合技能 ' + Math.round(info.sk.score) + (info.sk.uni ? '（固有' + info.sk.uni + '）' : ''));
      }
      if (info.fac && info.fac.labels.length) chips.push('因子 ' + info.fac.labels[0]);
      if (!chips.length && info.cm && info.cm.title) chips.push(info.cm.title);
      r.innerHTML = chips.slice(0, 2).map(function(s, i){
        return '<span' + (i === 0 ? ' class="c1"' : '') + '>' + esc(s) + '</span>';
      }).join('');
    }
  }
  function cmpInfo(a, b, mode){
    var A = a._q169, B = b._q169;
    if (!A || !B) return 0;
    if (!SEL.tgt) return (A.ord || 0) - (B.ord || 0);
    if (A.valid !== B.valid) return A.valid ? -1 : 1;
    if (!A.valid) return (A.ord || 0) - (B.ord || 0);
    var ta = A.isG ? 0 : A.cm.tier, tb = B.isG ? 0 : B.cm.tier;
    if (ta !== tb) return tb - ta;
    if (mode === 'skill'){
      if (B.sk.score !== A.sk.score) return B.sk.score - A.sk.score;
      if (B.fac.score !== A.fac.score) return B.fac.score - A.fac.score;
    } else if (mode === 'factor'){
      if (B.fac.score !== A.fac.score) return B.fac.score - A.fac.score;
      if (B.sk.score !== A.sk.score) return B.sk.score - A.sk.score;
    } else if (mode === 'rec'){
      if (B.sk.score !== A.sk.score) return B.sk.score - A.sk.score;
      if (B.fac.score !== A.fac.score) return B.fac.score - A.fac.score;
    }
    if (B.cm.score !== A.cm.score) return B.cm.score - A.cm.score;
    if (B.sk.score !== A.sk.score) return B.sk.score - A.sk.score;
    if (B.fac.score !== A.fac.score) return B.fac.score - A.fac.score;
    return (A.ord || 0) - (B.ord || 0);
  }
  function refreshList(which){
    var list = document.getElementById('list-' + which);
    if (!list || which === 'tgt') return;
    var mode = (ST[which] && ST[which].o) || 'compat';
    var arr = Array.from(list.children);
    arr.forEach(function(el, idx){
      if (!el.dataset.pid && !el.dataset.cid) return;
      var info = scoreFor(which, el);
      if (info){
        info.ord = (el._qord != null) ? el._qord : idx;
        el._qord = info.ord;
      }
      el._q169 = info;
      setCardInfo(el, info, mode);
    });
    arr.filter(function(el){ return !!(el.dataset.pid || el.dataset.cid); })
      .sort(function(a, b){ return cmpInfo(a, b, mode); })
      .forEach(function(el){ list.appendChild(el); });
    applyFilter(which);
  }
  function updateSlotCompat(which){
    var box = document.getElementById('slot-' + which);
    var el = box && box.querySelector('[data-slotcmp]');
    var c = SEL[which], t = SEL.tgt;
    if (!el) return;
    if (!c || !t){ el.className = 'cmp off'; el.textContent = ''; el.title = ''; return; }
    var tch = charOf(t.ch != null ? t.ch : t.cid);
    var peerSlot = which === 'own' ? 'bor' : 'own';
    var peer = SEL[peerSlot];
    var r, tip;
    if (peer && peer.ch != null){
      r = pairFull(tch, c, peer);
      tip = '含三代血統與G1共同勝鞍合計' + (r.full ? '' : '（資料未齊為下限）');
    } else if (c._rid){
      var bp = parentById(c._rid), best = bp ? bestPartnerFor(bp, tch) : null;
      if (best){
        r = { score: best.score, full: best.full };
        tip = '與最佳搭檔「' + best.name + '」的合計默契（含三代血統與G1共同勝鞍）' + (best.full ? '' : '（下限）');
      } else {
        r = sideCompat(tch, c);
        tip = '單邊相性（含三代血統與G1共同勝鞍）' + (r.full ? '' : '（下限）');
      }
    } else {
      r = sideCompat(tch, c);
      tip = '單邊相性（含三代血統與G1共同勝鞍）' + (r.full ? '' : '（下限）');
    }
    var sym = relSym(r.score);
    el.className = 'cmp in ' + sym[1];
    el.textContent = sym[0] + (r.full ? '' : ' 下限');
    el.title = tip;
  }

  function paintBadge(el, r){
    const inn = el.classList.contains('in');
    if (!r){
      el.className = 'gd2' + (inn ? ' in' : '');
      const ai0 = el.querySelector('.ai'); ai0.textContent = '—'; ai0.className = 'ai r4';
      el.querySelector('.gg').textContent = '—';
      el.querySelector('.sc').textContent = '';
      const rl0 = el.querySelector('.rl'); if (rl0) rl0.textContent = '';
      return;
    }
    el.className = 'gd2 ' + (r.grade || '') + (inn ? ' in' : '');
    const ai = el.querySelector('.ai'); ai.textContent = r.aid; ai.className = 'ai ' + r.ac;
    el.querySelector('.gg').textContent = r.grade || '—';
    el.querySelector('.sc').textContent = r.score;
    const rl = el.querySelector('.rl');
    if (rl) rl.textContent = (r.rl == null || r.rl <= 0) ? '' : '相' + r.rl;
  }

  let CIDX = {};
  function idxBuild(){
    CIDX = {};
    ['own', 'bor', 'tgt'].forEach(function(w){ (DATA[w] || []).forEach(function(c){ CIDX[w + '|' + c.cid] = c; }); });
  }
  function findCard(which, cid){ return CIDX[which + '|' + cid] || null; }

  function refreshAll(){
    const t = SEL.tgt;
    let pl = null, pm = null;
    if (t && PLAN){
      pl = PLAN; pm = pmOf(pl);
      THELD = new Set((t.sk || []).map(function(s){ return String(s[0]); }));
    } else { THELD = new Set(); }
    ['own', 'bor'].forEach(function(w){
      const pool = [];
      const peer = SEL[w === 'own' ? 'bor' : 'own'];
      (DATA[w] || []).forEach(function(c){
        if (!t || String(c.ch) === String(t.ch)){ c._s = -1; c._g = ''; c._n = 0; c._r = 0; c._rl = 0; c._sum = null; return; }
        c._s = rawOf(c, t, pl, pm); c._n = nearOf(c, t); c._rl = relScore(t.ch, c.ch);
        /* 三項合計（目標×已選親 + 目標×該卡 + 已選親×該卡）：與遊戲判法一致，缺一親則無 */
        c._sum = (peer && String(peer.ch) !== String(c.ch))
          ? (c._rl + relScore(t.ch, peer.ch) + relScore(c.ch, peer.ch)) : null;
        pool.push(c);
      });
      /* 主序：有另一親時按三項合計；否則按與目標的單對相性 */
      const sorted = pool.slice().sort(function(a, b){
        const ra = (a._sum != null) ? a._sum : (a._rl || 0);
        const rb = (b._sum != null) ? b._sum : (b._rl || 0);
        return (rb - ra) || (b._s - a._s) || (b._n - a._n);
      });
      let pv = null, pr = 0;
      sorted.forEach(function(c, i){
        if (pv === c._s) c._r = pr; else { c._r = i; pr = i; pv = c._s; }
      });
      gradeByRank(sorted);
    });
    ['own', 'bor'].forEach(function(which){
      refreshList(which);
      updateSlotCompat(which);
    });
    paintPlan();
    paintProb();
  }

  function paintPlan(){
    const box = document.getElementById('plan'), wrap = document.getElementById('plans');
    if (!box || !wrap) return;
    const cur = document.getElementById('plcur'), t = SEL.tgt;
    if (!t){ box.classList.add('off'); cur.textContent = '未選目標'; wrap.innerHTML = ''; return; }
    box.classList.remove('off');
    const FN = {turf: '草地', dirt: '沙地'};
    wrap.innerHTML = PLANS.map(function(o, i){
      const on = PLAN && PLAN.f === o.pl.f && PLAN.d === o.pl.d && PLAN.r === o.pl.r;
      return '<span class="pchip ' + o.g + (on ? ' on' : '') + '" data-i="' + i + '">'
        + '<span class="pt">' + FN[o.pl.f] + '・' + DN[o.pl.d] + '・' + RN[o.pl.r] + '</span>'
        + '<span class="ps">' + o.sc.toFixed(1) + '</span>'
        + '<span class="pg">' + o.g + '</span></span>';
    }).join('');
    cur.textContent = PLAN
      ? '已選 ' + FN[PLAN.f] + '・' + DN[PLAN.d] + '・' + RN[PLAN.r]
      : (PLANS.length ? '' : '無可行腳質');
  }
  (function(){
    const wrap = document.getElementById('plans');
    if (!wrap) return;
    wrap.addEventListener('click', function(e){
      const el = e.target.closest('.pchip');
      if (!el) return;
      const o = PLANS[+el.dataset.i];
      if (!o) return;
      PLAN = o.pl;
      paintPlan();
      refreshAll();
    });
  })();

  /* 待練馬娘彈層：按已勾要素的適性分排序（等權歸一化到 100） */
  const SGR = {S: 0, A: 1, B: 2, C: 3, D: 4};
  function aptScoreOf(c){
    const st = ST.tgt, keys = [];
    if (st.f !== 'all') keys.push(st.f);
    if (st.d !== 'all') keys.push(st.d);
    if (st.r !== 'all') keys.push(st.r);
    if (!keys.length) return null;
    let s = 0;
    keys.forEach(function(k){ s += RK[c[k]] || 0; });
    return Math.round(s / (7 * keys.length) * 100);
  }
  function sortTgt(list){
    const arr = Array.from(list.children);
    arr.forEach(function(el){
      const c = findCard('tgt', el.dataset.cid);
      el._ast = c ? aptScoreOf(c) : null;
      const bd = el.querySelector('.gd2');
      if (!bd) return;
      if (el._ast == null){ bd.style.display = 'none'; return; }
      bd.style.display = 'inline-flex';
      const sc = bd.querySelector('.sc');
      if (sc) sc.textContent = el._ast;
    });
    if (!arr.some(function(el){ return el._ast != null; })) return;
    arr.sort(function(a, b){
      const sa = a._ast == null ? -1 : a._ast, sb = b._ast == null ? -1 : b._ast;
      if (sb !== sa) return sb - sa;
      const ca = findCard('tgt', a.dataset.cid), cb = findCard('tgt', b.dataset.cid);
      const ga = (ca && ca.grade in SGR) ? SGR[ca.grade] : 9;
      const gb = (cb && cb.grade in SGR) ? SGR[cb.grade] : 9;
      if (ga !== gb) return ga - gb;
      return String(ca ? ca.name : '').localeCompare(String(cb ? cb.name : ''));
    }).forEach(function(el){ list.appendChild(el); });
  }
  function ok(st, c){
    if(!window.__HITS2(st.q, [c.name || '', c.title || '', c.uni || '', c.st || '', c.desc || ''])) return false;
    if (st.d !== 'all' && (RK[c[st.d]] || 0) < 4) return false;
    if (st.r !== 'all' && (RK[c[st.r]] || 0) < 4) return false;
    if (st.f === 'turf' && (RK[c.turf] || 0) < 5) return false;
    if (st.f === 'dirt' && (RK[c.dirt] || 0) < 5) return false;
    if (st.g !== 'all' && (c._g || '') !== st.g) return false;
    return true;
  }
  function applyFilter(which){
    const list = document.getElementById('list-' + which);
    if (!list) return;
    if (which === 'tgt') sortTgt(list);
    const dbMode = ST[which].src === 'db' || ST[which].src === 'friend';
    let n = 0, total = 0;
    Array.from(list.children).forEach(function(el){
      if (!el.dataset.pid && !el.dataset.cid) return;
      total++;
      let v;
      if (el.dataset.pid) {
        var p = parentById(el.dataset.pid);
        v = !!(p && pdbRecOk(p, ST[which], 'self'));
      } else {
        const c = findCard(which, el.dataset.cid);
        v = c ? ok(ST[which], c) : false;
      }
      el.style.display = v ? '' : 'none';
      if (v) n++;
    });
    const hit = document.getElementById('hit-' + which);
    if (hit) hit.textContent = dbMode
      ? ((ST[which].src === 'friend' ? '朋友庫 ' : '自有庫 ') + n + ' / ' + total + ' 筆・僅比對本馬')
      : ((!SEL.tgt && which !== 'tgt' && ST[which].g !== 'all')
        ? '未選待練馬娘・評級待算' : ('顯示 ' + n + ' / ' + total + ' 匹'));
    if (which !== 'tgt') annotateHit(which);
  }
  function annotateHit(which){
    if (GSLOT) return;
    var src = ST[which] && ST[which].src;
    if (src !== 'db' && src !== 'friend') return;
    var list = document.getElementById('list-' + which), hit = document.getElementById('hit-' + which);
    if (!list || !hit || !SEL.tgt) return;
    var mx = 0, n = 0;
    Array.from(list.children).forEach(function(el){
      if (!el.dataset.pid) return;
      var q = el._q169;
      if (q && q.valid){ n++; if (q.cm.tier > mx) mx = q.cm.tier; }
    });
    if (n && mx < 3){
      hit.textContent += '・本庫最高僅 ' + (mx === 2 ? '○' : '△') + '（無 ◎ 組合）';
    }
  }
  function bind(which){
    ['D','R','F','G'].forEach(function(k){
      const key = {D:'d',R:'r',F:'f',G:'g'}[k];
      const box = document.getElementById(which + k);
      if (!box) return;
      box.querySelectorAll('button').forEach(function(b){
        b.addEventListener('click', function(){
          box.querySelectorAll('button').forEach(function(x){ x.classList.toggle('on', x === b); });
          ST[which][key] = b.dataset.v;
          applyFilter(which);
        });
      });
    });
  }
  ['own','bor','tgt'].forEach(bind);
  function syncQClr(q){
    if (!q || !q.parentNode) return;
    q.parentNode.classList.toggle('has', !!q.value);
  }
  ['own','bor','tgt'].forEach(function(w){
    const q = document.getElementById('q-' + w);
    if (!q) return;
    q.addEventListener('input', function(){
      ST[w].q = q.value.trim();
      syncQClr(q);
      applyFilter(w);
    });
    syncQClr(q);
  });
  document.querySelectorAll('[data-qclear]').forEach(function(b){
    b.addEventListener('click', function(){
      var q = document.getElementById(b.getAttribute('data-qclear'));
      if (!q) return;
      q.value = '';
      q.dispatchEvent(new Event('input', { bubbles: true }));
      q.focus();
    });
  });

  /* ===== 來源切換：全服全庫 / 種馬庫 ===== */
  function parentById(pid){
    for (var i = 0; i < PARENTS.length; i++){
      if (String(PARENTS[i].id) === String(pid)) return PARENTS[i];
    }
    return null;
  }
  function pdbSrc(p){
    var s = p && p['來源'];
    if (p && (p['trained_chara_id'] != null || (s && s['實讀']) || /^M\\d+$/.test(String(p.id || '')))) return 'mem';
    if (p && (p['庫別'] === '朋友' || p['朋友'] === true || (s && (s['朋友'] || s['類型'] === '朋友')))) return 'friend';
    return 'manual';
  }
  function ficoNames(f){
    if (!f || typeof f !== 'object') return [];
    var out = [];
    (f['青'] || []).forEach(function(x){ if (x && x['項']) out.push(x['項']); });
    if (f['赤'] && f['赤']['項']) out.push(f['赤']['項']);
    (f['白'] || []).forEach(function(x){ if (x && x['名']) out.push(x['名']); });
    return out;
  }
  function pdbParts(p, scope){
    var _ps = pdbSrc(p);
    var out = [p['角色名'] || '', p['衣裝'] || '', p['備註'] || '', p['_st'] || '',
               p['id'] || '', (_ps === 'mem' ? '自有庫 唯讀實讀 唯讀匯入' : (_ps === 'friend' ? '朋友庫 朋友種馬 朋友' : '自有庫 手動錄入'))];
    if (!p['_st']) out = out.concat(ficoNames(p['因子']));
    var bl = p['血統'] || {}, A = bl.A || {}, B = bl.B || {};
    function addOne(x){
      if (!x) return;
      out.push(x['角色名'] || '', x['衣裝'] || '', x['固有'] || '');
      out = out.concat(ficoNames(x['因子']));
    }
    if (scope === 'parents' || scope === 'all'){ addOne(A); addOne(B); }
    if (scope === 'grand' || scope === 'all'){
      addOne(A['父']); addOne(A['母']); addOne(B['父']); addOne(B['母']);
    }
    return out;
  }
  function pdbSrcBadge(p){
    var src = pdbSrc(p);
    if (src === 'friend') return '<span class="pcsrc friend" title="來源：朋友庫（手動保存的朋友種馬）">🤝 朋友庫</span>';
    return '<span class="pcsrc ' + src + '">' + (src === 'mem' ? '◈ 唯讀匯入' : '✎ 手動錄入') + '</span>';
  }
  function pdbRecOk(p, f, scope){
    var ap = p['適性'] || {};
    if (f.d !== 'all' && (RK[ap[DN[f.d]]] || 0) < 4) return false;
    if (f.r !== 'all' && (RK[ap[RN[f.r]]] || 0) < 4) return false;
    if (f.f === 'turf' && (RK[ap['草地']] || 0) < 5) return false;
    if (f.f === 'dirt' && (RK[ap['沙地']] || 0) < 5) return false;
    if (f.q && !window.__HITS2(f.q, pdbParts(p, scope || 'self'))) return false;
    return true;
  }
  function pcardHTML(p, act){
    var bl = p['血統'] || {}, A = bl.A || {}, B = bl.B || {};
    var cid = String(p['card_id'] || '');
    var pid = esc(String(p.id || ''));
    var img = cid ? '<img class="av" src="uma_assets/' + cid + '.png" alt="">' : '<div class="av ph">?</div>';
    var g4 = [A['父'], A['母'], B['父'], B['母']];
    var gs = g4.map(function(x){ return (x && x['角色名']) || '—'; });
    var gHas = g4.some(function(x){ return !!(x && x['角色名']); });
    var src = pdbSrc(p);
    return '<div class="pc" data-pid="' + pid + '" data-src="' + src + '">'
      + img
      + '<div class="pcb"><div class="pcn"><b>' + esc(p['角色名'] || '') + '</b>'
      + '<span class="ti">［' + esc(strip(p['衣裝'] || '')) + '］</span>'
      + pdbSrcBadge(p)
      + (act ? '' : '<span class="cmp off" data-cmp></span>')
      + '<em>' + esc(p['培育日'] || '') + '</em></div>'
      + '<div class="pcs"><span>父 ' + esc(A['角色名'] || '—') + ' ・</span>'
      + '<span>母 ' + esc(B['角色名'] || '—') + '</span></div>'
      + (gHas ? '<div class="pcs gp"><span>祖父母 ' + esc(gs.join('／')) + '</span></div>' : '')
      + ficoHTML(p['因子'])
      + (act ? '' : '<div class="rsn" data-rsn></div>')
      + (act ? '<div class="pcact">'
          + '<button type="button" data-pdbact="load" data-pid="' + pid + '">導入配型</button>'
          + ((src === 'manual' || src === 'friend')
              ? '<button type="button" data-pdbact="edit" data-pid="' + pid + '">編輯因子</button>'
                + '<button type="button" data-pdbact="del" data-pid="' + pid + '">刪除</button>'
              : '<span class="pclk" title="唯讀匯入＝遊戲原始資料，唯讀不可修改或刪除">🔒 遊戲唯讀</span>')
          + '</div>' : '')
      + '</div></div>';
  }
  function fillAll(which){
    // 全服全庫列表：由 DATA 現生（延遲渲染，換回「全服全庫」也走這裡，不再靠 innerHTML 快取）
    var list = document.getElementById('list-' + which);
    if (!list) return;
    var pool = (which === 'tgt') ? (DATA.tgt || []) : (DATA.own || []);
    list.innerHTML = pool.map(function(c){ return cardHTML(c, false, which); }).join('');
    list.dataset.built = '1';
    // 建好後補一次相性排序與徽章（原本這兩件事是在載入時對整份靜態列表做的）
    if (which !== 'tgt' && typeof refreshAll === 'function'){
      try { refreshAll(); } catch (e) {}
    }
  }
  function setSrc(which, src){
    ST[which].src = src;
    var list = document.getElementById('list-' + which);
    if (!list) return;
    if (src === 'db' || src === 'friend') {
      var pool = PARENTS.filter(function(p){ return src === 'friend' ? pdbSrc(p) === 'friend' : pdbSrc(p) !== 'friend'; });
      list.innerHTML = pool.length
        ? pool.map(function(p){ return pcardHTML(p); }).join('')
        : '<div class="impn" style="padding:16px">' + (src === 'friend'
            ? '朋友庫目前是空的：保存朋友種馬時，把「存入」選成「朋友庫」就會歸到這裡。'
            : '自有庫種馬還是空的：先在下面鋪好七匹、按「保存培育結果」。') + '</div>';
    } else {
      fillAll(which);
    }
    if (src === 'db' || src === 'friend') refreshList(which);
    else applyFilter(which);
  }
  ['own','bor'].forEach(function(w){
    var box = document.getElementById(w + 'S');
    if (!box) return;
    box.querySelectorAll('button').forEach(function(b){
      b.addEventListener('click', function(){
        box.querySelectorAll('button').forEach(function(x){ x.classList.toggle('on', x === b); });
        setSrc(w, b.dataset.s);
      });
    });
    var ob = document.getElementById(w + 'O');
    if (ob){
      ob.querySelectorAll('button').forEach(function(b){
        b.addEventListener('click', function(){
          ob.querySelectorAll('button').forEach(function(x){ x.classList.toggle('on', x === b); });
          ST[w].o = b.dataset.v || 'compat';
          refreshList(w);
        });
      });
    }
  });
  function loadParents(){
    fetch('/api/parents').then(function(r){ return r.ok ? r.json() : {}; }).then(function(j){
      PARENTS = (j && j.parents) || [];
      var _nOwn = 0, _nFriend = 0;
      PARENTS.forEach(function(p){ if (pdbSrc(p) === 'friend') _nFriend++; else _nOwn++; });
      ['own','bor'].forEach(function(w){
        var b = document.getElementById(w + 'Sc');
        if (b) b.textContent = '自有庫 ' + _nOwn;
        var f = document.getElementById(w + 'Fc');
        if (f) f.textContent = '朋友庫 ' + _nFriend;
        if (ST[w].src === 'db' || ST[w].src === 'friend') setSrc(w, ST[w].src);
      });
      if (typeof refreshAll === 'function') refreshAll();
      var bg = document.getElementById('pdbbadge');
      if (bg) bg.textContent = PARENTS.length;
      if (document.getElementById('md-pdb').classList.contains('on')) renderPdb();
    }).catch(function(){});
  }
  loadParents();
  window.__reloadParents = loadParents;

  /* ===== 種馬庫管理：篩選／查閱／編輯已保存的紀錄 ===== */
  var EDIT_PID = null;
  var EDIT_SRC = null;
  var REOPEN_FAC = false;
  var CUR_PID = null;   /* 目前七槽是從哪一筆種馬庫紀錄導入的；保存時走更新而非新增 */
  var SAVE_LIB = 'own'; /* 保存培育結果要存入：own＝自有庫／friend＝朋友庫 */
  var PDB = { d: 'all', r: 'all', f: 'all', s: 'all', sc: 'self', q: '' };
  var PDBSC = { self: '僅本馬', parents: '本馬＋父母', grand: '本馬＋祖父母', all: '全部血統' };
  var PDBSRC = { all: '全部', manual: '手動錄入', mem: '唯讀實讀', friend: '朋友庫' };
  function pdbOk(p){
    if (PDB.s !== 'all' && pdbSrc(p) !== PDB.s) return false;
    return pdbRecOk(p, PDB, PDB.sc);
  }
  function renderPdb(){
    var list = document.getElementById('pdbList');
    if (!list) return;
    var arr = PARENTS.filter(pdbOk);
    var cnt = { manual: 0, mem: 0, friend: 0 };
    PARENTS.forEach(function(p){ cnt[pdbSrc(p)]++; });
    var n = document.getElementById('pdb-n');
    if (n) n.textContent = '共 ' + PARENTS.length + ' 筆（手動 ' + cnt.manual + '／唯讀 ' + cnt.mem + '／朋友 ' + cnt.friend + '）・顯示 ' + arr.length;
    var cond = document.getElementById('pdb-cond');
    if (cond){
      var bits = ['來源：' + (PDB.s === 'all' ? '全部' : PDBSRC[PDB.s])];
      if (PDB.d !== 'all' || PDB.r !== 'all' || PDB.f !== 'all') bits.push('適性篩選：已套用');
      bits.push('搜尋範圍：' + PDBSC[PDB.sc]);
      cond.textContent = bits.join(' ・ ');
    }
    if (!arr.length){
      var hint;
      if (!PARENTS.length){
        hint = '種馬庫還是空的：先在下面鋪好七匹、按「保存培育結果」。';
      } else if (PDB.s === 'friend' && !cnt.friend) {
        hint = '朋友庫目前是空的：保存朋友種馬時把「存入」選成「朋友庫」就會歸到這裡。';
      } else {
        hint = '沒有符合條件的紀錄。';
        if (PDB.q) hint += '搜尋「' + PDB.q + '」目前只在「' + PDBSC[PDB.sc] + '」範圍內比對'
          + (PDB.sc === 'self' ? '；若要找父母或祖父母，請把上方「範圍」改成「本馬＋父母／本馬＋祖父母／全部血統」' : '') + '。';
        hint += ' 可按「重設篩選」恢復全部。';
      }
      list.innerHTML = '<div class="impn pdbempty" style="padding:18px">' + esc(hint) + '</div>';
      return;
    }
    list.innerHTML = arr.map(function(p){ return pcardHTML(p, true); }).join('');
  }
  function resetPdb(){
    PDB = { d: 'all', r: 'all', f: 'all', s: 'all', sc: 'self', q: '' };
    var q = document.getElementById('q-pdb'); if (q){ q.value = ''; syncQClr(q); }
    ['D','R','F','S','SC'].forEach(function(k){
      var box = document.getElementById('pdb' + k);
      if (!box) return;
      box.querySelectorAll('button').forEach(function(b, i){ b.classList.toggle('on', i === 0); });
    });
    renderPdb();
  }
  function openPdb(){
    resetPdb();
    document.getElementById('md-pdb').classList.add('on');
  }
  function closePdb(){ document.getElementById('md-pdb').classList.remove('on'); }
  /* 把一筆紀錄的七匹全部裝進槽位（含祖父母） */
  function applyRecToSlots(p){
    var bl = p['血統'] || {}, A = bl.A || null, B = bl.B || null;
    CUR_PID = p.id || null;
    /* 用記錄本身造卡（連同記錄裡的因子／成長率／固有一起帶上）；直接取自有卡會把這些丟掉 */
    SEL.tgt = cardFromRec(p) || findCard('tgt', String(p['card_id'] || ''));
    SEL.own = A ? cardFromRec(A) : null;
    SEL.bor = B ? cardFromRec(B) : null;
    SEL.g1 = (A && A['父']) ? cardFromRec(A['父']) : null;
    SEL.g2 = (A && A['母']) ? cardFromRec(A['母']) : null;
    SEL.g3 = (B && B['父']) ? cardFromRec(B['父']) : null;
    SEL.g4 = (B && B['母']) ? cardFromRec(B['母']) : null;
    ['tgt', 'own', 'bor', 'g1', 'g2', 'g3', 'g4'].forEach(renderSlot);
    rebuildPlans();
    renderRes();
    refreshAll();
  }
  function updateRec(pid, note, lib){
    var p = parentById(pid);
    if (!p){ toast('找不到這筆紀錄，請重新整理'); return; }
    if (pdbSrc(p) === 'mem'){ toast('唯讀匯入＝遊戲原始資料，唯讀不可修改'); return; }
    var rec = JSON.parse(JSON.stringify(p));
    delete rec._st;
    if (note) rec['備註'] = note;
    if (lib){ if (lib === 'friend') rec['庫別'] = '朋友'; else delete rec['庫別']; }
    var t = SEL.tgt, a = SEL.own, b = SEL.bor;
    if (t){
      rec['card_id'] = String(t.cid || rec['card_id'] || '');
      rec['char_id'] = String(t.ch || rec['char_id'] || '');
      rec['角色名'] = t.name; rec['衣裝'] = t.title || '';
      rec['適性'] = { '草地': t.turf, '沙地': t.dirt, '短距離': t.d1, '一哩': t.d2, '中距離': t.d3,
                      '長距離': t.d4, '領頭': t.s1, '前列': t.s2, '居中': t.s3, '後追': t.s4 };
      rec['成長率'] = t.gr || rec['成長率'] || '';
      rec['因子'] = t.fico || rec['因子'] || null;
    }
    var bl = rec['血統'] || {};
    /* 三匹模式沒渲染祖父母，SEL.g1–g4 可能是空的：空的就用原紀錄那份補回，別把祖父母洗掉 */
    var kA = bl.A || {}, kB = bl.B || {};
    var gA1 = SEL.g1 || cardFromRec(kA['父']), gA2 = SEL.g2 || cardFromRec(kA['母']);
    var gB1 = SEL.g3 || cardFromRec(kB['父']), gB2 = SEL.g4 || cardFromRec(kB['母']);
    rec['血統'] = { 'A': a ? bloodRec(a, gA1, gA2) : (bl.A || null),
                    'B': b ? bloodRec(b, gB1, gB2) : (bl.B || null) };
    rec['id'] = pid;
    fetch('/api/update-parent', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(rec) })
      .then(function(r){ return r.json(); })
      .then(function(j){
        if (j && j.ok){ toast('已更新「' + (rec['角色名'] || '') + '」'); loadParents(); }
        else toast('更新失敗：' + ((j && j.err) || '未知錯誤'));
      })
      .catch(function(){ toast('連不上本地服務'); });
  }
  document.getElementById('btnpdb').addEventListener('click', function(){ loadParents(); openPdb(); });
  document.querySelectorAll('[data-pdbclose]').forEach(function(b){
    b.addEventListener('click', closePdb);
  });
  document.getElementById('md-pdb').addEventListener('click', function(e){
    if (e.target === this) closePdb();
  });
  ['D','R','F','S','SC'].forEach(function(k){
    var box = document.getElementById('pdb' + k);
    if (!box) return;
    box.querySelectorAll('button').forEach(function(b){
      b.addEventListener('click', function(){
        box.querySelectorAll('button').forEach(function(x){ x.classList.toggle('on', x === b); });
        PDB[{D:'d',R:'r',F:'f',S:'s',SC:'sc'}[k]] = b.dataset.v;
        renderPdb();
      });
    });
  });
  (function(){
    var q = document.getElementById('q-pdb');
    if (q){
      q.addEventListener('input', function(){ PDB.q = q.value.trim(); syncQClr(q); renderPdb(); });
      syncQClr(q);
    }
    var rst = document.getElementById('pdb-reset');
    if (rst) rst.addEventListener('click', resetPdb);
  })();
  document.getElementById('pdbList').addEventListener('click', function(e){
    var b = e.target.closest ? e.target.closest('[data-pdbact]') : null;
    if (!b) return;
    e.preventDefault();
    var pid = b.dataset.pid, act = b.dataset.pdbact, p = parentById(pid);
    if (!p) return;
    if (act === 'load'){
      pickParentRec('own', p); closePdb();
      toast('已導入「' + p['角色名'] + '」為父母A');
    } else if (act === 'edit'){
      if (pdbSrc(p) === 'mem'){ toast('唯讀匯入＝遊戲原始資料，唯讀不可修改'); return; }
      applyRecToSlots(p); EDIT_PID = pid; EDIT_SRC = pdbSrc(p); closePdb();
      openFacAll();
      var okb = document.getElementById('facok');
      if (okb) okb.textContent = '套用並更新這筆';
    } else if (act === 'del'){
      if (pdbSrc(p) === 'mem'){ toast('唯讀匯入＝遊戲原始資料，唯讀不可刪除'); return; }
      if (!window.confirm('刪除「' + p['角色名'] + '」這筆培育紀錄？')) return;
      fetch('/api/del-parent', { method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ id: pid, which: 'parents' }) })
        .then(function(r){ return r.json(); })
        .then(function(j){
          if (j && j.ok){ toast('已刪除'); loadParents(); }
          else toast('刪除失敗：' + ((j && j.err) || '未知錯誤'));
        }).catch(function(){ toast('連不上本地服務'); });
    }
  });

  /* 從種馬庫一筆記錄（或其中的父/母）造出可用的卡片物件 */
  function cardFromRec(rec){
    if (!rec) return null;
    var cid = String(rec['card_id'] || '');
    var base = cid ? (findCard('bor', cid) || findCard('tgt', cid)) : null;
    var ap = rec['適性'] || {};
    var o = base ? Object.assign({}, base) : {
      cid: cid, ch: String(rec['char_id'] || ''), name: rec['角色名'] || '', title: rec['衣裝'] || '',
      turf: ap['草地'] || 'G', dirt: ap['沙地'] || 'G',
      d1: ap['短距離'] || 'G', d2: ap['一哩'] || 'G', d3: ap['中距離'] || 'G', d4: ap['長距離'] || 'G',
      s1: ap['領頭'] || 'G', s2: ap['前列'] || 'G', s3: ap['居中'] || 'G', s4: ap['後追'] || 'G',
      gr: rec['成長率'] || '', uni: rec['固有'] || '', desc: ''
    };
    o.cid = cid;
    o.ch = String(rec['char_id'] || (base && base.ch) || o.ch || '');
    if (rec['角色名']) o.name = rec['角色名'];
    if (rec['衣裝']) o.title = rec['衣裝'];
    if (rec['因子']) o.fico = rec['因子'];
    o._src = pdbSrc(rec);
    o._rid = rec.id || '';
    o._g1 = (rec['G1勝鞍'] != null ? rec['G1勝鞍'] : null);
    (function(){
      var b = rec['血統'] || {};
      o._ancG1 = [((b.A || {})['G1勝鞍'] != null ? (b.A || {})['G1勝鞍'] : null),
                  ((b.B || {})['G1勝鞍'] != null ? (b.B || {})['G1勝鞍'] : null)];
    })();
    return o;
  }
  function pickParentRec(which, p){
    var dst = (which === 'bor' && GSLOT) ? GSLOT : which;
    if (dst === 'tgt') { toast('待練馬娘請從自有庫選'); return; }
    var card = cardFromRec(p);
    if (!card) return;
    /* 硬規則只擋「目標 vs 父母」「父母 vs 父母」；祖父母重名只提示 */
    var clash = HARDKEYS.indexOf(dst) < 0 ? [] : HARDKEYS.filter(function(k){
      return k !== dst && SEL[k] && pedId(SEL[k]) === pedId(card);
    });
    if (clash.length){
      toast('「' + (card.name || '') + '」已在「' + (SLOTNAME[clash[0]] || clash[0])
        + '」：待練馬娘不能當自己的繼承馬，兩位父母也不能同名（衣裝不同也算）');
      return;
    }
    SEL[dst] = card;
    renderSlot(dst);
    /* 帶出祖父母：放進父母槽的這匹馬，牠自己的父/母（血統.A／血統.B）就是祖父母格該顯示的兩匹 */
    var gfill = 0, bl = p['血統'] || {};
    if (dst === 'own' || dst === 'bor') {
      var gk = dst === 'own' ? ['g1', 'g2'] : ['g3', 'g4'];
      [[gk[0], bl.A], [gk[1], bl.B]].forEach(function(pair){
        var gc = cardFromRec(pair[1]);
        if (gc) { SEL[pair[0]] = gc; renderSlot(pair[0]); gfill++; }
      });
    }
    GSLOT = null;
    closeModal(which);
    renderRes();
    refreshAll();
    toast('已導入「' + card.name + '」'
      + (gfill ? '・父母 ' + gfill + ' 位已補到祖父母格' : '（這筆沒有父母紀錄）'));
    if (REOPEN_FAC){ REOPEN_FAC = false; openFacAll(); }
  }

  function openModal(which){
    if (which !== 'bor') GSLOT = null;
    const md = document.getElementById('md-' + which);
    md.classList.add('on');
    // 選馬列表延遲渲染：第一次打開才由 DATA 生成卡片（原本整份寫死在 HTML 裡）
    const list = document.getElementById('list-' + which);
    if (list && !list.dataset.built){
      fillAll(which);
    }
    applyFilter(which);
  }
  function closeModal(which){
    document.getElementById('md-' + which).classList.remove('on');
  }

  function strip(s){ s = (s || '').trim(); return (s[0] === '[' && s[s.length-1] === ']') ? s.slice(1, -1) : s; }

  function cardHTML(c, mini, which){
    const cid = String(c.cid || '');
    const star = c.star || 0;
    const tier = c.tier || '';
    const img = cid ? '<img class="av" src="uma_assets/' + cid + '.png" alt="">' : '<div class="av ph">?</div>';
    // which 有值時照原本 mcard() 的規則：非 bor 的清單，未評級也要標出來
    const noTier = which ? (which !== 'bor') : !!c.own;
    const badge = tier ? '<span class="sire ' + tier + '">' + tier + ' · ' + (c.role || '') + '</span>'
                       : (noTier ? '<span class="sire none">未評級</span>' : '');
    let tend = '';
    if (c.tend){
      const cls = c.tend === '偏前' ? 'tq' : c.tend === '偏後' ? 'th' : c.tend === '中段' ? 'tm' : 'te';
      let tip = '非官方推測：依自有技能描述推定，僅供個人參考';
      if (c.tendSrc) tip += '｜依「' + c.tendSrc + '」：' + (c.tendWhy || '');
      tend = '<span class="tdt ' + cls + '" title="' + esc(tip) + '"><i>位置傾向</i>' + c.tend + '</span>';
    }
    function ap(label, items){
      return '<div class="ap"><i>' + label + '</i><div class="avs">'
        + items.map(function(x){ return '<span>' + x[0] + lvHTML(x[1]) + '</span>'; }).join('')
        + '</div></div>';
    }
    const gv = String(c.gr || '0/0/0/0/0').split('/').map(Number);
    const gnm = ['速度','持久力','力量','意志力','智力'];
    const gcl = ['sp','st','pw','gu','wi'];
    let gws = '';
    for (let i = 0; i < 5; i++){
      if (gv[i]) gws += '<b class="gw ' + gcl[i] + '" title="' + gnm[i] + '成長率 +' + gv[i] + '%">'
        + gnm[i] + '+' + gv[i] + '%</b>';
    }
    if (!gws) gws = '<span class="gw0">無成長加成</span>';
    const nm = String(c.uni || '').split('／').filter(function(x){ return x.trim(); });
    const ds = String(c.desc || '').split('　').filter(function(x){ return x.trim(); });
    let usk = '';
    if (nm.length){
      usk = '<div class="usk"><span class="uskh">固有技能</span>';
      nm.forEach(function(n, i){
        usk += '<div class="uk"><em>' + esc(n) + '</em><p>' + esc(ds[i] || '（無描述）') + '</p></div>';
      });
      usk += '</div>';
    }
    return '<div class="mc' + (mini ? ' mini' : '') + '" data-cid="' + cid + '">'
      + '<div class="avl">' + img + '</div>'
      + '<div class="bd"><div class="n">' + badge + '<b>' + esc(c.name) + '</b>'
      + '<span class="ti">［' + esc(strip(c.title)) + '］</span>' + tend
      + '<span class="cmp off" data-cmp></span></div>'
      + ap('場地', [['草地', c.turf], ['沙地', c.dirt]])
      + ap('距離', [['短距離', c.d1], ['一哩', c.d2], ['中距離', c.d3], ['長距離', c.d4]])
      + ap('腳質', [['領頭', c.s1], ['前列', c.s2], ['居中', c.s3], ['後追', c.s4]])
      + '<div class="ap"><i>成長</i><div class="avs gwv">' + gws + '</div></div>'
      + usk + '<div class="rsn" data-rsn></div></div></div>';
  }


  /*PARFAC*/
  var FAC3N = { tgt: 3, own: 3, bor: 3, g1: 3, g2: 3, g3: 3, g4: 3 };
  var FAC_TITLE = { tgt: '待練馬娘', own: '父母A', bor: '父母B', g1: '祖父1', g2: '祖父2', g3: '祖父3', g4: '祖父4' };
  var ATTR5 = ['速度', '持久力', '力量', '意志力', '智力'];
  var APT10 = ['草地', '沙地', '短距離', '一哩', '中距離', '長距離', '領頭', '前列', '居中', '後追'];
  /* 白因子快速填入：技能庫全量名稱，簡繁歸一後跳字比對（首次使用時才建表） */
  var SKNAMES = null;
  function skNames(){
    if (SKNAMES) return SKNAMES;
    var out = [], seen = {};
    for (var k in SKDB){
      var v = SKDB[k];
      if (!v || !v[0]) continue;
      var nm = String(v[0]);
      if (!seen[nm]) { seen[nm] = 1; out.push(nm); }
    }
    out.sort(function(a, b){ return a.length - b.length || (a < b ? -1 : 1); });
    SKNAMES = out;
    return out;
  }
  function fwSuggest(inp){
    var box = inp.parentNode.querySelector('.fwc');
    if (!box) return;
    var q = (inp.value || '').trim();
    if (!q){ box.classList.remove('on'); box.innerHTML = ''; return; }
    var nq = window.__NORM ? window.__NORM(q) : q;
    var hits = [];
    var names = skNames();
    for (var i = 0; i < names.length; i++){
      var nm = names[i];
      if (!(window.__HITS2 ? window.__HITS2(q, [nm]) : nm.indexOf(q) >= 0)) continue;
      var nn = window.__NORM ? window.__NORM(nm) : nm;
      var p = nn.indexOf(nq);
      hits.push([p < 0 ? 999 : p, nm.length, nm]);
      if (hits.length >= 500) break;
    }
    hits.sort(function(a, b){ return a[0] - b[0] || a[1] - b[1]; });
    hits = hits.slice(0, 30);
    if (!hits.length){ box.classList.remove('on'); box.innerHTML = ''; return; }
    box.innerHTML = hits.map(function(h){ return '<b data-nm="' + esc(h[2]) + '">' + esc(h[2]) + '</b>'; }).join('');
    box.classList.add('on');
  }
  document.addEventListener('input', function(e){
    var inp = e.target.closest ? e.target.closest('.fwn') : null;
    if (inp) fwSuggest(inp);
  }, true);
  document.addEventListener('mousedown', function(e){
    var b = e.target.closest ? e.target.closest('.fwc b') : null;
    if (!b) return;
    e.preventDefault();
    var box = b.parentNode, inp = box.parentNode.querySelector('.fwn');
    if (inp){
      inp.value = b.dataset.nm;
      inp.dispatchEvent(new Event('input', { bubbles: true }));
      inp.dispatchEvent(new Event('change', { bubbles: true }));
    }
    box.classList.remove('on'); box.innerHTML = '';
  }, true);
  document.addEventListener('click', function(e){
    var inp = e.target.closest ? e.target.closest('.fwn') : null;
    if (inp){ fwSuggest(inp); return; }
    [].forEach.call(document.querySelectorAll('.fwc.on'), function(b){ b.classList.remove('on'); });
  });

  function starOpts(v) {
    var h = '', s;
    for (s = 0; s <= 3; s++) h += '<option value="' + s + '"' + (s === (v || 0) ? ' selected' : '') + '>'
      + (s ? '★' + s : '—') + '</option>';
    return h;
  }
  /* 顯示順序固定：綠（固有）→ 赤（適性）→ 青（屬性）在前三，之後才是白 */
  function ficoHTML(f) {
    if (!f) return '';
    var out = [];
    if (f['綠'] && f['綠']['★']) out.push('<span class="sfc g">綠 固有 ★' + f['綠']['★'] + '</span>');
    if (f['赤'] && f['赤']['★']) out.push('<span class="sfc r">赤 ' + esc(f['赤']['項'] || '') + ' ★' + f['赤']['★'] + '</span>');
    (f['青'] || []).forEach(function (x) {
      if (x && x['項'] && x['★']) out.push('<span class="sfc q">青 ' + esc(x['項']) + ' ★' + x['★'] + '</span>');
    });
    (f['白'] || []).forEach(function (x) {
      if (x && x['名'] && x['★']) out.push('<span class="sfc w">白 ' + esc(x['名']) + ' ★' + x['★'] + '</span>');
    });
    return out.length ? '<div class="sfl">' + out.join('') + '</div>' : '';
  }

  function facOpts(list, cur) {
    return list.map(function (o) {
      return '<option' + (o === cur ? ' selected' : '') + '>' + o + '</option>';
    }).join('');
  }
  function facColHTML(w) {
    var c = SEL[w];
    if (!c) return '<div class="faccol ' + w + '"><div class="fch"><b>' + FAC_TITLE[w]
      + '</b><span>這格還沒選馬</span></div><div class="fcb"><div class="uiempty sm">先選這一格的馬'
      + '<button type="button" class="addw" data-facpick="' + w + '">＋ 選馬</button></div></div></div>';
    var f = c.fico || {}, q = (f['青'] && f['青'][0]) || {}, r = f['赤'] || {}, g = f['綠'] || {}, ws = f['白'] || [];
    var h = '';
    h += '<div class="fr"><label>青因子・屬性</label><div class="fg">'
      + '<select id="f3_' + w + '_qn"><option value="">— 無 —</option>' + facOpts(ATTR5, q['項']) + '</select>'
      + '<select id="f3_' + w + '_qs">' + starOpts(q['★']) + '</select></div></div>';
    h += '<div class="fr"><label>赤因子・適性</label><div class="fg">'
      + '<select id="f3_' + w + '_rn"><option value="">— 無 —</option>' + facOpts(APT10, r['項']) + '</select>'
      + '<select id="f3_' + w + '_rs">' + starOpts(r['★']) + '</select></div></div>';
    h += '<div class="fr"><label>綠因子・固有</label><div class="fg"><select id="f3_' + w + '_gs">'
      + starOpts(g['★']) + '</select></div></div>';
    for (var i = 0; i < FAC3N[w]; i++) {
      var x = ws[i] || {};
      h += '<div class="fr"><label>白因子 ' + (i + 1) + '</label><div class="fg">'
        + '<span class="fwbox"><input type="text" class="fwn" id="f3_' + w + '_w' + i + '_n" autocomplete="off"'
        + ' placeholder="輸入名稱，簡繁皆可" value="' + esc(x['名'] || '') + '"><i class="fwc"></i></span>'
        + '<select id="f3_' + w + '_w' + i + '_s">' + starOpts(x['★']) + '</select></div></div>';
    }
    h += '<button type="button" class="addw" data-f3add="' + w + '">＋ 再加一條白因子</button>';
    var cnt = (q['項'] && q['★'] ? 1 : 0) + (r['項'] && r['★'] ? 1 : 0) + (g['★'] ? 1 : 0)
      + ws.filter(function (y) { return y && y['名'] && y['★']; }).length;
    return '<div class="faccol ' + w + '"><div class="fch">'
      + '<img class="fchav" src="uma_assets/' + String(c.cid || '') + '.png" alt="" onerror="this.remove()">'
      + '<b>' + FAC_TITLE[w] + '</b><span>'
      + esc(c.name) + '［' + esc(strip(c.title)) + '］</span><i>' + cnt + ' 項</i></div><div class="fcb">' + h + '</div></div>';
  }
  function renderFacAll() {
    /* 種馬庫一筆只含「父母」這一層，從那裡進來就只編三匹，讓三列攤滿整寬 */
    document.getElementById('faccols').innerHTML =
      '<div class="facrow">' + ['tgt', 'own', 'bor'].map(facColHTML).join('') + '</div>'
      + (EDIT_PID ? '' : '<div class="facrow pair">' + ['g1', 'g2', 'g3', 'g4'].map(facColHTML).join('') + '</div>');
  }
  function openFacAll() {
    if (!(SEL.tgt || SEL.own || SEL.bor || SEL.g1 || SEL.g2 || SEL.g3 || SEL.g4)) { toast('先在格子裡選馬'); return; }
    ['tgt', 'own', 'bor', 'g1', 'g2', 'g3', 'g4'].forEach(function (w) {
      var c = SEL[w], ws = (c && c.fico && c.fico['白']) || [];
      FAC3N[w] = Math.max(3, ws.length);
    });
    var t3 = document.getElementById('facTitle'), tp = document.getElementById('facTip');
    if (!EDIT_PID) EDIT_SRC = null;
    var memPick = [];
    if (!EDIT_PID){
      ['tgt', 'own', 'bor', 'g1', 'g2', 'g3', 'g4'].forEach(function (w) {
        var c = SEL[w];
        if (c && c._src === 'mem') memPick.push((SLOTNAME[w] || w) + '：' + (c.name || '') + (c._rid ? '（' + c._rid + '）' : ''));
      });
    }
    if (t3) t3.textContent = EDIT_PID ? ('編輯因子（' + (EDIT_SRC === 'mem' ? '唯讀匯入・唯讀' : '手動錄入') + '）')
      : (memPick.length ? '編輯七匹因子（僅本次模擬）' : '編輯七匹因子');
    if (tp){
      if (EDIT_PID){
        tp.textContent = '種馬庫的紀錄只含父母這一代，這裡只編待練馬娘／父母A／父母B 三匹；祖父母維持原樣不動。白因子可一直加，名稱打幾個字就會跳候選、簡繁皆可。留空即該項無因子。';
      } else {
        var _tip = '上排：待練馬娘／父母A／父母B；下排：祖父1–4（祖父1／2 屬父母A，祖父3／4 屬父母B）。白因子可一直加，名稱打幾個字就會跳候選、簡繁皆可。留空即該項無因子。';
        if (memPick.length) _tip = '⚠ 目前七槽含唯讀匯入的種馬（' + memPick.join('、') + '）：這裡改的只是本次配型的暫存模擬，不會修改種馬庫或遊戲資料；要保存請按「保存培育結果到種馬庫」另存手動副本。' + _tip;
        tp.textContent = _tip;
      }
      tp.classList.toggle('warn', !EDIT_PID && memPick.length > 0);
    }
    renderFacAll();
    document.getElementById('md-fac').classList.add('on');
    var okb = document.getElementById('facok');
    if (okb) okb.textContent = EDIT_PID ? '套用並更新這筆' : '套用到七匹';
  }
  function collectCol(w) {
    var c = SEL[w];
    if (!c) return;
    var sv = function (id) { var e = document.getElementById(id); return e ? e.value.trim() : ''; };
    var gv = function (id) { var e = document.getElementById(id); return e ? (parseInt(e.value, 10) || 0) : 0; };
    var white = [];
    for (var i = 0; i < FAC3N[w]; i++) {
      var nm = sv('f3_' + w + '_w' + i + '_n'), st = gv('f3_' + w + '_w' + i + '_s');
      if (nm && st) white.push({ '名': nm, '★': st });
    }
    c.fico = {
      '青': (sv('f3_' + w + '_qn') && gv('f3_' + w + '_qs')) ? [{ '項': sv('f3_' + w + '_qn'), '★': gv('f3_' + w + '_qs') }] : [],
      '赤': (sv('f3_' + w + '_rn') && gv('f3_' + w + '_rs')) ? { '項': sv('f3_' + w + '_rn'), '★': gv('f3_' + w + '_rs') } : null,
      '白': white,
      '綠': { '★': gv('f3_' + w + '_gs') }
    };
  }
  function saveFacAll() {
    if (EDIT_PID){
      var _ep = parentById(EDIT_PID);
      if (_ep && pdbSrc(_ep) === 'mem'){
        EDIT_PID = null; EDIT_SRC = null;
        document.getElementById('md-fac').classList.remove('on');
        toast('唯讀匯入＝遊戲原始資料，唯讀不可修改');
        return;
      }
    }
    var done = 0;
    /* 三匹模式只收三列；祖父母那四列沒渲染，硬收會把原紀錄的因子洗成空 */
    var keys = EDIT_PID ? ['tgt', 'own', 'bor'] : ['tgt', 'own', 'bor', 'g1', 'g2', 'g3', 'g4'];
    keys.forEach(function (w) {
      if (!SEL[w]) return;
      collectCol(w);
      renderSlot(w);
      done++;
    });
    document.getElementById('md-fac').classList.remove('on');
    renderRes();
    refreshAll();
    var okb = document.getElementById('facok');
    if (EDIT_PID){
      if (okb) okb.textContent = '套用到七匹';
      var pid = EDIT_PID;
      EDIT_PID = null;
      EDIT_SRC = null;
      updateRec(pid);
      return;
    }
    toast(done ? ('已套用 ' + done + ' 匹的因子') : '沒有可套用的');
  }
  document.addEventListener('click', function (e) {
    if (!e.target) return;
    if (e.target.id === 'facok') { e.preventDefault(); saveFacAll(); return; }
    var pick = e.target.closest ? e.target.closest('[data-facpick]') : null;
    if (pick) {
      e.preventDefault();
      /* 先把手改的內容收回 SEL，重開面板才不會丟 */
      ['tgt', 'own', 'bor', 'g1', 'g2', 'g3', 'g4'].forEach(function (k) { if (SEL[k]) collectCol(k); });
      REOPEN_FAC = true;
      GSLOT = pick.dataset.facpick;
      document.getElementById('md-fac').classList.remove('on');
      openModal('bor');
      return;
    }
    var add = e.target.closest ? e.target.closest('[data-f3add]') : null;
    if (add) {
      e.preventDefault();
      var w = add.dataset.f3add;
      /* 先收全部列，避免重建時其他列已輸入的內容被丟掉 */
      ['tgt', 'own', 'bor', 'g1', 'g2', 'g3', 'g4'].forEach(function (k) { if (SEL[k]) collectCol(k); });
      FAC3N[w]++;
      renderFacAll();
      return;
    }
    if (e.target.closest && e.target.closest('[data-facclose]')) {
      document.getElementById('md-fac').classList.remove('on');
      return;
    }
  }, true);

  function renderSlot(which){
    const box = document.getElementById('slot-' + which);
    const c = SEL[which];
    const head = '<div class="sh"><b>' + box.dataset.name + '</b><span>' + box.dataset.sub + '</span>'
      + (c && c._src === 'friend' ? '<span class="pcsrc friend" title="來源：朋友庫">🤝 朋友庫</span>' : '')
      + ((which === 'own' || which === 'bor') ? '<span class="cmp off" data-slotcmp></span>' : '') + '</div>';
    const clr = '<button type="button" class="slotclr" data-clr="' + which + '" title="清除這一格">✕</button>';
    if (!c){ box.classList.add('vacant'); box.innerHTML = head + '<div class="uiempty big">點此選馬</div>'; return; }
    box.classList.remove('vacant');
    if (which.charAt(0) === 'g'){
      const cid = String(c.cid || '');
      const av = cid ? '<img class="av" src="uma_assets/' + cid + '.png" alt="">' : '<div class="av ph">?</div>';
      box.innerHTML = clr + head + '<div class="gpmini">' + av
        + '<div class="gpn"><b>' + esc(c.name) + '</b><i>' + (c.title ? '［' + esc(strip(c.title)) + '］' : '') + '</i></div>'
        + '</div>' + (ficoHTML(c.fico) || '<div class="gpnof">未錄因子</div>');
      return;
    }
    box.innerHTML = clr + head + cardHTML(c, true) + ficoHTML(c.fico);
  }

  /* ===== 血統防呆（Q48，按日文維基規則修正）=====
     只有兩條是硬規則（遊戲真的不讓選）：
       ①待練馬娘不能當自己的繼承馬 → 目標 ≠ 父母A／父母B
       ②兩個繼承馬不能同名 → 父母A ≠ 父母B（衣裝不同也算同一隻）
     祖父母那四位不受限：日文維基明寫「祖父母可以與育成馬娘同名，也可以與另一位繼承馬娘同名」，
     只把該格相性算 0。所以祖父母撞名只提示、不擋。 */
  var PEDKEYS = ['tgt','own','bor','g1','g2','g3','g4'];
  var HARDKEYS = ['tgt','own','bor'];      /* 硬衝突只看這三格 */
  var GPKEYS = ['g1','g2','g3','g4'];
  function pedId(c){ return c ? String(c.ch || c.name || c.cid || '') : ''; }
  /* 硬衝突：待練／父母A／父母B 之間同名 */
  function badPed(){
    var seen = {}, out = [];
    HARDKEYS.forEach(function(k){
      var c = SEL[k]; if (!c) return;
      var id = pedId(c); if (!id) return;
      if (seen[id]) out.push({a: seen[id], b: k, name: c.name || '', title: c.title || ''});
      else seen[id] = k;
    });
    return out;
  }
  /* 軟衝突：祖父母四位與任一格同名（含彼此）→ 該格相性 0，可用但不划算 */
  function softPed(){
    var seen = {}, dup = {};
    PEDKEYS.forEach(function(k){
      var c = SEL[k]; if (!c) return;
      var id = pedId(c); if (!id) return;
      if (seen[id] !== undefined){ dup[seen[id]] = dup[k] = 1; } else seen[id] = k;
    });
    return GPKEYS.filter(function(k){ return dup[k] && SEL[k]; }).map(function(k){
      var mate = '', id = pedId(SEL[k]);
      PEDKEYS.forEach(function(j){ if (j !== k && SEL[j] && pedId(SEL[j]) === id && !mate) mate = j; });
      return {key: k, mate: mate, name: SEL[k].name || ''};
    });
  }
  function flagDup(bad, soft){
    bad = bad || badPed();
    soft = soft || softPed();
    var mark = {}, smark = {};
    bad.forEach(function(x){ mark[x.a] = 1; mark[x.b] = 1; });
    soft.forEach(function(x){ smark[x.key] = 1; });
    PEDKEYS.forEach(function(k){
      var el = document.getElementById('slot-' + k);
      if (!el) return;
      if (mark[k]) el.classList.add('dup'); else el.classList.remove('dup');
      if (smark[k]) el.classList.add('idup'); else el.classList.remove('idup');
      var tip = el.querySelector('.duptip');
      if (mark[k]){
        if (!tip){ tip = document.createElement('div'); tip.className = 'duptip'; el.appendChild(tip); }
        tip.textContent = '待練馬娘與父母不能同名，血統不成立';
      } else if (tip){ tip.parentNode.removeChild(tip); }
      var itip = el.querySelector('.iduptip');
      if (smark[k]){
        if (!itip){ itip = document.createElement('div'); itip.className = 'iduptip'; el.appendChild(itip); }
        itip.textContent = '同名馬娘：這格相性算 0（可以選，但繼承率會掉）';
      } else if (itip){ itip.parentNode.removeChild(itip); }
    });
    return bad;
  }

  const ITEMS = [['草地','turf'],['沙地','dirt'],['短距離','d1'],['一哩','d2'],['中距離','d3'],['長距離','d4'],
                 ['領頭','s1'],['前列','s2'],['居中','s3'],['後追','s4']];
  const SKDB = DATA.skills || {};
  const CATN = {spd:'速度',acc:'加速',rec:'回復',con:'條件',deb:'妨害',vw:'視野',uni:'獨特'};
  function esc(s){ return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/"/g,'&quot;').replace(/</g,'&lt;').replace(/>/g,'&gt;'); }
  function lvHTML(v){
    v = v || '?';
    const c = ('SABCDEFG'.indexOf(v) === 0 || 'SABCDEFG'.indexOf(v) > 0) ? v : 'Q';
    return '<b class="al' + c + '">' + v + '</b>';
  }
  let toastT = null;
  function toast(msg){
    if (window.UI && UI.toast){ UI.toast(msg, 1800); return; }
    let el = document.getElementById('toast');
    if (!el){ el = document.createElement('div'); el.id = 'toast'; document.body.appendChild(el); }
    el.textContent = msg; el.classList.add('on');
    clearTimeout(toastT);
    toastT = setTimeout(function(){ el.classList.remove('on'); }, 1800);
  }

  function renderRes(){
    const t = SEL.tgt, f = SEL.own, m = SEL.bor;
    const res = document.getElementById('res');
    if (!t){ res.innerHTML = '<div class="uiempty big">先選「待練馬娘」，再選父母A／父母B</div>'; return; }

    let aptHtml = '<div class="apt">';
    ITEMS.forEach(function(it){
      aptHtml += '<span class="an">' + it[0] + '</span>' + lvHTML(t[it[1]]);
    });
    aptHtml += '</div>';

    let upHtml = '<div class="uplist">選齊父母後列出</div>';
    let upRows = [];
    if (f && m){
      ITEMS.forEach(function(it){
        const cv = RK[t[it[1]]] || 0, fv = RK[f[it[1]]] || 0, mv = RK[m[it[1]]] || 0;
        if (Math.max(fv, mv) > cv){
          upRows.push('<div class="ur"><span>' + it[0] + '</span>' + lvHTML(t[it[1]])
            + (fv > cv ? lvHTML(f[it[1]]) : '<b class="none">—</b>')
            + (mv > cv ? lvHTML(m[it[1]]) : '<b class="none">—</b>') + '</div>');
        }
      });
      upHtml = upRows.length
        ? '<div class="uptable"><div class="uhd"><span>項目</span><span>子</span><span>父</span><span>母</span></div>'
          + upRows.join('') + '</div>'
        : '<div class="uplist">暫無（父母所選適性皆不高於待練馬娘）</div>';
    }

    let skHtml = '<div class="uplist">選齊父母後列出</div>';
    let skCount = 0, uCount = 0;
    if (f && m){
      const subIds = new Set((t.sk || []).map(function(s){ return s[0]; }));
      const map = new Map();
      [['父', f], ['母', m]].forEach(function(pair){
        (pair[1].sk || []).forEach(function(s){
          const id = s[0];
          if (subIds.has(id)) return;
          let e = map.get(id);
          if (!e){ e = {id: id, from: [], src: new Set()}; map.set(id, e); }
          if (e.from.indexOf(pair[0]) < 0) e.from.push(pair[0]);
          e.src.add(s[1]);
        });
      });
      const arr = Array.from(map.values());
      arr.sort(function(x, y){
        const a = SKDB[x.id] || ['', 'spd', 0, ''], b = SKDB[y.id] || ['', 'spd', 0, ''];
        return (b[2] - a[2]) || String(a[0]).localeCompare(String(b[0]));
      });
      skCount = arr.length;
      uCount = arr.filter(function(x){ return x.src.has('u'); }).length;
      skHtml = '<div class="skwrap">' + arr.map(function(x){
        const inf = SKDB[x.id] || [String(x.id), 'spd', 0, '（無效果說明）'];
        return '<span class="skl c-' + inf[1] + (inf[2] ? ' gold' : '') + '" data-nm="' + esc(inf[0])
             + '" data-t="' + (CATN[inf[1]] || '') + '" data-desc="' + esc(inf[3]) + '">' + esc(inf[0])
             + '<i class="skf">' + x.from.join('＋') + '</i></span>';
      }).join('') + '</div>';
      if (!arr.length) skHtml = '<div class="uplist">父母技能待練馬娘皆已擁有</div>';
    }

    let pairHtml = '';
    if (f && m){
      const pr = pairFull(t.ch, f, m);
      const sy = relSym(pr.score);
      pairHtml += '<div class="pairline rel"><span>雙親側相性（含三代）</span>'
        + ' <i class="' + sy[1] + '">' + sy[0] + '</i><span class="pnote">含G1共同勝鞍'
        + (pr.full ? '' : '・資料未齊為下限') + '</span></div>';
    } else {
      const r1 = f ? relScore(t.ch, f.ch) : null;
      const r2 = m ? relScore(t.ch, m.ch) : null;
      const sumPart = [r1, r2].filter(function(x){ return x != null; })
        .reduce(function(x, y){ return x + y; }, 0);
      const sy = relSym(sumPart);
      pairHtml += '<div class="pairline rel"><span>雙親側相性（含三代）</span>'
        + ' <i class="' + sy[1] + '">' + sy[0] + '</i><span class="pnote">只選單邊／資料未齊為下限</span></div>';
    }

    res.innerHTML = '<div class="rsum">'
      + '<span>父母A　<b>' + (f ? f.name : '未選') + '</b>' + (f ? '<i>［' + strip(f.title) + '］</i>' : '') + '</span>'
      + '<span>父母B　<b>' + (m ? m.name : '未選') + '</b>' + (m ? '<i>［' + strip(m.title) + '］</i>' : '') + '</span>'
      + '<span>目標　<b>' + t.name + '</b><i>［' + strip(t.title) + '］</i></span>'
      + '</div>'
      + pairHtml
      + '<div class="rg">'
      + '<div class="rc"><h4>待練馬娘　' + t.name + '</h4>' + aptHtml + '</div>'
      + '<div class="rc"><h4>可提升適性<i>' + (upRows.length ? upRows.length + ' 項' : '') + '</i></h4>' + upHtml + '</div>'
      + '<div class="rc"><h4>可繼承技能<i>' + (f && m ? '共 ' + skCount + ' 條・固有 ' + uCount : '') + '</i></h4>' + skHtml + '</div>'
      + '</div>';
  }

  document.querySelectorAll('.slot').forEach(function(s){
    s.dataset.name = s.querySelector('b').textContent;
    s.dataset.sub = s.querySelector('.sh span').textContent;
  });
  document.querySelectorAll('[data-open]').forEach(function(s){
    s.addEventListener('click', function(){ openModal(s.dataset.open); });
  });
  document.querySelectorAll('[data-gp]').forEach(function(s){
    s.addEventListener('click', function(){ GSLOT = s.dataset.gp; openModal('bor'); });
  });
  /* 每格右上角的「清除」：只清這一格，不動其他格 */
  document.addEventListener('click', function(e){
    var b = e.target.closest ? e.target.closest('[data-clr]') : null;
    if (!b) return;
    e.preventDefault(); e.stopPropagation();
    var w = b.dataset.clr;
    SEL[w] = null;
    renderSlot(w);
    if (w === 'tgt') rebuildPlans();
    renderRes();
    refreshAll();
    toast('已清除「' + (SLOTNAME[w] || w) + '」');
  }, true);
  document.querySelectorAll('.mclose').forEach(function(b){
    b.addEventListener('click', function(){ closeModal(b.dataset.close); });
  });
  document.querySelectorAll('.md').forEach(function(md){
    md.addEventListener('click', function(e){ if (e.target === md) md.classList.remove('on'); });
  });
  document.querySelectorAll('.mdlist').forEach(function(list){
    if (list.id === 'pdbList') return;   /* 種馬庫管理有自己的按鈕處理 */
    list.addEventListener('click', function(e){
      const el = e.target.closest('.mc, .pc');
      if (!el) return;
      const which = list.id.replace('list-', '');
      if (el.dataset.pid) {
        const p = parentById(el.dataset.pid);
        if (p) pickParentRec(which, p);
        return;
      }
      const c = findCard(which, el.dataset.cid);
      if (!c) return;
      const dst = (which === 'bor' && GSLOT) ? GSLOT : which;
      /* 硬規則：目標不能當自己的繼承馬、兩位父母不能同名；祖父母可同名（相性 0，只提示） */
      const clash = HARDKEYS.indexOf(dst) < 0 ? [] : HARDKEYS.filter(function(k){
        return k !== dst && SEL[k] && pedId(SEL[k]) === pedId(c);
      });
      if (clash.length){
        toast('「' + (c.name || '') + '」已在「' + (SLOTNAME[clash[0]] || clash[0])
          + '」：待練馬娘不能當自己的繼承馬，兩位父母也不能同名（衣裝不同也算）');
        return;
      }
      var softMate = null;
      HARDKEYS.concat(GPKEYS).some(function(k){
        if (k !== dst && SEL[k] && pedId(SEL[k]) === pedId(c)){ softMate = k; return true; }
        return false;
      });
      if (softMate){
        toast('已放入「' + (SLOTNAME[dst] || dst) + '」・與「' + (SLOTNAME[softMate] || softMate)
          + '」同名：祖父母這層允許同名，但那格相性算 0，能用但繼承率會掉');
      }
      SEL[dst] = c;
      renderSlot(dst);
      GSLOT = null;
      closeModal(which);
      if (dst === 'tgt') rebuildPlans();
      renderRes();
      refreshAll();
      if (REOPEN_FAC){ REOPEN_FAC = false; openFacAll(); }
    });
  });

  idxBuild();
  ['own','bor','tgt','g1','g2','g3','g4'].forEach(renderSlot);
  renderRes();
  refreshAll();

  /* 技能說明浮層由 _ui 統一注入（懸停顯示） */
  /* ===== 繼承命中率 ===== */
  const PBS = {'青': [0, .70, .80, .90], '赤': [0, .02, .03, .05],
               '綠': [0, .05, .10, .15], '白': [0, .03, .06, .09]};
  function pct(x){ var v = x * 100; return (v >= 10 ? v.toFixed(0) : v.toFixed(1)) + '%'; }
  function factorsOf(c){
    const f = (c && c.fico) || {}, out = [];
    (f['青'] || []).forEach(function(x){ if (x && x['★'] && x['項']) out.push({k:'青:' + x['項'], t:'青', n:x['項'], s:x['★']}); });
    if (f['赤'] && f['赤']['★'] && f['赤']['項']) out.push({k:'赤:' + f['赤']['項'], t:'赤', n:f['赤']['項'], s:f['赤']['★']});
    (f['白'] || []).forEach(function(x){ if (x && x['名'] && x['★']) out.push({k:'白:' + x['名'], t:'白', n:x['名'], s:x['★']}); });
    if (f['綠'] && f['綠']['★']) out.push({k:'綠:固有', t:'綠', n:'固有技能', s:f['綠']['★']});
    return out;
  }
  const NTRY = {'青': 3, '赤': 2, '綠': 2, '白': 2};
  function paintProb(){
    var box = document.getElementById('pvgrid'), nt = document.getElementById('pvnote');
    var bt = document.getElementById('btnsave'), hh = document.getElementById('svhint');
    if (!box) return;
    var t = SEL.tgt, a = SEL.own, b = SEL.bor, ok3 = !!(t && a && b);
    var bad = flagDup(), soft = softPed();
    if (bt) bt.disabled = !ok3 || bad.length > 0;
    if (hh){
      if (bad.length){
        hh.textContent = '✕ 血統不成立：' + bad.map(function(x){
          return (SLOTNAME[x.a] || x.a) + ' 與 ' + (SLOTNAME[x.b] || x.b) + ' 都是「' + x.name + '」';
        }).join('；') + '。待練馬娘不能當自己的繼承馬，兩位父母也不能同名（衣裝不同也算）';
      } else if (soft.length){
        hh.textContent = '⚠ ' + soft.map(function(x){
          return (SLOTNAME[x.key] || x.key) + ' 與 ' + (SLOTNAME[x.mate] || x.mate) + ' 同名「' + x.name + '」';
        }).join('；') + '：祖父母可以和上面同名，只是那格相性算 0，能用但不划算。';
      } else {
        hh.textContent = ok3
          ? '寫入「種馬庫」時，這匹會連同父母與祖父母的血統一起存檔。'
          : '需在本地服務（127.0.0.1:8472）下打開才能寫入資料庫。';
      }
      if (hh.classList){ hh.classList.toggle('bad', bad.length > 0); hh.classList.toggle('warn', !bad.length && soft.length > 0); }
    }
    if (!ok3){
      box.innerHTML = '<div class="pvnote">選齊待練馬娘與兩位父母後顯示。</div>';
      if (nt) nt.textContent = '';
      return;
    }
    var agg = {}, order = [];
    [['own', 0], ['bor', 0], ['g1', 1], ['g2', 1], ['g3', 1], ['g4', 1]].forEach(function(sk){
      var c = SEL[sk[0]]; if (!c) return;
      var rel;
      if (sk[1]){
        var pslot = (sk[0] === 'g1' || sk[0] === 'g2') ? 'own' : 'bor';
        var pcard = SEL[pslot];
        rel = pcard ? relScore3(t.ch, pcard.ch, c.ch) : relScore(t.ch, c.ch);
      } else {
        rel = sideCompat(t.ch, c).score;
      }
      var mul = 1 + rel / 100, half = sk[1] ? 0.5 : 1;
      factorsOf(c).forEach(function(fa){
        var p = Math.min(1, PBS[fa.t][fa.s] * mul * half);
        var e = agg[fa.k];
        if (!e){ e = agg[fa.k] = {k: fa.k, t: fa.t, n: fa.n, s: fa.s, srcs: [], ps: []}; order.push(fa.k); }
        e.srcs.push({slot: sk[0], name: c.name, p: p, rel: rel, gp: sk[1]});
        e.ps.push(p);
      });
    });
    var arr = order.map(function(k){ return agg[k]; }).sort(function(x, y){
      var tx = 1 - x.ps.reduce(function(z, p){ return z * Math.pow(1 - p, NTRY[x.t]); }, 1);
      var ty = 1 - y.ps.reduce(function(z, p){ return z * Math.pow(1 - p, NTRY[y.t]); }, 1);
      return ty - tx;
    });
    var h = '';
    if (!arr.length){
      h = '<div class="pvnote">六位都還沒有因子：先用上方「✎ 編輯七匹因子」，或截圖匯入填好星級。</div>';
    } else {
      arr.forEach(function(e){
        var tot = 1 - e.ps.reduce(function(z, p){ return z * Math.pow(1 - p, NTRY[e.t]); }, 1);
        var src = e.srcs.map(function(x){
          return (SLOTNAME[x.slot] || x.slot) + ' ' + (x.p * 100).toFixed(0) + '%';
        }).join('　');
        h += '<div class="pvt"><b>' + esc(e.n) + ' ★' + e.s + '</b>'
           + '<em>' + (tot >= 1 ? '100%' : pct(tot)) + '</em>'
           + '<s>' + src + '　×' + NTRY[e.t] + ' 次</s></div>';
      });
    }
    box.innerHTML = h;
    if (nt) nt.textContent = '合計＝1−∏(1−p)^n，各來源獨立判定；每次判定 p＝基礎率×(1＋相性÷100)，祖父母再 ×0.5。'
      + '青因子判 3 次（開局＋2年目＋3年目），白／赤／綠判 2 次。同一因子在多個來源出現會累加。';
  }

  /* ===== 保存到種馬庫 ===== */
  function bloodRec(c, gp, gm){
    if (!c) return null;
    function one(x){
      if (!x) return null;
      return {
        'card_id': String(x.cid || ''), 'char_id': String(x.ch || ''),
        '角色名': x.name, '衣裝': x.title || '',
        '適性': { '草地': x.turf, '沙地': x.dirt, '短距離': x.d1, '一哩': x.d2, '中距離': x.d3, '長距離': x.d4,
                  '領頭': x.s1, '前列': x.s2, '居中': x.s3, '後追': x.s4 },
        '成長率': x.gr || '', '固有': x.uni || '',
        '因子': x.fico || null,
        'G1勝鞍': (x._g1 != null ? x._g1 : null)
      };
    }
    return {
      'card_id': String(c.cid), 'char_id': String(c.ch || ''),
      '角色名': c.name, '衣裝': c.title || '',
      '適性': { '草地': c.turf, '沙地': c.dirt, '短距離': c.d1, '一哩': c.d2, '中距離': c.d3, '長距離': c.d4,
                '領頭': c.s1, '前列': c.s2, '居中': c.s3, '後追': c.s4 },
      '成長率': c.gr || '', '固有': c.uni || '',
      '因子': c.fico || null,
      'G1勝鞍': (c._g1 != null ? c._g1 : null),
      '父': one(gp), '母': one(gm)
    };
  }
  function setSaveLib(lib){
    SAVE_LIB = lib === 'friend' ? 'friend' : 'own';
    var box = document.getElementById('svlib');
    if (box) box.querySelectorAll('button').forEach(function(b){ b.classList.toggle('on', b.dataset.lib === SAVE_LIB); });
    var go = document.getElementById('svgo');
    if (go && !CUR_PID && !go.disabled) go.textContent = SAVE_LIB === 'friend' ? '寫入朋友庫' : '寫入自有庫';
  }
  function openSave(){
    if (!(SEL.tgt && SEL.own && SEL.bor)){ toast('先選齊三格'); return; }
    var bad0 = badPed();
    if (bad0.length){ toast('待練馬娘與父母不能同名，先改掉再存'); return; }
    var gs = ['g1', 'g2', 'g3', 'g4'].map(function(k){ return SEL[k] ? SEL[k].name : '未選'; });
    var curRec = CUR_PID ? parentById(CUR_PID) : null;
    var curMem = !!(curRec && pdbSrc(curRec) === 'mem');
    setSaveLib(curRec && pdbSrc(curRec) === 'friend' ? 'friend' : 'own');
    var libBox = document.getElementById('svlib');
    if (libBox) libBox.querySelectorAll('button').forEach(function(b){ b.disabled = curMem; });
    document.getElementById('svwho').textContent =
      '目標：' + SEL.tgt.name + ' ' + (SEL.tgt.title || '')
      + '　｜　父母：' + SEL.own.name + '（A）＋' + SEL.bor.name + '（B）'
      + '　｜　祖父母：' + gs.join('／')
      + (curMem ? '　｜　唯讀匯入唯讀，可按「改為新增一筆」另存手動副本'
                : (CUR_PID ? '　｜　將更新原紀錄 ' + CUR_PID + '（不新增）' : ''));
    var go = document.getElementById('svgo');
    if (go){ go.textContent = curMem ? '唯讀不可更新' : (CUR_PID ? '更新這筆紀錄' : (SAVE_LIB === 'friend' ? '寫入朋友庫' : '寫入自有庫')); go.disabled = curMem; }
    document.getElementById('svm').classList.add('on');
  }
  function closeSave(){ document.getElementById('svm').classList.remove('on'); }
  function svVal(id){ var el = document.getElementById(id); return el ? el.value.trim() : ''; }
  function svStar(id){ var el = document.getElementById(id); return el ? (parseInt(el.value, 10) || 0) : 0; }
  function doSave(){
    var t = SEL.tgt, a = SEL.own, b = SEL.bor;
    if (!(t && a && b)) return;
    var bad1 = badPed();
    if (bad1.length){ toast('待練馬娘與父母不能同名，先改掉再存'); return; }
    if (CUR_PID){
      var _cr = parentById(CUR_PID);
      if (_cr && pdbSrc(_cr) === 'mem'){
        toast('唯讀匯入為遊戲資料，唯讀不可更新；請按「改為新增一筆」另存手動副本');
        return;
      }
      var pid0 = CUR_PID;
      closeSave();
      updateRec(pid0, svVal('fnote'), SAVE_LIB);
      return;
    }
    var apt = {
      '草地': t.turf, '沙地': t.dirt,
      '短距離': t.d1, '一哩': t.d2, '中距離': t.d3, '長距離': t.d4,
      '領頭': t.s1, '前列': t.s2, '居中': t.s3, '後追': t.s4
    };
    var rec = {
      '庫': 'parents',
      '培育類型': '可借培育',
      'card_id': String(t.cid),
      'char_id': String(t.ch || ''),
      '角色名': t.name,
      '衣裝': t.title || '',
      '適性': apt,
      '成長率': t.gr || '',
      '固有': t.uni || '',
      '因子': t.fico || { '青': [], '赤': null, '白': [], '綠': { '★': 0 } },
      'G1勝鞍': (t._g1 != null ? t._g1 : null),
      '血統': { 'A': bloodRec(a, SEL.g1, SEL.g2), 'B': bloodRec(b, SEL.g3, SEL.g4) },
      '來源': {},  /*SNAPSHOT-SRC*/
      '備註': svVal('fnote'),
      '培育日': new Date().toISOString().slice(0, 10)
    };
    if (SAVE_LIB === 'friend') rec['庫別'] = '朋友';
    var btn = document.getElementById('svgo');
    btn.disabled = true; btn.textContent = '寫入中…';
    fetch('/api/parents').then(function(r){ return r.ok ? r.json() : { own: [], bor: [] }; })
      .catch(function(){ return { own: [], bor: [] }; })
      .then(function(db){
        var all = (db.own || []).concat(db.bor || []);
        function pick(cid){
          for (var i = all.length - 1; i >= 0; i--){
            if (String(all[i].card_id) === String(cid)) return all[i];
          }
          return null;
        }
        var ha = pick(a.cid), hb = pick(b.cid);
        rec['來源'] = {
          '父': a.name + ' ' + (a.title || ''), '母': b.name + ' ' + (b.title || ''),
          '父card': String(a.cid), '母card': String(b.cid),
          '父ch': String(a.ch || ''), '母ch': String(b.ch || ''),
          '父因子': (a.fico || (ha && ha['因子']) || null),
          '母因子': (b.fico || (hb && hb['因子']) || null),
          '父pid': ha ? (ha.id || '') : '', '母pid': hb ? (hb.id || '') : ''
        };
        return fetch('/api/save-parent', { method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(rec) });
      })
      .then(function(r){ return r.json(); })
      .then(function(j){
        btn.disabled = false; btn.textContent = SAVE_LIB === 'friend' ? '寫入朋友庫' : '寫入自有庫';
        if (j && j.ok){ toast('已存入「' + (SAVE_LIB === 'friend' ? '朋友庫' : '自有庫') + '」，共 ' + j.count + ' 筆'); closeSave();
          if (window.__reloadParents) window.__reloadParents(); }
        else { toast('寫入失敗：' + ((j && j.err) || '未知錯誤')); }
      })
      .catch(function(){ btn.disabled = false; btn.textContent = SAVE_LIB === 'friend' ? '寫入朋友庫' : '寫入自有庫';
        toast('連不上本地服務，請用 http://127.0.0.1:8472/ 打開本頁'); });
  }
  document.getElementById('btnsave').addEventListener('click', openSave);
  document.getElementById('btnfac3').addEventListener('click', function(){ EDIT_PID = null; openFacAll(); });
  document.getElementById('svcancel').addEventListener('click', closeSave);
  document.getElementById('svgo').addEventListener('click', doSave);
  (function(){
    var box = document.getElementById('svlib');
    if (box) box.addEventListener('click', function(e){
      var b = e.target.closest ? e.target.closest('button[data-lib]') : null;
      if (!b || b.disabled) return;
      setSaveLib(b.dataset.lib);
    });
  })();
  document.getElementById('svnew').addEventListener('click', function(){
    CUR_PID = null;
    var libBox = document.getElementById('svlib');
    if (libBox) libBox.querySelectorAll('button').forEach(function(b){ b.disabled = false; });
    var w = document.getElementById('svwho');
    if (w) w.textContent = w.textContent.replace(/　｜　將更新原紀錄 .*$/, '');
    var go = document.getElementById('svgo');
    if (go){ go.textContent = SAVE_LIB === 'friend' ? '寫入朋友庫' : '寫入自有庫'; go.disabled = false; }
    toast('改為新增一筆');
  });
  /*FB-MULTI*/
  var FB_MAX = 10, fbNext = 4;
  function updateFbCnt(){
    var el = document.getElementById('fbcnt');
    if (el) el.textContent = '已錄 ' + (fbNext - 1) + ' 條・上限 ' + FB_MAX;
  }
  function resetFb(){
    [].forEach.call(document.querySelectorAll('#svm .fr[id^="fbr"]'), function(r){ r.parentNode.removeChild(r); });
    fbNext = 4; updateFbCnt();
  }
  function addFbRow(){
    if (fbNext > FB_MAX){ toast('最多 ' + FB_MAX + ' 條'); return; }
    var n = fbNext, row = document.createElement('div');
    row.className = 'fr'; row.id = 'fbr' + n;
    row.innerHTML = '<label>白因子 ' + n + '</label><div class="fg">'
      + '<input type="text" id="fb' + n + 'n" placeholder="技能名">'
      + '<select id="fb' + n + '"><option value="0">★—</option><option value="1">★1</option><option value="2">★2</option><option value="3">★3</option></select></div>';
    var box = document.getElementById('fbaddrow');
    box.parentNode.insertBefore(row, box);
    fbNext = n + 1; updateFbCnt();
    var inp = document.getElementById('fb' + n + 'n'); if (inp) inp.focus();
  }
  var fbaddEl = document.getElementById('fbadd'); if (fbaddEl) fbaddEl.addEventListener('click', addFbRow);

  /*IMP-OCR*/
  var IMP_IMGS = [], IMP_GROUPS = [];
  var OWNERS = [['tgt', '待練馬娘'], ['own', '父母A'], ['bor', '父母B'], ['g1', '祖父1'], ['g2', '祖父2'], ['g3', '祖父3'], ['g4', '祖父4'], ['none', '不匯入']];
  var KIND_COLOR = { '青': '#8fd6fa', '赤': '#ff9ab3', '綠': '#d9bcff', '白': '#c8d1e0' };

  function impRenderQ() {
    var q = document.getElementById('impq');
    if (!IMP_IMGS.length) { q.innerHTML = ''; return; }
    q.innerHTML = IMP_IMGS.map(function (g, i) {
      return '<div class="impthumb"><img src="' + ((g && g.url) || '') + '"><i data-impdel="' + i + '">×</i></div>';
    }).join('');
    [].forEach.call(q.querySelectorAll('[data-impdel]'), function (b) {
      b.addEventListener('click', function () {
        IMP_IMGS.splice(parseInt(b.dataset.impdel, 10), 1);
        IMP_GROUPS = [];
        document.getElementById('impres').innerHTML = '';
        impRenderQ();
      });
    });
  }
  function impAddFiles(files) {
    var arr = [].slice.call(files).filter(function (f) { return f && f.type && f.type.indexOf('image/') === 0; });
    var base = IMP_IMGS.length;
    arr.forEach(function (f, k) {
      if (base + k >= 12) return;
      IMP_IMGS[base + k] = { url: '' };
      var fr = new FileReader();
      fr.onload = function () { IMP_IMGS[base + k] = { url: fr.result }; impRenderQ(); };
      fr.readAsDataURL(f);
    });
    if (arr.length) { toast('已加入 ' + arr.length + ' 張，按「開始識別」'); impState('loaded'); }
  }
  var IMP_TIMEOUT = 15000;   /* 單張識別上限：超時就放棄這張，回復手動 */
  function impRun() {
    IMP_IMGS = IMP_IMGS.filter(function (g) { return g && g.url; });
    if (!IMP_IMGS.length) { toast('先貼上或選擇圖片'); return; }
    var tip = document.getElementById('imptip');
    var total = IMP_IMGS.length, left = total, res = [];
    IMP_GROUPS = [];
    tip.textContent = '識別中… 0/' + total;
    IMP_IMGS.forEach(function (g, gi) {
      var ctrl = window.AbortController ? new AbortController() : null;
      var tm = ctrl ? setTimeout(function () { try { ctrl.abort(); } catch (e) {} }, IMP_TIMEOUT) : null;
      fetch('/api/ocr-factors', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ imgs: [g.url] }),
        signal: ctrl ? ctrl.signal : undefined
      }).then(function (r) { return r.json(); }).then(function (j) {
        var mt = (j && j.meta && j.meta[0]) || {};
        var ok = !!(j && j.ok);
        res[gi] = { url: g.url,
                    /* 識別失敗也要自己佔一格：若當成「同匹的下一張」併掉，後面的圖就會往前擠、槽位整體錯位 */
                    head: ok ? !!(j.head || mt.head) : true,
                    items: ok ? (j.items || []) : [], uma: mt.uma || null, failed: !ok,
                    factorLike: ok ? !!mt.factorLike : false };
      }).catch(function () {
        res[gi] = { url: g.url, head: true, items: [], uma: null, failed: true };
      }).then(function () {
        if (tm) clearTimeout(tm);
        left--;
        tip.textContent = left ? ('識別中… ' + (total - left) + '/' + total) : '識別完成，確認歸屬後按「寫入」';
        if (!left) { impGroup(res); impRenderRes(); }
      });
    });
  }
  // 按「有頭像的圖」切分：有頭像＝新的一匹馬開始，接著沒有頭像的圖都算同一匹
  function impGroup(res) {
    IMP_GROUPS = [];
    var cur = null;
    res.forEach(function (r) {
      if (!r) return;
      if (!cur || r.head) { cur = { urls: [], items: [], owner: null, seen: {}, guess: null,
                                    failed: !!r.failed, factorLike: !!r.factorLike }; IMP_GROUPS.push(cur); }
      if (!cur.guess && r.uma) cur.guess = r.uma;
      cur.urls.push(r.url);
      r.items.forEach(function (x) {
        var k = x.kind + '|' + (x.name || ('?' + (x.cell || []).join('_')));
        if (cur.seen[k]) return;
        cur.seen[k] = 1;
        x.on = !!cur.guess || cur.factorLike;   /* 認不出馬但看得出來是因子頁：因子照勾，等手動選馬再載入 */
        cur.items.push(x);
      });
    });
    impAssign();
  }
  function impAssign() {
    var order = ['tgt', 'own', 'bor', 'g1', 'g2', 'g3', 'g4'];
    IMP_GROUPS.forEach(function (g, i) { if (g && !g.owner) g.owner = order[i] || 'none'; });
    /* 由固有技能名認出是哪匹就自動填槽；認不到／槽裡已有馬就留給手動，不覆蓋手選 */
    var filled = 0;
    IMP_GROUPS.forEach(function (g) {
      if (!g || !g.guess) return;
      var w = g.owner;
      if (w !== 'tgt' && w !== 'own' && w !== 'bor') return;
      if (SEL[w]) return;
      var cid = String(g.guess.cid || '');
      var card = w === 'tgt' ? findCard('tgt', cid)
        : (findCard('bor', cid) || findCard('tgt', cid));
      if (!card) return;
      SEL[w] = card;
      renderSlot(w);
      g.autoFilled = true;
      filled++;
    });
    if (filled) { renderRes(); refreshAll(); }
  }
  var ATTRS = ['速度', '持久力', '力量', '意志力', '智力'];
  var APTS = ['草地', '沙地', '短距離', '一哩', '中距離', '長距離', '領頭', '前列', '居中', '後追'];
  function impNameCell(g, it, i, j) {
    if (it.kind === '青' || it.kind === '赤') {
      var opts = it.kind === '青' ? ATTRS : APTS;
      return '<select class="isn" data-g="' + i + '" data-j="' + j + '"><option value="">（請選）</option>'
        + opts.map(function (o) { return '<option value="' + o + '"' + (it.name === o ? ' selected' : '') + '>' + o + '</option>'; }).join('')
        + '</select>';
    }
    if (it.kind === '綠') return '<span class="isfix">固有技能</span>';
    return '<input type="text" class="isn" data-g="' + i + '" data-j="' + j + '" value="'
      + String(it.name || '').replace(/"/g, '&quot;') + '">';
  }
  function impRenderRes() {
    var box = document.getElementById('impres');
    var gs = IMP_GROUPS.filter(function (g) { return g; });
    if (!gs.length) { box.innerHTML = ''; return; }
    var h = '';
    IMP_GROUPS.forEach(function (g, i) {
      if (!g) return;
      var opts = OWNERS.map(function (o) {
        return '<option value="' + o[0] + '"' + (g.owner === o[0] ? ' selected' : '') + '>' + o[1] + '</option>';
      }).join('');
      var on = g.items.filter(function (x) { return x.on; }).length;
      var rows = g.items.map(function (it, j) {
        var col = KIND_COLOR[it.kind] || '#888';
        return '<span class="impi' + (it.on ? '' : ' off') + '">'
          + '<input type="checkbox" class="imck" data-g="' + i + '" data-j="' + j + '"' + (it.on ? ' checked' : '') + '>'
          + '<em style="color:' + col + '">' + (it.kind || '?') + '</em>'
          + impNameCell(g, it, i, j)
          + '<select class="iss" data-g="' + i + '" data-j="' + j + '">'
          + [1, 2, 3].map(function (n) { return '<option value="' + n + '"' + (it.star === n ? ' selected' : '') + '>★' + n + '</option>'; }).join('')
          + '</select></span>';
      }).join('') || '<span class="impn">（沒識別到因子）</span>';
      h += '<div class="impg"><div class="impgh"><img src="' + g.urls[0] + '">'
        + '<select data-owner="' + i + '">' + opts + '</select>'
        + (g.applied
            ? '<span class="impu ok" title="這組因子已寫進左邊那一格">已載入 ' + on + ' 條</span>'
            : g.guess ? '<span class="impu' + (g.autoFilled ? ' ok' : '') + '" title="固有：'
            + esc(g.guess.uni || '') + '">'
            + (g.autoFilled ? '已代入 ' : '識別 ') + esc(g.guess.name) + '</span>'
          : (g.factorLike
              ? '<span class="impu" title="因子已識別、只是認不出是哪匹；左邊槽位選好馬再按「寫入這幾位」即可">未識別馬娘·選好再載入</span>'
              : '<span class="impu bad" title="這張沒認出是哪匹、也不像因子頁；位置照圖序保留，請自己在下拉選">未識別·請手動選</span>'))
        + '<span class="impn">' + on + ' / ' + g.items.length + ' 條'
        + (g.urls.length > 1 ? ('　共 ' + g.urls.length + ' 張截圖') : '') + '</span></div>'
        + '<div class="improws">' + rows + '</div></div>';
    });
    h += '<div class="impfoot"><button type="button" class="svmore" id="imppapply">寫入這幾位</button>'
      + '<span class="svcap">可改名字／星級、取消勾選跳過；寫入後可用頁尾「✎ 編輯七匹因子」再細修</span></div>';
    box.innerHTML = h;
    [].forEach.call(box.querySelectorAll('[data-owner]'), function (sel) {
      sel.addEventListener('change', function () { IMP_GROUPS[parseInt(sel.dataset.owner, 10)].owner = sel.value; });
    });
    [].forEach.call(box.querySelectorAll('.imck'), function (ck) {
      ck.addEventListener('change', function () {
        var g = IMP_GROUPS[parseInt(ck.dataset.g, 10)];
        var it = g && g.items[parseInt(ck.dataset.j, 10)];
        if (!it) return;
        it.on = ck.checked;
        ck.closest('.impi').classList.toggle('off', !ck.checked);
        var n = g.items.filter(function (x) { return x.on; }).length;
        var lab = ck.closest('.impg').querySelector('.impn');
        if (lab) lab.textContent = n + ' / ' + g.items.length + ' 條';
      });
    });
    [].forEach.call(box.querySelectorAll('.isn'), function (el) {
      var fn = function () {
        var g = IMP_GROUPS[parseInt(el.dataset.g, 10)];
        var it = g && g.items[parseInt(el.dataset.j, 10)];
        if (it) it.name = el.value.trim();
      };
      el.addEventListener('change', fn);
      el.addEventListener('input', fn);
    });
    [].forEach.call(box.querySelectorAll('.iss'), function (sel) {
      sel.addEventListener('change', function () {
        var g = IMP_GROUPS[parseInt(sel.dataset.g, 10)];
        var it = g && g.items[parseInt(sel.dataset.j, 10)];
        if (it) it.star = parseInt(sel.value, 10) || 0;
      });
    });
    document.getElementById('imppapply').addEventListener('click', impApply);
  }
  function impApply() {
    var by = {};
    IMP_GROUPS.forEach(function (g) {
      if (!g || !g.owner || g.owner === 'none') return;
      var on = g.items.filter(function (x) { return x.on; });
      if (!on.length) return;
      (by[g.owner] = by[g.owner] || []).push.apply(by[g.owner], on);
    });
    var keys = Object.keys(by), done = 0, lost = 0, skipped = [];
    keys.forEach(function (w) {
      var c = SEL[w];
      if (!c) { skipped.push(SLOTNAME[w] || w); return; }
      var items = by[w], f = c.fico || {};
      var q = items.filter(function (x) { return x.kind === '青'; })[0];
      var r = items.filter(function (x) { return x.kind === '赤'; })[0];
      var gg = items.filter(function (x) { return x.kind === '綠'; })[0];
      lost += items.filter(function (x) { return x.kind === '白' && !x.name; }).length;
      var ws = items.filter(function (x) { return x.kind === '白' && x.name; });
      if (q && q.name) f['青'] = [{ '項': q.name, '★': q.star }];
      if (r && r.name) f['赤'] = { '項': r.name, '★': r.star };
      if (gg && gg.star) f['綠'] = { '★': gg.star };
      if (ws.length) f['白'] = ws.map(function (x) { return { '名': x.name, '★': x.star }; });
      c.fico = f;
      renderSlot(w);
      done++;
      IMP_GROUPS.forEach(function (g) { if (g && g.items.indexOf(items[0]) >= 0) g.applied = true; });
    });
    renderRes();
    impRenderRes();
    if (done) {
      toast('已寫入 ' + done + ' 匹的因子'
        + (lost ? '；另有 ' + lost + ' 條未認出名稱的白因子已略過，可手動補' : '')
        + (skipped.length ? '。' + skipped.join('／') + ' 還沒選馬：選好再按一次「寫入這幾位」，這次的因子都留著' : ''));
    } else if (skipped.length) {
      toast(skipped.join('／') + ' 還沒選馬：先在槽位選好，再按一次「寫入這幾位」，這次識別到的因子留著，不用重傳截圖');
    } else {
      toast('沒有寫入任何一匹');
    }
  }
  /* 匯入區三態：idle（未點） / armed（等待貼上，金框＋閃爍光标） / loaded（已有截圖，青框） */
  var IMP_TIP_IDLE = '貼上（Ctrl+V）或選圖，可一次多張：待練馬娘、父母A／B、祖父1–4 各自截一張。貼完按「開始識別」，再確認歸屬。';
  function impState(s) {
    var box = document.getElementById('impbox'), tip = document.getElementById('imptip');
    if (!box) return;
    if (s === 'armed') {
      box.classList.remove('loaded');
      box.classList.add('armed');
      tip.textContent = '現在可以貼上了：Ctrl+V 貼截圖，或把圖片拖進這一區';
    } else if (s === 'loaded') {
      box.classList.remove('armed');
      box.classList.add('loaded');
      tip.textContent = '已收到 ' + IMP_IMGS.length + ' 張截圖，按「開始識別」';
    } else {
      box.classList.remove('armed', 'loaded', 'dragover');
      tip.textContent = IMP_TIP_IDLE;
    }
  }
  (function () {
    var box = document.getElementById('impbox');
    if (!box) return;
    box.addEventListener('mousedown', function (e) {
      if (e.target.closest('#imprun') || e.target.closest('#impclear')) return;
      impState('armed');
    });
    box.addEventListener('dragover', function (e) {
      e.preventDefault();
      box.classList.add('armed', 'dragover');
      document.getElementById('imptip').textContent = '放開即可加入截圖';
    });
    box.addEventListener('dragleave', function () {
      box.classList.remove('dragover');
      if (!IMP_IMGS.length) impState('armed');
    });
    box.addEventListener('drop', function (e) {
      e.preventDefault();
      box.classList.remove('dragover');
      if (e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files.length) impAddFiles(e.dataTransfer.files);
    });
    document.addEventListener('mousedown', function (e) {
      if (box.contains(e.target)) return;
      if (IMP_IMGS.length) impState('loaded'); else impState('idle');
    });
  })();
  document.getElementById('impfilebtn').addEventListener('click', function () { document.getElementById('impfile').click(); });
  document.getElementById('impfile').addEventListener('change', function () { impAddFiles(this.files); this.value = ''; });
  document.getElementById('imprun').addEventListener('click', impRun);
  document.getElementById('impclear').addEventListener('click', function () {
    IMP_IMGS = []; IMP_GROUPS = [];
    document.getElementById('impres').innerHTML = '';
    impRenderQ();
    impState('idle');
  });
  document.addEventListener('paste', function (e) {
    var lst = ((e.clipboardData || {}).items) || [], fs = [];
    for (var i = 0; i < lst.length; i++) {
      if (lst[i].kind === 'file') { var f = lst[i].getAsFile(); if (f) fs.push(f); }
    }
    if (fs.length) { e.preventDefault(); impAddFiles(fs); }
  });
  /*IMP-END*/



  document.getElementById('svm').addEventListener('click', function(e){ if (e.target === this) closeSave(); });

</script>
<div class="facmd" id="md-fac"><div class="mbox">
  <div class="mh"><h3 id="facTitle">編輯七匹因子</h3><button type="button" class="mclose" data-facclose="1">✕ 關閉</button></div>
  <div class="faccols" id="faccols"></div>
  <div class="facfoot">
    <span class="fachtip" id="facTip">上排：待練馬娘／父母A／父母B；下排：祖父1–4（祖父1／2 屬父母A，祖父3／4 屬父母B）。白因子可一直加，名稱打幾個字就會跳候選、簡繁皆可。留空即該項無因子。</span>
    <button type="button" class="facok" id="facok">套用到三匹</button>
  </div>
</div></div>

</body></html>"""

from umalib import skill_style as _skill_style
from umalib import ui as _ui
from umalib import search as _search
out = (HTML.replace("__MODALS__", modals).replace("__DATA__", DATA).replace("__REL__", REL)
       .replace("__SEARCHJS__", _search.js())
       .replace("__UPDATED__", "更新 " + UPDATED)
       .replace("__OWNCNT__", str(len(_DB.get("horses") or [])))
       .replace("__RATECNT__", str(STAR_SIRES)))
_G = _ui.load()["grade_badge"]
for _k in ("S", "A", "B", "C"):
    out = out.replace("__G_%s_BG__" % _k, _G[_k]["bg"]).replace("__G_%s_FG__" % _k, _G[_k]["fg"])
out = _skill_style.apply(out)
out = _ui.apply(out)
open(os.path.join(BASE, "種馬配型庫.html"), "w", encoding="utf-8").write(out)
print("ok", os.path.getsize(os.path.join(BASE, "種馬配型庫.html")))
