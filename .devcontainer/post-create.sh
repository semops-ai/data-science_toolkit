#!/bin/bash
set -e

echo "🚀 Starting Data Science Toolkit Post-Create Setup..."

# Set environment variables to use our model cache directories
export TRANSFORMERS_CACHE=/workspace/.cache/transformers
export HF_CACHE_HOME=/workspace/.cache/huggingface  
export HF_DATASETS_CACHE=/workspace/.cache/datasets

# Create necessary directories if they don't exist
mkdir -p /workspace/models/ml/{sklearn,pytorch,tensorflow,huggingface,onnx,xgboost}
mkdir -p /workspace/models/nlp/{transformers,embeddings}
mkdir -p /workspace/models/computer-vision/checkpoints
mkdir -p /workspace/.cache/{huggingface,transformers,datasets}

# Create .gitignore for cache and models to avoid committing large files
echo "Creating .gitignore entries for model storage..."
cat >> /workspace/.gitignore << EOF
# Model Storage (locally mounted)
models/
.cache/
*.model
*.pkl
*.pt
*.pth
*.ckpt
*.safetensors
*.bin
*.h5
*.pb
*.onnx
EOF

# Set up Python environment variables for cache locations
echo "Setting up Python cache environment..."
cat >> /workspace/.env << EOF
# Model and Cache Storage
TRANSFORMERS_CACHE=/workspace/.cache/transformers
HF_CACHE_HOME=/workspace/.cache/huggingface
HF_DATASETS_CACHE=/workspace/.cache/datasets
HUGGINGFACE_HUB_CACHE=/workspace/.cache/huggingface

# ML Model Paths
SKLEARN_MODEL_PATH=/workspace/models/ml/sklearn
PYTORCH_MODEL_PATH=/workspace/models/ml/pytorch
TENSORFLOW_MODEL_PATH=/workspace/models/ml/tensorflow
HUGGINGFACE_MODEL_PATH=/workspace/models/ml/huggingface
ONNX_MODEL_PATH=/workspace/models/ml/onnx
XGBOOST_MODEL_PATH=/workspace/models/ml/xgboost
EOF

echo "📦 Installing data science toolkit in development mode..."
if [ -f "/workspace/pyproject.toml" ]; then
    pip install -e /workspace/
    echo "✅ Toolkit installed successfully"
else
    echo "⚠️ No pyproject.toml found - skipping toolkit installation"
fi

echo "🧪 Running validation to test all components..."
if [ -f "/workspace/scripts/validate_toolkit.py" ]; then
    python /workspace/scripts/validate_toolkit.py
else
    echo "⚠️ Validation script not found - skipping validation"
fi

echo "🎉 Data Science Toolkit setup complete!"
echo ""
echo "🔗 Access your services at:"
echo "   - Jupyter Lab: http://localhost:8888"
echo ""
echo "📁 Model storage organized by type:"
echo "   - ML Models: /workspace/models/ml/"
echo "   - NLP Models: /workspace/models/nlp/"
echo "   - CV Models: /workspace/models/computer-vision/"
echo "   - Cache: /workspace/.cache/"
echo ""
echo "💡 Models and cache are stored on your host filesystem"
echo "   and will persist across container rebuilds!"