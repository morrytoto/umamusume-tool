# -*- coding: utf-8 -*-
"""評級綁定：「滿凸檔 + 凸數折檔」（2026-12-22 使用者定稿方案 2）。

口徑：
  1. 每張自有卡的「滿凸評級」記它在 4 凸（滿破）時的檔位，是人工評的滿破強度。
  2. 目前凸數 ≥ 關鍵凸（滿破→4、N凸→N）→ 評級 = 滿凸評級。
  3. 目前凸數 < 關鍵凸 → 評級折成 B（低凸待補）；若滿凸評級本來就低於 B（C）
     則維持原檔，不反向拉高。
  4. 沒填「滿凸評級」的卡（新加入、未評＝空）不自動生評級，保持空白。
  5. 劇本維度（2026-12-22 補）：可選填「劇本評級」＝{"無人島": "S+", "其他": "A"}，
     記的是各劇本下的滿凸檔；指定劇本時先查[劇本]→再查["其他"]→都沒有才用通用 滿凸評級。
     不指定劇本或選「全部劇本」時用通用 滿凸評級（＝無人島）。折檔規則照樣套在劇本檔位上。
     目前只有塔可拜茵有（無人島友人卡）；之後同類副本人權卡照這個格式補。
  6. 頁面改凸數（_serve.py::_set_card）即時呼叫 settle(c)；
     手改 JSON 或新增卡時，由 _build_steps.py 的第一步 `python -m umalib.card_bind` 全庫同步。
  7. 等級跟凸數（2026-12-28 補）：台服已無獨立等級，settle() 同時把
     「目前等級」刷成凸數對應上限（並受稀有度上限限制），手改等級無法留存。

用法：
    python -m umalib.card_bind            # 全庫同步並寫回（構建管線用）
    python -m umalib.card_bind --dry-run  # 只列出會變更的卡，不寫檔
"""
import json, os, re, sys, time
from .levels import cap_of, level_text
from .paths import BASE

CARD_DB = os.path.join(BASE, "支援卡庫.json")

GRADE_RANK = {"C": 0, "B": 1, "B+": 2, "A": 3, "S": 4, "S+": 5}
FLOOR_GRADE = "B"   # 未達關鍵凸時的折檔


def _int(v):
    try:
        return int(v)
    except (TypeError, ValueError):
        return None


def key_cx_of(c):
    """關鍵凸：滿破/滿凸→4、N凸→N；沒填或看不懂→None（視為不設門檻）。"""
    s = str(c.get("關鍵凸") or "").strip()
    if not s:
        return None
    if "滿破" in s or "滿凸" in s:
        return 4
    m = re.search(r"(\d+)", s)
    return int(m.group(1)) if m else None


def cx_text(cx):
    return "滿破" if cx == 4 else "%d凸" % cx


def scen_full_grade(c, scen=None):
    """指定劇本下的滿凸檔：劇本評級[scen] → 劇本評級["其他"] → 通用 滿凸評級。
    scen 空／含「全部」→ 通用（不指定劇本）。"""
    fg = str(c.get("滿凸評級") or "").strip()
    m = c.get("劇本評級")
    s = str(scen or "").strip()
    if isinstance(m, dict) and m and s and "全部" not in s:
        if s in m:
            return str(m[s] or "").strip()
        if "其他" in m:
            return str(m["其他"] or "").strip()
    return fg


def derive_grade(c, scen=None):
    """依 滿凸檔（可按劇本換）＋ 目前凸數 ＋ 關鍵凸 推導應顯示的評級。"""
    fg = scen_full_grade(c, scen)
    if not fg:
        return str(c.get("評級") or "").strip()
    kx = key_cx_of(c)
    cx = _int(c.get("凸數"))
    if kx is None or cx is None:
        return fg
    if cx >= kx:
        return fg
    return FLOOR_GRADE if GRADE_RANK.get(fg, -1) >= GRADE_RANK[FLOOR_GRADE] else fg


def settle(c):
    """把 凸數文字／評級 刷成與目前凸數一致。回傳 (changed, diffs)。"""
    diffs = []
    old_cx = cx_text(_int(c.get("凸數")) or 0)
    if c.get("凸數文字") != old_cx:
        diffs.append("凸數文字 %s→%s" % (c.get("凸數文字"), old_cx))
        c["凸數文字"] = old_cx
    ng = derive_grade(c)
    if (c.get("評級") or "") != ng:
        diffs.append("評級 %s→%s" % (c.get("評級") or "空", ng or "空"))
        c["評級"] = ng
    cx_i = _int(c.get("凸數")) or 0
    nl = level_text(c.get("稀有"), cx_i)
    if str(c.get("目前等級") or "") != nl:
        diffs.append("目前等級 %s→%s" % (c.get("目前等級") or "空", nl))
        c["目前等級"] = nl
    return (bool(diffs), diffs)


def sync_db(db, apply=True):
    changed = []
    for grp, arr in db.items():
        if not isinstance(arr, list):
            continue
        for c in arr:
            if not isinstance(c, dict) or not c.get("名稱"):
                continue
            ok, diffs = settle(c)
            if ok:
                changed.append((grp, c.get("名稱"), c.get("卡名"), diffs))
    return changed


def main(argv):
    dry = "--dry-run" in argv
    with open(CARD_DB, encoding="utf-8") as f:
        db = json.load(f)
    changed = sync_db(db)
    for grp, nm, tt, diffs in changed:
        print("[BIND] %s｜%s %s：%s" % (grp, nm, tt, "；".join(diffs)))
    if changed and not dry:
        tmp = CARD_DB + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(db, f, ensure_ascii=False, indent=1)
        os.replace(tmp, CARD_DB)
        print("[BIND] 已寫回 支援卡庫.json：%d 張變更（%s）"
              % (len(changed), time.strftime("%Y-%m-%d %H:%M:%S")))
    else:
        print("[BIND] %d 張卡，%s" % (
            sum(len(v) for v in db.values() if isinstance(v, list) and v and isinstance(v[0], dict)),
            "無需變更" if not changed else "dry-run，未寫檔"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))