FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Install data profiling packages
RUN pip install --no-cache-dir \
    pandas==2.1.* \
    numpy==1.24.* \
    ydata-profiling==4.* \
    great-expectations==0.18.* \
    pandas-profiling==3.* \
    sweetviz==2.* \
    python-dotenv==1.0.*

WORKDIR /workspace

# Keep container running
CMD ["python", "-c", "print('Data Profiling service ready'); import time; time.sleep(infinity)"]