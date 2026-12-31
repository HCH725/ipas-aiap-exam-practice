# AGENTS.md — 給接手 AI agent 的 repo 地圖與守則

本 repo 收藏 iPAS AI 應用規劃師（AIAP）初級／中級考古題練習空間的規格、題庫資料、查證文件與解析腳本，並附可部署的最小靜態網站。原練習空間程式碼無法匯出，本 repo 是「規格＋資料＋腳本」收藏，憑此可重建等同功能的練習工具。

動手前先讀：[README.md](README.md)（規格與資料模型）、[DEPLOYMENT.md](DEPLOYMENT.md)（部署步驟與資料契約）、[docs/auto-update.md](docs/auto-update.md)（自動檢查新考古題機制）。本 repo 為長期維護專案，不綁定特定年度梯次；報名期程一律指向官方（https://www.ipas.org.tw 、報名 https://ipd.nat.gov.tw/ipas/certification/AIAP/exam-registration 、最新消息 https://ipd.nat.gov.tw/ipas/certification/AIAP/news ），不要把逐年期程表寫回文件。

## Repo 地圖

| 路徑 | 用途 |
|---|---|
| `README.md` | 專案目的、證照背景、題庫對帳表、空間功能規格、資料模型、重建步驟、已知缺口、著作權聲明 |
| `AGENTS.md` | 本檔：地圖、守則、更新流程 |
| `DEPLOYMENT.md` | 部署到網站的完整步驟（GitHub Pages 為主，含資料契約與驗收清單） |
| `data/questions-full.json` | **題庫正本**：1,244 題（初級 639、中級 605），所有前端與統計以此為準 |
| `docs/` | 查證與建置過程文件：`official-info.md` 官方資訊、`inventory.md` 題庫盤點對帳、`report.md`／`report-full.md` 全題庫報告、`report-initial.md` 初期 203 題歷史規格、`*-recon.md` 各批擷取紀錄、`search-*.md` 中級樣題尋回紀錄、`sources-*.md` 來源查證 |
| `scripts/` | 官方 PDF 解析與合併腳本（個人使用，存檔性質，依賴工作目錄佈局，見各檔頭） |
| `sources/official-links.md` | 官方 PDF 下載連結清單（28 份：歷屆 19＋指引 5＋樣題 2＋勘誤表 2） |
| `site/` | 可直接部署的最小靜態網站（`index.html`／`style.css`／`app.js`，vanilla，無 build step） |
| `docs/pages-workflow.yml` | GitHub Pages 部署 workflow 範本（啟用時複製到 `.github/workflows/pages.yml`；push main 觸發，部署時複製題庫進 `site/data/`） |
| `docs/auto-update.md` | 自動檢查新考古題機制說明（檢查來源、比對、合併驗證流程；排程：Actions 每月檢查範本＋維護者 Muse Hook「ipas-question-bank-watch」每日 poll 官方頁、新 PDF 才喚醒 agent） |
| `docs/auto-update-workflow.yml` | GitHub Actions 每月檢查新題 workflow 範本（已複製到 `.github/workflows/auto-update.yml` 並啟用；只檢查與開 issue，不改題庫正本） |
| `scripts/fetch_new_questions.py` | 官方新試題檢查／下載腳本（`--check` 只檢查不下載；新檔下載至 `work/`） |
| `.gitignore` | 排除官方 PDF、`raw-*/`、`work/`、中間檔與 `site/data/` 題庫副本 |

## 正本與原則

- 題庫正本只有一份：`data/questions-full.json`。`site/data/questions-full.json` 是部署時複製的副本，已被 `.gitignore` 排除，**不要**把副本入庫、不要在副本上改題。
- 題數基準：總計 1,244＝初級 639（歷屆 500＋指引範例 69＋樣題 70）＋中級 605（歷屆 450＋指引範例 110＋樣題 45）；樣題 24 題與指引重疊（`duplicate_of` 非空），淨題幹 1,220。任何更新後都要重新對帳並同步 README 對帳表。
- 答案與選項順序依官方公告；解析指引題為官方摘要、其餘自寫。欄位定義見 README 第 5 節，部署契約見 DEPLOYMENT.md 第 4 節。

## 不可做的事

1. **不改題庫答案**：不得因答案分布、個人見解或第三方題庫而更動 `answer_index` 或選項順序；只有官方公告／官方勘誤表可作為更正依據，且須在該題註記出處（比照現有勘誤註記方式）。
2. **不刪 duplicate 標記**：`duplicate_of`／`dup_count` 是重疊對帳的一部分；不得刪除重疊題或標記來「湊淨題數」。模擬考組卷排除重疊題即可。
3. **不把官方 PDF 加入庫**：官方 PDF、擷取文字（raw txt）、中間 JSON（`*-all.json` 等）一律不進版控（`.gitignore` 已排除）；只收錄下載連結清單 `sources/official-links.md`。
4. **著作權聲明不可移除**：README 第 10 節與網站頁尾的著作權／個人練習聲明必須保留；不宣稱題庫自有授權、不以 MIT 等開放授權涵蓋題庫；權利人要求時配合下架。
5. **不收第三方題目**：只收官方公開試題／指引範例／樣題；官方未釋出的梯次（114 年初級 1–3 梯、中級 1 梯）不得以第三方鏡像補題。
6. **不寫入個人資訊**：repo 為公開收藏，不得寫入任何個人報考計畫、姓名、帳號、密碼、token 或本機絕對路徑。
7. **不擅自啟用部署**：是否啟用 GitHub Pages 或部署到其他平台，由 repo owner 決定；agent 只準備 workflow 與文件，不宣稱已上線。

## 更新題庫流程（新梯次併入）

1. **查官方公告**：先跑 `python3 scripts/fetch_new_questions.py --check` 自動比對官方學習資源與已收錄清單（機制見 [docs/auto-update.md](docs/auto-update.md)）；有新梯次時再到 iPAS 學習資源頁（https://ipd.nat.gov.tw/ipas/certification/AIAP/learning-resources ）人工確認，記錄檔名與官方直連；同步更新 `sources/official-links.md`。自動檢查只負責發現新檔，**不得全自動寫入題庫正本**，合併前必須完成下列答案驗證與題數對帳。
2. **下載到工作目錄**：PDF 放 `work/` 對應 `raw-*/` 目錄（不進版控），並在該目錄 `meta.json` 記錄檔名與 URL。
3. **解析**：初級歷屆用 `scripts/parse_beginner.py`＋`scripts/build_beginner.py`；指引範例用 `scripts/parse_guides.py`；樣題用 `scripts/parse_samples.py` 並合併 `scripts/merge_samples_into_full.py`；中級歷屆依 `docs/intermediate-recon.md` 方法擷取。腳本路徑約定見各檔頭（`IPAS_WORKDIR` 或 repo 下 `work/`）。
4. **答案對齊**：逐份核對題數（歷屆每份 50 題）、答案依官方答案欄；查有無官方勘誤／答案更正公告，有則套用並註記。
5. **解析補齊**：新題逐題寫 `explanation`，不得留空；附圖題標 `has_image` 與 `image_note`（轉錄或指引回官方 PDF 頁碼題號）。
6. **去重對帳**：與既有題庫題幹正規化比對，重疊者標 `duplicate_of` 保留；更新總數、初／中級與各來源小計、淨題幹數。
7. **驗證**：`data/questions-full.json` 可解析；每題 `options` 恰 4 個、`answer_index` 0–3、`id` 唯一、`source_url` 為官方連結；抽查數題回官方 PDF 核對題幹／選項／答案。
8. **同步文件**：更新 README 對帳表與已知缺口、`docs/inventory.md` 盤點與 `sources/official-links.md` 清單（新檔入清單後，自動檢查才不會重複通報）；網站統計由題庫自動計算，不需改程式（篩選選項亦動態產生）。
9. **部署**：push 到 `main` 觸發 Pages workflow（若 owner 已啟用），依 DEPLOYMENT.md 第 5 節驗收清單逐項檢查。

## 部署入口

部署步驟、替代平台（Cloudflare Pages／Vercel／Netlify）、資料契約（欄位、duplicate 處理、組卷規則、localStorage schema）與驗收清單，全部見 [DEPLOYMENT.md](DEPLOYMENT.md)。摘要：GitHub Pages 選 Source = GitHub Actions，push `main` 即部署 `site/`＋題庫副本；本機預覽須先複製題庫到 `site/data/` 再起 http server。
