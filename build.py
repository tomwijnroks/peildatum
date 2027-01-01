"""Build the static site into _site/ from the OHLC data in data/ohlc/.

example: python build.py
"""
from pathlib import Path
import shutil

import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined

SITE_URL = "https://peildatum.nl"
TITLE = "Bitcoin waarde op 1 januari"

ROOT = Path(__file__).parent
DATA_DIR = ROOT / "data" / "ohlc"
STATIC_DIR = ROOT / "static"
OUTPUT_DIR = ROOT / "_site"

# One page per OHLC value, all rendered from the same template.
PAGES = [
  {"file": "index.html", "ohlc_type": "open"},
  {"file": "high.html", "ohlc_type": "high"},
  {"file": "low.html", "ohlc_type": "low"},
  {"file": "close.html", "ohlc_type": "close"},
]


def load_exchanges():
  """Return {exchange name: {year: {open, high, low, close}}}, sorted by exchange name."""
  exchanges = {}
  for path in sorted(DATA_DIR.glob("*.yaml")):
    with path.open() as stream:
      exchanges[path.stem] = yaml.safe_load(stream) or {}
  return exchanges


def main():
  exchanges = load_exchanges()
  # Rows: every year that appears in any exchange file, newest first.
  years = sorted({year for data in exchanges.values() for year in data}, reverse=True)

  env = Environment(
    loader=FileSystemLoader(ROOT / "templates"),
    autoescape=True,
    undefined=StrictUndefined,
    trim_blocks=True,
    lstrip_blocks=True,
  )
  template = env.get_template("ohlc.html")

  # Start from a clean output dir with the static files in it.
  if OUTPUT_DIR.exists():
    shutil.rmtree(OUTPUT_DIR)
  shutil.copytree(STATIC_DIR, OUTPUT_DIR)

  for page in PAGES:
    html = template.render(
      page={"title": TITLE, **page},
      pages=PAGES,
      exchanges=exchanges,
      years=years,
    )
    (OUTPUT_DIR / page["file"]).write_text(html)

  (OUTPUT_DIR / "robots.txt").write_text(f"Sitemap: {SITE_URL}/sitemap.txt\n")
  (OUTPUT_DIR / "sitemap.txt").write_text(f"{SITE_URL}\n")

  print(f"Built {len(PAGES)} pages ({len(exchanges)} exchanges, {len(years)} years) into {OUTPUT_DIR}")


if __name__ == "__main__":
  main()
