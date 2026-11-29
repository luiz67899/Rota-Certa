# 7. Padrão transversal — observabilidade

Abreu (2026, seção 18.5, p. 153–154) relaciona observabilidade a registros estruturados e à correlação de eventos. A aplicação registra logs estruturados em JSON de confirmação e expedição pendente. O identificador do pedido correlaciona os dois registros. Isso ajuda a investigar uma venda e distinguir confirmação de aviso de expedição.

[rotacerta/events.py — linhas 29 a 53](https://github.com/luiz67899/Rota-Certa/blob/4144c61713002deda6bd59e03c5267bbbad5dbd3/rotacerta/events.py#L29-L53)

```python
class AuditLog:
    def update(self, order: Order) -> None:
        logger.info(
            json.dumps(
                {
                    "event": "order_confirmed",
                    "order_id": order.id,
                    "total_cents": order.total_cents,
                }
            )
        )


class DispatchNotice:
    def update(self, order: Order) -> None:
        logger.info(
            json.dumps(
                {
                    "event": "dispatch_pending",
                    "order_id": order.id,
                    "sku": order.sku,
                    "quantity": order.quantity,
                }
            )
        )
```

O aviso não representa despacho real. Os registros são enviados à saída de logs do processo e não constituem uma auditoria durável. A gravação no SQLite ocorre antes da publicação.

[rotacerta/service.py — linhas 16 a 18](https://github.com/luiz67899/Rota-Certa/blob/4144c61713002deda6bd59e03c5267bbbad5dbd3/rotacerta/service.py#L16-L18)

```python
self.orders.confirm(order)
self.events.publish(order)
return order
```
