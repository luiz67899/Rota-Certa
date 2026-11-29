import sqlite3

from rotacerta.domain import Order, OrderError, Product


class SQLiteStore:
    def __init__(self, connection: sqlite3.Connection):
        self.connection = connection

    def initialize(self) -> None:
        with self.connection:
            self.connection.executescript("""
                CREATE TABLE IF NOT EXISTS products (
                    sku TEXT PRIMARY KEY,
                    price_cents INTEGER NOT NULL CHECK(price_cents >= 0),
                    stock INTEGER NOT NULL CHECK(stock >= 0)
                );
                CREATE TABLE IF NOT EXISTS orders (
                    id TEXT PRIMARY KEY,
                    sku TEXT NOT NULL,
                    quantity INTEGER NOT NULL CHECK(quantity > 0),
                    freight_cents INTEGER NOT NULL CHECK(freight_cents >= 0),
                    total_cents INTEGER NOT NULL CHECK(total_cents >= 0)
                );
                INSERT OR IGNORE INTO products VALUES ('CX01', 2500, 100);
                INSERT OR IGNORE INTO products VALUES ('CX02', 4500, 50);
            """)

    def get(self, sku: str) -> Product:
        row = self.connection.execute(
            "SELECT sku, price_cents, stock FROM products WHERE sku = ?", (sku,)
        ).fetchone()
        if row is None:
            raise OrderError("Produto não encontrado.")
        return Product(*row)

    def confirm(self, order: Order) -> None:
        with self.connection:
            # A condição também protege contra vendas concorrentes.
            result = self.connection.execute(
                "UPDATE products SET stock = stock - ? WHERE sku = ? AND stock >= ?",
                (order.quantity, order.sku, order.quantity),
            )
            if result.rowcount != 1:
                raise OrderError("Estoque insuficiente.")
            self.connection.execute(
                "INSERT INTO orders VALUES (?, ?, ?, ?, ?)",
                (order.id, order.sku, order.quantity, order.freight_cents, order.total_cents),
            )

    def list_orders(self) -> list[Order]:
        rows = self.connection.execute(
            "SELECT id, sku, quantity, freight_cents, total_cents FROM orders ORDER BY rowid"
        )
        return [Order(*row) for row in rows]
