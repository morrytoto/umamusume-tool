# -*- coding: utf-8 -*-
"""汇总 GameTora 本地总库：supports.json / characters.json / skills.json / 索引.html
解码规则与 GameTora 前端一致（effects 断点线性插值、unique 按 calc 叠加）。
只写本目录，绝不触碰上级自有卡库三文件。"""
import os, json, math, re

BASE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(BASE, "_data")
RAW_S = os.path.join(BASE, "raw", "supports")
RAW_C = os.path.join(BASE, "raw", "characters")

TYPE_TW = {"speed": "速度", "stamina": "持久力", "power": "力量", "guts": "意志力",
           "intelligence": "智力", "friend": "友人", "group": "團體"}
RARITY_TW = {3: "SSR", 2: "SR", 1: "R"}
STATS = ["速度", "持久力", "力量", "意志力", "智力"]
APT_KEYS = ["草地", "沙地", "短距離", "一哩", "中距離", "長距離", "領頭", "前列", "居中", "後追"]

effects_meta = {e["id"]: e for e in json.load(open(os.path.join(D, "support_effects.json"), encoding="utf-8"))}
skills_raw = json.load(open(os.path.join(D, "skills.json"), encoding="utf-8"))
SKILL = {s["id"]: s for s in skills_raw}


def skill_brief(sid):
    s = SKILL.get(sid)
    if not s:
        return {"id": sid, "name": None}
    return {"id": sid, "name": s.get("name_tw") or s.get("jpname"),
            "desc": s.get("desc_tw") or s.get("jpdesc"), "cost": s.get("cost"),
            "conditions": [{"precondition": g.get("precondition"), "condition": g.get("condition")}
                           for g in s.get("condition_groups", [])]}


def decode_effect(row):
    """复刻 GameTora 前端 F1：返回 (unlock_level, effectAtLevel[0..50])"""
    a = row[1:]
    n = [None] * 51
    t, s, i = -1, -1, -1
    for e in range(len(a)):
        if a[e] == -1 and s == -1:
            for lv in range(5 * e, (e + 1) * 5 - 1):
                n[lv] = 0
            continue
        if a[e] != -1 and t == -1:
            t = 5 * e if e > 0 else 1
            n[5 * e] = a[e]
            s, i = a[e], e
            continue
        if a[e] == -1:
            continue
        step = (a[e] - s) / (5 * e - 5 * i - 1) if i == 0 else (a[e] - s) / (5 * e - 5 * i)
        r = s
        lv = 5 * i + 1
        while lv < 5 * e:
            if lv == 1:
                n[1] = s
                lv = 2
            r += step
            n[lv] = math.floor(round(r, 10))
            lv += 1
        n[5 * e] = a[e]
        s, i = a[e], e
    last = 0
    for lv in range(51):
        if n[lv] is None:
            n[lv] = last
        else:
            last = n[lv]
    return t, n


UNIQUE_TPL = {
    101: "情誼量條達 {minBond} 以上時，獲得 {effectType1}（{effectValue1}）",
    102: "情誼量條達 {minBond} 以上，且不在自身擅長訓練時，訓練效果提升 {effectValue}%",
    103: "卡組內支援卡訓練種類達 {typeAmount} 種以上時，訓練效果提升 {effectValue}%",
    104: "每 {fanAmount} 位粉絲獲得訓練效果提升 1%，上限 {effectMax}%（{fanMax} 位粉絲）",
    105: "編組中每張支援卡依其類型使對應初期基礎能力 +{effectValue}；每張友人／團體卡使所有初期基礎能力各 +{friendEffectValue}",
    106: "每與此卡友情訓練 1 次獲得 {effectType}（{effectValue}），上限 {timesMax} 次（合計 {valueMax}）",
    107: "體力越少，獲得的 {effectType} 越多",
    108: "獲得 {effectType}（{effectValueMin}%）；體力上限以 {minEnergy} 為基準，每增加 {energyStep} 額外 +{effectStep}%，體力上限 {maxEnergy} 時最高 {effectValueMax}%",
    109: "編組中所有支援卡情誼量條合計每 {friendshipStep} 獲得 {effectType} 1%，合計 600 達上限 {effectMax}%",
    110: "每一位參加同一訓練的支援卡，獲得 {effectType}（{effectValue}）",
    111: "依訓練設施等級，每級獲得 {effectType}（{effectValue}）",
    112: "有 {chance}% 機率使目前訓練失敗率變為 0%",
    113: "參加有友情訓練的場合，獲得 {effectType}（{effectValue}）",
    114: "體力越多 {effectType} 越高；體力 0 時 {effectValueMin}%，100 以上時 {effectValueMax}%",
    115: "編組中所有支援卡獲得 {effectType}（{effectValue}）",
    116: "每持有 1 個指定類型技能，{effectType} 增加 {effectValue}，最多 {maxSkills} 個（合計 {maxValue}）",
    117: "所有訓練設施等級加總越高，{effectType} 越高（最大 {maxValue}）",
    118: "情誼量條達 {minBond} 以上時，此卡可同時出現在 {amount} 個訓練設施",
    119: "情誼量條達 {minBond} 以上時，所有支援卡出現在訓練設施的機率提高",
    120: "情誼量條達 {minBond} 以上時，依編組中支援卡屬性獲得對應屬性加成（友人／團體卡給技能點），每種屬性最多 {maxValue}",
    121: "所有支援卡訓練時額外獲得 {effectWithout} 情誼；與此卡同設施訓練則獲得 {effectWith} 情誼",
    122: "與此卡一起訓練的其他支援卡，下一回合獲得 {effectType}（{effectValue}）",
}


def eff_name(eid):
    e = effects_meta.get(eid)
    return e["name_tw"] if e else f"效果{eid}"


def unique_text(u):
    if not u:
        return None
    out = []
    for ef in u.get("effects", []):
        tp = ef.get("type")
        v = dict(ef)
        v.setdefault("effectType", eff_name(ef.get("value")))
        v.setdefault("effectType1", eff_name(ef.get("value_1")))
        if ef.get("value_3") is not None:
            v.setdefault("effectType2", eff_name(ef.get("value_3")))
        if tp == 101:
            if ef.get("value_3"):
                txt = (f"情誼量條{'達上限' if ef.get('value') == 100 else '達 ' + str(ef.get('value')) + ' 以上'}時，"
                       f"獲得 {eff_name(ef.get('value_1'))}（{ef.get('value_2')}）與 {eff_name(ef.get('value_3'))}（{ef.get('value_4')}）")
            else:
                txt = (f"情誼量條{'達上限' if ef.get('value') == 100 else '達 ' + str(ef.get('value')) + ' 以上'}時，"
                       f"獲得 {eff_name(ef.get('value_1'))}（{ef.get('value_2')}）")
            out.append(txt)
            continue
        if tp == 108:
            step = ef.get("value_2", 0)
            g = math.gcd(step, 100) or 1
            v["energyStep"] = 100 // g
            v["effectStep"] = step // g
            v["effectValueMin"] = ef.get("value_3")
            v["minEnergy"] = ef.get("value_1")
            v["effectValueMax"] = ef.get("value_4")
            if ef.get("value_4") is not None and step:
                v["maxEnergy"] = round(ef.get("value_1", 0) + (ef["value_4"] - ef.get("value_3", 0)) * 100 / step)
        if tp == 109:
            v["effectMax"] = ef.get("value_1")
        if tp == 120:
            out.append(f"情誼量條達 {ef.get('value_1')} 以上時，依編組中支援卡屬性獲得對應屬性加成"
                       f"（友人／團體卡給技能點），每種屬性最多 {ef.get('value_3')} 點")
            continue
        if tp in effects_meta:
            meta = effects_meta[tp]
            sym = "%" if meta.get("symbol") == "percent" else ""
            out.append(f"{meta['name_tw']} {ef.get('value')}{sym}")
            continue
        tpl = UNIQUE_TPL.get(tp)
        if tpl:
            try:
                out.append(tpl.format(**v))
            except Exception:
                out.append(json.dumps(ef, ensure_ascii=False))
        else:
            out.append(json.dumps(ef, ensure_ascii=False))
    return {"level": u.get("level"), "text": "；".join(out), "raw": u.get("effects")}


def build_support(s):
    sid = s["support_id"]
    max_lv = 50 if s["rarity"] == 3 else 45 if s["rarity"] == 2 else 40
    effs = []
    for row in s.get("effects", []):
        unlock, at = decode_effect(row)
        meta = effects_meta.get(row[0], {})
        effs.append({
            "id": row[0], "name": meta.get("name_tw"), "symbol": meta.get("symbol"),
            "unlock_level": unlock,
            "max": at[max_lv],
            "levels": {str(lv): at[lv] for lv in range(0, max_lv + 1) if lv % 5 == 0 or lv == 1},
        })
    rawp = os.path.join(RAW_S, s["url_name"] + ".json")
    events, banners = None, []
    if os.path.exists(rawp):
        pp = json.load(open(rawp, encoding="utf-8"))["pageProps"]
        ed = pp.get("eventData") or {}
        if ed.get("zh_tw"):
            events = json.loads(ed["zh_tw"])
        banners = (pp.get("sourceData") or {}).get("banners", [])
    return {
        "id": sid, "url_name": s["url_name"],
        "name": s.get("name_tw") or s.get("name_jp"),
        "title": s.get("title_zh_tw") or s.get("title_ja"),
        "full_name": (s.get("title_zh_tw") or "") + (s.get("name_tw") or ""),
        "rarity": RARITY_TW[s["rarity"]], "type": TYPE_TW.get(s["type"], s["type"]),
        "obtained": s.get("obtained"), "max_level": max_lv,
        "release_jp": s.get("release"), "release_zh_tw": s.get("release_zh_tw"),
        "release_ko": s.get("release_ko"),
        "effects": effs, "unique": unique_text(s.get("unique")),
        "hint_skills": [skill_brief(x) for x in (s.get("hints") or {}).get("hint_skills", [])],
        "hint_others": (s.get("hints") or {}).get("hint_others", []),
        "event_skills": [skill_brief(x) for x in s.get("event_skills", [])],
        "events": events,
        "banners": [b for b in banners if b.get("server") == "zh_tw"],
        "source": f"https://gametora.com/zh-tw/umamusume/supports/{s['url_name']}",
    }


def build_character(c, base):
    rawp = os.path.join(RAW_C, c["url_name"] + ".json")
    objectives = []
    if os.path.exists(rawp):
        pp = json.load(open(rawp, encoding="utf-8"))["pageProps"]
        for o in pp.get("objectiveData") or []:
            objectives.append({"order": o.get("order"), "turn": o.get("turn"),
                               "races": [r.get("name_zh_tw") for r in o.get("races", [])],
                               "cond_type": o.get("cond_type"), "target_type": o.get("target_type")})
    evo = []
    for e in (EVO.get(c["card_id"], {}) or {}).get("evolutions", []):
        evo.append({"old": skill_brief(e.get("old")), "new": skill_brief(e.get("new")),
                    "conditions": e.get("conditions"), "servers": e.get("servers")})
    apt = c.get("aptitude") or []
    return {
        "card_id": c["card_id"], "char_id": c["char_id"], "url_name": c["url_name"],
        "name": c.get("name_tw") or c.get("name_jp"),
        "title": c.get("title_tw") or c.get("title_jp"),
        "full_name": (c.get("title_tw") or "") + (c.get("name_tw") or ""),
        "rarity": c.get("rarity"), "obtained": c.get("obtained"),
        "release_jp": c.get("release"), "release_zh_tw": c.get("release_zh_tw"),
        "aptitude": dict(zip(APT_KEYS, apt)),
        "base_stats": dict(zip(STATS, c.get("base_stats") or [])),
        "stats_5star": dict(zip(STATS, c.get("five_star_stats") or [])),
        "growth": dict(zip(STATS, c.get("stat_bonus") or [])),
        "skills_innate": [skill_brief(x) for x in c.get("skills_innate", [])],
        "skills_awakening": [skill_brief(x) for x in c.get("skills_awakening_zh_tw") or c.get("skills_awakening", [])],
        "skills_event": [skill_brief(x) for x in c.get("skills_event", [])],
        "skills_unique": [skill_brief(x) for x in c.get("skills_unique", [])],
        "evolutions": evo, "objectives": objectives,
        "profile": {k: base.get(k) for k in ["birth_month", "birth_day", "height", "va_zh_tw", "sex"]} if base else None,
        "source": f"https://gametora.com/zh-tw/umamusume/characters/{c['url_name']}",
    }


supports_src = json.load(open(os.path.join(D, "support-cards.json"), encoding="utf-8"))
chars_src = json.load(open(os.path.join(D, "character-cards.json"), encoding="utf-8"))
base_chars = {c["char_id"]: c for c in json.load(open(os.path.join(D, "characters.json"), encoding="utf-8"))}
EVO = {e.get("card_id"): e for e in json.load(open(os.path.join(D, "evolutions.json"), encoding="utf-8")) if e.get("card_id")}

supports = [build_support(s) for s in supports_src]
characters = [build_character(c, base_chars.get(c["char_id"])) for c in chars_src]
skills = [{"id": s["id"], "name": s.get("name_tw") or s.get("jpname"),
           "desc": s.get("desc_tw") or s.get("jpdesc"), "cost": s.get("cost"), "iconid": s.get("iconid"),
           "rarity": s.get("rarity"), "activation": s.get("activation"),
           "condition_groups": s.get("condition_groups"),
           "gene_version": ({"id": s["gene_version"]["id"], "name": s["gene_version"].get("name_tw"),
                             "desc": s["gene_version"].get("desc_tw"), "cost": s["gene_version"].get("cost")}
                            if s.get("gene_version") else None)}
          for s in skills_raw]

json.dump(supports, open(os.path.join(BASE, "supports.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(characters, open(os.path.join(BASE, "characters.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(skills, open(os.path.join(BASE, "skills.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("supports", len(supports), "characters", len(characters), "skills", len(skills))
for f in ["supports.json", "characters.json", "skills.json"]:
    print(f, os.path.getsize(os.path.join(BASE, f)))

# --- 日文回退自检：无繁中译本时会回退日文，逐次登记，避免日文无声扩散 ---
_JP = re.compile(r"[\u3040-\u30fa\u30fc-\u30ff]")
def _jp_cnt(items, keys):
    hit = 0
    for it in items:
        for k in keys:
            v = it.get(k)
            if isinstance(v, str) and _JP.search(v):
                hit += 1
    return hit
_jp = {"supports.name/title": _jp_cnt(supports, ["name", "title"]),
       "characters.name/title": _jp_cnt(characters, ["name", "title"]),
       "skills.name/desc": _jp_cnt(skills, ["name", "desc"])}
import datetime
with open(os.path.join(BASE, "_jp_fallback.log"), "a", encoding="utf-8") as _f:
    _f.write(f"{datetime.datetime.now():%Y-%m-%d %H:%M} {_jp} total={sum(_jp.values())}\n")
print("[JP_FALLBACK]", _jp, "total=", sum(_jp.values()))
