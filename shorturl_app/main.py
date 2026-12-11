import os
import sqlite3
import string
import random
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse
from pydantic import BaseModel

app = FastAPI(title="Short URL Service")

DATA_DIR = "/app/data"
os.makedirs(DATA_DIR, exist_ok=True)
DB_PATH = os.path.join(DATA_DIR, "shorturl.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS urls (
                short_id TEXT PRIMARY KEY,
                full_url TEXT NOT NULL
            )
        """)
        conn.commit()

@app.on_event("startup")
def startup():
    init_db()

def generate_short_id(length: int = 6) -> str:
    chars = string.ascii_letters + string.digits
    return "".join(random.choice(chars) for _ in range(length))

class URLCreate(BaseModel):
    url: str

@app.post("/shorten")
def shorten_url(payload: URLCreate, request: Request):
    with get_db() as conn:
        short_id = generate_short_id()
        while conn.execute("SELECT 1 FROM urls WHERE short_id = ?", (short_id,)).fetchone():
            short_id = generate_short_id()

        conn.execute(
            "INSERT INTO urls (short_id, full_url) VALUES (?, ?)",
            (short_id, payload.url),
        )
        conn.commit()

    base_url = str(request.base_url).rstrip("/")
    return {
        "short_id": short_id,
        "short_url": f"{base_url}/{short_id}",
        "full_url": payload.url,
    }

@app.get("/stats/{short_id}")
def get_stats(short_id: str):
    with get_db() as conn:
        row = conn.execute("SELECT * FROM urls WHERE short_id = ?", (short_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Short URL not found")
        return {"short_id": row["short_id"], "full_url": row["full_url"]}

@app.get("/{short_id}")
def redirect_url(short_id: str):
    with get_db() as conn:
        row = conn.execute("SELECT * FROM urls WHERE short_id = ?", (short_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Short URL not found")
        return RedirectResponse(url=row["full_url"])
