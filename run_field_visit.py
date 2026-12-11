import json
import sys
from datetime import datetime, timezone

from fieldservice_metering import UsageMeter, WorkOrder


def main():
    work_order = WorkOrder(
        customer_id=sys.argv[1] if len(sys.argv) > 1 else "clinic-17",
        work_order_id="wo-2048",
        photo_count=2,
        dispatch_status="completed",
        technician_follow_up=True,
    )
    event = UsageMeter().event_for(work_order, datetime.now(timezone.utc))
    print(json.dumps(event.__dict__, sort_keys=True))


if __name__ == "__main__":
    main()
