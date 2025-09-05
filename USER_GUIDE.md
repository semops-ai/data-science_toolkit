# Data Science Toolkit - User Guide

Welcome to the Data Science Toolkit! This guide will help you understand and use the containerized data science environment, even if you're new to Docker or coming from hosted platforms like Microsoft Fabric, Google Colab, or Azure ML Studio.

## 🚀 What You're Working With

Think of this toolkit as your **personal data science laboratory** running on your computer. Instead of using someone else's hosted environment, you have complete control over:

- **Jupyter Lab** - Your main workspace for notebooks and code
- **PostgreSQL Database** (Supabase) - For storing and analyzing data
- **ML Experiment Tracking** (MLflow) - Keep track of your models
- **File Storage** - Organized data, models, and outputs on your external drive
- **Pre-built Tools** - Data profiling, synthetic data generation, ML pipelines

Everything runs in **containers** - think of them as isolated, consistent environments that work the same way on any computer.

## 🏗️ Understanding Your Environment

### The Container Concept (For Beginners)

If you're used to hosted platforms, containers might be new. Here's a simple way to think about it:

- **Hosted Platform**: Like staying in a hotel - everything is set up for you, but you have limited control
- **Containers**: Like having your own furnished apartment - you have full control, but need to know how to use the appliances

**Your toolkit has 11 "rooms" (containers):**
- `datasci-toolkit` - Your main workspace (Jupyter Lab)
- `datasci-supabase-db` - Your database
- `datasci-supabase-studio` - Database management interface
- `datasci-mlflow` - Experiment tracking
- `datasci-minio` - File storage system
- And 6 other supporting services

### Why Containers Are Perfect for Data Science

**🐳 Container Benefits You'll Experience:**

- **Experiment Freely** - Those pip install warnings? Ignore them! You're in a container
- **Can't Break Your System** - Install anything, try experimental packages, run as root
- **Reproducible** - Same exact environment on any machine (Windows, Mac, Linux)
- **Disposable** - Mess something up? Rebuild in 2-3 minutes
- **Isolated** - Different projects use different containers, no conflicts

**Example - Why Pip Warnings Don't Matter:**
```bash
# Inside container: Go wild!
pip install --upgrade pip                    # "Running as root" warning → Ignore it!
pip install some-experimental-package       # "No virtual env" warning → Container IS your env!
pip install tensorflow-gpu==2.8.0          # Version conflicts → Only affects this container!

# Outside container: Your system stays clean
# Rebuild container: Fresh environment every time
```

**Container vs Hosted Platforms:**
- **Hosted (Colab, Kaggle)** → Limited packages, can't customize, session timeouts
- **Containers** → Install anything, full control, runs 24/7, your own cloud stack

### Key URLs to Bookmark

Once your containers are running, bookmark these:

| Service | URL | What It's For |
|---------|-----|---------------|
| **Jupyter Lab** | http://localhost:8888 | Main workspace - notebooks, code, files |
| **Supabase Studio** | http://localhost:3000 | Database management (like phpMyAdmin) |
| **MLflow Tracking** | http://localhost:5001 | View ML experiments and models |
| **PGAdmin** | http://localhost:8081 | Advanced database management |
| **MinIO Console** | http://localhost:9001 | File storage management |

## 📝 Getting Started Daily Workflow

You can manage your Data Science Toolkit using either **Command Line** or **Docker Desktop GUI**. Choose the method you're most comfortable with:

### 1. Starting Your Environment

#### **Method A: Command Line (Bash/Terminal)**
```bash
# Open terminal/command prompt in your toolkit folder
cd C:\GitHub\data-science_toolkit

# Start everything (first time takes 5-10 minutes)
docker-compose up -d

# Check that everything started
docker-compose ps
```

#### **Method B: Docker Desktop GUI**
1. **Open Docker Desktop** from your taskbar or applications
2. **Go to Containers tab** - you'll see your `data-science_toolkit` project
3. **Click the Play button** ▶️ next to the project name to start all containers
4. **Green indicators** show running containers
5. **Click on any container** to view logs or access terminals

#### **Method C: VS Code Dev Container (Recommended for Developers)**
1. **Install VS Code Extensions**: 
   - "Dev Containers" extension by Microsoft
   - "Docker" extension by Microsoft
2. **Open the project**: File → Open Folder → Select `C:\GitHub\data-science_toolkit`
3. **VS Code will detect the Dev Container**: Look for popup "Reopen in Container"
4. **Click "Reopen in Container"** or use Command Palette (`Ctrl+Shift+P`) → "Dev Containers: Reopen in Container"
5. **VS Code automatically**:
   - Starts all services (Jupyter, Supabase, MLflow, etc.)
   - Forwards all ports (8888, 3000, 5001, 8081, 9001)
   - Installs Python extensions
   - Runs validation script
   - Sets up your development environment

### 2. Accessing Your Workspace

1. **Open Jupyter Lab**: Go to http://localhost:8888 in your browser
2. **Navigate folders**:
   - `notebooks/` - Your Jupyter notebooks
   - `data/` - Raw data files (stored on your D: drive)
   - `outputs/` - Reports, visualizations, results
   - `models/` - Saved ML models

### 3. Daily Shutdown

#### **Method A: Command Line**
```bash
# When done for the day
docker-compose down
```

#### **Method B: Docker Desktop GUI**
1. **Go to Containers tab** in Docker Desktop
2. **Click the Stop button** ⏹️ next to your `data-science_toolkit` project
3. **All containers will stop** while preserving your data

#### **Method C: VS Code Dev Container**
1. **VS Code automatically stops** containers when you close the window
2. **Or manually**: Command Palette (`Ctrl+Shift+P`) → "Dev Containers: Reopen Folder Locally"
3. **All services stop** but data persists on your external drive

## 💻 Running Scripts and Code

### Method 1: Jupyter Notebook (Easiest)
- Open http://localhost:8888
- Navigate to `notebooks/`
- Click on any `.ipynb` file to run it
- Use the play button or `Shift+Enter` to run cells

### Method 2: Terminal in Jupyter
1. In Jupyter Lab, click "File" → "New" → "Terminal"
2. Run any script: `python scripts/validate_toolkit.py`

### Method 3: Direct Container Access

#### **Option A: Command Line**
```bash
# From your computer's command prompt
docker exec -it datasci-toolkit bash

# Now you're inside the container
cd /workspace
python scripts/validate_toolkit.py
```

#### **Option B: Docker Desktop GUI**
1. **Open Docker Desktop** and go to **Containers tab**
2. **Find your `datasci-toolkit` container** (it should be running/green)
3. **Click the container name** to open container details
4. **Click the "Terminal" tab** or "Exec" button
5. **You're now inside the container** - run your commands:
   ```bash
   cd /workspace
   python scripts/validate_toolkit.py
   ```

### Method 4: Quick Script Execution
```bash
# Run a script without entering the container
docker exec -it datasci-toolkit python /workspace/scripts/validate_toolkit.py
```

## 📁 File Organization and Storage

### Understanding the File Structure

```
C:\GitHub\data-science_toolkit\     # Your project folder
├── notebooks/                     # Jupyter notebooks
├── src/                          # Main toolkit code
├── scripts/                      # Utility scripts
├── docs/                        # Documentation
├── examples/                    # Code examples
└── D:\Data\                    # Your external drive storage
    ├── data/                   # Raw datasets
    ├── outputs/               # Generated reports, charts
    └── models/               # Saved ML models
```

### Working with Files

**Inside Jupyter Lab:**
- Upload files using the upload button
- Create new notebooks with "File" → "New" → "Notebook"
- Files you create are automatically saved

**From Windows Explorer:**
- Put raw data in `D:\Data\data\`
- Find outputs in `D:\Data\outputs\`
- Project files go in `C:\GitHub\data-science_toolkit\`

## 🛠️ Using the Toolkit Features

### 1. Data Profiling
```python
# In a Jupyter notebook
from data_science_toolkit.data.profiler import DataProfiler

profiler = DataProfiler()
df = pd.read_csv("data/my_data.csv")

# Quick summary
summary = profiler.quick_summary(df)
print(summary)

# Full HTML report
report = profiler.profile_dataframe(df, "My Dataset")
report.to_file("outputs/data_profile.html")
```

### 2. Synthetic Data Generation
```python
from data_science_toolkit.synthetic import SyntheticDataGenerator

generator = SyntheticDataGenerator()

# Generate e-commerce data
ecommerce_data = generator.generate_from_template(
    template="ecommerce",
    num_records=1000,
    config={"num_products": 50, "num_customers": 200}
)
```

**Available Templates:**
- `"ecommerce"` - Online store transactions
- `"financial"` - Banking/payment data
- `"healthcare"` - Patient records
- `"marketing"` - Campaign data
- `"iot"` - Sensor readings

### 3. Database Operations
```python
from data_science_toolkit.data.loader import DataLoader

loader = DataLoader()

# Save data to database
loader.save_to_database(df, "my_table")

# Load data from database
data = loader.load_from_database("SELECT * FROM my_table")
```

### 4. ML Model Management
```python
from data_science_toolkit.ml.models import ModelManager

manager = ModelManager()

# Train a model
model = manager.train_classifier(X_train, y_train, model_type="random_forest")

# Save model
manager.save_model(model, "my_classifier", version="1.0")
```

## 🔍 Monitoring and Management

You can monitor and manage your containers using either method:

### Checking Container Status

#### **Method A: Command Line**
```bash
# See all running containers
docker-compose ps

# View container logs
docker-compose logs datasci-toolkit

# Restart a specific service
docker-compose restart datasci-toolkit

# View real-time logs
docker-compose logs -f datasci-toolkit
```

#### **Method B: Docker Desktop GUI**
1. **Open Docker Desktop** → **Containers tab**
2. **View Status**: Green dot = running, Gray = stopped
3. **View Logs**: Click container name → "Logs" tab to see output
4. **Restart Container**: Click the restart button 🔄 next to any container
5. **Resource Usage**: See CPU, Memory, Network usage in real-time
6. **Port Mapping**: View which ports are exposed (8888, 3000, etc.)

### Container Management Options

#### **Individual Container Control (Docker Desktop)**
- **Start/Stop**: Use play ▶️ and stop ⏹️ buttons for each container
- **Restart**: Use restart 🔄 button to restart problematic containers  
- **Delete**: Use trash 🗑️ button (be careful - this removes the container)
- **View Files**: Browse container filesystem through "Files" tab
- **Monitor Resources**: Watch CPU/memory usage in real-time

#### **Bulk Operations (Command Line)**
```bash
# Stop all containers
docker-compose down

# Start all containers  
docker-compose up -d

# Restart all containers
docker-compose restart

# Rebuild and restart (after code changes)
docker-compose up -d --build

# View status of all services
docker-compose ps
```

### Database Management
- **Simple**: Use Supabase Studio at http://localhost:3000
- **Advanced**: Use PGAdmin at http://localhost:8081
  - Username: `admin@example.com`
  - Password: `admin123`

### File Storage Management (MinIO - S3-Compatible Blob Storage)

**What is MinIO?** Your own private cloud storage that runs locally:

- **S3-Compatible** - Same API as AWS S3, works with existing tools
- **Local Development** - No internet required, no cloud bills during development
- **Cloud-Native Patterns** - Learn real cloud storage without cloud complexity
- **Easy Migration** - Code works exactly the same with real AWS S3 later

**Access MinIO Console:**
- **URL**: http://localhost:9001
- **Username**: `minioadmin`
- **Password**: `minioadmin123`

**Storage Architecture:**
- **MinIO** → Large files, model artifacts, datasets (like AWS S3)
- **PostgreSQL** → Structured data, tables, relationships (like AWS RDS)  
- **Redis** → Cache, sessions (like AWS ElastiCache)
- **MLflow** → ML tracking, experiments (like AWS SageMaker)

**Code Example - Works with Local MinIO OR Real AWS S3:**
```python
import boto3

# Local development (MinIO)
s3 = boto3.client('s3', endpoint_url='http://localhost:9000',
                  aws_access_key_id='minioadmin',
                  aws_secret_access_key='minioadmin123')

# Production (Real AWS S3) - just change this:
# s3 = boto3.client('s3')  # Uses AWS credentials

# Same code works for both!
s3.upload_file('model.pkl', 'ml-models', 'trained/model_v1.pkl')
```

**💡 Migration Path:**
1. **Develop locally** with MinIO (free, fast, offline)
2. **Deploy to cloud** by changing endpoint URL
3. **Hybrid approach** - local development, cloud production

## 🧪 Testing Your Installation

Run the validation script to test everything:

```bash
# Method 1: From Jupyter terminal
python scripts/validate_toolkit.py

# Method 2: From command prompt
docker exec -it datasci-toolkit python /workspace/scripts/validate_toolkit.py
```

This tests:
- ✅ Data profiling capabilities
- ✅ All 5 synthetic data templates
- ✅ Database connectivity
- ✅ ML pipeline components
- ✅ File operations

## 🆘 Common Issues and Solutions

### "Container not found" or "Connection refused"

#### **Method A: Command Line**
```bash
# Check if containers are running
docker-compose ps

# Restart everything
docker-compose down
docker-compose up -d
```

#### **Method B: Docker Desktop GUI**
1. **Check Container Status**: Go to Containers tab - look for red indicators
2. **Restart Project**: Click stop ⏹️ then play ▶️ on the entire project
3. **View Error Logs**: Click on failing container → "Logs" tab to see errors

### "Module not found" errors in notebooks

#### **Command Line Solution:**
```bash
# Rebuild the container
docker-compose up -d --build
```

#### **Docker Desktop Solution:**
1. **Stop the toolkit container**
2. **Go to Images tab** → find `data-science_toolkit-datasci-toolkit`
3. **Delete the image** (this forces rebuild)
4. **Go back to Containers** → start the project (will rebuild automatically)

### Can't access http://localhost:8888

#### **Command Line Diagnosis:**
```bash
# Check if port is already in use
docker-compose ps
netstat -an | findstr 8888  # Windows
netstat -an | grep 8888     # Mac/Linux

# Restart specific container
docker-compose restart datasci-toolkit
```

#### **Docker Desktop Diagnosis:**
1. **Check Port Mapping**: Click container → "Inspect" → look for port mappings
2. **View Container Logs**: Look for Jupyter startup messages
3. **Restart Container**: Use restart 🔄 button

### Out of disk space

#### **Docker Desktop Cleanup:**
1. **Go to Settings** → **Resources** → **Advanced**
2. **Click "Clean / Purge data"**
3. **Remove unused images**: Images tab → select old images → Delete

#### **Command Line Cleanup:**
```bash
# Clean up old containers and images
docker system prune -a

# Remove specific old images
docker images
docker rmi [image_id]
```

### Database connection errors

#### **Quick Check (Docker Desktop):**
1. **Verify Supabase containers are green** (running)
2. **Check logs** for `datasci-supabase-db` container
3. **Restart database containers** if needed

#### **Command Line Check:**
```bash
# Ensure Supabase containers are running
docker-compose ps | grep supabase

# Restart database stack
docker-compose restart datasci-supabase-db datasci-supabase-studio
```

## 📚 Additional Resources

### Documentation Files
- `docs/synthetic-data-templates.md` - Detailed guide to creating custom data templates
- `docs/template-extension-guide.md` - Advanced template customization
- `examples/custom_synthetic_templates.py` - Working code examples
- `PLANNING.md` - Technical architecture overview

### Sample Notebooks
- `notebooks/01_data_profiling_example.ipynb` - Data quality assessment
- `notebooks/02_synthetic_data_demo.ipynb` - Generate realistic test data
- `notebooks/03_ml_pipeline_example.ipynb` - End-to-end ML workflow

### Getting Help
1. **Check the logs**: `docker-compose logs [service-name]`
2. **Run validation**: `python scripts/validate_toolkit.py`
3. **Review documentation** in the `docs/` folder
4. **Check example code** in the `examples/` folder

## 🎯 Quick Start Checklist

- [ ] Containers are running: `docker-compose ps`
- [ ] Jupyter Lab accessible: http://localhost:8888
- [ ] Database accessible: http://localhost:3000
- [ ] Validation passes: `python scripts/validate_toolkit.py`
- [ ] Example notebook runs: `notebooks/01_data_profiling_example.ipynb`

## ⚡ Docker Build Optimization & Caching

### **🚀 Fast Development Workflow**

Understanding Docker caching is crucial for efficient development:

#### **Daily Development Commands**
```bash
# ✅ FAST: Just restart containers (30 seconds)
docker-compose restart

# ✅ FAST: Rebuild only main container with cache (2-3 minutes)
docker-compose up -d --build datasci-toolkit

# ✅ FAST: Stop and start containers (keeps cache)
docker-compose down && docker-compose up -d
```

#### **Build Time Reference**
| Operation | First Time | With Cache |
|-----------|------------|------------|
| Initial build | 15-20 min | N/A |
| Code changes | 15-20 min | 1-2 min |
| Container restart | N/A | 30 seconds |
| After `docker system prune` | 15-20 min | ❌ |

### **🔧 Smart Container Management**

#### **✅ KEEP Build Cache (Recommended)**
```bash
# Safe cleanup - preserves precious build cache
docker-compose down
docker container prune -f

# Targeted cleanup when needed
docker image prune -f        # Remove unused images only
docker volume prune -f       # Remove unused volumes only
```

#### **❌ AVOID Cache-Destroying Commands**
```bash
# ⚠️ This deletes 3GB+ of cached ML libraries!
docker system prune -f       # ← Never use this!
docker system prune -a -f    # ← Definitely never use this!

# ⚠️ Also avoid unless absolutely necessary
docker-compose down -v       # Removes volumes
docker-compose build --no-cache  # Ignores cache
```

### **🔍 Understanding What Gets Cached**

**Heavy Layers (Cached After First Build)**
- System packages (gcc, g++) - ~74MB
- Python packages (PyTorch, CUDA) - ~3GB
- ML libraries (ChromaDB, MLflow) - ~500MB
- Data science stack (pandas, numpy) - ~200MB

**Light Layers (Rebuild When Changed)**
- Your source code - ~1MB
- Configuration files - <1MB
- Scripts and notebooks - <1MB

**💡 The Magic:** Docker caches the heavy layers and only rebuilds the light layers when you change code!

## 💡 Pro Tips

1. **Bookmark your URLs** - Save time accessing different components
2. **Use the validation script regularly** - Catch issues early
3. **Keep containers running during work** - Only shut down when finished
4. **Store large datasets on external drive** - Keeps main system fast
5. **Create notebook templates** - Standardize your workflow
6. **Use database for structured data** - Files for everything else
7. **Version your models** - MLflow tracks experiments automatically
8. **Never run `docker system prune -f`** - It deletes 20+ minutes of build cache!
9. **Use `docker-compose restart` for quick changes** - Fastest way to apply updates
10. **Monitor Docker disk usage** - `docker system df` shows cache size

Welcome to your personal data science laboratory! 🧪✨