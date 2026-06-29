# XHS Card Workflow

Use this workflow when the draft is more than a one-page note or when the output must be publish-ready.

## 1. Input Audit

Read the source folder before editing.

- Identify the source Markdown, images, formulas, tables, links, BibTeX blocks, and existing HTML/CSS.
- Confirm whether the user wants content refinement or visual rendering only.
- Preserve the source file; create a versioned copy under `output/slides/`.
- Record strong claims or public-risk statements in a report instead of hiding them in comments.

## 2. Content Maturity Loop

Only refine what helps the reader enter the post.

- Add a short reader-facing introduction if the draft starts too abruptly.
- Improve transitions between a series of posts.
- Fix typos, internal notes, stale lab names, broken citation labels, and obvious formatting issues.
- Do not rewrite confirmed technical conclusions, paper names, formulas, or author-provided claims.

Stop this loop when:

- The first page explains what the post helps readers understand.
- Every content page has a clear job.
- Important source terms, formulas, figures, and references are covered.
- There are no `TODO`, `placeholder`, hidden comments, or internal review markers in public Markdown.

## 3. Pagination Loop

Use explicit `---` page breaks. The target is 15 pages or fewer.

Default page types:

- Cover: title, motivation, summary, route map.
- Overview: outline, categories, prerequisites, or series relationship.
- Topic pages: one coherent subsection per page.
- Formula pages: formula plus plain-language reading.
- Figure/table pages: image or table plus explanation on the same page.
- References: citation cards, split across pages if needed.
- Closing: checklist, takeaways, next step, or comment prompt.

Rules:

- Keep a heading with at least one following body block.
- Keep image and caption together.
- Keep formula reading and formula together.
- If a page is thin, merge it with the next related block.
- If a page is too dense, split by semantic boundaries, not by arbitrary height.
- If more than 15 pages are required, document the reason in QA.

## 4. Rendering Loop

Use deterministic HTML/CSS and browser screenshots.

Recommended command:

```powershell
python .\scripts\render_xhs_cards.py --input .\output\slides\draft.md --output .\output --highres
```

The renderer should output Markdown, HTML, CSS, PNG, PDF, contact sheet, and QA report. Keep old versions by writing to a new output folder or version suffix.

For formulas:

- Load MathJax.
- Wait for `MathJax.typesetPromise()`.
- Fail QA if public cards show raw TeX commands.

For citations:

- Convert BibTeX blocks or link lists into citation cards when the references page would otherwise become a code dump.

## 5. VQA Loop

Run automatic and visual QA after every meaningful visual change.

Check:

- PNG dimensions and count.
- PDF page count.
- Contact sheet exists.
- No content overflow, footer overlap, title/body overlap, or image裁切.
- Minimum body font is readable on a phone; references may be smaller but must remain legible.
- Formula cards do not show raw TeX source and do not overflow horizontally.
- Page density is reasonable; empty space is allowed only for covers, image pages, natural section ends, or readability.

If QA fails:

- Fix CSS, page split, or renderer structure first.
- Do not delete source content to make a page pass.
- Do not claim readiness until a fresh QA report is PASS.

## 6. Freeze and Delivery

Deliver only after:

- The user-approved source Markdown is preserved.
- All generated files are in a versioned output directory.
- QA report is PASS or explicitly lists remaining review items.
- Contact sheet has been inspected.
- The final response lists PNG directory, PDF, contact sheet, and QA report.
