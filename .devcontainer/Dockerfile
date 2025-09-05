# Enhanced Data Science Toolkit Dockerfile
# Based on ComfyUI Template model storage strategy

FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    git \
    curl \
    wget \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /workspace

# Install Python requirements first (better caching)
COPY requirements.txt .
RUN pip install --upgrade pip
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

# Copy source code and install in development mode
COPY src/ /workspace/src/
RUN pip install -e /workspace/src/

# Set environment variables for model caching
ENV TRANSFORMERS_CACHE=/workspace/.cache/transformers
ENV HF_CACHE_HOME=/workspace/.cache/huggingface
ENV HF_DATASETS_CACHE=/workspace/.cache/datasets
ENV HUGGINGFACE_HUB_CACHE=/workspace/.cache/huggingface

# Create model storage directories
RUN mkdir -p /workspace/models/ml/{sklearn,pytorch,tensorflow,huggingface,onnx,xgboost} && \
    mkdir -p /workspace/models/nlp/{transformers,embeddings} && \
    mkdir -p /workspace/models/computer-vision/checkpoints && \
    mkdir -p /workspace/.cache/{huggingface,transformers,datasets} && \
    mkdir -p /workspace/{data,outputs,notebooks}

# Copy notebooks and scripts
COPY notebooks/ /workspace/notebooks/
COPY scripts/ /workspace/scripts/

# Expose Jupyter port
EXPOSE 8888

# Set Jupyter configuration for container use
RUN jupyter lab --generate-config && \
    echo "c.ServerApp.ip = '0.0.0.0'" >> /root/.jupyter/jupyter_lab_config.py && \
    echo "c.ServerApp.port = 8888" >> /root/.jupyter/jupyter_lab_config.py && \
    echo "c.ServerApp.open_browser = False" >> /root/.jupyter/jupyter_lab_config.py && \
    echo "c.ServerApp.allow_root = True" >> /root/.jupyter/jupyter_lab_config.py && \
    echo "c.ServerApp.token = ''" >> /root/.jupyter/jupyter_lab_config.py && \
    echo "c.ServerApp.password = ''" >> /root/.jupyter/jupyter_lab_config.py

# Start Jupyter Lab
CMD ["jupyter", "lab", "--ip=0.0.0.0", "--port=8888", "--no-browser", "--allow-root", "--notebook-dir=/workspace"]