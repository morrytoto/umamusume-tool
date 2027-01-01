# -*- coding: utf-8 -*-
# [手機端共用] 手機端下一版直接 import／內聯，不另寫一份；改這裡要同步手機版。
"""技能名 → 官方圖標：唯一入口。

用法：
    from .skill_icon import icon_of, icon_path
    icon_of("中山賽場")     -> "10021"
    icon_path("綽綽有餘")   -> "gametora_data/icons/20022.png"

規則：
1. 技能名先去等級符號（◎○△×☆★）與空白、括號，再查索引；
2. 索引含繁中／日文／英文三種寫法，任一命中即可；
3. 查不到回 None，由呼叫方決定兜底（目前全庫 100% 命中，固有技不需要圖標）。
"""
import json, os, re, functools

from .paths import BASE
ICON_DIR_NAME = os.path.join("gametora_data", "icons")
_RM = re.compile(r"[◎○△×☆★\s・（）()]")

def norm(name):
    return _RM.sub("", (name or "").strip())

@functools.lru_cache(maxsize=1)
def _index():
    p = os.path.join(BASE, "gametora_data", "skills_i18n.json")
    data = json.load(open(p, encoding="utf-8"))
    exact, loose = {}, {}
    for sid, v in data.items():
        ic = v.get("iconid")
        if not ic:
            continue
        for key in ("tw", "jp", "en"):
            n = (v.get(key) or "").strip()
            if not n:
                continue
            exact.setdefault(n, str(ic))
            loose.setdefault(norm(n), str(ic))
    return exact, loose

def icon_of(name):
    exact, loose = _index()
    if not name:
        return None
    n = name.strip()
    return exact.get(n) or loose.get(norm(n))

def icon_path(name):
    ic = icon_of(name)
    if not ic:
        return None
    rel = os.path.join(ICON_DIR_NAME, ic + ".png")
    return rel if os.path.exists(os.path.join(BASE, rel)) else None

def exists_icon(ic):
    return bool(ic) and os.path.exists(os.path.join(BASE, ICON_DIR_NAME, str(ic) + ".png"))
