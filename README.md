
# 🧰 Comprehensive Data Science Toolkit

A **containerized, production-ready data science platform** designed for data scientists, analysts, and ML engineers who need powerful tools for **data profiling, synthetic data generation, ML model management, and business scenario simulation**.

<div align="center">

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Docker](https://img.shields.io/badge/Docker-Enabled-blue)
![GPU](https://img.shields.io/badge/CUDA-Supported-green)
![License](https://img.shields.io/badge/License-MIT-green)

</div>

## 🎯 **What This Toolkit Solves**

Transform your data science workflow with enterprise-grade capabilities:

- 🔍 **Instant Dataset Understanding** - Profile any dataset in seconds with comprehensive quality assessments
- 🧬 **Synthetic Data Generation** - Create realistic synthetic data using state-of-the-art AI models (SDV, GANs)
- 📈 **Business Scenario Modeling** - Simulate growth scenarios with granular transaction-level detail
- 🤖 **ML Model Management** - Complete MLOps pipeline with model registry, training, and deployment
- 🗄️ **Enterprise Database Integration** - Full PostgreSQL stack with analytics schemas
- 🐳 **Zero-Setup Environment** - Complete containerized stack with GPU support

---

## ⚡ **Quick Start**

### 1️⃣ **Container Setup** (5 minutes)

**Choose your preferred method:**

#### **🎯 VS Code Dev Container (Recommended - Enhanced Model Storage)**
```bash
# Clone and setup
git clone <your-repo>
cd data-science-toolkit
cp .env.template .env

# Open in VS Code and click "Reopen in Container"
# Enhanced setup with persistent model storage:
# - First build: ~15 minutes (downloads 3GB+ ML packages)
# - Future rebuilds: 2-3 minutes (cached models persist!)
# - Models organized by type: models/ml/pytorch, models/nlp/transformers
# - HuggingFace cache preserved across rebuilds
# - Uses local workspace directories (no external drive setup required)
# - For external drive usage, use Docker Compose method instead
```

#### **⚡ Docker Compose (Command Line)**
```bash
# Clone and setup
git clone <your-repo>
cd data-science-toolkit
cp .env.template .env

# IMPORTANT: Configure data storage location first
# Edit .env and set DATA_DRIVE_PATH to your preferred directory
# Or run: python scripts/setup_external_drive.py /your/data/path

# Start all services (first build: 15-20 minutes)
docker-compose up -d --build

# IMPORTANT: Future rebuilds are much faster (2-3 minutes)
# Don't use 'docker system prune -f' - it deletes build cache!
```

#### **🖱️ Docker Desktop GUI**
```bash
# Setup files
git clone <your-repo>
cd data-science-toolkit
cp .env.template .env

# IMPORTANT: Configure data storage in .env first
# Set DATA_DRIVE_PATH to your preferred directory

# Then open Docker Desktop → Containers tab → Start your project
# First build: 15-20 minutes (downloads 3GB+ of ML libraries)
# Future builds: 2-3 minutes (uses cached layers)
```

📖 **For detailed setup instructions, see [SETUP_GUIDE.md](SETUP_GUIDE.md)**

### 2️⃣ **Validate Installation**
```bash
# Run validation suite
python scripts/validate_toolkit.py

# Test CLI
ds-toolkit init
ds-toolkit version
```

### 3️⃣ **Configure Data Storage (Docker Compose Only)**
```bash
# External drive setup only applies to Docker Compose method
# Dev Container uses local workspace directories by default

# OPTION A: Use the setup script (recommended)
python scripts/setup_external_drive.py /path/to/your/data/directory

# Examples:
python scripts/setup_external_drive.py D:/DataScience           # Windows D: drive
python scripts/setup_external_drive.py C:/Users/YourName/Data  # Windows home folder
python scripts/setup_external_drive.py /home/username/Data     # Linux home folder
python scripts/setup_external_drive.py /Users/username/Data    # Mac home folder

# OPTION B: Manually edit .env file
# Set DATA_DRIVE_PATH to your preferred location (use forward slashes)
# DATA_DRIVE_PATH=/your/preferred/path
```

### 4️⃣ **Try Examples**
```bash
# Start Jupyter Lab
jupyter lab --ip=0.0.0.0 --port=8888 --no-browser --allow-root

# Navigate to notebooks/ and run:
# - 01_data_profiling_example.ipynb
# - 02_synthetic_data_generation.ipynb
```

---

## 🏗️ **Architecture Overview**

```
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│   Data Layer    │  │   Models Layer  │  │  Synthetic Layer│
│                 │  │                 │  │                 │
│ • Data Profiling│  │ • Model Registry│  │ • SDV Generation│
│ • Quality Assess│  │ • Training Utils│  │ • Scenario Sim  │
│ • Multi-format  │  │ • Prediction API│  │ • Template Data │
│   Loading       │  │ • Experiment    │  │ • Growth Models │
│ • DB Integration│  │   Tracking      │  │ • Validation    │
└─────────────────┘  └─────────────────┘  └─────────────────┘
         │                      │                      │
         └──────────────────────┼──────────────────────┘
                                │
                    ┌─────────────────┐
                    │   Core Layer    │
                    │                 │
                    │ • Configuration │
                    │ • Database Mgmt │
                    │ • Logging       │
                    │ • CLI Tools     │
                    └─────────────────┘
```

---

## 🚀 **Core Capabilities**

### 📊 **Advanced Data Profiling**
- **Comprehensive Analysis**: Automated reports with `ydata-profiling` integration
- **Quality Scoring**: Multi-dimensional data quality assessment (completeness, consistency, validity, uniqueness)
- **Dataset Comparison**: Schema drift detection and compatibility analysis
- **Multi-format Support**: CSV, Excel, Parquet, JSON, SQL databases
- **Visual Reports**: Interactive HTML reports with distributions, correlations, and insights

```python
from data_science_toolkit.data.profiler import DataProfiler

profiler = DataProfiler()
profile = profiler.profile_file("data/your_dataset.csv")
profile.to_file("outputs/comprehensive_report.html")

# Get quality assessment
quality = profiler.data_quality_assessment(df)
print(f"Overall Quality Score: {quality['overall_score']:.2f}")
```

### 🧬 **Synthetic Data Generation**
- **5 Pre-Built Templates**: `ecommerce`, `financial`, `healthcare`, `marketing`, `iot` with realistic business logic
- **Custom Template Creation**: Extensible framework for domain-specific data generation
- **AI-Powered Learning**: SDV integration with CTGAN, TVAE, Gaussian Copula models
- **Business Scenario Simulation**: Growth modeling with transaction-level granularity
- **Quality Validation**: Automated synthetic data quality assessment
- **Privacy-Preserving**: Generate realistic data without exposing sensitive information

```python
from data_science_toolkit.synthetic.generator import SyntheticDataGenerator

# Template-based generation with configuration
generator = SyntheticDataGenerator()
ecommerce_data = generator.generate_from_template(
    template="ecommerce", 
    num_records=10000,
    config={
        "num_products": 50,
        "num_customers": 200,
        "seasonal_boost": True,
        "date_range": ("2023-01-01", "2024-01-01")
    }
)

# All available templates
templates = ["ecommerce", "financial", "healthcare", "marketing", "iot"]
for template in templates:
    data = generator.generate_from_template(template, num_records=1000)
    
# Learn from real data
synthetic_data = generator.fit_and_generate(
    real_data, model_type="ctgan", num_records=5000
)
```

📖 **For custom templates and advanced usage, see [docs/synthetic-data-templates.md](docs/synthetic-data-templates.md)**

### 📈 **Business Scenario Modeling**
- **Growth Simulation**: Model revenue growth with configurable parameters
- **Multi-Component Integration**: Revenue, customers, products, marketing scenarios
- **Granular Control**: Transaction-level data with realistic relationships
- **Validation Framework**: Ensure scenario realism and consistency
- **Constraint Handling**: Apply business rules and constraints

```python
from data_science_toolkit.synthetic.scenarios import ScenarioGenerator, GrowthScenario

scenario = GrowthScenario(
    scenario_name="Q1 Aggressive Growth",
    growth_rate_monthly=0.15,  # 15% monthly growth
    duration_months=6,
    growth_drivers=["increased_marketing", "new_product"],
    base_metrics={"daily_revenue": 50000, "daily_transactions": 500}
)

scenario_gen = ScenarioGenerator()
results = scenario_gen.create_integrated_scenario(scenario)
```

### 🤖 **ML Model Management**
- **Model Registry**: Version control and metadata tracking for all models
- **Training Framework**: Automated training with hyperparameter tuning (Grid, Random, Optuna)
- **Prediction API**: Batch and real-time prediction capabilities
- **Experiment Tracking**: Compare models and track performance metrics
- **MLflow Integration**: Industry-standard experiment tracking
- **Multi-Framework Support**: scikit-learn, PyTorch, TensorFlow

#### **🔬 Scikit-learn Integration**
**Complete integration with all sklearn models** - use any model that inherits from `BaseEstimator`:

```python
from data_science_toolkit.models.trainer import ModelTrainer
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.svm import SVC, SVR
from sklearn.neural_network import MLPClassifier
from sklearn.cluster import KMeans
from sklearn.tree import DecisionTreeClassifier

# Train any sklearn model with full tracking
trainer = ModelTrainer()
results = trainer.train_model(
    model=RandomForestClassifier(n_estimators=100),
    X=X_train, y=y_train,
    model_name="customer_churn_rf",
    cross_validation=True,        # Automatic sklearn CV
    auto_register=True           # Save to model registry
)

# Hyperparameter tuning with sklearn's GridSearchCV/RandomizedSearchCV
tuning_results = trainer.hyperparameter_tuning(
    model_class=RandomForestClassifier,
    param_grid={'n_estimators': [50, 100, 200], 'max_depth': [10, 20, None]},
    X=X_train, y=y_train,
    method='grid'  # or 'random' or 'optuna'
)

# Model comparison with multiple sklearn algorithms
models = {
    'random_forest': RandomForestClassifier(),
    'gradient_boosting': GradientBoostingClassifier(), 
    'logistic_regression': LogisticRegression(),
    'svm': SVC(probability=True)
}
comparison = trainer.compare_models(models, X_train, y_train)
```

**📍 Sklearn Components Location:**
- **Training & Tuning**: `src/data_science_toolkit/models/trainer.py` (lines 13-16, full sklearn metrics integration)
- **Model Registry**: `src/data_science_toolkit/models/registry.py` (automatic sklearn model detection & joblib serialization)
- **Evaluation**: `src/data_science_toolkit/models/evaluator.py` (all sklearn classification & regression metrics)
- **Examples**: `notebooks/03_ml_model_management.ipynb` (complete sklearn workflow demo)

**✅ Supported Sklearn Features:**
- **All Models**: Any `BaseEstimator` (classifiers, regressors, clusterers, transformers)
- **All Metrics**: Complete sklearn.metrics integration with automatic model type detection
- **Preprocessing**: StandardScaler, PCA, feature selection (integrate with sklearn pipelines)
- **Cross-Validation**: sklearn's `cross_val_score` with configurable folds and scoring
- **Hyperparameter Tuning**: `GridSearchCV`, `RandomizedSearchCV`, plus Optuna integration
- **Model Persistence**: Joblib serialization optimized for sklearn models

### 🗄️ **Enterprise Database Integration**
- **Local Supabase Stack**: Complete self-hosted Supabase with PostgreSQL, Auth, Storage, and Studio UI
- **11-Container Architecture**: Jupyter, Supabase (6 services), MLflow, MinIO, ChromaDB, Redis
- **Multi-Schema Architecture**: Separate schemas for analytics, synthetic data, models, experiments
- **Vector Database Support**: pgvector extension + ChromaDB for RAG and similarity search
- **API Gateway**: Kong-powered API routing with authentication and CORS
- **External Drive Support**: Persistent data storage on separate drives (D:/Data)
- **Automated Tracking**: All operations logged with full audit trail
- **Data Lineage**: Track data flow from source to model predictions

---

## 🛠️ **Technology Stack**

### **🔬 Data Science & ML**
- **Python 3.11** with comprehensive ML ecosystem
- **PyTorch** & **TensorFlow** with CUDA GPU support
- **scikit-learn**, **XGBoost**, **LightGBM**, **CatBoost**
- **SDV** (Synthetic Data Vault) for advanced synthetic data generation
- **ydata-profiling** for comprehensive data profiling
- **Optuna** for hyperparameter optimization

### **📊 Data & Analytics**
- **pandas**, **NumPy**, **SciPy** for data manipulation
- **matplotlib**, **seaborn**, **plotly** for visualization
- **DuckDB** for fast analytical queries
- **SQLAlchemy** for database ORM
- **Apache Arrow** for high-performance data processing

### **🏗️ Infrastructure**
- **Docker** containerization with **CUDA** support
- **Local Supabase**: Self-hosted PostgreSQL, Auth, Storage, Studio UI, Kong Gateway
- **Redis** for caching and job queues
- **MinIO** for S3-compatible object storage
- **MLflow** for experiment tracking
- **ChromaDB** for vector storage
- **Jupyter Lab** for interactive development

---

## 📁 **Project Structure**

```
data-science-toolkit/
├── 🐳 Container Setup
│   ├── .devcontainer/          # VS Code dev container config
│   ├── docker-compose.yml      # 11-service stack definition
│   ├── Dockerfile              # Main toolkit container
│   ├── .env.template          # Environment configuration template
│   └── supabase/              # Supabase configuration files
│
├── 🧠 Core Package
│   └── src/data_science_toolkit/
│       ├── core/               # Configuration, logging, database
│       ├── data/               # Profiling, loading, quality assessment
│       ├── synthetic/          # Synthetic data generation & scenarios
│       ├── models/             # ML model management & training
│       └── utils/              # General utilities
│
├── 📊 Usage Examples
│   ├── notebooks/              # Jupyter examples and tutorials
│   ├── scripts/                # Utility scripts and validation
│   └── examples/               # Code examples and template demos
│
├── 💾 Data & Outputs
│   ├── data/                   # Raw and processed datasets (local or external drive)
│   ├── outputs/                # Generated reports and results (local or external drive)  
│   ├── models/                 # Trained model artifacts (local or external drive)
│   └── sql/                    # Database schemas and migrations
│
└── 📚 Documentation
    ├── README.md               # This comprehensive guide
    ├── SETUP_GUIDE.md          # Detailed setup instructions  
    ├── USER_GUIDE.md           # Daily usage and management
    ├── PLANNING.md             # Project architecture and goals
    └── docs/                   # Template guides and API docs
        ├── synthetic-data-templates.md      # Template usage guide
        └── template-extension-guide.md     # Custom template development
```

---

## 🌐 **Service Stack**

After starting your toolkit (any method), access these services:

| Service | URL | Purpose | Container Count |
|---------|-----|---------|----------------|
| **Jupyter Lab** | http://localhost:8888 | Interactive development & main workspace | 1 |
| **Supabase Studio** | http://localhost:3000 | Database management interface | 6 services |
| **MLflow Tracking** | http://localhost:5001 | ML experiment tracking | 1 |
| **PGAdmin** | http://localhost:8081 | Advanced database administration | 1 |
| **MinIO Console** | http://localhost:9001 | S3-compatible file storage | 1 |
| **ChromaDB** | http://localhost:8020 | Vector database for embeddings | 1 |
| **Redis** | localhost:6379 | Caching and job queues | 1 |

**Total: 11 containers** working together to provide enterprise-grade data science capabilities.

### **🚀 Container Management**

**3 Ways to Start/Stop:**
1. **VS Code Dev Container**: `Reopen in Container` → automatic management
2. **Docker Desktop**: Visual start/stop buttons in Containers tab
3. **Command Line**: `docker-compose up -d` / `docker-compose down`

📖 **For detailed management instructions, see [USER_GUIDE.md](USER_GUIDE.md)**

---

## 💡 **Use Cases & Applications**

### 🏢 **Enterprise Data Teams**
- **Data Quality Monitoring**: Automated profiling and quality scoring for data pipelines
- **Synthetic Data for Testing**: Generate realistic test data for development and QA
- **Model Governance**: Centralized model registry with version control and audit trails

### 🔬 **Research & Development**
- **Hypothesis Testing**: Experiment tracking for systematic research
- **Scenario Planning**: Business growth modeling and impact analysis  
- **Privacy-Preserving Analytics**: Synthetic data for sensitive dataset analysis

### 🎓 **Education & Training**
- **Comprehensive Examples**: Ready-to-use notebooks demonstrating best practices
- **Hands-on Learning**: Complete MLOps pipeline for practical experience
- **Reproducible Results**: Containerized environment ensures consistency

### 🚀 **Startups & SMBs**
- **Rapid Prototyping**: Quick dataset understanding and model development
- **Cost-Effective MLOps**: Enterprise-grade capabilities without enterprise costs
- **Scalable Architecture**: Grow from prototype to production seamlessly

---

## 🎯 **Getting Results Fast**

### **5-Minute Data Understanding**
```python
# Profile any dataset instantly
profiler = DataProfiler()
report = profiler.profile_file("mystery_dataset.csv")
quality = profiler.data_quality_assessment(df)

# Get immediate insights
print(f"Quality Score: {quality['overall_score']:.2f}")
print(f"Missing Data: {quality['completeness']['missing_percentage']:.1f}%")
```

### **10-Minute Synthetic Data**
```python
# Generate domain-specific synthetic data
generator = SyntheticDataGenerator()

# Choose from 5 pre-built templates
templates = ["ecommerce", "financial", "healthcare", "marketing", "iot"]
financial_data = generator.generate_from_template("financial", num_records=50000)

# Customize with configuration
ecommerce_data = generator.generate_from_template(
    template="ecommerce",
    num_records=10000,
    config={
        "seasonal_boost": True,
        "num_products": 100,
        "return_rate": 0.05
    }
)

# Or learn from your real data
learned_data = generator.fit_and_generate(your_data, model_type="ctgan")
```

### **15-Minute ML Pipeline**
```python
# Complete ML pipeline with tracking
trainer = ModelTrainer()
results = trainer.train_model(
    model=XGBClassifier(),
    X=X_train, y=y_train,
    model_name="customer_prediction",
    cross_validation=True,
    auto_register=True
)

# Model is automatically registered and ready for prediction
predictor = ModelPredictor()
predictions = predictor.predict(results['model_id'], new_customer_data)
```

---

## 🔧 **Advanced Configuration**

### **Environment Variables**
```bash
# External Drive (Optional)
DATA_DRIVE_PATH=D:/DataScience  # Windows example

# Local Supabase
SUPABASE_URL=http://localhost:8000
SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
DATABASE_URL=postgresql://supabase_admin:your_supabase_password@localhost:5432/postgres

# ML Services  
MLFLOW_TRACKING_URI=http://localhost:5001
OPENAI_API_KEY=your_key_here
HUGGINGFACE_API_KEY=your_key_here

# Storage
MINIO_ENDPOINT=http://localhost:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin123
```

### **GPU Configuration**
```yaml
# docker-compose.yml - GPU support enabled
services:
  datasci-toolkit:
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]
```

---

## 🔧 **Troubleshooting**

### **Jupyter Lab Not Accessible (localhost:8888)**
```bash
# Check if Jupyter is running
ps aux | grep jupyter

# Check port 8888
netstat -tlnp | grep 8888

# Manual start with custom token
jupyter lab --ip=0.0.0.0 --port=8888 --no-browser --allow-root --token=your-custom-token

# Then access: http://localhost:8888?token=your-custom-token
```

### **Container Build Issues**
```bash
# Clean rebuild
docker-compose down -v
docker system prune -f
docker-compose build --no-cache
```

### **Import Errors**
```bash
# Inside container, install in development mode
pip install -e .

# Or reinstall requirements
pip install -r requirements-core.txt
```

---

## 🤝 **Contributing**

This toolkit is designed for **extensibility** and **community contributions**:

1. **Fork the repository**
2. **Create feature branch**: `git checkout -b feature/amazing-feature`
3. **Add your capabilities** following the modular architecture
4. **Include tests** using the validation framework
5. **Update documentation** with usage examples
6. **Submit pull request** with detailed description

### **Areas for Contribution**
- 📊 **New data profiling metrics and visualizations**
- 🧬 **Additional synthetic data templates and models**
- 🤖 **ML framework integrations (JAX, Hugging Face, etc.)**
- 🔌 **Database connectors and data sources**
- 📈 **Business scenario templates for different industries**

---

## ⚡ **Docker Build Optimization**

### **🚀 Fast Development Workflow**

**First Time Setup** (15-20 minutes)
```bash
# Downloads 3GB+ of ML libraries (PyTorch, CUDA, etc.)
docker-compose up -d --build
```

**Daily Development** (2-3 minutes)
```bash
# Only restart containers - no rebuild needed
docker-compose restart

# For code changes - fast rebuild using cache
docker-compose up -d --build datasci-toolkit
```

### **🔧 Docker Cache Management**

**✅ KEEP Build Cache (Fast Rebuilds)**
```bash
# Safe cleanup - keeps build cache
docker-compose down
docker container prune -f

# Restart specific containers
docker-compose restart datasci-toolkit
```

**❌ AVOID Full Cache Purge (Slow Rebuilds)**
```bash
# This deletes build cache and forces 15+ minute rebuilds!
docker system prune -f    # ← Don't use this!

# Instead use targeted cleanup:
docker container prune -f  # Remove unused containers only
docker image prune -f      # Remove unused images only
```

### **📊 Build Time Comparison**
| Operation | First Time | With Cache |
|-----------|------------|------------|
| Fresh build | 15-20 min | 2-3 min |
| Code changes | 15-20 min | 1-2 min |  
| Package updates | 15-20 min | 3-5 min |
| Container restart | N/A | 30 seconds |

**💡 Pro Tip:** The toolkit downloads PyTorch (~888MB), ChromaDB, MLflow, and 50+ data science packages. Docker caches these in layers, so future builds only rebuild what changed!

---

## 📞 **Support & Community**

- 📖 **Documentation**: Comprehensive guides and API references
- 💬 **GitHub Issues**: Bug reports and feature requests
- 🎓 **Example Notebooks**: Step-by-step tutorials and use cases
- 🛠️ **Validation Suite**: Automated testing of all capabilities

---

## 🏆 **Why Choose This Toolkit**

### **🚀 Production-Ready**
- **Enterprise-grade architecture** with proper schema design
- **Comprehensive testing** and validation frameworks
- **Docker containerization** for consistent deployments
- **GPU acceleration** for large-scale ML workloads

### **🔬 Research-Friendly** 
- **Experiment tracking** with MLflow integration
- **Reproducible environments** with version-controlled containers
- **Extensible architecture** for custom research needs
- **Academic-friendly licensing** (MIT)

### **📈 Business-Focused**
- **Scenario modeling** for business impact analysis
- **Data quality monitoring** for operational excellence
- **Synthetic data generation** for privacy compliance
- **Cost-effective MLOps** for resource optimization

---

<div align="center">

**Ready to transform your data science workflow?**

⭐ **Star this repo** if it helps your projects!

🚀 **Get started now**: [SETUP_GUIDE.md](SETUP_GUIDE.md)

📖 **Daily usage**: [USER_GUIDE.md](USER_GUIDE.md)

🧬 **Custom templates**: [docs/synthetic-data-templates.md](docs/synthetic-data-templates.md)

🎯 **See it in action** with our [example notebooks](notebooks/)

</div>

---

*Built with ❤️ for the data science community. From rapid prototyping to production deployment, this toolkit has everything you need to turn data into insights and insights into impact.*

