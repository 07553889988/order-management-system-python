import json
from abc import ABC, abstractmethod


# ----------- Domain Layer -----------

class Order(ABC):
    def __init__(self, order_id, customer_name):
        self.order_id = order_id
        self.customer_name = customer_name

    @abstractmethod
    def calculate_total(self):
        pass

    def to_dict(self):
        return {
            "order_id": self.order_id,
            "customer": self.customer_name,
            "order_type": self.__class__.__name__,
            "total_amount": self.calculate_total()
        }


class OnlineOrder(Order):
    def __init__(self, order_id, customer_name, items_total):
        super().__init__(order_id, customer_name)
        self.items_total = items_total

    def calculate_total(self):
        delivery_charge = 50
        return self.items_total + delivery_charge


class StorePickupOrder(Order):
    def __init__(self, order_id, customer_name, items_total, discount):
        super().__init__(order_id, customer_name)
        self.items_total = items_total
        self.discount = discount

    def calculate_total(self):
        return self.items_total - self.discount


# ----------- Persistence Layer -----------

class OrderRepository:
    FILE_NAME = "orders.json"

    @classmethod
    def save(cls, orders):
        try:
            with open(cls.FILE_NAME, "w") as file:
                json.dump([order.to_dict() for order in orders], file, indent=4)
        except IOError as error:
            raise RuntimeError("Failed to save order data") from error

    @classmethod
    def load(cls):
        try:
            with open(cls.FILE_NAME, "r") as file:
                return json.load(file)
        except FileNotFoundError:
            return []
        except IOError as error:
            raise RuntimeError("Failed to load order data") from error


# ----------- Application Layer -----------

class OrderService:
    def __init__(self):
        self.orders = []

    def create_order(self, order):
        self.orders.append(order)

    def save_all(self):
        OrderRepository.save(self.orders)

    def list_orders(self):
        return [order.to_dict() for order in self.orders]


# ----------- Entry Point -----------

if __name__ == "__main__":
    service = OrderService()

    service.create_order(OnlineOrder(101, "Alice", 1200))
    service.create_order(StorePickupOrder(102, "Bob", 1500, 200))

    service.save_all()

    for order in service.list_orders():
        print(order)
