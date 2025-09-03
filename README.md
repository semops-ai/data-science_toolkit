
# 🧰 Data Profiling & Lineage Dev Container

This development environment is designed for data consultants, analysts, and engineers who need to quickly explore unfamiliar datasets, perform schema inference, and trace lineage across client databases.

---

## 📦 Included Tools

| Tool | Purpose |
|------|---------|
| Python 3.11 | Base language |
| pandas | Data manipulation and profiling |
| SQLAlchemy | Database connections |
| psycopg2-binary | PostgreSQL driver |
| ydata-profiling | Automated data profiling reports |
| DuckDB | Lightweight local SQL engine |
| Jupyter | Notebooks for exploration |
| sqlparse | Parse SQL to infer lineage and dependencies |

---

## 🚀 Getting Started

### 1. Requirements

- Docker
- VS Code
- [Dev Containers Extension](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers)

### 2. Using the Dev Container

1. Open this folder in VS Code.
2. Run **“Reopen in Container”** when prompted.
3. VS Code will build the container and install all dependencies.

---

## 🧪 Scripts

### sample_profiling.py

Basic script to profile a table from a PostgreSQL database.

```python
from sqlalchemy import create_engine
engine = create_engine("postgresql+psycopg2://user:pass@host:5432/dbname")
```

Edit the connection string and run:

```bash
python sample_profiling.py
```

---

### starter_notebook.ipynb

Use this Jupyter notebook for quick exploration of table metadata and custom profiling.

To start Jupyter:

```bash
jupyter notebook --ip=0.0.0.0 --allow-root --NotebookApp.token=''
```

---

### sql_parse_demo.py

Simple example that parses a SQL script and prints each token using `sqlparse`.

---

## 🔐 Tips for Consulting Use

- Add a `.env` file for secrets and credentials (not included here)
- Use `ydata-profiling` to generate full HTML reports for clients
- Use `duckdb` for offline CSV or parquet profiling

---

## 📁 File Structure

```
├── Dockerfile
├── requirements.txt
├── sample_profiling.py
├── starter_notebook.ipynb
├── sql_parse_demo.py
└── .devcontainer/
    └── devcontainer.json
```

---

## 🧳 Portable Use

This repo works across:
- Postgres / Supabase
- Snowflake (if driver added)
- MS Fabric / Synapse (if JDBC used externally)
- Local CSVs or DuckDB exports

---

## 🤝 Contributions

Made for flexible, system-agnostic data understanding. Feedback and enhancements welcome!

