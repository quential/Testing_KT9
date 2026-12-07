import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

import main


ITEM_DATA = {"name": "Клавиатура", "price": 2500, "count": 5}


@pytest_asyncio.fixture
async def client(monkeypatch):
    monkeypatch.setattr(main, "items", main.items.copy())
    monkeypatch.setattr(main, "next_item_id", main.next_item_id)
    transport = ASGITransport(app=main.app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


async def create_test_item(client: AsyncClient) -> dict:
    response = await client.post("/items", json=ITEM_DATA)
    assert response.status_code == 201
    return response.json()


@pytest.mark.asyncio
async def test_create_item(client, event_loop):
    item = await create_test_item(client)
    another_item = await create_test_item(client)

    assert type(item["id"]) is int
    assert another_item["id"] > item["id"]
    assert item == {"id": item["id"], **ITEM_DATA}


@pytest.mark.asyncio
async def test_list_items(client, event_loop):
    item = await create_test_item(client)

    response = await client.get("/items")

    assert response.status_code == 200
    assert item in response.json()


@pytest.mark.asyncio
async def test_get_item(client, event_loop):
    item = await create_test_item(client)

    response = await client.get(f"/items/{item['id']}")

    assert response.status_code == 200
    assert response.json() == item


@pytest.mark.asyncio
async def test_update_item(client, event_loop):
    item = await create_test_item(client)
    url = f"/items/{item['id']}"
    changes = {**ITEM_DATA, "name": "Механическая клавиатура", "price": 3000, "count": 8}
    expected = {"id": item["id"], **changes}

    response = await client.put(url, json=changes)

    assert response.status_code == 200
    assert response.json() == expected

    saved = await client.get(url)
    assert saved.status_code == 200
    assert saved.json() == expected
