"""Read-only simulated order lookup, always scoped to the demo customer."""

from resolveai.data.demo import ORDERS
from resolveai.domain.models import Order


def lookup_orders(customer_id: str, order_id: str | None = None) -> list[Order]:
    """Return only orders owned by customer_id, optionally matching one order ID."""
    return [
        order
        for order in ORDERS
        if order.customer_id == customer_id and (order_id is None or order.id == order_id)
    ]
