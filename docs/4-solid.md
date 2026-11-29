# 4. SOLID

## SRP — Responsabilidade única

Checkout coordena a venda. A persistência fica em SQLiteStore e o cálculo das tarifas fica nas estratégias. Uma alteração em SQL não exige editar Checkout.

[rotacerta/service.py — linhas 11 a 18](https://github.com/luiz67899/Rota-Certa/blob/4144c61713002deda6bd59e03c5267bbbad5dbd3/rotacerta/service.py#L11-L18)

```python
def place(self, request: Request, freight: Freight) -> Order:
    product = self.products.get(request.sku)
    if request.quantity > product.stock:
        raise OrderError("Estoque insuficiente.")
    order = Order.create(product, request, freight.quote(request))
    self.orders.confirm(order)
    self.events.publish(order)
    return order
```

## OCP — Aberto/fechado

Checkout recebe uma estratégia. Uma nova modalidade exige implementação de quote e registro na CLI, não mudança no caso de uso.

[rotacerta/domain.py — linhas 47 a 48](https://github.com/luiz67899/Rota-Certa/blob/4144c61713002deda6bd59e03c5267bbbad5dbd3/rotacerta/domain.py#L47-L48)

```python
class Freight(Protocol):
    def quote(self, request: Request) -> int: ...
```

## LSP — Substituição de Liskov

As três estratégias aceitam o mesmo Request válido e retornam frete não negativo em centavos, sem mudar as condições de entrada. O teste de estratégias exercita o contrato comum.

[rotacerta/freight.py — linhas 4 a 16](https://github.com/luiz67899/Rota-Certa/blob/4144c61713002deda6bd59e03c5267bbbad5dbd3/rotacerta/freight.py#L4-L16)

```python
class StandardFreight:
    def quote(self, request: Request) -> int:
        return 800 + 15 * request.distance_km + 50 * request.quantity


class ExpressFreight:
    def quote(self, request: Request) -> int:
        return 1800 + 30 * request.distance_km + 100 * request.quantity


class PickupFreight:
    def quote(self, request: Request) -> int:
        return 0
```

## ISP — Segregação de interfaces

Leitura de produto e confirmação do pedido têm contratos distintos. Um consumidor que apenas consulta produtos não precisa implementar confirmação.

[rotacerta/domain.py — linhas 51 a 56](https://github.com/luiz67899/Rota-Certa/blob/4144c61713002deda6bd59e03c5267bbbad5dbd3/rotacerta/domain.py#L51-L56)

```python
class ProductReader(Protocol):
    def get(self, sku: str) -> Product: ...


class OrderWriter(Protocol):
    def confirm(self, order: Order) -> None: ...
```

## DIP — Inversão de dependência

O caso de uso conhece portas de domínio, não sqlite3. A composição escolhe a implementação concreta.

[rotacerta/service.py — linhas 6 a 9](https://github.com/luiz67899/Rota-Certa/blob/4144c61713002deda6bd59e03c5267bbbad5dbd3/rotacerta/service.py#L6-L9)

```python
def __init__(self, products: ProductReader, orders: OrderWriter, events: OrderEvents):
    self.products = products
    self.orders = orders
    self.events = events
```
