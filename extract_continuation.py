"""One-off: extract the continuation EPUB (chapters 100-300, keyed by
source label rather than reading order, since this EPUB's own SEQNUM
restarts at 0 and does not continue from the main 1-100 EPUB).
"""
import re
import zipfile
from pathlib import Path

PROJECT = Path(r"C:\Users\crist\Novers\Summoning Weakest Demon Pact Talent")
SOURCE = PROJECT / ".source_extract" / "Summoning Weakest Demon Pact Talent Continuation.epub"
OUT_DIR = PROJECT / ".source_extract"

H1_RE = re.compile(r"<h1[^>]*>(.*?)</h1>", re.S)
BODY_RE = re.compile(r"<body[^>]*>(.*?)</body>", re.S)
TAG_RE = re.compile(r"<[^>]+>")

DEC = ("\u2460-\u24bf\u2600-\u27bf"
       "\U0001D400-\U0001D7FF\U0001F000-\U0001FFFF"
       "\u0600-\u06ff\u0b80-\u0bff"
       "\u2022\u2580-\u25ff\u2190-\u21ff\u2b00-\u2bff")
SANDWICH_RE = re.compile(rf"[{DEC}][^\n]*[{DEC}]")
STRAY_DEC_RE = re.compile(rf"[{DEC}]+")

EXOTIC = ("\u0100-\u024f\u0250-\u02af\u02b0-\u02ff"
          "\u1d00-\u1dbf"
          "\u0370-\u03ff\u0400-\u04ff"
          "\uff21-\uff3a\uff41-\uff5a")
OBF_RE = re.compile(rf"[A-Za-z0-9.\u00b7\u02d9]*[{EXOTIC}][A-Za-z0-9.\u00b7\u02d9{EXOTIC}]*")
URL_AD_RE = re.compile(
    r"\b[A-Za-z0-9][A-Za-z0-9.\-]*\.(?:com|net|cc|cn|org|book|xyz|top|vip|club)(?:/[^\s]*)?",
    re.I)
MASKED_URL_RE = re.compile(r"(?i)www\.[_*.\-]{2,}\.?(?:com|net|cc|cn|org)")
MASKED_EMAIL_RE = re.compile(r"\b[\w.+-]+@[A-Za-z]{1,4}\.(?:com|net|cn|cc)\b")
CJK_EMAIL_RE = re.compile(r"[\w.+-]+@[\u4e00-\u9fff]{1,4}\.(?:com|net|cn|cc)")

AD_TEXT = ["\u8a18\u4f4f\u9996\u767c\u7db2\u7ad9\u57df\u540d", "\u8a18\u4f4f\u672c\u7ad9\u57df\u540d", "\u8acb\u8a18\u4f4f\u672c\u7ad9", "\u9996\u767c\u7db2\u7ad9\u57df\u540d",
           "\u7db2\u7ad9\u57df\u540d", "GOOGLE\u641c\u7d22TWKAN", "\u767e\u5ea6\u641c\u7d22", "\u8acb\u8a18\u4f4f", "\u672c\u7ad9\u57df\u540d"]
PARA_DROP = ["\u5168\u7db2\u9996\u767c", "\u5168\u7f51\u9996\u53d1",
             "\u53f0\u7063\u5c0f\u8aaa\u7db2", "\u53f0\u7063\u5c0f\u8aac\u7db2", "\u81fa\u7063\u5c0f\u8aaa\u7db2", "\u81fa\u7063\u5c0f\u8aac\u7db2", "\u53f0\u6e7e\u5c0f\u8bf4\u7f51",
             "\u7121\u932f\u7ae0\u7bc0", "\u7121\u4e82\u5e8f\u7ae0\u7bc0", "\u89c0\u770b\u6700\u5feb\u7684\u7ae0\u7bc0"]
AD_CLAUSE_RE = re.compile(
    r"\u8a18\u4f4f\u6211\u5011\u7684\u57df\u540d[\uff1a:][^\u3002]*\u3002|\u8a18\u4f4f\u9019\u500b\u57df\u540d[\uff1a:][^\u3002]*\u3002|\u8a18\u4f4f\u9019\u500b\u540d\u5b57[\uff1a:][^\u3002]*\u3002|"
    r"\u8a18\u4f4f\u672c\u7ad9\u57df\u540d[\uff1a:]?[^\u3002]*\u3002|[^\u3002\uff0c\uff01\uff1f]{0,10}\u7cbe\u5f69\u96a8\u6642\u53ef\u8b80\u3002?|\u597d\u66f8\u4e0d\u8ff7\u8def\u3002?")
BRACKET_AD_RE = re.compile(
    r"[\u3010(\uff08][^\u3011)\uff09]*(?:\u53f0\u7063\u5c0f\u8aaa\u7db2|\u53f0\u7063\u5c0f\u8aac\u7db2|\u81fa\u7063\u5c0f\u8aaa\u7db2|\u81fa\u7063\u5c0f\u8aac\u7db2|\u85cf\u66f8|\u8d85\u65b9\u4fbf|"
    r"\u7db2\u7ad9\u57df\u540d|\u9996\u767c\u7db2\u7ad9|\u641c\u7d22\u5f15\u64ce|\u8acb\u8a18\u4f4f\u672c\u7ad9|\u89c0\u770b\u6700\u5feb|\u8b80\u53f0\u7063\u5c0f\u8aaa)[^\u3011)\uff09]*[\u3011)\uff09]")
PUNCT_ONLY = re.compile(r"^[\s\u3002\uff0e.\u2026\uff0c,\u3001\uff01!\uff1f?~\uff5e\-\u2014()\uff08\uff09\u3000]*$")


def label_from_name(name):
    nums = re.findall(r"\d+", Path(name).name)
    return int(nums[1]) if len(nums) >= 2 else None


def parse_chapter(raw):
    bm = BODY_RE.search(raw)
    src = bm.group(1) if bm else raw
    m = H1_RE.search(src)
    title = TAG_RE.sub("", m.group(1)).strip() if m else ""
    body = re.sub(r"<h1[^>]*>.*?</h1>", "", src, flags=re.S)
    body = re.sub(r"<script[^>]*>.*?</script>", "", body, flags=re.S | re.I)
    body = re.sub(r"<style[^>]*>.*?</style>", "", body, flags=re.S | re.I)
    body = re.sub(r"<br\s*/?>", "\n", body)
    body = TAG_RE.sub("", body)
    body = (body.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
            .replace("&nbsp;", " ").replace("&#160;", " ").replace("\xa0", " "))
    body = SANDWICH_RE.sub("", body)
    body = STRAY_DEC_RE.sub("", body)
    body = OBF_RE.sub("", body)
    body = URL_AD_RE.sub("", body)
    body = MASKED_URL_RE.sub("", body)
    body = MASKED_EMAIL_RE.sub("", body)
    body = CJK_EMAIL_RE.sub("", body)
    body = AD_CLAUSE_RE.sub("", body)
    body = BRACKET_AD_RE.sub("", body)
    paras = []
    for chunk in re.split(r"\n{2,}", body):
        if any(s in chunk for s in PARA_DROP):
            continue
        p = chunk.strip()
        for ad in AD_TEXT:
            p = p.replace(ad, "")
        p = p.strip()
        if not p or PUNCT_ONLY.match(p):
            continue
        paras.append(p)
    while paras and title and paras[0] == title:
        paras = paras[1:]
    return title, paras


def main():
    with zipfile.ZipFile(SOURCE) as z:
        files = [n for n in z.namelist() if (n.endswith(".xhtml") or n.endswith(".html"))
                 and "Cover" not in n and "Information" not in n]
        chapters = {}
        for name in files:
            label = label_from_name(name)
            raw = z.read(name).decode("utf-8", "replace")
            title, paras = parse_chapter(raw)
            if paras:
                text = (title + "\n\n" + "\n\n".join(paras)) if title else "\n\n".join(paras)
                chapters[label] = text

    labels = sorted(chapters)
    print(f"Continuation covers labels {labels[0]}-{labels[-1]} ({len(labels)} chapters)")

    # Verify overlap chapter (100) matches existing Ch_0100.txt
    overlap_path = OUT_DIR / "Ch_0100.txt"
    if 100 in chapters and overlap_path.exists():
        existing = overlap_path.read_text(encoding="utf-8")
        new = chapters[100]
        match = existing.strip() == new.strip()
        print(f"Overlap check (label 100 vs existing Ch_0100.txt): {'MATCH' if match else 'MISMATCH'}")
        if not match:
            print(f"  existing len={len(existing)} new len={len(new)}")

    written = 0
    for label in labels:
        if label <= 100:
            continue
        out = OUT_DIR / f"Ch_{label:04d}.txt"
        out.write_text(chapters[label], encoding="utf-8")
        written += 1

    print(f"Wrote {written} new chapters (labels 101-{labels[-1]})")


if __name__ == "__main__":
    main()
