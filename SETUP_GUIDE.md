# Data Science Toolkit - Setup Guide

## 🚀 Quick Start

### Prerequisites
- Docker Desktop with GPU support (for CUDA)
- VS Code with Dev Containers extension
- Git

### 1. Initial Setup

```bash
# Clone or navigate to your repository
cd data-science-toolkit

# Copy environment template
cp .env.template .env

# Edit .env file with your actual values
# At minimum, set database passwords and API keys you plan to use
```

### 2. Container Setup

**Option A: VS Code Dev Container (Recommended)**
1. Open folder in VS Code
2. When prompted, click "Reopen in Container"
3. VS Code will build the container automatically (first time takes 10-15 minutes)

**Option B: Docker Compose**
```bash
# Start all services
docker-compose up -d

# Enter the main container
docker-compose exec datasci-toolkit bash
```

### 3. Validate Installation

Once inside the container:

```bash
# Run validation script
python scripts/validate_toolkit.py

# Or use the CLI
ds-toolkit init
ds-toolkit version
```

### 4. Try Example Notebooks

```bash
# Start Jupyter
jupyter lab --ip=0.0.0.0 --port=8888 --no-browser --allow-root

# Open browser to localhost:8888
# Navigate to notebooks/ folder
```
Your Data Science Toolkit is NOW RUNNING!

  ✅ Successfully Running Services:
  - Jupyter Lab: http://localhost:8888 (your main workspace)
  - ChromaDB: http://localhost:8020 (vector database)
  - MinIO: http://localhost:9000 (S3 storage)
  - MLflow: http://localhost:5001 (experiment tracking)
  - Redis: localhost:6379 (caching)
  - PGAdmin: http://localhost:8081 (database admin)

Your External Drive: D:/Data is mounted and ready for use

  Ready to Start:
  1. Open Jupyter Lab: http://localhost:8888
  2. Start exploring: You have pandas, numpy, matplotlib, seaborn, scikit-learn ready to go
  3. Data storage: Save files to /workspace/data, /workspace/models, /workspace/outputs - they'll
  persist on your D: drive

  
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

  - Save data in /workspace/data (maps to D:/Data/data)
  - Save notebooks in /workspace/notebooks
  - Save outputs in /workspace/outputs (maps to D:/Data/outputs)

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

## 🛠 Services Available

After running docker-compose:

- **Jupyter Lab**: http://localhost:8888
- **PostgreSQL**: localhost:5432
- **PGAdmin**: http://localhost:8081
- **MinIO S3**: http://localhost:9001
- **MLflow**: http://localhost:5000
- **Chroma Vector DB**: http://localhost:8020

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