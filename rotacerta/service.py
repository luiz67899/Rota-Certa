from rotacerta.domain import Freight, Order, OrderError, OrderWriter, ProductReader, Request
from rotacerta.events import OrderEvents


class Checkout:
    def __init__(self, products: ProductReader, orders: OrderWriter, events: OrderEvents):
        self.products = products
        self.orders = orders
        self.events = events

    def place(self, request: Request, freight: Freight) -> Order:
        product = self.products.get(request.sku)
        if request.quantity > product.stock:
            raise OrderError("Estoque insuficiente.")
        order = Order.create(product, request, freight.quote(request))
        self.orders.confirm(order)
        self.events.publish(order)
        return order
