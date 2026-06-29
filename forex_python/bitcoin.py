from decimal import Decimal
import simplejson as json
import requests
from .converter import RatesNotAvailableError, DecimalFloatMismatchError


class BtcConverter(object):
    """
    Get Bitcoin rates and conversion
    """
    def __init__(self, force_decimal=False):
        self._force_decimal = force_decimal

    def _decode_rates(self, response, use_decimal=False):
        if self._force_decimal or use_decimal:
            decoded_data = json.loads(response.text, use_decimal=True)
        else:
            decoded_data = response.json()
        return decoded_data

    def get_latest_price(self, currency):
        """
        Get latest price of one Bitcoin to valid currency 1BTC => X USD
        """
        url = 'https://api.coinbase.com/v2/prices/BTC-{}/spot'.format(currency)
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            price_str = data.get('data', {}).get('amount', None)
            if price_str is not None:
                if self._force_decimal:
                    return Decimal(price_str)
                return float(price_str)
        return None

    def get_previous_price(self, currency, date_obj):
        """
        Get price for one Bitcoin on given date
        """
        date_str = date_obj.strftime('%Y-%m-%d')
        url = 'https://api.coinbase.com/v2/prices/BTC-{}/spot?date={}'.format(currency, date_str)
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            price_str = data.get('data', {}).get('amount', None)
            if price_str is not None:
                if self._force_decimal:
                    return Decimal(price_str)
                return float(price_str)
        raise RatesNotAvailableError("BitCoin Rates Source Not Ready For Given date")

    def get_previous_price_list(self, currency, start_date, end_date):
        """
        Get list of Bitcoin prices between two dates
        """
        from datetime import timedelta
        price_dict = {}
        curr_date = start_date
        while curr_date <= end_date:
            date_str = curr_date.strftime('%Y-%m-%d')
            url = 'https://api.coinbase.com/v2/prices/BTC-{}/spot?date={}'.format(currency, date_str)
            response = requests.get(url)
            if response.status_code == 200:
                data = response.json()
                price_str = data.get('data', {}).get('amount', None)
                if price_str is not None:
                    price_dict[date_str] = Decimal(price_str) if self._force_decimal else float(price_str)
            curr_date += timedelta(days=1)
        return price_dict

    def convert_to_btc(self, amount, currency):
        """
        Convert X amount to Bitcoin
        """
        if isinstance(amount, Decimal):
            use_decimal = True
        else:
            use_decimal = self._force_decimal

        url = 'https://api.coinbase.com/v2/prices/BTC-{}/spot'.format(currency)
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            price_str = data.get('data', {}).get('amount', None)
            if price_str:
                price = Decimal(price_str) if use_decimal else float(price_str)
                try:
                    converted_btc = amount/price
                    return converted_btc
                except TypeError:
                    raise DecimalFloatMismatchError("convert_to_btc requires amount parameter is of type Decimal when force_decimal=True")
        raise RatesNotAvailableError("BitCoin Rates Source Not Ready For Given date")

    def convert_btc_to_cur(self, coins, currency):
        """
        Convert X Bitcoin to valid currency amount
        """
        if isinstance(coins, Decimal):
            use_decimal = True
        else:
            use_decimal = self._force_decimal

        url = 'https://api.coinbase.com/v2/prices/BTC-{}/spot'.format(currency)
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            price_str = data.get('data', {}).get('amount', None)
            if price_str:
                price = Decimal(price_str) if use_decimal else float(price_str)
                try:
                    converted_amount = coins * price
                    return converted_amount
                except TypeError:
                    raise DecimalFloatMismatchError("convert_btc_to_cur requires coins parameter is of type Decimal when force_decimal=True")
        raise RatesNotAvailableError("BitCoin Rates Source Not Ready For Given date")

    def convert_to_btc_on(self, amount, currency, date_obj):
        """
        Convert X amount to Bitcoin based on a given date's rate
        """
        if isinstance(amount, Decimal):
            use_decimal = True
        else:
            use_decimal = self._force_decimal

        date_str = date_obj.strftime('%Y-%m-%d')
        url = 'https://api.coinbase.com/v2/prices/BTC-{}/spot?date={}'.format(currency, date_str)
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            price_str = data.get('data', {}).get('amount', None)
            if price_str:
                price = Decimal(price_str) if use_decimal else float(price_str)
                try:
                    converted_btc = amount/price
                    return converted_btc
                except TypeError:
                    raise DecimalFloatMismatchError("convert_to_btc_on requires amount parameter is of type Decimal when force_decimal=True")
        raise RatesNotAvailableError("Bitcoin rates source not ready for given date")

    def convert_btc_to_cur_on(self, coins, currency, date_obj):
        """
        Convert X Bitcoin to valid currency amount based on given's date rate
        """
        if isinstance(coins, Decimal):
            use_decimal = True
        else:
            use_decimal = self._force_decimal

        date_str = date_obj.strftime('%Y-%m-%d')
        url = 'https://api.coinbase.com/v2/prices/BTC-{}/spot?date={}'.format(currency, date_str)
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            price_str = data.get('data', {}).get('amount', None)
            if price_str:
                price = Decimal(price_str) if use_decimal else float(price_str)
                try:
                    converted_btc = coins*price
                    return converted_btc
                except TypeError:
                    raise DecimalFloatMismatchError("convert_btc_to_cur_on requires amount parameter is of type Decimal when force_decimal=True")
        raise RatesNotAvailableError("Bitcoin rates source not ready for given date")

    def get_symbol(self):
        """
        Here is the Unicode symbol for Bitcoin:
        """
        return "\u0E3F"

_Btc_Converter = BtcConverter()

get_btc_symbol = _Btc_Converter.get_symbol
convert_btc_to_cur_on = _Btc_Converter.convert_btc_to_cur_on
convert_to_btc_on = _Btc_Converter.convert_to_btc_on
convert_btc_to_cur = _Btc_Converter.convert_btc_to_cur
convert_to_btc = _Btc_Converter.convert_to_btc
get_latest_price = _Btc_Converter.get_latest_price
get_previous_price = _Btc_Converter.get_previous_price
get_previous_price_list = _Btc_Converter.get_previous_price_list
