# -*- coding: utf-8 -*-
"""重建觸發規則：自有卡的等級／凸數只要有變化就重建。

口徑（2026-12-05 使用者定稿第三版）：
    1. 數值有變化（等級或凸數任一不同）→ 重建
    2. 數值沒變（同值提交、連點回原值）→ 只重出支援卡庫總覽
    3. 新增未培養卡（Lv1・0凸）不經過本函式，走輕量路徑

為什麼不再按「解鎖線／關鍵凸」分檔：
    配卡百科把自有卡的當前面板分算進方案總分。卡庫改成 Lv20，
    百科仍按 Lv50 的舊分算，自動配卡就會挑那張「看起來分高」的卡，
    總分跟著全錯。所以判定只看「有沒有變」，不看「往哪個方向變、有沒有過線」。
    解鎖線與關鍵凸只剩參考價值（`uniq_level` / `key_cx` 保留給文案與排查）。
"""
import json, os

from .paths import BASE
SUPPS = os.path.join(BASE, "gametora_data", "supports.json")
KC_FILE = os.path.join(BASE, "_kc.json")

_sup_cache = {"mtime": None, "map": {}}
_kc_cache = {"mtime": None, "map": {}}


def _norm(name, title):
    """卡名統一去掉方括號再比對：卡庫寫「[改變世界的眼神]」，呼叫端常只傳內文。"""
    n = (name or "").strip()
    t = (title or "").strip()
    if t.startswith("[") and t.endswith("]"):
        t = t[1:-1]
    return n, t


def _sup_map():
    try:
        m = os.stat(SUPPS).st_mtime
    except OSError:
        return {}
    if _sup_cache["mtime"] != m:
        arr = json.load(open(SUPPS, encoding="utf-8"))
        _sup_cache["map"] = {_norm(s.get("name"), s.get("title")): s for s in arr}
        _sup_cache["mtime"] = m
    return _sup_cache["map"]


def _kc_map():
    try:
        m = os.stat(KC_FILE).st_mtime
    except OSError:
        return {}
    if _kc_cache["mtime"] != m:
        _kc_cache["map"] = json.load(open(KC_FILE, encoding="utf-8"))
        _kc_cache["mtime"] = m
    return _kc_cache["map"]


def uniq_level(name, title):
    s = _sup_map().get(_norm(name, title))
    if not s:
        return None
    u = s.get("unique") or {}
    lv = u.get("level") if isinstance(u, dict) else None
    try:
        return int(lv)
    except Exception:
        return None


def key_cx(name, title):
    n, t = _norm(name, title)
    m = _kc_map()
    for k in (n + "|" + t, n + "|[" + t + "]"):
        if k in m:
            v = m[k]
            try:
                return int(v)
            except Exception:
                return -1
    return -1


def _i(v):
    try:
        return int(v)
    except Exception:
        return None


def need_rebuild(name, title, old_lv, old_cx, new_lv, new_cx):
    """回傳 (need, reason, detail)。只要數值有變化就重建。"""
    olv, ocx = _i(old_lv), _i(old_cx)
    nlv, ncx = _i(new_lv), _i(new_cx)

    if olv is not None and ocx is not None and olv == nlv and ocx == ncx:
        return False, "數值未變更", "nochange"

    bits = []
    if olv != nlv:
        bits.append("Lv%s→Lv%s" % (olv if olv is not None else "?", nlv))
    if ocx != ncx:
        bits.append("%s凸→%s凸" % (ocx if ocx is not None else "?", ncx))
    return True, "；".join(bits) + "：自有卡參與配卡計算，必須重建", "hit"
