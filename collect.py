from datetime import date
import yaml
import sys

from sources.binance import Binance
from sources.bitfinex import Bitfinex
from sources.bitstamp import Bitstamp
from sources.bitvavo import Bitvavo
from sources.coinbase import Coinbase
from sources.kraken import Kraken

end_year = date.today().year
start_year = 2012

# Create range of possible years to get prices for (desc).
years = list(range(end_year, start_year-1, -1))

# Create list of years to get new data for.
# If no argument is provided, the last two years will be used.
#
# Use: "all" to get data for all years (which takes multiple minutes).
# example: python collect.py all
#
# Provide a year to get data for that specific year.
# example: python collect.py 2017
if (len(sys.argv) > 1 and sys.argv[1] == 'all'):
  print("Argument provided to get ALL years.")
elif (len(sys.argv) > 1 and int(sys.argv[1]) in years):
  print("Argument provided to get specific year.")
  years = [int(sys.argv[1])]
else:
  print("No (valid) argument provided to get a specific year. Using the last two years.")
  years = [end_year, end_year-1]

print('Getting open prices for the following years: '+ str(years)+"\n")

# Define available exchanges.
exchanges = {
  'binance': Binance(),
  'bitfinex': Bitfinex(),
  'bitstamp': Bitstamp(),
  'bitvavo': Bitvavo(),
  'coinbase': Coinbase(),
  'kraken': Kraken(),
}

# Create a dict with the open prices per exchange: {exchange: {year: price}}.
prices = {}

# Loop exchanges and try to load existing data from yaml files.
for name, exchange in exchanges.items():
  prices[name] = {}
  try:
    with open("data/"+name+".yaml", "r") as stream:
      exchange_data = yaml.safe_load(stream)
      if exchange_data:
        prices[name] = exchange_data
  except FileNotFoundError:
    pass

# Loop years.
for year in years:
  print("Year " + str(year))
  # Loop exchanges and get the open price for the provided year.
  for name, exchange in exchanges.items():
    year_price = exchange.get(year)

    if year_price:
      prices[name][year] = year_price
    elif year not in prices[name]:
      prices[name][year] = '-'

    print("{exchange} {year} ({source}): {price}".format(
      exchange = name,
      year = year,
      source = 'data from API' if year_price else 'existing data',
      price = 'EUR '+prices[name][year] if prices[name][year] != '-' else 'unknown',
    ))

  print("")

# Define a custom representer for strings with numbers to make sure the amounts are quoted.
def quoted_presenter(dumper, data):
    if any(char.isdigit() for char in data):
      return dumper.represent_scalar('tag:yaml.org,2002:str', data, style="'")
    return dumper.represent_scalar('tag:yaml.org,2002:str', data, style="")
yaml.add_representer(str, quoted_presenter)

for name, values in prices.items():
  filename = "data/"+name+".yaml"
  with open(filename, 'w+') as outfile:
    yaml.dump(values, outfile, default_flow_style=False)
