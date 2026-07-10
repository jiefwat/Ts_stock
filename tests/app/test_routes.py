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


def test_stock_analysis_page_renders_dimension_results(tmp_path) -> None:
    seed_sample_raw(tmp_path)
    run_full_pipeline(profile="local", base_dir=tmp_path)
    app = create_app(base_dir=tmp_path)
    client = TestClient(app)

    response = client.get("/stock-analysis?stock_code=300308")

    assert response.status_code == 200
    assert "中际旭创" in response.text
    assert "六维证据" in response.text


def test_opportunities_page_renders_candidates(tmp_path) -> None:
    seed_sample_raw(tmp_path)
    run_full_pipeline(profile="local", base_dir=tmp_path)
    app = create_app(base_dir=tmp_path)
    client = TestClient(app)

    response = client.get("/opportunities")

    assert response.status_code == 200
    assert "603019" in response.text
    assert "转到个股分析" in response.text


def test_morning_brief_page_renders_preview(tmp_path) -> None:
    seed_sample_raw(tmp_path)
    run_full_pipeline(profile="local", base_dir=tmp_path)
    app = create_app(base_dir=tmp_path)
    client = TestClient(app)

    response = client.get("/morning-brief")

    assert response.status_code == 200
    assert "盘前先看主线" in response.text
    assert "模拟发送" in response.text


def test_rerun_endpoint_redirects_to_run_center(tmp_path) -> None:
    seed_sample_raw(tmp_path)
    app = create_app(base_dir=tmp_path)
    client = TestClient(app)

    response = client.post("/actions/rerun/market_analysis", follow_redirects=False)

    assert response.status_code == 303
    assert response.headers["location"] == "/run-center"


def test_stock_analysis_action_redirects_back_to_stock_page(tmp_path) -> None:
    seed_sample_raw(tmp_path)
    app = create_app(base_dir=tmp_path)
    client = TestClient(app)

    response = client.post(
        "/actions/stock-analysis",
        data={"stock_code": "300308"},
        follow_redirects=False,
    )

    assert response.status_code == 303
    assert response.headers["location"] == "/stock-analysis?stock_code=300308"


def test_full_run_then_market_page_works(tmp_path) -> None:
    seed_sample_raw(tmp_path)
    run_full_pipeline(profile="local", base_dir=tmp_path)
    client = TestClient(create_app(base_dir=tmp_path))

    response = client.get("/")

    assert response.status_code == 200
    assert "市场修复中但分歧加大" in response.text
