# -*- coding: utf-8 -*-
"""檢查 GitHub Releases 是否有新版本（只讀，不下載、不覆蓋任何檔案）。

用法：
    python _update_check.py
    python _update_check.py --json
"""
import argparse
import json
import os
import re
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
if BASE not in sys.path:
    sys.path.insert(0, BASE)
from umalib.adapters import github as GH

REPO = "morrytoto/umamusume-tool"
RELEASE_PAGE = "https://github.com/%s/releases" % REPO


def local_version():
    try:
        v = open(os.path.join(BASE, "VERSION"), encoding="utf-8").read().strip()
        return v or "V0.1"
    except Exception:
        return "V0.1"


def _vtuple(v):
    nums = re.findall(r"\d+", str(v or ""))
    return tuple(int(x) for x in nums[:4]) if nums else (0,)


def is_newer(remote, local):
    return _vtuple(remote) > _vtuple(local)


def check_for_update(timeout=None):
    cur = local_version()
    out = {"ok": True, "current": cur, "latest": cur, "has_update": False,
           "release_url": RELEASE_PAGE, "html_url": RELEASE_PAGE, "tag_name": "", "published_at": "", "notes": ""}
    try:
        open_url = GH.make_client()
        rel = GH.latest_release(open_url, REPO)
        tag = str(rel.get("tag_name") or rel.get("name") or "").strip()
        latest = tag or cur
        html = rel.get("html_url") or RELEASE_PAGE
        out.update({"latest": latest, "tag_name": tag, "html_url": html, "release_url": html,
                    "published_at": rel.get("published_at") or "",
                    "notes": (rel.get("body") or "")[:2000],
                    "has_update": is_newer(latest, cur) if tag else False})
        return out
    except Exception as e:
        msg = str(e)
        if "404" in msg or "Not Found" in msg:
            return out
        out.update({"ok": False, "error": "無法查詢 GitHub Releases：" + msg})
        return out


def main():
    ap = argparse.ArgumentParser(description="檢查 umamusume-tool 新版本")
    ap.add_argument("--json", action="store_true", help="輸出 JSON")
    a = ap.parse_args()
    r = check_for_update()
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=1))
    elif not r.get("ok"):
        print(r.get("error") or "檢查失敗")
    elif r.get("has_update"):
        print("目前版本：%s，最新版本：%s" % (r["current"], r["latest"]))
        print("請到 Release 頁面下載完整包：%s" % r["release_url"])
    else:
        print("目前已是最新版本：%s" % r["current"])
    return 0 if r.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
