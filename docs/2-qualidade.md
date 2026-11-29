# 2. Atributos de qualidade

| Atributo (ISO/IEC 25010:2023) | Motivo | Decisão | Medida observável |
|---|---|---|---|
| Adequação funcional | Uma venda não pode gerar total incorreto nem estoque negativo. | [ADR 0002](../adrs/0002-sqlite.md) | Testes de cálculo, estoque e reversão passam. |
| Manutenibilidade | Tarifas podem mudar sem afetar a confirmação. | [ADR 0003](../adrs/0003-portas.md), [ADR 0005](../adrs/0005-frete.md) | Nova estratégia pode ser usada sem editar Checkout. |
| Confiabilidade | A gravação do pedido e a baixa devem ocorrer juntas. | [ADR 0002](../adrs/0002-sqlite.md) | Falha de INSERT mantém estoque e pedidos anteriores. |

Esses atributos têm prioridade sobre escalabilidade horizontal porque a versão atende uma operação pequena e local. O trade-off é aceitar concorrência de escrita limitada no SQLite para reduzir infraestrutura e manter consistência.

### Evidência da gravação atômica

[rotacerta/storage.py — linhas 37 a 49](https://github.com/luiz67899/Rota-Certa/blob/4144c61713002deda6bd59e03c5267bbbad5dbd3/rotacerta/storage.py#L37-L49)

```python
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
```

O teste `test_atomic_rollback` em [tests/test_checkout.py](../tests/test_checkout.py) força uma falha após a baixa e verifica a reversão.

### Evidência da alteração de tarifa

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
