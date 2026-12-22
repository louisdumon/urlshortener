from pydantic import BaseModel, HttpUrl
from fastapi import APIRouter, HTTPException
from fastapi.responses import RedirectResponse
from psycopg import Error
import psycopg
import secrets
import os
from .utils import build_url

class CreateLinkRequest(BaseModel):
    url: HttpUrl

router = APIRouter()

@router.get("/health")
def health():
    return {"status": "ok"}

@router.post("/links", status_code=201)
def create_link(link: CreateLinkRequest):
    inserted = False
    while not inserted:
        code = secrets.token_urlsafe(3)
        url = str(link.url)
        dburl = build_url()
        try:
            with psycopg.connect(dburl) as conn:
                row = conn.execute("INSERT INTO links (code, url) VALUES (%s, %s)", (code, url))
            print(row)
            inserted = True
        except psycopg.errors.UniqueViolation as e:
            pass
        except Exception as e:
            return {"status": 503, "message": "Vague database error lol"}
    return {"status": 200, "message": f"Shortened link created with code `{code}`", "code": code}

@router.get("/{code}")
def get_link(code: str):
    dburl = build_url()
    try:
        with psycopg.connect(dburl) as conn:
            row = conn.execute("SELECT url FROM links WHERE code = %s", (code, )).fetchone()
        if row is None:
            raise HTTPException(404, detail="Lien introuvable")
        return RedirectResponse(row[0])
    except Exception as e:
        return {"status": 503, "message": e}