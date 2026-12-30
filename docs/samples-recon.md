# iPAS AIAP 官方考試樣題對帳（2026-12-30 查證）

入口：https://ipd.nat.gov.tw/ipas/certification/AIAP/learning-resources
官方 API：https://www.ipas.org.tw/api/proxy/api/certification/AIAP/resource
（頁面 JS chunk 顯示學習資源分 guides／samples／pasts／books／online_courses 五類；
查證當下 API 回傳 samples 為空陣列，即考試樣題已自學習資源頁下架，
guides 7 份、pasts 19 份仍在架。初級樣題 PDF 仍存於官方檔案伺服器可直連下載；
中級樣題直連其後經 Wayback 快照取得並併入，詳「中級樣題已取得」。只收官方檔案，未收第三方鏡像／題目。）

## 結論
- 初級考試樣題（114年9月版，114.09版）**70 題**全量擷取：科目1 35＋科目2 35，
  逐題附官方答案（答案覆蓋 70/70），官方未附解析（explanation 全留空）。
- 中級考試樣題（114年9月版 v2）：**已取得並併入**（2026-12-30，見「中級樣題已取得」），45 題（科1/2/3 各15），逐題官方答案 45/45；samples-all.json 目前初級70＋中級45＝115 題。
- 附圖／程式碼題：初級 0 題（僅浮水印圖）；中級 3 題（第2頁科1Q7 四格電腦視覺圖、
  第7頁科2Q15 CIFAR-10 程式碼截圖、第10頁科3Q15 程式碼片段圖），已逐題辨識並
  轉錄併入題幹，has_image=true、image_note 附官方 PDF 連結與頁碼題號。
- 與既有題庫去重（題幹正規化：NFKC、全半形、去空白與標點後比對）：
  與學習指引範例（guide-all.json 179 題）**完全重疊 19 題**；
  與初級歷屆（beginner-all.json 500 題）、中級歷屆（intermediate-all.json 450 題）
  **完全重疊 0 題**；樣題內部無重複。重疊題保留在 JSON，以 duplicate_of／dup_count 標示。

## 逐份對帳
| 樣題 | 官方直連 PDF（檔名） | 頁數 | 題數 | 擷取數 | 有官方答案 | 差異 |
|---|---|---:|---:|---:|---:|---|
| 初級 114.09版 | iPAS AI應用規劃師初級能力鑑定-考試樣題(114年9月版)_20251226162246.pdf（715,145 bytes） | 14 | 70（科1 35＋科2 35） | 70 | 70 | 無 |
| 中級 114.09版 v2 | iPAS AI應用規劃師中級能力鑑定-考試樣題(114年9月版) _v2_20251222174110.pdf（766,155 bytes，sha256 4f68a55e…e2ce） | 10 | 45（科1/2/3 各15） | 45 | 45 | 科目三Q15題號欄空白，依順序推定 |

初級直連 URL：
https://www.ipas.org.tw/api/proxy/uploads/certification_resource/bf93f438f7be48d295c1b40a34d79f3d/iPAS%20AI%E6%87%89%E7%94%A8%E8%A6%8F%E5%8A%83%E5%B8%AB%E5%88%9D%E7%B4%9A%E8%83%BD%E5%8A%9B%E9%91%91%E5%AE%9A-%E8%80%83%E8%A9%A6%E6%A8%A3%E9%A1%8C(114%E5%B9%B49%E6%9C%88%E7%89%88)_20251226162246.pdf
（與學習指引／歷屆同一官方基底路徑；完整 URL 亦見 raw-samples/meta.json 與
samples-all.json 每題 source_url。PDF 內文標題「iPAS AI應用規劃師初級能力鑑定-考試樣題
（樣題範例非正式考題，僅供參考使用）114.09版」。）

答案分布（官方原卷）：初級 A 17、B 17、C 19、D 17；中級 A 11、B 15、C 10、D 9。
中級直連 URL：
https://www.ipas.org.tw/api/proxy/uploads/certification_resource/bf93f438f7be48d295c1b40a34d79f3d/iPAS%20AI%E6%87%89%E7%94%A8%E8%A6%8F%E5%8A%83%E5%B8%AB%E4%B8%AD%E7%B4%9A%E8%83%BD%E5%8A%9B%E9%91%91%E5%AE%9A-%E8%80%83%E8%A9%A6%E6%A8%A3%E9%A1%8C%28114%E5%B9%B49%E6%9C%88%E7%89%88%29%20_v2_20251222174110.pdf

## 去重明細（與學習指引範例完全重疊 19 題）
科目1（9 題）：S-B-S1-Q02=G-B-S1-Q01、Q09=G-B-S1-Q11、Q14=G-B-S1-Q12、
Q20=G-B-S1-Q26、Q23=G-B-S1-Q24、Q25=G-B-S1-Q28、Q26=G-B-S1-Q29、
Q28=G-B-S1-Q33、Q29=G-B-S1-Q37。
科目2（10 題）：S-B-S2-Q01=G-B-S2-Q03、Q04=G-B-S2-Q09、Q05=G-B-S2-Q05、
Q08=G-B-S2-Q13、Q10=G-B-S2-Q16、Q16=G-B-S2-Q19、Q17=G-B-S2-Q12、
Q19=G-B-S2-Q22、Q26=G-B-S2-Q23、Q27=G-B-S2-Q28。
- 其中 4 題（S-B-S1-Q26、S-B-S2-Q08、Q10、Q26）與指引版選項順序不同，
  正確選項文字一致，答案字母因此不同；其餘 15 題選項與答案一致（僅空白差異）。
- 近似但非完全重疊（相似度 ≥0.85、未標 duplicate_of）：S-B-S1-Q01 與 G-B-S1-Q09
  題幹相近但選項不同，屬不同題；S-B-S1-Q31 與 G-B-S1-Q09 僅句式相近。
- 建置建議：練習空間若同時收指引範例與樣題，19 題重疊可依 duplicate_of 去重呈現，
  淨新增樣題 51 題（70−19）；與歷屆無重疊，不需與歷屆去重。
- 中級樣題去重（與既有 1,199 題全比對，含中級560＋初級639）：完全重疊 5 題且皆為
  中級學習指引範例：S-M-S1-Q10=G-M-S1-Q01、S-M-S2-Q12=G-M-S2-Q15、
  S-M-S2-Q13=G-M-S2-Q24、S-M-S2-Q14=G-M-S2-Q32、S-M-S3-Q14=G-M-S3-Q29
  （選項順序與答案字母皆一致）；與歷屆、初級題庫完全重疊 0 題，樣題內部無重複，
  近似題（相似度 ≥0.85、非完全重疊）0 題。淨新增中級樣題 40 題（45−5）。

## 初級 114年3月版樣題
- 官方學習資源頁／API 現行清單無任何樣題（samples 空陣列），3月版與9月版皆未上架；
  搜尋引擎僅索引到 9月版官方 PDF，未查得 3月版官方直連。
- 關係：9月版（114.09版）為現行可取得的最新版樣題；3月版若曾上架，推測已被
  9月版取代（未取得原文，題數與內容差異無法核實，不臆測）。本批以 9月版為準。

## 中級樣題已取得（2026-12-30）
發現路徑：Wayback 2026-05-07 快照保存官方學習資源頁
（https://web.archive.org/web/20260507165915id_/https://ipd.nat.gov.tw/ipas/certification/AIAP/learning-resources）
頁面 payload 的 samples 陣列含中級樣題官方直連；檔案仍在官方伺服器，
自 www.ipas.org.tw 直連下載原檔（非第三方鏡像）。完整查證紀錄見
search-archive.md 與 raw-samples-candidate/meta.json；原檔已複製至
raw-samples/（candidate 原檔保留），檔名、大小、sha256 見逐份對帳表。
先前未取得原因：樣題已自現行學習資源頁/API 下架（samples 空陣列），
且官方儲存檔名含上傳時間戳後綴 `_20251222174110` 與 `_v2` 前空格，
檔名變體直連猜測皆 404；快照保存的完整 URL 補上此缺口。
併入結果：parse_samples.py 中級 file 已填檔名並重跑（題號欄中級無句點、
科目三Q15題號空白依順序推定、D選項續行以縮排判準，連帶修正初級4題
跨頁D選項截斷舊誤）；samples-all.json 115題，questions-full.json
1244題（中級605，合併程式 merge_samples_into_full.py，舊版備份
questions-full-1199.json.bak）。中級45題解析自寫（重疊5題參照指引
官方解析摘要改寫），存 explain/mid-sample-explanations.json，
parse_samples.py 重跑會保留既有解析不洗掉。

## 自我驗證
- JSON parse 成功；115 題 id 唯一（S-B-S1-Q01…S-B-S2-Q35、S-M-S1-Q01…S-M-S3-Q15）；
  每題 options 恰 4 個且非空、question 非空、answer_index ∈ 0–3（無 null）、
  explanation 全非空。中級答案分布 A11/B15/C10/D9 與原卷相符。
- 抽查：初級每科 5 題（共 10 題，S1 Q01/Q09/Q18/Q27/Q35、S2 Q01/Q09/Q18/Q27/Q35）
  與中級每科 5 題（共 15 題，S1 Q01/Q04/Q07/Q10/Q15、S2 Q01/Q07/Q10/Q13/Q15、
  S3 Q01/Q04/Q10/Q14/Q15，含 3 題附圖題回渲染頁面核對圖面轉錄）回 PDF 核對，
  題幹與 4 選項相符，答案字母與原卷答案欄一致。
- 擷取方式：pdftohtml -xml 座標（題號／答案／題目三欄）＋以 (A)–(D) 選項標記
  切分題流（parse_samples.py 可重跑）；僅做換行合併、空白與全形標點正規化。

## 產出
- `samples-all.json`：115 題（初級70＋中級45），欄位同 guide-all.json（id/level/batch=考試樣題/
  subject/qno/topic/source_type=官方考試樣題/source_name/source_url/question/
  options[4]/answer_index/explanation（自寫，官方未附解析）/has_image/image_note）
  ＋ duplicate_of（陣列）/dup_count。
- `raw-samples/`：初級＋中級樣題 PDF、pdftotext 文字、meta.json（直連 URL 與位元組數）。
- `parse_samples.py`：擷取＋去重程式（可重跑再生 samples-all.json，保留既有解析）。
- `merge_samples_into_full.py`：samples-all 併入 questions-full.json（冪等）。
