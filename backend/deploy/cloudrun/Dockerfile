# Ham-Dard API on Google Cloud Run. Built by scripts/deploy_cloud_run.py from a staged copy of the
# backend (code, knowledge base, trained models; never .env). Cloud Run sets $PORT (8080).
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PORT=8080
RUN useradd -m -u 1000 user
WORKDIR /app

COPY requirements.txt requirements-ml.txt ./
RUN pip install --no-cache-dir -r requirements-ml.txt

COPY --chown=user app ./app
COPY --chown=user knowledge_base ./knowledge_base
COPY --chown=user models ./models
COPY --chown=user scripts ./scripts

USER user
# Build the knowledge-base search index now, so cold starts don't have to.
RUN python -m scripts.build_index

CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT}"]
