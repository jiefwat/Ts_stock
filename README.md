# Stock System

Local bootstrap and first-run commands:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
pytest
stock-system full-run --profile local
uvicorn stock_system.app.web_shell.app:create_app --factory --reload
```

Smoke note: before bootstrap, `python -m pytest` and `python -m stock_system.cli` are expected to fail because the package and dependencies do not exist yet.
