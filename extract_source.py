"""Extract Traditional Chinese chapters from the source EPUB (reading order).

Usage:
  python extract_source.py <start_ch> <end_ch>
  python extract_source.py --all
  python extract_source.py --force <start> <end>

Writes ./.source_extract/Ch_NNNN.txt for each chapter (4-digit zero-pad).

EPUB structure:
  Built by WebToEpub from twkan.com. One XHTML file per chapter:
      OEBPS/Text/SEQNUM[_]CHAPNUM[_SUFFIX].xhtml
  Output is numbered by READING ORDER (SEQNUM, unique+monotonic), not by the
  source 第N章 label, because twkan labels are unreliable (dupes, blanks,
  leaked timestamps, Chinese-numeral titles, many/all unlabeled files). Files
  with no label are kept. Original label + title go to _chapter_index.tsv.

  Cleanup removes: <head><title> leak, repeated title line, script/style,
  symbol/emoji/math/block decorations, decoration-sandwiched obfuscated
  domains, exotic-letter obfuscated domains, plain-ASCII URL ads, masked
  ad-domain placeholders (www._____.com style), masked/CJK-disguised ad
  email placeholders (word@XX.com, word@[CJK][CJK].com), bracketed
  【...域名...】 / (...臺灣小說網...) spam, and plain-Chinese ad clauses -
  while keeping legit LitRPG 【系統...】 messages and story words (域名 etc).

  Source: twkan.com/book/64353.html. Author: It's JoJo!. Traditional
  Chinese. Main EPUB covers ch 1-100 (all labeled, no duplicates,
  reading-order numbering, run via this script).

  Chapters 101-300 come from a second "continuation" EPUB whose own
  internal SEQNUM restarts at 0 instead of continuing from the main
  file, so it cannot be run through this script directly - it was
  extracted by a one-off script keyed on source label (2nd integer in
  filename) instead of reading order. Label 100 overlap between the
  two EPUBs was verified byte-identical before merging. Both raw
  EPUBs are kept in .source_extract/ for reference.
"""
import argparse
import re
import sys
import zipfile
from pathlib import Path

SOURCE = Path(".source_extract") / "Endless Winter My Camp Gets Infinite Upgrades.epub"
OUT_DIR = Path(".source_extract")

H1_RE = re.compile(r"<h1[^>]*>(.*?)</h1>", re.S)
BODY_RE = re.compile(r"<body[^>]*>(.*?)</body>", re.S)
TAG_RE = re.compile(r"<[^>]+>")

DEC = ("①-Ⓙ☀-➿"
       "\U0001D400-\U0001D7FF\U0001F000-\U0001FFFF"
       "؀-ۿ஀-௿"
       "•▀-◿←-⇿⬀-⯿")
SANDWICH_RE = re.compile(rf"[{DEC}][^\n]*[{DEC}]")
STRAY_DEC_RE = re.compile(rf"[{DEC}]+")

EXOTIC = ("Ā-ɏɐ-ʯʰ-˿"
          "ᴀ-ᶿ"
          "Ͱ-ϿЀ-ӿ"
          "Ａ-Ｚａ-ｚ")
OBF_RE = re.compile(rf"[A-Za-z0-9.·˙]*[{EXOTIC}][A-Za-z0-9.·˙{EXOTIC}]*")
URL_AD_RE = re.compile(
    r"\b[A-Za-z0-9][A-Za-z0-9.\-]*\.(?:com|net|cc|cn|org|book|xyz|top|vip|club)(?:/[^\s]*)?",
    re.I)
MASKED_URL_RE = re.compile(r"(?i)www\.[_*.\-]{2,}\.?(?:com|net|cc|cn|org)")
MASKED_EMAIL_RE = re.compile(r"\b[\w.+-]+@[A-Za-z]{1,4}\.(?:com|net|cn|cc)\b")
CJK_EMAIL_RE = re.compile(r"[\w.+-]+@[一-鿿]{1,4}\.(?:com|net|cn|cc)")

AD_TEXT = ["記住首發網站域名", "記住本站域名", "請記住本站", "首發網站域名",
           "網站域名", "GOOGLE搜索TWKAN", "百度搜索", "請記住", "本站域名"]
PARA_DROP = ["全網首發", "全网首发",
             "台灣小說網", "台灣小説網", "臺灣小說網", "臺灣小説網", "台湾小说网",
             "無錯章節", "無亂序章節", "觀看最快的章節"]
AD_CLAUSE_RE = re.compile(
    r"記住我們的域名[：:][^。]*。|記住這個域名[：:][^。]*。|記住這個名字[：:][^。]*。|"
    r"記住本站域名[：:]?[^。]*。|[^。，！？]{0,10}精彩隨時可讀。?|好書不迷路。?")
BRACKET_AD_RE = re.compile(
    r"[【(（][^】)）]*(?:台灣小說網|台灣小説網|臺灣小說網|臺灣小説網|藏書|超方便|"
    r"網站域名|首發網站|搜索引擎|請記住本站|觀看最快|讀台灣小說)[^】)）]*[】)）]")
PUNCT_ONLY = re.compile(r"^[\s。．.…，,、！!？?~～\-—()（）　]*$")


def seq_from_name(name: str) -> int:
    return int(re.findall(r"\d+", Path(name).name)[0])


def src_label_from_name(name: str):
    nums = re.findall(r"\d+", Path(name).name)
    return int(nums[1]) if len(nums) >= 2 else None


def parse_chapter(raw: str):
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


def load_chapters(z):
    files = []
    for name in z.namelist():
        if not (name.endswith(".xhtml") or name.endswith(".html")):
            continue
        if "Cover" in name or "cover" in name or "Information" in name:
            continue
        files.append(name)
    files.sort(key=seq_from_name)
    chapters = []
    for name in files:
        raw = z.read(name).decode("utf-8", "replace")
        title, paras = parse_chapter(raw)
        if paras:
            text = (title + "\n\n" + "\n\n".join(paras)) if title else "\n\n".join(paras)
            chapters.append((src_label_from_name(name), title, text))
    return chapters


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("start", type=int, nargs="?")
    ap.add_argument("end", type=int, nargs="?")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    if not SOURCE.exists():
        sys.exit(f"Source EPUB not found at {SOURCE}")
    OUT_DIR.mkdir(exist_ok=True)

    with zipfile.ZipFile(SOURCE) as z:
        chapters = load_chapters(z)
    if not chapters:
        sys.exit("No chapters parsed - EPUB layout may have changed")

    total = len(chapters)
    index_lines = ["out_chapter\tsrc_label\ttitle"]
    for i, (src_label, title, _) in enumerate(chapters, start=1):
        index_lines.append(f"{i}\t{src_label if src_label is not None else ''}\t{title[:80]}")
    (OUT_DIR / "_chapter_index.tsv").write_text(
        "\n".join(index_lines) + "\n", encoding="utf-8")

    if args.all:
        wanted = range(1, total + 1)
    else:
        if args.start is None or args.end is None:
            sys.exit("Provide <start> <end> or use --all")
        wanted = range(args.start, args.end + 1)

    ok = skipped = 0
    out_of_range = []
    for n in wanted:
        if n < 1 or n > total:
            out_of_range.append(n)
            continue
        out = OUT_DIR / f"Ch_{n:04d}.txt"
        if out.exists() and not args.force and out.stat().st_size >= 100:
            skipped += 1
            continue
        out.write_text(chapters[n - 1][2], encoding="utf-8")
        ok += 1
        if ok % 400 == 0:
            print(f"  [{ok}] Ch{n}")

    print(f"\n[summary] extracted {ok}, skipped {skipped} "
          f"({total} chapters present; output numbered 1..{total} in reading order)")
    if out_of_range:
        print(f"[summary] requested but out of range: {out_of_range[:15]}"
              f"{'...' if len(out_of_range) > 15 else ''}")


if __name__ == "__main__":
    main()
