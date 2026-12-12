FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PYTHONPATH=/app/backend

WORKDIR /app

COPY backend/requirements.lock.txt /app/requirements.lock.txt

RUN python -m pip install --no-cache-dir \
    -r /app/requirements.lock.txt

RUN groupadd --gid 10001 studio \
    && useradd --uid 10001 --gid 10001 \
       --create-home studio \
    && mkdir -p /data \
    && chown -R studio:studio /app /data

COPY --chown=studio:studio backend /app/backend
COPY --chown=studio:studio alembic.ini /app/alembic.ini

USER studio

EXPOSE 8000

CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
