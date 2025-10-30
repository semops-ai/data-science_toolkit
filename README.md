
# 🧰 Data Science Toolkit

A modular, Docker Compose-based development environment for data scientists, analysts, and engineers. This toolkit provides isolated services for data processing, analysis, profiling, machine learning, and more - all connected through a Docker network.

---

## 🏗️ Architecture

The toolkit uses **Docker Compose** to orchestrate multiple specialized services:

```
┌─────────────────────────────────────────────────────────┐
│                     Docker Network                       │
├───────────┬────────────┬───────────┬──────────┬────────┤
│ Base      │ Synthetic  │ Data      │ SQL      │ ML     │
│ Python    │ Data       │ Profiling │ Tools    │ Tools  │
├───────────┼────────────┼───────────┼──────────┼────────┤
│ Jupyter   │ DuckDB     │ API       │ Postgres │ ...    │
└───────────┴────────────┴───────────┴──────────┴────────┘
```

## 📦 Available Services

| Service | Purpose | Key Packages |
|---------|---------|--------------|
| **base-python** | Core Python environment | pandas, numpy, scipy, matplotlib |
| **synthetic-data** | Generate test/synthetic data | faker, sdv, mimesis |
| **data-profiling** | Automated data analysis | ydata-profiling, great-expectations, sweetviz |
| **sql-tools** | Database operations | sqlalchemy, psycopg2, dbt-core, alembic |
| **jupyter** | Interactive notebooks | jupyter, jupyterlab, plotly |
| **ml-tools** | Machine learning | scikit-learn, xgboost, tensorflow, pytorch |
| **duckdb** | Analytical database | duckdb, pyarrow |
| **api** | REST API service | fastapi, uvicorn, pydantic |
| **postgres** | PostgreSQL database | PostgreSQL 15 |

---

## 🚀 Getting Started

### Prerequisites

- Docker & Docker Compose
- VS Code with [Dev Containers Extension](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers)

### Quick Start

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd data-science_toolkit
   ```

2. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

3. **Start services with Docker Compose**
   ```bash
   # Start all services
   docker-compose up -d

   # Or start specific services only
   docker-compose up -d jupyter postgres base-python
   ```

4. **Using with VS Code Dev Container**
   - Open folder in VS Code
   - When prompted, click "Reopen in Container"
   - VS Code will connect to the Jupyter service by default

### Selective Service Usage

You can easily enable/disable services by:

1. **Using Docker Compose profiles** (recommended)
   ```bash
   # Start only essential services
   docker-compose --profile minimal up -d
   
   # Start ML-related services
   docker-compose --profile ml up -d
   ```

2. **Commenting out services** in `docker-compose.yml`
   ```yaml
   # synthetic-data:
   #   build: ...
   ```

3. **Using override file**
   ```bash
   cp docker-compose.override.yml.example docker-compose.override.yml
   # Edit override file to customize services
   ```

4. **Modifying `.devcontainer/devcontainer.json`**
   ```json
   "runServices": [
     "jupyter",
     "postgres"
     // Add/remove services as needed
   ]
   ```



---

## 📁 Project Structure

```
data-science_toolkit/
├── docker-compose.yml          # Main orchestration file
├── .devcontainer/             
│   └── devcontainer.json      # VS Code dev container config
├── services/                  # Individual service definitions
│   ├── base-python/
│   ├── synthetic-data/
│   ├── data-profiling/
│   ├── sql-tools/
│   ├── jupyter/
│   ├── ml-tools/
│   ├── duckdb/
│   └── api/
├── workspace/                 # Shared workspace for all services
├── notebooks/                 # Jupyter notebooks
├── data/                     # Data files (gitignored)
├── reports/                  # Generated reports (gitignored)
├── models/                   # Saved ML models (gitignored)
└── init-scripts/             # Database initialization scripts
```

---

## 🔧 Configuration

### Docker Volumes

This toolkit uses Docker volumes for persistent storage instead of local directories, providing better isolation and portability:

| Volume Name | Purpose | Used By |
|-------------|---------|---------|
| `ds-workspace` | Shared workspace files | All services |
| `ds-shared-data` | Shared data files | All services |
| `ds-notebooks` | Jupyter notebooks | Jupyter |
| `ds-reports` | Generated reports | Data-profiling |
| `ds-models` | ML models | ML-tools |
| `ds-postgres` | PostgreSQL data | Postgres |
| `ds-ml-cache` | ML model cache | ML-tools |

### Environment Variables

Copy `.env.example` to `.env` and configure (optional - defaults work out of box):

```bash
# Database
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your-secure-password
POSTGRES_DB=datatools

# Jupyter
JUPYTER_TOKEN=your-secure-token

# External connections (optional)
# SNOWFLAKE_ACCOUNT=...
# AWS_ACCESS_KEY_ID=...
```

### Service Access

| Service | Port | URL |
|---------|------|-----|
| Jupyter | 8888 | http://localhost:8888 |
| API | 8000 | http://localhost:8000 |
| PostgreSQL | 5432 | postgresql://localhost:5432 |

---

## 🧪 Example Usage

### 1. Data Profiling

```python
# Connect to any service and profile data
docker-compose exec data-profiling python -c "
import pandas as pd
from ydata_profiling import ProfileReport

df = pd.read_csv('/data/sample.csv')
profile = ProfileReport(df, title='Data Profile')
profile.to_file('/reports/profile.html')
"
```

### 2. Synthetic Data Generation

```python
# Generate test data
docker-compose exec synthetic-data python -c "
from faker import Faker
import pandas as pd

fake = Faker()
data = [{
    'name': fake.name(),
    'email': fake.email(),
    'date': fake.date_between('-1y', 'today')
} for _ in range(1000)]

df = pd.DataFrame(data)
df.to_csv('/data/synthetic.csv', index=False)
"
```

### 3. Using Jupyter

Access Jupyter at http://localhost:8888 with your configured token.

### 4. Database Operations

```bash
# Connect to PostgreSQL
docker-compose exec sql-tools psql -U postgres -h postgres -d datatools

# Use DuckDB
docker-compose exec duckdb python -c "
import duckdb
conn = duckdb.connect('/duckdb/analysis.db')
conn.execute('CREATE TABLE test AS SELECT * FROM read_csv_auto(\'/data/*.csv\')')
"
```

---

## 🔐 Security Best Practices

- Never commit `.env` files
- Use strong passwords for database services
- Configure JUPYTER_TOKEN for production use
- Review firewall rules for exposed ports
- Use Docker secrets for sensitive data in production

---

## 🧩 Extending the Toolkit

### Adding New Services

1. Create a new service directory:
   ```bash
   mkdir services/new-service
   ```

2. Add Dockerfile:
   ```dockerfile
   FROM python:3.11-slim
   # Your configuration
   ```

3. Add to `docker-compose.yml`:
   ```yaml
   new-service:
     build: ./services/new-service
     # Service configuration
   ```

### Adding Python Packages

Edit the relevant service's Dockerfile and rebuild:
```bash
docker-compose build <service-name>
```

---

## 🛠️ Management Scripts

### Update Script (`update.sh`)

Keep your toolkit up-to-date with the update script:

```bash
# Update everything
./update.sh all

# Update only Python libraries
./update.sh libs

# Update ML models
./update.sh models

# Rebuild Docker images
./update.sh images

# Force rebuild without cache
./update.sh images force
```

### Volume Manager (`volume-manager.sh`)

Manage Docker volumes with the volume manager:

```bash
# List all volumes and sizes
./volume-manager.sh list

# Backup all volumes
./volume-manager.sh backup all

# Backup specific volume
./volume-manager.sh backup ds-notebooks

# Restore from backup
./volume-manager.sh restore ds-notebooks

# Export volume to tar file
./volume-manager.sh export ds-models

# Copy volume
./volume-manager.sh copy ds-workspace ds-workspace-backup

# Reset volume (delete all data)
./volume-manager.sh reset ds-shared-data
```

---

## 🚧 Troubleshooting

### Common Issues

1. **Port conflicts**: Change port mappings in `docker-compose.yml`
2. **Memory issues**: Adjust Docker resource limits
3. **Volume permissions**: Use volume-manager.sh to reset volumes
4. **Build failures**: Clear Docker cache with `docker-compose build --no-cache`
5. **Data persistence**: Data is stored in Docker volumes, not local directories

### Useful Commands

```bash
# View logs
docker-compose logs -f <service-name>

# Restart a service
docker-compose restart <service-name>

# Execute command in service
docker-compose exec <service-name> <command>

# Access data in volumes
docker run --rm -v ds-workspace:/data alpine ls -la /data

# Clean up everything (WARNING: deletes all data)
docker-compose down -v
```

---

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

---

## 📄 License

This project is designed for flexible, system-agnostic data understanding. Use it freely for your data science projects!

