from __future__ import annotations

MODULE_REGISTRY: dict[str, str] = {
    "data_ingestion": "stock_system.modules.data_ingestion.runner:run_module",
    "market_analysis": "stock_system.modules.market_analysis.runner:run_module",
    "portfolio_analysis": "stock_system.modules.portfolio_analysis.runner:run_module",
}
