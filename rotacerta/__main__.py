import argparse
import json
import logging
import sqlite3
from contextlib import closing
from dataclasses import asdict

from rotacerta.domain import OrderError, Request
from rotacerta.events import AuditLog, DispatchNotice, OrderEvents
from rotacerta.freight import ExpressFreight, PickupFreight, StandardFreight
from rotacerta.service import Checkout
from rotacerta.storage import SQLiteStore

FREIGHTS = {
    "standard": StandardFreight,
    "express": ExpressFreight,
    "pickup": PickupFreight,
}


def parser():
    root = argparse.ArgumentParser(description="RotaCerta - gestão de pedidos")
    root.add_argument("--db", default="rotacerta.db")
    commands = root.add_subparsers(dest="command", required=True)
    commands.add_parser("init")
    commands.add_parser("orders")
    stock = commands.add_parser("stock")
    stock.add_argument("sku")
    order = commands.add_parser("order")
    order.add_argument("sku")
    order.add_argument("quantity", type=int)
    order.add_argument("distance", type=int)
    order.add_argument("freight", choices=FREIGHTS)
    quote = commands.add_parser("quote", help="Simula os valores de frete disponíveis", )
    quote.add_argument("sku")
    quote.add_argument("quantity", type=int)
    quote.add_argument("distance", type=int)
    return root


def run(args, store: SQLiteStore):
    if args.command == "init":
        store.initialize()
        print("Base inicializada.")
    elif args.command == "stock":
        print(json.dumps(asdict(store.get(args.sku))))
    elif args.command == "orders":
        print(json.dumps([asdict(order) for order in store.list_orders()]))
    elif args.command == "quote":
        request = Request(
            args.sku,
            args.quantity,
            args.distance,
        )
    
        quotes = {
            name: strategy().quote(request)
            for name, strategy in FREIGHTS.items()
        }
    
        print(json.dumps(quotes))
    else:
        events = OrderEvents()
        events.subscribe(AuditLog())
        events.subscribe(DispatchNotice())
        checkout = Checkout(store, store, events)
        request = Request(args.sku, args.quantity, args.distance)
        order = checkout.place(request, FREIGHTS[args.freight]())
        print(json.dumps(asdict(order)))


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    args = parser().parse_args()
    try:
        with closing(sqlite3.connect(args.db)) as connection:
            run(args, SQLiteStore(connection))
    except (OrderError, sqlite3.Error) as exc:
        print(f"Erro: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
