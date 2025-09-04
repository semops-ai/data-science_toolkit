# Minimal Python container for now
FROM python:3.11-slim

# Set environment variables
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1

# Set working directory
WORKDIR /workspace

# Install just the basics for now
RUN pip install --upgrade pip
RUN pip install jupyter pandas numpy matplotlib seaborn scikit-learn

# Create directories
RUN mkdir -p /workspace/data /workspace/outputs /workspace/models /workspace/notebooks

# Expose ports
EXPOSE 8888 8080 8000

# Default command
CMD ["jupyter", "lab", "--ip=0.0.0.0", "--port=8888", "--no-browser", "--allow-root", "--NotebookApp.token=''", "--NotebookApp.password=''"]