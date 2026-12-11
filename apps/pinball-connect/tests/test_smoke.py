import asyncio

from httpx import ASGITransport, AsyncClient

from pinball_connect.main import app


def test_health():
    async def get_health():
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            return await client.get("/health")

    response = asyncio.run(get_health())
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
