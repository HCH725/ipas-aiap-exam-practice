#!/usr/bin/env python3
# 個人練習使用。路徑約定：工作目錄預設為 repo 根目錄下的 work/（已列入 .gitignore），
# 亦可以環境變數 IPAS_WORKDIR 指定；work/ 內部佈局比照原始建置目錄
# （raw-beginner/、full/raw-*/、*-all.json、questions-*.json 等中間檔不進版控）。
import json, os, re, sys, urllib.parse, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parse_beginner import extract, join_parts
BASE=os.environ.get("IPAS_WORKDIR", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "work"))  # work/ 比照原始建置目錄佈局
FULL=os.path.join(BASE,"full")
meta=json.load(open(os.path.join(BASE,"raw-beginner/meta.json")))
url_by_file={m["file"]:m["url"] for m in meta}
CN={1:"一",2:"二",3:"三",4:"四"}
SUBJ={1:"人工智慧基礎概論",2:"生成式AI應用與規劃"}
papers=[]  # (batch, subjno, path, url, source_name)
for batch in ["114-4","115-1","115-2","115-3","115-4"]:
    year,n=batch.split("-"); n=int(n)
    for s in (1,2):
        if batch=="114-4":
            fn=[f for f in os.listdir(os.path.join(FULL,"raw-beginner")) if f.startswith("114") and ("第一科" if s==1 else "第二科") in f][0]
            path=os.path.join(FULL,"raw-beginner",fn)
            url="https://www.ipas.org.tw/api/proxy/uploads/certification_resource/bf93f438f7be48d295c1b40a34d79f3d/"+urllib.parse.quote(fn)
            name=f"iPAS官方公告試題：114年第四次初級第{CN[s]}科（{SUBJ[s]}）"
        else:
            fn=[f for f in os.listdir(os.path.join(BASE,"raw-beginner")) if f.startswith(f"115年第{CN[n]}次") and f"第{CN[s]}科" in f and f.endswith(".pdf")][0]
            path=os.path.join(BASE,"raw-beginner",fn); url=url_by_file[fn]
            name=f"iPAS官方公告試題：115年第{CN[n]}次初級第{CN[s]}科（{SUBJ[s]}）"
        papers.append((batch,s,path,url,name))
legacy=json.load(open(os.path.join(BASE,"questions-beginner.json")))
leg={}
for q in legacy:
    m=re.match(r"(\d+-\d+)科(\d) Q(\d+)",q["topic"])
    if m: leg[(m.group(1),int(m.group(2)),int(m.group(3)))]=q
out=[]; recon=[]
for batch,s,path,url,name in papers:
    qs=extract(path)
    recon.append((batch,s,len(qs),os.path.basename(path)))
    for q in qs:
        stem=re.sub(r"([？。：])(\d\.)",r"\1\n\2",join_parts(q["stem"])); stem=re.sub(r"([^\d\s])(\d\.\s)",r"\1\n\2",stem) if "\n1." in stem or "？1." in stem else stem
        opts=[join_parts(o).rstrip("；;") for o in q["options"]]
        rec=dict(
            id=f"B-{batch}-S{s}-Q{q['qno']:02d}", level="初級", batch=batch,
            subject=SUBJ[s], qno=q["qno"], topic=f"{batch}科{s} Q{q['qno']}",
            source_type="官方歷屆試題", source_name=name, source_url=url,
            question=stem, options=opts,
            answer_index="ABCD".index(q["answer"]) if q["answer"] else None,
            explanation="", has_image=False, image_note="")
        lg=leg.get((batch,s,q["qno"]))
        if lg:
            rec["explanation"]=lg["explanation"]; rec["legacy_id"]=lg["id"]
        out.append(rec)
json.dump(out,open(os.path.join(FULL,"beginner-all.json"),"w"),ensure_ascii=False,indent=1)
print("total",len(out),"legacy matched",sum(1 for r in out if "legacy_id" in r))
for r in recon: print(r)
# legacy comparison
def norm(x): return re.sub(r"[\s；;。]","",x)
bad=0
for r in out:
    lg=leg.get((r["batch"],1 if r["subject"]==SUBJ[1] else 2,r["qno"]))
    if not lg: continue
    sim=difflib.SequenceMatcher(None,norm(r["question"]),norm(lg["question"])).ratio()
    osim=min(difflib.SequenceMatcher(None,norm(a),norm(b)).ratio() for a,b in zip(r["options"],lg["options"]))
    if sim<0.92 or osim<0.85 or r["answer_index"]!=lg["answer_index"]:
        bad+=1; print("LEGACY-DIFF",r["id"],round(sim,3),round(osim,3),r["answer_index"],lg["answer_index"])
print("legacy diffs",bad)
# anomalies
for r in out:
    if len(r["options"])!=4 or any(not o for o in r["options"]) or r["answer_index"] is None or len(r["question"])<10:
        print("ANOM",r["id"],len(r["question"]),[len(o) for o in r["options"]],r["answer_index"])
    if not r["question"].endswith("？"):
        print("NO-?",r["id"],r["question"][-40:])
