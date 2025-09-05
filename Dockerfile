# Python container with data science toolkit
FROM python:3.11-slim

# Set environment variables
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1

# Set working directory
WORKDIR /workspace

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
RUN pip install --upgrade pip

# Install core data science packages
RUN pip install \
    jupyter \
    pandas \
    numpy \
    matplotlib \
    seaborn \
    scikit-learn \
    ydata-profiling \
    sdv \
    faker \
    python-dotenv \
    pydantic \
    joblib \
    sqlalchemy \
    psycopg2-binary \
    redis \
    chromadb \
    pytest \
    optuna \
    mlflow \
    loguru \
    duckdb

# Copy the package source code
COPY src/ /workspace/src/

# Install the package in development mode
RUN pip install -e /workspace/src/

# Create directories
RUN mkdir -p /workspace/data /workspace/outputs /workspace/models /workspace/notebooks

# Expose ports
EXPOSE 8888 8080 8000

# Default command
CMD ["jupyter", "lab", "--ip=0.0.0.0", "--port=8888", "--no-browser", "--allow-root", "--NotebookApp.token=''", "--NotebookApp.password=''"]
# ...existing code...
CMD ["jupyter", "lab", "--ip=0.0.0.0", "--port=8888", "--allow-root"]