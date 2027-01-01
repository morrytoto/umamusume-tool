# -*- coding: utf-8 -*-
"""位置傾向推算（通用模組）。

依馬娘的固有／覺醒／初期技能描述推「偏前／偏後／均衡」，兩處共用：
    _gen_tendency.py   批次生成 _tendency.json（全庫兜底）
    _serve.py         新增馬娘時即時寫入 tendency 欄位（新卡不再缺這格）

判定規則（沿用 2026-12 定下的口徑）：
- 只看描述裡明確寫「位於隊列前方／中段／後方」的句子，且該句只能命中一個位置；
- 同時提到前後兩側的多為對手 debuff，跳過；
- 權重：固有 3、覺醒 2、初期 1，取絕對值最大的那條作為依據。
"""
import json
import os
import re
import threading

from .paths import BASE
SKILLS_PATH = os.path.join(BASE, "gametora_data", "skills.json")

FRONT = ('位於隊列前方', '位于队列前方', '位於隊列前段', '位于队列前段')
MID = ('位於隊列中段', '位于队列中段', '位於隊列中間', '位于队列中间')
BACK = ('位於隊列後方', '位于队列后方', '位於隊列後段', '位于队列后段',
        '從隊列後方', '从队列后方', '由隊列後方', '由队列后方')

_LOCK = threading.Lock()
_SK = None


def skills():
    """技能名 → 技能 dict（惰性載入一次）。"""
    global _SK
    if _SK is None:
        with _LOCK:
            if _SK is None:
                try:
                    data = json.load(open(SKILLS_PATH, encoding="utf-8"))
                    _SK = {s.get("name"): s for s in data if isinstance(s, dict) and s.get("name")}
                except Exception:
                    _SK = {}
    return _SK


def guess(h):
    """回 {'name','tag','src','why'}；資料不足時回「均衡」而不是 None。"""
    sk = skills()
    groups = [(3, h.get("unique") or []), (2, h.get("skills_awaken") or []),
              (1, h.get("skills_innate") or [])]
    score, best = 0, None
    for w, names in groups:
        for n in names:
            d = ((sk.get(n) or {}).get("desc") or "")
            if not d:
                continue
            if '前方後方' in d or '後方前方' in d or '前方／後方' in d:
                continue      # 對手 debuff 描述同時提兩側，不採用
            hit = [k for k in ('前', '中', '後')
                   if any(x in d for x in (FRONT if k == '前' else (MID if k == '中' else BACK)))]
            if len(hit) != 1:
                continue      # 沒提或同時提多個位置，不採用
            k = hit[0]
            s = w * (1 if k == '前' else (-1 if k == '後' else 0))
            if abs(s) > abs(score):
                score, best = s, (n, k, d.strip())
    if not best:
        return {"name": h.get("name") or "", "tag": "均衡", "src": "",
                "why": "技能描述未提到隊列位置，暫判均衡"}
    tag = '偏前' if score > 0 else ('偏後' if score < 0 else '均衡')
    why = re.split(r'[＜<]', best[2])[0].strip().rstrip('，,。；;')
    return {"name": h.get("name") or "", "tag": tag, "src": best[0], "why": why}
