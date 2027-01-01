import requests
from datetime import datetime

from sources.exchange import Exchange

class Bitvavo(Exchange):
  start_year = 2020
  api_url ="https://api.bitvavo.com/v2/BTC-EUR/candles"

  def params(self, year):
    timestamp = self.timestamp(year)

    # End timestamp is +24 hours, minus 1 second, to stay within the same day at 23:59:59.
    endTimestamp = timestamp + 86400 - 1

    params = {
      "interval": "1h",
      "start": str(timestamp)+"000",
      "end": str(endTimestamp)+"999"
    }

    return params

  def open(self, year):
    json_response = requests.get(
      self.api_url,
      params = self.params(year)
    ).json()

    if not json_response:
      return None

    # Hourly candles for the whole day, newest first.
    # The open of the 00:00-01:00 candle is the price at 00:00.
    return json_response[-1][1]
