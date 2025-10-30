#!/bin/bash

# Data Science Toolkit Update Script
# Updates all service images, libraries, and models

set -e

echo "🔄 Data Science Toolkit Update Script"
echo "======================================"

# Color output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored messages
print_status() {
    echo -e "${GREEN}✓${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

# Parse command line arguments
UPDATE_TYPE=${1:-all}
FORCE_REBUILD=${2:-false}

show_help() {
    echo "Usage: ./update.sh [update-type] [force-rebuild]"
    echo ""
    echo "Update types:"
    echo "  all       - Update everything (default)"
    echo "  libs      - Update Python libraries only"
    echo "  models    - Update ML models only"
    echo "  images    - Rebuild Docker images only"
    echo "  compose   - Update docker-compose only"
    echo ""
    echo "Options:"
    echo "  force     - Force rebuild without cache"
    echo ""
    echo "Examples:"
    echo "  ./update.sh all"
    echo "  ./update.sh libs"
    echo "  ./update.sh images force"
}

if [ "$UPDATE_TYPE" == "help" ] || [ "$UPDATE_TYPE" == "-h" ] || [ "$UPDATE_TYPE" == "--help" ]; then
    show_help
    exit 0
fi

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    print_error "Docker is not running. Please start Docker first."
    exit 1
fi

# Function to update Python libraries in all services
update_libraries() {
    print_status "Updating Python libraries in all services..."
    
    services=("base-python" "synthetic-data" "data-profiling" "sql-tools" "jupyter" "ml-tools" "duckdb" "api")
    
    for service in "${services[@]}"; do
        if [ -f "services/$service/requirements.txt" ]; then
            print_status "Updating $service requirements..."
            docker-compose run --rm $service pip install --upgrade -r /requirements.txt
        else
            print_warning "No requirements.txt found for $service, updating packages in Dockerfile..."
            docker-compose build --no-cache $service
        fi
    done
}

# Function to update ML models
update_models() {
    print_status "Updating ML models..."
    
    # Create a temporary Python script to update models
    cat > /tmp/update_models.py << 'EOF'
import os
import sys

def update_transformers_models():
    try:
        from transformers import AutoModel, AutoTokenizer
        models = [
            "bert-base-uncased",
            "gpt2",
            "distilbert-base-uncased"
        ]
        for model_name in models:
            print(f"Updating {model_name}...")
            AutoModel.from_pretrained(model_name, force_download=True)
            AutoTokenizer.from_pretrained(model_name, force_download=True)
    except ImportError:
        print("Transformers not installed in this service")

def update_spacy_models():
    try:
        import spacy
        import subprocess
        models = ["en_core_web_sm", "en_core_web_md"]
        for model in models:
            print(f"Updating spacy model {model}...")
            subprocess.run([sys.executable, "-m", "spacy", "download", model, "--upgrade"])
    except ImportError:
        print("Spacy not installed in this service")

def update_nltk_data():
    try:
        import nltk
        print("Updating NLTK data...")
        nltk.download('all', quiet=True)
    except ImportError:
        print("NLTK not installed in this service")

if __name__ == "__main__":
    print("Updating ML models...")
    update_transformers_models()
    update_spacy_models()
    update_nltk_data()
    print("Model update complete!")
EOF
    
    # Run model updates in ml-tools service
    docker-compose run --rm ml-tools python /tmp/update_models.py
    
    rm /tmp/update_models.py
}

# Function to rebuild Docker images
rebuild_images() {
    print_status "Rebuilding Docker images..."
    
    if [ "$FORCE_REBUILD" == "force" ]; then
        print_warning "Force rebuilding without cache..."
        docker-compose build --no-cache
    else
        docker-compose build
    fi
}

# Function to update docker-compose
update_compose() {
    print_status "Pulling latest base images..."
    docker-compose pull
}

# Function to clean up old images and volumes
cleanup() {
    print_status "Cleaning up unused Docker resources..."
    docker system prune -f
    docker image prune -f
    
    read -p "Do you want to remove unused volumes? (y/N) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        docker volume prune -f
    fi
}

# Main update logic
main() {
    echo "Update type: $UPDATE_TYPE"
    echo ""
    
    case $UPDATE_TYPE in
        all)
            update_compose
            rebuild_images
            update_libraries
            update_models
            cleanup
            ;;
        libs|libraries)
            update_libraries
            ;;
        models)
            update_models
            ;;
        images)
            rebuild_images
            ;;
        compose)
            update_compose
            ;;
        clean|cleanup)
            cleanup
            ;;
        *)
            print_error "Unknown update type: $UPDATE_TYPE"
            show_help
            exit 1
            ;;
    esac
    
    print_status "Update complete!"
    
    # Show service status
    echo ""
    echo "Current service status:"
    docker-compose ps
}

# Run main function
main