import asyncio

from stock_system.app.web_shell.app import create_app


def test_create_app_exposes_bootstrap_stub():
    app = create_app()

    assert app.title == "Stock System Bootstrap Stub"

    from httpx import ASGITransport, AsyncClient

    async def _request() -> object:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            return await client.get("/")

    response = asyncio.run(_request())

    assert response.status_code == 200
    assert response.json() == {"status": "bootstrap-stub"}
