FROM python:3.15-rc-alpine3.24
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/

WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project

COPY . ./
RUN uv sync --locked --no-dev

ENTRYPOINT ["uv", "run", "fastapi", "run"]



