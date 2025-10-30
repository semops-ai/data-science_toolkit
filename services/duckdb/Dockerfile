FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Install DuckDB and related packages
RUN pip install --no-cache-dir \
    duckdb==0.9.* \
    pandas==2.1.* \
    numpy==1.24.* \
    pyarrow==14.* \
    sqlalchemy==2.0.* \
    sqlalchemy-duckdb==0.9.* \
    python-dotenv==1.0.*

WORKDIR /workspace

# Keep container running with DuckDB CLI available
CMD ["python", "-c", "print('DuckDB service ready'); import time; time.sleep(infinity)"]