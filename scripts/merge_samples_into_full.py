#!/usr/bin/env python3
# 個人練習使用。路徑約定：工作目錄預設為 repo 根目錄下的 work/（已列入 .gitignore），
# 亦可以環境變數 IPAS_WORKDIR 指定；work/ 內部佈局比照原始建置目錄
# （raw-beginner/、full/raw-*/、*-all.json、questions-*.json 等中間檔不進版控）。
"""Merge samples-all.json (beginner 70 + intermediate 45) into
questions-full.json. Idempotent: existing sample entries are replaced in
place (subject normalised by stripping the 科目N prefix, matching the
existing full-bank convention), new sample entries are appended in
samples-all order. Backup questions-full-1199.json.bak is the pre-merge
1,199-question bank and is never overwritten by this script."""
import json, os, re
from collections import Counter

BASE = os.path.join(os.environ.get("IPAS_WORKDIR", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "work")), "full")

def load(name):
    return json.load(open(os.path.join(BASE, name), encoding="utf-8"))

def main():
    full = load("questions-full.json")
    samples = load("samples-all.json")
    pos = {q["id"]: i for i, q in enumerate(full)}
    added, replaced = [], []
    for s in samples:
        item = dict(s)
        item["subject"] = re.sub(r"^科目\d\s*", "", item["subject"])
        if item["id"] in pos:
            if full[pos[item["id"]]] != item:
                replaced.append(item["id"])
            full[pos[item["id"]]] = item
        else:
            pos[item["id"]] = len(full)
            full.append(item)
            added.append(item["id"])
    ids = [q["id"] for q in full]
    assert len(ids) == len(set(ids)), "duplicate ids"
    bad = [q["id"] for q in full
           if len(q["options"]) != 4 or not all(q["options"])
           or not q["question"] or q["answer_index"] not in (0, 1, 2, 3)
           or not q["explanation"]]
    assert not bad, bad
    json.dump(full, open(os.path.join(BASE, "questions-full.json"), "w",
                         encoding="utf-8"), ensure_ascii=False, indent=1)
    print("total", len(full))
    print(Counter((q["level"], q["source_type"]) for q in full))
    print("added", len(added), added[:3], "..." if added else "")
    print("replaced-changed", replaced)

if __name__ == "__main__":
    main()
