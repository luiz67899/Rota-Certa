from rotacerta.domain import Request


class StandardFreight:
    def quote(self, request: Request) -> int:
        return 800 + 15 * request.distance_km + 50 * request.quantity


class ExpressFreight:
    def quote(self, request: Request) -> int:
        return 1800 + 30 * request.distance_km + 100 * request.quantity


class PickupFreight:
    def quote(self, request: Request) -> int:
        return 0
