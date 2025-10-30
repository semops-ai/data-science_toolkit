FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Install synthetic data generation packages
RUN pip install --no-cache-dir \
    pandas==2.1.* \
    numpy==1.24.* \
    faker==20.* \
    sdv==1.* \
    mimesis==12.* \
    python-dotenv==1.0.*

WORKDIR /workspace

# Keep container running
CMD ["python", "-c", "print('Synthetic Data service ready'); import time; time.sleep(infinity)"]