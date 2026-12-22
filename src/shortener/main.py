from contextlib import asynccontextmanager
from fastapi import FastAPI
import psycopg
import os
from .utils import build_url

@asynccontextmanager
async def lifespan(app: FastAPI):
    url = build_url()
    with psycopg.connect(url) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS links (
                code TEXT PRIMARY KEY,
                url  TEXT NOT NULL
            )
        """)
    yield

app = FastAPI(lifespan=lifespan)

from shortener.routes import router
app.include_router(router)

