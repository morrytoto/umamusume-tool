# -*- coding: utf-8 -*-
"""因子截圖識別核心：卡片網格切分 → 逐格 OCR 名稱 → 數星 → 判類別。

設計原則
- 版面：靠 HSV 找「藍(青)/粉(赤)/綠」三種色卡當錨點，推等距網格；灰卡靠網格外推。
- 名稱：整圖 OCR 一次（zh+ja 雙引擎合併），按中心點歸格；空格再裁圖放大 2× 重試。
- 星級：每格固定區域內數金色連通段（寬 ≥20px），與名稱長度無關。
- 類別：卡片主色為主（青/赤/綠），灰卡一律白；再與名稱詞表交叉校驗。
"""
import json
import os
import re
import subprocess
from difflib import SequenceMatcher

import numpy as np
from PIL import Image

from .paths import BASE
PS = os.path.join(BASE, "_ocr2.ps1")
NO_WIN = 0x08000000 if os.name == "nt" else 0

# ---------- 詞表 ----------
ATTR = ["速度", "持久力", "力量", "意志力", "智力"]
APT = ["草地", "沙地", "短距離", "一哩", "中距離", "長距離", "領頭", "前列", "居中", "後追"]
KIND_NAME = {"青": "屬性因子", "赤": "適性因子", "綠": "固有因子", "白": "白因子"}

_VAR = {"絶": "絕", "説": "說", "対": "對", "伝": "傳", "図": "圖", "転": "轉", "実": "實",
        "変": "變", "応": "應", "気": "氣", "楽": "樂", "戦": "戰", "単": "單", "団": "團",
        "読": "讀", "経": "經", "験": "驗", "戦": "戰", "姫": "姬", "為": "為", "線": "線",
        "强": "強", "綿": "線", "讚": "讚", "読": "讚", "讀": "讚",
        "舂": "春", "豐": "豎", "塢": "場", "否": "盃",
        "ー": "一", "－": "一", "丨": "一"}


def norm(s):
    s = (s or "").strip()
    s = re.sub(r"[\u200b-\u200f\u2028-\u202f\ufeff\u00a0]", "", s)
    for a, b in _VAR.items():
        s = s.replace(a, b)
    s = re.sub(r"^[^\u4e00-\u9fff]+(?=[\u4e00-\u9fff])", "", s)
    s = re.sub(r"(?<=[\u4e00-\u9fff])[^\u4e00-\u9fff]+$", "", s)
    s = re.sub(r"^[^\u4e00-\u9fffA-Za-z0-9]+", "", s)
    s = re.sub(r"[^\u4e00-\u9fffA-Za-z0-9○◯★！？!?]+$", "", s)
    return s.strip()


def load_skill_vocab():
    """技能名詞表：_parents.json 的 skills 為主，再並 gametora 全量 skills.json。

    兩邊格式不同（前者 dict[id]=[…]，後者是 list[dict]），都要吃得下；
    gametora 那份有近 2000 條，是「競賽的精髓．智慧」這類白因子能模糊命中的關鍵。
    """
    out = []
    for p in (os.path.join(BASE, "_parents.json"),
              os.path.join(BASE, "gametora_data", "skills.json")):
        try:
            d = json.load(open(p, encoding="utf-8"))
        except Exception:
            continue
        sk = d.get("skills") if isinstance(d, dict) else d
        if isinstance(sk, dict):
            for k, v in sk.items():
                try:
                    nm = v[0]
                except Exception:
                    continue
                if nm:
                    out.append(str(nm))
        elif isinstance(sk, list):
            for it in sk:
                if isinstance(it, dict):
                    nm = it.get("name")
                elif isinstance(it, (list, tuple)):
                    nm = it[0] if it else None
                else:
                    nm = it
                if nm:
                    out.append(str(nm))
    return sorted(set(out), key=len, reverse=True)


SKILLS = load_skill_vocab()
_SKILLSET = set(SKILLS)


# ===== 由「固有技能名」反查馬娘 =====
# 因子一覽截圖上不會出現馬名，但綠因子那一格印的就是該馬的固有技能名，
# 而 219 匹的固有技能名互不重複 → 拿 OCR 全文比對，比重比頭像像素可靠得多。
def _ukey(s):
    s = s or ""
    for a, b in _VAR.items():
        s = s.replace(a, b)
    s = re.sub(r"[^0-9A-Za-z\u4e00-\u9fff]", "", s)
    return s.lower()


def load_uma_vocab():
    out = {}
    try:
        d = json.load(open(os.path.join(BASE, "_parents.json"), encoding="utf-8"))
    except Exception:
        return out
    for v in (d.get("pools") or {}).values():
        for c in (v or []):
            uni = str(c.get("uni") or "").strip()
            if not uni:
                continue
            k = _ukey(uni)
            if len(k) >= 5 and k not in out:
                out[k] = {"cid": str(c.get("cid") or ""), "name": c.get("name") or "",
                          "uni": uni, "ch": str(c.get("ch") or "")}
    return out


UMA_BY_UNI = load_uma_vocab()


def _subseq_ratio(needle, hay):
    """needle 的字按順序出現在 hay 的比例（容忍 OCR 漏 1–2 個字）。"""
    if not needle:
        return 0.0
    hit = 0
    pos = 0
    for ch in needle:
        k = hay.find(ch, pos)
        if k < 0:
            continue
        hit += 1
        pos = k + 1
    return hit / float(len(needle))


def identify_uma(text):
    """只認「綠因子格」那行字：先整串包含，再退一步容忍 OCR 漏字（要求 9 成以上字符對上）。"""
    t = _ukey(text)
    if not t or not UMA_BY_UNI:
        return None
    best = None
    for k, v in UMA_BY_UNI.items():
        if k in t and (best is None or len(k) > best[0]):
            best = (len(k), v, "exact")
    if best:
        return dict(best[1], how=best[2])
    for k, v in UMA_BY_UNI.items():
        if len(k) < 6:
            continue
        r = _subseq_ratio(k, t)
        if r >= 0.90 and (best is None or r > best[0]):
            best = (r, v, "fuzzy")
    if best and best[0] >= 0.90:
        return dict(best[1], how=best[2])
    return None



def _key(x):
    return re.sub(r"[!！?？・·〜~．\.\s○◯◎△★]", "", x or "")


def _lcs(a, b):
    """最長公共子串長度（連續）。"""
    if not a or not b:
        return 0
    m = len(b)
    prev = [0] * (m + 1)
    best = 0
    for i in range(len(a)):
        cur = [0] * (m + 1)
        ai = a[i]
        for j in range(m):
            if ai == b[j]:
                v = prev[j] + 1
                cur[j + 1] = v
                if v > best:
                    best = v
        prev = cur
    return best


def best_name(raw, kind):
    """把 OCR 文本歸一到標準名；失敗回傳 (原名, 0)。"""
    t = norm(raw)
    if not t:
        return "", 0.0
    tk = _key(t)
    pool = ATTR if kind == "青" else APT if kind == "赤" else SKILLS
    for c in pool:
        if c == t or _key(c) == tk:
            return c, 1.0
    best, bs = None, 0.0
    for c in pool:
        ck = _key(c)
        if len(ck) >= 2 and len(tk) >= len(ck) * 0.8 and len(ck) >= len(tk) * 0.8 \
                and (ck in tk or tk in ck):
            sc = 0.9
        else:
            if abs(len(ck) - len(tk)) > 2:
                continue
            sc = SequenceMatcher(None, ck, tk).ratio()
            if sc < 0.72:
                continue
        if sc > bs:
            best, bs = c, sc
    # 第二道：字面差得多但明顯是同一條（如「賽賽的精髓」→「競賽的精髓．智慧」）
    # 只在「原文像是被截斷的前半」時才補全：覆蓋率 ≥70%，且候選明顯比原文長
    # （否則「順時針的覺醒」會被吃掉成「順時針的輪舞曲」這種另一條真技能）。
    cands = []
    for c in pool:
        ck = _key(c)
        if len(ck) < 2 or len(tk) < 2:
            continue
        if len(ck) < len(tk) / 0.85:
            continue
        cov = _lcs(tk, ck) / float(len(tk))
        if cov >= 0.70:
            cands.append((cov, len(ck), c))
    if cands:
        cands.sort(key=lambda z: (-z[0], z[1]))
        top = cands[0]
        second = cands[1] if len(cands) > 1 else None
        if (second is None or (top[0] - second[0]) >= 0.05) and top[0] > bs:
            best, bs = top[2], round(min(0.95, top[0]), 2)
    return (best if bs >= 0.6 else t), bs


# ---------- 影像 ----------
def _hsv(A):
    R, G, B = A[:, :, 0], A[:, :, 1], A[:, :, 2]
    mx = A.max(2)
    mn = A.min(2)
    df = np.maximum(mx - mn, 1)
    S = df / np.maximum(mx, 1) * 255
    H = np.zeros_like(mx)
    m = (mx == R)
    H[m] = (60 * ((G - B) / df))[m] % 360
    m = (mx == G) & (mx != R)
    H[m] = (60 * (2 + (B - R) / df))[m] % 360
    m = (mx == B) & (mx != R) & (mx != G)
    H[m] = (60 * (4 + (R - G) / df))[m] % 360
    return H, S, mx, df


def _bbox(mask, minpix=1500):
    if mask.sum() < minpix:
        return None
    ys = np.where(mask.sum(1) > 18)[0]
    xs = np.where(mask.sum(0) > 18)[0]
    if not len(ys) or not len(xs):
        return None
    return int(xs[0]), int(xs[-1]), int(ys[0]), int(ys[-1])


def find_grid(A):
    """回傳 (x0, y0, w, h, dx, dy, rows, cols) 或 None。

    改用金色星星行聚類定位每一行，再按圖寬等比切左右兩列。
    這樣不依賴青／粉卡條的 HSV 門檻（淺藍、亮粉常被判不出來，
    會退化成 dx==w、cols=1，只能讀到左側一列）。
    """
    Hh, Ww, _ = A.shape
    gold = gold_mask(A)
    prof = gold.sum(1).astype(float)
    if prof.max() < 6:
        return None
    thr = max(5.0, prof.max() * 0.10)
    on = prof > thr
    on[:int(Hh * 0.04)] = False
    on[max(0, Hh - 2):] = False

    segs = []
    y = 0
    while y < Hh:
        if on[y]:
            y2 = y
            while y2 + 1 < Hh and on[y2 + 1]:
                y2 += 1
            if y2 - y >= 3:
                segs.append([y, y2])
            y = y2 + 1
        else:
            y += 1

    merged = []
    for a, b in segs:
        if merged and a - merged[-1][1] <= 12:
            merged[-1][1] = b
        else:
            merged.append([a, b])

    # 只保留橫向夠寬的簇（卡片星星橫跨整行；頭像、RANK 徽標、滾動條都很窄）
    keep = []
    for a, b in merged:
        xs = np.where(gold[a:b + 1].sum(0) > 1)[0]
        if len(xs) and (xs.max() - xs.min()) > Ww * 0.45:
            keep.append([a, b])
    if len(keep) >= 2:
        merged = keep
    if len(merged) < 2:
        return None

    centers = [(a + b) / 2.0 for a, b in merged]
    diffs = [centers[i + 1] - centers[i] for i in range(len(centers) - 1)]
    diffs = [d for d in diffs if 40 <= d <= 200]
    if not diffs:
        return None
    dy = int(round(float(np.median(diffs))))

    # 左右兩列：任一行的星星橫跨圖寬中線兩側就算雙列
    two = False
    for a, b in merged:
        xs = np.where(gold[a:b + 1].sum(0) > 1)[0]
        if len(xs) and xs.min() < Ww * 0.42 and xs.max() > Ww * 0.58:
            two = True
            break

    if two:
        x0 = int(round(0.038 * Ww))
        w = int(round(0.517 * Ww))
        dx = int(round(0.526 * Ww))
        cols = 2
    else:
        x0 = int(round(0.038 * Ww))
        w = int(round(0.930 * Ww))
        dx = w
        cols = 1

    h = int(round(dy * 0.92))
    first_c = (merged[0][0] + merged[0][1]) / 2.0
    y0 = int(round(first_c - dy * 0.40))
    y0 = max(0, y0)
    geo = int((Hh - y0 - 4) // dy) + 1
    rows = min(max(len(merged), geo), 14)
    return x0, y0, w, h, dx, dy, rows, cols


def cell_box(g, i):
    x0, y0, w, h, dx, dy, rows, cols = g
    r, c = divmod(i, cols)
    return x0 + c * dx, y0 + r * dy, x0 + c * dx + w, y0 + r * dy + h


def gold_mask(A):
    R, G, B = A[:, :, 0], A[:, :, 1], A[:, :, 2]
    return (R > 222) & (G > 160) & (G < 242) & (B < 140)


def stars_in(gold, g, i):
    """整行高度 × 格子右側取星星：y0 有十幾像素偏移也不會串行。"""
    Hh, Ww = gold.shape
    x0, y0, w, h, dx, dy, rows, cols = g
    r, c = divmod(i, cols)
    row_top = max(0, int(y0 + r * dy))
    row_bot = min(Hh, int(y0 + r * dy + dy))
    cx0 = x0 + c * dx
    cx1 = min(Ww, int(cx0 + w))
    xs = int(cx0 + w * 0.32)
    if xs >= cx1 or row_bot <= row_top:
        return 0
    sub = gold[row_top:row_bot, xs:cx1]
    if sub.size == 0:
        return 0
    colsum = sub.sum(0).astype(float)
    if colsum.max() <= 0:
        return 0
    thr = max(2.0, colsum.max() * 0.18)
    on = colsum > thr
    unit = max(18.0, min(40.0, 30.0 * Ww / 1063.0))
    cnt, run = 0, 0
    for v in on:
        if v:
            run += 1
        else:
            if run >= 8:
                cnt += max(1, int(round(run / unit)))
            run = 0
    if run >= 8:
        cnt += max(1, int(round(run / unit)))
    return min(cnt, 3)


def kind_in(A, g, i):
    """整格色相佔比判類別：青／赤／綠 各自算佔比，最大且過 6% 才算，否則白。

    用「佔比」而不是平均色，是因為平均色會被卡片上的金星（金色 R 很高）
    拉歪——白卡略有金星就可能被判成赤，青卡的藍也會被金星稀釋成白。
    """
    Hh, Ww, _ = A.shape
    x0, y0, w, h, dx, dy, rows, cols = g
    r, c = divmod(i, cols)
    ya = max(0, int(y0 + r * dy))
    yb = min(Hh, int(y0 + r * dy + h))
    xa = max(0, int(x0 + c * dx))
    xb = min(Ww, int(x0 + c * dx + w))
    sub = A[ya:yb, xa:xb]
    if sub.size < 300:
        return "白"
    px = sub.reshape(-1, 3)
    mx = px.max(1)
    mn = px.min(1)
    df = np.maximum(mx - mn, 1)
    S = (mx - mn) / np.maximum(mx, 1)
    H = np.zeros(len(px))
    m = mx == px[:, 0]
    H[m] = (60 * (px[m, 1] - px[m, 2]) / df[m]) % 360
    m = (mx == px[:, 1]) & (mx != px[:, 0])
    H[m] = (60 * (2 + (px[m, 2] - px[m, 0]) / df[m])) % 360
    m = (mx == px[:, 2]) & (mx != px[:, 0]) & (mx != px[:, 1])
    H[m] = (60 * (4 + (px[m, 0] - px[m, 1]) / df[m])) % 360
    v = (S > 0.30) & (mx > 90)
    n = float(len(px))
    pb = float((v & (H >= 195) & (H <= 252)).sum()) / n
    pr = float((v & ((H >= 305) | (H <= 20))).sum()) / n
    pg = float((v & (H >= 72) & (H <= 172)).sum()) / n
    k, p = max((("青", pb), ("赤", pr), ("綠", pg)), key=lambda t: t[1])
    return k if p >= 0.06 else "白"


def has_head(A):
    """左上角有沒有馬娘頭像——多張截圖按頭像切分「同一匹馬」用。

    有頭像：左上是一張彩色小照片（顏色多、飽和度高、有紋理）。
    續頁截圖：左上只是頁面背景（近純色），三個指標同時極低。
    """
    Hh, Ww, _ = A.shape
    z = A[int(0.006 * Hh):int(0.135 * Hh), int(0.012 * Ww):int(0.125 * Ww)]
    if z.size < 300:
        return False
    mx = z.max(2)
    mn = z.min(2)
    sat = (mx - mn) / np.maximum(mx, 1)
    vivid = float(((sat > 0.32) & (mx > 90)).mean())
    q = (z // 16).astype(np.int32)
    uniq = len(np.unique(q[:, :, 0] * 1024 + q[:, :, 1] * 32 + q[:, :, 2]))
    tex = float(np.abs(np.diff(z.mean(2), axis=0)).mean())
    return bool(vivid > 0.07 and uniq > 60 and tex > 2.0)


def _ocr(path):
    path = os.path.abspath(path)
    try:
        raw = subprocess.run(["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass",
                              "-File", PS, "-Path", path],
                             capture_output=True, timeout=120, creationflags=NO_WIN).stdout.decode("utf-8", "ignore")
    except Exception:
        return []
    out = []
    for ln in raw.splitlines():
        ln = ln.strip()
        if ln.startswith("##JSON##"):
            try:
                for r in json.loads(ln[8:]):
                    out.append(r)
            except Exception:
                pass
    return out


def analyze_file(path):
    im = Image.open(path).convert("RGB")
    A = np.array(im).astype(float)
    Hh, Ww, _ = A.shape
    g = find_grid(A)
    if not g:
        return {"ok": False, "err": "找不到因子卡網格（請確認是「因子」一覽畫面）", "items": []}
    gold = gold_mask(A)
    rows_set = g[6]
    total = rows_set * g[7]

    # 整圖 OCR，按中心歸格
    lines = _ocr(path)
    hits = {}
    for L in lines:
        cxm = L["x"] + L["w"] / 2
        cym = L["y"] + L["h"] / 2
        best = None
        for i in range(total):
            cx0, cy0, cx1, cy1 = cell_box(g, i)
            if cx0 <= cxm <= cx1 and cy0 - 8 <= cym <= cy1 + 18:
                d = abs(cym - (cy0 + cy1) / 2)
                if best is None or d < best[0]:
                    best = (d, i)
        if best:
            i = best[1]
            if i not in hits or len(L["text"]) > len(hits[i]):
                hits[i] = L["text"]

    items = []
    for i in range(total):
        cx0, cy0, cx1, cy1 = cell_box(g, i)
        if cy1 <= 0 or cy0 >= Hh - 4:
            continue
        kind = kind_in(A, g, i)
        st = stars_in(gold, g, i)
        raw = hits.get(i, "")
        if not raw:
            crop = im.crop((int(cx0 + 92), int(cy0 - 3), int(cx1 + 6), int(min(Hh, cy1 + 18))))
            crop = crop.resize((crop.width * 2, crop.height * 2), Image.LANCZOS)
            tmp = os.path.join(BASE, "_tmp_cell_%d_%d.png" % (os.getpid(), i))
            crop.save(tmp)
            for L in _ocr(tmp):
                if len(L["text"]) > len(raw):
                    raw = L["text"]
            try:
                os.remove(tmp)
            except OSError:
                pass
        # 青／赤／綠 就算字和星都沒讀出來也要留一條（一匹馬必有 1 青 1 赤 1 綠，
        # 漏掉會讓命中率整項少算，比留空更糟）；白因子沒內容才丟。
        if not raw and not st and kind == "白":
            continue
        if not raw and kind in ("青", "赤"):
            # 這一格是屬性／適性卡：放大 3 倍、從卡片左緣重裁一次，五圍字很粗通常這樣就出來了
            for x0off in (44, 96):
                crop = im.crop((int(cx0 + x0off), int(cy0 - 4),
                                int(min(Ww, cx0 + w * 0.62)), int(min(Hh, cy1 + 22))))
                crop = crop.resize((crop.width * 3, crop.height * 3), Image.LANCZOS)
                tmp = os.path.join(BASE, "_tmp_k_%d_%d_%d.png" % (os.getpid(), i, x0off))
                crop.save(tmp)
                for L in _ocr(tmp):
                    nt = norm(L["text"])
                    if nt in (ATTR if kind == "青" else APT):
                        raw = nt
                        break
                try:
                    os.remove(tmp)
                except OSError:
                    pass
                if raw:
                    break
        # 名字直接就是五圍／適性 → 類別一定是青／赤（OCR 沒讀出也一樣，這是最硬的證據，
        # 免得「速度」跑到技能表裡被模糊成「加速度」）
        if norm(raw) in ATTR:
            kind = "青"
        elif norm(raw) in APT:
            kind = "赤"
        name, sc = best_name(raw, kind)
        # 名稱反證：五圍／適性名不可能出現在白因子裡，命中等值就改類別重算
        if name in ATTR and kind != "青":
            kind = "青"
            name, sc = best_name(raw, kind)
        elif name in APT and kind != "赤":
            kind = "赤"
            name, sc = best_name(raw, kind)
        items.append({
            "name": name, "raw": norm(raw), "kind": kind, "kindName": KIND_NAME[kind],
            "star": st, "score": round(sc, 2),
            "cell": [int(cx0), int(cy0), int(cx1), int(cy1)]
        })
    # 因子頁版面固定：第 1 格青（屬性）、第 2 格赤（適性）、第 3 格綠（固有）。
    # 若某一類整條不見了（多半是該格字和星都沒讀出來被丟掉），按這個先驗補回來，
    # 否則命中的「青 速度★3」這種最關鍵的一項會整項缺失。
    have = set(it["kind"] for it in items)
    for k in ("青", "赤", "綠"):
        if k in have:
            continue
        cand = None
        for it in items:
            if it["kind"] != "白":
                continue
            if it["cell"][1] > g[1] + g[5] * 1.4:
                continue
            if cand is None or it["cell"][1] < cand["cell"][1]:
                cand = it
        if cand:
            cand["kind"] = k
            cand["kindName"] = KIND_NAME[k]
            cand["name"], cand["score"] = best_name(cand["raw"], k)
            have.add(k)
    if g[7] >= 2:
        cells = set((it["cell"][0], it["cell"][1]) for it in items)
        for k, idx in (("青", 0), ("赤", 1)):
            if k in have:
                continue
            cb = cell_box(g, idx)
            if (int(cb[0]), int(cb[1])) in cells:
                continue
            items.insert(min(idx, len(items)), {
                "name": "", "raw": "", "kind": k, "kindName": KIND_NAME[k],
                "star": stars_in(gold, g, idx), "score": 0.0,
                "cell": [int(cb[0]), int(cb[1]), int(cb[2]), int(cb[3])]})
            have.add(k)
    # 這張到底像不像「因子一覽」：白因子名能在技能詞表裡對上的比例。
    # 真截圖約 0.47–0.69（OCR 有錯字），非因子頁基本 0；用來決定「認不出馬時因子要不要預設勾」。
    _ws = [it for it in items if it.get("kind") == "白" and (it.get("name") or "").strip()]
    _hit = sum(1 for it in _ws if norm(it["name"]) in _SKILLSET)
    _rate = (_hit / float(len(_ws))) if _ws else 0.0
    _factor_like = (len(_ws) == 0) or (len(_ws) >= 2 and _rate >= 0.3)
    return {"ok": True, "items": items, "grid": [int(v) for v in g],
            "head": has_head(A),
            "factorLike": _factor_like, "whiteHit": round(_rate, 2),
            "uma": identify_uma(" ".join(
                (it.get("raw") or "") for it in items if it.get("kind") == "綠"))}


if __name__ == "__main__":
    import sys
    r = analyze_file(sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, "_t_factor.png"))
    print(json.dumps(r, ensure_ascii=False, indent=1))
