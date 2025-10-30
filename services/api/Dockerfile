FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Install API and web service packages
RUN pip install --no-cache-dir \
    fastapi==0.108.* \
    uvicorn[standard]==0.25.* \
    pydantic==2.5.* \
    sqlalchemy==2.0.* \
    sqlmodel==0.0.14 \
    psycopg2-binary==2.9.* \
    pandas==2.1.* \
    python-multipart==0.0.6 \
    python-dotenv==1.0.* \
    httpx==0.25.* \
    redis==5.0.*

WORKDIR /workspace

EXPOSE 8000

# Default command (will be overridden by docker-compose)
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]