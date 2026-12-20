import datetime
from decimal import Decimal
from unittest import TestCase

from forex_python.nano import (NanoConverter, get_xno_symbol, get_latest_price,
                               get_previous_price, get_previous_price_list,
                               convert_to_xno, convert_xno_to_cur)
from forex_python.converter import RatesNotAvailableError


class TestNano(TestCase):

    def setUp(self):
        self.n = NanoConverter()

    def test_nano_symbol(self):
        self.assertEqual(self.n.get_symbol(), "\u04FE")
        self.assertEqual(get_xno_symbol(), "\u04FE")

    def test_latest_price_valid_currency(self):
        price = get_latest_price('usd')
        self.assertEqual(type(price), float)

    def test_latest_price_invalid_currency(self):
        self.assertFalse(self.n.get_latest_price('XYZ'))

    def test_previous_price_valid_currency(self):
        date_obj = datetime.datetime.today() - datetime.timedelta(days=15)
        price = get_previous_price('usd', date_obj)
        self.assertEqual(type(price), float)

    def test_previous_price_invalid_currency(self):
        date_obj = datetime.datetime.today() - datetime.timedelta(days=15)
        self.assertRaises(RatesNotAvailableError, get_previous_price, 'XYZ', date_obj)

    def test_previous_price_list_with_valid_currency(self):
        start_date = datetime.datetime.today() - datetime.timedelta(days=15)
        end_date = datetime.datetime.today()
        price_list = get_previous_price_list('usd', start_date, end_date)
        self.assertTrue(price_list)
        self.assertEqual(type(price_list), dict)

    def test_convert_to_xno_valid_currency(self):
        coins = convert_to_xno(250, 'usd')
        self.assertEqual(type(coins), float)

    def test_convert_to_xno_invalid_currency(self):
        self.assertRaises(RatesNotAvailableError, convert_to_xno, 250, 'XYZ')

    def test_convert_xno_to_cur_valid_currency(self):
        amount = convert_xno_to_cur(2, 'usd')
        self.assertEqual(type(amount), float)


class TestNanoForceDecimal(TestCase):

    def setUp(self):
        self.n = NanoConverter(force_decimal=True)

    def test_latest_price_valid_currency(self):
        price = self.n.get_latest_price('usd')
        self.assertEqual(type(price), Decimal)

    def test_convert_to_xno_with_valid_currency(self):
        coins = self.n.convert_to_xno(Decimal('250'), 'usd')
        self.assertEqual(type(coins), Decimal)
