# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

Source for [peildatum.nl](https://peildatum.nl): a static Dutch-language site showing the BTC/EUR price on 1 January
(00:00 CET, Europe/Amsterdam) of every year, per exchange. People use it to value bitcoin for Dutch tax (box 3):
the Belastingdienst wants the price at 00:00, so the project only deals with that open price (no high/low/close).
Two separate halves:

1. **Python collector** (`collect.py` + `sources/`) fetches the open price from exchange APIs and writes YAML.
2. **Site builder** (`build.py` + `templates/`) renders that YAML into static HTML tables with Jinja2. The YAML files
   in `data/` (one per exchange, `year: 'price'`) are the only link between the two.

There's no test suite and no linter. `.editorconfig` sets 2-space indents (the Python code follows it too).

## Commands

Python (version in `.python-version`, virtualenv in `.venv`):

```
.venv/bin/pip install -r requirements.txt
.venv/bin/python collect.py          # current year + previous year
.venv/bin/python collect.py 2027     # a single year
.venv/bin/python collect.py all      # 2012..now
.venv/bin/python build.py            # renders _site/ (deleted and rebuilt each time)
.venv/bin/python -m http.server --directory _site 4000   # preview at http://127.0.0.1:4000
```

## Collector architecture

- `sources/exchange.py` defines the abstract `Exchange` base class. Each subclass sets `start_year` and `api_url` and
  implements `open(year)`, which returns the raw price at 1 January 00:00 CET, or `None`. The candle exchanges request
  that day's hourly candles and take the open of the 00:00 candle: mind whether an API returns them oldest or newest
  first. `Exchange.get()` returns `None` for years before `start_year` and formats the price Dutch style as a string
  (`'47.085,00'`: `.` for thousands, `,` for decimals).
- Kraken has no historical candles, so `sources/kraken.py` takes the price of the first trade at or after 00:00
  (one API call).
- `collect.py` loads the existing YAML, overwrites only the years it got API data for, fills missing years with `'-'`,
  and writes back every exchange file. A failed or empty API response keeps the existing value. Its custom YAML
  representer quotes any string that contains digits, so amounts stay strings.
- To add an exchange: create a subclass in `sources/` and register it in the `exchanges` dict in `collect.py`. The site
  picks up the new `data/<name>.yaml` without any template change.

## Site architecture

- `build.py` renders `templates/index.html` (which extends `templates/base.html`) into `_site/index.html`, the only
  page. Then it copies `static/` and writes `robots.txt` and `sitemap.txt` from `SITE_URL`.
- The page has two views, switched by a toggle at the top: the **median** across exchanges per year (the default)
  and the **per-exchange** table (`#per-omwisselplatform` in the URL). The median is computed in `build.py`
  (`yearly_prices()`) with `Decimal` and rounded half-up to cents, so the calculator multiplies by exactly the price
  shown in the table.
- Per-exchange table: columns are the exchanges, sorted by YAML file name. Rows are every year found in any file,
  newest first. A value of `'-'` is shown as `-` with no € sign.
- Both tables show the newest year plus the `VISIBLE_PAST_YEARS` (`build.py`, 5) years before it, the period the
  Belastingdienst cares about. Older years start hidden (in the HTML, with a `<noscript>` fallback) behind one shared
  "Toon eerdere jaren" toggle. The cutoff moves along when a new year is collected. The calculator's year select
  always lists every year, and starts at the previous tax year (the visitor's current year minus one, from the
  browser's date), falling back to the newest year if that one is missing.
- Below the tables is a BTC → EUR calculator. It follows the current view (in the per-exchange view it also has an
  exchange select). The toggle and calculator are plain inline JavaScript with no external libraries, and the prices
  are embedded as JSON (`calculator_json()`). Without JavaScript both tables are shown and the toggle and calculator
  stay hidden.

## Yearly update convention

Around 1 January the new year is collected with `collect.py <year>`, then the site is rebuilt and deployed. All
exchanges are kept, including the ones with little BTC/EUR volume.
