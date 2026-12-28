FROM python:3.11-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/*
COPY deploy/requirements.txt /tmp/requirements.txt
RUN python -m pip install --no-cache-dir -r /tmp/requirements.txt && useradd -m demo && chown demo /app
COPY --chown=demo backend/ ./
COPY --chown=demo deploy/start.py ./start.py
USER demo
RUN python rag/ingest.py && python test_guardrails.py && python test_tickets.py
EXPOSE 8000
CMD ["python","start.py"]
