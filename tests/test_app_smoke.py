import asyncio

from conftest import seed_sample_run_outputs
from stock_system.app.web_shell.app import create_app


def test_create_app_renders_market_page_with_seeded_result(tmp_path):
    seed_sample_run_outputs(tmp_path)
    app = create_app(base_dir=tmp_path)

    assert app.title == "Stock System"

    from httpx import ASGITransport, AsyncClient

    async def _request() -> object:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            return await client.get("/")

    response = asyncio.run(_request())

    assert response.status_code == 200
    assert "市场修复中但分歧加大" in response.text
