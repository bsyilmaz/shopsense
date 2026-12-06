"""Build the report PDF from docs/report/*.md.

    pip install markdown
    python scripts/build_report.py [--video https://...] [--out docs/report/ShopSense_Report.pdf]

Joins the cover and the nine sections in order, inserts the AI usage table from docs/ai_usage.md into
section 9, writes one HTML file and prints it to PDF with headless Chrome or Edge.
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "docs" / "report"
BROWSERS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    "google-chrome", "chromium", "chromium-browser",
]
CSS = """
@page { size: A4; margin: 20mm 18mm 20mm 18mm; }
body { font-family: "Segoe UI", Arial, Helvetica, sans-serif; font-size: 10.3pt; line-height: 1.4; color: #1a1a1a; }
h1 { font-size: 19pt; margin: 0 0 10pt; padding-bottom: 5pt; border-bottom: 2px solid #1f3a5f; color: #1f3a5f; }
h2 { font-size: 13.5pt; margin: 16pt 0 6pt; color: #1f3a5f; }
h3 { font-size: 11.5pt; margin: 12pt 0 4pt; }
p, li { orphans: 3; widows: 3; }
section { page-break-before: always; }
section.cover { page-break-before: avoid; padding-top: 55mm; }
section.cover h1 { font-size: 24pt; border: none; line-height: 1.25; }
table { border-collapse: collapse; width: 100%; margin: 8pt 0 10pt; font-size: 9pt; }
th, td { border: 1px solid #b8c2cc; padding: 3.5pt 5pt; text-align: left; vertical-align: top; }
th { background: #e8eef5; }
th:empty { display: none; }
pre { margin-bottom: 4pt; }
tr { page-break-inside: avoid; }
code { font-family: Consolas, "Courier New", monospace; font-size: 9pt; background: #f1f3f5; padding: 0 2pt; }
pre { background: #f1f3f5; padding: 6pt 8pt; font-size: 8.5pt; white-space: pre-wrap; page-break-inside: avoid; }
pre code { background: none; padding: 0; }
img { max-width: 100%; }
a { color: #1f3a5f; text-decoration: none; word-break: break-all; }
table.wide { font-size: 7.6pt; }
"""


def ai_table() -> str:
    lines = (ROOT / "docs" / "ai_usage.md").read_text(encoding="utf-8").splitlines()
    return "\n".join(l for l in lines if l.startswith("|"))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", default=None, help="video link for the cover page")
    ap.add_argument("--out", default=str(REPORT / "ShopSense_Report.pdf"))
    args = ap.parse_args()

    files = sorted(REPORT.glob("0[0-9]_*.md"))
    if len(files) != 10:
        sys.exit(f"Expected cover + 9 sections, found {len(files)}: {[f.name for f in files]}")
    parts = []
    for f in files:
        text = f.read_text(encoding="utf-8")
        if f.name.startswith("00_"):
            text = text.replace("VIDEO_LINK_HERE", args.video or "(link to be added before submission)")
        if f.name.startswith("09_"):
            text = re.sub(r"<!-- AI_USAGE_TABLE.*?-->\n.*", ai_table(), text, flags=re.S)
        # a list directly after a paragraph line needs a blank line to be parsed as a list
        text = re.sub(r"(?m)^(?!- |\* |[|\s]|\d+\. )(.+)\n(?=- |1\. )", r"\1\n\n", text)
        # bare URLs become clickable links
        text = re.sub(r"(?<![(<\[`/\w])(https?://[^\s|)>`]*[^\s|)>`.,;:])", r"<\1>", text)
        html = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"])
        cls = "cover" if f.name.startswith("00_") else ""
        parts.append(f'<section class="{cls}">{html}</section>')
    body = "\n".join(parts)
    # the AI usage table has five long columns: smaller type
    body = re.sub(r"<table>(\s*<thead>\s*<tr>\s*<th>Tool</th>)", r'<table class="wide">\1', body)
    left = re.findall(r"\[[^\]]*(?:X|TODO|To write|fill)[^\]]*\]", re.sub(r"<[^>]+>", "", body))
    if left:
        print("WARNING – placeholders left in the report:", left[:5])

    html_path = REPORT / "_report.html"
    html_path.write_text(f"<!doctype html><html><head><meta charset='utf-8'><title>ShopSense report</title>"
                         f"<style>{CSS}</style></head><body>{body}</body></html>", encoding="utf-8")
    browser = next((b for b in BROWSERS if Path(b).exists() or shutil.which(b)), None)
    if not browser:
        sys.exit(f"No Chrome/Edge found. Open {html_path} in a browser and print it to PDF.")
    out = Path(args.out).resolve()
    subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={out}", html_path.as_uri()], check=True, capture_output=True)
    html_path.unlink()
    print(f"Wrote {out} ({out.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
