from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import quote

from PIL import Image, ImageDraw, ImageFont, JpegImagePlugin  # noqa: F401


WIDTH = 1080
HEIGHT = 1440
FORBIDDEN = ["TODO", "placeholder", "<!--", "待确认", "未核实"]
TEX_SOURCE_PATTERNS = [r"\\mathcal", r"\\sum_", r"\\underbrace", r"\\frac", r"\\textcolor"]


def chrome_path() -> Path:
    candidates = [
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    found = shutil.which("chrome") or shutil.which("msedge")
    if found:
        return Path(found)
    raise RuntimeError("Chrome or Edge was not found.")


def file_url(path: Path) -> str:
    return "file:///" + quote(str(path.resolve()).replace("\\", "/"))


def strip_frontmatter(text: str) -> str:
    return re.sub(r"\A---\s*\n.*?\n---\s*\n", "", text, flags=re.S)


def split_explicit_pages(text: str) -> list[str]:
    parts = [part.strip() for part in re.split(r"(?m)^\s*---\s*$", text) if part.strip()]
    return parts


def split_references_page(pages: list[str]) -> list[str]:
    """Move references to a dedicated readable card when attached to body text."""
    result: list[str] = []
    reference_heading = re.compile(r"(?im)^\s{0,3}#{1,6}\s*(?:参考文献|references?)\s*$")
    for page in pages:
        match = reference_heading.search(page)
        if match and match.start() > 0:
            before = page[:match.start()].strip()
            after = page[match.start():].strip()
            if before:
                result.append(before)
            if after:
                result.append(after)
        else:
            result.append(page)
    return result


def split_code_block_pages(pages: list[str]) -> list[str]:
    """Keep long titled algorithm or pseudocode blocks from clipping at page bottom."""
    result: list[str] = []
    heading = re.compile(r"(?im)^\s{0,3}#{2,4}\s+[^\n]*(?:算法|algorithm|伪代码)[^\n]*$")
    fenced = re.compile(r"(?s)^```[^\n]*\n.*?^```\s*$", re.M)
    for page in pages:
        match = heading.search(page)
        code = fenced.search(page, match.end() if match else 0)
        if match and code and len(page) > 1800:
            before = page[:match.start()].strip()
            block = page[match.start():code.end()].strip()
            after = page[code.end():].strip()
            parent = re.search(r"(?im)^\s{0,3}#\s+(.+)$", page)
            if before:
                result.append(before)
            result.append(block)
            if after:
                if parent:
                    after = f"# {parent.group(1).strip()}（续）\n\n{after}"
                result.append(after)
        else:
            result.append(page)
    return result


def auto_paginate(text: str, max_pages: int) -> list[str]:
    text = strip_frontmatter(text).strip()
    explicit = split_explicit_pages(text)
    if len(explicit) > 1:
        return split_code_block_pages(split_references_page(explicit))

    lines = text.splitlines()
    h1 = []
    sections: list[list[str]] = []
    current: list[str] = []
    before_first_h2 = True
    for line in lines:
        if line.startswith("## "):
            before_first_h2 = False
            if current:
                sections.append(current)
            current = [line]
        elif before_first_h2:
            h1.append(line)
        else:
            current.append(line)
    if current:
        sections.append(current)

    pages: list[str] = []
    if h1:
        pages.append("\n".join(h1).strip())
    pages.extend("\n".join(section).strip() for section in sections if "\n".join(section).strip())

    if not pages:
        paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
        chunk: list[str] = []
        for paragraph in paragraphs:
            chunk.append(paragraph)
            if sum(len(item) for item in chunk) > 700:
                pages.append("\n\n".join(chunk))
                chunk = []
        if chunk:
            pages.append("\n\n".join(chunk))

    pages = split_code_block_pages(split_references_page(pages))
    if len(pages) <= max_pages:
        return pages
    return pages



def md_inline(text: str) -> str:
    # Citation anchors are navigation plumbing, not reader-facing content.
    text = re.sub(r"<a\s+id\s*=\s*[\"']ref-[^\"']+[\"']\s*>\s*</a>", "", text, flags=re.I)
    text = re.sub(r"\[\[?(\d+)\]?\]\(#ref-\d+\)", r"[\1]", text, flags=re.I)
    escaped = html.escape(text)
    escaped = re.sub(r"`([^`]+)`", r'<code>\1</code>', escaped)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r'<strong>\1</strong>', escaped)
    escaped = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r'<em>\1</em>', escaped)
    escaped = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', escaped)
    return escaped


def parse_bibtex(code: str) -> list[dict[str, str]]:
    entries: list[dict[str, str]] = []
    for match in re.finditer(r"@(\w+)\s*\{\s*([^,]+),([\s\S]*?)(?=\n@|\Z)", code.strip()):
        kind, key, body = match.groups()
        fields: dict[str, str] = {"kind": kind, "key": key.strip()}
        for field, value in re.findall(r"(\w+)\s*=\s*(\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}|\"[^\"]*\"|[^,\n]+)", body):
            cleaned = value.strip().strip(",").strip()
            if cleaned.startswith("{") and cleaned.endswith("}"):
                cleaned = cleaned[1:-1]
            if cleaned.startswith('"') and cleaned.endswith('"'):
                cleaned = cleaned[1:-1]
            fields[field.lower()] = cleaned
        entries.append(fields)
    return entries


def render_citations(code: str) -> str:
    entries = parse_bibtex(code)
    if not entries:
        return f"<pre>{html.escape(code)}</pre>"
    cards = []
    for entry in entries:
        title = entry.get("title", entry.get("key", "Untitled"))
        author = entry.get("author", "")
        year = entry.get("year", "")
        journal = entry.get("journal", entry.get("booktitle", entry.get("howpublished", "")))
        url = entry.get("url", "")
        cards.append(
            "<div class=\"citation-card\">"
            f"<div class=\"citation-key\">[@{html.escape(entry.get('key', 'ref'))}]</div>"
            f"<div class=\"citation-title\">{md_inline(title)}</div>"
            f"<div class=\"citation-meta\">{md_inline(author)}"
            f"{' · ' if author and (year or journal) else ''}{md_inline(year)}"
            f"{' · ' if journal else ''}{md_inline(journal)}</div>"
            f"{f'<div class=\"citation-url\">{html.escape(url)}</div>' if url else ''}"
            "</div>"
        )
    return f"<div class=\"citation-grid\">{''.join(cards)}</div>"


def render_table(lines: list[str]) -> str:
    rows = []
    for line in lines:
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells):
            continue
        tag = "th" if not rows else "td"
        rows.append("<tr>" + "".join(f"<{tag}>{md_inline(cell)}</{tag}>" for cell in cells) + "</tr>")
    return "<table>" + "".join(rows) + "</table>"


def is_table_start(lines: list[str], idx: int) -> bool:
    return idx + 1 < len(lines) and "|" in lines[idx] and re.search(r"\|\s*:?-{3,}:?\s*\|", lines[idx + 1])


def resolve_media_src(src: str, base_dir: Path) -> str:
    if re.match(r"^(https?:|data:|file:)", src, flags=re.I):
        return src
    path = Path(src)
    if not path.is_absolute():
        path = base_dir / path
    return file_url(path)


def render_blocks(markdown: str, base_dir: Path) -> tuple[str, str]:
    lines = markdown.splitlines()
    page_title = "小红书图文卡片"
    blocks: list[str] = []
    i = 0
    title_consumed = False

    while i < len(lines):
        line = lines[i].lstrip("\ufeff") if i == 0 else lines[i]
        stripped = line.strip()
        if not stripped:
            i += 1
            continue

        if stripped.startswith("```"):
            lang = stripped.strip("`").strip().lower()
            i += 1
            buf = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            code = "\n".join(buf)
            if "bib" in lang or code.lstrip().startswith("@"):
                blocks.append(render_citations(code))
            else:
                blocks.append(f"<pre>{html.escape(code)}</pre>")
            continue

        if stripped in {"$$", "$$$"}:
            delimiter = stripped
            i += 1
            buf = []
            while i < len(lines) and lines[i].strip() != delimiter:
                buf.append(lines[i])
                i += 1
            i += 1
            formula = "\n".join(buf)
            blocks.append(f'<div class="formula-card">\\[{html.escape(formula)}\\]</div>')
            continue

        image_match = re.match(r"!\[([^\]]*)\]\(([^)]+)\)", stripped)
        if image_match:
            alt, src = image_match.groups()
            resolved = resolve_media_src(src, base_dir)
            blocks.append(f'<figure><img src="{html.escape(resolved)}" alt="{html.escape(alt)}"><figcaption>{md_inline(alt)}</figcaption></figure>')
            i += 1
            continue

        heading_match = re.match(r"^(#{1,4})\s+(.+)$", stripped)
        if heading_match:
            level = len(heading_match.group(1))
            text = heading_match.group(2).strip()
            if not title_consumed and level <= 2:
                page_title = re.sub(r"^Page\s+\d+\s*[｜|:：-]?\s*", "", text, flags=re.I)
                title_consumed = True
            else:
                tag = "h2" if level <= 2 else "h3"
                blocks.append(f"<{tag}>{md_inline(text)}</{tag}>")
            i += 1
            continue

        if stripped.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip().lstrip(">").strip())
                i += 1
            blocks.append("<blockquote>" + "".join(f"<p>{md_inline(x)}</p>" for x in buf if x) + "</blockquote>")
            continue

        if re.match(r"^[-*+]\s+", stripped):
            items = []
            while i < len(lines) and re.match(r"^[-*+]\s+", lines[i].strip()):
                items.append(re.sub(r"^[-*+]\s+", "", lines[i].strip()))
                i += 1
            blocks.append("<ul>" + "".join(f"<li>{md_inline(item)}</li>" for item in items) + "</ul>")
            continue

        if is_table_start(lines, i):
            buf = []
            while i < len(lines) and "|" in lines[i]:
                buf.append(lines[i])
                i += 1
            blocks.append(render_table(buf))
            continue

        buf = [stripped]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if not nxt or nxt.startswith(("```", "$$", "#", ">", "![", "- ", "* ", "+ ")) or is_table_start(lines, i):
                break
            buf.append(nxt)
            i += 1
        blocks.append(f"<p>{md_inline(' '.join(buf))}</p>")

    return page_title, "\n".join(blocks)


def load_theme() -> str:
    skill_dir = Path(__file__).resolve().parents[1]
    theme_path = skill_dir / "assets" / "theme_default.css"
    return theme_path.read_text(encoding="utf-8")


def build_page_html(page_md: str, index: int, footer: str, base_dir: Path) -> tuple[str, str]:
    title, body = render_blocks(page_md, base_dir)
    role = "cover" if index == 1 else ("references" if re.search(r"参考|reference|citation", title, re.I) else "article")
    html_page = f"""
<section class="slide {role} page-{index:02d}" id="page-{index:02d}">
  <div class="topbar"></div>
  <header>
    <h1>{md_inline(title)}</h1>
  </header>
  <main class="content">
    <div class="content-inner">{body}</div>
  </main>
  <div class="footer">{md_inline(footer)}</div>
</section>
"""
    return title, html_page


def build_html(page_html: list[str], css_name: str) -> str:
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width={WIDTH}, initial-scale=1">
  <title>XHS Cards</title>
  <link rel="stylesheet" href="{css_name}">
  <script>
    window.MathJax = {{
      tex: {{inlineMath: [['$', '$'], ['\\\\(', '\\\\)']], displayMath: [['$$', '$$'], ['\\\\[', '\\\\]']]}},
      svg: {{fontCache: 'none'}}
    }};
  </script>
  <script src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-svg.js"></script>
</head>
<body>
{''.join(page_html)}
<script>
async function xhsReady() {{
  if (window.MathJax && MathJax.startup && MathJax.typesetPromise) {{
    await MathJax.startup.promise;
    await MathJax.typesetPromise();
  }}
  document.querySelectorAll('.slide').forEach((slide) => {{
    const content = slide.querySelector('.content');
    const inner = slide.querySelector('.content-inner');
    const footer = slide.querySelector('.footer');
    let scale = 1;
    if (content && inner) {{
      const contentTop = content.getBoundingClientRect().top;
      const footerTop = footer ? footer.getBoundingClientRect().top : slide.getBoundingClientRect().bottom;
      const available = Math.max(120, footerTop - contentTop - 18);
      const needed = inner.scrollHeight;
      if (needed > available) scale = Math.max(0.78, available / needed);
      inner.style.transformOrigin = 'top left';
      inner.style.transform = `scale(${{scale}})`;
      inner.style.width = `${{100 / scale}}%`;
      slide.dataset.scale = scale.toFixed(3);
      slide.dataset.needed = Math.round(needed).toString();
      slide.dataset.available = Math.round(available).toString();
    }}
    let overlap = 0;
    if (inner && footer) {{
      overlap = Math.max(0, inner.getBoundingClientRect().bottom - footer.getBoundingClientRect().top);
    }}
    slide.dataset.overlap = overlap.toFixed(1);
    let mathOverflow = 0;
    slide.querySelectorAll('.formula-card').forEach((card) => {{
      if (card.scrollWidth > card.clientWidth + 2) mathOverflow++;
    }});
    slide.dataset.mathOverflow = mathOverflow.toString();
    const visible = slide.innerText || '';
    slide.dataset.visibleTex = /\\\\mathcal|\\\\sum_|\\\\underbrace|\\\\frac|\\\\textcolor/.test(visible) ? 'true' : 'false';
  }});
  document.body.dataset.ready = 'true';
}}
xhsReady();
</script>
</body>
</html>"""


def write_single_pages(page_html: list[str], css_url: str, tmp_dir: Path) -> list[Path]:
    tmp_dir.mkdir(parents=True, exist_ok=True)
    files = []
    for index, html_page in enumerate(page_html, start=1):
        full = build_html([html_page], css_url)
        path = tmp_dir / f"page_{index:02d}.html"
        path.write_text(full, encoding="utf-8")
        files.append(path)
    return files


def capture_pages(chrome: Path, page_files: list[Path], png_dir: Path, highres: bool) -> list[dict[str, str]]:
    png_dir.mkdir(parents=True, exist_ok=True)
    for old in png_dir.glob("page_*.png"):
        old.unlink()
    scale_factor = 2 if highres else 1
    rows = []
    profile_dir = Path(tempfile.mkdtemp(prefix="xhs-cards-chrome-"))
    try:
        common = [
            str(chrome),
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            f"--user-data-dir={profile_dir}",
            f"--force-device-scale-factor={scale_factor}",
            f"--window-size={WIDTH},{HEIGHT}",
            "--virtual-time-budget=8000",
        ]
        for index, page_file in enumerate(page_files, start=1):
            png_path = png_dir / f"page_{index:02d}.png"
            subprocess.run(common + [f"--screenshot={png_path}", file_url(page_file)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            dom = subprocess.run(
                common + ["--dump-dom", file_url(page_file)],
                check=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                capture_output=True,
            ).stdout
            attrs = {}
            section = re.search(r"<section[^>]+class=\"slide[^\"]*\"[^>]*>", dom)
            if section:
                tag = section.group(0)
                for key in ["scale", "needed", "available", "overlap", "math-overflow", "visible-tex"]:
                    m = re.search(fr'data-{key}="([^"]*)"', tag)
                    attrs[key] = m.group(1) if m else "n/a"
            ready = "data-ready=\"true\"" in dom
            rows.append({
                "page": f"{index:02d}",
                "scale": attrs.get("scale", "n/a"),
                "needed": attrs.get("needed", "n/a"),
                "available": attrs.get("available", "n/a"),
                "overlap": attrs.get("overlap", "n/a"),
                "math_overflow": attrs.get("math-overflow", "n/a"),
                "visible_tex": attrs.get("visible-tex", "n/a"),
                "ready": str(ready).lower(),
            })
    finally:
        shutil.rmtree(profile_dir, ignore_errors=True)
    return rows


def make_pdf_and_contact_sheet(png_files: list[Path], pdf_path: Path, contact_path: Path, highres: bool) -> int:
    images = [Image.open(path).convert("RGB") for path in png_files]
    if images:
        images[0].save(pdf_path, save_all=True, append_images=images[1:], resolution=144.0 if highres else 72.0)

    thumbs = []
    for path in png_files:
        img = Image.open(path).convert("RGB")
        img.thumbnail((270, 360))
        thumbs.append((path.name, img.copy()))
    if thumbs:
        cols = min(4, len(thumbs))
        rows = (len(thumbs) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * 310, rows * 410), "white")
        draw = ImageDraw.Draw(sheet)
        for idx, (name, thumb) in enumerate(thumbs):
            x = (idx % cols) * 310 + 20
            y = (idx // cols) * 410 + 20
            sheet.paste(thumb, (x, y))
            draw.text((x, y + thumb.height + 8), name, fill=(20, 40, 60))
        sheet.save(contact_path)
    return len(images)


def qa_report(
    source: Path,
    pages: list[str],
    titles: list[str],
    png_dir: Path,
    pdf_path: Path,
    contact_path: Path,
    rows: list[dict[str, str]],
    max_pages: int,
    highres: bool,
) -> str:
    png_files = sorted(png_dir.glob("page_*.png"))
    expected_size = (WIDTH * (2 if highres else 1), HEIGHT * (2 if highres else 1))
    dim_rows = []
    reasons = []
    for path in png_files:
        with Image.open(path) as img:
            dim_rows.append(f"| `{path.name}` | {img.width}x{img.height} | {path.stat().st_size} |")
            if img.size != expected_size:
                reasons.append(f"{path.name} has size {img.width}x{img.height}, expected {expected_size[0]}x{expected_size[1]}")
    if len(png_files) != len(pages):
        reasons.append(f"PNG count {len(png_files)} does not match page count {len(pages)}")
    if len(pages) > max_pages:
        reasons.append(f"page count {len(pages)} exceeds max_pages {max_pages}")
    if not pdf_path.exists():
        reasons.append("PDF missing")
    if not contact_path.exists():
        reasons.append("contact sheet missing")
    for row in rows:
        if row["ready"] != "true":
            reasons.append(f"Page {row['page']} browser ready flag is false")
        if row["overlap"] != "n/a" and float(row["overlap"]) > 1:
            reasons.append(f"Page {row['page']} footer overlap {row['overlap']}")
        if row["scale"] != "n/a" and float(row["scale"]) < 0.78:
            reasons.append(f"Page {row['page']} scale {row['scale']} below 0.78")
        if row["math_overflow"] not in ["0", "n/a"]:
            reasons.append(f"Page {row['page']} formula overflow count {row['math_overflow']}")
        if row["visible_tex"] == "true":
            reasons.append(f"Page {row['page']} visible TeX source detected")
    src_text = source.read_text(encoding="utf-8")
    forbidden_hits = [token for token in FORBIDDEN if token in src_text]
    if forbidden_hits:
        reasons.append("forbidden markers in source: " + ", ".join(forbidden_hits))
    status = "PASS" if not reasons else "CHECK"
    fit_rows = "\n".join(
        f"| Page {row['page']} | {row['scale']} | {row['needed']} | {row['available']} | {row['overlap']} | {row['math_overflow']} | {row['visible_tex']} | {row['ready']} |"
        for row in rows
    )
    return f"""# XHS Cards Visual QA Report

## Status

{status}

## Summary

- Source Markdown: `{source}`
- Pages: {len(pages)}
- Max pages: {max_pages}
- PNG directory: `{png_dir}`
- PDF: `{pdf_path}`
- Contact sheet: `{contact_path}`
- PNG resolution: {expected_size[0]}x{expected_size[1]}

## Page Titles

{chr(10).join(f'- Page {idx:02d}: {title}' for idx, title in enumerate(titles, 1))}

## Render QA

| Page | Scale | Needed | Available | Footer overlap | Math overflow | Visible TeX | Ready |
|---|---:|---:|---:|---:|---:|---|---|
{fit_rows}

## PNG Dimensions

| File | Dimensions | Bytes |
|---|---:|---:|
{chr(10).join(dim_rows)}

## Warnings

{('None' if not reasons else chr(10).join('- ' + reason for reason in reasons))}
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Render Markdown into XHS card PNG/PDF assets.")
    parser.add_argument("--input", required=True, type=Path, help="Input Markdown file.")
    parser.add_argument("--output", required=True, type=Path, help="Output directory.")
    parser.add_argument("--title", default=None, help="Optional footer/title label.")
    parser.add_argument("--highres", action="store_true", help="Export 2160x2880 PNGs.")
    parser.add_argument("--max-pages", type=int, default=15, help="Warn if page count exceeds this value.")
    args = parser.parse_args()

    source = args.input.resolve()
    output = args.output.resolve()
    slides = output / "slides"
    png_dir = output / ("png_2x" if args.highres else "png")
    slides.mkdir(parents=True, exist_ok=True)
    output.mkdir(parents=True, exist_ok=True)

    markdown = source.read_text(encoding="utf-8")
    pages = auto_paginate(markdown, args.max_pages)
    footer = args.title or re.sub(r"\.md$", "", source.name, flags=re.I)
    css_text = load_theme()
    css_path = slides / "theme_xhs_cards.css"
    html_path = slides / "xhs_cards.html"
    md_path = slides / "xhs_cards.md"
    pdf_path = output / "xhs_cards.pdf"
    contact_path = output / "contact_sheet.png"
    report_path = output / "visual_qa_report.md"

    titles = []
    page_html = []
    for index, page in enumerate(pages, 1):
        title, html_page = build_page_html(page, index, footer, source.parent)
        titles.append(title)
        page_html.append(html_page)

    md_path.write_text("\n\n---\n\n".join(pages), encoding="utf-8")
    css_path.write_text(css_text, encoding="utf-8")
    html_path.write_text(build_html(page_html, css_path.name), encoding="utf-8")

    tmp_dir = Path(tempfile.mkdtemp(prefix="xhs-card-pages-", dir=output))
    try:
        page_files = write_single_pages(page_html, file_url(css_path), tmp_dir)
        rows = capture_pages(chrome_path(), page_files, png_dir, args.highres)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    png_files = sorted(png_dir.glob("page_*.png"))
    make_pdf_and_contact_sheet(png_files, pdf_path, contact_path, args.highres)
    report_path.write_text(qa_report(source, pages, titles, png_dir, pdf_path, contact_path, rows, args.max_pages, args.highres), encoding="utf-8")

    print(f"Rendered {len(png_files)} pages")
    print(f"PNG: {png_dir}")
    print(f"PDF: {pdf_path}")
    print(f"QA: {report_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
