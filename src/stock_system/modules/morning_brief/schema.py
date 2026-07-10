from __future__ import annotations

from typing import Any

from pydantic import Field

from stock_system.shared.contracts.base import BaseResult, ModuleStatus
from stock_system.shared.contracts.brief import BriefSummary


class MorningBriefResult(BaseResult):
    summary: BriefSummary
    sections: list[dict[str, Any]] = Field(default_factory=list)
    actions: list[dict[str, Any]] = Field(default_factory=list)


__all__ = ["BriefSummary", "ModuleStatus", "MorningBriefResult"]
