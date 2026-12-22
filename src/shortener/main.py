from fastapi import FastAPI
import os
import psycopg


app = FastAPI()

@app.get("/health")
def health():
    return {"status": "ok"}



with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
    row = conn.execute("SELECT url FROM links WHERE code = %s", (code,)).fetchone()