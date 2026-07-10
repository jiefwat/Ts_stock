import subprocess
import shutil
import json
from pathlib import Path

import pytest


def _bootstrap_venv(tmp_path: Path) -> Path:
    repo_root = Path(__file__).resolve().parents[1]
    python = shutil.which("python3.12")
    if python is None:
        pytest.skip("python3.12 is required for the bootstrap smoke test")

    venv_dir = tmp_path / "venv"
    python_bin = venv_dir / "bin" / "python"

    subprocess.run([python, "-m", "venv", str(venv_dir)], check=True)
    subprocess.run(
        [str(python_bin), "-m", "pip", "install", "-q", "-e", ".[dev]"],
        check=True,
        cwd=repo_root,
    )

    return venv_dir


def test_module_cli_help_runs(tmp_path: Path):
    venv_dir = _bootstrap_venv(tmp_path)
    python_bin = venv_dir / "bin" / "python"

    result = subprocess.run(
        [str(python_bin), "-m", "stock_system.cli", "--help"],
        check=True,
        capture_output=True,
        text=True,
    )

    assert "usage:" in result.stdout.lower()
    assert "stock-system" in result.stdout.lower()


def test_console_script_help_runs(tmp_path: Path):
    venv_dir = _bootstrap_venv(tmp_path)
    console_script = venv_dir / "bin" / "stock-system"

    result = subprocess.run(
        [str(console_script), "--help"],
        check=True,
        capture_output=True,
        text=True,
    )

    assert "usage:" in result.stdout.lower()


def test_full_run_stays_in_bootstrap_scope(tmp_path: Path):
    venv_dir = _bootstrap_venv(tmp_path)
    console_script = venv_dir / "bin" / "stock-system"
    workdir = tmp_path / "demo-workdir"

    result = subprocess.run(
        [str(console_script), "full-run", "--profile", "local", "--base-dir", str(workdir)],
        check=True,
        capture_output=True,
        text=True,
        cwd=Path(__file__).resolve().parents[1],
    )

    payload = json.loads(result.stdout)
    assert [record["module"] for record in payload["records"]] == [
        "data_ingestion",
        "market_analysis",
        "stock_analysis",
        "opportunity_analysis",
        "portfolio_analysis",
        "morning_brief",
    ]
    assert (workdir / "data" / "outputs" / "morning_brief").exists()
