class Order:
    def __init__(self, order_id, products, name, address, phone, priority):
        self.order_id = order_id
        self.products = products
        self.name = name
        self.address = address
        self.phone = phone
        self.priority = priority

    def format_products(self):
        product_counts ={}
        for product in self.products:
            if product not in product_counts:
                product_counts[product] = 1
            else:
                product_counts[product] += 1

        formatted_product =[]
        for key, value in product_counts.items():
            if value == 1:
                formatted_product.append(key)
            else:
                formatted_product.append(f'{key} x{value}')
        formatted_product = ', '.join(formatted_product)
        return formatted_product

class OrderValidator:
    @staticmethod
    def validate_address(address):
        address_parts = address.split('. ')
        if address.strip() == '':
            return False
        elif len(address_parts) == 4:
            for i in address_parts:
                if i.strip() == '':
                    return False

            return True
        elif len(address_parts) != 4:
            return False

    @staticmethod
    def validate_phone(phone):
        phone_parts = phone.split('-')
        if phone.strip() == '':
            return False
        elif phone[0] != '+':
            return False
        elif  len(phone_parts) == 5 and len(phone_parts[0]) == 2 and len(phone_parts[3]) == 2 and len(phone_parts[4]) == 2 and len(phone_parts[1]) == 3 and len(phone_parts[2]) == 3:
            if phone_parts[0][1] not in '1234567890':
                return False
            for i in range(1, 5):
                if not phone_parts[i].isdigit() or not phone_parts[i].isascii():
                    return False
            return True
        else:
            return False

class OrderProcessor:
    def __init__(self):
        self.valid_orders = []
        self.invalid_orders = []

    def read_orders(self):
        f = open('orders.txt', 'r', encoding='utf-8')
        for line in f:
            line = line.strip().split(';')
            order = Order(line[0],line[1].split(', '), line[2], line[3], line[4], line[5])
            self.process_order(order)
        f.close()

    def process_order(self, order):
        address = order.address
        phone = order.phone
        address_validate = OrderValidator.validate_address(address)
        phone_validate = OrderValidator.validate_phone(phone)

        if address_validate is False:
            if address.strip() != '':
                error = (order.order_id, '1', address)
                self.invalid_orders.append(error)
            else:
                error = (order.order_id, '1', 'no data')
                self.invalid_orders.append(error)

        if phone_validate is False:
            if phone.strip() != '':
                error = (order.order_id, '2', phone)
                self.invalid_orders.append(error)
            else:
                error = (order.order_id, '2', 'no data')
                self.invalid_orders.append(error)

        if address_validate is True and phone_validate is True:
            self.valid_orders.append(order)

    def sort_order(self):
        priority_order = {'MAX': 0, 'MIDDLE': 1, 'LOW': 2}
        def sorting_key(order):
            address = order.address.split('.')
            country = address[0]

            if country == 'Россия' or country == 'Российская Федерация':
                country_priority = 0
            else:
                country_priority = 1
            delivery_priority = priority_order[order.priority]
            sort_key = (country_priority, country, delivery_priority)
            return sort_key

        self.valid_orders.sort(key = sorting_key)

class OrderWriter:
    @staticmethod
    def save_valid_orders(valid_orders):
        f = open('order_country.txt', 'w', encoding='utf-8')
        for order in valid_orders:
            products = order.format_products()
            address = '.'.join(order.address.split('.')[1:]).strip()
            order_line = f'{order.order_id};{products};{order.name};{address};{order.phone};{order.priority}\n'
            f.write(order_line)
        f.close()

    @staticmethod
    def save_invalid_orders(invalid_orders):
        f = open('non_valid_orders.txt', 'w', encoding='utf-8')
        for error in invalid_orders:
            error_line = ';'.join(error) + '\n'
            f.write(error_line)
        f.close()

if __name__ == '__main__':
    processor = OrderProcessor()
    processor.read_orders()
    processor.sort_order()
    OrderWriter.save_valid_orders(processor.valid_orders)
    OrderWriter.save_invalid_orders(processor.invalid_orders)



