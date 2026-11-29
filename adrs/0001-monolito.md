# ADR 0001 — Monolito modular

**Status:** aceito; implementado no PR #1.

## Contexto
O fluxo de confirmação precisa funcionar localmente e ser mantido por uma equipe pequena.

## Decisão
Executar em um processo com módulos separados.

## Alternativas consideradas
Microsserviços: comunicação e consistência distribuídas. Serverless: implantação externa e persistência compartilhada.

## Consequências
- Positiva: Instalação simples e chamadas locais.
- Negativa: Implantação e falhas compartilhadas.

## Implementação
PR de implementação: [#1](https://github.com/luiz67899/Rota-Certa/pull/1).

[rotacerta/service.py — linhas 5 a 18](https://github.com/luiz67899/Rota-Certa/blob/4144c61713002deda6bd59e03c5267bbbad5dbd3/rotacerta/service.py#L5-L18)

```python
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
```
