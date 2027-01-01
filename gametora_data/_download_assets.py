# -*- coding: utf-8 -*-
"""首次執行時下載 GameTora 支援卡封面與角色頭像（增量、可重跑）。

- 支援卡封面：uma_assets/supports/<id>.png
- 角色頭像：uma_assets/<card_id>.png
"""
import concurrent.futures as cf
import json
import os
import sys
import threading
import time

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from umalib.adapters import gametora

SUPP_DIR = os.path.join(ROOT, "uma_assets", "supports")
CHAR_DIR = os.path.join(ROOT, "uma_assets")
os.makedirs(SUPP_DIR, exist_ok=True)


def say(msg):
    print(msg, flush=True)


def _ids():
    chars = json.load(open(os.path.join(BASE, "characters.json"), encoding="utf-8"))
    supps = json.load(open(os.path.join(BASE, "supports.json"), encoding="utf-8"))
    char_ids = [str(c["card_id"]) for c in chars
                if str(c.get("release_zh_tw") or "").strip() and c.get("card_id")]
    supp_ids = [str(s["id"]) for s in supps if s.get("id")]
    return char_ids, supp_ids


def _run_jobs(label, jobs, fetch):
    total = len(jobs)
    say("[圖片] %s：共 %d 張，待下載 %d 張" % (label, total, sum(1 for j in jobs if not j[2])))
    done = 0
    failed = []
    lock = threading.Lock()

    def one(job):
        nonlocal done
        key, path, exists = job
        if exists:
            with lock:
                done += 1
            return
        data = None
        for attempt in range(3):
            data = fetch(key)
            if data:
                break
            time.sleep(1 + attempt)
        if data:
            try:
                with open(path, "wb") as f:
                    f.write(data)
            except Exception as e:
                data = None
                with lock:
                    failed.append((key, str(e)))
                return
        else:
            with lock:
                failed.append((key, "下載失敗"))
        with lock:
            done += 1
            if done % 10 == 0 or done == total:
                say("      %s %d/%d" % (label, done, total))

    if jobs:
        with cf.ThreadPoolExecutor(8) as ex:
            list(ex.map(one, jobs))
    if failed:
        say("[圖片] %s 失敗 %d 張：%s" % (label, len(failed), ", ".join(k for k, _ in failed[:8])))
        return failed
    say("[圖片] %s 完成" % label)
    return []


def main():
    char_ids, supp_ids = _ids()
    cjobs = []
    for cid in char_ids:
        p = os.path.join(CHAR_DIR, cid + ".png")
        ok = os.path.exists(p) and os.path.getsize(p) > 0
        cjobs.append((cid, p, ok))
    sjobs = []
    for cid in supp_ids:
        p = os.path.join(SUPP_DIR, cid + ".png")
        ok = os.path.exists(p) and os.path.getsize(p) > 2000
        sjobs.append((cid, p, ok))
    fail = []
    fail += _run_jobs("角色頭像", cjobs, lambda cid: gametora.fetch_character_thumb(cid, timeout=30, proxies=[None, {}]))
    fail += _run_jobs("支援卡封面", sjobs, lambda cid: gametora.fetch_support_cover(cid, timeout=30, proxies=[None, {}], min_size=2000))
    if fail:
        say("[提示] 有 %d 張圖片在 GameTora 尚無檔案（多為未實裝或未上傳），已保留占位圖；頁面不會出現破圖。" % len(fail))
        say("      若剛才是網路中斷造成，可重新執行 首次运行更新资料.bat（已下載的會跳過）。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
