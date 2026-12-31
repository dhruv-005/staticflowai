
FROM python:3.11-slim AS base

WORKDIR /app

FROM base AS builder

RUN pip install --no-cache-dir poetry

ENV POETRY_VIRTUALENVS_IN_PROJECT=true

COPY pyproject.toml poetry.lock* ./

RUN poetry install --no-interaction --no-ansi --only main --no-root

FROM base AS runtime

WORKDIR /app

COPY --from=builder /app/.venv /app/.venv

ENV PATH="/app/.venv/bin:$PATH"

COPY apps/api/app ./app

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
