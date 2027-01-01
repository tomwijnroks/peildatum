# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

Source for [peildatum.nl](https://peildatum.nl): a static Dutch-language site showing the BTC/EUR price on 1 January
(00:00 CET, Europe/Amsterdam) of every year, per exchange. People use it to value bitcoin for Dutch tax (box 3).
Two separate halves:

1. **Python collector** (`collect.py` + `sources/`) fetches OHLC data from exchange APIs and writes YAML.
2. **Jekyll site** (`docs/`) renders that YAML into HTML tables. There's no build step between them: the YAML files
   in `docs/_data/ohlc/` are the interface.

There's no test suite and no linter. `.editorconfig` sets 2-space indents (the Python code follows it too).

## Commands

Python (version in `.python-version`, virtualenv in `.venv`):

```
.venv/bin/pip install -r requirements.txt
.venv/bin/python collect.py          # current year + previous year
.venv/bin/python collect.py 2027     # a single year
.venv/bin/python collect.py all      # 2012..now (slow, mostly because of Kraken)
```

Ruby/Jekyll (version in `.ruby-version`; the README still says 3.2.6, which is outdated):

```
bundle install
bundle exec jekyll serve --livereload --source ./docs   # http://127.0.0.1:4000
bundle exec jekyll build --source ./docs                # writes _site/ for production
```

## Collector architecture

- `sources/exchange.py` defines the abstract `Exchange` base class. Each subclass sets `start_year` and `api_url` and
  implements `year(year)`, which returns raw `open/high/low/close` for 1 January of that year (00:00–23:59:59 local
  time, usually as hourly candles). `Exchange.get()` returns `None` for years before `start_year` and formats values
  Dutch style as strings (`'47.085,00'`: `.` for thousands, `,` for decimals).
- Kraken has no historical candles, so `sources/kraken.py` pages through raw trades (1000 per call, `sleep(1)` to stay
  under the rate limit) and resamples them with pandas. It is by far the slowest source.
- `collect.py` loads the existing YAML, overwrites only the years it got API data for, fills missing years with `'-'`,
  and writes back every exchange file. A failed or empty API response keeps the existing value. Its custom YAML
  representer quotes any string that contains digits, so amounts stay strings.
- To add an exchange: create a subclass in `sources/` and register it in the `exchanges` dict in `collect.py`. The site
  picks up the new `docs/_data/ohlc/<name>.yaml` without any template change.

## Site architecture

- `docs/index.html`, `high.html`, `low.html` and `close.html` differ only in the `ohlc_type` front matter. They all
  include `_includes/ohlc_page.html` → `ohlc_table.html`.
- `_includes/exchanges.jekyll` builds the column list from `site.data.ohlc`, sorted by name.
  `_includes/years.jekyll` takes the row list (years, newest first) from the keys of the **first** exchange file, so
  every YAML file must contain the same set of years.
- A value of `'-'` is shown as empty (no € sign).
- `docs/` is the site root because GitHub Pages can only build from that folder. Production runs on a separate server
  with a manual `jekyll build`.

## Yearly update convention

Around 1 January the new year is collected with `collect.py <year>`. Only the **open** value is published: after
collecting, set high/low/close for that year back to `'-'` by hand in every YAML file (collect.py writes all four).
All exchanges are kept, including the ones with little BTC/EUR volume.
