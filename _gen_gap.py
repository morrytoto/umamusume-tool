# -*- coding: utf-8 -*-
"""馬娘層「預估達成度」基準表（Q51 第二階段，取代舊的缺口總表）

舊版把 `副本指南.json` 的 caps 當「目標」，算「還差多少」，得出「所有馬娘都缺意志力 700」的假結論；
caps 是上限，不是每匹馬的目標。現在改成 `_achieve.py` 的模型：
  可練總量＝Σcaps×baseline_ratio → 按距離權重分到五維 → 乘馬娘成長率 →
  夾在上限內 → 達成度＝Σmin(預計,上限)/Σ上限 ×距離適性係數。

本表是「不帶任何支援卡」的基準（純馬娘自身面板＋成長率＋適性），
實際配卡的加成由頁面／`_achieve.expected(h,dist,cards)` 現算，不預存。

用法：python _gen_gap.py
輸出：_達成度總表.json
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DIMS = ["速度", "持久力", "力量", "意志力", "智力"]
DISTS = ["短距離", "一哩", "中距離", "長距離"]

from umalib import achieve as A  # noqa: E402
from umalib import deck_io as dio  # noqa: E402


def load(name):
    return json.load(open(os.path.join(BASE, name), encoding="utf-8"))


def main():
    horses = load("馬娘庫.json")["horses"]
    rows = []
    for h in horses:
        sn = int(h.get("star_now") or h.get("star_base") or 1)
        cur = dio.horse_stats(h, sn)
        for dist in DISTS:
            r = A.expected(h, dist, None)
            rows.append({
                "id": h.get("card_id"),
                "n": h.get("name"),
                "t": h.get("title"),
                "d": dist,
                "apt": r["apt"],
                "cur": cur,
                "pred": r["pred"],
                "caps": r["caps"],
                "achieve": r["pane"],
                "raw": r["raw"],
                "weak": r["weak"],
                "growth": {k: (h.get("growth") or {}).get(k, 0) for k in DIMS},
            })

    out = {
        "_meta": {
            "version": 3,
            "updated": "2026-12-11",
            "note": "馬娘自身基準（無支援卡）。achieve＝Σmin(預計,上限)/Σ上限（屬性完成度，不含卡組）；"
                    "配卡百科頁面的「預估達成度」是另一個口徑＝卡組效率達成（相對當前最優六卡，最優＝100%），"
                    "weak＝相對「該距離應得份額」完成度最低的兩維；caps 是上限不是目標。",
            "params": A.PARAMS,
            "apt_factor": A.APT_F,
            "dims": DIMS,
            "rows": len(rows),
        },
        "rows": rows,
    }
    p = os.path.join(BASE, "_達成度總表.json")
    json.dump(out, open(p, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    old = os.path.join(BASE, "_缺口總表.json")
    if os.path.exists(old):
        os.remove(old)
    print("ACHIEVE rows", len(rows), "bytes", os.path.getsize(p), "（已刪除舊 _缺口總表.json）")

    for h in horses:
        if h.get("name") in ("玉藻十字", "目白麥昆", "櫻花驀進王", "丸善斯基"):
            sel = [r for r in rows if r["n"] == h.get("name")]
            print("  ", h["name"], [(r["d"], r["apt"], r["achieve"], "".join(r["weak"])) for r in sel])


if __name__ == "__main__":
    main()
