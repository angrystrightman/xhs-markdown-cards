# Continuous XHS Layout Rules

Use this reference after source content is mostly fixed and before final rendering.

## Core principle

Xiaohongshu cards are a reading sequence, not a slide deck. Optimize for the reader's flow:

- Continue related content across pages when necessary.
- Avoid forcing a new page for every heading.
- Prefer normal readable type over shrinking content into corners.
- Preserve important content before reducing page count.

## Pagination rules

1. Treat `---` as a layout decision, not as a Markdown chapter boundary.
2. Start a new page when a semantic block would overflow or when a genuine new reader task begins.
3. Do not leave a page ending with a lone heading, a paragraph fragment, or a huge blank region followed by a continuation page.
4. If a page has large blank space and the next block is short and related, move that next block up.
5. If moving content up forces scaling below a comfortable reading size, undo the move and instead start the next page cleanly.

## References

References use a dedicated final card by default. This is intentional: it keeps the body readable and gives the bibliography enough vertical space to look designed.

Preferred behavior:

1. Finish the final body section on its own page flow.
2. Start a new page titled `References` or `参考文献`.
3. Render entries at normal citation size with comfortable line spacing and balanced margins.
4. Keep entries in one readable column unless they are genuinely short and parallel.
5. If the bibliography is too long for one card, continue onto a second reference card with a small continuation label.

Do not:

- append references into a leftover footer area of the final body card;
- make references tiny just to avoid one more page;
- show raw anchors such as `<a id="ref-1"></a>`;
- show broken citation text like `[[1]](#ref-1)` or bare navigation residue.

## Inline code and inline LaTeX in Chinese text

Text-heavy cards should not look like raw Markdown.

- Style inline code as subtle tags, not default browser monospace.
- Keep exact function names only when they are conceptually important.
- Convert short explanatory code fragments to prose when exact syntax is not needed.
- Inline variables rendered by MathJax are acceptable, but watch for disruptive font contrast in Chinese paragraphs.
- Display formulas can remain in formula cards; label or explain them in prose rather than dumping raw TeX.

## Visual helper rules

Use visual aids when they reduce text density or clarify structure:

- flow diagrams for repeated algorithm steps;
- comparison boxes for two naturally opposed cases;
- tables for benchmark numbers;
- formula cards for equations with plain-language readings.

Do not add visual elements only to decorate. The visual must carry information.

## Review loop

After every meaningful change, inspect:

- all touched pages at full size;
- the previous and next page of each touched page;
- the references transition;
- the contact sheet.

Common fixes:

- If a page is sparse because a heading was forced onto the next page, merge.
- If a page is dense because content was over-merged, split by semantic boundary.
- If references are unreadable, split them across pages at normal size.
- If code/formula text looks like Markdown residue, adjust CSS or rewrite the phrase.
