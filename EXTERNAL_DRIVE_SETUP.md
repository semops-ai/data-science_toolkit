# 📀 External Drive Setup Guide

This guide explains how to configure the Data Science Toolkit to use a separate drive for storing data, models, and outputs.

## 🎯 Quick Setup

### Option 1: Automated Setup (Recommended)
```bash
# Run the setup script with your drive path
python scripts/setup_external_drive.py D:/DataScience  # Windows
python scripts/setup_external_drive.py /mnt/data-drive/DataScience  # Linux/Mac
```

### Option 2: Manual Setup
1. **Copy environment template**:
   ```bash
   cp .env.template .env
   ```

2. **Edit `.env` file** and set your drive path:
   ```bash
   # Windows example
   DATA_DRIVE_PATH=D:/DataScience
   
   # Linux/Mac example  
   DATA_DRIVE_PATH=/mnt/data-drive/DataScience
   ```

3. **Create directories on your external drive**:
   ```
   your-drive/
   ├── data/
   │   ├── raw/
   │   ├── processed/
   │   ├── external/
   │   └── synthetic/
   ├── models/
   │   ├── trained/
   │   ├── experiments/
   │   └── artifacts/
   └── outputs/
       ├── reports/
       ├── visualizations/
       └── exports/
   ```

## 🐳 Docker Volume Mapping

The docker-compose.yml automatically uses your external drive when `DATA_DRIVE_PATH` is set:

```yaml
volumes:
  - ${DATA_DRIVE_PATH:-./data}:/workspace/data      # Your drive/data → container/workspace/data
  - ${DATA_DRIVE_PATH:-./outputs}:/workspace/outputs # Your drive/outputs → container/workspace/outputs  
  - ${DATA_DRIVE_PATH:-./models}:/workspace/models   # Your drive/models → container/workspace/models
```

## 🚀 Start Services

After configuration, start the toolkit:
```bash
docker-compose up -d
```

All data, models, and outputs will be stored on your external drive while remaining accessible to the containerized applications.

## 🔍 Verification

Check that your external drive is being used:
```bash
# Inside the container
docker-compose exec datasci-toolkit ls -la /workspace/
```

You should see your external drive directories mounted at:
- `/workspace/data`
- `/workspace/models` 
- `/workspace/outputs`

## 📊 Benefits

- **Persistent Storage**: Data survives container rebuilds
- **Large Capacity**: Use high-capacity external drives
- **Performance**: Dedicated drive for data-intensive operations
- **Backup**: Easy to backup your entire data science workspace
- **Portability**: Move datasets between machines easily

## ⚠️ Important Notes

- Ensure your external drive has sufficient space (recommended: 100GB+ for ML models)
- External drive should remain mounted while containers are running
- On Windows, use forward slashes in paths (e.g., `D:/DataScience`)
- Permissions: Ensure Docker has access to your external drive path