# iPAS AIAP 中級考試樣題官方存檔搜尋——官方 API／站台結構路（2026-12-30）

目標：中級「iPAS AI應用規劃師中級能力鑑定-考試樣題(114年9月版) v2」官方 PDF。
結論：**未找到**。本輪對官方站台共 30 次請求（GET 21＋HEAD 9），無登入、
無掃描、無時間戳窮舉；有限猜測 8 次全 404 後即停。無檔案下載，
`raw-samples-candidate/` 未建立（無候選檔可放）。

## 1. 官方 API 結構探測

基底：`https://www.ipas.org.tw/api/proxy/api/certification/AIAP/resource`

- 現行回傳（200，11,601 bytes）：`data.resource` 下 guides 7、**samples 0**、
  pasts 4 組（檔案共 19 份：115 初 8＋115 中 6＋114 初 2＋114 中 3）、
  books 0、online_courses 0、external_links 2。全文不含「樣題」字樣。
- 年度／版本參數無效：`?year=114`、`?type=samples`、`?level=2` 三種回傳與
  無參數版逐位元組相同（sha256 前 12 碼同為 edc95a66faa8），參數被忽略，
  無法以參數取回舊清單。
- 相鄰端點：
  - `/certification/AIAP/info`：200，data 含 info／sessions／corporations／
    contact，不含「樣題」。
  - `/certification/AIAP/news`、`/certification/AIAP/downloads`：200 但回
    `{"success":false,"msg":"無效的頁面參數"}`，非有效端點。
  - `/certification/AIAP`、`/certification`：404（HTML 錯誤頁），無證照清單 API。
- 其他證照 resource（代碼取自官方首頁導覽連結）：ISE、AIOT、NZ、CV、CPM
  五個證照的 samples **全為空陣列**，全文皆不含「樣題」；即 samples 分類
  目前疑似全站下架／未啟用，無法由其他證照取得 samples 項目欄位範例。
  guides／pasts／books 項目欄位為 name／cover／url／level（pasts 為
  year／level／title／files[]），推測 samples 項目同型（未實證）。
- 檔案路徑規律：每證照一個固定 hash 目錄
  `uploads/certification_resource/<32 碼 hex>/`（AIAP 為
  bf93f438f7be48d295c1b40a34d79f3d，五個對照證照各有不同 hash），
  檔名為原檔名＋`_YYYYMMDDHHMMSS.pdf` 上傳時間戳後綴（五證照一致）；
  封面圖為 epoch 毫秒檔名 `.jpg`。中級樣題若曾上架，路徑應同 AIAP 目錄，
  唯一未知是檔名中的時間戳（及 v2 寫法）。

## 2. 上傳時間窗推斷（依現行清單時間戳）

- 2025-12-22：AIAP 中級學習指引 3 份＋初級勘誤表 10:18:19–10:19:07 上傳；
  初級學習指引 2 份 17:21:44、17:21:59 上傳（同批間隔約 15–17 秒）。
- 2025-12-26（疑似新站遷移日）：114 年歷屆 5 份 00:04:42–00:06:50 上傳
  （間隔 16–69 秒）；NZ 證照檔案同日 02:57 上傳；AIAP 指引封面圖同日
  14:59（epoch 毫秒換算，台北時間）產生；**初級樣題同日 16:22:46 上傳**
  （`_20251226162246`）。
- 推斷：中級樣題若與初級樣題同批上傳，時間戳可能在 2025-12-26 下午、
  初級樣題前後數分鐘內；但秒級時間戳無法由推斷鎖定，精確命中需掃描，
  本輪不做。

## 3. 有限猜測（HEAD，8 次，全 404）

基底目錄同上 AIAP hash 目錄；檔名基底取第三方列名
「iPAS AI應用規劃師中級能力鑑定-考試樣題(114年9月版) v2」＋時間戳後綴，
比照初級樣題儲存格式。嘗試時間戳：初級樣題同一秒 20251226162246，
及 ±30／±60／±120 秒（162216、162316、162146、162346、162046、162446）
共 7 次；另「(114年9月版)v2」（無空格）＋同一秒 1 次。**8 次全 404。**
對照組：初級樣題已知 URL 以 HEAD 查證為 200、715,145 bytes、
application/pdf，與 samples-recon.md 紀錄一致，證明 HEAD 判讀有效。
猜不到即停，未擴大範圍。

## 4. 官方站台其他頁面

- `ipd.nat.gov.tw/ipas/certification/AIAP/news`：200，列 6 則公告，
  全文「樣題」0 次；`?page=2` 回傳相同 6 則（參數無效或僅此 6 則），
  無歷史樣題公告連結。
- `.../AIAP/downloads`、`.../AIAP/exam-info`：200，全文「樣題」0 次，
  無樣題連結（與上一輪結論一致，本輪複核）。
- `www.ipas.org.tw/`：200 但轉址至 `ipd.nat.gov.tw/ipas/`，舊站首頁已
  不存在，僅剩 API proxy 與 uploads 檔案伺服器；無舊站 AIAP 頁面可查。
- `ipd.nat.gov.tw/ipas/certification`：404（無證照列表頁）。

## 5. 結論與建議

- 官方 API 無參數可取回下架清單；samples 分類在抽查的 6 個證照（含 AIAP）
  全空；站台頁面與公告無中級樣題連結；舊站已轉址消失。
- 中級樣題檔案可能仍在 uploads 目錄（初級樣題下架後仍可直連即為先例），
  但檔名含秒級時間戳，非掃描不可得；本輪 8 次合理猜測全數落空。
- 後續取得方式（同 samples-recon.md）：向官方（ipas@itri.org.tw）索取，
  或等官方重新上架 samples 後由 resource API 取得完整 URL 再下載。
