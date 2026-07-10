from __future__ import annotations

from typing import Any
from pydantic import Field

from stock_system.shared.contracts.base import BaseResult, ModuleStatus
from stock_system.shared.contracts.workspace import HoldingSnapshot, WorkspaceSnapshot


class DataIngestionResult(BaseResult):
    payload: dict[str, Any] = Field(default_factory=dict)


HoldingRow = HoldingSnapshot
WorkspacePayload = WorkspaceSnapshot


__all__ = [
    "DataIngestionResult",
    "HoldingRow",
    "ModuleStatus",
    "WorkspacePayload",
]
