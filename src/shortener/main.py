from contextlib import asynccontextmanager

import psycopg
from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator

from .utils import build_url


@asynccontextmanager
async def lifespan(_app: FastAPI):
    url = build_url()
    with psycopg.connect(url) as connection:
        _ = connection.execute("""
            CREATE TABLE IF NOT EXISTS links (
                code TEXT PRIMARY KEY,
                url  TEXT NOT NULL,
                expires_at TIMESTAMPTZ
            )
        """)
    yield


api = FastAPI(lifespan=lifespan)

_ = Instrumentator().instrument(api).expose(api)

from shortener.routes import router

api.include_router(router)
