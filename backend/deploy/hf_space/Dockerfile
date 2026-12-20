# Ham-Dard API on a Hugging Face Space (Docker SDK). Uploaded as the Space's Dockerfile by
# scripts/deploy_hf_space.py. Spaces run the container as user 1000 and expect port 7860.
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PORT=7860
RUN useradd -m -u 1000 user
WORKDIR /app

COPY requirements.txt requirements-ml.txt ./
RUN pip install --no-cache-dir -r requirements-ml.txt

COPY --chown=user app ./app
COPY --chown=user knowledge_base ./knowledge_base
COPY --chown=user models ./models
COPY --chown=user scripts ./scripts

USER user
# Build the knowledge-base search index now, so the first chat after a restart is fast.
RUN python -m scripts.build_index

EXPOSE 7860
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "7860"]
