# -*- coding: utf-8 -*-
# [手機端共用] 手機端下一版直接 import／內聯，不另寫一份；改這裡要同步手機版。
"""配卡結構規則的唯一讀取入口。

規則本身只寫在 配卡結構規則.json，這裡只做載入與判斷，
不要在別的地方另寫一份保護格／雙速距離／門檻常數。
"""
import json, os

from .paths import BASE
PATH = os.path.join(BASE, "配卡結構規則.json")

RULE = json.load(open(PATH, encoding="utf-8"))
SIX_TYPES = list(RULE["six_types"])
PROTECT = list(RULE["protect_types"])
FRIEND_LOCK = {k: [list(x) for x in v] for k, v in (RULE.get("friend_lock") or {}).items()}
_DS = RULE["double_speed"]
_TH = RULE["swap_threshold"]


def friend_lock(scenario):
    """該副本必帶的友人卡清單（空＝不限制）。"""
    return FRIEND_LOCK.get(scenario or "", [])


def can_double(dist, scenario=""):
    """該（副本, 距離）是否允許出現兩張速度卡。"""
    if scenario in (_DS.get("forbidden_scenarios") or []):
        return False
    return dist in (_DS.get("allowed_dist") or [])


def donor_types():
    return list(_DS.get("donor_types") or [])


def max_swaps():
    return int(_DS.get("max_swaps") or 1)


def swap_pass(gain, base, nth=1):
    """換格是否值得：nth=1 第一次換格；nth=2 第二次（門檻加倍）。"""
    if not base or base <= 0:
        return False
    mult = _TH.get("second_gain_mult", 2.0) if nth > 1 else 1.0
    min_gain = _TH.get("min_gain", 8.0) * mult
    min_ratio = _TH.get("second_swap_ratio", 0.06) if nth > 1 else _TH.get("min_ratio", 0.03)
    return gain >= max(min_gain, base * min_ratio)


def struct_ok(types):
    """卡型構成是否合法：屬於六色的保護類型不可缺席。"""
    types = list(types)
    return all(t in types for t in PROTECT if t in SIX_TYPES)
