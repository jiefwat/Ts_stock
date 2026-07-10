import subprocess
import sys


def test_module_cli_help_runs():
    result = subprocess.run(
        [sys.executable, "-m", "stock_system.cli", "--help"],
        check=False,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0
    assert "usage:" in result.stdout.lower()
    assert "bootstrap stub" in result.stdout.lower()


def test_console_script_help_runs():
    result = subprocess.run(
        ["stock-system", "--help"],
        check=False,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0
    assert "usage:" in result.stdout.lower()


def test_full_run_stays_in_bootstrap_scope():
    result = subprocess.run(
        ["stock-system", "full-run", "--profile", "local"],
        check=False,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0
    assert "bootstrap stub" in result.stdout.lower()
