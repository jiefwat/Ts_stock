from __future__ import annotations

import json

from stock_system.shared.contracts.base import BaseResult, ModuleStatus
from stock_system.shared.utils.files import write_json_atomic


def test_base_result_defaults_contract_version_to_1_0() -> None:
    result = BaseResult(
        module="market_analysis",
        run_id="run-001",
        trade_date="2026-07-10",
        as_of="2026-07-10T09:30:00+08:00",
    )

    assert result.contract_version == "1.0"


def test_module_status_accepts_success_state() -> None:
    status = ModuleStatus(
        module="market_analysis",
        run_id="run-001",
        status="success",
    )

    assert status.status == "success"


def test_write_json_atomic_writes_pretty_json_with_trailing_newline(tmp_path) -> None:
    path = tmp_path / "payload.json"

    write_json_atomic(path, {"alpha": 1, "nested": {"beta": [1, 2]}})

    text = path.read_text(encoding="utf-8")
    assert text.endswith("\n")
    assert text == json.dumps(
        {"alpha": 1, "nested": {"beta": [1, 2]}},
        ensure_ascii=False,
        indent=2,
        sort_keys=True,
    ) + "\n"
