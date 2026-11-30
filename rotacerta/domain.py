from dataclasses import dataclass
from typing import Protocol
from uuid import uuid4


class OrderError(Exception):
    pass


@dataclass(frozen=True)
class Product:
    sku: str
    price_cents: int
    stock: int


@dataclass(frozen=True)
class Request:
    sku: str
    quantity: int
    distance_km: int

    def __post_init__(self):
        if not self.sku.strip() or self.quantity <= 0 or self.distance_km < 0:
            raise OrderError("SKU, quantidade ou distância inválida.")


@dataclass(frozen=True)
class Order:
    id: str
    sku: str
    quantity: int
    freight_cents: int
    total_cents: int

    @classmethod
    def create(cls, product: Product, request: Request, freight: int):
        return cls(
            uuid4().hex,
            product.sku,
            request.quantity,
            freight,
            product.price_cents * request.quantity + freight,
        )


class Freight(Protocol):
    def quote(self, request: Request) -> int: ...


class ProductReader(Protocol):
    def get(self, sku: str) -> Product: ...


class OrderWriter(Protocol):
    def confirm(self, order: Order) -> None: ...
