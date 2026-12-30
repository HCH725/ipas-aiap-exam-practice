# iPAS AIAP 官方全題庫擴充報告（2026-12-30）
題庫檔 questions-full.json 共1244題（2026-12-30 併入中級考試樣題45題；併入前1199題備份 questions-full-1199.json.bak），欄位 id/level/batch/subject/qno/topic/source_type/source_name/source_url/question/options[4]/answer_index/explanation/has_image/image_note（部分含legacy_id、duplicate_of/dup_count）。
組成：初級歷屆500（114-4、115-1~4，每梯2科×50）＋學習指引範例69＋考試樣題70＝639；中級歷屆450（114-2、115-1、115-2，每梯3科×50）＋學習指引範例110＋考試樣題45＝605。合計1244，其中樣題24題與指引範例完全重疊（初級19＋中級5，標duplicate_of），淨1220題幹；中級樣題淨新增40題。
中級考試樣題114.09 v2已取得並併入（見下「中級樣題併入」）；其餘官方在架題庫全收，未收第三方鏡像。114年初級1~3梯、中級1梯歷屆官方未釋出。
附圖：中級71題has_image（含中級樣題3題，圖面/程式碼已轉錄併入題幹），程式/公式/表格已轉錄併入題幹；6題圖表判讀無法逐值文字化，image_note說明並附官方PDF連結題號（114-2科2Q3、115-1科2Q23、115-1科3Q48、114-2科3Q46/47/50）。
答案依官方公告/指引Ans；指引勘誤2題已套用。解析：既有203沿用、指引179官方解析摘要、新增817題自寫、中級樣題45題自寫（重疊5題參照指引官方解析摘要改寫，選項順序與答案已核對一致）。
legacy_id：舊空間203題的舊id（B001../M001..），練習進度/錯題遷移用此對照新id。

## 中級樣題併入（2026-12-30）
- 來源：Wayback 2026-05-07 快照保存官方學習資源頁 payload 的 samples 陣列含官方直連，檔案仍在官方伺服器下載（查證紀錄 search-archive.md、raw-samples-candidate/meta.json）；未收第三方鏡像。
- 原檔：iPAS AI應用規劃師中級能力鑑定-考試樣題(114年9月版) _v2_20251222174110.pdf，766,155 bytes，sha256 4f68a55eea07e613dbfd03884c251811bf5f83d59c27e29725b68b4cd1d8e2ce，10頁；已複製至 raw-samples/（candidate 原檔保留）。
- 擷取：45題（科1/2/3各15，id S-M-Sx-Qnn），逐題官方答案45/45，分布A11/B15/C10/D9；科目三Q15題號欄在PDF為空白，依順序推定15。附圖3題（科1Q7四格電腦視覺圖、科2Q15 CIFAR-10程式碼截圖、科3Q15程式碼片段圖）已辨識並轉錄併入題幹，has_image=true、image_note附官方PDF連結與頁碼題號。
- 去重：與既有1199題（中級560＋初級639）題幹正規化比對，完全重疊5題且皆為中級指引範例（S-M-S1-Q10=G-M-S1-Q01、S-M-S2-Q12=G-M-S2-Q15、S-M-S2-Q13=G-M-S2-Q24、S-M-S2-Q14=G-M-S2-Q32、S-M-S3-Q14=G-M-S3-Q29，選項順序與答案一致），標duplicate_of保留；近似題（相似度≥0.85）0題，樣題內部無重複；淨新增40題。
- 產出：samples-all.json 更新為115題（初級70＋中級45）；questions-full.json 更新為1244題（中級605），合併程式 merge_samples_into_full.py（可重跑、冪等）。重跑 parse_samples.py 時以縮排判準修正D選項續行，連帶修正初級樣題4題舊擷取錯誤（S-B-S1-Q21/Q22、S-B-S2-Q22/Q23 跨頁D選項截斷與下一題題幹污染），已同步進 questions-full.json。
