FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Install Jupyter and common data science packages
RUN pip install --no-cache-dir \
    jupyter==1.0.* \
    jupyterlab==4.0.* \
    notebook==7.0.* \
    ipywidgets==8.1.* \
    pandas==2.1.* \
    numpy==1.24.* \
    matplotlib==3.8.* \
    seaborn==0.13.* \
    plotly==5.18.* \
    sqlalchemy==2.0.* \
    psycopg2-binary==2.9.* \
    duckdb==0.9.* \
    python-dotenv==1.0.*

# Configure Jupyter
RUN jupyter notebook --generate-config && \
    echo "c.NotebookApp.allow_origin = '*'" >> /root/.jupyter/jupyter_notebook_config.py && \
    echo "c.NotebookApp.ip = '0.0.0.0'" >> /root/.jupyter/jupyter_notebook_config.py

WORKDIR /workspace

EXPOSE 8888

CMD ["jupyter", "notebook", "--ip=0.0.0.0", "--allow-root", "--NotebookApp.token=''", "--notebook-dir=/workspace"]