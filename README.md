# Stock System

Requires Python 3.12 or newer.

This repo now ships the first working foundation slice of the modular stock analysis system:

- `data_ingestion`
- `market_analysis`
- `portfolio_analysis`
- orchestrated CLI reruns
- thin FastAPI shell for market / portfolio / run center

## Local setup

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
pytest
```

## End-to-end demo

Run the full slice into an isolated work directory:

```bash
source .venv/bin/activate
stock-system full-run --profile local --base-dir ./demo-workdir
STOCK_SYSTEM_BASE_DIR=./demo-workdir \
  uvicorn stock_system.app.web_shell.app:create_app --factory --reload --port 8501
```

Then open:

- `/` for the market dashboard
- `/portfolio` for the portfolio action desk
- `/run-center` for module status and rerun controls

## Notes

- Module artifacts land under `data/outputs/<module>/<run_id>/`
- Normalized upstream workspace lives at `data/workspace/latest-market-snapshot.json`
- The web shell reads artifacts only; analysis logic stays inside each module package
- Later modules such as `stock_analysis`, `opportunity_analysis`, and `morning_brief` can be added without rewriting the current three-module slice
