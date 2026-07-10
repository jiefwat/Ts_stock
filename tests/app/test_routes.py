from __future__ import annotations

from fastapi.testclient import TestClient

from conftest import seed_sample_raw, seed_sample_run_outputs
from stock_system.app.web_shell.app import create_app
from stock_system.orchestrator.runner import run_full_pipeline


def test_market_page_renders_latest_headline(tmp_path) -> None:
    seed_sample_run_outputs(tmp_path)
    app = create_app(base_dir=tmp_path)
    client = TestClient(app)

    response = client.get("/")

    assert response.status_code == 200
    assert "市场修复中但分歧加大" in response.text


def test_portfolio_page_renders_latest_actions(tmp_path) -> None:
    seed_sample_raw(tmp_path)
    run_full_pipeline(profile="local", base_dir=tmp_path)
    app = create_app(base_dir=tmp_path)
    client = TestClient(app)

    response = client.get("/portfolio")

    assert response.status_code == 200
    assert "300308" in response.text
    assert "强主线盈利仓" in response.text


def test_rerun_endpoint_redirects_to_run_center(tmp_path) -> None:
    seed_sample_raw(tmp_path)
    app = create_app(base_dir=tmp_path)
    client = TestClient(app)

    response = client.post("/actions/rerun/market_analysis", follow_redirects=False)

    assert response.status_code == 303
    assert response.headers["location"] == "/run-center"


def test_full_run_then_market_page_works(tmp_path) -> None:
    seed_sample_raw(tmp_path)
    run_full_pipeline(profile="local", base_dir=tmp_path)
    client = TestClient(create_app(base_dir=tmp_path))

    response = client.get("/")

    assert response.status_code == 200
    assert "市场修复中但分歧加大" in response.text
