# -*- coding: utf-8 -*-
"""GitHub Release 南向適配器。

集中 GitHub API 位址、User-Agent、Accept / Authorization 與代理設定；
_update_check.py 負責版本比較與檢查更新。
"""
import json
import urllib.request

API_BASE = "https://api.github.com"


def make_client(proxy="", token=""):
    handlers = []
    if proxy:
        handlers.append(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))
    opener = urllib.request.build_opener(*handlers)

    def open_url(url, accept=None, raw=False):
        req = urllib.request.Request(url)
        req.add_header("User-Agent", "UmaMusume-DB-Updater")
        req.add_header("Accept", accept or "application/vnd.github+json")
        if token:
            req.add_header("Authorization", "Bearer " + token)
        r = opener.open(req, timeout=15)
        body = r.read()
        return body if raw else json.loads(body.decode("utf-8"))

    return open_url


def latest_release(open_url, repo):
    return open_url("%s/repos/%s/releases/latest" % (API_BASE, repo))


def asset_bytes(open_url, asset):
    return open_url(asset["url"], accept="application/octet-stream", raw=True)
