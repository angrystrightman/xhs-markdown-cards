---
name: xhs-markdown-cards
description: Use when converting Markdown drafts into Xiaohongshu/XHS image cards, HTML/CSS, PNG, PDF, contact sheets, or visual QA reports; use for 小红书图文帖, markdown-to-card rendering, page splitting, formula rendering, citation cards, image sizing, high-resolution export, or VQA loops.
---

# XHS Markdown Cards

## Overview

Convert a finished or nearly finished Markdown draft into deterministic Xiaohongshu card assets. Preserve the author's content first, then make explicit pages, render with HTML/CSS, export PNG/PDF, and verify with visual QA.

Default to deterministic browser rendering. Do not use image generation for text-heavy cards unless the user explicitly asks for a generated infographic candidate.

## Quick Start

1. Copy the user's source Markdown into a versioned output file; never overwrite the original.
2. If content is not frozen, run the content loop in `references/workflow.md`.
3. Add explicit `---` page breaks; keep the final card count at 15 or fewer unless the source truly needs more.
4. Render with:

```powershell
python .\scripts\render_xhs_cards.py --input draft.md --output output --highres
```

5. Read `visual_qa_report.md` and inspect `contact_sheet.png` before claiming the assets are ready.

## Default Output Contract

Generate these files under the selected output directory:

- `slides/xhs_cards.md`
- `slides/xhs_cards.html`
- `slides/theme_xhs_cards.css`
- `png/page_01.png...` or `png_2x/page_01.png...`
- `xhs_cards.pdf`
- `contact_sheet.png`
- `visual_qa_report.md`

Use `1080x1440` for normal PNG and `2160x2880` for `--highres`. PDF page count must match PNG count.

## Page and Content Rules

- Keep source meaning, names, formulas, references, screenshots, paper titles, system names, and claims intact.
- Add only necessary introductions, transitions, typo fixes, page titles, and labels.
- Use semantic page roles: cover, overview, content, formula, image/table, references, summary.
- Keep titles with their first body block; keep image and caption together; keep formula explanation and formula together.
- Prefer merging thin pages. Prefer splitting only when a semantic block would overflow.
- If page count exceeds 15, explain why in the QA report.

## Visual Rules

- Use a clear type scale: page title > section title > card title > body > citation/reference.
- Prefer vertical wide cards for phone reading. Use two columns only when content is short and parallel.
- Use light academic/tech styling, subtle borders, restrained highlights, and weak footers.
- Use highlights only for achievements, benefits, or key conclusions; do not highlight every concept.
- Render formulas with MathJax or another real math renderer. Raw TeX source on a public card is a QA failure.
- Render BibTeX or link lists as compact citation cards when possible.

For detailed visual patterns, read `references/visual-patterns.md`.

## QA Gate

Do not deliver until a fresh QA run passes:

- PNG count equals page count; every PNG has the expected dimensions.
- PDF exists and page count equals PNG count.
- No content overflow, footer overlap, image裁切, title/body overlap, or blank pages.
- No public `TODO`, `placeholder`, internal notes, or unresolved links.
- Math pages do not show raw `\mathcal`, `\sum_`, `\underbrace`, or similar source text.
- Contact sheet is generated and visually reviewed.

## Subagent Strategy

Default to one main thread for voice and layout consistency. For dense drafts, use three independent review perspectives and merge manually:

- Content Recovery QA: source coverage, important names, formulas, claims.
- XHS Readability QA: reader flow, page density, phone readability.
- Visual/Coverage QA: dimensions, overflow, formulas, references, contact sheet.

Do not paste multiple agent styles directly into the public Markdown.

## Common Mistakes

| Mistake | Fix |
|---|---|
| Jumping straight to PNG | Freeze or lightly refine Markdown first. |
| Browser print pagination | Use explicit page breaks and semantic blocks. |
| Formula source visible | Use MathJax and wait for rendering before screenshot. |
| References as raw BibTeX | Parse into citation cards. |
| All text same size | Apply a hierarchy for title, section, body, captions. |
| Generated infographic for exact text | Use deterministic HTML/CSS unless explicitly requested. |

## Resources

- `scripts/render_xhs_cards.py`: reusable renderer and QA starter.
- `assets/theme_default.css`: default visual baseline.
- `references/workflow.md`: full content-to-visual workflow and termination conditions.
- `references/visual-patterns.md`: page roles, CSS decisions, formula/image/reference guidance.
