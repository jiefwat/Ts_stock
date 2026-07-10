from __future__ import annotations

from pathlib import Path
from typing import Any
from urllib.parse import parse_qs

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from stock_system.app.api_facade.service import read_latest_result, read_latest_status
from stock_system.orchestrator.runner import run_pipeline_until
from stock_system.orchestrator.scheduler import FULL_RUN_ORDER


def register_routes(app: FastAPI) -> None:
    @app.get("/", response_class=HTMLResponse)
    def market_dashboard(request: Request) -> HTMLResponse:
        payload = _read_result_or_placeholder(app, "market_analysis")
        return app.state.templates.TemplateResponse(
            request,
            "dashboard_market.html",
            {
                "request": request,
                "active_page": "market",
                "payload": payload,
                "topbar": _build_topbar(app),
            },
        )

    @app.get("/portfolio", response_class=HTMLResponse)
    def portfolio_dashboard(request: Request) -> HTMLResponse:
        payload = _read_result_or_placeholder(app, "portfolio_analysis")
        return app.state.templates.TemplateResponse(
            request,
            "dashboard_portfolio.html",
            {
                "request": request,
                "active_page": "portfolio",
                "payload": payload,
                "topbar": _build_topbar(app),
            },
        )

    @app.get("/stock-analysis", response_class=HTMLResponse)
    def stock_dashboard(request: Request, stock_code: str | None = None) -> HTMLResponse:
        payload = _read_result_or_placeholder(app, "stock_analysis")
        resolved_stock_code = stock_code or payload.get("summary", {}).get("stock_code") or ""
        return app.state.templates.TemplateResponse(
            request,
            "dashboard_stock.html",
            {
                "request": request,
                "active_page": "stock",
                "payload": payload,
                "requested_stock_code": resolved_stock_code,
                "topbar": _build_topbar(app),
            },
        )

    @app.get("/opportunities", response_class=HTMLResponse)
    def opportunity_dashboard(request: Request) -> HTMLResponse:
        payload = _read_result_or_placeholder(app, "opportunity_analysis")
        return app.state.templates.TemplateResponse(
            request,
            "dashboard_opportunities.html",
            {
                "request": request,
                "active_page": "opportunities",
                "payload": payload,
                "topbar": _build_topbar(app),
            },
        )

    @app.get("/morning-brief", response_class=HTMLResponse)
    def morning_brief_dashboard(request: Request) -> HTMLResponse:
        payload = _read_result_or_placeholder(app, "morning_brief")
        preview_html = _read_artifact_text(payload.get("artifacts", {}).get("preview_html"))
        brief_markdown = _read_artifact_text(payload.get("artifacts", {}).get("brief_md"))
        return app.state.templates.TemplateResponse(
            request,
            "dashboard_brief.html",
            {
                "request": request,
                "active_page": "brief",
                "payload": payload,
                "preview_html": preview_html,
                "brief_markdown": brief_markdown,
                "topbar": _build_topbar(app),
            },
        )

    @app.get("/run-center", response_class=HTMLResponse)
    def run_center(request: Request) -> HTMLResponse:
        statuses = [_read_status_or_placeholder(app, module) for module in FULL_RUN_ORDER]
        return app.state.templates.TemplateResponse(
            request,
            "run_center.html",
            {
                "request": request,
                "active_page": "run-center",
                "statuses": statuses,
                "topbar": _build_topbar(app),
            },
        )

    @app.post("/actions/rerun/{module_name}")
    def rerun_module(module_name: str) -> RedirectResponse:
        if module_name not in FULL_RUN_ORDER:
            raise HTTPException(status_code=404, detail="Unknown module")
        run_pipeline_until(module_name, profile="local", base_dir=app.state.base_dir)
        return RedirectResponse(url="/run-center", status_code=303)

    @app.post("/actions/stock-analysis")
    async def analyze_stock(request: Request) -> RedirectResponse:
        payload = parse_qs((await request.body()).decode("utf-8"))
        stock_code = str(payload.get("stock_code", [""])[0]).strip()
        if not stock_code:
            raise HTTPException(status_code=400, detail="stock_code is required")
        run_pipeline_until(
            "stock_analysis",
            profile="local",
            base_dir=app.state.base_dir,
            stock_code=stock_code,
        )
        return RedirectResponse(url=f"/stock-analysis?stock_code={stock_code}", status_code=303)

    @app.post("/actions/morning-brief/{mode}")
    def generate_morning_brief(mode: str) -> RedirectResponse:
        if mode not in {"generate", "dry-run", "send"}:
            raise HTTPException(status_code=404, detail="Unknown brief action")
        run_pipeline_until(
            "morning_brief",
            profile="local",
            base_dir=app.state.base_dir,
            mode=mode,
        )
        return RedirectResponse(url="/morning-brief", status_code=303)


def _read_result_or_placeholder(app: FastAPI, module_name: str) -> dict[str, Any]:
    try:
        return read_latest_result(app.state.base_dir, module_name)
    except FileNotFoundError:
        return {
            "module": module_name,
            "summary": {
                "headline": "尚未生成分析结果，先运行一次基础流水线。",
                "score": 0,
                "risk_level": "medium",
            },
            "sections": [],
            "actions": [],
            "warnings": [],
            "artifacts": {},
        }


def _read_status_or_placeholder(app: FastAPI, module_name: str) -> dict[str, Any]:
    try:
        return read_latest_status(app.state.base_dir, module_name)
    except FileNotFoundError:
        return {
            "module": module_name,
            "status": "pending",
            "run_id": "not-run",
            "latest_success_run_id": None,
        }


def _build_topbar(app: FastAPI) -> dict[str, Any]:
    market_result = _read_result_or_placeholder(app, "market_analysis")
    market_status = _read_status_or_placeholder(app, "market_analysis")
    return {
        "trade_date": market_result.get("trade_date", "--"),
        "as_of": market_result.get("as_of", "--"),
        "risk_level": market_result.get("summary", {}).get("risk_level", "medium"),
        "run_health": market_status.get("status", "pending"),
    }


def _read_artifact_text(path: str | None) -> str:
    if not path:
        return ""
    artifact_path = Path(path)
    if not artifact_path.exists():
        return ""
    return artifact_path.read_text(encoding="utf-8")
