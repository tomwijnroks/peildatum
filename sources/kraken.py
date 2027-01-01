import requests

from sources.exchange import Exchange

"""
Kraken does not provide historical OHLC candles via their API.
Instead the open price is taken from the first trade at or after 1 January 00:00 CET.
"""
class Kraken(Exchange):
  start_year = 2014
  api_url ="https://api.kraken.com/0/public/Trades"

  def params(self, year):
    params = {
      "pair": "XBTEUR",
      # Kraken expects the "since" timestamp in nanoseconds.
      "since": self.timestamp(year) * 1000000000
    }

    return params

  def open(self, year):
    json_response = requests.get(
      self.api_url,
      params = self.params(year)
    ).json()

    # The trades are sorted oldest first. Each trade is [price, volume, time, ...].
    trades = json_response["result"]["XXBTZEUR"]
    if not trades:
      return None

    first_trade = trades[0]
    # Only use the trade if it happened on 1 January itself.
    if float(first_trade[2]) >= self.timestamp(year) + 86400:
      return None

    return first_trade[0]
