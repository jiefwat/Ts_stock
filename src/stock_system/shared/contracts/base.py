from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class WarningItem(BaseModel):
    code: str
    message: str
    details: dict[str, Any] = Field(default_factory=dict)


class BaseResult(BaseModel):
    contract_version: str = "1.0"
    module: str
    run_id: str
    trade_date: str
    as_of: str
    inputs: dict[str, Any] = Field(default_factory=dict)
    summary: dict[str, Any] = Field(default_factory=dict)
    sections: list[dict[str, Any]] = Field(default_factory=list)
    actions: list[dict[str, Any]] = Field(default_factory=list)
    warnings: list[WarningItem] = Field(default_factory=list)
    artifacts: dict[str, str] = Field(default_factory=dict)


class ModuleStatus(BaseModel):
    contract_version: str = "1.0"
    module: str
    run_id: str
    status: Literal["pending", "running", "success", "failed", "degraded"]
    started_at: str
    ended_at: str | None = None
    duration_ms: int | None = None
    data_freshness: str | None = None
    error_summary: str | None = None
    latest_success_run_id: str | None = None
