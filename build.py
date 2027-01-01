"""Build the static site into _site/ from the open prices in data/.

example: python build.py
"""
from pathlib import Path
import shutil

import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined

SITE_URL = "https://peildatum.nl"
TITLE = "Bitcoin waarde op 1 januari"

ROOT = Path(__file__).parent
DATA_DIR = ROOT / "data"
STATIC_DIR = ROOT / "static"
OUTPUT_DIR = ROOT / "_site"

def load_exchanges():
  """Return {exchange name: {year: price}}, sorted by exchange name."""
  exchanges = {}
  for path in sorted(DATA_DIR.glob("*.yaml")):
    with path.open() as stream:
      exchanges[path.stem] = yaml.safe_load(stream) or {}
  return exchanges


def parse_price(value):
  """Turn a stored Dutch-formatted price ('47.085,00') into a number, or None for '-'."""
  if value == "-":
    return None
  return float(value.replace(".", "").replace(",", "."))


def calculator_prices(exchanges, years):
  """Return {year: {exchange: price or None}} for the years that have at least one known price, newest first."""
  prices = {}
  for year in years:
    year_prices = {name: parse_price(data.get(year, "-")) for name, data in exchanges.items()}
    if any(price is not None for price in year_prices.values()):
      prices[year] = year_prices
  return prices


def main():
  exchanges = load_exchanges()
  # Rows: every year that appears in any exchange file, newest first.
  years = sorted({year for data in exchanges.values() for year in data}, reverse=True)
  prices = calculator_prices(exchanges, years)

  env = Environment(
    loader=FileSystemLoader(ROOT / "templates"),
    autoescape=True,
    undefined=StrictUndefined,
    trim_blocks=True,
    lstrip_blocks=True,
  )
  template = env.get_template("index.html")

  # Start from a clean output dir with the static files in it.
  if OUTPUT_DIR.exists():
    shutil.rmtree(OUTPUT_DIR)
  shutil.copytree(STATIC_DIR, OUTPUT_DIR)

  html = template.render(title=TITLE, exchanges=exchanges, years=years, prices=prices)
  (OUTPUT_DIR / "index.html").write_text(html)

  (OUTPUT_DIR / "robots.txt").write_text(f"Sitemap: {SITE_URL}/sitemap.txt\n")
  (OUTPUT_DIR / "sitemap.txt").write_text(f"{SITE_URL}\n")

  print(f"Built index.html ({len(exchanges)} exchanges, {len(years)} years) into {OUTPUT_DIR}")


if __name__ == "__main__":
  main()
