"""Build an EPUB from Chapter_NNNN.md files in this directory."""
import re
from pathlib import Path
from ebooklib import epub
import markdown as md

ROOT = Path(__file__).parent
TITLE = "Summoning Is the Weakest? Max Out the Demon Pact Talent at the Start."
AUTHOR = "It's JoJo! (Translated)"
LANGUAGE = "en"
IDENTIFIER = "summoning-weakest-demon-pact-talent-en"

CSS = """
body { font-family: Georgia, serif; line-height: 1.6; margin: 1em; }
h1 { text-align: center; margin-top: 2em; margin-bottom: 1em; font-size: 1.4em; }
p { text-align: justify; text-indent: 1.2em; margin: 0.4em 0; }
hr { border: none; border-top: 1px solid #999; margin: 2em auto; width: 40%; }
blockquote { font-style: italic; margin: 1em 2em; color: #444; }
"""

def chapter_sort_key(path: Path) -> int:
    m = re.search(r"Chapter_(\d+)", path.stem)
    return int(m.group(1)) if m else 0

def extract_title(text: str, fallback: str):
    lines = text.splitlines()
    title = fallback
    body_start = 0
    for i, line in enumerate(lines):
        if line.startswith("# "):
            title = line[2:].strip()
            body_start = i + 1
            break
    body = "\n".join(lines[body_start:]).lstrip("\n")
    return title, body

def build() -> Path:
    book = epub.EpubBook()
    book.set_identifier(IDENTIFIER)
    book.set_title(TITLE)
    book.set_language(LANGUAGE)
    book.add_author(AUTHOR)

    style = epub.EpubItem(uid="style", file_name="style/style.css",
                          media_type="text/css", content=CSS)
    book.add_item(style)

    chapter_files = sorted(ROOT.glob("Chapter_*.md"), key=chapter_sort_key)
    spine = ["nav"]
    toc = []
    for path in chapter_files:
        num = chapter_sort_key(path)
        raw = path.read_text(encoding="utf-8")
        title, body = extract_title(raw, f"Chapter {num}")
        html_body = md.markdown(body, extensions=["extra"])
        full_html = (
            f'<html xmlns="http://www.w3.org/1999/xhtml">'
            f'<head><title>{title}</title>'
            f'<link rel="stylesheet" type="text/css" href="style/style.css"/>'
            f'</head><body><h1>{title}</h1>{html_body or "<p></p>"}</body></html>'
        )
        item = epub.EpubHtml(title=title, file_name=f"chap_{num:04d}.xhtml", lang=LANGUAGE)
        item.content = full_html
        item.add_item(style)
        book.add_item(item)
        spine.append(item)
        toc.append(item)

    book.toc = tuple(toc)
    book.add_item(epub.EpubNcx())
    book.add_item(epub.EpubNav())
    book.spine = spine
    out = ROOT / "Summoning_Weakest_Demon_Pact_Talent.epub"
    epub.write_epub(str(out), book)
    print(f"Wrote {out} with {len(chapter_files)} chapters")
    return out

if __name__ == "__main__":
    build()
