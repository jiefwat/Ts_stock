from __future__ import annotations

from typing import Literal

from pydantic import BaseModel


class BriefSummary(BaseModel):
    headline: str
    score: int
    risk_level: Literal["low", "medium", "high"]
    send_status: str
    dry_run_status: str
    missing_data_count: int
