#!/usr/bin/env python3
# 個人練習使用。檢查經濟部 iPAS 官方是否釋出新的 AIAP 歷屆公告試題，
# 與 repo 已收錄清單（sources/official-links.md）比對，輸出有無新梯次報告。
# 機制說明見 docs/auto-update.md。本腳本只負責「發現與下載新檔」，
# 不解析、不合併、不改寫題庫正本 data/questions-full.json；
# 新題併入前必須人工/agent 驗證答案與題數對帳（見 AGENTS.md 更新流程）。
#
# 用法：
#   python3 scripts/fetch_new_questions.py --check        # 只檢查不下載（dry-run）
#   python3 scripts/fetch_new_questions.py                # 檢查並下載新檔到 work/new-questions/
#   python3 scripts/fetch_new_questions.py --check --json report.json --report report.md
# 離開碼：0=檢查完成（不論有無新題）；1=檢查失敗（網路/解析錯誤，明確報錯）；
#         加 --fail-on-new 時，有新題離開碼為 2（供排程判斷）。
# 路徑約定：repo 根目錄由本檔位置推得；下載目錄預設 <repo>/work/new-questions/
# （work/ 已列入 .gitignore），亦可以環境變數 IPAS_WORKDIR 指定 work 目錄。
"""Check iPAS official learning resources for new AIAP past-exam PDFs.

Primary source: official resource API (documented in docs/search-official-api.md)
  GET https://www.ipas.org.tw/api/proxy/api/certification/AIAP/resource
  -> data.resource.{pasts,guides,samples,...}
Fallback source: official learning-resources page HTML
  https://ipd.nat.gov.tw/ipas/certification/AIAP/learning-resources
  (page may only expose the default year, so fallback results are flagged
  incomplete: known files absent from the page are reported as warnings,
  never as proof that nothing new exists.)

Known files come from sources/official-links.md (28 official PDFs).
Matching normalises filenames by stripping the upload-timestamp suffix
(_YYYYMMDDHHMMSS) so display names and direct-link names compare equal.
"""
import argparse
import hashlib
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

API_URL = "https://www.ipas.org.tw/api/proxy/api/certification/AIAP/resource"
PAGE_URL = "https://ipd.nat.gov.tw/ipas/certification/AIAP/learning-resources"
UPLOADS_BASE = "https://www.ipas.org.tw/api/proxy/"
USER_AGENT = "ipas-aiap-exam-practice/fetch_new_questions (+https://www.ipas.org.tw)"
TIMEOUT = 30

REPO_ROOT = Path(__file__).resolve().parent.parent
KNOWN_LIST = REPO_ROOT / "sources" / "official-links.md"


def normalize_name(name: str) -> str:
    """Strip timestamp suffix / announcement-date tag / whitespace so display & link names match."""
    base = urllib.parse.unquote(name).strip()
    base = base.rsplit("/", 1)[-1]
    base = re.sub(r"_\d{14}(?=\.pdf$)", "", base, flags=re.I)
    # Official 114-series files carry a "(當次試題公告114.11.20)" display tag that the
    # timestamped storage URL lacks (it ends "...公告114_20251226000442.pdf").
    base = re.sub(r"\(當次試題公告[^)]*?(?:\)|(?=\.pdf$))", "", base)
    base = re.sub(r"\s+", "", base)
    return base.lower()


def known_files() -> dict:
    """Parse sources/official-links.md -> {normalized_name: url}."""
    if not KNOWN_LIST.exists():
        raise SystemExit(f"錯誤：找不到已收錄清單 {KNOWN_LIST}")
    text = KNOWN_LIST.read_text(encoding="utf-8")
    known = {}
    for url in re.findall(r"https?://[^\s|)]+\.pdf", text):
        known[normalize_name(url)] = url
    if not known:
        raise SystemExit("錯誤：sources/official-links.md 未解析出任何 PDF 連結，清單格式可能已變")
    return known


def http_get(url: str) -> bytes:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/json, text/html;q=0.9, */*;q=0.8",
            "Referer": PAGE_URL,
        },
    )
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        return resp.read()


def absolutize(url: str) -> str:
    if url.startswith("http://") or url.startswith("https://"):
        return url
    return urllib.parse.urljoin(UPLOADS_BASE, url.lstrip("/"))


def collect_api_entries(node, category=""):
    """Recursively collect PDF entries from the resource API payload."""
    entries = []
    if isinstance(node, dict):
        url = node.get("url") or node.get("file") or node.get("href")
        name = node.get("name") or node.get("title") or ""
        has_pdf_url = isinstance(url, str) and url.lower().split("?")[0].endswith(".pdf")
        if has_pdf_url:
            entries.append({
                "category": category or "unknown",
                "name": name or urllib.parse.unquote(url.rsplit("/", 1)[-1]),
                "url": absolutize(url),
            })
        # A file object's `name` is a display label, not a link: don't turn it
        # into a second entry (the 114-series names differ from their URL name).
        consumed = {"url", "file", "href", "name", "title"} if has_pdf_url else ()
        for key, value in node.items():
            if key in consumed:
                continue
            entries.extend(collect_api_entries(value, key if key in
                                               ("pasts", "guides", "samples", "books") else category))
    elif isinstance(node, list):
        for item in node:
            entries.extend(collect_api_entries(item, category))
    elif (isinstance(node, str) and "/" in node
          and node.lower().split("?")[0].endswith(".pdf")):
        entries.append({
            "category": category or "unknown",
            "name": urllib.parse.unquote(node.rsplit("/", 1)[-1]),
            "url": absolutize(node),
        })
    return entries


def fetch_official():
    """Return (entries, source_label, complete, warnings). Raise on total failure."""
    warnings = []
    # Primary: official resource API (full catalogue across years).
    try:
        payload = json.loads(http_get(API_URL).decode("utf-8"))
        resource = (payload.get("data") or {}).get("resource") or payload.get("data") or {}
        entries = collect_api_entries(resource)
        pasts = [e for e in entries if e["category"] == "pasts"]
        if pasts:
            return entries, f"官方 resource API（{API_URL}）", True, warnings
        warnings.append("官方 API 有回應但未解析出歷屆試題（pasts 為空），改用學習資源頁備援")
    except Exception as exc:  # network, HTTP, JSON errors all reported, not hidden
        warnings.append(f"官方 API 檢查失敗（{type(exc).__name__}: {exc}），改用學習資源頁備援")

    # Fallback: learning-resources page HTML (may expose default year only).
    try:
        html = http_get(PAGE_URL).decode("utf-8", errors="replace")
    except Exception as exc:
        raise RuntimeError(
            f"官方來源全部檢查失敗：API 與學習資源頁皆無法取得（{type(exc).__name__}: {exc}）。"
            "這是檢查失敗，不代表沒有新題，請稍後重跑或人工到官方頁確認。"
        ) from exc
    entries, seen = [], set()
    for href in re.findall(r"""(?:href|src)\s*=\s*["']([^"']+\.pdf[^"']*)["']""", html, re.I):
        url = absolutize(urllib.parse.unquote(href))
        key = normalize_name(url)
        if key not in seen:
            seen.add(key)
            entries.append({"category": "pasts", "name": url.rsplit("/", 1)[-1], "url": url})
    # SPA payloads embed more PDF URLs / filenames outside href attributes.
    unescaped = html.replace("\\/", "/")
    for url in re.findall(r"https?://[^\s\"']+\.pdf", unescaped):
        url = absolutize(urllib.parse.unquote(url))
        if not any(k in url for k in ("公告試題", "學習指引", "考試樣題", "勘誤")):
            continue  # 簡章等非題庫檔案不列入比對
        key = normalize_name(url)
        if key not in seen:
            seen.add(key)
            entries.append({"category": "pasts", "name": url.rsplit("/", 1)[-1], "url": url})
    for name in re.findall(r"[\w\u4e00-\u9fff()（）\- ]+\.pdf", html):
        name = re.sub(r"^下載\s*", "", name.strip())
        key = normalize_name(name)
        if "公告試題" in name and key not in seen:
            seen.add(key)
            entries.append({"category": "pasts", "name": name.strip(), "url": ""})
    if not entries:
        raise RuntimeError(
            "學習資源頁可取得但未解析出任何歷屆試題 PDF，官方頁面結構可能已改版；"
            "這是檢查失敗，不代表沒有新題，請人工到官方頁確認並更新本腳本解析邏輯。"
        )
    warnings.append("備援來源為學習資源頁 HTML，可能只涵蓋頁面預設年度，清單不完整；"
                    "已知檔案未出現僅作警告，不判定下架")
    return entries, f"官方學習資源頁（{PAGE_URL}，備援）", False, warnings


def download(entry, dest_dir: Path):
    if not entry["url"]:
        return {"name": entry["name"], "status": "無直連，未下載（請至官方學習資源頁手動下載）"}
    dest_dir.mkdir(parents=True, exist_ok=True)
    filename = urllib.parse.unquote(entry["url"].rsplit("/", 1)[-1])
    dest = dest_dir / filename
    if dest.exists():
        return {"name": filename, "status": f"已存在於 {dest}，略過"}
    data = http_get(entry["url"])
    if not data.startswith(b"%PDF"):
        return {"name": filename, "status": "下載內容不是 PDF，未存檔（官方連結可能已失效）"}
    dest.write_bytes(data)
    return {
        "name": filename,
        "status": f"已下載至 {dest}（{len(data):,} bytes，"
                  f"sha256 {hashlib.sha256(data).hexdigest()}）",
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="檢查 iPAS 官方是否有新的 AIAP 歷屆試題")
    ap.add_argument("--check", action="store_true", help="只檢查不下載（dry-run）")
    ap.add_argument("--json", metavar="PATH", help="另輸出 JSON 報告到 PATH")
    ap.add_argument("--report", metavar="PATH", help="另輸出 Markdown 報告到 PATH")
    ap.add_argument("--fail-on-new", action="store_true", help="有新題時離開碼為 2")
    args = ap.parse_args()

    known = known_files()
    try:
        entries, source, complete, warnings = fetch_official()
    except RuntimeError as exc:
        print(f"檢查失敗：{exc}", file=sys.stderr)
        return 1

    # Dedupe official entries by normalized name; focus on past exams,
    # but surface guide/sample changes too when the API provides them.
    official = {}
    for e in entries:
        official.setdefault(normalize_name(e["url"] or e["name"]), e)
    new = [e for k, e in official.items() if k not in known]
    new_pasts = [e for e in new if e["category"] == "pasts"]
    missing = [url for k, url in known.items() if k not in official] if complete else []

    lines = [
        "# iPAS AIAP 新考古題檢查報告",
        "",
        f"- 檢查時間（UTC）：{datetime.now(timezone.utc).isoformat(timespec='seconds')}",
        f"- 檢查來源：{source}",
        f"- 官方目前列出檔案：{len(official)} 份；repo 已收錄清單：{len(known)} 份",
        "- 結論：" + (
            f"發現新檔案 {len(new)} 份（歷屆試題 {len(new_pasts)} 份）" if new
            else "無新檔案，官方清單與已收錄清單一致" if complete
            else "備援清單範圍內無新檔案（清單不完整，不能證明官方無新檔，請以主要來源或人工確認為準）"
        ),
    ]
    for w in warnings:
        lines.append(f"- 警告：{w}")
    if new:
        lines += ["", "## 新檔案（尚未收錄）", ""]
        for e in sorted(new, key=lambda x: x["name"]):
            lines.append(f"- [{e['category']}] {e['name']}" + (f" — {e['url']}" if e["url"] else ""))
    if missing:
        lines += ["", "## 已收錄但官方清單未出現（可能下架，請人工確認）", ""]
        lines += [f"- {u}" for u in sorted(missing)]

    downloads = []
    if new and not args.check:
        work = Path(os.environ.get("IPAS_WORKDIR", REPO_ROOT / "work"))
        dest_dir = work / "new-questions"
        lines += ["", "## 下載結果", ""]
        for e in sorted(new_pasts, key=lambda x: x["name"]):
            try:
                result = download(e, dest_dir)
            except Exception as exc:
                result = {"name": e["name"], "status": f"下載失敗（{type(exc).__name__}: {exc}）"}
            downloads.append(result)
            lines.append(f"- {result['name']}：{result['status']}")
        lines += [
            "",
            "## 後續步驟（合併前必須人工/agent 驗證，不全自動寫入正本）",
            "",
            "1. 依 AGENTS.md「更新題庫流程」解析新 PDF（scripts/parse_*.py），逐份核對題數（歷屆每份 50 題）。",
            "2. 答案依官方答案欄逐題對齊，查官方勘誤／答案更正公告；新題補齊 explanation，附圖題標 has_image。",
            "3. 與既有題庫去重對帳（duplicate_of），更新總數與 README 對帳表、docs/inventory.md、sources/official-links.md。",
            "4. 驗證 data/questions-full.json（id 唯一、options 恰 4 個、answer_index 0–3、抽查回官方 PDF）後才算完成。",
        ]
    elif new and args.check:
        lines += ["", "（--check 模式：只檢查，未下載。移除 --check 可下載新歷屆試題至 work/new-questions/。）"]

    report = "\n".join(lines) + "\n"
    print(report)
    if args.report:
        Path(args.report).write_text(report, encoding="utf-8")
    if args.json:
        Path(args.json).write_text(json.dumps({
            "checked_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "source": source, "complete": complete, "warnings": warnings,
            "official_count": len(official), "known_count": len(known),
            "new": new, "new_pasts_count": len(new_pasts),
            "missing_known": missing, "downloads": downloads,
        }, ensure_ascii=False, indent=2), encoding="utf-8")
    return 2 if (args.fail_on_new and new) else 0


if __name__ == "__main__":
    raise SystemExit(main())
