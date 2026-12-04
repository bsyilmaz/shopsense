"""Print docs/presentation/slides.html to docs/presentation/ShopSense_Presentation.pdf (headless Chrome/Edge).

    python scripts/build_slides.py
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_report import BROWSERS  # noqa: E402


def main() -> None:
    src = ROOT / "docs" / "presentation" / "slides.html"
    out = src.with_name("ShopSense_Presentation.pdf")
    browser = next((b for b in BROWSERS if Path(b).exists() or shutil.which(b)), None)
    if not browser:
        sys.exit(f"No Chrome/Edge found. Open {src} in a browser and print it to PDF.")
    subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={out}", src.as_uri()], check=True, capture_output=True)
    print(f"Wrote {out} ({out.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
