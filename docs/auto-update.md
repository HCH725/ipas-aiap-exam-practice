# 自動檢查新考古題機制

本 repo 是長期維護的 iPAS AI 應用規劃師（AIAP）考古題練習收藏。官方每梯次考試後會在學習資源頁公告歷屆試題 PDF；本機制負責**自動發現新試題**，讓題庫能持續擴充，不必靠人記得回官方網站查看。

設計原則：**自動化只到「發現＋通知＋下載」為止，不全自動寫入題庫正本。**新題併入 `data/questions-full.json` 前，必須由人工或 agent 逐份驗證答案與題數對帳（見第 3 節），避免官方檔案異動、解析錯誤或答案更正未套用就直接污染正本。

## 1. 檢查來源與比對方式

檢查腳本：[`scripts/fetch_new_questions.py`](../scripts/fetch_new_questions.py)（Python 標準函式庫，無第三方相依）。

檢查來源（依序嘗試）：

1. **官方 resource API（主要）**：`GET https://www.ipas.org.tw/api/proxy/api/certification/AIAP/resource`
   回傳 `data.resource` 下的 `pasts`（歷屆試題）、`guides`（學習指引）、`samples`（考試樣題）等分類清單，涵蓋所有年度。端點結構查證紀錄見 [`search-official-api.md`](search-official-api.md)。
2. **官方學習資源頁 HTML（備援）**：https://ipd.nat.gov.tw/ipas/certification/AIAP/learning-resources
   API 無法取得時改解析頁面中的 PDF 連結。頁面可能只暴露預設年度，清單不完整，報告會明確標示為備援來源；已知檔案未出現僅作警告，不判定下架。

比對方式：

- 已收錄清單以 [`sources/official-links.md`](../sources/official-links.md) 為準（目前 28 份：歷屆 19＋學習指引 5＋考試樣題 2＋勘誤表 2）。新檔完成合併後必須把官方直連補進該清單，下次檢查才不會重複通報。
- 檔名正規化後比對：去除上傳時間戳後綴（`_YYYYMMDDHHMMSS`）、`(當次試題公告…日期…)` 標註與空白，使官方頁面顯示名與直連檔名能對齊；API 檔案物件中的 `name` 只當顯示名稱，不當下載連結（114 系列顯示名與 URL 檔名不同，若把 name 當 URL 會誤報新檔）。
- 官方清單中不在已收錄清單內的檔案即為「新檔案」；其中 `pasts` 分類為新梯次歷屆試題，是主要關注對象，指引／樣題異動亦會列出。
- 主要來源完整取得時，另外列出「已收錄但官方清單未出現」的檔案（可能下架），提醒人工確認，不自動刪除題庫內容。
- **網路或解析失敗一律明確報錯並以離開碼 1 結束，絕不假裝「沒有新題」。**

用法：

```bash
python3 scripts/fetch_new_questions.py --check     # 只檢查不下載（dry-run）
python3 scripts/fetch_new_questions.py             # 檢查並下載新歷屆試題至 work/new-questions/
python3 scripts/fetch_new_questions.py --check --json report.json --report report.md
```

下載的新 PDF 放在 `work/new-questions/`（`work/` 已列入 `.gitignore`，官方 PDF 不進版控），下載時驗證 PDF 檔頭並在報告記錄 bytes 與 sha256；已存在的同名檔略過不覆蓋。

## 2. 排程方式（兩種，可並行）

### (a) GitHub Actions 排程（已啟用）

實際 workflow：[`.github/workflows/auto-update.yml`](../.github/workflows/auto-update.yml)（由範本 [`auto-update-workflow.yml`](auto-update-workflow.yml) 複製）。每月 1 日（UTC 01:00，台北時間 09:00）自動執行，也可在 Actions 分頁手動觸發。workflow 只做檢查：

- 執行 `fetch_new_questions.py --check` 產出 JSON＋Markdown 報告並上傳為 artifact；
- 發現新檔案時開（或更新既有）一張 issue 通知維護者，附報告內容；
- **不下載 PDF、不解析、不改題庫正本**，合併仍走第 3 節人工／agent 流程。

注意：GitHub 排程只在預設分支生效、可能延遲執行；repo 長期無活動時排程可能被 GitHub 自動停用，維護者應偶爾確認 Actions 狀態。

### (b) Muse Hook 每日監看（維護者本機 agent 環境）

維護者使用 Muse 個人助理時，已建立並啟用 hook「ipas-question-bank-watch」：

- **每日輕量 poll** 官方學習資源頁 https://ipd.nat.gov.tw/ipas/certification/AIAP/learning-resources 的 PDF 連結清單（baseline 26 份，與題庫 `source_url` 對應的官方來源檔一致；勘誤表 2 份不在頁面清單內，由合併流程另行查核）；
- poll 本身是輕量腳本檢查，**不喚醒 agent、不消耗 agent 額度**；無變化時保持 silent；
- 只有出現 baseline 之外的新 PDF 時才喚醒 agent，由 agent 依第 3 節流程下載、解析、驗證、合併，並同步更新練習空間與本 repo；
- dry-run 與 live run 皆已驗證 silent 行為正確（無新檔不打擾）。

Hook 定義屬於維護者的 Muse 環境設定，不隨 repo 發布；其他維護者可改用 (a) GitHub Actions，或以相同邏輯（每日 poll 官方頁 PDF 清單、與 baseline 比對、新檔才通知）在自己的排程／監看工具重建。兩種方式可並行，(a) 保證 repo 本身有公開的檢查紀錄，(b) 讓維護者第一時間收到並處理新題。

目前維護者的 Hermes 環境另設每週一 09:35 的 no_agent cron：呼叫 `fetch_new_questions.py`（含下載新歷屆 PDF 至 `work/new-questions/`），有新檔才輸出通知、無新檔靜默；連續失敗 3 次才警示。

## 3. 新題進來後的合併流程（人工／agent 驗證，不可跳步）

1. **確認與下載**：到官方學習資源頁人工確認新梯次試題已公告，記錄檔名與官方直連；PDF 下載至 `work/` 對應 `raw-*/` 目錄（或用腳本下載至 `work/new-questions/` 後歸位），不進版控。
2. **解析**：初級歷屆用 `scripts/parse_beginner.py`＋`scripts/build_beginner.py`；學習指引範例用 `scripts/parse_guides.py`；考試樣題用 `scripts/parse_samples.py`＋`scripts/merge_samples_into_full.py`；中級歷屆依 [`intermediate-recon.md`](intermediate-recon.md) 方法擷取。腳本路徑約定（`IPAS_WORKDIR` 或 repo 下 `work/`）見各檔頭。
3. **答案驗證**：逐份核對題數（歷屆每份 50 題）、答案逐題依官方答案欄對齊；查官方最新消息有無勘誤／答案更正公告，有則套用並在該題註記出處。答案與選項順序不得自行更動。
4. **解析補齊**：新題逐題寫 `explanation`，不得留空；附圖／程式碼題標 `has_image` 與 `image_note`（轉錄併入題幹，或指引回官方 PDF 頁碼題號）。
5. **去重對帳**：與既有題庫題幹正規化比對，重疊者標 `duplicate_of` 保留不刪；重新計算總數、初／中級與各來源小計、淨題幹數。
6. **正本驗證**：`data/questions-full.json` 可解析；每題 `options` 恰 4 個、`answer_index` 0–3、`id` 唯一、`source_url` 為官方連結；抽查數題回官方 PDF 核對題幹／選項／答案。
7. **同步文件**：更新 README 第 3 節對帳表與已知缺口、[`inventory.md`](inventory.md) 盤點、[`sources/official-links.md`](../sources/official-links.md) 清單（新檔入清單，自動檢查與 Hook baseline 同步更新）；網站統計與篩選選項由題庫自動產生，不需改程式。
8. **部署（如已啟用）**：push 到 `main` 觸發 Pages workflow，依 [`DEPLOYMENT.md`](../DEPLOYMENT.md) 驗收清單檢查。是否啟用部署由 repo owner 決定。

完整守則（不改答案、不刪 duplicate 標記、不收第三方題目等）見 [`AGENTS.md`](../AGENTS.md)。
