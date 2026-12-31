# 部署說明（給未來接手的 AI agent 照做）

本文件說明如何把本 repo 的練習網站部署上線。**推薦路徑是 GitHub Pages 靜態部署**：題庫是靜態 JSON、練習進度存在瀏覽器 `localStorage`，不需要後端、不需要資料庫、不需要 build step。

> **目前線上版本**：<https://links.vicchong1983.trade/works/ipas-aiap/>，由作品集站（`vicchong1983-links` 的 `works/ipas-aiap/`）部署；`site/` 已含作品集回連（頁首「Victor 名片」按鈕、頁尾作品集與名片連結）。

先讀 [AGENTS.md](AGENTS.md) 了解 repo 地圖與不可做的事；題庫規格與資料模型見 [README.md](README.md)。

## 0. 部署物是什麼

- `site/`：vanilla HTML/CSS/JS 最小靜態網站（`index.html`、`style.css`、`app.js`），無框架、無 build step。
- `site/app.js` 以相對路徑 `fetch("data/questions-full.json")` 載入題庫。
- 題庫正本在 repo 的 `data/questions-full.json`（約 2 MB，1,244 題）。**不要把題庫複製一份進 `site/` 入庫**（`.gitignore` 已排除 `site/data/`）；部署時由 workflow／部署指令把正本複製到 `site/data/questions-full.json`。
- 是否啟用部署、部署到哪個帳號／網域，由 repo owner 決定；本文件只寫步驟，不代表已上線。

## 1. 推薦路徑：GitHub Pages（GitHub Actions）

repo 附 workflow 範本 `docs/pages-workflow.yml`（因 GitHub App 推送 workflow 檔需要額外的 workflows 權限，範本先放在 `docs/`；啟用部署時把它複製到 `.github/workflows/pages.yml`，見 1.1 步驟 2），內容要點：

- 觸發：push 到 `main`，或手動 `workflow_dispatch`。
- 權限：`contents: read`、`pages: write`、`id-token: write`。
- `concurrency: group: pages, cancel-in-progress: false`（避免同時部署互相覆蓋）。
- 步驟：checkout → `mkdir -p site/data && cp data/questions-full.json site/data/` → `actions/configure-pages` → `actions/upload-pages-artifact`（path: `site`）→ `actions/deploy-pages`。

### 1.1 啟用步驟（repo owner 操作一次）

1. 把本 repo push 到 GitHub（public 或 private 皆可，Pages 可用性依 GitHub 方案）。
2. 把 workflow 範本就位：`mkdir -p .github/workflows && cp docs/pages-workflow.yml .github/workflows/pages.yml` 後 commit＋push（執行者需有 workflows 權限；repo owner 本人操作不受限）。
3. 進 repo **Settings → Pages**。
4. **Build and deployment → Source** 選 **GitHub Actions**（不要選 "Deploy from a branch"，否則會直接發布分支內容、題庫複製步驟不會執行，網站會載不到 JSON）。
5. push 一次到 `main`（或到 **Actions** 分頁手動 Run workflow「Deploy site to GitHub Pages」）。
6. 等 workflow 綠燈；在 workflow run 頁或 Settings → Pages 取得部署 URL（形如 `https://<owner>.github.io/<repo>/`），開啟驗證（見第 5 節驗收清單）。

### 1.2 本機預覽（部署前先驗證）

```bash
# 在 repo 根目錄執行；site/data/ 已被 .gitignore 排除，不會誤入庫
mkdir -p site/data
cp data/questions-full.json site/data/questions-full.json
python3 -m http.server 8000 --directory site
# 開 http://localhost:8000/ ，確認首頁統計顯示 1,244 題
```

不要用 `file://` 直接開 `site/index.html`：瀏覽器會擋 `fetch` 本機檔案，題庫載入會失敗——這是瀏覽器限制，不是程式錯誤，務必用 http server 預覽。

### 1.3 常見失敗排查

| 症狀 | 可能原因與處理 |
|---|---|
| 網站 404 | Pages 尚未啟用，或 Source 沒選 GitHub Actions；或 workflow 還沒跑完／失敗。先看 Actions 分頁 run 狀態與 Settings → Pages 的 URL。專案站台 URL 含 repo 名稱路徑（`/<repo>/`），不要只開根網域。 |
| 首頁顯示「載入失敗：HTTP 404」 | `site/data/questions-full.json` 沒被複製進部署物。確認 workflow 的 copy 步驟有執行、upload-pages-artifact 的 path 是 `site`；本機預覽則確認已手動複製（1.2）。 |
| JSON fetch 路徑錯誤 | `app.js` 用相對路徑 `data/questions-full.json`，相對於頁面 URL。在子路徑部署（GitHub Pages 專案站台）可正常運作；**不要改成絕對路徑 `/data/...`**，那會在子路徑下 404。若把網站搬到其他目錄結構，維持「頁面同層有 `data/questions-full.json`」即可。 |
| 更新後看到舊題庫／舊版面 | 瀏覽器快取。GitHub Pages 有 CDN 快取，部署後等幾分鐘再硬重新整理（Ctrl/Cmd+Shift+R）；驗證時可用無痕視窗。題庫 JSON 約 2 MB，首次載入需數秒屬正常。 |
| workflow 權限錯誤（403） | 確認 workflow 的 `permissions` 含 `pages: write` 與 `id-token: write`；組織 repo 另檢查組織層級 Actions／Pages 政策是否允許。 |
| 模擬考計時／進度不見 | 進度存在該瀏覽器該網域的 `localStorage`；換裝置、換瀏覽器、清快取資料、或部署網域改變，進度都不會跟著走（見第 3 節何時需要後端）。 |

## 2. 替代路徑：Cloudflare Pages／Vercel／Netlify

三者都是靜態託管，設定原則相同：**無 build step、發布目錄為 `site/`、部署前把題庫複製進 `site/data/`**。

| 平台 | Build command | Output／Publish directory | 備註 |
|---|---|---|---|
| Cloudflare Pages | `mkdir -p site/data && cp data/questions-full.json site/data/` | `site` | 連接 Git repo 後在 Pages 專案設定填入；或用 Wrangler 直接上傳先複製好的 `site/` |
| Vercel | 同上（Build Command 欄位） | `site`（Output Directory） | Framework Preset 選 Other；不要讓它偵測成其他框架 |
| Netlify | 同上（Build command） | `site`（Publish directory） | 亦可寫 `netlify.toml`：`[build] command = "mkdir -p site/data && cp data/questions-full.json site/data/"`、`publish = "site"` |

注意：

- 若平台以「拖放資料夾」方式部署，須先在本機執行複製指令，再上傳整個 `site/`。
- 自訂網域、HTTPS 憑證由各平台處理，與本 repo 無關。
- 無論哪個平台，最終發布物結構都必須是：`index.html`、`style.css`、`app.js`、`data/questions-full.json`。

## 3. 何時才需要 fullstack

目前架構（靜態站＋localStorage）適用：單人練習、進度只存在自己的瀏覽器、不需帳號。出現以下需求才考慮後端：

- **跨裝置同步**進度／錯題／模擬考歷史（手機與電腦共用）。
- **帳號系統**、多人使用、班級／老師查看學員成績。
- 題庫需要**存取控制**（例如只給特定人看）——注意著作權聲明（README 第 10 節），加存取控制不改變權利歸屬。

架構選項（由輕到重）：

1. **BaaS**：Supabase／Firebase 等託管後端，前端仍靜態部署，只把 localStorage 換成 API 讀寫；需設計使用者資料表與 Row Level Security。
2. **Serverless functions**：Cloudflare Workers／Vercel Functions＋KV/D1/外部 DB，適合輕量同步 API。
3. **自架後端**：Node/Python API＋PostgreSQL，維護成本最高，非必要不採。

不論哪種，題庫正本仍以 `data/questions-full.json` 為準，後端只存使用者進度，不要把題庫改存資料庫後又與正本分叉。

## 4. 資料契約（前端必須遵守）

### 4.1 題庫檔案

- 路徑：正本 `data/questions-full.json`；部署物內為 `site/data/questions-full.json`，前端 fetch 相對路徑 `data/questions-full.json`。
- 內容：JSON 陣列，**1,244 題**（初級 639、中級 605）。欄位定義見 README 第 5 節，重點：
  - `id` 唯一；`level` 為 `初級`／`中級`；`subject` 五種科目名；`source_type` 三種來源；`batch` 梯次字串（初／中級格式不同，勿假設統一）。
  - `options` 恰 4 個；`answer_index` 0–3 對應 A–D；`explanation` 無空值。
  - `source_url` 為官方 PDF 直連，每題顯示出處時應附上。
  - `has_image=true`（71 題）顯示附圖標示與 `image_note`；其中 6 題圖表判讀須引導使用者回官方 PDF 對照。
  - 題幹含程式碼與換行，呈現時保留換行（`white-space: pre-wrap`）、程式碼等寬字體。

### 4.2 duplicate_of 處理

- 115 題考試樣題帶 `duplicate_of`（string[]）與 `dup_count`；其中 **24 題非空**，表示與學習指引範例題完全重疊（淨題幹 1,220）。
- 練習模式可顯示全部 1,244 題，但應標示重疊題。
- **模擬考組卷必須排除 `duplicate_of` 非空的題目**，避免同一題幹在同一卷重複出現。`site/app.js` 的 `buildMockPaper` 已如此實作。

### 4.3 模擬考組卷規則

| 級等 | 組卷 | 時間 | 合格判定 |
|---|---|---|---|
| 初級 | 科目1 人工智慧基礎概論 50 題＋科目2 生成式AI應用與規劃 50 題，自全題庫（排除 duplicate）隨機抽取 | 75 分鐘／科（合計 150 分鐘） | 兩科平均 ≥70 且每科 ≥60 |
| 中級 | 科目1 人工智慧技術應用與規劃 50 題（必考）＋科目2 大數據處理分析與應用或科目3 機器學習技術與應用 50 題（擇一） | 90 分鐘／科（合計 180 分鐘） | 兩科各 ≥70（無平均制） |

- 每科成績 = 答對題數／50 × 100（四捨五入整數）。
- 計時到期自動交卷；交卷顯示各科成績、合格與否、逐題檢討（對錯＋解析）。
- 未作答題目計入錯題清單。

### 4.4 篩選維度

練習模式篩選：**級等**（初級／中級）→ **科目**、**來源類型**（官方歷屆試題／官方學習指引範例題／官方考試樣題）、**梯次**（`batch` 原值）。選項應由題庫實際值動態產生，不要寫死梯次清單（新梯次併入後自動出現）。

### 4.5 localStorage schema（與 site/app.js 實際實作一致）

| Key | 結構 | 用途 |
|---|---|---|
| `ipas.progress.v1` | `{ answered: { [id]: { choice, correct, at } } }` | 每題最近一次作答（choice 0–3，未作答交卷為 -1；at 為 ISO 時間） |
| `ipas.wrong.v1` | `{ [id]: { count, lastAt, level, subject } }` | 錯題清單；練習／模擬考答錯累加 count，錯題重練答對即移除 |
| `ipas.mockHistory.v1` | `[ { at, level, subjects: [{subject, score, correct, total}], passed } ]` | 模擬考歷史成績 |
| `ipas.state.v1` | `{ level, subject, source, batch, order }` | 練習篩選狀態（order 為 `seq`／`random`） |

改版 schema 時換版號（`.v2`）並寫遷移，不要直接改結構讓舊進度壞掉。舊版 203 題進度遷移用題庫的 `legacy_id` 對照新 `id`。

## 5. 驗收清單（部署後逐項檢查）

- [ ] 開啟部署 URL，首頁統計顯示「題庫共 1244 題（初級 639、中級 605；…淨題幹 1220）」，無載入失敗訊息。
- [ ] 直接開啟 `<部署URL>data/questions-full.json` 可取得 JSON（非 404）。
- [ ] 初級／中級切換正常；科目、來源、梯次篩選選項與題數變化正確。
- [ ] 練習作答一題：立即顯示對錯、正解與解析；來源連結可開官方 PDF；上一題／下一題正常。
- [ ] 答錯一題後，錯題清單出現該題；重練答對後自清單移除；重新整理頁面後進度與錯題仍在。
- [ ] 模擬考（初級）：組卷兩科各 50 題、計時 150 分鐘；交卷後各科成績與合格判定（平均 70 且每科 ≥60）正確，逐題檢討可見。
- [ ] 模擬考（中級）：可選科目2 或科目3；兩科各 50 題、計時 180 分鐘；合格判定為兩科各 70。
- [ ] 手機版面（或瀏覽器裝置模擬）：單欄、按鈕好按、無水平溢出，選項與解析可讀。
- [ ] 附圖題（中級）顯示附圖標示與 image_note；程式碼題換行保留。

## 6. 更新部署

- 題庫或網站更新後 push 到 `main`，GitHub Pages workflow 會自動重新部署；其他平台同理觸發。
- 更新題庫的流程（新梯次抓取、對帳、併入、驗證）見 AGENTS.md；**不要直接改部署物裡的 JSON**，一律改 repo 正本 `data/questions-full.json` 後重新部署。
