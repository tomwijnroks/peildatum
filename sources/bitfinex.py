import requests
from datetime import datetime

from sources.exchange import Exchange

class Bitfinex(Exchange):
  start_year = 2018
  api_url = "https://api-pub.bitfinex.com/v2/candles/trade:1h:tBTCEUR/hist"

  def params(self, year):
    timestamp = self.timestamp(year)
    # End timestamp is +24 hours, minus 1 second, to stay within the same day at 23:59:59.
    endTimestamp = timestamp + 86400 - 1

    params = {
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
