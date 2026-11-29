import json
import logging
from typing import Protocol

from rotacerta.domain import Order

logger = logging.getLogger(__name__)


class Subscriber(Protocol):
    def update(self, order: Order) -> None: ...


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
