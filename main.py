"""Quick test app for Nova's functional testing module (one file).

Run:     pip install fastapi uvicorn
         uvicorn main:app --port 8003
Tokens:  user  -> user-token
         admin -> admin-token
Nova tokens field: {"user": "user-token", "admin": "admin-token"}
Restart the app before each Nova run (data is in memory).
"""
from typing import Optional

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Nova Quick Test")

TOKENS = {"user-token": "user", "admin-token": "admin"}
ITEMS = {
    1: {"id": 1, "name": "Pen", "price": 2.5},
    2: {"id": 2, "name": "Notebook", "price": 4.0},
    3: {"id": 3, "name": "Bag", "price": 30.0},
}


class Numbers(BaseModel):
    a: float
    b: float


class ItemIn(BaseModel):
    name: str = Field(..., min_length=1)
    price: float = Field(..., ge=0)


def current_role(authorization: Optional[str] = Header(None)) -> str:
    token = (authorization or "").removeprefix("Bearer ").strip()
    if token not in TOKENS:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return TOKENS[token]


def admin_only(role: str = Depends(current_role)) -> str:
    if role != "admin":
        raise HTTPException(status_code=403, detail="Admin only")
    return role


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/subtract")
def add(body: Numbers):
    return {"result": body.a - body.b}


@app.post("/multiply")
def multiply(body: Numbers):
    return {"result": body.a * body.b}


@app.post("/divide")
def divide(body: Numbers):
    return {"result": body.a / body.b}


@app.get("/items")
def list_items():
    return {"items": list(ITEMS.values()), "count": len(ITEMS)}


@app.get("/items/{item_id}")
def get_item(item_id: int):
    if item_id not in ITEMS:
        raise HTTPException(status_code=404, detail="Item not found")
    return ITEMS[item_id]


@app.post("/items", status_code=201)
def create_item(body: ItemIn, role: str = Depends(admin_only)):
    item_id = max(ITEMS, default=0) + 1
    ITEMS[item_id] = {"id": item_id, **body.model_dump()}
    return ITEMS[item_id]


@app.delete("/items/{item_id}")
def delete_item(item_id: int, role: str = Depends(current_role)):
    if item_id not in ITEMS:
        raise HTTPException(status_code=404, detail="Item not found")
    del ITEMS[item_id]
    return {"deleted": item_id}


@app.get("/stats")
def stats():
    return {"items": len(ITEMS), "total_value": sum(i["price"] for i in ITEMS.values())}