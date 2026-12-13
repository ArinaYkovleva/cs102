import unittest
import os
import tempfile
from pathlib import Path

from src.lab5.order_processing import Order, OrderValidator, OrderProcessor, OrderWriter

class TestOrderValidator(unittest.TestCase):

    def test_valid_address(self):
        address = 'Россия. Москва. Москва. Пушкина'
        self.assertTrue(OrderValidator.validate_address(address))

    def test_empty_address(self):
        self.assertFalse(OrderValidator.validate_address(''))

    def test_invalid_address(self):
        address = 'Россия. Москва. Пушкина'
        self.assertFalse(OrderValidator.validate_address(address))

    def test_missing_address_part(self):
        address = 'Россия. . Москва. Пушкина'
        self.assertFalse(OrderValidator.validate_address(address))

    def test_valid_phone(self):
        self.assertTrue(OrderValidator.validate_phone('+7-921-456-78-90'))

    def test_empty_phone(self):
        self.assertFalse(OrderValidator.validate_phone(''))

    def test_invalid_phone(self):
        self.assertFalse(OrderValidator.validate_phone('+7-921-456-78'))

    def test_phone_without_plus(self):
        self.assertFalse(OrderValidator.validate_phone('7-921-456-78-90'))

    def test_phone_with_letters(self):
        self.assertFalse(OrderValidator.validate_phone('+7-abc-456-78-90'))

    def test_phone_with_another_code(self):
        self.assertTrue(OrderValidator.validate_phone('+3-921-456-78-90'))

    def test_phone_with_unicode_digits(self):
        self.assertFalse(OrderValidator.validate_phone('+7-１２３-456-78-90'))


class TestOrder(unittest.TestCase):

    def test_format_products(self):
        order = Order(
            '12345', ['Сыр', 'Молоко', 'Сыр'],
            'Иванов Иван', 'Россия. Москва. Москва. Пушкина',
            '+7-921-456-78-90', 'MAX'
        )
        self.assertEqual(order.format_products(), 'Сыр x2, Молоко')

    def test_single_products(self):
        order = Order(
            '12345', ['Сыр', 'Хлеб', 'Молоко'],
            'Иванов Иван', 'Россия. Москва. Москва. Пушкина',
            '+7-921-456-78-90', 'MAX'
        )
        self.assertEqual(order.format_products(), 'Сыр, Хлеб, Молоко')


class TestOrderProcessor(unittest.TestCase):

    def test_valid_order(self):
        processor = OrderProcessor()
        order = Order(
            '12345', ['Сыр'], 'Иванов Иван',
            'Россия. Москва. Москва. Пушкина',
            '+7-921-456-78-90', 'MAX'
        )
        processor.process_order(order)

        self.assertEqual(processor.valid_orders, [order])
        self.assertEqual(processor.invalid_orders, [])

    def test_invalid_address(self):
        processor = OrderProcessor()
        order = Order(
            '12345', ['Сыр'], 'Иванов Иван',
            '', '+7-921-456-78-90', 'MAX'
        )
        processor.process_order(order)

        self.assertEqual(processor.valid_orders, [])
        self.assertEqual(
            processor.invalid_orders,
            [('12345', '1', 'no data')]
        )

    def test_invalid_phone(self):
        processor = OrderProcessor()
        order = Order(
            '12345', ['Сыр'], 'Иванов Иван',
            'Россия. Москва. Москва. Пушкина',
            '+7-123', 'MAX'
        )
        processor.process_order(order)

        self.assertEqual(processor.valid_orders, [])
        self.assertEqual(
            processor.invalid_orders,
            [('12345', '2', '+7-123')]
        )

    def test_two_errors(self):
        processor = OrderProcessor()
        order = Order(
            '12345', ['Сыр'], 'Иванов Иван',
            '', '', 'MAX'
        )
        processor.process_order(order)

        self.assertEqual(processor.valid_orders, [])
        self.assertCountEqual(
            processor.invalid_orders,
            [('12345', '1', 'no data'),
             ('12345', '2', 'no data')]
        )

    def test_sort_order(self):
        processor = OrderProcessor()

        order1 = Order(
            '12341', ['Сыр'], 'Иванов Иван',
            'Франция. Иль-де-Франс. Париж. Риволи',
            '+7-921-456-78-90', 'MAX'
        )
        order2 = Order(
            '12342', ['Хлеб'], 'Петров Петр',
            'Россия. Москва. Москва. Пушкина',
            '+7-921-456-78-90', 'LOW'
        )
        order3 = Order(
            '12343', ['Молоко'], 'Сидоров Иван',
            'Россия. Москва. Москва. Пушкина',
            '+7-921-456-78-90', 'MAX'
        )
        order4 = Order(
            '12344', ['Чай'], 'Смирнова Анна',
            'Италия. Лацио. Рим. Колизей',
            '+7-921-456-78-90', 'MIDDLE'
        )

        processor.valid_orders = [order1, order2, order3, order4]
        processor.sort_order()

        self.assertEqual(
            processor.valid_orders,
            [order3, order2, order4, order1]
        )


class TestOrderFiles(unittest.TestCase):

    def test_read_and_save_orders(self):
        previous_directory = os.getcwd()

        with tempfile.TemporaryDirectory() as directory:
            try:
                os.chdir(directory)

                Path('orders.txt').write_text(
                    '12345;Сыр, Сыр;Иванов Иван;Россия. Москва. Москва. Пушкина;+7-921-456-78-90;MAX\n'
                    '12346;Хлеб;Петров Петр;;+7-123;LOW\n',
                    encoding='utf-8'
                )

                processor = OrderProcessor()
                processor.read_orders()
                processor.sort_order()

                OrderWriter.save_valid_orders(processor.valid_orders)
                OrderWriter.save_invalid_orders(processor.invalid_orders)

                self.assertEqual(
                    Path('order_country.txt').read_text(encoding='utf-8'),
                    '12345;Сыр x2;Иванов Иван;Москва. Москва. Пушкина;+7-921-456-78-90;MAX\n'
                )

                self.assertCountEqual(
                    Path('non_valid_orders.txt').read_text(
                        encoding='utf-8'
                    ).splitlines(),
                    ['12346;1;no data', '12346;2;+7-123']
                )

            finally:
                os.chdir(previous_directory)


if __name__ == '__main__':
    unittest.main()
