import os
import sqlite3
from typing import List, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="ToDo Service")

DATA_DIR = "/app/data"
os.makedirs(DATA_DIR, exist_ok=True)
DB_PATH = os.path.join(DATA_DIR, "todo.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                completed BOOLEAN NOT NULL DEFAULT 0
            )
        """)
        conn.commit()

@app.on_event("startup")
def startup():
    init_db()

class ItemCreate(BaseModel):
    title: str
    description: Optional[str] = None
    completed: bool = False

class ItemUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None

class ItemResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    completed: bool

@app.post("/items", response_model=ItemResponse)
def create_item(item: ItemCreate):
    with get_db() as conn:
        cursor = conn.execute(
            "INSERT INTO items (title, description, completed) VALUES (?, ?, ?)",
            (item.title, item.description, int(item.completed)),
        )
        conn.commit()
        item_id = cursor.lastrowid
        row = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
        return dict(row)

@app.get("/items", response_model=List[ItemResponse])
def get_items():
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM items").fetchall()
        return [dict(row) for row in rows]

@app.get("/items/{item_id}", response_model=ItemResponse)
def get_item(item_id: int):
    with get_db() as conn:
        row = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Item not found")
        return dict(row)

@app.put("/items/{item_id}", response_model=ItemResponse)
def update_item(item_id: int, item: ItemUpdate):
    with get_db() as conn:
        existing = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Item not found")

        title = item.title if item.title is not None else existing["title"]
        description = item.description if item.description is not None else existing["description"]
        completed = int(item.completed) if item.completed is not None else existing["completed"]

        conn.execute(
            "UPDATE items SET title = ?, description = ?, completed = ? WHERE id = ?",
            (title, description, completed, item_id),
        )
        conn.commit()
        updated = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
        return dict(updated)

@app.delete("/items/{item_id}")
def delete_item(item_id: int):
    with get_db() as conn:
        existing = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Item not found")
        conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
        conn.commit()
        return {"detail": "Item deleted"}
