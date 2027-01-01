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
- The page is a BTC → EUR calculator: an amount and a year give the value at the **median** across exchanges
  (`yearly_prices()` in `build.py`, computed with `Decimal` and rounded half-up to cents, so it matches the listed
  prices exactly). The year select starts at the previous tax year (the visitor's current year minus one, from the
  browser's date), falling back to the newest year if that one is missing.
- A fold-out in the calculator ("Middelste koers van N omwisselplatforms", `#per-omwisselplatform` in the URL
  opens it) explains the median and lists the same value per exchange, only for the exchanges with a price that year.
  Every value is a button that copies the number without the € sign (`copy_button()` macro).
- Below the calculator, a collapsed table holds every price: columns are the exchanges, sorted by YAML file name,
  rows are every year found in any file, newest first. A value of `'-'` is shown as `-` with no € sign. It stays in
  the HTML for crawlers and for checking the numbers.
- The calculator is plain inline JavaScript with no external libraries; the prices are embedded as JSON
  (`calculator_json()`). Without JavaScript the calculator stays hidden and only the table is available.
- Light and dark mode use Bootstrap 5.3's `data-bs-theme`, set by a script in the `<head>` of `base.html` from the
  visitor's saved choice (the sun/moon toggle, in `localStorage`) or the system setting. Use theme-aware colours
  (`var(--bs-...)`, `bg-body-tertiary`) or the `--site-*` variables in `base.html`, not fixed colours like `bg-light`.

## Yearly update convention

Around 1 January the new year is collected with `collect.py <year>`, then the site is rebuilt and deployed. All
exchanges are kept, including the ones with little BTC/EUR volume.
