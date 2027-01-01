# peildatum
Files for the Bitcoin [peildatum](https://peildatum.nl) site.

# Generate (new) data
Collects the BTC/EUR price at 1 January 00:00 CET (the price the Belastingdienst asks for) from the exchange API's, or keeps the existing data if no data came back from the API.

Needs the python version from `.python-version`, which can be installed via [pyenv](https://github.com/pyenv/pyenv) with `pyenv install`.

- Install dependencies `pip install -r requirements.txt`
- Collect new data `python collect.py`
- Build the site `python build.py`

By default only new data for the last 2 years is being collected. If you want to get data for a specific year, add it as a commandline argument: `python collect.py 2018`. Or use `python collect.py all` to get data for all years.

## Kraken
Kraken does not offer historical candles for all years, so for Kraken the price of the first trade at or after 00:00 is used.

# Generating the html
`build.py` renders the static site from the yaml files in `data/`, using the [Jinja2](https://jinja.palletsprojects.com) templates in `templates/`. The files in `static/` (css, favicon, etc.) are copied as they are.

```
python build.py
```

This writes all files to the `_site` dir, which then needs to be served by apache/nginx/etc. To look at the result locally:

```
python -m http.server --directory _site 4000
```

The page can now be accessed at [http://127.0.0.1:4000](http://127.0.0.1:4000).
