from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo


_SHANGHAI = ZoneInfo("Asia/Shanghai")


def now_shanghai() -> datetime:
    return datetime.now(tz=_SHANGHAI)


def iso_now() -> str:
    return now_shanghai().isoformat(timespec="seconds")
