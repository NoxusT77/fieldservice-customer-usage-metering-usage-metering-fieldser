from datetime import datetime, timezone

from fieldservice_metering import UsageMeter, WorkOrder


def test_completed_follow_up_counts_visit_photos_and_follow_up():
    order = WorkOrder("clinic-17", "wo-2048", 2, "completed", True)
    event = UsageMeter().event_for(order, datetime(2026, 1, 2, tzinfo=timezone.utc))
    assert event.customer_id == "clinic-17"
    assert event.units == 4
