**Backend du raccourcisseur d'URL, en Python avec FastAPI et PostgreSQL.**

<img src="https://skillicons.dev/icons?i=python,fastapi,postgres,docker" width="168" alt="Stack">

<img src="./docs/titles/routes.svg" width="100%" alt="Routes">

| Route | Rôle |
|---|---|
| `GET /health` | Vérifie que l'app répond |
| `POST /links` | Crée un lien court et renvoie son code |
| `GET /{code}` | Redirige vers l'url d'origine, 404 si le code n'existe pas |

<img src="./docs/titles/ci.svg" width="100%" alt="CI">

Chaque push lance les tests avec un postgres de test, build l'image docker et l'envoie sur GHCR, puis met à jour le SHA dans `urlshortener-infra`.

Le projet complet est présenté dans [urlshortener-infra](https://github.com/louisdumon/urlshortener-infra).
