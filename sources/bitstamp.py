import requests
from datetime import datetime

from sources.exchange import Exchange

class Bitstamp(Exchange):
  start_year = 2012
  api_url ="https://www.bitstamp.net/api/v2/ohlc/btceur/"

  def params(self, year):
    params = {
      "step": 3600,
      "limit": 24,
      "start": str(self.timestamp(year))
    }

    return params

  def open(self, year):
    json_response = requests.get(
      self.api_url,
      params = self.params(year)
    ).json()

    if not json_response["data"]["ohlc"]:
      return None

    # Hourly candles for the whole day, oldest first.
    # The open of the 00:00-01:00 candle is the price at 00:00.
    return json_response["data"]["ohlc"][0]["open"]
