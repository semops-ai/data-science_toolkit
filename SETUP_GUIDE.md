# Data Science Toolkit - Setup Guide

## 🚀 Quick Start

### Prerequisites
- **Docker Desktop** installed and running
- **Git** (for cloning the repository)
- **External drive** for data storage (recommended: separate drive like D:/)
- Windows 10/11, macOS, or Linux

### 1. Initial Setup

```bash
# Clone or navigate to your repository
cd C:\GitHub\data-science_toolkit

# Copy environment template and configure
cp .env.template .env

# Edit .env file - IMPORTANT: Set your external drive path
# Change: DATA_DRIVE_PATH=D:\Data (or your preferred drive/path)
# Other settings can use defaults for local development
```

### 2. Configure Data Storage (Optional for Docker Compose)

**VS Code Dev Container**: Uses local workspace directories automatically - no configuration needed.

**Docker Compose**: Choose your storage location:

#### **Option A: Local Storage (Default)**
Leave `DATA_DRIVE_PATH` empty in `.env` file - data stored in project folder:
```
# .env file - empty value uses local storage
DATA_DRIVE_PATH=
```
Creates: `./data/`, `./outputs/`, `./models/` in your project folder

#### **Option B: External Drive Storage**
Set `DATA_DRIVE_PATH` to your preferred location:
```bash
# Windows examples
DATA_DRIVE_PATH=D:/DataScience
DATA_DRIVE_PATH=C:/Users/YourName/DataScience

# Linux/Mac examples  
DATA_DRIVE_PATH=/home/username/DataScience
DATA_DRIVE_PATH=/Users/username/DataScience
```
Creates folders at your specified location

### 3. Build and Start Services

**🎯 Current Configuration: Enhanced Model Storage**

This toolkit uses an optimized model storage strategy based on ComfyUI template patterns:

**⚡ Performance Benefits:**
- **First build**: ~15 minutes (downloads ML packages once)
- **Future rebuilds**: 2-3 minutes (vs 15-20 min previously)  
- **Model downloads**: Never again (persistent on host)
- **HuggingFace models**: Cached permanently

**📁 Model Storage Structure:**
```
models/
├── ml/{sklearn,pytorch,tensorflow,huggingface,onnx,xgboost}
├── nlp/{transformers,embeddings}  
└── computer-vision/checkpoints
.cache/{huggingface,transformers,datasets}
```

Choose the method that works best for you:

#### **Method A: VS Code Dev Container (Fast Development)**
1. **Install VS Code Extensions**:
   - "Dev Containers" extension by Microsoft
   - "Docker" extension by Microsoft
2. **Open Project in VS Code**: File → Open Folder → Select your toolkit folder
3. **Reopen in Container**: Click "Reopen in Container" when prompted
4. **VS Code automatically**:
   - Builds the container (first time: 10-15 minutes)
   - Uses local workspace directories (no external drive required for dev container)
   - Installs Python extensions and configures environment
   - Runs validation script to test everything
   - **Note**: Dev container uses local `data/` and `outputs/` folders, while Docker Compose uses external drive if configured

#### **Method B: Docker Compose (Command Line)**
```bash
# Start all services (first build takes 10-15 minutes)
docker-compose up -d --build

# Check that all containers started successfully
docker-compose ps
```

#### **Method C: Hybrid Setup (Development + Full Services) 🔥**

**Best of both worlds**: Fast VS Code development with full database and services

**Step 1: Start Services Stack**
```bash
# In your HOST terminal (outside containers)
cd C:\GitHub\data-science_toolkit
cp .env.template .env
# Edit .env if you want external drive, or leave DATA_DRIVE_PATH= for local storage

# Start only the service containers (not the main toolkit)
docker-compose up -d supabase-db supabase-studio supabase-kong supabase-meta supabase-rest supabase-storage mlflow redis minio chroma-db pgadmin
```

**Step 2: Use VS Code Dev Container for Development**
```bash
# Open VS Code in the same project
# File → Open Folder → Select your toolkit folder  
# Click "Reopen in Container" 
# Now you have: Fast VS Code development + Full services running
```

**Result**: 
- ✅ **Jupyter Lab**: http://localhost:8888 (from VS Code container)
- ✅ **Supabase Studio**: http://localhost:3000 (from Docker Compose)  
- ✅ **MLflow**: http://localhost:5001 (from Docker Compose)
- ✅ **All database features** work in your Jupyter notebooks
- ✅ **Fast rebuilds** (2-3 minutes) when you change code
- ✅ **Full service stack** for testing and production-like workflows

#### **Method D: Docker Desktop GUI**
1. **Open Docker Desktop** application
2. **Navigate to your project folder** in terminal/command prompt
3. **Run**: `docker-compose up -d --build`
4. **Monitor in Docker Desktop**: Go to Containers tab to see all services starting
5. **Visual status**: Green indicators show healthy services

### 4. Validate Installation

Test that everything works correctly:

**Choose the right command based on where you are:**

```bash
# Method 1: From your HOST machine (outside containers)
docker exec -it datasci-toolkit python /workspace/scripts/validate_toolkit.py

# Method 2: From INSIDE container (VS Code dev container terminal or Jupyter terminal)
python scripts/validate_toolkit.py
# or
python /workspace/scripts/validate_toolkit.py

# Method 3: Docker Compose containers
docker-compose exec datasci-toolkit python /workspace/scripts/validate_toolkit.py
```

**💡 How to tell which terminal you're in:**
- **Host machine**: Prompt shows `C:\>` (Windows) or `user@hostname:~$` (Linux/Mac)
- **Inside container**: Prompt shows `root@datasci-dev:/workspace#` or similar container hostname
- **VS Code container**: Terminal automatically opens inside container

### 5. Access Your Services

Once all containers are running, bookmark these URLs:

| Service | URL | Purpose |
|---------|-----|---------|
| **Jupyter Lab** | http://localhost:8888 | Main workspace - notebooks and code |
| **Supabase Studio** | http://localhost:3000 | Database management interface |
| **MLflow Tracking** | http://localhost:5001 | ML experiment tracking |
| **PGAdmin** | http://localhost:8081 | Advanced database administration |
| **MinIO Console** | http://localhost:9001 | File storage management |

## ✅ Installation Complete!

Your Data Science Toolkit is NOW RUNNING with:

**Core Services:**
- 🚀 **Jupyter Lab**: http://localhost:8888 (your main workspace)
- 🗄️ **Supabase Database**: PostgreSQL with vector support
- 📊 **MLflow**: http://localhost:5001 (experiment tracking)
- 🎯 **ChromaDB**: http://localhost:8020 (vector database)
- 📦 **MinIO**: http://localhost:9001 (S3-compatible storage)
- ⚡ **Redis**: Caching and job queues

**Storage Configuration**:
- **Dev Container**: Uses local workspace `data/`, `models/`, `outputs/` folders
- **Docker Compose**: Uses external drive (D:/Data) if configured, otherwise local folders

  Ready to Start:
  1. Open Jupyter Lab: http://localhost:8888
  2. Start exploring: You have pandas, numpy, matplotlib, seaborn, scikit-learn ready to go
  3. Data storage: Save files to /workspace/data, /workspace/models, /workspace/outputs
     - Dev container: Files stored in local workspace
     - Docker Compose: Files stored on external drive (if configured)

  
  🚀 Getting Started Steps:

  1. Open Jupyter Lab

  Go to: http://localhost:8888

  2. Choose Your Starting Point:

  1. Start with 01_data_profiling_example.ipynb - it's the most beginner-friendly
  2. It will show you how to:
    - Load and explore datasets
    - Generate data quality reports
    - Create visualizations
    - Use pandas, matplotlib, seaborn

  4. Your Working Environment:

  - Save data in /workspace/data (dev container: local folder, docker compose: external drive if configured)
  - Save notebooks in /workspace/notebooks  
  - Save outputs in /workspace/outputs (dev container: local folder, docker compose: external drive if configured)

  5. Quick Test:

  Once in Jupyter Lab, create a new Python notebook and try:
  import pandas as pd
  import numpy as np
  import matplotlib.pyplot as plt
  import seaborn as sns

  # Test that everything works
  print("🎉 Data Science Toolkit is ready!")
  df = pd.DataFrame({'x': np.random.randn(100)})
  df.plot()

  Just click the link: http://localhost:8888 and you're ready to start! 🎉

## ✅ Installation Complete!

Your Data Science Toolkit is now running with:

**🔗 Access Your Services:**
- 🚀 **Jupyter Lab**: http://localhost:8888 (your main workspace)
- 🗄️ **Supabase Studio**: http://localhost:3000 (database management)
- 📊 **MLflow**: http://localhost:5001 (experiment tracking)
- ⚡ **Additional Services**: Available when using Docker Compose setup

## 🛠 Service URLs Reference

**VS Code Dev Container** (Current setup):
- **Jupyter Lab**: http://localhost:8888

**Docker Compose Stack** (Full services):
- **Jupyter Lab**: http://localhost:8888 (main workspace)
- **Supabase Studio**: http://localhost:3000 (database management)
- **MLflow Tracking**: http://localhost:5001 (ML experiments)
- **PGAdmin**: http://localhost:8081 (database admin)
- **MinIO Console**: http://localhost:9001 (file storage)

## 📁 Project Structure

```
├── src/data_science_toolkit/     # Main package
│   ├── core/                     # Core utilities (config, logging, db)
│   ├── data/                     # Data profiling and loading
│   ├── synthetic/                # Synthetic data generation
│   ├── models/                   # ML model utilities
│   └── utils/                    # General utilities
├── notebooks/                    # Example Jupyter notebooks
├── data/                         # Data storage
├── outputs/                      # Generated reports and outputs
├── tests/                        # Unit tests
└── scripts/                      # Utility scripts
```

## 🔧 Troubleshooting

### GPU Support Not Working
```bash
# Check NVIDIA drivers
nvidia-smi

# Verify Docker GPU support
docker run --rm --gpus all nvidia/cuda:12.1-base-ubuntu22.04 nvidia-smi
```

### Container Build Issues
```bash
# Clean rebuild
docker-compose down -v
docker system prune -f
docker-compose build --no-cache
```

### Import Errors
```bash
# Inside container, install in development mode
pip install -e .

# Or reinstall requirements
pip install -r requirements.txt
```

### Jupyter Lab Not Accessible (localhost:8888)
```bash
# Check if Jupyter is running
ps aux | grep jupyter

# Check port 8888
netstat -tlnp | grep 8888

# Clear old runtime files and cookies
rm -rf ~/.local/share/jupyter/runtime/*

# Manual start with custom token
jupyter lab --ip=0.0.0.0 --port=8888 --no-browser --allow-root --token=your-custom-token

# Then access: http://localhost:8888?token=your-custom-token
# Or clear browser cookies for localhost:8888
```

### Models Not Found
```bash
# Check bind mounts working
docker exec <container> ls -la /workspace/models/
# Verify host directories exist
ls -la C:\GitHub\data-science_toolkit\models\
```

### Cache Not Working
```bash  
# Check environment variables
docker exec <container> echo $TRANSFORMERS_CACHE
# Verify cache directories  
docker exec <container> ls -la /workspace/.cache/
```

### Database Connection Issues
```bash
# Check if PostgreSQL is running
docker-compose ps

# Test connection
python -c "from data_science_toolkit.core.database import DatabaseManager; db = DatabaseManager(); print(db.test_connection())"
```

## 🔄 **Switching Between Container Configurations**

The toolkit supports three container approaches:

### **Enhanced Dev Container** (Single Container)
- **Single container** with model storage optimization
- **Uses**: Local workspace directories (`data/`, `outputs/`, `models/`)
- **Best for**: Pure development, fast iteration
- **Services**: Jupyter Lab only
- **Rebuild time**: 2-3 minutes
- **Trade-off**: No database/MLflow services

### **Docker Compose Stack** (Full Stack)
- **11 containers** with full service stack
- **Includes**: Supabase, MLflow, Redis, MinIO, ChromaDB, etc.
- **Uses**: External drive or local directories for storage
- **Best for**: Full feature testing, production-like environment
- **Rebuild time**: 15+ minutes
- **Trade-off**: Slower development iteration

### **Hybrid Setup** (Best of Both) 🔥
- **Services from Docker Compose** + **Development from VS Code container**
- **Uses**: Local workspace for dev, configurable storage for services
- **Best for**: Daily development with full database/services access
- **Services**: All services + fast Jupyter development
- **Rebuild time**: 2-3 minutes for dev changes, services stay running
- **Trade-off**: Slightly more complex setup

### **Switch to Docker Compose** (Get Supabase & other services)
```bash
cd .devcontainer
mv devcontainer.json devcontainer.enhanced.json
mv devcontainer.compose.json devcontainer.json
# Restart VS Code and "Reopen in Container"
```

### **Switch back to Enhanced** (Fast development)
```bash
cd .devcontainer  
mv devcontainer.json devcontainer.compose.json
mv devcontainer.enhanced.json devcontainer.json
# Restart VS Code and "Reopen in Container"
```

### **Daily Hybrid Workflow** (Recommended)
```bash
# Morning: Start services (run once)
docker-compose up -d supabase-db supabase-studio mlflow redis

# Development: Use VS Code container (restart as needed)  
# VS Code → "Reopen in Container" for fast dev cycles

# Evening: Stop services to save resources
docker-compose down
```

## 📚 Next Steps

**Container Setup Complete!** Now learn how to use the toolkit:

1. **📖 Read the User Guide**: [USER_GUIDE.md](USER_GUIDE.md) - Complete guide to using pandas, databases, models, etc.
2. **🧪 Run Validation**: Execute `python scripts/validate_toolkit.py` to test all components
3. **📊 Start with Examples**: Try `notebooks/01_data_profiling_example.ipynb`
4. **🔧 Container Management**: Use the switching guide above if you need different services

## 💡 Tips

- Use the **validation script** regularly to ensure everything works
- Start with **template data** before using your own datasets  
- **Save models** and **profiles** to avoid re-computation
- Use **environment variables** for sensitive configuration
- Check **logs** in `/workspace/outputs/logs/` if issues occur

Ready to explore your data and generate synthetic scenarios! 🎯