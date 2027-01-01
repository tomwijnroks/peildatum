import requests
from datetime import datetime

from sources.exchange import Exchange

class Binance(Exchange):
  start_year = 2021
  api_url = "https://api.binance.com/api/v3/klines"


  def params(self, year):
    timestamp = self.timestamp(year)

    # Endtime is +24 hours, minus 1 second, to stay within the same day at 23:59:59.
    endTime = timestamp + 86400 - 1
    params = {
      "interval": "1h",
      "symbol": "BTCEUR",
      "startTime": str(timestamp)+"000",
      "endTime": str(endTime)+"999"
    }

    return params

  def open(self, year):
    json_response = requests.get(
      self.api_url,
      params = self.params(year)
    ).json()

    if not json_response:
      return None

    # Hourly candles for the whole day, oldest first.
    # The open of the 00:00-01:00 candle is the price at 00:00.
    return json_response[0][1]
