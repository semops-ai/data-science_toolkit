FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Install base Python packages
RUN pip install --no-cache-dir \
    pandas==2.1.* \
    numpy==1.24.* \
    scipy==1.11.* \
    matplotlib==3.8.* \
    seaborn==0.13.* \
    python-dotenv==1.0.*

WORKDIR /workspace

# Keep container running
CMD ["python", "-c", "print('Base Python service ready'); import time; time.sleep(infinity)"]