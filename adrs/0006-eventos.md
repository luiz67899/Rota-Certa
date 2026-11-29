# ADR 0006 — Notificações por evento local

**Status:** aceito; implementado no PR #1.

## Contexto
Confirmação, auditoria e expedição têm motivos de mudança diferentes.

## Decisão
Publicar para assinantes após confirmação do pedido.

## Alternativas consideradas
Chamadas diretas: acoplamento. Broker externo: infraestrutura e complexidade.

## Consequências
- Positiva: Assinantes independentes e logs correlacionados.
- Negativa: Sem persistência ou reentrega de eventos.

## Implementação
PR de implementação: [#1](https://github.com/luiz67899/Rota-Certa/pull/1).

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
