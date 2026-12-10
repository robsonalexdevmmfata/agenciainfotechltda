FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PLAYWRIGHT_BROWSERS_PATH=/ms-playwright \
    SCRAPER_DB=/data/produtos.db

WORKDIR /app

COPY requirements-local.txt .
RUN pip install -r requirements-local.txt \
 && playwright install --with-deps chromium

COPY app ./app

RUN mkdir -p /data

EXPOSE 8000
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
