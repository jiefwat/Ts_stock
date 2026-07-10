from __future__ import annotations

from typing import Any

from stock_system.modules.data_ingestion.schema import HoldingRow, WorkspacePayload


def build_workspace_payload(raw_market: dict[str, Any], holdings_rows: list[dict[str, str]]) -> dict[str, Any]:
    payload = WorkspacePayload(
        trade_date=str(raw_market["trade_date"]),
        as_of=str(raw_market["as_of"]),
        breadth={key: int(value) for key, value in dict(raw_market.get("breadth", {})).items()},
        themes=[
            {
                "name": str(theme["name"]),
                "direction": str(theme["direction"]),
                "heat": int(theme["heat"]),
            }
            for theme in raw_market.get("themes", [])
        ],
        prices={symbol: float(price) for symbol, price in dict(raw_market.get("prices", {})).items()},
        holdings=[
            HoldingRow(
                code=row["code"],
                name=row["name"],
                shares=int(row["shares"]) if row.get("shares") else None,
                cost_price=float(row["cost_price"]) if row.get("cost_price") else None,
                sector=row.get("sector") or None,
            )
            for row in holdings_rows
        ],
    )
    return payload.model_dump(mode="json")
