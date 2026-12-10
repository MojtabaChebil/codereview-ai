"""Per-visitor limit for reviews that use the server's own API key."""

import os
import time

LIMIT_PER_HOUR = int(os.getenv("RATE_LIMIT_PER_HOUR", "5"))
WINDOW_SECONDS = 3600


def check_limit(timestamps: list[float], now: float | None = None, limit: int = LIMIT_PER_HOUR) -> tuple[bool, int]:
    """Return (allowed, minutes_to_wait) and record the new request in `timestamps` when allowed.

    `timestamps` lives in the visitor's Streamlit session, so each visitor is counted separately.
    """
    now = time.time() if now is None else now
    timestamps[:] = [t for t in timestamps if now - t < WINDOW_SECONDS]
    if len(timestamps) >= limit:
        wait = int(WINDOW_SECONDS - (now - timestamps[0]))
        return False, max(1, -(-wait // 60))
    timestamps.append(now)
    return True, 0
