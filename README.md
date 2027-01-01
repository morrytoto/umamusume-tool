# 賽馬娘 繁中服資料庫工具（umamusume-tool）

**Python 3.10+ · Windows 10/11 · Pillow**

台服《賽馬娘 Pretty Derby》的 PC 本地輔助工具：配卡百科、自有馬娘庫、支援卡庫總覽、種馬配型庫、因子評分與新增資料（搜尋／OCR 貼圖）。資料與個人紀錄都放在你自己的電腦，不需要登入帳號，也不會上傳任何資料。

目前版本：**V0.1**（僅 PC 版）

![首頁](docs/screenshots/home.png)

## 功能一覽

| 頁面 | 用途 |
|---|---|
| 配卡百科 | 依馬娘查看推薦配卡、六卡方案、屬性目標與培育建議 |
| 自有馬娘庫 | 管理自己的馬娘（星級、覺醒等級）；可修改並寫回本機資料 |
| 支援卡庫總覽 | 管理自己的支援卡（凸數、等級）；另含 GameTora 台服總庫全量一覽 |
| 種馬配型庫 | 父母／祖父母配型、血統相性、因子命中率；可手動登錄培育結果 |
| 因子評分 | 種馬因子評分與培育四選一推荐 |
| 新增資料 | 用搜尋或截圖（OCR）把還沒入庫的馬娘／支援卡補進來 |

![配卡百科](docs/screenshots/deck.png)

![自有馬娘庫](docs/screenshots/horses.png)

![支援卡庫總覽](docs/screenshots/supports.png)

![種馬配型庫](docs/screenshots/inherit.png)

## 環境需求

- Windows 10／11
- Python 3.10 或更新版本（請從 python.org 安裝，安裝時勾選「Add Python to PATH」）
- Python 套件：`Pillow`、`numpy`（因子 OCR 會用到 numpy；若不用 OCR，其餘頁面只需要 Pillow）
- 瀏覽器：Chrome／Edge 等現代瀏覽器
- 首次更新需要網路連線，能存取 `gametora.com` 與 GitHub

本專案**不附帶 Python 執行環境**，請使用你電腦上安裝的 Python。安裝套件：

```bat
python -m pip install -r requirements.txt
```

## 快速開始

1. 解壓完整包到任意資料夾（路徑可以有空格，但請避免放到系統保護目錄）。
2. 安裝 Python 與套件（見上方）。
3. 雙擊 **`首次运行更新资料.bat`**。
   - 會下載 GameTora 台服總庫資料、台服角色頭像、支援卡封面，產生縮圖與所有頁面。
   - 命令視窗會顯示下載與建置進度；第一次需要幾分鐘，依網路速度而定。
   - 已下載的檔案會自動跳過，中斷後可以重新執行。
   - 這一步**不會覆蓋**你的個人資料（`馬娘庫.json`、`支援卡庫.json`、`父母庫.json`、`種馬評級.json`、`我的方案存檔.json`）。
4. 雙擊 **`启动.bat`**，Windows 會在工作列背景啟動本地服務並開啟瀏覽器：`http://127.0.0.1:8472/`。
5. 想更新總庫資料時，再執行一次 `首次运行更新资料.bat` 即可；個人資料和配卡方案不會被清掉。

> 若下載失敗：請確認網路可連到 `gametora.com`（部分網路環境需要開啟系統代理），然後重新執行 `首次运行更新资料.bat`。已下載的資料會跳過。

### 關於資料與圖片

- **不預置遊戲總庫與遊戲圖片**：首次執行時由下載器向 GameTora 取得，存放於 `gametora_data/`、`uma_assets/`；這些執行期資料不進 Git。
- 角色頭像為 128×128 透明 PNG（`uma_assets/<card_id>.png`）；支援卡封面為 450×600 PNG（`uma_assets/supports/<id>.png`）；小尺寸顯示使用本地產生的 160×213 WebP 縮圖（`uma_assets/supports_t/`）。
- 少數 GameTora 尚無圖片的卡片會以 `icons/placeholder.png` 占位，不影響頁面操作。
- 遊戲資料與圖片版權屬原權利人；GameTora 非本專案服務，若上游改版或限制存取可能導致更新失敗，詳見 `THIRD_PARTY_NOTICES.md`。

### OCR（可選）

OCR 只支援 **Windows 內建 OCR + 繁體中文（台灣）語言包 `zh-Hant-TW`**。沒有安裝繁中語言包時，OCR 功能會提示不可用，但「新增資料」仍可用搜尋手動加入。安裝與排錯請看 [`docs/OCR.md`](docs/OCR.md)。

## 更新

- 首頁底部會顯示目前版本（來源：`VERSION`），點「檢查更新」會查詢 GitHub Releases 最新版本。
- 發現新版本時，只會**提示並開啟 Release 頁面**，由你自己下載完整包 `umamusume-tool-<版本>.zip`；不會自動下載、不會自動覆蓋、也沒有離線包匯入。
- 手動更新方式：解壓新完整包到新資料夾，並把舊資料夾的個人 JSON（`馬娘庫.json`、`支援卡庫.json`、`父母庫.json`、`種馬評級.json`、`我的方案存檔.json`）複製過去，再重新執行一次 `首次运行更新资料.bat`。
- 更新內容請看 GitHub 的 Release 與 Commit 紀錄（本工具不提供更新紀錄頁面）。

## 同步／記憶體接口說明

本公版只保留同步接口空殼（`/api/mem/*`），不包含任何記憶體讀取工具、實作、路徑或服務，也不支援自動讀取遊戲資料。沒有配置讀取器時，所有 `/api/mem/*` 端點固定回傳：

```json
{"ok": false, "configured": false, "error": "未配置讀取器"}
```

請改用頁面上的手動新增／編輯功能。

## 資料夾結構

```text
umamusume-tool/
├─ 启动.bat                    # 日常啟動本地服務並開瀏覽器
├─ 首次运行更新资料.bat         # 首次／更新：抓總庫、抓圖、產生縮圖與頁面、自檢
├─ VERSION                    # 版本單一來源
├─ _serve.py                  # 本地 HTTP 服務（靜態頁 + /api/*）
├─ _build_steps.py            # 頁面建置流水線
├─ _update_check.py           # 檢查 GitHub Releases 新版本
├─ _gen_*.py                  # 各頁面與資料生成器
├─ _gen_thumbs.py             # 產生 160×213 WebP 縮圖
├─ _ocr.ps1 / _ocr2.ps1       # Windows 繁中 OCR（zh-Hant-TW）
├─ _ocr_check.py / _ocr_check.ps1
├─ _selfcheck.py              # 自檢（資料、圖片、頁面、API、敏感殘留）
├─ index.html                 # 入口頁（由 _gen_index.py 注入入口與更新按鈕）
├─ 支援卡庫總覽_模板.html       # 支援卡總覽頁面模板
├─ umalib/                    # 共用模組、北向 API 契約、南向適配器
├─ gametora_data/             # 總庫下載、彙整與相性生成；隨包附靜態輔助資料
├─ theme_assets/ assets/ icons/  # 介面素材與 UI 圖示
├─ docs/                      # API、OCR 與截圖文件
├─ requirements.txt
├─ LICENSE                    # MIT
└─ THIRD_PARTY_NOTICES.md
```

執行後才會產生（不進 Git）：`gametora_data/_data/`、`gametora_data/raw/`、`gametora_data/characters.json`、`supports.json`、`skills.json`、`相性關係.json`、`uma_assets/`、各頁面 HTML、`_build.log`、`backup/`。

## 介面文件

- 北向 API（本地 HTTP `/api/*`，契約 v1）與南向適配器： [`docs/API.md`](docs/API.md)
- OCR 部署說明： [`docs/OCR.md`](docs/OCR.md)

## 常見問題

- **雙擊 bat 閃退或說找不到 Python**：確認已安裝 Python 3.10+，並在命令提示字元輸入 `python --version` 可看到版本；重新安裝時勾選 Add Python to PATH。
- **首次更新很慢或中途失敗**：這是下載遊戲總庫與圖片的正常時間；直接重新執行 `首次运行更新资料.bat`，已完成的檔案會跳過。
- **頁面圖片破圖**：先確認已完整跑完 `首次运行更新资料.bat`；也可執行 `python _selfcheck.py` 查看缺少哪些檔案。
- **OCR 按鈕沒反應／提示不可用**：安裝 Windows 繁體中文（台灣）OCR 語言包，見 [`docs/OCR.md`](docs/OCR.md)；手動搜尋新增仍可使用。
- **首頁「檢查更新」失敗**：本工具直接連 GitHub API；若你的網路需要代理，請設定系統代理或稍後再試。

## 授權與聲明

本專案程式碼以 **MIT License** 釋出，見 [`LICENSE`](LICENSE)。第三人元件與資料來源見 [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)。本專案與 Cygames、馬娘 Pretty Derby 官方及 GameTora 均無關聯。
