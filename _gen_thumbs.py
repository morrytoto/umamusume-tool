# -*- coding: utf-8 -*-
"""批次出 webp 縮圖（Q3）。

來源 → 輸出
  uma_assets/supports/*.png → uma_assets/supports_t/*.webp（160×213，列表／卡槽用）

用法
  python _gen_thumbs.py          增量：只補缺的與來源較新的
  python _gen_thumbs.py force    全部重出

大圖（配卡百科右側主圖等）仍用原 PNG，不動原檔。
"""

import os
import sys
import time
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
JOBS = [
    (os.path.join(BASE, "uma_assets", "supports"), os.path.join(BASE, "uma_assets", "supports_t")),
]
W = 160
Q = 78


def run(force=False):
    total_in = total_out = n = skip = 0
    for src_dir, out_dir in JOBS:
        if not os.path.isdir(src_dir):
            continue
        os.makedirs(out_dir, exist_ok=True)
        for fn in sorted(os.listdir(src_dir)):
            if not fn.lower().endswith(".png"):
                continue
            sp = os.path.join(src_dir, fn)
            op = os.path.join(out_dir, os.path.splitext(fn)[0] + ".webp")
            if not force and os.path.exists(op) and os.path.getmtime(op) >= os.path.getmtime(sp):
                skip += 1
                continue
            try:
                im = Image.open(sp)
                if im.mode in ("P", "LA", "RGBA"):
                    im = im.convert("RGBA")
                else:
                    im = im.convert("RGB")
                h = int(round(W * im.size[1] / float(im.size[0])))
                im = im.resize((W, h), Image.LANCZOS)
                im.save(op, "WEBP", quality=Q, method=6)
                total_in += os.path.getsize(sp)
                total_out += os.path.getsize(op)
                n += 1
            except Exception as e:
                print("ERR", fn, e)
    print("thumbs ok 新出 %d、略過 %d；本次 %.1f MB → %.2f MB" %
          (n, skip, total_in / 1048576.0, total_out / 1048576.0))
    all_out = 0
    cnt = 0
    for _, out_dir in JOBS:
        if os.path.isdir(out_dir):
            for fn in os.listdir(out_dir):
                all_out += os.path.getsize(os.path.join(out_dir, fn))
                cnt += 1
    print("縮圖總量 %d 張、%.2f MB" % (cnt, all_out / 1048576.0))


if __name__ == "__main__":
    t0 = time.time()
    run(force=(len(sys.argv) > 1 and sys.argv[1] == "force"))
    print("耗時 %.1fs" % (time.time() - t0))
