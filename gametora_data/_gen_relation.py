# -*- coding: utf-8 -*-
"""由 _gt_rel.json 與 _gt_relmem.json 產生 相性關係.json。"""
import collections, io, json, os

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)


def main():
    relp = os.path.join(BASE, "_gt_rel.json")
    memp = os.path.join(BASE, "_gt_relmem.json")
    if not (os.path.exists(relp) and os.path.exists(memp)):
        print("缺少相性來源檔 _gt_rel.json / _gt_relmem.json")
        return 1
    rel = json.load(io.open(relp, encoding="utf-8"))
    mem = json.load(io.open(memp, encoding="utf-8"))
    point = {r["relation_type"]: r["relation_point"] for r in rel}
    groups = collections.defaultdict(list)
    for m in mem:
        groups[m["relation_type"]].append(m["chara_id"])
    out = []
    for rt, ids in groups.items():
        if len(ids) < 2 or rt not in point:
            continue
        out.append([point[rt], sorted(set(ids))])
    out.sort(key=lambda x: (-x[0], -len(x[1])))
    chars = json.load(io.open(os.path.join(BASE, "characters.json"), encoding="utf-8"))
    cid2char = {str(c["card_id"]): c["char_id"] for c in chars}
    dst = os.path.join(BASE, "相性關係.json")
    with io.open(dst, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"groups": out, "cid2char": cid2char}, f,
                  ensure_ascii=False, separators=(",", ":"))
    print("相性關係：組數 %d、角色對照 %d、%d bytes" % (len(out), len(cid2char), os.path.getsize(dst)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
