#!/bin/bash
# Install Heavy ML Packages On-Demand
# This reduces initial container size from ~22GB to ~2-3GB

set -e

echo "🔥 Installing Heavy ML Packages..."
echo "⚠️  This will take 10-15 minutes and download ~6-8GB"
echo ""

# Confirm installation
read -p "Continue? (y/N): " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Installation cancelled."
    exit 0
fi

echo "📦 Installing PyTorch and TensorFlow..."
pip install --no-cache-dir torch torchvision torchaudio tensorflow

echo "🤖 Installing NLP and Computer Vision packages..."
pip install --no-cache-dir transformers sentence-transformers opencv-python spacy nltk

echo "📊 Installing advanced visualization..."
pip install --no-cache-dir streamlit dash bokeh

echo "🗄️ Installing vector databases..."
pip install --no-cache-dir chromadb faiss-cpu

echo "🌍 Installing geospatial libraries..."
pip install --no-cache-dir geopandas folium

echo "☁️ Installing cloud storage..."
pip install --no-cache-dir boto3 azure-storage-blob google-cloud-storage

echo "📈 Installing monitoring..."
pip install --no-cache-dir wandb

echo ""
echo "✅ Heavy packages installed successfully!"
echo "🎯 Your toolkit is now fully featured with ML/DL capabilities"
echo ""
echo "💡 Tip: Models will be cached in /workspace/models/ and persist across rebuilds"