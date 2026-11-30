import sqlite3
import unittest

from rotacerta.domain import Order, OrderError, Product, Request
from rotacerta.events import OrderEvents
from rotacerta.freight import ExpressFreight, PickupFreight, StandardFreight
from rotacerta.service import Checkout
from rotacerta.storage import SQLiteStore


class Recorder:
    def __init__(self):
        self.orders = []

    def update(self, order):
        self.orders.append(order)


class CheckoutTests(unittest.TestCase):
    def setUp(self):
        self.connection = sqlite3.connect(":memory:")
        self.addCleanup(self.connection.close)
        self.store = SQLiteStore(self.connection)
        self.store.initialize()
        self.events = OrderEvents()
        self.recorder = Recorder()
        self.events.subscribe(self.recorder)
        self.checkout = Checkout(self.store, self.store, self.events)

    def test_confirmation(self):
        order = self.checkout.place(Request("CX01", 2, 10), StandardFreight())
        self.assertEqual(order.total_cents, 6050)
        self.assertEqual(self.store.get("CX01").stock, 98)
        self.assertEqual(self.store.list_orders(), [order])
        self.assertEqual(self.recorder.orders, [order])

    def test_freight_strategies(self):
        request = Request("CX01", 2, 10)
        for strategy, expected in [
            (StandardFreight(), 1050),
            (ExpressFreight(), 2300),
            (PickupFreight(), 0),
        ]:
            with self.subTest(strategy=type(strategy).__name__):
                self.assertEqual(strategy.quote(request), expected)

    def test_invalid_request(self):
        with self.assertRaises(OrderError):
            Request("CX01", 0, 10)

    def test_missing_product(self):
        with self.assertRaises(OrderError):
            self.checkout.place(Request("missing", 1, 10), PickupFreight())

    def test_insufficient_stock(self):
        with self.assertRaises(OrderError):
            self.checkout.place(Request("CX01", 101, 0), PickupFreight())
        self.assertEqual(self.store.list_orders(), [])
        self.assertEqual(self.recorder.orders, [])
        self.assertEqual(self.store.get("CX01").stock, 100)

    def test_atomic_rollback(self):
        order = Order.create(Product("CX01", 2500, 100), Request("CX01", 2, 0), 0)
        self.store.confirm(order)
        with self.assertRaises(sqlite3.IntegrityError):
            self.store.confirm(order)
        self.assertEqual(self.store.get("CX01").stock, 98)
        self.assertEqual(self.store.list_orders(), [order])

    def test_storage_rechecks_stock(self):
        order = Order.create(Product("CX01", 2500, 100), Request("CX01", 101, 0), 0)
        with self.assertRaises(OrderError):
            self.store.confirm(order)
        self.assertEqual(self.store.get("CX01").stock, 100)

    def test_negative_quantity(self):
        with self.assertRaises(OrderError):
            Request("CX01", -1, 10)

    def test_negative_distance(self):
        with self.assertRaises(OrderError):
            Request("CX01", 1, -1)

    def test_empty_sku(self):
        with self.assertRaises(OrderError):
            Request("", 1, 10)

    def test_whitespace_sku(self):
        with self.assertRaises(OrderError):
            Request("   ", 1, 10)

    def test_exact_stock_quantity(self):
        order = self.checkout.place(
            Request("CX01", 100, 0),
            PickupFreight(),
        )

        self.assertEqual(self.store.get("CX01").stock, 0)
        self.assertEqual(order.quantity, 100)
        self.assertEqual(order.total_cents, 250000)

    def test_consecutive_orders(self):
        first = self.checkout.place(
            Request("CX01", 10, 0),
            PickupFreight(),
        )

        second = self.checkout.place(
            Request("CX01", 20, 0),
            PickupFreight(),
        )

        self.assertEqual(self.store.get("CX01").stock, 70)
        self.assertEqual(self.store.list_orders(), [first, second])
        self.assertNotEqual(first.id, second.id)
        self.assertEqual(self.recorder.orders, [first, second])

    def test_initialize_preserves_existing_data(self):
        order = self.checkout.place(
            Request("CX01", 10, 0),
            PickupFreight(),
        )

        self.store.initialize()

        self.assertEqual(self.store.get("CX01").stock, 90)
        self.assertEqual(self.store.list_orders(), [order])


if __name__ == "__main__":
    unittest.main()
