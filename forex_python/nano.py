import datetime
from decimal import Decimal

import requests

from .converter import DecimalFloatMismatchError, RatesNotAvailableError


class NanoConverter(object):
    """Get Nano (XNO) rates and conversion"""
    _COIN_URL = 'https://api.coingecko.com/api/v3/coins/nano'
    _HISTORY_URL = 'https://api.coingecko.com/api/v3/coins/nano/history'
    _RANGE_URL = 'https://api.coingecko.com/api/v3/coins/nano/market_chart/range'

    def __init__(self, force_decimal=False):
        self._force_decimal = force_decimal

    def _number(self, value, use_decimal=False):
        if self._force_decimal or use_decimal:
            return Decimal(str(value))
        return float(value)

    def _current_price(self, currency, date_obj=None):
        if date_obj is None:
            url = self._COIN_URL
            params = {
                'localization': 'false', 'tickers': 'false',
                'market_data': 'true', 'community_data': 'false',
                'developer_data': 'false', 'sparkline': 'false',
            }
        else:
            url = self._HISTORY_URL
            params = {
                'date': date_obj.strftime('%d-%m-%Y'),
                'localization': 'false',
            }
        response = requests.get(url, params=params)
        if response.status_code == 200:
            data = response.json()
            prices = data.get('market_data', {}).get('current_price', {})
            return prices.get(currency.lower(), None)
        return None

    def get_latest_price(self, currency):
        """Get latest price of one Nano (XNO) in a valid currency"""
        price = self._current_price(currency)
        return None if price is None else self._number(price)

    def get_previous_price(self, currency, date_obj):
        """Get price of one Nano (XNO) on a given date"""
        price = self._current_price(currency, date_obj)
        if price is None:
            raise RatesNotAvailableError(
                "Nano rates source not ready for given date")
        return self._number(price)

    def get_previous_price_list(self, currency, start_date, end_date):
        """Get list of Nano (XNO) prices between two dates"""
        epoch = datetime.datetime(1970, 1, 1)
        params = {
            'vs_currency': currency.lower(),
            'from': int((start_date - epoch).total_seconds()),
            'to': int((end_date - epoch).total_seconds()),
        }
        response = requests.get(self._RANGE_URL, params=params)
        if response.status_code != 200:
            return {}
        result = {}
        for timestamp, price in response.json().get('prices', []):
            day = (epoch + datetime.timedelta(
                milliseconds=timestamp)).strftime('%Y-%m-%d')
            result[day] = self._number(price)
        return result

    def _convert(self, amount, currency, date_obj, to_coin):
        use_decimal = isinstance(amount, Decimal) or self._force_decimal
        price = self._current_price(currency, date_obj)
        if not price:
            raise RatesNotAvailableError(
                "Nano rates source not ready for given date")
        price = self._number(price, use_decimal)
        try:
            return amount / price if to_coin else amount * price
        except TypeError:
            raise DecimalFloatMismatchError(
                "Nano conversion requires amount of type Decimal "
                "when force_decimal=True")

    def convert_to_xno(self, amount, currency):
        """Convert X amount to Nano (XNO)"""
        return self._convert(amount, currency, None, True)

    def convert_xno_to_cur(self, coins, currency):
        """Convert X Nano (XNO) to a valid currency amount"""
        return self._convert(coins, currency, None, False)

    def convert_to_xno_on(self, amount, currency, date_obj):
        """Convert X amount to Nano (XNO) based on a given date's rate"""
        return self._convert(amount, currency, date_obj, True)

    def convert_xno_to_cur_on(self, coins, currency, date_obj):
        """Convert X Nano (XNO) to a valid currency amount on a given date"""
        return self._convert(coins, currency, date_obj, False)

    def get_symbol(self):
        """Unicode symbol for Nano (XNO)"""
        return "\u04FE"


_Nano_Converter = NanoConverter()

get_xno_symbol = _Nano_Converter.get_symbol
convert_xno_to_cur_on = _Nano_Converter.convert_xno_to_cur_on
convert_to_xno_on = _Nano_Converter.convert_to_xno_on
convert_xno_to_cur = _Nano_Converter.convert_xno_to_cur
convert_to_xno = _Nano_Converter.convert_to_xno
get_latest_price = _Nano_Converter.get_latest_price
get_previous_price = _Nano_Converter.get_previous_price
get_previous_price_list = _Nano_Converter.get_previous_price_list
