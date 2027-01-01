# -*- coding: utf-8 -*-
"""按 场地(草地/沙地) x 距离 x 脚质 生成父母推荐：自有 + 可借（含固有技能描述）。
草地：草地B以上；沙地：沙地C以上。两种场地各出一套 距离x脚质 组合。"""
import json, os
from umalib import skill_style as _skill_style
from umalib.adapters import gametora

BASE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.join(BASE, "gametora_data", "characters.json")
MP = os.path.join(BASE, "馬娘庫.json")
ASSETS = os.path.join(BASE, "uma_assets")

chars = json.load(open(CH, encoding="utf-8"))
mine = json.load(open(MP, encoding="utf-8"))["horses"]

RANK = json.load(open(os.path.join(BASE, "基礎字典.json"), encoding="utf-8"))["aptitude_rank"]
def rk(v): return RANK.get(v, 0)

def uni_list(u):
    if not u: return []
    return u if isinstance(u, list) else [u]

def _u1(u, dc, rc):
    for cd in (u.get("conditions") or []):
        for grp in str(cd.get("condition", "")).split("@"):
            dO, rO, lim = True, True, False
            for p in grp.split("&"):
                if p.startswith("distance_type=="):
                    lim = True
                    if str(dc) not in p.split("==", 1)[1].split("|"): dO = False
                if p.startswith("running_style=="):
                    lim = True
                    if str(rc) not in p.split("==", 1)[1].split("|"): rO = False
            if dO and rO and lim: return True
    return False

def unique_ok(u, dc, rc): return any(_u1(x, dc, rc) for x in uni_list(u))

_DICT = json.load(open(os.path.join(BASE, "基礎字典.json"), encoding="utf-8"))
DISTS = [(x["name"], x["key"], x["short"]) for x in _DICT["distance"]]
RUNS = [(x["name"], x["key"], x["short"]) for x in _DICT["style"]]
# 场地：key, 显示名, 入池最低适性档（草地 B=5 / 沙地 C=4）
SITES = [(x["key"], x["name"], x["min_rank"]) for x in _DICT["ground"]]

def gmatch(dc, g):
    if dc in ("1", "2"): return 3 if g.get("速度", 0) >= 10 else 0
    if dc == "3": return 3 if (g.get("力量", 0) >= 10 or g.get("速度", 0) >= 10) else 0
    return 3 if g.get("持久力", 0) >= 10 else 0

def pack(x, dc, rc, dkey, rkey, skey):
    g = x["growth"]
    us = uni_list(x.get("skills_unique"))
    return {"name": x["name"], "title": x["title"], "cid": str(x["card_id"]),
            "d": x["aptitude"][dkey], "r": x["aptitude"][rkey],
            "site": x["aptitude"][skey],
            "gr": "/".join(str(g.get(k, 0)) for k in ["速度", "持久力", "力量", "意志力", "智力"]),
            "uni": "／".join((u.get("name") or "") for u in us),
            "desc": "　".join((u.get("desc") or "") for u in us),
            "ok": unique_ok(x.get("skills_unique"), dc, rc),
            "gmk": gmatch(dc, g)}

def grade_of(c):
    dv, rv = rk(c["d"]), rk(c["r"])
    if dv >= 6 and rv >= 6:
        g = "S" if (c["ok"] and c["gmk"]) else ("A" if (c["ok"] or c["gmk"]) else "B")
    elif dv >= 4 and rv >= 4:
        g = "C"
    else:
        g = "D"
    if rk(c.get("site")) < 6:                 # 场地只有B，降一档
        g = {"S": "A", "A": "B", "B": "C", "C": "D"}.get(g, "D")
    return g

GR = {"S": 0, "A": 1, "B": 2, "C": 3, "D": 4}
nt = {(x["name"], x["title"]): x for x in chars}

sections, need = [], set()
for skey, sname, smin in SITES:
    for dkey, dc, dshort in DISTS:
        rows = []
        for rkey, rc, rshort in RUNS:
            cands = []
            for x in chars:
                if not str(x.get("release_zh_tw") or "").strip(): continue
                a = x["aptitude"]
                if rk(a[sname]) < smin: continue
                dv, rv = rk(a[dkey]), rk(a[rkey])
                if dv < 4 or rv < 4: continue
                p = pack(x, dc, rc, dkey, rkey, sname)
                p["score"] = dv + rv + (6 if p["ok"] else 0) + gmatch(dc, x["growth"])
                cands.append(p)

            selfs = []
            for h in mine:
                a = h["aptitude"]
                if rk(a[sname]) < smin or rk(a[dkey]) < 4 or rk(a[rkey]) < 4: continue
                x = nt.get((h["name"], h["title"]))
                p = pack(x, dc, rc, dkey, rkey, sname) if x else {
                    "name": h["name"], "title": h["title"], "cid": None,
                    "d": a[dkey], "r": a[rkey], "site": a[sname],
                    "gr": "/".join(str(h["growth"].get(k, 0)) for k in ["速度", "持久力", "力量", "意志力", "智力"]),
                    "uni": "", "desc": "", "ok": False, "gmk": gmatch(dc, h["growth"])}
                p["score"] = rk(a[dkey]) + rk(a[rkey]) + (6 if p["ok"] else 0) + gmatch(dc, h["growth"])
                selfs.append(p)
            for c in selfs:
                c["grade"] = grade_of(c)
            selfs.sort(key=lambda c: (GR[c["grade"]], -c["score"], -rk(c["d"]) - rk(c["r"]), c["name"]))
            self_names = {s["name"] for s in selfs}

            bors, seen = [], set(self_names)
            self_nt = {(s["name"], s["title"]) for s in selfs}
            byname = {}
            for c in cands:
                byname.setdefault(c["name"], []).append(c)
            for arr in byname.values():
                arr.sort(key=lambda c: (GR[grade_of(c)], -c["score"], -rk(c["d"]) - rk(c["r"]), -int(c["cid"])))
            order = sorted(byname.items(), key=lambda kv: (kv[0] in self_names, GR[grade_of(kv[1][0])], -max(x["score"] for x in kv[1])))
            for nm, arr in order:
                first = True
                for c in arr:
                    if (c["name"], c["title"]) in self_nt: continue
                    c["same"] = (nm in self_names) or (not first)
                    first = False
                    c["grade"] = grade_of(c)
                    bors.append(c)
                seen.add(nm)

            row = {"run": rshort, "selfs": selfs, "bors": bors,
                   "nself": len(selfs), "nall": len(cands)}

            if skey == "turf" and dshort == "長" and rshort == "後追":
                row["selfs"].sort(key=lambda c: 0 if c["name"] == "黃金巨匠" else 1)
                row["bors"].sort(key=lambda c: 0 if c["name"] == "曼哈頓咖啡" else 1)

            rows.append(row)
            for c in row["selfs"] + row["bors"]:
                if c.get("cid"): need.add(c["cid"])
        sections.append({"site": skey, "site_name": sname, "d": dshort, "rows": rows})

# 图表资产：台服已实装全量补图（不再输出全库一览数据）
for x in chars:
    if not str(x.get("release_zh_tw") or "").strip(): continue
    need.add(str(x["card_id"]))

os.makedirs(ASSETS, exist_ok=True)
got, fail = 0, []
for cid in sorted(need):
    p = os.path.join(ASSETS, cid + ".png")
    if os.path.exists(p): continue
    data = gametora.fetch_character_thumb(cid, timeout=30)
    if not data:
        fail.append((cid, "fetch failed"))
        continue
    try:
        with open(p, "wb") as f:
            f.write(data)
        got += 1
    except Exception as e:
        fail.append((cid, str(e)))

# ---- 两个独立马库（自有 / 可借），供列表视图 ----
byid = {str(x["card_id"]): x for x in chars}
best = {}
for s in sections:
    for row in s["rows"]:
        for c in row["selfs"] + row["bors"]:
            cid = str(c.get("cid") or "")
            if not cid: continue
            g = c.get("grade") or "D"
            k = GR.get(g, 9)
            if cid not in best or k < best[cid][0]:
                best[cid] = (k, f'{s["site_name"]}・{s["d"]}・{row["run"]}', g)

SKS = {s["id"]: s for s in json.load(
    open(os.path.join(BASE, "gametora_data", "skills.json"), encoding="utf-8"))}
CON_KEYS = ("場地", "賽場", "晴天", "陰天", "雨天", "下雪", "雪", "沙浴", "賽馬娘",
            "閘位", "內側", "外側", "彎道", "直線", "上坡", "下坡", "坡", "距離",
            "檔位", "腳質", "跑法", "季節", "天氣")
DEB_KEYS = ("焦躁", "遲疑", "奪取", "變得不擅長", "牽制", "干擾", "束縛", "使盡", "下降", "妨害")


def skill_cat(nm, desc, rarity, iconid=None):
    """技能類型：統一走 _skill_style，勿在本檔另建副本。"""
    return _skill_style.cat_of_fields(nm, desc, rarity, iconid)
SKDB = {}


def cond_mask(rec):
    """技能条件 → 距離/腳質/場地適用位掩碼（0 = 不限）"""
    dm = rm = gm = 0
    has_d = has_r = has_g = False
    for cg in (rec.get("condition_groups") or []):
        s = (cg.get("condition") or "") + "&" + (cg.get("precondition") or "")
        for p in s.split("&"):
            if p.startswith("distance_type=="):
                has_d = True
                for v in p.split("==", 1)[1].split("|"):
                    v = v.strip()
                    if v.isdigit() and 1 <= int(v) <= 4:
                        dm |= 1 << (int(v) - 1)
            if p.startswith("running_style=="):
                has_r = True
                for v in p.split("==", 1)[1].split("|"):
                    v = v.strip()
                    if v.isdigit() and 1 <= int(v) <= 4:
                        rm |= 1 << (int(v) - 1)
            if p.startswith("ground_type=="):
                has_g = True
                for v in p.split("==", 1)[1].split("|"):
                    v = v.strip()
                    if v.isdigit() and 1 <= int(v) <= 2:
                        gm |= 1 << (int(v) - 1)
    return (dm if has_d else 0), (rm if has_r else 0), (gm if has_g else 0)


def skof(x):
    out, seen = [], set()
    for key, cat in (("skills_unique", "u"), ("skills_innate", "i"),
                     ("skills_awakening", "a"), ("skills_event", "e")):
        for s in (x.get(key) or []):
            sid = s.get("id")
            if sid is None or sid in seen: continue
            seen.add(sid)
            rec = SKS.get(sid) or {}
            nm = rec.get("name") or s.get("name") or ""
            desc = rec.get("desc") or s.get("desc") or ""
            c2, gold = skill_cat(nm, desc, rec.get("rarity"), rec.get("iconid"))
            if sid not in SKDB:
                SKDB[sid] = [nm, c2, 1 if gold else 0, desc]
            dm, rm, gm = cond_mask(rec)
            out.append([sid, cat, dm, rm, gm])
    return out

def mk(cid, x):
    a, g = x["aptitude"], x["growth"]
    us = uni_list(x.get("skills_unique"))
    b = best.get(cid)
    return {"cid": cid, "name": x["name"], "title": x["title"],
            "ch": x.get("char_id"),
            "turf": a["草地"], "dirt": a["沙地"],
            "d1": a["短距離"], "d2": a["一哩"], "d3": a["中距離"], "d4": a["長距離"],
            "s1": a["領頭"], "s2": a["前列"], "s3": a["居中"], "s4": a["後追"],
            "gr": "/".join(str(g.get(k, 0)) for k in ["速度", "持久力", "力量", "意志力", "智力"]),
            "uni": "／".join((u.get("name") or SKS.get(u.get("id"), {}).get("name") or "") for u in us),
            "desc": "　".join(((SKS.get(u.get("id")) or {}).get("desc") or u.get("desc") or "") for u in us),
            "grade": (b[2] if b else ""), "bsite": (b[1] if b else ""),
            "sk": skof(x)}

own_pool, own_ids = [], set()
for h in mine:
    x = nt.get((h["name"], h["title"]))
    if x:
        cid = str(x["card_id"]); rec = mk(cid, x); own_ids.add(cid)
    else:
        a = h["aptitude"]; cid = ""
        rec = {"cid": "", "name": h["name"], "title": h["title"], "ch": None, "turf": a["草地"], "dirt": a["沙地"],
               "d1": a["短距離"], "d2": a["一哩"], "d3": a["中距離"], "d4": a["長距離"],
               "s1": a["領頭"], "s2": a["前列"], "s3": a["居中"], "s4": a["後追"],
               "gr": "/".join(str(h["growth"].get(k, 0)) for k in ["速度", "持久力", "力量", "意志力", "智力"]),
               "uni": "", "desc": "", "grade": "", "bsite": "", "sk": []}
    own_pool.append(rec)

bor_pool = [mk(cid, byid[cid]) for cid in best if cid not in own_ids and cid in byid]

def keyf(c):
    return (GR.get(c["grade"], 5) if c["grade"] else 5,
            -sum(rk(c[k]) for k in ("d1", "d2", "d3", "d4")), c["name"])
own_pool.sort(key=keyf); bor_pool.sort(key=keyf)

json.dump({"pools": {"own": own_pool, "bor": bor_pool}, "skills": SKDB},
          open(os.path.join(BASE, "_parents.json"), "w", encoding="utf-8"),
          ensure_ascii=False, separators=(",", ":"))
print("池：自有", len(own_pool), "可借", len(bor_pool), "技能", len(SKDB))
print("需图", len(need), "新下载", got, "失败", len(fail))
for s in sections:
    tot = sum(len(r["selfs"]) + len(r["bors"]) for r in s["rows"])
    print(f'{s["site_name"]}×{s["d"]}｜组合 {len(s["rows"])}｜卡 {tot}')
