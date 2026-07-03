#!/usr/bin/env python3
"""Render an HTML file to a PDF using headless Chromium (Playwright).

Usage:
    python html_to_pdf.py <input.html> <output.pdf>

Chromium renders inline SVG, embedded images, tables, and @page CSS faithfully,
which is what makes this a good fit for the translate-cn-en skill. Run setup.py
first if Playwright/Chromium are not yet installed.
"""
import os
import sys
from pathlib import Path

# Windows consoles default to cp1252; force UTF-8 so non-ASCII paths print safely.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2

    in_path = Path(sys.argv[1]).resolve()
    out_path = Path(sys.argv[2]).resolve()

    if not in_path.exists():
        print(f"ERROR: input not found: {in_path}", file=sys.stderr)
        return 1

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print(
            "ERROR: playwright not installed. Run:\n"
            "    python scripts/setup.py",
            file=sys.stderr,
        )
        return 1

    out_path.parent.mkdir(parents=True, exist_ok=True)
    file_url = in_path.as_uri()

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        # Load local HTML; wait for fonts/images/SVG to settle.
        page.goto(file_url, wait_until="networkidle")
        page.pdf(
            path=str(out_path),
            format="A4",
            print_background=True,
            prefer_css_page_size=True,
            margin={"top": "0", "bottom": "0", "left": "0", "right": "0"},
        )
        browser.close()

    size = os.path.getsize(out_path)
    print(f"Wrote {out_path} ({size/1024:.0f} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
