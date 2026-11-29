# ADR 0002 — Persistência SQLite

**Status:** proposto; implementação disponível no PR #1.

## Contexto
A baixa e o pedido precisam ser gravados juntos.

## Decisão
SQLite com atualização condicional e transação.

## Alternativas consideradas
JSON: difícil garantir atomicidade. PostgreSQL: exige serviço adicional.

## Consequências
- Positiva: Rollback e persistência local.
- Negativa: Escritas concorrentes limitadas.

## Implementação
PR de implementação: [#1](https://github.com/luiz67899/Rota-Certa/pull/1).

[rotacerta/storage.py — linhas 37 a 49](https://github.com/luiz67899/Rota-Certa/blob/77e023cb4cbfbb90f23d516ef2161f74160cbf77/rotacerta/storage.py#L37-L49)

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
