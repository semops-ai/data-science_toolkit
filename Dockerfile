
FROM python:3.11-slim
RUN apt-get update && apt-get install -y build-essential libpq-dev curl git && rm -rf /var/lib/apt/lists/*
RUN pip install pandas sqlalchemy psycopg2-binary ydata-profiling duckdb jupyter sqlparse
WORKDIR /workspace
