# Enhanced Model Storage Strategy

This document explains the enhanced model storage approach inspired by the ComfyUI template project, designed to optimize Docker builds and prevent re-downloading large ML models.

## 🔑 Key Strategy: Separate Model Storage

Instead of storing models inside the container, we use **bind mounts** to keep models on the host filesystem. This provides several benefits:

- ✅ **Models persist across container rebuilds**
- ✅ **No re-downloading during Docker rebuilds**  
- ✅ **Organized by ML framework/type**
- ✅ **Cache directories are preserved**
- ✅ **Fast container startup**

## 📁 Directory Structure

```
C:\GitHub\data-science_toolkit\
├── models/
│   ├── ml/
│   │   ├── sklearn/          # Scikit-learn models
│   │   ├── pytorch/          # PyTorch models (.pt, .pth)
│   │   ├── tensorflow/       # TensorFlow models (.h5, .pb)
│   │   ├── huggingface/      # HuggingFace models
│   │   ├── onnx/            # ONNX models (.onnx)
│   │   └── xgboost/         # XGBoost models
│   ├── nlp/
│   │   ├── transformers/     # Transformer models
│   │   └── embeddings/       # Word/sentence embeddings
│   └── computer-vision/
│       └── checkpoints/      # CV model checkpoints
├── .cache/
│   ├── huggingface/         # HuggingFace cache
│   ├── transformers/        # Transformers cache
│   └── datasets/            # Dataset cache
└── .devcontainer/
    ├── devcontainer.enhanced.json  # Enhanced dev container config
    ├── Dockerfile              # Standalone container setup
    └── post-create.sh          # Setup script
```

## 🚀 Usage Options

### Option 1: VS Code Dev Container (Recommended)

1. **Rename the enhanced config**:
   ```bash
   cd C:\GitHub\data-science_toolkit\.devcontainer
   mv devcontainer.json devcontainer.compose.json
   mv devcontainer.enhanced.json devcontainer.json
   ```

2. **Open in VS Code**:
   - Install "Dev Containers" extension
   - Open project folder 
   - Click "Reopen in Container" when prompted
   - VS Code automatically:
     - Builds the container with model storage
     - Mounts all model directories
     - Sets up cache directories
     - Runs validation

3. **Access Jupyter**: http://localhost:8888

### Option 2: Manual Docker Build

```bash
cd C:\GitHub\data-science_toolkit\.devcontainer

# Build the container
docker build -t datasci-toolkit-enhanced .

# Run with bind mounts
docker run -d \
  --name datasci-enhanced \
  -p 8888:8888 \
  -v "$(pwd)/../models/ml/sklearn:/workspace/models/ml/sklearn" \
  -v "$(pwd)/../models/ml/pytorch:/workspace/models/ml/pytorch" \
  -v "$(pwd)/../models/ml/tensorflow:/workspace/models/ml/tensorflow" \
  -v "$(pwd)/../models/ml/huggingface:/workspace/models/ml/huggingface" \
  -v "$(pwd)/../models/nlp/transformers:/workspace/models/nlp/transformers" \
  -v "$(pwd)/../.cache/huggingface:/workspace/.cache/huggingface" \
  -v "$(pwd)/../.cache/transformers:/workspace/.cache/transformers" \
  -v "D:/Data/data:/workspace/data" \
  -v "D:/Data/outputs:/workspace/outputs" \
  datasci-toolkit-enhanced
```

## 🔧 Environment Variables

The following environment variables are automatically set:

```bash
# Cache locations
TRANSFORMERS_CACHE=/workspace/.cache/transformers
HF_CACHE_HOME=/workspace/.cache/huggingface
HF_DATASETS_CACHE=/workspace/.cache/datasets
HUGGINGFACE_HUB_CACHE=/workspace/.cache/huggingface

# Model paths  
SKLEARN_MODEL_PATH=/workspace/models/ml/sklearn
PYTORCH_MODEL_PATH=/workspace/models/ml/pytorch
TENSORFLOW_MODEL_PATH=/workspace/models/ml/tensorflow
HUGGINGFACE_MODEL_PATH=/workspace/models/ml/huggingface
```

## 💡 Usage in Code

### Saving Models

```python
import os
import joblib
import torch

# Scikit-learn models
from sklearn.ensemble import RandomForestClassifier
model = RandomForestClassifier()
# ... train model ...
joblib.dump(model, os.path.join(os.getenv('SKLEARN_MODEL_PATH', '/workspace/models/ml/sklearn'), 'my_model.pkl'))

# PyTorch models
model = torch.nn.Linear(10, 1)
# ... train model ...
torch.save(model.state_dict(), os.path.join(os.getenv('PYTORCH_MODEL_PATH', '/workspace/models/ml/pytorch'), 'my_model.pt'))

# HuggingFace models (automatically use cache)
from transformers import AutoModel, AutoTokenizer
model = AutoModel.from_pretrained('bert-base-uncased')  # Uses HF_CACHE_HOME
tokenizer = AutoTokenizer.from_pretrained('bert-base-uncased')
```

### Loading Models

```python
# Models are automatically loaded from the correct paths
model = joblib.load('/workspace/models/ml/sklearn/my_model.pkl')
model = torch.load('/workspace/models/ml/pytorch/my_model.pt')
```

## 🔄 Comparison with ComfyUI Template

| ComfyUI Strategy | Data Science Adaptation |
|------------------|-------------------------|
| `models/image/checkpoints` | `models/ml/pytorch` |
| `models/image/loras` | `models/ml/sklearn` |
| `models/image/vae` | `models/ml/tensorflow` |
| `models/gguf` | `models/nlp/transformers` |
| `.cache` | `.cache/{huggingface,transformers,datasets}` |

## ⚡ Performance Benefits

| Scenario | Without Model Storage | With Enhanced Storage |
|----------|----------------------|----------------------|
| **First build** | 15-20 min | 15-20 min |
| **Rebuild after code changes** | 15-20 min | 2-3 min |
| **Model downloads** | Every rebuild | Once ever |
| **HuggingFace models** | Re-download | Cached permanently |
| **Trained models** | Lost on rebuild | Persistent |

## 🛠️ Switching Between Configurations

### To use Enhanced Model Storage:
```bash
cd .devcontainer
mv devcontainer.json devcontainer.compose.json
mv devcontainer.enhanced.json devcontainer.json
```

### To revert to Docker Compose:
```bash  
cd .devcontainer
mv devcontainer.json devcontainer.enhanced.json
mv devcontainer.compose.json devcontainer.json
```

## 📋 Best Practices

1. **Large Models**: Store in appropriate `/models/` subdirectory
2. **Cache Usage**: Let libraries use default cache paths (automatically configured)
3. **Git Ignore**: Models and cache are excluded from git by default
4. **Organization**: Use subdirectories within each model type for better organization
5. **Backup**: Consider backing up your `models/` directory for important trained models

## 🆘 Troubleshooting

### Models not found:
- Check bind mounts are working: `ls -la /workspace/models/`
- Verify directories exist on host: `ls -la C:\GitHub\data-science_toolkit\models\`

### Cache not working:
- Check environment variables: `echo $TRANSFORMERS_CACHE`
- Verify cache directories: `ls -la /workspace/.cache/`

### Performance issues:
- Ensure you're using the enhanced configuration
- Check that models aren't being re-downloaded (watch network usage)

This enhanced approach ensures your data science work is both efficient and persistent! 🎉