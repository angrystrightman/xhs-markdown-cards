# XHS Markdown Cards

`xhs-markdown-cards` is a Codex skill for turning Markdown drafts into Xiaohongshu/XHS card assets: paginated Markdown, HTML/CSS, PNG images, PDF, contact sheet, and a visual QA report.

It is designed for text-heavy academic, technical, lab, and research-summary posts where exact wording, formulas, references, screenshots, and page layout matter.

## Why This Exists

Many Markdown-to-image workflows fail in predictable ways:

- browser print pagination splits related paragraphs, formulas, or figures;
- formulas show raw TeX instead of rendered math;
- BibTeX references become unreadable code blocks;
- screenshots are too large or clipped;
- titles overlap body text after wrapping;
- generated infographic tools may rewrite or hallucinate text.

This skill prefers deterministic HTML/CSS/browser rendering so that outputs can be inspected, debugged, and regenerated consistently.

The current workflow also emphasizes continuous reader-friendly pagination: a new heading does not automatically require a new card, references are usually given a readable final card, and thin pages should be merged when the next block is semantically connected.

## What It Produces

By default, the renderer writes these files under the chosen output directory:

```text
slides/xhs_cards.md
slides/xhs_cards.html
slides/theme_xhs_cards.css
png/page_01.png ...
xhs_cards.pdf
contact_sheet.png
visual_qa_report.md
```

With `--highres`, PNG files are written to `png_2x/` at `2160x2880`.

## Install

Clone the repository:

```powershell
git clone https://github.com/angrystrightman/xhs-markdown-cards.git
cd xhs-markdown-cards
```

To use it as a local Codex skill, copy or clone this folder into your Codex skills directory, for example:

```powershell
C:\Users\<you>\.codex\skills\xhs-markdown-cards
```

Restart Codex if the skill does not appear automatically.

## Requirements

- Python 3.10+.
- Chrome or Microsoft Edge for browser screenshots.
- Python packages used by the renderer, especially `Pillow`.
- For formula-heavy posts, keep MathJax access available unless you adapt the renderer to a local math renderer.

## Quick Start

Use an explicit Markdown draft:

```powershell
python .\scripts\render_xhs_cards.py --input .\draft.md --output .\output --highres
```

Optional arguments:

```powershell
python .\scripts\render_xhs_cards.py `
  --input .\draft.md `
  --output .\output `
  --title "My XHS Post" `
  --max-pages 15 `
  --highres
```

## Recommended Workflow

1. **Input audit**  
   Read the source Markdown, images, formulas, links, references, and any existing HTML/CSS.

2. **Content maturity**  
   Preserve the author's technical content. Only add a natural opening, transitions, typo fixes, or public-facing cleanup when needed.

3. **Explicit pagination**  
   Use `---` page breaks. Keep each semantic block together: heading plus body, formula plus explanation, image plus caption, table plus notes.

   Before final pagination, read `references/continuous-layout.md` and check whether related blocks should flow onto the same card.

4. **Render**  
   Generate HTML/CSS, PNG, PDF, contact sheet, and QA report.

5. **Visual QA**  
   Inspect both the automated report and the contact sheet. Fix layout issues before delivery.

6. **Freeze delivery**  
   Keep old versions. Do not overwrite user originals or previous accepted outputs.

## Pagination Rules

- Default target: 15 pages or fewer.
- Prefer merging thin pages when the content is continuous.
- Split dense pages only at semantic boundaries.
- Do not leave a subsection title stranded at the bottom of a page.
- Do not start a new card only because the next block is a `##` heading.
- Do not separate a formula from its plain-language reading.
- Do not separate an image from its caption or explanation.
- Use a dedicated reference card by default when references would otherwise be cramped or visually noisy.

## Visual Rules

- Canvas: `1080x1440`; high-resolution: `2160x2880`.
- Use a clear hierarchy: cover title, page title, section title, card title, body, caption/reference.
- Prefer vertical wide cards for phone reading.
- Use two-column layouts only for short, parallel content.
- Use highlights sparingly for achievements, benefits, or key conclusions.
- Keep footers weak and unobtrusive.
- Style inline technical tokens as subtle tags when default monospace would make the prose look raw.

## Formula and Reference Rules

- Public cards must not show raw TeX such as `\mathcal`, `\sum_`, `\underbrace`, or `\frac`.
- Render formulas with MathJax or another real math renderer.
- Tune long formulas per page instead of shrinking every formula globally.
- Convert BibTeX or link lists into citation cards when possible.
- Reference pages may use smaller text, but they must remain readable.
- Public cards should not expose citation navigation residue such as `<a id="ref-1"></a>` or `[[1]](#ref-1)`.

## QA Gate

Do not treat the assets as ready until:

- PNG count matches page count;
- every PNG has the expected dimensions;
- PDF page count matches PNG count;
- `contact_sheet.png` exists and has been inspected;
- no title/body overlap, footer overlap, blank page, image clipping, or visible raw TeX remains;
- no public `TODO`, `placeholder`, hidden comment, or internal review marker appears.

## Repository Layout

```text
SKILL.md
agents/openai.yaml
assets/theme_default.css
references/workflow.md
references/visual-patterns.md
references/continuous-layout.md
scripts/render_xhs_cards.py
```

## Notes

This skill is a reliable starting point, not a one-click replacement for editorial judgment. The best results still come from an iterative loop: inspect the contact sheet, adjust pagination or CSS, regenerate, and verify again.
