# peildatum
Files for the Bitcoin [peildatum](https://peildatum.nl) site.

# Generate (new) data
Collects data from the exchange API's or uses already existing data if no data came back from the API.

Needs the python version from `.python-version`, which can be installed via [pyenv](https://github.com/pyenv/pyenv) with `pyenv install`.

- Install dependencies `pip install -r requirements.txt`
- Collect new data `python collect.py`
- Build the site `python build.py`

By default only new data for the last 2 years is being collected. If you want to get data for a specific year, add it as a commandline argument: `python collect.py 2018`. Or use `python collect.py all` to get data for all years, which is pretty slow.

## Kraken API limits
Kraken does not offer an easy way to get the OHLC info for all the years (only the last year or so). In order to get all OHLC data for a whole day, multiple API calls must be made to get all trades that happened that day. Because Kraken has a strict API rate limit, a delay/sleep had to be added. Getting Kraken data is therefore really slow, compared to the other exchanges.

# Generating the html
`build.py` renders the static site from the OHLC yaml files in `data/ohlc/`, using the [Jinja2](https://jinja.palletsprojects.com) templates in `templates/`. The files in `static/` (css, favicon, etc.) are copied as they are.

```
python build.py
```

This writes all files to the `_site` dir, which then needs to be served by apache/nginx/etc. To look at the result locally:

```
python -m http.server --directory _site 4000
```

The page can now be accessed at [http://127.0.0.1:4000](http://127.0.0.1:4000).
