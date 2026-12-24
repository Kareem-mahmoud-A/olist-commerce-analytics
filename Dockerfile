# One image serves both the API and the dashboard; the command decides which.
FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends libpq5 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY api ./api
COPY dashboard ./dashboard
COPY analysis ./analysis
COPY ingest ./ingest
COPY warehouse ./warehouse
COPY tests ./tests
COPY scripts ./scripts
COPY Makefile README.md DATA_LICENCE.md ./

EXPOSE 8000 8501
CMD ["python", "-m", "uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
