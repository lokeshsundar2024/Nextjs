from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Demo FastAPI Backend")

# Allow requests from the frontend dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class Item(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    price: float
    in_stock: bool = True


class ItemCreate(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    in_stock: bool = True


# In-memory items store (demo only)
_items: List[Item] = [
    Item(id=i, name=f"Item {i}", description=f"Description for item {i}", price=round(10 + i * 1.5, 2), in_stock=(i % 3 != 0))
    for i in range(1, 21)
]


@app.get("/", tags=["root"])
def read_root():
    return {"message": "FastAPI backend is running"}


@app.get("/items", response_model=List[Item], tags=["items"])
def list_items(page: int = 1, page_size: int = 10, q: Optional[str] = None):
    """List items with simple pagination and optional search query."""
    filtered = _items
    if q:
        ql = q.lower()
        filtered = [it for it in _items if ql in it.name.lower() or (it.description and ql in it.description.lower())]
    start = max(0, (page - 1) * page_size)
    end = start + page_size
    return filtered[start:end]


@app.get("/items/{item_id}", response_model=Item, tags=["items"])
def get_item(item_id: int):
    for it in _items:
        if it.id == item_id:
            return it
    raise HTTPException(status_code=404, detail="Item not found")


@app.post("/items", response_model=Item, status_code=201, tags=["items"])
def create_item(payload: ItemCreate):
    new_id = max((it.id for it in _items), default=0) + 1
    item = Item(id=new_id, **payload.dict())
    _items.append(item)
    return item


@app.put("/items/{item_id}", response_model=Item, tags=["items"])
def update_item(item_id: int, payload: ItemCreate):
    for idx, it in enumerate(_items):
        if it.id == item_id:
            updated = Item(id=item_id, **payload.dict())
            _items[idx] = updated
            return updated
    raise HTTPException(status_code=404, detail="Item not found")


@app.delete("/items/{item_id}", status_code=204, tags=["items"])
def delete_item(item_id: int):
    for idx, it in enumerate(_items):
        if it.id == item_id:
            _items.pop(idx)
            return
    raise HTTPException(status_code=404, detail="Item not found")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
