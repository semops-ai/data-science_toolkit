FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Install machine learning packages
RUN pip install --no-cache-dir \
    pandas==2.1.* \
    numpy==1.24.* \
    scikit-learn==1.3.* \
    xgboost==2.0.* \
    lightgbm==4.1.* \
    tensorflow==2.15.* \
    torch==2.1.* \
    transformers==4.36.* \
    optuna==3.5.* \
    mlflow==2.9.* \
    python-dotenv==1.0.*

WORKDIR /workspace

# Keep container running
CMD ["python", "-c", "print('ML Tools service ready'); import time; time.sleep(infinity)"]