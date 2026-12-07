from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()


class ItemData(BaseModel):
    name: str
    price: int
    count: int


class Item(ItemData):
    id: int


items: list[Item] = [
    Item(id=1, name="iPhone", price=799, count=20),
    Item(id=2, name="iPad", price=899, count=10),
    Item(id=3, name="MacBook", price=1199, count=5),
]

next_item_id = max(item.id for item in items) + 1


@app.post("/items", status_code=201)
async def create_item(item_data: ItemData) -> Item:
    global next_item_id

    item = Item(id=next_item_id, **item_data.model_dump())
    items.append(item)
    next_item_id += 1
    return item


@app.get("/items")
async def get_items() -> list[Item]:
    return items


def find_item_index(item_id: int) -> int:
    for index, item in enumerate(items):
        if item.id == item_id:
            return index
    raise HTTPException(status_code=404, detail="Товар не найден")


@app.get("/items/{item_id}")
async def get_item(item_id: int) -> Item:
    return items[find_item_index(item_id)]


@app.put("/items/{item_id}")
async def update_item(item_id: int, item_data: ItemData) -> Item:
    index = find_item_index(item_id)
    item = Item(id=item_id, **item_data.model_dump())
    items[index] = item
    return item
