FROM python:3.11-slim

# Install system dependencies including PostgreSQL client
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    postgresql-client \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Install SQL and database packages
RUN pip install --no-cache-dir \
    pandas==2.1.* \
    sqlalchemy==2.0.* \
    psycopg2-binary==2.9.* \
    pymysql==1.1.* \
    sqlparse==0.4.* \
    dbt-core==1.7.* \
    alembic==1.13.* \
    python-dotenv==1.0.*

WORKDIR /workspace

# Keep container running
CMD ["python", "-c", "print('SQL Tools service ready'); import time; time.sleep(infinity)"]