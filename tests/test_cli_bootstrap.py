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
