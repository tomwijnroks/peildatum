from abc import ABC, abstractmethod
from datetime import datetime
from dateutil import tz

class Exchange(ABC):
  timezone = "Europe/Amsterdam"

  def get(self, year):
    """Return the formatted BTC/EUR price at 1 January 00:00 CET of the year, or None if unknown."""
    if year < self.start_year:
      return None

    value = self.open(year)

    if value:
      return self.format(value)

    return None

  def format(self, value):
    formatted_value = '{:_.2f}'.format(float(value)).replace(".", ",").replace("_", ".")
    return formatted_value

  def timestamp(self, year):
    ts_timezone = tz.gettz(self.timezone)
    ts_datetime = datetime.fromisoformat(str(year)+"-01-01 00:00:00")
    ts_replaced = ts_datetime.replace(tzinfo=ts_timezone)
    return int(ts_replaced.timestamp())

  @abstractmethod
  def open(self, year):
    """Return the first price at or after 1 January 00:00 CET of the year (a number), or None."""
    raise NotImplementedError("Must override open")
