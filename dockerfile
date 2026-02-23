FROM python:3.11-slim

WORKDIR /app

RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir poetry

ENV POETRY_VIRTUALENVS_CREATE=false

COPY pyproject.toml /app/pyproject.toml

RUN poetry install --no-cache --no-root

COPY . /app

CMD ["bash", "/app/entrypoint.sh"]
