from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class WorkOrder:
    customer_id: str
    work_order_id: str
    photo_count: int
    dispatch_status: str
    technician_follow_up: bool


@dataclass(frozen=True)
class UsageEvent:
    customer_id: str
    work_order_id: str
    units: int
    occurred_at: str


class UsageMeter:
    """Turn one work order into one deterministic billable usage event."""

    def event_for(self, work_order: WorkOrder, occurred_at: datetime) -> UsageEvent:
        if not work_order.customer_id or not work_order.work_order_id:
            raise ValueError("customer_id and work_order_id are required")
        if work_order.photo_count < 0:
            raise ValueError("photo_count must be non-negative")
        if work_order.dispatch_status not in {"dispatched", "completed"}:
            raise ValueError("dispatch_status must be dispatched or completed")

        # A completed visit with follow-up is one unit; photos add one unit each.
        units = 1 + work_order.photo_count
        if work_order.technician_follow_up:
            units += 1
        return UsageEvent(
            customer_id=work_order.customer_id,
            work_order_id=work_order.work_order_id,
            units=units,
            occurred_at=occurred_at.isoformat(),
        )
