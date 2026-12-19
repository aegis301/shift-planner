from __future__ import annotations

import logging
import socket
import time

from app.core.config import settings
from app.db.session import SessionLocal
from app.services.notifications import process_due_deliveries, purge_expired_notifications
from app.services.shift_swaps import expire_due_shift_swaps, warn_due_shift_swaps

logger = logging.getLogger("notification_worker")


def run_once(*, worker_id: str | None = None) -> dict[str, int]:
    wid = worker_id or f"notification-worker-{socket.gethostname()}"
    with SessionLocal() as db:
        warned = warn_due_shift_swaps(db)
        expired = expire_due_shift_swaps(db)
        delivered = process_due_deliveries(db, worker_id=wid)
        purged = purge_expired_notifications(db)
    return {
        "warned": warned,
        "expired": expired,
        "delivered": delivered,
        "purged": purged,
    }


def run_forever(*, poll_interval_seconds: float | None = None) -> None:
    interval = (
        settings.notification_worker_poll_interval_seconds
        if poll_interval_seconds is None
        else poll_interval_seconds
    )
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    logger.info("notification worker polling every %s seconds", interval)
    while True:
        try:
            counts = run_once()
            if sum(counts.values()) == 0:
                time.sleep(interval)
        except KeyboardInterrupt:
            logger.info("notification worker stopped")
            return
        except Exception:
            logger.exception("notification worker loop failed")
            time.sleep(interval)


def main() -> None:
    run_forever()


if __name__ == "__main__":
    main()
