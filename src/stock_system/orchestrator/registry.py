from __future__ import annotations

MODULE_REGISTRY: dict[str, str] = {
    "data_ingestion": "stock_system.modules.data_ingestion.runner:run_module",
    "market_analysis": "stock_system.modules.market_analysis.runner:run_module",
    "stock_analysis": "stock_system.modules.stock_analysis.runner:run_module",
    "opportunity_analysis": "stock_system.modules.opportunity_analysis.runner:run_module",
    "portfolio_analysis": "stock_system.modules.portfolio_analysis.runner:run_module",
    "morning_brief": "stock_system.modules.morning_brief.runner:run_module",
}
