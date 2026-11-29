"""Synthetic records for local development only."""

from resolveai.domain.models import Order

ORDERS = [
    Order(
        id="ord_demo_1001",
        customer_id="cus_demo_001",
        status="shipped",
        tracking_number="DEMO123",
    ),
    Order(id="ord_demo_1003", customer_id="cus_demo_001", status="processing"),
    Order(id="ord_demo_1002", customer_id="cus_demo_002", status="processing"),
]
