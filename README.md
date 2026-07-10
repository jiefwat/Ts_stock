# Stock System

Requires Python 3.12 or newer.

Bootstrap-only local setup and first-run commands:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
pytest
stock-system full-run --profile local
uvicorn stock_system.app.web_shell.app:create_app --factory --reload
```

Smoke note: this repo currently ships only bootstrap stubs. `python -m pytest` and `python -m stock_system.cli` should work after install, but the `full-run` and web app commands only prove the surface is wired, not that the pipeline is implemented yet.
