# How to Translate — Style & Rules

Working guide for translating **"Endless Winter: My Camp Gets Infinite Upgrades"** from Chinese to English. Read this together with `GLOSSARY.md`.
The glossary is binding for every name and term; this file covers *how* to render prose.

## 0. The main points to always preserve
1. **The extreme cold.** The setting is an endless winter where temperatures drop to -70°C and daylight is even colder than the night. Keep the atmosphere bleak and desperate.
2. **System Prompts.** The MC's cheat is the Camp System (營地系統). System messages should feel mechanical and objective.
3. **The MC is pragmatic and calm.** He was a terminal patient (ALS/Lou Gehrig's disease) in his past life. He is excited to have a healthy body and handles crises logically. 

## 1. Brackets — the hard rule
- The source wraps **system messages** in `【 】`. **Never** use `【 】` in the output.
  Use square brackets **`[ ]`** instead.
  - `【遭遇毀滅性破壞，營地系統重建...】` → `[Catastrophic destruction encountered. Camp System reconstructing...]`
- The source wraps **dialogue** in `「 」` or `“ ”`. Render as normal English **double quotes** `" "`.

## 2. Names & terms
- Follow `GLOSSARY.md` exactly. Character names stay in pinyin (Xia Hong, Xia Chuan).
- If a new camp, power level, or system building appears, translate to a fitting English term and flag it in your handoff notes to add to the glossary.

## 3. Register & voice
- Modern, natural web-novel English.
- Preserve one-line paragraph rhythm. Web novels use lots of short paragraphs and single-line beats — keep them short; don't merge into dense blocks.

## 4. Formatting of each output file
Each chapter is a Markdown file named `Chapter_000N.md` (matches `build_epub.py`), shaped as:

```
# Chapter N: <translated chapter title>

<prose…>
```

- First line is an `#` H1 with the translated chapter title.
- Blank line between every paragraph (mirrors the source's spacing).

## 5. Fidelity
- Faithful translation, not localization. Don't invent details or Westernize names.

## 6. Workflow
1. Read the source chapter in `.source_extract/Ch_000N.txt`.
2. Translate using `GLOSSARY.md` + these rules.
3. Write `Chapter_000N.md` in the repo root.
4. Note any new terms encountered for the glossary.
