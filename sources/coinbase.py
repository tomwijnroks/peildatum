import requests
from datetime import datetime
from dateutil import tz

from sources.exchange import Exchange

class Coinbase(Exchange):
  start_year = 2016
  api_url ="https://api.exchange.coinbase.com/products/BTC-EUR/candles"

  def params(self, year):
    params = {
      "granularity": 3600,
      "start": self.__custom_time(year),
      "end": self.__custom_time(year, True)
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
    return json_response[-1][3]

  def __custom_time(self, year, use_end_date = False):
    # Prepare timezones for conversion.
    from_zone = tz.gettz(self.timezone)
    to_zone = tz.gettz('UTC')

    # Start with utc date.
    utc = datetime.fromisoformat(str(year)+"-01-01 00:00:00")

    if (use_end_date):
      utc = datetime.fromisoformat(str(year)+"-01-01 23:59:59")

    utc = utc.replace(tzinfo=from_zone)
    # Convert to local date.
    localtime = utc.astimezone(to_zone)

    # Coinbase requires ISO 8601 without the timezone/offset (strip all after '+' character).
    return str(localtime.isoformat()).split("+", 1)[0]
