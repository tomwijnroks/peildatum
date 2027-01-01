"""Build the static site into _site/ from the open prices in data/.

example: python build.py
"""
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
import shutil
import statistics

import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined

SITE_URL = "https://peildatum.nl"
TITLE = "Bitcoin waarde op 1 januari"
# The tables show the newest year plus this many years before it (the period relevant for the Belastingdienst).
# Older years are hidden behind a "Toon eerdere jaren" button (and shown without JavaScript).
VISIBLE_PAST_YEARS = 5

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
  """Turn a stored Dutch-formatted price ('47.085,00') into a Decimal, or None for '-'."""
  if value == "-":
    return None
  return Decimal(value.replace(".", "").replace(",", "."))


def format_price(value):
  """Format a Decimal Dutch style, like the stored prices: 47085 -> '47.085,00'."""
  return "{:_.2f}".format(value).replace(".", ",").replace("_", ".")


def yearly_prices(exchanges, years):
  """Return per year that has at least one known price, newest first:
  {year: {"exchanges": {exchange: price or None}, "median": price}}.

  The median is rounded to cents, so the calculator uses exactly the price shown in the table.
  """
  prices = {}
  for year in years:
    year_prices = {name: parse_price(data.get(year, "-")) for name, data in exchanges.items()}
    known = [price for price in year_prices.values() if price is not None]
    if known:
      prices[year] = {
        "exchanges": year_prices,
        "median": statistics.median(known).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP),
      }
  return prices


def calculator_json(prices):
  """The prices as plain numbers for the calculator script: {year: {"median": x, "exchanges": {name: x or None}}}."""
  to_number = lambda price: None if price is None else float(price)
  return {
    year: {
      "median": to_number(data["median"]),
      "exchanges": {name: to_number(price) for name, price in data["exchanges"].items()},
    }
    for year, data in prices.items()
  }


def main():
  exchanges = load_exchanges()
  # Rows: every year that appears in any exchange file, newest first.
  years = sorted({year for data in exchanges.values() for year in data}, reverse=True)
  prices = yearly_prices(exchanges, years)
  first_visible_year = years[0] - VISIBLE_PAST_YEARS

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

  html = template.render(
    title=TITLE,
    first_visible_year=first_visible_year,
    older_years=[year for year in years if year < first_visible_year],
    exchanges=exchanges,
    years=years,
    prices=prices,
    calculator_prices=calculator_json(prices),
    format_price=format_price,
  )
  (OUTPUT_DIR / "index.html").write_text(html)

  (OUTPUT_DIR / "robots.txt").write_text(f"Sitemap: {SITE_URL}/sitemap.txt\n")
  (OUTPUT_DIR / "sitemap.txt").write_text(f"{SITE_URL}\n")

  print(f"Built index.html ({len(exchanges)} exchanges, {len(years)} years) into {OUTPUT_DIR}")


if __name__ == "__main__":
  main()
