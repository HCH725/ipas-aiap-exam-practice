# iPAS AIAP 中級考試樣題：網路存檔路查證（2026-12-30）

## 結論：找到官方原檔（經 Wayback 快照取得官方直連，檔案仍在官方伺服器）

- 目標檔：`iPAS AI應用規劃師中級能力鑑定-考試樣題(114年9月版) _v2_20251222174110.pdf`
  （注意：檔名在 `_v2` 前有一個空格；上一輪檔名變體直連未含時間戳後綴，故 404。）
- 官方直連（percent-encoded）：
  https://www.ipas.org.tw/api/proxy/uploads/certification_resource/bf93f438f7be48d295c1b40a34d79f3d/iPAS%20AI%E6%87%89%E7%94%A8%E8%A6%8F%E5%8A%83%E5%B8%AB%E4%B8%AD%E7%B4%9A%E8%83%BD%E5%8A%9B%E9%91%91%E5%AE%9A-%E8%80%83%E8%A9%A6%E6%A8%A3%E9%A1%8C%28114%E5%B9%B49%E6%9C%88%E7%89%88%29%20_v2_20251222174110.pdf
- 官方直連（decoded）：
  `https://www.ipas.org.tw/api/proxy/uploads/certification_resource/bf93f438f7be48d295c1b40a34d79f3d/iPAS AI應用規劃師中級能力鑑定-考試樣題(114年9月版) _v2_20251222174110.pdf`
- 發現路徑：Wayback 對官方學習資源頁的快照
  https://web.archive.org/web/20260507165915id_/https://ipd.nat.gov.tw/ipas/certification/AIAP/learning-resources
  （快照時間 2026-05-07 16:59:15 UTC）頁面內嵌 payload 的 `samples` 陣列含兩筆：
  初級（level 1，`_20251226162246.pdf`，列示 698 KB、2025-12-26）與
  中級（level 2，標題「AI應用規劃師中級能力鑑定_考試樣題(114年9月版)」、
  檔名「iPAS AI應用規劃師中級能力鑑定-考試樣題(114年9月版) _v2.pdf」、
  列示 748 KB、2025-12-22，url 含時間戳後綴 `_20251222174110`）。
- 下載：2026-12-30 自官方網域 www.ipas.org.tw 直連下載，HTTP 200、
  Content-Type application/pdf、766,155 bytes（= 748.2 KiB，與快照列示 748 KB 相符）、
  Last-Modified `Mon, 22 Dec 2025 09:41:10 GMT`（= 台北時間 2025-12-22 17:41:10，
  與檔名時間戳後綴一致）。
- 存放：`raw-samples-candidate/iPAS AI應用規劃師中級能力鑑定-考試樣題(114年9月版) _v2_20251222174110.pdf`
  及同目錄 `meta.json`（來源與驗證紀錄）。
- sha256：`4f68a55eea07e613dbfd03884c251811bf5f83d59c27e29725b68b4cd1d8e2ce`
- 驗證標準：官方網域直連原檔，且 URL 由 Wayback 對官方頁面
  （ipd.nat.gov.tw）的快照保存，屬官方原檔，非第三方鏡像。
  PDF 本身在 Wayback 無快照（CDX 確切查詢回傳 `[]`），是靠快照保存的
  官方 URL 回官方伺服器取得，與初級樣題「下架但檔案仍在」情形相同。

## PDF 內容驗證（只記統計，不收題目全文於本檔）

- 頁數：10 頁（A4）；pdfinfo 顯示 Creator/Producer 為 Microsoft Word LTSC、
  CreationDate 2025-09-20，與初級樣題同日製作（初級同為 Word LTSC、2025-09-20）。
- 文件標題版式與初級樣題一致：首頁標題「iPAS AI 應用規劃師中級能力鑑定-考試樣題」
  ＋「(樣題範例非正式考題，僅供參考使用)」＋「114.09 版」；
  初級為同式標題（初級能力鑑定）＋同副標＋「114.09 版」。
- 逐科題數：科目一「人工智慧技術應用與規劃」15 題、
  科目二「大數據處理分析與應用」15 題、
  科目三「機器學習技術與應用」15 題，合計 **45 題**
  （(A)/(B)/(C)/(D) 選項標記各 45 組，逐科 (A) 標記各 15 組）。
- 官方答案：逐題附於「題號／答案／題目」三欄版式，45/45 有答案；
  答案分布 A 11、B 15、C 10、D 9。
  例外註記：科目三第 15 題在 PDF 文字層中題號欄為空白、僅答案欄有值
  （pdftotext -layout 與 pdftohtml -xml 座標皆然），解析時需以順序推定題號 15。
- 附圖：除每頁同一浮水印圖（812×340）外，另有 3 張非浮水印圖片，
  分別在第 2、7、10 頁（第 10 頁為科目三第 15 題的程式碼片段圖區），
  解析併入題庫時需處理附圖／程式碼圖題；初級樣題則無非浮水印圖片。

## 查過的管道與實際結果

### 1. Wayback CDX（web.archive.org/cdx/search/cdx，查詢間隔約 2 秒）
- `ipas.org.tw/api/proxy/uploads/certification_resource/bf93f438f7be48d295c1b40a34d79f3d/*`
  （collapse=urlkey）：18 個唯一 URL（歷屆試題、學習指引、勘誤表、封面圖），
  **無任何樣題 PDF**（初級樣題亦未被 Wayback 收錄）。
- `ipas.org.tw/api/proxy/uploads/certification_resource/*`（collapse=urlkey）：
  23 個唯一 URL（多出另一證照 f7ae889e… 的 5 個），無樣題。
  附 filter urlkey 含樣題 percent-encoding 的查詢回傳 0 筆。
- resource API：`www.ipas.org.tw/api/proxy/api/certification/AIAP/resource`
  CDX 回傳 `[]`（無快照）；`ipas.org.tw/api/proxy/api/certification/AIAP/*`
  前綴亦 0 筆。舊快照 JSON 這條路不存在，改由學習資源頁快照取得。
- `ipd.nat.gov.tw/ipas/certification/AIAP/learning-resources`：5 筆快照
  （20260320032921、20260320032929 text/x-component、**20260507165915**、
  20260813145547、20260923022350，皆 200）。
  逐一抓取 id_ 原始內容查樣題連結：
  - 2026-03-20 與 2026-09-23 快照為頁面殼（無 samples／無 PDF 連結）；
  - **2026-05-07 快照含完整 samples 陣列（初級＋中級），即本檔發現來源**；
  - 2026-08-13 快照 samples 已為 `[]`（與現行 API 一致），
    故下架時間介於 2026-05-07 與 2026-08-13 之間（以快照時間為界）。
- `ipd.nat.gov.tw/ipas/certification/AIAP/*`（collapse=urlkey）：22 個唯一 URL
  （downloads/exam-info/faq/news 等），learning-resources 僅上述一址。
  `ipd.nat.gov.tw/ipas/*` filter urlkey 含 learning：3 筆
  （AIAP learning-resources、一個 404 的截斷路徑、ISE learning-resources）。
- 舊版站台：`ipas.org.tw/*` filter urlkey 含 aiap（collapse=urlkey）68 個唯一 URL，
  多為舊站 `www.ipas.org.tw/AIAP/*.aspx`（AbilityIndex／AbilityDownloadList／
  AbilityNewsList 等，2025 年快照）；AbilityDownloadList.aspx 有 4 筆快照
  （2025-04-02、2025-05-20、2025-10-12、2025-11-19）。
  已由新站快照取得官方原檔，未再逐頁解析舊站快照內容。
- 中級樣題 PDF 確切 URL CDX：`[]`，Wayback 未收錄 PDF 本身。

### 2. Common Crawl index API（查詢端故障，結果不確定）
- `https://index.commoncrawl.org/collinfo.json` 正常（200，131 個索引，
  最新 CC-MAIN-2026-51）。
- 以 CC-MAIN-2026-51、CC-MAIN-2025-51、CC-MAIN-2025-47 三個索引查
  learning-resources、resource API、uploads 前綴三種 URL，
  查詢皆在 25 秒讀取逾時（TimeoutError），未取得任何列。
- 單查 CC-MAIN-2026-25 的 learning-resources（90 秒上限）：
  約 30.6 秒後回 HTTP 504 Gateway Time-out。
- 對照組同索引查 example.com 亦同樣約 30.6 秒 504，
  顯示當下為 Common Crawl index 查詢端整體故障，
  非目標 URL 特有現象；此管道結果不確定，不作「無擷取」結論。
  本次已由 Wayback 路徑取得官方原檔，未再重試 CC。

### 3. archive.today（archive.ph）
- `https://archive.ph/newest/https://ipd.nat.gov.tw/ipas/certification/AIAP/learning-resources`
  與 archive.today 同路徑：皆 HTTP 404。
- `https://archive.ph/newest/https://www.ipas.org.tw/api/proxy/api/certification/AIAP/resource`
  與 archive.today 同路徑：皆 HTTP 404。
- timemap 查詢（archive.ph/timemap/…）兩址皆 HTTP 404。
  即以 newest/timemap 路徑查無存檔（不宣稱絕對不存在）。

## 後續建議
- 將 candidate PDF 移入 `raw-samples/` 後重跑 parse_samples.py 併入 samples-all.json
  （samples-recon.md 已預留中級科目 1–3 與 S-M-Sx-Qnn id）；
  注意科目三 Q15 題號欄空白與第 2、7、10 頁附圖／程式碼圖的處理。
- 官方直連目前仍活著，但屬已下架檔案，建議以本次下載的 sha256 為準保存。
