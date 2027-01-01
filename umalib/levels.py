# -*- coding: utf-8 -*-
# [手機端共用] 手機端下一版直接 import／內聯，不另寫一份；改這裡要同步手機版。
"""等級合法性的唯一口徑（後端校驗、健檢腳本、頁面生成共用）。

規則（2026-12-28 台服 4.5 週年起，並以客戶端實讀校正）：
    台服已無獨立等級概念，實際等級一律等於凸數上限：
    每凸 +5，起點依稀有度：R 20／SR 25／SSR 30；
    封頂依稀有度：R 40／SR 45／SSR 50。
    （例：SSR 0–4凸 = 30/35/40/45/50；SR 0–4凸 = 25/30/35/40/45；R 0–4凸 = 20/25/30/35/40）
    等級文字固定由凸數換算，不再接受手改等級。
"""
import re

RAR_BASE = {"R": 20, "SR": 25, "SSR": 30}
RAR_CAP = {"R": 40, "SR": 45, "SSR": 50}
CX_STEP = 5


def cap_of(rar, cx):
    try:
        cx = int(cx)
    except Exception:
        cx = 0
    cx = max(0, min(4, cx))
    key = str(rar or "SSR").upper()
    base = RAR_BASE.get(key, 30)
    cap = RAR_CAP.get(key, 50)
    return min(base + CX_STEP * cx, cap)


def level_text(rar, cx):
    """凸數對應的等級文字（唯一寫回口徑）。"""
    return "Lv%d" % cap_of(rar, cx)


def parse_lv(v):
    """嚴格解析：只認 'Lv' 後面的整數；格式不符回 None。

    不能用「把字串裡所有數字串起來」的寬鬆解析——
    'Lv1（滿破 上限Lv50）' 會被讀成 150，這正是 2026-12-05 那次誤判的原因。
    """
    m = re.search(r"Lv\s*(\d+)", str(v or ""), re.I)
    return int(m.group(1)) if m else None


def check(rar, cx, lv_text):
    """回傳 (ok, lv, cap, reason)。reason 為 None 表示合法。"""
    try:
        cx_i = int(cx)
    except Exception:
        return False, None, None, "凸數不是整數：%r" % (cx,)
    if not 0 <= cx_i <= 4:
        return False, None, None, "凸數越界：%d（只允許 0–4）" % cx_i
    lv = parse_lv(lv_text)
    if lv is None:
        return False, None, None, "等級格式不合規：%r（只接受 Lv1–Lv50）" % (lv_text,)
    cap = cap_of(rar, cx_i)
    if lv != cap:
        return False, lv, cap, "Lv%d 與凸數不符：%d凸／%s 應為 Lv%d（等級只能跟凸數走）" % (
            lv, cx_i, rar or "SSR", cap)
    return True, lv, cap, None
