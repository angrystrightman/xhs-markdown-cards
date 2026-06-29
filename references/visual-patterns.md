# XHS Visual Patterns

These patterns are defaults. Adapt them to the draft, but keep phone readability and deterministic rendering.

## Canvas and Export

- Normal: `1080x1440`.
- High-resolution: `2160x2880` with browser device scale factor 2.
- Keep a weak footer such as topic name or series name; do not use visible page numbers unless requested.
- Use 72-96px safe margins on normal cards.

## Typography

Suggested normal-scale ranges:

| Role | Size |
|---|---:|
| Cover title | 56-72px |
| Page title | 42-54px |
| Section title | 28-34px |
| Card title | 24-30px |
| Body | 22-27px |
| Caption/reference | 16-20px |

Use `line-height` around `1.25-1.5`. If the title wraps, ensure the next block remains below it in normal document flow.

## Layout Patterns

### Cover

Use a clear title, a short motivation, and a route map. Make the first viewport signal the subject immediately.

### Overview

Use chips or compact cards for categories. Avoid explaining every later page in full.

### Topic Pages

Prefer vertical wide cards:

1. Module title.
2. One core sentence.
3. Body explanation.
4. Related representative work, formula, image, or takeaway.

Use two columns only for genuinely parallel short items.

### Formula Pages

Use a dedicated formula card and a plain-language explanation.

- Do not show raw TeX.
- Use MathJax or equivalent.
- For long formulas, tune only that page's formula size.
- Keep formula labels and explanation together.

### Figure and Table Pages

Use max-width and max-height constraints rather than cropping.

- Put the caption or explanation on the same page.
- Shrink the image before splitting the explanation away.
- If image plus table becomes dense but readable, that is acceptable.

### Reference Pages

Use citation cards, not raw BibTeX blocks.

Each card should show:

- key or index,
- title,
- authors or source,
- year/date,
- URL if useful.

References may use smaller text than body pages.

## Highlights

Highlight sparingly.

Use highlights for:

- achievements,
- student benefits,
- key conclusions,
- confirmed metrics.

Avoid highlighting:

- every method name,
- every direction name,
- full paper titles,
- formulas.

## Visual QA Red Flags

- All text appears same size.
- Title overlaps subtitle or first paragraph.
- A subsection title is stranded at page bottom.
- A formula card shows `\mathcal`, `\sum_`, or `\underbrace`.
- References render as a code block.
- An image touches the page edge or hides text.
- Page is underfilled because a semantic block was split too early.
- Page is overfilled due to decorative cards.
