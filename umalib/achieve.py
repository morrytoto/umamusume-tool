# -*- coding: utf-8 -*-
# [手機端共用] 手機端下一版直接 import／內聯，不另寫一份；改這裡要同步手機版。
"""達成度模型（Q51 第二階段，取代舊的「缺口＝目標−面板−收益」寫法）

為什麼要換：舊版把 `副本指南.json` 的 caps（屬性上限 1850/1700/1700/1600/1300）當成「目標」，
再算「還差多少」，結果所有馬娘的瓶頸都被算成意志力缺 700——因为 caps 是上限、不是每匹馬的目標，
而無人島的設計是「五項全部練滿（約 8250 點）」。上限不能當差距的起點。

現在的算法
  1. 每人每距離有「可練總量」：total = Σcaps × baseline_ratio（預設 0.72，未校準旋鈕）
  2. 依距離權重 w 分配到五維；w 來自短/一哩/中/長的訓練取向（長距離偏持久力）
  3. 卡組提供倍率 M_i：同類型卡的「訓練效果／友情／幹勁」越多，該維練得越快
  4. 預計值 = 初始面板 + total × w_i × M_i，再夾在 caps 內
  5. 達成度 = 卡組效率達成 × 距離適性：效率＝Σw(M_i−1) ÷ Σw(最優六卡 M−1)，
     比「相對增益」而不是絕對倍率，最優六卡＝100%，弱一檔的卡組會明顯掉分
  6. 短板 = 屬性完成度（預計／上限）最低的維

所有係數集中在 PARAMS，之後要用實測校正只改這裡。
"""
import json
import os

from .paths import BASE
DIMS = ["速度", "持久力", "力量", "意志力", "智力"]

# 距離訓練取向（未歸一，內部會除以總和）
DIST_W = {
    "短距離": [1.0, 0.5, 0.9, 0.4, 0.5],
    "一哩": [1.0, 0.6, 0.8, 0.4, 0.5],
    "中距離": [0.9, 0.8, 0.7, 0.4, 0.5],
    "長距離": [0.9, 1.0, 0.6, 0.4, 0.5],
}

PARAMS = {
    "baseline_ratio": 0.60,   # 可練總量 = Σcaps × 此值（未校準；與頁面 ACH.base 必須一致）
    "train_eff": 0.010,       # 每 1% 同型「訓練效果」→ 該維 +1.0%
    "friend": 0.008,          # 每 1% 同型「友情加成」→ 該維 +0.8%
    "drive": 0.005,           # 每 1% 同型「幹勁效果」→ 該維 +0.5%
    "friend_card": 0.35,      # 友人／團體卡對五維的通用加成（取其加成合計 × 此值）
    "growth": 0.006,          # 成長率每 1% → 該維 +0.6%（馬娘層差異來源）
}

# 距離適性折算：練得到不代表跑得動，G 級目標整體打 4 折
APT_F = {"S": 1.0, "A": 1.0, "B": 0.96, "C": 0.90, "D": 0.80,
         "E": 0.70, "F": 0.55, "G": 0.40, "?": 0.85}


def load(name):
    return json.load(open(os.path.join(BASE, name), encoding="utf-8"))


def _pct(v):
    """'35%' / 35 / '+10' / '開放' → 35 / 10 / 0"""
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v or "").replace("%", "").replace("+", "").strip()
    try:
        return float(s.split("／")[0])
    except Exception:
        return 0.0


def all_cards():
    """自有卡全量（每筆補上「類型」＝頂層分組鍵，支援卡庫.json 本身不帶類型）。"""
    d = load("支援卡庫.json")
    out = []
    for t, v in d.items():
        if isinstance(v, list):
            for c in v:
                x = dict(c)
                x.setdefault("類型", t)
                out.append(x)
    return out


def caps_of(scenario="無人島", dist="長距離"):
    g = load("副本指南.json")["scenarios"].get(scenario) or {}
    caps = g.get("caps") or []
    if isinstance(caps, list) and len(caps) == 5:
        return dict(zip(DIMS, [int(x) for x in caps]))
    caps = g.get("targets") or {}
    tv = caps.get(dist) or {}
    return {k: int(tv.get(k) or 0) for k in DIMS}


def deck_multi(cards):
    """cards：支援卡記錄清單（每筆有 類型／加成）。回傳五維倍率 M_i 與明細。"""
    m = {k: 1.0 for k in DIMS}
    detail = {k: {"train": 0.0, "friend": 0.0, "drive": 0.0} for k in DIMS}
    for c in cards or []:
        t = c.get("類型") or c.get("type") or ""
        b = c.get("加成") or {}
        if t in DIMS:
            tr = _pct(b.get("訓練效果")) + _pct(b.get("訓練效果提升"))
            fr = _pct(b.get("友情加成"))
            dr = _pct(b.get("幹勁效果"))
            detail[t]["train"] += tr
            detail[t]["friend"] += fr
            detail[t]["drive"] += dr
            m[t] += PARAMS["train_eff"] * tr + PARAMS["friend"] * fr + PARAMS["drive"] * dr
        elif t in ("友人團體", "友人", "團體"):
            tot = sum(_pct(v) for k, v in b.items()
                      if k in ("友情加成", "幹勁效果", "訓練效果"))
            if not tot:
                tot = 20.0
            for k in DIMS:
                m[k] += PARAMS["friend_card"] * tot / 100.0
    for k in DIMS:
        m[k] = round(min(m[k], 2.5), 4)
    return m, detail


_SUP = None


def _supports():
    global _SUP
    if _SUP is None:
        _SUP = load(os.path.join("gametora_data", "supports.json"))
    return _SUP


def _anchor(eff, lv):
    """等級效果是階梯函數：取「不大於該等級的最大錨點」。"""
    best = -1
    val = 0.0
    for k, v in (eff.get("levels") or {}).items():
        try:
            kk = int(k)
        except Exception:
            continue
        if kk <= lv and kk > best:
            best, val = kk, float(v)
    return val


def _card_bonus(card, lv):
    d = {"訓練效果": 0.0, "友情加成": 0.0, "幹勁效果": 0.0}
    for e in card.get("effects") or []:
        n = e.get("name")
        if n in ("訓練效果提升", "訓練效果"):
            d["訓練效果"] += _anchor(e, lv)
        elif n == "友情加成":
            d["友情加成"] += _anchor(e, lv)
        elif n in ("幹勁效果提升", "幹勁效果"):
            d["幹勁效果"] += _anchor(e, lv)
    return d


def _tw_ready(card, today=None):
    """台服是否已實裝：有台服日就用台服日，缺的按日服 +488 天推算。"""
    import datetime
    today = today or datetime.date.today()

    def d(s):
        try:
            return datetime.date.fromisoformat(str(s)[:10])
        except Exception:
            return None

    z = d(card.get("release_zh_tw"))
    if z:
        return z <= today
    j = d(card.get("release_jp"))
    return bool(j and (j + datetime.timedelta(days=488)) <= today)


_BEST = {}


def best_multi(scenario="無人島"):
    """當前台服卡池的「最優六卡」倍率：五維各取最強卡 ＋ 該劇本鎖定的友人卡。

    這是達成度的分母，也是唯一會隨卡池膨脹而變動的東西：新卡上線 → 這裡變強 →
    所有人的達成度自動下降，不需要另外存版本快照。
    """
    if scenario in _BEST:
        return _BEST[scenario]
    pool = [c for c in _supports() if _tw_ready(c)]
    cards, names = [], {}
    for t in DIMS:
        cand = [c for c in pool if c.get("type") == t]
        if not cand:
            continue
        def val(c):
            b = _card_bonus(c, int(c.get("max_level") or 50))
            return (PARAMS["train_eff"] * b["訓練效果"] + PARAMS["friend"] * b["友情加成"]
                    + PARAMS["drive"] * b["幹勁效果"])
        c = max(cand, key=val)
        cards.append({"類型": t, "加成": _card_bonus(c, int(c.get("max_level") or 50))})
        names[t] = "%s %s" % (c.get("name") or "", c.get("title") or "")
    # 劇本鎖定友人（無人島＝塔可拜茵）：規則只讀 配卡結構規則.json
    try:
        rule = load("配卡結構規則.json")
        lock = (rule.get("friend_lock") or {}).get(scenario) or []
        n0 = lock[0][0] if lock else None
        t0 = lock[0][1] if lock and len(lock[0]) > 1 else None
    except Exception:
        n0 = t0 = None
    fcand = [c for c in pool if c.get("type") in ("友人", "團體", "友人團體")]
    if n0:
        hit = [c for c in fcand if c.get("name") == n0 and (not t0 or c.get("title") == t0)]
        if hit:
            fcand = hit
    if fcand:
        c = fcand[0] if n0 else max(fcand, key=lambda x: sum(_card_bonus(x, int(x.get("max_level") or 50)).values()))
        cards.append({"類型": "友人團體", "加成": _card_bonus(c, int(c.get("max_level") or 50))})
        names["友人團體"] = c.get("name") or ""
    m, _ = deck_multi(cards)
    _BEST[scenario] = (m, names)
    return _BEST[scenario]


def expected(h, dist, cards=None, scenario="無人島"):
    """回傳該馬娘在該距離、該卡組下的預計五維與兩個指標。

    overall：達成度 = 這套卡的「卡組效率」÷ 當前台服卡池最優六卡的卡組效率，
             效率用相對增益（倍率−1）加權，所以弱卡組不會被共同基線 1 稀釋掉差距。
             分母隨版本浮動：新卡上線 → 100% 變成 96%，這就是「保值」。
    eff  ：未乘適性的效率達成（1.0＝等於最優六卡）；pane：屬性完成度（預計／上限）。
    weak：短板 = 相對「該距離應得份額」完成度最低的維（份額 = Σ上限 × 距離權重歸一）
    """
    from . import deck_io as dio
    caps = caps_of(scenario, dist)
    sn = int(h.get("star_now") or h.get("star_base") or 1)
    cur = dio.horse_stats(h, sn)
    w = DIST_W.get(dist) or DIST_W["中距離"]
    s = float(sum(w))
    wn = [x / s for x in w]
    total = sum(caps.values()) * PARAMS["baseline_ratio"]
    m, detail = deck_multi(cards)
    mb, best_names = best_multi(scenario)
    mb = dict(mb)          # 快取不可就地改：成長率是逐馬娘加的
    growth = h.get("growth") or {}
    for k in DIMS:
        try:
            g = float(growth.get(k) or 0)
        except Exception:
            g = 0.0
        m[k] = round(min(m[k] + PARAMS["growth"] * g, 2.5), 4)
        mb[k] = round(min(mb[k] + PARAMS["growth"] * g, 2.5), 4)
    pred, pct, share, unc = {}, {}, {}, {}
    num = den = 0.0
    for i, k in enumerate(DIMS):
        x = cur[k] + total * wn[i] * m[k]            # 未夾上限的「練出量」
        y = cur[k] + total * wn[i] * mb[k]           # 當前版本最優六卡的練出量
        unc[k] = x
        num += x
        den += y
        pred[k] = int(round(min(caps[k], x)))
        pct[k] = round(pred[k] / float(caps[k] or 1), 4)
        share[k] = round(pred[k] / float(min(caps[k], sum(caps.values()) * wn[i]) or 1), 4)
    # 達成度＝「卡組效率達成」：你的六卡相對當前最優六卡，把訓練加成實現了多少。
    # 用「相對增益」(m−1) 而不是絕對倍率 m 比，差距才看得出來：絕對倍率含共同基線 1，
    # 兩套 1.59 / 1.77 的卡只差 10%，但實際卡組強弱差距是 23%，舊算法把差距壓平了。
    # 屬性完成度 pct（預計/上限）另存，供五維表與短板使用，不混進達成度。
    g = gb = 0.0
    for i, k in enumerate(DIMS):
        g += wn[i] * (m[k] - 1.0)
        gb += wn[i] * (mb[k] - 1.0)
    eff = round(g / gb, 4) if gb > 0 else 0.0
    pane = round(sum(pred[k] for k in DIMS) / float(sum(caps.values()) or 1), 4)
    apt = (h.get("aptitude") or {}).get(dist, "?")
    raw = round(max(0.0, min(1.0, eff)) * APT_F.get(apt, 0.85), 4)
    # 短板只從未頂到上限的維裡挑；全頂就沒有短板
    weak = [k for k in sorted(DIMS, key=lambda k: share[k]) if pred[k] < caps[k] - 0.5]
    return {
        "cur": cur, "caps": caps, "pred": pred, "pct": pct, "share": share,
        "raw": raw, "overall": raw, "eff": eff, "pane": pane, "apt": apt,
        "num": int(round(num)), "den": int(round(den)), "best_names": best_names,
        "weak": weak[:2], "multi": m, "best_multi": mb, "detail": detail,
        "dist": dist, "scenario": scenario,
    }


if __name__ == "__main__":
    import sys
    hs = load("馬娘庫.json")["horses"]
    try:
        from _gen_deckbook import build_deck  # type: ignore
    except Exception:
        build_deck = None
    print("PARAMS", PARAMS)
    sel = [h for h in hs if h.get("name") in ("玉藻十字", "目白麥昆", "丸善斯基", "櫻花驀進王")]
    for h in sel:
        for d in ("短距離", "一哩", "中距離", "長距離"):
            r = expected(h, d)
            print(h["name"], d, "達成", r["overall"], "短板", r["weak"], "預計", r["pred"])
