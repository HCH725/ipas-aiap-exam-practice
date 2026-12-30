#!/usr/bin/env python3
# 個人練習使用。路徑約定：工作目錄預設為 repo 根目錄下的 work/（已列入 .gitignore），
# 亦可以環境變數 IPAS_WORKDIR 指定；work/ 內部佈局比照原始建置目錄
# （raw-beginner/、full/raw-*/、*-all.json、questions-*.json 等中間檔不進版控）。
import re, json, os
BASE=os.path.join(os.environ.get("IPAS_WORKDIR", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "work")), "full", "raw-guides")
meta={m["file"]:m["url"] for m in json.load(open(os.path.join(BASE,"meta.json")))}
GUIDES=[
 dict(code="G-B-S1",level="初級",subject="科目1 人工智慧基礎概論",
   file="AI應用規劃師(初級)-學習指引-科目1_人工智慧基礎概論1141203_20251222172144.txt",
   topics=["3.1 人工智慧概念","3.2 資料處理與分析概念","3.3 機器學習概念","3.4 鑑別式AI與生成式AI概念"]),
 dict(code="G-B-S2",level="初級",subject="科目2 生成式AI應用與規劃",
   file="AI應用規劃師(初級)-學習指引-科目2_生成式AI應用與規劃114123_20251222172159.txt",
   topics=["3.1 No code / Low code 概念","3.2 生成式AI應用領域與工具使用","3.3 生成式AI導入評估規劃"]),
 dict(code="G-M-S1",level="中級",subject="科目1 人工智慧技術應用與規劃",
   file="AI應用規劃師(中級)-學習指引-科目1人工智慧技術應用規劃_20251222101833.txt",
   topics=["第三章 AI相關技術應用","第四章 AI導入評估規劃","第五章 AI技術應用與系統部署"]),
 dict(code="G-M-S2",level="中級",subject="科目2 大數據處理分析與應用",
   file="AI應用規劃師(中級)-學習指引-科目2大數據處理分析與應用_20251222101850.txt",
   topics=["第三章 機率統計基礎","第四章 大數據處理技術","第五章 大數據分析方法與工具","第六章 大數據在人工智慧之應用"]),
 dict(code="G-M-S3",level="中級",subject="科目3 機器學習技術與應用",
   file="AI應用規劃師(中級)-學習指引-科目3機器學習技術與應用_20251222101907.txt",
   topics=["第三章 機器學習基礎數學","第四章 機器學習與深度學習","第五章 機器學習建模與參數調校","第六章 機器學習治理"]),
]
def clean(s):
    s=s.replace("\f"," ")
    s=re.sub(r'[◼○●⚫]+',' ',s)
    s=re.sub(r'\s+',' ',s).strip()
    # join CJK broken by spaces from layout: remove space between CJK chars / around CJK punctuation
    s=re.sub(r'(?<=[\u4e00-\u9fff，。；：、？！（）「」『』])\s+(?=[\u4e00-\u9fff，。；：、？！（）「」『』])','',s)
    s=re.sub(r'\s+([，。；：、？！）」』])',r'\1',s)
    s=re.sub(r'([（「『])\s+',r'\1',s)
    return s.strip()
def is_junk(line):
    s=line.strip()
    if not s: return True
    if re.fullmatch(r'\d+-\d+',s): return True
    if '' in s: return True
    if re.fullmatch(r'[A-Z]-\d+',s): return True
    return False
ANS_RE=re.compile(r'^\s*(\d+)\.\s*Ans\s*[（(]([A-D])[）)]\s*(.*)$')
Q_RE=re.compile(r'^\s*(\d+)\.\s+(\S.*)$')
OPT_RE=re.compile(r'[（(]([A-D])[）)]')

allq=[]; diag=[]
for g in GUIDES:
    lines=open(os.path.join(BASE,g["file"]),encoding='utf-8',errors='ignore').read().splitlines()
    ans_idx=[i for i,l in enumerate(lines) if ANS_RE.match(l)]
    # group blocks: reset when qno==1
    blocks=[]; cur=[]
    for i in ans_idx:
        qno=int(ANS_RE.match(lines[i]).group(1))
        if qno==1 and cur: blocks.append(cur); cur=[]
        cur.append(i)
    if cur: blocks.append(cur)
    print(g["code"],"blocks",[len(b) for b in blocks])
    assert len(blocks)==len(g["topics"]), (g["code"],len(blocks))
    seq=0
    for bi,block in enumerate(blocks):
        n=len(block)
        first_ans=block[0]
        # find question starts chain 1..n before first_ans, choose chain whose Q1 start is latest but complete
        starts={}
        for i in range(first_ans):
            m=Q_RE.match(lines[i])
            if m and not ANS_RE.match(lines[i]):
                starts.setdefault(int(m.group(1)),[]).append(i)
        # DP: find positions p1<...<pn maximizing p1 (latest start) s.t. each chunk contains option markers
        best=None
        for p1 in starts.get(1,[]):
            chain=[p1]; ok=True
            for q in range(2,n+1):
                cand=[p for p in starts.get(q,[]) if p>chain[-1]]
                if not cand: ok=False; break
                chain.append(cand[0])
            if not ok: continue
            # validate options in each chunk
            valid=True
            for qi in range(n):
                end=chain[qi+1] if qi+1<n else first_ans
                chunk="\n".join(lines[chain[qi]:end])
                opts=set(OPT_RE.findall(chunk))
                if not {'A','B','C','D'}<=opts: valid=False; break
            if valid: best=chain  # keep latest p1
        if best is None:
            diag.append(f"{g['code']} block{bi+1} NO CHAIN n={n}")
            continue
        # answers + explanations
        for qi in range(n):
            seq+=1
            end=best[qi+1] if qi+1<n else first_ans
            chunk_lines=[l for l in lines[best[qi]:end] if not is_junk(l)]
            chunk=" ".join(chunk_lines)
            chunk=re.sub(r'^\s*\d+\.\s+','',chunk)
            parts=OPT_RE.split(chunk)  # [stem,'A',optA,'B',optB,...]
            stem=clean(parts[0]); opts={}
            for j in range(1,len(parts)-1,2):
                opts[parts[j]]=clean(parts[j+1])
            options=[opts.get(c,"") for c in "ABCD"]
            # answer
            ai=block[qi]; m=ANS_RE.match(lines[ai]); letter=m.group(2)
            expl_end=block[qi+1] if qi+1<n else len(lines)
            expl_lines=[]
            for l in lines[ai+1:expl_end]:
                if is_junk(l): continue
                s=l.strip()
                # stop conditions for last-in-block explanation bleeding into next section
                if qi==n-1 and (re.match(r'^\d+\.\d+\s',s) or re.match(r'^第[一二三四五六七]章',s)
                                 or re.match(r'^[A-Z]\.\s',s) and len(expl_lines)>2):
                    break
                expl_lines.append(l)
                if qi==n-1 and len(clean(" ".join(expl_lines)))>400: break
            expl=clean(" ".join(expl_lines))
            expl=re.sub(r'^解析[:：]\s*','',expl)
            # condense: first 1-2 sentences, cap 110 chars
            sents=re.split(r'(?<=。)',expl)
            short=""
            for s in sents:
                if len(short)+len(s)<=110: short+=s
                else: break
            if not short: short=expl[:110]
            has_image=bool(re.search(r'下圖|附圖|如圖|圖中所示|下表|如下表',stem))
            allq.append(dict(
                id=f"{g['code']}-Q{seq:02d}",level=g["level"],batch="學習指引範例",
                subject=g["subject"],qno=seq,topic=g["topics"][bi]+f" Q{qi+1}",
                source_type="官方學習指引範例題",
                source_name="iPAS AI應用規劃師（"+g["level"]+"）學習指引 "+g["subject"],
                source_url=meta[g["file"].replace(".txt",".pdf")],
                question=stem,options=options,answer_index="ABCD".index(letter),
                explanation=short,has_image=has_image,
                image_note=("題幹提及圖表/程式，擷取文字可能不含圖像內容，請對照原PDF" if has_image else "")))
# errata fixes: 初級科目1 3.2 block (second block) Q3 answer B->A, Q7 wording
for q in allq:
    if q["id"]=="G-B-S1-Q13":  # block2 Q3 = seq 13
        q["answer_index"]=0
        q["explanation"]="K-means原理相對簡單（反覆分配至最近中心並更新中心以最小化平方誤差），並非常複雜；常與PCA、Elbow method結合而具彈性（依官方勘誤表更正答案與解析）。"
        q["image_note"]=(q["image_note"]+" 官方勘誤表（初級，11404版）更正本題答案為（A）。").strip()
    if q["id"]=="G-B-S1-Q17":  # block2 Q7
        q["question"]="當我們進行一次假設檢定，得到的 p 值為 0.03，而我們事先設定的顯著性水準為 0.05。以下哪一個敘述最合乎統計檢定的意義？"
        q["options"]=["我們有 97%的信心拒絕虛無假設","我們在 95%的信心水準下拒絕虛無假設","我們無法拒絕虛無假設","我們犯型一錯誤的機率為 5%"]
        q["answer_index"]=1
        q["explanation"]="顯著性水準0.05表示容許最多5%的型一錯誤機率，並非實際犯錯機率即為5%（依官方勘誤表更正題目與解析）。"
        q["image_note"]=(q["image_note"]+" 官方勘誤表（初級，11404版）更正本題題幹、部分選項與解析。").strip()

for q in allq:
    if q["id"]=="G-M-S3-Q32":
        q["explanation"]="隨機擾動（Noise Injection）即在資料中加入隨機誤差，如將薪資加入隨機誤差。註：官方指引本題所附解析文字與題目不符（談匿名化再識別風險），答案字母（B）與選項相符。"
        q["image_note"]="官方指引本題解析文字與題目不符，答案字母與選項一致，已照錄並註記。"
    if q["id"]=="G-M-S2-Q20":
        q["explanation"]="資料驗證確保資料符合預期格式與邏輯規則，是資料品質管理的重要步驟。"
    if q["id"]=="G-M-S2-Q30":
        q["explanation"]="NER屬於自然語言處理技術，可自動從文字中辨識出品牌、人名、地點等實體資訊。"
out=os.path.join(os.path.dirname(BASE), "guide-all.json")
json.dump(allq,open(out,"w"),ensure_ascii=False,indent=2)
print("total",len(allq))
from collections import Counter
print(Counter((q['level'],q['subject']) for q in allq))
print("diag",diag)
for q in allq:
    if len(q["options"])!=4 or any(not o for o in q["options"]) or not q["question"] or len(q["question"])<5:
        print("BAD",q["id"],q["question"][:60],q["options"])
print("has_image",[q["id"] for q in allq if q["has_image"]])
print("long stem",[(q["id"],len(q["question"])) for q in allq if len(q["question"])>400])
print("long opt",[(q["id"],[len(o) for o in q["options"]]) for q in allq if max(len(o) for o in q["options"])>200])
