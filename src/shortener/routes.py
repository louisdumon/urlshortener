import secrets
from html import escape
from typing import Annotated

import psycopg
from fastapi import APIRouter, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import BaseModel, HttpUrl

from .utils import build_url


class CreateLinkRequest(BaseModel):
    url: HttpUrl


router = APIRouter()

COMPTEUR = """<script>
const debut = Date.now();
setInterval(() => {
  document.querySelectorAll("[data-reste]").forEach(el => {
    const s = el.dataset.reste - Math.floor((Date.now() - debut) / 1000);
    if (s <= 0) el.closest("tr").remove();
    else el.textContent = s + " s";
  });
}, 1000);
</script>"""


@router.get("/", response_class=HTMLResponse)
def home():
    with psycopg.connect(build_url()) as conn:
        links = conn.execute("""
            SELECT code, url, EXTRACT(EPOCH FROM expires_at - now())::int
            FROM links
            WHERE expires_at IS NULL OR expires_at > now()
        """).fetchall()
    rows = "".join(
        f'<tr><td><a href="/{code}">{code}</a></td><td>{escape(url)}</td>'
        f"<td>{'jamais' if reste is None else f'<span data-reste={reste}>{reste} s</span>'}</td></tr>"
        for code, url, reste in links
    )
    return f"""<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Shortener</title>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@picocss/pico@2/css/pico.classless.min.css">
</head>
<body>
  <main>
    <h1>urlshortener</h1>
    <p>Les shortcuts expirent au bout de 60s volontairement pour pas qu'on spam avec mes shortlinks 🤯</p>
    <form method="post" action="/new">
      <fieldset role="group">
        <input name="url" type="url" placeholder="https://..." required>
        <button>Raccourcir</button>
      </fieldset>
    </form>
    <table>
      <thead><tr><th>Code</th><th>URL</th><th>Expiration</th></tr></thead>
      <tbody>{rows}</tbody>
    </table>
  </main>
  {COMPTEUR}
</body>
</html>"""


@router.post("/new")
def new_link(url: Annotated[HttpUrl, Form()]):
    """Wrapper pour accepter les form html"""
    create_link(CreateLinkRequest(url=url))
    return RedirectResponse("/", status_code=303)


@router.post("/links", status_code=201)
def create_link(link: CreateLinkRequest):
    while True:
        code = secrets.token_urlsafe(3)
        url = str(link.url)
        dburl = build_url()
        try:
            with psycopg.connect(dburl) as conn:
                conn.execute(
                    "INSERT INTO links (code, url, expires_at) VALUES (%s, %s, now() + interval '60 seconds')",
                    (code, url),
                )
            return {
                "status": 200,
                "message": f"Shortened link created with code `{code}`",
                "code": code,
            }
        except psycopg.errors.UniqueViolation:
            pass
        except Exception:
            raise HTTPException(503, detail="Base de données injoignable")


@router.get("/health")
def health():
    dburl = build_url()
    try:
        with psycopg.connect(dburl) as conn:
            conn.execute(
                "SELECT 1",
            )
            return {"status": 200}
    except Exception:
        raise HTTPException(503, detail="Base de données injoignable")


@router.get("/{code}")
def get_link(code: str):
    with psycopg.connect(build_url()) as conn:
        row = conn.execute(
            "SELECT url FROM links WHERE code = %s AND (expires_at IS NULL OR expires_at > now())",
            (code,),
        ).fetchone()
    if row is None:
        raise HTTPException(404, detail="Lien introuvable")
    return RedirectResponse(row[0])
