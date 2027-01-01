# -*- coding: utf-8 -*-
"""生成 因子評分庫.json 與 因子評分.html。

資料來源
  馬娘適性／固有／自帶技能：gametora_data/characters.json（276 筆）
  白因子池：gametora_data/skills.json 的普通技能（rarity 1/2，去重 968 條）
  種馬培育紀錄：父母庫.json（含血統 A/B 與祖父母）
  既有評級建議：種馬評級.json（47 匹，用於交叉校準）

評分總邏輯（本庫自成一套，寫在 _規則 裡供查）
  1. 四色單位：青＝屬性、赤＝適性、白＝技能、綠＝固有。
  2. 每顆因子先算「本身價值」＝單位基礎分 × 星級曲線；星級曲線非線性：1★0.4／2★0.7／3★1.0。
  3. 再算「目標適配分」＝本身價值 × 對位係數（距離／腳質／場地是否吻合），用於推薦與四選一。
  4. 種馬加權：遺傳鏈每往下一代打折——本馬 1.0、父母 0.55、祖父母 0.30；種馬輸出的是「期望繼承值」。
  5. 分檔：S／A／B 依分數門檻與同色百分位雙重判定，避免全員 S。

用法
  python _gen_factor_score.py          只建 因子評分庫.json
  python _gen_factor_score.py full     再出 因子評分.html
"""

import json
import math
import os
import re
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, "因子評分庫.json")
OUT = os.path.join(BASE, "因子評分.html")
SKILLS = os.path.join(BASE, "gametora_data", "skills.json")
CHARS = os.path.join(BASE, "gametora_data", "characters.json")
SUPPORTS = os.path.join(BASE, "gametora_data", "supports.json")
PARENTS = os.path.join(BASE, "父母庫.json")
RATING = os.path.join(BASE, "種馬評級.json")

DIST = ["短距離", "一哩", "中距離", "長距離"]
STYLE = ["領頭", "前列", "居中", "後追"]
GROUND = ["草地", "沙地"]
APT = ["草地", "沙地", "短距離", "一哩", "中距離", "長距離", "領頭", "前列", "居中", "後追"]
ATTR = ["速度", "持久力", "力量", "意志力", "智力"]

GRADE = {"S": 5, "A": 4, "B": 3, "C": 2, "D": 1, "E": 0.5, "F": 0.2, "G": 0.1}

# 效果類型 → (權重, 類別)。GameTora 的 effects[].type
EFF = {
    1: (1.00, "速度"), 2: (0.90, "持久力"), 3: (0.80, "力量"), 4: (0.80, "意志力"),
    5: (0.55, "智力"), 8: (1.05, "回復"), 9: (1.20, "回復"), 21: (0.70, "走位"),
    22: (0.30, "視野"), 27: (1.15, "速度"), 28: (0.45, "速度上限"), 31: (1.10, "加速"),
    32: (0.45, "其他"), 502: (0.50, "其他"), 503: (0.50, "其他"), 506: (0.50, "其他"),
    507: (0.50, "其他"), 508: (0.50, "其他"),
}

DIST_TOKEN = ["短距離", "一哩", "中距離", "長距離"]
STYLE_TOKEN = ["領頭", "前列", "居中", "後追"]
GROUND_TOKEN = ["沙地", "草地"]
SEG_TOKEN = ["最終直線", "最終彎道", "直線", "彎道", "上坡", "下坡", "序盤", "終盤"]

DIST_CODE = {"1": "短距離", "2": "一哩", "3": "中距離", "4": "長距離"}
STYLE_CODE = {"1": "領頭", "2": "前列", "3": "居中", "4": "後追"}
GROUND_CODE = {"1": "草地", "2": "沙地"}


def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def tags_of(name, cond):
    """從技能名與發動條件推 距離／腳質／場地／賽道 標籤。"""
    t = {"距離": [], "腳質": [], "場地": [], "賽道": []}
    for k in DIST_TOKEN:
        if k in name:
            t["距離"].append(k)
    for k in STYLE_TOKEN:
        if k in name:
            t["腳質"].append(k)
    for k in GROUND_TOKEN:
        if k in name:
            t["場地"].append(k)
    for k in SEG_TOKEN:
        if k in name:
            t["賽道"].append(k)
    for m in re.finditer(r"distance_type\s*==\s*(\d)", cond):
        d = DIST_CODE.get(m.group(1))
        if d and d not in t["距離"]:
            t["距離"].append(d)
    for m in re.finditer(r"running_style\s*==\s*(\d)", cond):
        s = STYLE_CODE.get(m.group(1))
        if s and s not in t["腳質"]:
            t["腳質"].append(s)
    for m in re.finditer(r"ground_type\s*==\s*(\d)", cond):
        g = GROUND_CODE.get(m.group(1))
        if g and g not in t["場地"]:
            t["場地"].append(g)
    return t


def unique_names():
    """固有技能名單：這些走綠因子，不算白因子。"""
    out = set()
    for c in load(CHARS):
        for n in (c.get("skills_unique") or []):
            nm = n.get("name") if isinstance(n, dict) else n
            if nm:
                out.add(nm.strip())
    return out


def zh_skill_ids():
    """台服已實裝馬娘（219）＋已實裝支援卡（471）的技能 id 全集。

    白池只允許這些 id，避免日服未實裝、無台服譯名的技能混進來（曾出現 97 條日文名）。
    """
    ids = set()
    for c in load(CHARS):
        if not c.get("release_zh_tw"):
            continue
        for k in ("skills_unique", "skills_innate", "skills_awakening", "skills_event"):
            for x in (c.get(k) or []):
                if isinstance(x, dict) and x.get("id"):
                    ids.add(int(x["id"]))
    if os.path.exists(SUPPORTS):
        for s in load(SUPPORTS):
            if not s.get("release_zh_tw"):
                continue
            for k, v in s.items():
                if "skill" in k.lower() and isinstance(v, list):
                    for x in v:
                        if isinstance(x, dict) and x.get("id"):
                            ids.add(int(x["id"]))
    return ids


def build_white():
    sk = load(SKILLS)
    allowed = zh_skill_ids()
    uniq = unique_names()
    def white_ok(s):
        nm = (s.get("name") or "").strip()
        if not nm or nm in uniq:
            return False
        if s.get("rarity") not in (1, 2):
            return False
        if allowed and int(s.get("id") or 0) not in allowed:
            return False
        # 固有／進化技能：無學習成本或 7 位數特殊圖標
        cost = s.get("cost")
        if not isinstance(cost, (int, float)) or cost <= 0:
            return False
        if (s.get("iconid") or 0) >= 1000000:
            return False
        return True
    low = [s for s in sk if white_ok(s)]
    # 同一技能名可能有多個版本，取效果最大的一筆
    med = {}
    for s in low:
        for g in (s.get("condition_groups") or []):
            for e in (g.get("effects") or []):
                typ, v = e.get("type"), abs(e.get("value") or 0)
                if typ is None or v == 0:
                    continue
                med.setdefault(typ, []).append(v)
    medv = {}
    for typ, arr in med.items():
        arr.sort()
        medv[typ] = arr[len(arr) // 2] or 1

    rows = {}
    for s in low:
        name = (s.get("name") or "").strip()
        if not name:
            continue
        cond = "&".join((g.get("condition") or "") + "&" + (g.get("precondition") or "")
                        for g in (s.get("condition_groups") or []))
        raw = 0.0
        kinds = {}
        for g in (s.get("condition_groups") or []):
            for e in (g.get("effects") or []):
                typ, v = e.get("type"), abs(e.get("value") or 0)
                if typ not in EFF or not v:
                    continue
                w, kind = EFF[typ]
                if typ == 9 and (e.get("value") or 0) < 0:
                    w, kind = 0.55, "干擾"
                norm = v / (medv.get(typ) or 1)
                raw += w * math.log10(1 + norm * 9)
                kinds[kind] = kinds.get(kind, 0) + v
        if raw <= 0:
            continue
        kind = sorted(kinds.items(), key=lambda kv: -kv[1])[0][0] if kinds else "其他"
        tags = tags_of(name, cond)
        # 條件難度：& 越多越吃特定局面
        hard = max(0, cond.count("&") - 2)
        prev = rows.get(name)
        if prev is None or raw > prev["_raw"]:
            rows[name] = {"name": name, "_raw": raw, "kind": kind,
                          "tags": tags, "hard": min(6, hard),
                          "desc": re.sub(r"\s+", "", s.get("desc") or "")[:46]}

    vals = sorted(r["_raw"] for r in rows.values())
    n = len(vals)
    for r in rows.values():
        pct = sum(1 for v in vals if v <= r["_raw"]) / float(n)
        # 百分位壓成 0–100，且通用性（條件愈死愈扣）折一點
        r["base"] = round(8 + 92 * (pct ** 0.85) * (1 - 0.03 * r["hard"]), 1)
        r.pop("_raw")
    return rows


def build_blue_weights():
    """距離 → 屬性權重；腳質再微調。數值為 0–1 的相對權。"""
    w = {
        "短距離": {"速度": 1.00, "力量": 0.92, "智力": 0.55, "持久力": 0.30, "意志力": 0.25},
        "一哩": {"速度": 1.00, "力量": 0.82, "智力": 0.70, "持久力": 0.62, "意志力": 0.52},
        "中距離": {"速度": 0.92, "持久力": 0.90, "力量": 0.72, "意志力": 0.80, "智力": 0.62},
        "長距離": {"持久力": 1.00, "意志力": 0.92, "速度": 0.82, "力量": 0.62, "智力": 0.55},
    }
    mod = {
        "領頭": {"速度": 0.18, "智力": 0.10},
        "前列": {"力量": 0.15, "速度": 0.06},
        "居中": {"智力": 0.16, "意志力": 0.08},
        "後追": {"意志力": 0.18, "力量": 0.06},
    }
    out = {}
    for d, base in w.items():
        out[d] = {}
        for s in STYLE:
            cur = dict(base)
            for k, v in mod[s].items():
                cur[k] = round(cur[k] + v, 2)
            mx = max(cur.values())
            out[d][s] = {k: round(v / mx, 2) for k, v in cur.items()}
    return out


def build_green():
    """綠色（固有）因子池：每匹台服馬娘的固有技能，按技能效果量給 0–100 的分。

    固有只能靠血統繼承，3★ 為頂；分數用來比較「哪一匹的固有值得當綠因子凹」。
    """
    sk = {int(s["id"]): s for s in load(SKILLS) if s.get("id")}
    chars = [c for c in load(CHARS) if c.get("release_zh_tw")]
    rows, med = {}, {}
    for c in chars:
        for u in (c.get("skills_unique") or []):
            if not isinstance(u, dict) or not u.get("id"):
                continue
            s = sk.get(int(u["id"]))
            if not s:
                continue
            for g in (s.get("condition_groups") or []):
                for e in (g.get("effects") or []):
                    typ, v = e.get("type"), abs(e.get("value") or 0)
                    if typ in EFF and v:
                        med.setdefault(typ, []).append(v)
    medv = {}
    for t, arr in med.items():
        arr.sort()
        medv[t] = arr[len(arr) // 2] or 1

    for c in chars:
        for u in (c.get("skills_unique") or []):
            if not isinstance(u, dict) or not u.get("id"):
                continue
            s = sk.get(int(u["id"]))
            if not s:
                continue
            nm = (u.get("name") or s.get("name") or "").strip()
            if not nm:
                continue
            cond = "&".join(x.get("condition") or "" for x in (u.get("conditions") or []))
            raw, kinds = 0.0, {}
            for g in (s.get("condition_groups") or []):
                for e in (g.get("effects") or []):
                    typ, v = e.get("type"), abs(e.get("value") or 0)
                    if typ not in EFF or not v:
                        continue
                    w, kind = EFF[typ]
                    norm = v / (medv.get(typ) or 1)
                    raw += w * math.log10(1 + norm * 9)
                    kinds[kind] = kinds.get(kind, 0) + v
            if raw <= 0:
                continue
            kind = sorted(kinds.items(), key=lambda kv: -kv[1])[0][0] if kinds else "其他"
            rec = rows.setdefault(nm, {"name": nm, "id": int(u["id"]), "_raw": raw, "kind": kind,
                                       "tags": tags_of(nm, cond),
                                       "desc": re.sub(r"\s+", "", s.get("desc") or "")[:60],
                                       "owners": []})
            if raw > rec["_raw"]:
                rec["_raw"] = raw
            rec["owners"].append({"card_id": c.get("card_id"), "name": c.get("name") or "",
                                  "title": c.get("title") or ""})
    vals = sorted(r["_raw"] for r in rows.values())
    n = max(1, len(vals))
    for r in rows.values():
        pct = sum(1 for v in vals if v <= r["_raw"]) / float(n)
        r["base"] = round(40 + 60 * (pct ** 0.85), 1)
        r.pop("_raw")
    return rows


def build_horses():
    chars = load(CHARS)
    out = []
    for c in chars:
        # 只收台服已上線的馬娘（有 release_zh_tw），避免出現日服原名
        if not c.get("release_zh_tw"):
            continue
        apt = c.get("aptitude") or {}
        out.append({
            "card_id": c.get("card_id"),
            "char_id": c.get("char_id"),
            "name": c.get("name") or "",
            "title": c.get("title") or "",
            "full_name": c.get("full_name") or (c.get("name") or ""),
            "aptitude": {k: apt.get(k, "-") for k in APT},
            "unique": [x.get("name") if isinstance(x, dict) else x for x in (c.get("skills_unique") or [])],
            "innate": [x.get("name") if isinstance(x, dict) else x for x in (c.get("skills_innate") or [])],
            "awaken": [x.get("name") if isinstance(x, dict) else x for x in (c.get("skills_awakening") or [])],
            "event": [x.get("name") if isinstance(x, dict) else x for x in (c.get("skills_event") or [])],
        })
    out.sort(key=lambda x: x["name"])
    return out


def best_target(apt):
    d = sorted(DIST, key=lambda k: -GRADE.get(apt.get(k, "-"), 0))[0]
    s = sorted(STYLE, key=lambda k: -GRADE.get(apt.get(k, "-"), 0))[0]
    g = "沙地" if GRADE.get(apt.get("沙地", "-"), 0) > GRADE.get(apt.get("草地", "-"), 0) else "草地"
    return {"距離": d, "腳質": s, "場地": g}


def clean_parents():
    if not os.path.exists(PARENTS):
        return []
    d = load(PARENTS)
    recs = []
    for p in (d.get("parents") or []):
        recs.append({
            "id": p.get("id") or "",
            "角色名": p.get("角色名") or p.get("name") or "",
            "衣裝": p.get("衣裝") or "",
            "card_id": p.get("card_id"),
            "培育類型": p.get("培育類型") or "",
            "適性": p.get("適性") or {},
            "成長率": p.get("成長率") or {},
            "固有": p.get("固有") or [],
            "因子": p.get("因子") or {},
            "血統": p.get("血統") or {},
            "star": p.get("star") or "",
        })
    return recs


def build_db():
    white = build_white()
    green = build_green()
    horses = build_horses()
    for h in horses:
        h["unique_info"] = [green[n] for n in (h.get("unique") or []) if n in green]
    db = {
        "_meta": {
            "名稱": "因子評分庫",
            "用途": "因子評分頁的唯一算分依據：推薦大全、種馬算分、培育四選一都讀這一份。",
            "資料源": "gametora_data/skills.json（白因子池）＋ characters.json（馬娘適性與自帶技能）＋ 父母庫.json（培育紀錄）",
            "白因子數": len(white),
            "馬娘數": 0,
            "口徑": "全檔名稱與術語以台服繁中為準；四色＝青（屬性）／赤（適性）／白（技能）／綠（固有）。",
        },
        "_規則": {
            "四色權重": {"青": 1.0, "赤": 1.2, "白": 1.0, "綠": 1.5},
            "星級曲線": {"1": 0.4, "2": 0.7, "3": 1.0},
            "代際折扣": {"本馬": 1.0, "父母": 0.55, "祖父母": 0.30},
            "單位基礎分": {"青": 46, "赤": 40, "白": 38, "綠": 52},
            "分檔門檻": {"S": 62, "A": 40},
            "對位係數": {"距離不合": 0.32, "腳質不合": 0.32, "場地不合": 0.5, "通用": 0.95},
            "赤因子規則": "該項適性 A 以上才可能出 3★；適性 B 以下的高星赤因子視為錯誤因子。",
            "青因子規則": "對應屬性 B 以上才可能出 3★；否則標无效。",
            "綠因子規則": "固有因子只能靠血統繼承，3★ 為頂；自帶固有＝可直接凹。",
            "總邏輯": [
                "本身價值＝單位基礎分 × 星級曲線 × 四色權重。",
                "目標適配分＝本身價值 × 對位係數（距離／腳質／場地）。",
                "種馬輸出值＝逐代乘代際折扣（本馬 1.0、父母 0.55、祖父母 0.30）。",
                "分檔：S 為門檻以上且同色前段；A 為次之；B 為不建議主動凹。",
            ],
        },
        "青權重": build_blue_weights(),
        "白": white,
        "綠": green,
        "馬娘": horses,
        "培育紀錄": clean_parents(),
    }
    db["_meta"]["馬娘數"] = len(db["馬娘"])
    return db


def main():
    db = build_db()
    with open(DB, "w", encoding="utf-8", newline="\n") as f:
        json.dump(db, f, ensure_ascii=False, separators=(",", ":"))
    print("ok", os.path.basename(DB), len(json.dumps(db, ensure_ascii=False).encode("utf-8")),
          "bytes, white", len(db["白"]), "horses", len(db["馬娘"]),
          "parents", len(db["培育紀錄"]))
    if not (len(sys.argv) > 1 and sys.argv[1] == "db"):
        import _gen_factor_page
        _gen_factor_page.build(db, OUT)
        print("ok", os.path.basename(OUT))


if __name__ == "__main__":
    main()
