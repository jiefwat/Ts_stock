# Stock System

Requires Python 3.12 or newer.

This repo now ships the second working slice of the modular stock analysis system:

- `data_ingestion`
- `market_analysis`
- `stock_analysis`
- `opportunity_analysis`
- `portfolio_analysis`
- `morning_brief`
- orchestrated CLI reruns
- thin FastAPI shell for market / portfolio / stock / opportunities / brief / run center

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
- `/stock-analysis` for ad hoc single-stock drilldown
- `/opportunities` for the ranked observation pool
- `/morning-brief` for generate / dry-run / send-preview flows
- `/run-center` for module status and rerun controls

## Useful reruns

```bash
stock-system rerun-module stock_analysis --profile local --base-dir ./demo-workdir --stock-code 300308
stock-system rerun-module morning_brief --profile local --base-dir ./demo-workdir --mode dry-run
```

## Notes

- Module artifacts land under `data/outputs/<module>/<run_id>/`
- Normalized upstream workspace lives at `data/workspace/latest-market-snapshot.json`
- The web shell reads artifacts only; analysis logic stays inside each module package
- `stock_analysis` supports an ad hoc single-stock path and does not require a full daily run first
- `morning_brief` only composes public module outputs; it does not recompute base analysis logic
