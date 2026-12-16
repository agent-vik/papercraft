"""Shared A4 bilingual papercraft toolkit (spec/kit.py).

Provides the standard 194x281 mm A4 SVG sheet shell and dual-language
(<slug>.pdf + <slug>-en.pdf) Chromium compilation pipeline shared by all models.
"""

from __future__ import annotations

from pathlib import Path
from typing import Callable

A4_WIDTH_MM = 194.0
A4_HEIGHT_MM = 281.0
A4_MARGIN_MM = 8.0


def wrap_a4_sheets(sheets: list[str], lang: str = "zh") -> str:
    """Wrap one or more <svg viewBox="0 0 194 281"> blocks in printable A4 sheets."""
    html_lang = "zh-Hans" if lang == "zh" else "en"
    sheet_blocks = "\n".join(f'  <div class="sheet">\n{s}\n  </div>' for s in sheets)
    return f"""<!DOCTYPE html>
<html lang="{html_lang}">
<head>
  <meta charset="utf-8">
  <style>
    @page {{
      size: A4 portrait;
      margin: {A4_MARGIN_MM:g}mm;
      background: #ffffff;
    }}
    *, *::before, *::after {{ box-sizing: border-box; }}
    html, body {{
      margin: 0;
      padding: 0;
      background: #ffffff;
      font-family: 'Noto Sans CJK SC', 'Noto Sans SC', 'PingFang SC', 'Microsoft YaHei', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
      color: #1f2937;
    }}
    .sheet {{
      width: {A4_WIDTH_MM:g}mm;
      height: {A4_HEIGHT_MM:g}mm;
      position: relative;
      overflow: hidden;
      page-break-after: always;
      break-after: page;
    }}
    .sheet:last-child {{
      page-break-after: auto;
      break-after: auto;
    }}
    svg {{
      display: block;
      width: {A4_WIDTH_MM:g}mm;
      height: {A4_HEIGHT_MM:g}mm;
    }}
  </style>
</head>
<body>
{sheet_blocks}
</body>
</html>
"""


def build_bilingual_templates(
    model_dir: Path,
    render_sheets: Callable[[str], list[str]],
    *,
    compile_pdf: bool = False,
) -> None:
    """Generate build/document_{zh,en}.html and optionally compile <slug>.pdf & <slug>-en.pdf."""
    build_dir = model_dir / "build"
    build_dir.mkdir(parents=True, exist_ok=True)
    slug = model_dir.name

    outputs: list[tuple[str, Path, Path]] = []
    for lang in ("zh", "en"):
        html_str = wrap_a4_sheets(render_sheets(lang), lang=lang)
        html_path = build_dir / f"document_{lang}.html"
        html_path.write_text(html_str, encoding="utf-8")
        pdf_name = f"{slug}.pdf" if lang == "zh" else f"{slug}-en.pdf"
        outputs.append((lang, html_path, model_dir / pdf_name))
        print(f"Wrote {html_path} ({html_path.stat().st_size} bytes)")

    if not compile_pdf:
        return

    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/chromium", headless=True)
        page = browser.new_page()
        for _, html_path, pdf_path in outputs:
            page.set_content(html_path.read_text(encoding="utf-8"), wait_until="load")
            page.pdf(
                path=str(pdf_path),
                format="A4",
                print_background=True,
                prefer_css_page_size=True,
            )
            print(f"Compiled {pdf_path.name} ({pdf_path.stat().st_size} bytes)")
        browser.close()
