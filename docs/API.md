# 介面文件（北向 API 與南向適配器）

本文件對應公版 **V0.1** 的本地 HTTP 服務（預設 `http://127.0.0.1:8472`）。契約版本：**v1**。

- **北向接口（Northbound）**：本工具提供給前端頁面／本機使用者的 `/api/*` HTTP API。以下欄位與路徑為 v1 穩定契約；破壞性變更才會升版。
- **南向適配器（Southbound）**：本工具呼叫外部系統的唯一入口（GameTora、GitHub Releases，以及 Windows OCR／子進程等本機能力）。頁面生成器與服務不直接各自拼外部 URL。

所有回應為 JSON（圖片端點例外），UTF-8 編碼。例外時一般回傳 `{"ok": false, "err": "錯誤訊息"}`（HTTP 400/500）；記憶體空殼端點固定 HTTP 200 且 `ok:false`。

## 北向接口：公版端點（v1）

### 系統與更新

| 方法 | 路徑 | 說明 |
|---|---|---|
| GET | `/api/version` | 讀取目前版本號（來自根目錄 `VERSION`） |
| GET | `/api/check-update` | 查詢 GitHub Releases 最新版本（只讀，不自動下載或覆蓋） |
| GET | `/api/ocr/status` | 檢查 Windows `zh-Hant-TW` OCR 語言包是否可用 |
| GET | `/api/build-status` | 讀取背景頁面重建狀態與日誌尾段 |

**GET `/api/version`**

回應範例：

```json
{"ok": true, "version": "V0.1", "api_version": "v1"}
```

```bash
curl.exe http://127.0.0.1:8472/api/version
```

```python
import json, urllib.request
with urllib.request.urlopen("http://127.0.0.1:8472/api/version") as r:
    print(json.load(r))
```

**GET `/api/check-update`**

成功時回傳 `current`、`latest`、`has_update`、`release_url`（GitHub Release 頁面）與 `published_at`、`notes` 摘要；查詢失敗時回傳 `{"ok": false, "error": "..."}`。本端點只查 Release 中繼資料，**不會下載或替換任何檔案**。

```json
{"ok": true, "current": "V0.1", "latest": "V0.2", "has_update": true,
 "release_url": "https://github.com/morrytoto/umamusume-tool/releases/tag/V0.2",
 "published_at": "2027-01-01T00:00:00Z", "notes": "..."}
```

**GET `/api/ocr/status`**

```json
{"ok": true, "available": true, "language": "zh-Hant-TW", "message": "Windows 繁體中文 OCR 已可用"}
```

不可用時 `available:false`，`message` 會提示安裝語言包並指向 `docs/OCR.md`。

**GET `/api/build-status`**

回應包含 `running`、`done`、`kind`、`tail`（建置日誌尾段），供「新增資料」等功能輪詢背景重建是否完成。

### 個人資料與配卡

| 方法 | 路徑 | 說明 |
|---|---|---|
| GET | `/api/decks` | 讀取「我的方案存檔」 |
| GET | `/api/cards-state` | 讀取自有支援卡等級／凸數狀態 |
| GET | `/api/horse-list` | 讀取自有馬娘導航清單 HTML 與計數 |
| GET | `/api/catalog?kind=horse\|card` | 讀取全服馬娘／支援卡目錄（新增資料搜尋用） |
| GET | `/api/parents` | 讀取父母／種馬庫 |
| POST | `/api/decks` | 儲存某一隻馬娘的配卡方案（`{uma, decks}`） |
| POST | `/api/set-awaken` | 更新自有馬娘覺醒等級（`{name, lv}`） |
| POST | `/api/set-star` | 更新馬娘綻放星級 |
| POST | `/api/set-card` | 更新支援卡凸數／等級狀態 |
| POST | `/api/add-horses` | 新增自有馬娘（`{ids, opt}` 等，依前端表單） |
| POST | `/api/add-cards` | 新增自有支援卡 |
| POST | `/api/save-parent` | 儲存手動錄入的父母／種馬紀錄 |
| POST | `/api/update-parent` | 更新手動錄入的父母／種馬紀錄（唯讀匯入資料會回 403） |
| POST | `/api/del-parent` | 刪除手動錄入的父母／種馬紀錄 |

範例：

```bash
curl.exe http://127.0.0.1:8472/api/decks
curl.exe -X POST http://127.0.0.1:8472/api/set-awaken -H "Content-Type: application/json" -d "{\"name\":\"特別週\",\"lv\":3}"
```

```python
import json, urllib.request
req = urllib.request.Request(
    "http://127.0.0.1:8472/api/set-awaken",
    data=json.dumps({"name": "特別週", "lv": 3}).encode("utf-8"),
    headers={"Content-Type": "application/json"}, method="POST")
with urllib.request.urlopen(req) as r:
    print(json.load(r))
```

> 修改類端點寫入成功後可能觸發背景頁面重建；可輪詢 `/api/build-status`。寫入前請先關閉正在編輯同一個檔案的程式。

### 圖片與 OCR

| 方法 | 路徑 | 說明 |
|---|---|---|
| GET | `/api/cover?id=<id>` | 取得支援卡封面 PNG；本機 `uma_assets/supports/` 有快取時直接回傳，缺圖時經 `gametora.images` 適配器補抓並寫回快取 |
| POST | `/api/ocr-match` | 上傳圖片（`{img: dataURL, kind: "horse"\|"card"\|"all"}`），回傳 OCR 文字與候選馬娘／支援卡 |
| POST | `/api/ocr-factors` | 上傳因子截圖（`{imgs: [dataURL...]}`，最多 8 張、單張上限 12MB），回傳辨識到的因子清單 |

OCR 需要 Windows `zh-Hant-TW` 語言包；缺少時兩個端點回 HTTP 400 與明確的 `err` 訊息。OCR 子進程：`_ocr.ps1`（新增資料）／`_ocr2.ps1`（因子截圖）。

### 同步接口空殼（`/api/mem/*`）

公版不附記憶體讀取工具或實作，以下端點只是相容用空殼，全部固定 HTTP 200 回傳：

```json
{"ok": false, "configured": false, "error": "未配置讀取器"}
```

- GET `/api/mem/status`
- GET `/api/mem/resources`
- GET `/api/mem/horses-preview`
- GET `/api/mem/cards-preview`
- GET `/api/mem/parents-preview`
- POST `/api/mem/switch`
- POST `/api/mem/read`
- POST `/api/mem/horses-apply`
- POST `/api/mem/cards-apply`
- POST `/api/mem/parents-apply`

### 已移除的內部路由

公版不含本機專案管理工作流，以下私有版路由已移除（呼叫會回 404）：

`GET /api/decide-status`、`GET /api/queue-status`、`GET /api/accept-status`、`POST /api/accept`、`POST /api/queue`、`POST /api/decide`。

## 南向適配器（本工具呼叫外部系統）

清單唯一來源：`umalib/adapters/registry.py`（`adapter_manifest()` 可輸出機器可讀清單）。

| adapter_id | 能力 | 實作 | 傳輸 | 說明 |
|---|---|---|---|---|
| `gametora.images` | 媒體 | `umalib/adapters/gametora.py` | HTTPS | 支援卡封面／角色縮圖 URL、User-Agent 與 Referer、下載、代理嘗試與本地快取補圖 |
| `gametora.catalog` | 總庫資料 | `gametora_data/更新总库.py` | HTTPS | 讀 GameTora manifest／資料包／Next.js 單頁 JSON；首次更新與後續增量更新 |
| `github.release` | 版本更新 | `umalib/adapters/github.py` | HTTPS | 查詢 GitHub Releases 最新版本與 Release 頁面；不下載或覆蓋檔案 |

本機子進程／系統能力（不屬外部網路適配器）：

- `_ocr.ps1`、`_ocr2.ps1`：Windows.Media.Ocr，只使用 `zh-Hant-TW`。
- `_build_steps.py`：頁面重建流水線（由 `_serve.py` 背景啟動）。
- `_gen_thumbs.py`：本地以 Pillow 產生縮圖。
- `_selfcheck.py`：自檢（必要時啟動無頭 Chrome／Edge 檢查圖片解碼，不啟動也不控制使用者桌面）。

外部請求的邊界：

- `gametora.catalog` 只寫入 `gametora_data/_data/`、`gametora_data/raw/` 與彙整後的總庫檔；不寫入個人卡庫。
- `gametora.images` 下載失敗時由頁面占位圖處理；不影響個人資料。
- 版本更新只讀 GitHub API；更新檔要由使用者自行從 Release 下載。

## 契約一致性

`_selfcheck.py` 會核對：

1. `umalib/api/registry.py` 每條端點的 Handler 方法存在；
2. 南向 adapter 清單中的實作檔案存在；
3. 本文件列出所有北向端點；
4. 已移除的內部路由不在路由表中；
5. 原始碼與文件中無本機路徑、私有倉、內部工具殘留。
