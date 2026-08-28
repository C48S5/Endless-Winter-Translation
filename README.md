# Endless Winter: My Camp Gets Infinite Upgrades

Fan English translation of the Chinese web novel *寒冬世界* (Endless Winter / Endless Winter World).

It's a post-apocalyptic / LitRPG story: the world has been plunged into an endless winter where daytime is colder than nighttime, and terrifying Cold Beasts roam. The protagonist Xia Hong transmigrates into this harsh world with an overpowered Camp System (營地系統) that allows him to upgrade camp structures endlessly.

- **Original title:** 寒冬世界 (Endless Winter)
- **Source language:** Chinese → **English**
- **Status:** Setting up.

## Read the chapters

| # | Title |
|---|---|
| 1 | [Chapter 1](Chapter_0001.md) |

*(Add more chapters as they are translated)*

## Translation reference

- **[GLOSSARY.md](GLOSSARY.md)** — the binding term map. 
- **[TRANSLATION_GUIDE.md](TRANSLATION_GUIDE.md)** — the "how to translate" rules and house style.

## Repository layout

```
Chapter_0001.md …                   Translated chapters (source for the EPUB)
GLOSSARY.md                         CN→English term map
TRANSLATION_GUIDE.md                Style & formatting rules
build_epub.py                       Builds an EPUB from the Chapter_*.md files
extract_source.py                   Extracts raw chapters from the source EPUB
extract_continuation.py             Extracts the continuation-volume chapters
cleanup_mtl.py                      MTL cleanup helper
.source_extract/                    Raw Chinese source (Ch_0001.txt …); *.epub git-ignored
```

## Building the EPUB
`build_epub.py` reads the `Chapter_*.md` files in reading order and produces an EPUB.
```bash
pip install ebooklib markdown
python build_epub.py
```
