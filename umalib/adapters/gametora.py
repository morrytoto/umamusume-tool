# -*- coding: utf-8 -*-
"""GameTora 圖片南向適配器。

集中處理 GameTora 圖片 URL、User-Agent/Referer、下載與最小尺寸判斷；
_serve.py 的封面快取與各頁面生成器都走這裡，不再各自複製 URL 與 header。
"""
import urllib.request

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/126.0 Safari/537.36"
)
REFERER = "https://gametora.com/"
IMAGE_ACCEPT = "image/avif,image/webp,image/png,*/*"


def support_cover_url(cid):
    return "https://gametora.com/images/umamusume/supports/tex_support_card_%s.png" % cid


def character_thumb_url(cid):
    return "https://gametora.com/images/umamusume/characters/thumb/chara_stand_%s_%s.png" % (
        str(cid)[:4], cid)


def fetch_bytes(url, *, timeout=30, headers=None, proxies=None, min_size=0):
    """下載二進位內容；全部嘗試失敗或尺寸不足回 None。

    proxies:
      None            使用 urllib 預設（系統環境代理）
      {}              明確直連
      {"http": ...}   指定代理
      [None, {}, ...] 依序嘗試多個 opener（_serve.py 封面先直連再走本地代理）
    """
    hdrs = {
        "User-Agent": USER_AGENT,
        "Referer": REFERER,
        "Accept": IMAGE_ACCEPT,
    }
    if headers:
        hdrs.update(headers)

    if proxies is None:
        attempts = [None]
    elif isinstance(proxies, dict):
        attempts = [proxies]
    else:
        attempts = list(proxies)

    for proxy in attempts:
        try:
            if proxy is None:
                opener = urllib.request.build_opener()
            else:
                opener = urllib.request.build_opener(urllib.request.ProxyHandler(proxy))
            req = urllib.request.Request(url, headers=hdrs)
            with opener.open(req, timeout=timeout) as r:
                data = r.read()
            if data and (not min_size or len(data) >= min_size):
                return data
        except Exception:
            continue
    return None


def fetch_text(url, *, timeout=30, headers=None, proxies=None):
    """下載文字內容（給 GameTora 頁面／JSON 的少量抓取使用）。"""
    hdrs = {"Accept": "text/html,application/json,*/*;q=0.8"}
    if headers:
        hdrs.update(headers)
    data = fetch_bytes(url, timeout=timeout, headers=hdrs, proxies=proxies, min_size=0)
    return data.decode("utf-8", "replace") if data else None


def fetch_support_cover(cid, *, timeout=30, proxies=None, min_size=2000):
    if not cid:
        return None
    return fetch_bytes(support_cover_url(cid), timeout=timeout, proxies=proxies, min_size=min_size)


def fetch_character_thumb(cid, *, timeout=30, proxies=None, min_size=0):
    if not cid:
        return None
    return fetch_bytes(character_thumb_url(cid), timeout=timeout, proxies=proxies, min_size=min_size)
