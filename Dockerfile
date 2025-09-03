
# Use NVIDIA CUDA base image with Python
FROM nvidia/cuda:12.1-devel-ubuntu22.04

# Set environment variables
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1
ENV CUDA_VISIBLE_DEVICES=all

# Install system dependencies
RUN apt-get update && apt-get install -y \
    wget \
    curl \
    git \
    build-essential \
    software-properties-common \
    ca-certificates \
    gnupg \
    lsb-release \
    && rm -rf /var/lib/apt/lists/*

# Install Miniconda
RUN wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh -O /tmp/miniconda.sh \
    && bash /tmp/miniconda.sh -b -p /opt/conda \
    && rm /tmp/miniconda.sh \
    && /opt/conda/bin/conda clean -ay

# Add conda to path
ENV PATH="/opt/conda/bin:$PATH"

# Create conda environment with Python 3.11
RUN conda create -n datasci python=3.11 -y
ENV CONDA_DEFAULT_ENV=datasci
ENV PATH="/opt/conda/envs/datasci/bin:$PATH"

# Install PyTorch with CUDA support
RUN conda install -n datasci pytorch torchvision torchaudio pytorch-cuda=12.1 -c pytorch -c nvidia -y

# Install TensorFlow with GPU support
RUN pip install tensorflow[and-cuda]==2.15.*

# Set working directory
WORKDIR /workspace

# Copy requirements first for better caching
COPY requirements.txt pyproject.toml ./
COPY src/ ./src/

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Install the project in development mode
RUN pip install -e .

# Create directories for data and outputs
RUN mkdir -p /workspace/data /workspace/outputs /workspace/models /workspace/notebooks

# Set up Jupyter configuration
RUN jupyter notebook --generate-config \
    && echo "c.NotebookApp.ip = '0.0.0.0'" >> ~/.jupyter/jupyter_notebook_config.py \
    && echo "c.NotebookApp.port = 8888" >> ~/.jupyter/jupyter_notebook_config.py \
    && echo "c.NotebookApp.open_browser = False" >> ~/.jupyter/jupyter_notebook_config.py \
    && echo "c.NotebookApp.allow_root = True" >> ~/.jupyter/jupyter_notebook_config.py

# Install additional useful tools
RUN apt-get update && apt-get install -y \
    htop \
    tree \
    vim \
    && rm -rf /var/lib/apt/lists/*

# Expose ports
EXPOSE 8888 8080 5432 8000

# Default command
CMD ["/bin/bash"]
