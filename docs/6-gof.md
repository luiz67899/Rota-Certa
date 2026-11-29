# 6. Padrões GoF

## Strategy — comportamental

O cálculo muda conforme o tipo de entrega. Em vez de espalhar condicionais na confirmação, Checkout recebe o algoritmo escolhido pela CLI.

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

```mermaid
classDiagram
    class Freight {
        <<interface>>
        +quote(request) int
    }
    class Checkout {
        +place(request, freight) Order
    }
    class StandardFreight
    class ExpressFreight
    class PickupFreight
    Checkout ..> Freight
    Freight <|.. StandardFreight
    Freight <|.. ExpressFreight
    Freight <|.. PickupFreight
```

[Fonte](../diagrams/strategy.mmd)

Benefício: tarifas independentes. Custo: mais classes e um ponto de registro das modalidades.

## Adapter — estrutural

O domínio trabalha com Product e Order, enquanto sqlite3 retorna tuplas e executa comandos SQL. SQLiteStore adapta essa interface às portas de leitura e gravação.

[rotacerta/storage.py — linhas 29 a 35](https://github.com/luiz67899/Rota-Certa/blob/4144c61713002deda6bd59e03c5267bbbad5dbd3/rotacerta/storage.py#L29-L35)

```python
def get(self, sku: str) -> Product:
    row = self.connection.execute(
        "SELECT sku, price_cents, stock FROM products WHERE sku = ?", (sku,)
    ).fetchone()
    if row is None:
        raise OrderError("Produto não encontrado.")
    return Product(*row)
```

```mermaid
classDiagram
    class ProductReader {
        <<interface>>
        +get(sku) Product
    }
    class OrderWriter {
        <<interface>>
        +confirm(order)
    }
    class SQLiteStore {
        +get(sku) Product
        +confirm(order)
    }
    class Connection {
        +execute(sql, params)
    }
    ProductReader <|.. SQLiteStore
    OrderWriter <|.. SQLiteStore
    SQLiteStore --> Connection
```

[Fonte](../diagrams/adapter.mmd)

Benefício: o caso de uso não conhece SQL nem tuplas. Custo: conversão e manutenção do adaptador.

## Observer — comportamental

A confirmação precisa registrar a venda e comunicar expedição pendente sem colocar essas duas tarefas em Checkout. Os assinantes recebem o pedido após a gravação.

[rotacerta/events.py — linhas 14 a 26](https://github.com/luiz67899/Rota-Certa/blob/4144c61713002deda6bd59e03c5267bbbad5dbd3/rotacerta/events.py#L14-L26)

```python
class OrderEvents:
    def __init__(self):
        self.subscribers: list[Subscriber] = []

    def subscribe(self, subscriber: Subscriber) -> None:
        self.subscribers.append(subscriber)

    def publish(self, order: Order) -> None:
        for subscriber in self.subscribers:
            try:
                subscriber.update(order)
            except (OSError, ValueError):
                logger.exception("Falha na notificação do pedido %s", order.id)
```

```mermaid
classDiagram
    class OrderEvents {
        +subscribe(subscriber)
        +publish(order)
    }
    class Subscriber {
        <<interface>>
        +update(order)
    }
    class AuditLog
    class DispatchNotice
    OrderEvents o--> Subscriber
    Subscriber <|.. AuditLog
    Subscriber <|.. DispatchNotice
```

[Fonte](../diagrams/observer.mmd)

Benefício: novos assinantes podem ser registrados sem alterar o caso de uso. Custo: a execução é indireta e síncrona; não há garantia de reentrega após uma falha.
