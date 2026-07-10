from __future__ import annotations

from typing import Any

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
            },
        )

    @app.post("/actions/rerun/{module_name}")
    def rerun_module(module_name: str) -> RedirectResponse:
        if module_name not in FULL_RUN_ORDER:
            raise HTTPException(status_code=404, detail="Unknown module")
        run_pipeline_until(module_name, profile="local", base_dir=app.state.base_dir)
        return RedirectResponse(url="/run-center", status_code=303)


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
