from __future__ import annotations

FULL_RUN_ORDER = [
    "data_ingestion",
    "market_analysis",
    "stock_analysis",
    "opportunity_analysis",
    "portfolio_analysis",
    "morning_brief",
]

MODULE_DEPENDENCIES: dict[str, list[str]] = {
    "data_ingestion": [],
    "market_analysis": ["data_ingestion"],
    "stock_analysis": ["data_ingestion"],
    "opportunity_analysis": ["data_ingestion", "market_analysis"],
    "portfolio_analysis": ["data_ingestion", "market_analysis"],
    "morning_brief": ["market_analysis", "opportunity_analysis", "portfolio_analysis"],
}


def resolve_execution_path(module_name: str) -> list[str]:
    required = _resolve_dependency_closure(module_name)
    return [item for item in FULL_RUN_ORDER if item in required]


def _resolve_dependency_closure(module_name: str) -> set[str]:
    if module_name not in MODULE_DEPENDENCIES:
        raise KeyError(module_name)

    resolved = {module_name}
    for dependency in MODULE_DEPENDENCIES[module_name]:
        resolved.update(_resolve_dependency_closure(dependency))
    return resolved
