FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY aegis_core/ aegis_core/
COPY target_services/ target_services/
COPY configs/ configs/

EXPOSE 8000 8001 8002

CMD ["uvicorn", "aegis_core.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
