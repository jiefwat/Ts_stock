from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel


class RunRequest(BaseModel):
    module: str
    profile: str = "local"
    reason: str = "manual"


class RunRecord(BaseModel):
    module: str
    run_id: str
    status: str
    artifact_dir: Path
