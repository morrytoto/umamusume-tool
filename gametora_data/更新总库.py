# -*- coding: utf-8 -*-
"""GameTora 總庫更新（增量下載，只更新本目錄，不碰個人卡庫）。

用法：python 更新总库.py [--all]
"""
import concurrent.futures as cf
import json
import os
import re
import runpy
import sys
import time

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from umalib.adapters import gametora

D = os.path.join(BASE, "_data")
os.makedirs(D, exist_ok=True)


def say(msg):
    print(msg, flush=True)


def http(url, tries=4, timeout=60):
    last = ""
    for i in range(tries):
        txt = gametora.fetch_text(url, timeout=timeout, proxies=[None, {}])
        if txt:
            return txt
        last = "第 %d 次失敗" % (i + 1)
        if i + 1 < tries:
            time.sleep(1 + i)
    raise RuntimeError("下載失敗（%s）：%s" % (last, url))


def main():
    force = "--all" in sys.argv
    say("[1/4] 取得 GameTora 版本資訊…")
    idx = http("https://gametora.com/zh-tw/umamusume/supports")
    with open(os.path.join(D, "supports_index.html"), "w", encoding="utf-8") as f:
        f.write(idx)
    m = re.search(r'"buildId":"([^"]+)"', idx)
    if not m:
        raise RuntimeError("遊戲資料站頁面格式已變更，找不到 buildId")
    build = m.group(1)
    man = json.loads(http("https://gametora.com/data/manifests/umamusume.json"))
    with open(os.path.join(D, "manifest_umamusume.json"), "w", encoding="utf-8") as f:
        json.dump(man, f, ensure_ascii=False)
    old_man_path = os.path.join(D, "manifest_prev.json")
    try:
        old = json.load(open(old_man_path, encoding="utf-8"))
    except Exception:
        old = {}

    NAMES = ["support-cards", "support_effects", "characters", "character-cards", "skills",
             "evolutions", "status-effects", "scenarios", "racetracks", "race_instances", "races"]
    say("[2/4] 下載遊戲資料檔…")
    changed = []
    for i, n in enumerate(NAMES, 1):
        ver = man.get(n)
        if not ver:
            continue
        p = os.path.join(D, n + ".json")
        if old.get(n) != ver or not os.path.exists(p) or force:
            say("      資料檔 %d/%d：%s (%s)" % (i, len(NAMES), n, ver))
            body = http("https://gametora.com/data/umamusume/%s.%s.json" % (n, ver))
            with open(p, "w", encoding="utf-8") as f:
                f.write(body)
            changed.append(n)
    say("      資料檔更新：%s" % (", ".join(changed) if changed else "無變化"))

    supports = json.load(open(os.path.join(D, "support-cards.json"), encoding="utf-8"))
    cards = json.load(open(os.path.join(D, "character-cards.json"), encoding="utf-8"))
    jobs = []
    for s in supports:
        p = os.path.join(BASE, "raw", "supports", s["url_name"] + ".json")
        if force or not os.path.exists(p):
            jobs.append(("supports", s["url_name"], p,
                         "https://gametora.com/_next/data/%s/zh-tw/umamusume/supports/%s.json" % (build, s["url_name"])))
    for c in cards:
        p = os.path.join(BASE, "raw", "characters", c["url_name"] + ".json")
        if force or not os.path.exists(p):
            jobs.append(("characters", c["url_name"], p,
                         "https://gametora.com/_next/data/%s/zh-tw/umamusume/characters/%s.json" % (build, c["url_name"])))

    say("[3/4] 下載單頁資料：待抓 %d 筆" % len(jobs))
    done = 0
    lock = __import__("threading").Lock()

    def save(job):
        nonlocal done
        kind, name, p, u = job
        body = http(u, tries=3, timeout=45)
        json.loads(body)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(body)
        with lock:
            done += 1
            if done % 10 == 0 or done == len(jobs):
                say("      單頁 %d/%d（%s）" % (done, len(jobs), kind))
        return p

    if jobs:
        with cf.ThreadPoolExecutor(8) as ex:
            list(ex.map(save, jobs))
    with open(old_man_path, "w", encoding="utf-8") as f:
        json.dump(man, f, ensure_ascii=False)

    say("[4/4] 彙整總庫與索引…")
    runpy.run_path(os.path.join(BASE, "_finalize.py"), run_name="__main__")
    runpy.run_path(os.path.join(BASE, "_index.py"), run_name="__main__")
    say("完成：支援卡 %d、角色卡 %d" % (len(supports), len(cards)))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as e:
        print("\n[錯誤] " + str(e), flush=True)
        print("請確認網路可連線到 gametora.com（必要時開啟系統代理）後重新執行。", flush=True)
        raise SystemExit(1)
