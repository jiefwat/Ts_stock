from __future__ import annotations

import json

import pytest
from pydantic import ValidationError

from stock_system.config import load_yaml
from stock_system.shared.contracts.base import BaseResult, ModuleStatus
from stock_system.shared.utils.files import write_json_atomic, write_text_atomic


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
        started_at="2026-07-10T09:00:00+08:00",
        status="success",
    )

    assert status.status == "success"


def test_module_status_requires_started_at() -> None:
    with pytest.raises(ValidationError, match="started_at"):
        ModuleStatus(
            module="market_analysis",
            run_id="run-001",
            status="success",
        )


def test_load_yaml_normalizes_empty_files_and_rejects_non_mappings(tmp_path) -> None:
    empty_file = tmp_path / "empty.yaml"
    empty_file.write_text("", encoding="utf-8")

    assert load_yaml(empty_file) == {}

    list_file = tmp_path / "list.yaml"
    list_file.write_text("- one\n- two\n", encoding="utf-8")

    with pytest.raises(ValueError, match="mapping"):
        load_yaml(list_file)


def test_base_result_accepts_structured_warnings_and_string_artifacts() -> None:
    result = BaseResult(
        module="market_analysis",
        run_id="run-001",
        trade_date="2026-07-10",
        as_of="2026-07-10T09:30:00+08:00",
        warnings=[{"code": "missing_feed", "message": "feed unavailable"}],
        artifacts={"summary_md": "summary.md"},
    )

    assert result.warnings[0].code == "missing_feed"
    assert result.warnings[0].message == "feed unavailable"
    assert result.warnings[0].details == {}
    assert result.artifacts == {"summary_md": "summary.md"}

    with pytest.raises(ValidationError, match="warnings"):
        BaseResult(
            module="market_analysis",
            run_id="run-001",
            trade_date="2026-07-10",
            as_of="2026-07-10T09:30:00+08:00",
            warnings=["feed unavailable"],
            artifacts={"summary_md": "summary.md"},
        )

    with pytest.raises(ValidationError, match="artifacts"):
        BaseResult(
            module="market_analysis",
            run_id="run-001",
            trade_date="2026-07-10",
            as_of="2026-07-10T09:30:00+08:00",
            warnings=[{"code": "missing_feed", "message": "feed unavailable"}],
            artifacts={"summary_md": 1},
        )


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


def test_write_text_atomic_persists_markdown_content(tmp_path) -> None:
    path = tmp_path / "summary.md"

    write_text_atomic(path, "# Summary\n\n- item\n")

    assert path.read_text(encoding="utf-8") == "# Summary\n\n- item\n"
