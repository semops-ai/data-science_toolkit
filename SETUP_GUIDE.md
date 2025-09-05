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

### 2. Configure External Drive Storage

Your toolkit is designed to use a separate drive for data storage to keep your system fast:

```bash
# Windows example - adjust for your setup
DATA_DRIVE_PATH=D:\Data

# Linux/Mac example
DATA_DRIVE_PATH=/mnt/external-drive/DataScience

# The toolkit will automatically create these folders:
# - D:\Data\data\     (raw datasets)
# - D:\Data\outputs\  (reports, visualizations)
# - D:\Data\models\   (saved ML models)
```

### 3. Build and Start Services

Choose the method that works best for you:

#### **Method A: VS Code Dev Container (Recommended for Developers)**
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

#### **Method C: Docker Desktop GUI**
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

## 📊 Key Features Ready to Use

### Data Profiling
```python
from data_science_toolkit.data.profiler import DataProfiler

profiler = DataProfiler()
profile = profiler.profile_file("data/your_file.csv")
profile.to_file("outputs/profile_report.html")
```

### Synthetic Data Generation
```python
from data_science_toolkit.synthetic.generator import SyntheticDataGenerator

# Template-based
generator = SyntheticDataGenerator()
ecommerce_data = generator.generate_from_template("ecommerce", num_rows=1000)

# Learn from real data
synthetic_data = generator.fit_and_generate(your_real_data, model_type="ctgan")
```

### Growth Scenario Modeling
```python
from data_science_toolkit.synthetic.scenarios import ScenarioGenerator, GrowthScenario

scenario = GrowthScenario(
    scenario_name="Q1 Growth",
    growth_rate_monthly=0.15,
    duration_months=6,
    growth_drivers=["increased_marketing", "new_product"]
)

scenario_gen = ScenarioGenerator()
results = scenario_gen.create_integrated_scenario(scenario)
```

## 🛠 All Services Available

After running `docker-compose up -d`, you have access to:

**Primary Interfaces:**
- **Jupyter Lab**: http://localhost:8888 (main workspace)
- **Supabase Studio**: http://localhost:3000 (database management)
- **MLflow Tracking**: http://localhost:5001 (ML experiments)

**Administrative Interfaces:**
- **PGAdmin**: http://localhost:8081 (database admin)
- **MinIO Console**: http://localhost:9001 (file storage)

**Backend Services:**
- **PostgreSQL Database**: localhost:5432 (Supabase backend)
- **ChromaDB Vector DB**: http://localhost:8020 
- **Redis Cache**: localhost:6379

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

# Manual start with custom token
jupyter lab --ip=0.0.0.0 --port=8888 --no-browser --allow-root --token=your-custom-token

# Then access: http://localhost:8888?token=your-custom-token
```

### Database Connection Issues
```bash
# Check if PostgreSQL is running
docker-compose ps

# Test connection
python -c "from data_science_toolkit.core.database import DatabaseManager; db = DatabaseManager(); print(db.test_connection())"
```

## 📚 Next Steps

1. **Explore Notebooks**: Start with `notebooks/01_data_profiling_example.ipynb`
2. **Run Validation**: Execute `python scripts/validate_toolkit.py`
3. **Try CLI Tools**: Use `ds-toolkit --help` to see available commands
4. **Add Your Data**: Place files in `data/` folder and profile them
5. **Generate Scenarios**: Create business growth simulations
6. **Build Models**: Use the ML utilities for your specific use cases

## 💡 Tips

- Use the **validation script** regularly to ensure everything works
- Start with **template data** before using your own datasets  
- **Save models** and **profiles** to avoid re-computation
- Use **environment variables** for sensitive configuration
- Check **logs** in `/workspace/outputs/logs/` if issues occur

Ready to explore your data and generate synthetic scenarios! 🎯