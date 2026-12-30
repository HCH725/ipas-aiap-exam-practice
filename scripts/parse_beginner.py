#!/usr/bin/env python3
# 個人練習使用。路徑約定：工作目錄預設為 repo 根目錄下的 work/（已列入 .gitignore），
# 亦可以環境變數 IPAS_WORKDIR 指定；work/ 內部佈局比照原始建置目錄
# （raw-beginner/、full/raw-*/、*-all.json、questions-*.json 等中間檔不進版控）。
"""Parse iPAS AIAP beginner official PDFs via pdftohtml -xml coordinates.
Answer column left~85 (bold A-D), qno left~140-160, body left>=180.
"""
import subprocess, tempfile, os, re, json, sys
import xml.etree.ElementTree as ET

def parse_pdf(path):
    with tempfile.TemporaryDirectory() as td:
        out=os.path.join(td,"x")
        subprocess.run(["pdftohtml","-xml","-hidden","-nodrm",path,out],check=True,capture_output=True)
        root=ET.parse(out+".xml").getroot()
    pages=[]
    for p in root.findall("page"):
        els=[]
        for t in p.findall("text"):
            txt=''.join(t.itertext())
            els.append(dict(top=int(t.get("top")),left=int(t.get("left")),width=int(t.get("width")),txt=txt))
        pages.append(els)
    # Build lines: filter header (top<170) & footer (top>1160)
    lines=[]  # (page, top, [(left,txt),...])
    for pi,els in enumerate(pages,1):
        els=[e for e in els if 135<=e["top"]<=1195 and e["txt"].replace(" ","").strip() not in ("","答案","題目","一、選擇題") and not (e["top"]<175 and e["txt"].strip() in ("題","目"))]
        els.sort(key=lambda e:(e["top"],e["left"]))
        cur=[]; curtop=None
        for e in els:
            if curtop is None or abs(e["top"]-curtop)<=7:
                cur.append(e); curtop=e["top"] if curtop is None else curtop
            else:
                lines.append((pi,curtop,sorted(cur,key=lambda x:x["left"])))
                cur=[e]; curtop=e["top"]
        if cur: lines.append((pi,curtop,sorted(cur,key=lambda x:x["left"])))
    return lines

def line_text(els):
    # join with space handling: insert space between ascii-word boundaries if gap
    s=""
    prev=None
    for e in els:
        t=e["txt"]
        if prev is not None:
            gap=e["left"]-(prev["left"]+prev["width"])
            if gap>6 and s and not s.endswith(" ") and not t.startswith(" "):
                # add space if either side ascii alnum
                if re.search(r"[A-Za-z0-9]$",s) or re.match(r"[A-Za-z0-9]",t):
                    s+=" "
        s+=t; prev=e
    return s.strip()

FW=str.maketrans("ＡＢＣＤ","ABCD")
def extract(path):
    lines=parse_pdf(path)
    questions=[]; cur=None; cur_opt=None; pending=[]  # (page,top,text) after D option
    pre=[]  # lines before first marker
    def flush_pending(marker_page,marker_top,next_cur):
        nonlocal pending
        has_stem_line=any(pg==marker_page and tp>=marker_top-20 for pg,tp,tx in pending)
        for pg,tp,tx in pending:
            is_next_stem=False
            if pg==marker_page and tp>=marker_top-20: is_next_stem=True
            if pg==marker_page-1 and tp>1080 and marker_top<300 and not has_stem_line: is_next_stem=True
            if is_next_stem and next_cur is not None:
                next_cur["stem"].append(tx)
            elif cur is not None:
                cur["options"][3].append(tx)
        pending=[]
    for pi,top,els in lines:
        ans=None; qno=None; body=[]
        for e in els:
            t=e["txt"].strip().translate(FW)
            if e["left"]<150 and re.fullmatch(r"[A-D]",t):
                ans=t
            elif e["left"]<185 and re.fullmatch(r"\d{1,2}\.",t):
                qno=int(t[:-1])
            elif e["left"]>=185:
                body.append(e)
            # else: stray left-column fragment, ignore
        text=line_text(body)
        if qno is not None:
            newq=dict(qno=qno,answer=ans,stem=[],options=[],page=pi)
            if cur is None:
                newq["stem"].extend(pre); pre=[]
            else:
                flush_pending(pi,top,newq)
            questions.append(newq); cur=newq; cur_opt=None
            if text: cur["stem"].append(text)
            continue
        if not text:
            continue
        if cur is None:
            pre.append(text); continue
        # split option markers, accept only expected sequence
        parts=re.split(r"(?=\([A-D]\))",text)
        for part in parts:
            part=part.strip()
            if not part: continue
            m=re.match(r"\(([A-D])\)\s*(.*)",part,re.S)
            expected=len(cur["options"]) if cur_opt is None or cur_opt==len(cur["options"])-1 else None
            if m and "ABCD".index(m.group(1))==len(cur["options"]):
                cur["options"].append([m.group(2)] if m.group(2) else [])
                cur_opt=len(cur["options"])-1
            elif cur_opt is None:
                cur["stem"].append(part)
            elif cur_opt<3:
                cur["options"][cur_opt].append(part)
            else:
                pending.append((pi,top,part))
    if cur is not None and pending:
        for pg,tp,tx in pending: cur["options"][3].append(tx)
    return questions

def join_parts(parts):
    s=""
    for p in parts:
        p=p.strip()
        if not p: continue
        if s and re.search(r"[A-Za-z0-9]$",s) and re.match(r"[A-Za-z0-9]",p):
            s+=" "
        s+=p
    # normalize spaces
    s=re.sub(r"[ \t]+"," ",s)
    s=re.sub(r" ([，。；：、？！）])",r"\1",s)
    s=re.sub(r"(?<=[\u4e00-\u9fff]) (?=[\u4e00-\u9fff])","",s)
    s=re.sub(r"（ ","（",s)
    s=re.sub(r"([A-Za-z])- ([A-Za-z])",r"\1-\2",s)
    return s.strip()

if __name__=="__main__":
    for path in sys.argv[1:]:
        qs=extract(path)
        print(os.path.basename(path), len(qs), [q["qno"] for q in qs])
        for q in qs:
            opts=[join_parts(o) for o in q["options"]]
            flag="" if (len(opts)==4 and all(opts) and q["answer"]) else "  <<< CHECK"
            print(f' Q{q["qno"]} ans={q["answer"]} opts={len(opts)} stemlen={len(join_parts(q["stem"]))}{flag}')
