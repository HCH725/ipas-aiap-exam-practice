#!/usr/bin/env python3
# 個人練習使用。路徑約定：工作目錄預設為 repo 根目錄下的 work/（已列入 .gitignore），
# 亦可以環境變數 IPAS_WORKDIR 指定；work/ 內部佈局比照原始建置目錄
# （raw-beginner/、full/raw-*/、*-all.json、questions-*.json 等中間檔不進版控）。
import json,os,re,random,subprocess,collections
BASE=os.environ.get("IPAS_WORKDIR", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "work")); FULL=os.path.join(BASE,"full")
d=json.load(open(os.path.join(FULL,"beginner-all.json")))
# validation
assert len(d)==500 and len({r["id"] for r in d})==500
for r in d:
    assert len(r["options"])==4 and all(r["options"]), r["id"]
    assert r["answer_index"] in (0,1,2,3), r["id"]
    assert r["question"], r["id"]
print("parse/fields OK; by batch-subject:",dict(collections.Counter((r["batch"],r["subject"]) for r in d)))
print("answer dist:",dict(collections.Counter(r["answer_index"] for r in d)))
print("explanation filled:",sum(1 for r in d if r["explanation"]),"has_image:",sum(1 for r in d if r["has_image"]))
# map paper pdf
CN={1:"一",2:"二",3:"三",4:"四"}
def pdf_for(r):
    y,n=r["batch"].split("-"); s=1 if "基礎" in r["subject"] else 2
    if y=="114":
        fn=[f for f in os.listdir(os.path.join(FULL,"raw-beginner")) if ("第一科" if s==1 else "第二科") in f][0]
        return os.path.join(FULL,"raw-beginner",fn)
    fn=[f for f in os.listdir(os.path.join(BASE,"raw-beginner")) if f.startswith(f"115年第{CN[int(n)]}次") and f"第{CN[s]}科" in f and f.endswith(".pdf")][0]
    return os.path.join(BASE,"raw-beginner",fn)
def norm(x): return re.sub(r"[\s；;]","",x).replace("？","?").replace("（","(").replace("）",")")
cache={}
def pdf_text(path):
    if path not in cache:
        cache[path]=norm(subprocess.run(["pdftotext","-layout",path,"-"],capture_output=True,text=True).stdout)
    return cache[path]
random.seed(20261230)
sample=[]
for subj in ["人工智慧基礎概論","生成式AI應用與規劃"]:
    sample+=random.sample([r for r in d if r["subject"]==subj],10)
results=[]
for r in sample:
    t=pdf_text(pdf_for(r))
    q=norm(r["question"].replace("\n","")); chunks=[q[i:i+15] for i in range(0,max(len(q)-14,1),15)]; stem_ok=sum(c in t for c in chunks)>=max(1,len(chunks)-1)
    opt_ok=all(norm(o)[:25] in t for o in r["options"])
    results.append((r["id"],"ABCD"[r["answer_index"]],stem_ok,opt_ok))
    print(r["id"],"ans","ABCD"[r["answer_index"]],"stem_in_pdf",stem_ok,"options_in_pdf",opt_ok)
print("sample pass",sum(1 for x in results if x[2] and x[3]),"/",len(results))
json.dump(results,open(os.path.join(FULL,"spotcheck.json"),"w"),ensure_ascii=False)
