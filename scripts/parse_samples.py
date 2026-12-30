#!/usr/bin/env python3
# 個人練習使用。路徑約定：工作目錄預設為 repo 根目錄下的 work/（已列入 .gitignore），
# 亦可以環境變數 IPAS_WORKDIR 指定；work/ 內部佈局比照原始建置目錄
# （raw-beginner/、full/raw-*/、*-all.json、questions-*.json 等中間檔不進版控）。
"""Parse iPAS AIAP official exam-sample PDFs (table: qno/answer/body) via
pdftohtml -xml coordinates; dedup vs guide/beginner/intermediate JSONs.
Beginner 114.09: qno left~125, answer left~182, body left>=210.
Subject headings switch subject; qno resets per subject."""
import subprocess, tempfile, os, re, json, unicodedata, difflib, urllib.parse
import xml.etree.ElementTree as ET
from collections import Counter

BASE = os.path.join(os.environ.get("IPAS_WORKDIR", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "work")), "full")
RAW = os.path.join(BASE, "raw-samples")
PREFIX = "https://www.ipas.org.tw/api/proxy/uploads/certification_resource/bf93f438f7be48d295c1b40a34d79f3d/"
SOURCES = [
    dict(level="初級", code="B",
         file="iPAS AI應用規劃師初級能力鑑定-考試樣題(114年9月版)_20251226162246.pdf",
         source_name="iPAS AI應用規劃師初級能力鑑定-考試樣題（114年9月版）",
         subjects={1: "科目1 人工智慧基礎概論", 2: "科目2 生成式AI應用與規劃"}),
    dict(level="中級", code="M",
         file="iPAS AI應用規劃師中級能力鑑定-考試樣題(114年9月版) _v2_20251222174110.pdf",
         source_name="iPAS AI應用規劃師中級能力鑑定-考試樣題（114年9月版）",
         subjects={1: "科目1 人工智慧技術應用與規劃", 2: "科目2 大數據處理分析與應用",
                   3: "科目3 機器學習技術與應用"}),
]

# Non-watermark images in the intermediate sample PDF (verified visually
# against rendered pages 2/7/10 on 2026-12-30). Transcriptions are appended
# to the stem; dedup normalisation strips them (see norm()).
IMAGE_TRANSCRIPTIONS = {
    ("中級", 1, 7): (
        "【附圖轉錄】同一草地場景（三隻羊與一隻狗）四格："
        "(a) 原始照片，左上角標示類別機率 P 0.6 sheep、P 0.3 dog、P 0.1 cat、"
        "P 0.0 horse，未框選個別物件；"
        "(b) 像素著色，狗為紅色、三隻羊同為藍色（同類同色、未區分個體）；"
        "(c) 以不同顏色邊界框分別框出狗與三隻羊；"
        "(d) 像素著色且每隻動物顏色不同（狗紅色，三隻羊分別為深藍、淺藍、青色，"
        "區分個體）。（圖片來源：MIT 課程—Object Detection and Segmentation）",
        "附圖為四格電腦視覺示意圖 (a)–(d)，內容已轉錄併入題幹；"
        "原圖見官方 PDF 第 2 頁科目1 Q7"),
    ("中級", 2, 15): (
        "【程式碼轉錄】\n"
        "from tensorflow.keras import datasets, utils\n"
        "import pandas as pd\n"
        "(x_train, y_train), (x_test, y_test) = datasets.cifar10.load_data()\n"
        "type(x_train)\n"
        "# 輸出：numpy.ndarray\n"
        "print(x_train.shape, y_train.shape, x_test.shape, y_test.shape)\n"
        "# 輸出：(50000, 32, 32, 3) (50000, 1) (10000, 32, 32, 3) (10000, 1)\n"
        "print(x_train.min())\n"
        "# 輸出：0\n"
        "print(x_train.max())\n"
        "# 輸出：255",
        "附圖為 Jupyter 程式碼與輸出截圖，已逐行轉錄併入題幹；"
        "原圖見官方 PDF 第 7 頁科目2 Q15"),
    ("中級", 3, 15): (
        "【程式碼片段轉錄】\n"
        "a.\n"
        "from sklearn.model_selection import train_test_split\n"
        "X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)\n"
        "b.\n"
        "from sklearn.linear_model import LogisticRegression\n"
        "model = LogisticRegression()\n"
        "model.fit(X_train, y_train)\n"
        "c.\n"
        "import pandas as pd\n"
        "data = pd.read_csv(\"data.csv\")\n"
        "X = data[['Age', 'Spending']]\n"
        "y = data['HighValue']\n"
        "d.\n"
        "y_pred = model.predict(X_test)\n"
        "print(\"Predictions:\", y_pred[:5])",
        "附圖為 a–d 四段程式碼片段，已逐行轉錄併入題幹；"
        "原圖見官方 PDF 第 10 頁科目3 Q15"
        "（該題題號欄在 PDF 為空白，題號 15 依順序推定）"),
}

def parse_lines(path):
    with tempfile.TemporaryDirectory() as td:
        out = os.path.join(td, "x")
        subprocess.run(["pdftohtml", "-xml", "-hidden", "-nodrm", path, out],
                       check=True, capture_output=True)
        root = ET.parse(out + ".xml").getroot()
    lines = []
    for pi, p in enumerate(root.findall("page"), 1):
        els = []
        for t in p.findall("text"):
            els.append(dict(top=int(t.get("top")), left=int(t.get("left")),
                            width=int(t.get("width")), txt="".join(t.itertext())))
        els = [e for e in els if 60 <= e["top"] <= 1140
               and e["txt"].replace(" ", "").strip() not in ("", "題號", "答案", "題目")]
        els.sort(key=lambda e: (e["top"], e["left"]))
        cur, curtop = [], None
        for e in els:
            if curtop is None or abs(e["top"] - curtop) <= 7:
                cur.append(e)
                curtop = e["top"] if curtop is None else curtop
            else:
                lines.append((pi, curtop, sorted(cur, key=lambda x: x["left"])))
                cur, curtop = [e], e["top"]
        if cur:
            lines.append((pi, curtop, sorted(cur, key=lambda x: x["left"])))
    return lines

def line_text(els):
    s, prev = "", None
    for e in els:
        t = e["txt"]
        if prev is not None:
            gap = e["left"] - (prev["left"] + prev["width"])
            if gap > 6 and s and not s.endswith(" ") and not t.startswith(" "):
                if re.search(r"[A-Za-z0-9]$", s) or re.match(r"[A-Za-z0-9]", t):
                    s += " "
        s += t
        prev = e
    return s.strip()

FW = str.maketrans("ＡＢＣＤ", "ABCD")
SUBJ_RE = re.compile(r"科目([一二三123])\s*[:：]")
CN = {"一": 1, "二": 2, "三": 3, "1": 1, "2": 2, "3": 3}

def extract(path):
    """Segment body stream by (A)-(D) option starts; markers give qno/answer.
    After (D), an indented line (left>=250, hanging-indent alignment with the
    option text) continues option D; a line at stem indent starts next stem.
    (Verified on both sample PDFs: stems left 222/233, D continuations
    left 258/269.)"""
    markers, body, subject = [], [], None
    for pi, top, els in parse_lines(path):
        full = line_text(els)
        m = SUBJ_RE.search(full)
        if m and ("◆" in full or full.startswith("科目")):
            subject = CN[m.group(1)]
            continue
        if "考試樣題" in full or "樣題範例" in full or re.fullmatch(r"114\.09\s*版", full):
            continue
        qno = ans = None
        for e in els:
            t = e["txt"].strip().translate(FW)
            # Beginner qno cells read "1."; intermediate read "1" (no dot).
            if e["left"] < 160 and re.fullmatch(r"\d{1,2}\.?", t):
                qno = int(t.rstrip("."))
            elif 160 <= e["left"] < 210 and re.fullmatch(r"[A-D]", t):
                ans = t
        if qno is None and ans is not None and subject is not None:
            # Intermediate subject 3 Q15: qno cell blank in the PDF (also
            # visually blank), answer cell present; infer qno by sequence.
            prev = [mk["qno"] for mk in markers if mk["subject_no"] == subject]
            qno = (max(prev) + 1) if prev else 1
        if qno is not None:
            markers.append(dict(subject_no=subject, qno=qno, answer=ans, page=pi, top=top))
        bels = [e for e in els if e["left"] >= 210]
        text = line_text(bels)
        # Figure-source caption is carried in IMAGE_TRANSCRIPTIONS instead.
        if text and text != "AI應用與規劃" and not text.startswith("（圖片來源"):
            body.append((pi, top, bels[0]["left"], text))
    questions, cur, state = [], None, None
    prev = None
    pending_stem = []
    for pi, top, left, text in body:
        mm = re.match(r"\(([A-D])\)\s*(.*)", text, re.S)
        if mm and mm.group(1) == "A":
            cur = dict(stem=[], options=[[]], page=pi)
            questions.append(cur)
            state = 0
            # stem was accumulated in pending_stem
            cur["stem"] = pending_stem
            pending_stem = []
            if mm.group(2):
                cur["options"][0].append(mm.group(2))
        elif mm and cur is not None and "ABCD".index(mm.group(1)) == len(cur["options"]):
            cur["options"].append([mm.group(2)] if mm.group(2) else [])
            state = len(cur["options"]) - 1
        elif state == 3 and cur is not None:
            # after (D): indented line continues D, stem-indent line is next stem
            if left >= 250:
                cur["options"][3].append(text)
            else:
                pending_stem = [text]
                state = None
                cur = None
        elif state is not None and cur is not None:
            cur["options"][state].append(text)
        else:
            pending_stem.append(text)
        prev = (pi, top, left, text)
    assert len(questions) == len(markers), (len(questions), len(markers))
    for q, mk in zip(questions, markers):
        q.update(mk)
    return questions

def join_parts(parts):
    s = ""
    for p in parts:
        p = p.strip()
        if not p:
            continue
        if s and re.search(r"[A-Za-z0-9]$", s) and re.match(r"[A-Za-z0-9]", p):
            s += " "
        s += p
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r" ([，。；：、？！）])", r"\1", s)
    s = re.sub(r"(?<=[\u4e00-\u9fff]) (?=[\u4e00-\u9fff])", "", s)
    s = re.sub(r"（ ", "（", s)
    s = re.sub(r"([A-Za-z])- ([A-Za-z])", r"\1-\2", s)
    return s.strip()

def norm(q):
    # Dedup compares the original stem, not appended image transcriptions.
    q = re.split(r"【(?:附圖|程式碼|程式碼片段)轉錄】", q)[0]
    s = unicodedata.normalize("NFKC", q).lower()
    return re.sub(r"[\s，。；：、？！·・「」『』（）()【】\[\]\"'’‘“”\-—_/,.:;!?%％]", "", s)

def main():
    # Preserve explanations already written (samples-all.json) plus the
    # intermediate-sample explanations file, so re-running never wipes them.
    explanations = {}
    prev_path = os.path.join(BASE, "samples-all.json")
    if os.path.exists(prev_path):
        for item in json.load(open(prev_path, encoding="utf-8")):
            if item.get("explanation"):
                explanations[item["id"]] = item["explanation"]
    mid_expl = os.path.join(BASE, "explain", "mid-sample-explanations.json")
    if os.path.exists(mid_expl):
        explanations.update(json.load(open(mid_expl, encoding="utf-8")))
    allq, meta = [], []
    for src in SOURCES:
        if not src["file"] or not os.path.exists(os.path.join(RAW, src["file"])):
            print("MISSING", src["level"], src["file"])
            continue
        path = os.path.join(RAW, src["file"])
        url = PREFIX + urllib.parse.quote(src["file"])
        meta.append(dict(file=src["file"], url=url,
                         bytes=os.path.getsize(path), level=src["level"]))
        qs = extract(path)
        print(src["level"], len(qs))
        for q in qs:
            stem = join_parts(q["stem"])
            opts = [join_parts(o) for o in q["options"]]
            qid = "S-%s-S%d-Q%02d" % (src["code"], q["subject_no"], q["qno"])
            transcription, image_note = IMAGE_TRANSCRIPTIONS.get(
                (src["level"], q["subject_no"], q["qno"]), ("", ""))
            if transcription:
                stem = stem + "\n" + transcription
                image_note = image_note + "：" + url
            elif not q["answer"]:
                image_note = "官方樣題未附答案，answer_index 為 null（未猜測）"
            allq.append(dict(
                id=qid,
                level=src["level"], batch="考試樣題",
                subject=src["subjects"].get(q["subject_no"], "科目%d" % q["subject_no"]),
                qno=q["qno"],
                topic="考試樣題（114.09版）科目%d Q%d" % (q["subject_no"], q["qno"]),
                source_type="官方考試樣題", source_name=src["source_name"],
                source_url=url, question=stem, options=opts,
                answer_index="ABCD".index(q["answer"]) if q["answer"] else None,
                explanation=explanations.get(qid, ""),
                has_image=bool(transcription) or bool(re.search(
                    r"下圖|附圖|如圖|圖中|下表|如下表|程式碼如下|下列程式", stem)),
                image_note=image_note))
    banks = {}
    for name in ["guide-all.json", "beginner-all.json", "intermediate-all.json"]:
        p = os.path.join(BASE, name)
        if os.path.exists(p):
            banks[name] = json.load(open(p, encoding="utf-8"))
    index = {}
    for bank in banks.values():
        for item in bank:
            index.setdefault(norm(item["question"]), []).append(item["id"])
    bank_norms = [(i["id"], norm(i["question"])) for b in banks.values() for i in b]
    seen, near = {}, []
    for q in allq:
        n = norm(q["question"])
        dups = list(index.get(n, []))
        if n in seen:
            dups.append(seen[n])
        seen.setdefault(n, q["id"])
        q["duplicate_of"] = dups
        q["dup_count"] = len(dups)
        if not dups:
            best = max(((difflib.SequenceMatcher(None, n, bn).ratio(), bid)
                        for bid, bn in bank_norms), default=(0, None))
            if best[0] >= 0.85:
                near.append([q["id"], best[1], round(best[0], 3)])
    json.dump(allq, open(os.path.join(BASE, "samples-all.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    json.dump(meta, open(os.path.join(RAW, "meta.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    os.makedirs("/tmp/ipas", exist_ok=True)
    json.dump(near, open(os.path.join(BASE, "near-dups.json"), "w"), ensure_ascii=False)
    print("total", len(allq), Counter((q["level"], q["subject"]) for q in allq))
    print("answers", Counter(q["answer_index"] for q in allq))
    print("bad:", [q["id"] for q in allq
                   if len(q["options"]) != 4 or not all(q["options"]) or not q["question"]])
    print("exact dups:", [(q["id"], q["duplicate_of"]) for q in allq if q["dup_count"]])
    print("near>=0.85 non-exact:", near)
    print("has_image:", [q["id"] for q in allq if q["has_image"]])

if __name__ == "__main__":
    main()
