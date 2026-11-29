# 1. Contexto

Pequenas lojas que recebem pedidos por canais diferentes precisam conferir o estoque e calcular o custo de entrega antes de confirmar uma venda. O RotaCerta concentra essas operações em um programa de terminal.

O operador seleciona o SKU, a quantidade, a distância e a modalidade de entrega. O sistema calcula o total, confirma o pedido junto com a baixa de estoque e registra os eventos de confirmação e expedição pendente.

O projeto é novo. Não inclui pagamentos, autenticação, integração com transportadoras, carrinho com vários SKUs ou interface web. As tarifas são simuladas e os produtos iniciais são fixos.

Fluxo principal:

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
