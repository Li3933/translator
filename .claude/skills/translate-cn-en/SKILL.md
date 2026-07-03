---
name: translate-cn-en
description: Translate a Chinese-language article into English and export a polished PDF. Use when the user gives a Chinese article (file path, URL, or pasted text) and wants an English version. Handles images that contain Chinese text by downloading them, extracting and translating the content with vision, redrawing diagrams as English SVGs, and assembling everything into one PDF.
---

# Translate Chinese Article → English PDF

Translate a Chinese article into natural English and produce a single PDF. Inline
images that contain Chinese text are downloaded, read with vision, translated, and —
when they are diagrams/charts — redrawn as English-labeled SVGs so no Chinese remains
in the output.

## Inputs

The user supplies one of:
- A **file** (`.md`, `.html`, `.txt`, `.docx` → ask them to export to text/md if needed)
- A **URL** to an article
- **Pasted text**

If the source is ambiguous, ask which one. Pick an output path next to the source
(e.g. `article.en.pdf`) unless the user specifies one.

## Workflow

Do these steps in order. Create a working directory `./_translate_work/` to hold
downloaded images and generated SVGs.

### 1. Acquire the source

- **URL**: fetch with `WebFetch` to get readable content, and also `curl -L -o
  _translate_work/source.html "<url>"` to keep the raw HTML so you can find the real
  `<img src>` URLs. Resolve relative image URLs against the page URL.
- **File**: read it directly.
- Record the **base URL** (for a web article) so relative image paths can be resolved.

### 2. Extract structure

Build an ordered list of content blocks: headings, paragraphs, lists, tables, code
blocks, and images. Preserve the original reading order — the PDF must mirror the
article's flow.

### 3. Translate the text

Translate all Chinese prose into fluent, natural English. Guidelines:
- Translate **meaning**, not word-for-word. Keep a professional, readable tone.
- Leave code, commands, math, URLs, and proper nouns/brand names that are normally
  kept in their original form unchanged. Romanize names where there's a standard form.
- Keep technical terms accurate; add a short `(original term)` in parentheses only when
  the translation is genuinely ambiguous.
- Preserve structure: headings stay headings, lists stay lists, tables stay tables.

### 4. Handle every image

For each image in the article:

1. **Download** it into the working dir:
   ```
   curl -L -o _translate_work/img_<n>.<ext> "<resolved image url>"
   ```
   (For a local source, copy the referenced file in instead.)
2. **Read** the downloaded image with the `Read` tool so you can see it. Determine:
   - Does it contain Chinese text? If **no** → reuse the original image as-is in the PDF.
   - Is it a **photo/screenshot** (not redrawable) vs. a **diagram/chart/flowchart/table**?
3. **If it contains Chinese text:**
   - **Diagram / chart / flowchart / labeled figure** → **redraw it as an SVG** that
     faithfully reproduces the layout (boxes, arrows, axes, nodes, connections,
     relative positions, colors) but with **all text translated to English**. Save to
     `_translate_work/fig_<n>.svg`. See "SVG diagram guidelines" below.
   - **Photo / screenshot / non-redrawable raster** → keep the original image, and add
     an English **caption** beneath it that translates the visible Chinese text and
     summarizes what the image shows (e.g. `Figure N: <translated caption>`).
4. Note which output to use for this image (English SVG, or original + caption) so step 5
   can place it correctly.

### 5. Assemble the HTML document

Write `_translate_work/output.html` — a clean, self-contained English document.

- Inline each redrawn SVG **directly** in the HTML (`<svg>…</svg>`) so it renders
  crisply and needs no external file.
- Embed kept raster images with an absolute `file://` path or a `data:` URI, followed by
  their English caption.
- Use the CSS template below for print-quality typography and correct page breaks.
- Put the article title at the top; add a small footer line:
  `Translated from Chinese · <source name/URL> · <today's date>`.

Use this as the document skeleton (adapt content, keep the `<style>`):

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<style>
  @page { size: A4; margin: 20mm 18mm; }
  body { font-family: "Georgia","Times New Roman",serif; font-size: 11.5pt;
         line-height: 1.6; color: #1a1a1a; }
  h1 { font-size: 22pt; margin: 0 0 4pt; }
  h2 { font-size: 16pt; margin: 20pt 0 6pt; border-bottom: 1px solid #ddd; padding-bottom: 3pt; }
  h3 { font-size: 13pt; margin: 16pt 0 4pt; }
  p  { margin: 0 0 9pt; text-align: justify; }
  ul,ol { margin: 0 0 9pt 1.2em; }
  code,pre { font-family: "Consolas","Courier New",monospace; font-size: 10pt;
             background:#f5f5f5; }
  pre { padding: 8pt; border-radius: 4px; overflow-wrap: anywhere; white-space: pre-wrap; }
  table { border-collapse: collapse; width: 100%; margin: 8pt 0; font-size: 10.5pt; }
  th,td { border: 1px solid #bbb; padding: 5pt 7pt; text-align: left; }
  th { background: #f0f0f0; }
  figure { margin: 12pt 0; text-align: center; break-inside: avoid; }
  figure svg, figure img { max-width: 100%; height: auto; }
  figcaption { font-size: 10pt; color: #555; margin-top: 5pt; font-style: italic; }
  .doc-footer { margin-top: 24pt; padding-top: 8pt; border-top: 1px solid #ccc;
                font-size: 9pt; color: #777; }
</style>
</head>
<body>
  <!-- translated content here; wrap each figure in <figure>…<figcaption>…</figcaption></figure> -->
  <div class="doc-footer">Translated from Chinese · {source} · {date}</div>
</body>
</html>
```

### 6. Render the PDF

First ensure the renderer is installed (only does work the first time):
```
python .claude/skills/translate-cn-en/scripts/setup.py
```
Then convert:
```
python .claude/skills/translate-cn-en/scripts/html_to_pdf.py _translate_work/output.html <output>.pdf
```

### 7. Report

Tell the user the output path and give a short summary: number of sections translated,
number of images handled, and how many were redrawn as SVG vs. kept as captioned
originals. Mention anything you couldn't translate confidently.

## SVG diagram guidelines

When redrawing a Chinese diagram as an English SVG:
- **Reproduce the structure faithfully**: same boxes/nodes, same arrows and direction,
  same relative positions and groupings, same approximate colors. The reader should
  recognize it as the same figure.
- Set an explicit `viewBox` and use `<rect>`, `<line>`/`<path>` (with arrowhead markers),
  `<text>`, `<circle>`, etc. Define an arrowhead `<marker>` once and reuse it.
- Use a sans-serif font for labels (`font-family="Arial, sans-serif"`). Keep English
  labels short so they fit their boxes; shrink font or widen boxes as needed to avoid
  overflow. Center text in boxes.
- For charts (bar/line/pie): recreate axes, ticks, series, and a legend with translated
  labels; approximate the data values from the original visual.
- Do **not** leave any Chinese characters in the SVG.
- Keep SVGs reasonably sized (full-width figures ~`viewBox="0 0 800 ..."`).

## Notes & fallbacks

- If `setup.py` cannot install Playwright/Chromium (offline, restricted), fall back to
  opening `output.html` and using the OS print-to-PDF, or tell the user the HTML is ready
  at `_translate_work/output.html` and ask how they'd like to convert it.
- For long articles, translate section by section to maintain quality; assemble the full
  HTML at the end.
- Keep the `_translate_work/` directory so the user can inspect intermediate images,
  SVGs, and the HTML. Mention it in the final report.
- If an image URL 404s or download fails, note it and keep a placeholder caption rather
  than aborting the whole job.
