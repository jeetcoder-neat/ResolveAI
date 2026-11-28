"""Initial domain types; persistence will be added in a later implementation step."""

from enum import StrEnum

from pydantic import BaseModel


class TicketStatus(StrEnum):
    OPEN = "open"
    RESOLVED = "resolved"


class ActionStatus(StrEnum):
    PROPOSED = "proposed"
    CUSTOMER_CONFIRMED = "customer_confirmed"
    PENDING_APPROVAL = "pending_operator_approval"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXECUTED = "executed"
    FAILED = "failed"


class Order(BaseModel):
    id: str
    customer_id: str
    status: str
    tracking_number: str | None = None
