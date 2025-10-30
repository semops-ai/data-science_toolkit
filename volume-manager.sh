#!/bin/bash

# Docker Volume Manager for Data Science Toolkit
# Manage Docker volumes: backup, restore, import, export

set -e

# Color output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
BACKUP_DIR="${BACKUP_DIR:-./backups}"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

# Volume names
VOLUMES=(
    "ds-workspace"
    "ds-shared-data"
    "ds-notebooks"
    "ds-reports"
    "ds-models"
    "ds-postgres"
    "ds-duckdb"
    "ds-synthetic"
    "ds-sql-scripts"
    "ds-api-uploads"
    "ds-jupyter-config"
    "ds-ml-cache"
)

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

print_info() {
    echo -e "${BLUE}ℹ${NC} $1"
}

# Show help
show_help() {
    echo "Docker Volume Manager for Data Science Toolkit"
    echo "=============================================="
    echo ""
    echo "Usage: ./volume-manager.sh [command] [options]"
    echo ""
    echo "Commands:"
    echo "  list              List all volumes and their sizes"
    echo "  backup [volume]   Backup a specific volume or all volumes"
    echo "  restore [volume]  Restore a specific volume from backup"
    echo "  export [volume]   Export volume data to tar file"
    echo "  import [volume]   Import volume data from tar file"
    echo "  clean             Remove unused volumes"
    echo "  reset [volume]    Reset a volume to empty state"
    echo "  copy <src> <dest> Copy data between volumes"
    echo "  inspect [volume]  Show detailed volume information"
    echo ""
    echo "Examples:"
    echo "  ./volume-manager.sh list"
    echo "  ./volume-manager.sh backup ds-workspace"
    echo "  ./volume-manager.sh backup all"
    echo "  ./volume-manager.sh restore ds-notebooks"
    echo "  ./volume-manager.sh export ds-models"
    echo "  ./volume-manager.sh copy ds-workspace ds-workspace-backup"
}

# Check if Docker is running
check_docker() {
    if ! docker info > /dev/null 2>&1; then
        print_error "Docker is not running. Please start Docker first."
        exit 1
    fi
}

# List volumes
list_volumes() {
    print_info "Data Science Toolkit Docker Volumes:"
    echo ""
    
    printf "%-25s %-15s %-20s\n" "Volume Name" "Size" "Mount Count"
    printf "%-25s %-15s %-20s\n" "-----------" "----" "-----------"
    
    for volume in "${VOLUMES[@]}"; do
        if docker volume ls | grep -q "$volume"; then
            # Get volume size
            size=$(docker run --rm -v "$volume:/data" alpine du -sh /data 2>/dev/null | cut -f1 || echo "N/A")
            
            # Check if volume is mounted
            mount_count=$(docker ps --filter volume="$volume" --format "{{.Names}}" | wc -l)
            
            printf "%-25s %-15s %-20s\n" "$volume" "$size" "$mount_count containers"
        else
            printf "%-25s %-15s %-20s\n" "$volume" "Not created" "-"
        fi
    done
    
    echo ""
    print_info "Total disk usage: $(docker system df --format 'table {{.Type}}\t{{.Size}}' | grep Volumes | awk '{print $2}')"
}

# Backup a volume
backup_volume() {
    local volume_name=$1
    
    if [ "$volume_name" == "all" ]; then
        print_info "Backing up all volumes..."
        mkdir -p "$BACKUP_DIR/$TIMESTAMP"
        
        for volume in "${VOLUMES[@]}"; do
            if docker volume ls | grep -q "$volume"; then
                backup_single_volume "$volume" "$BACKUP_DIR/$TIMESTAMP"
            else
                print_warning "Volume $volume does not exist, skipping..."
            fi
        done
        
        print_status "All volumes backed up to $BACKUP_DIR/$TIMESTAMP"
    else
        mkdir -p "$BACKUP_DIR"
        backup_single_volume "$volume_name" "$BACKUP_DIR"
    fi
}

# Backup a single volume
backup_single_volume() {
    local volume_name=$1
    local backup_path=$2
    local backup_file="$backup_path/${volume_name}_${TIMESTAMP}.tar.gz"
    
    print_info "Backing up $volume_name..."
    
    # Check if volume exists
    if ! docker volume ls | grep -q "$volume_name"; then
        print_error "Volume $volume_name does not exist!"
        return 1
    fi
    
    # Create backup
    docker run --rm \
        -v "$volume_name:/data" \
        -v "$(pwd)/$backup_path:/backup" \
        alpine \
        tar czf "/backup/$(basename $backup_file)" -C /data .
    
    print_status "Backed up $volume_name to $backup_file"
}

# Restore a volume
restore_volume() {
    local volume_name=$1
    
    print_info "Available backups for $volume_name:"
    ls -la "$BACKUP_DIR" | grep "$volume_name" || {
        print_error "No backups found for $volume_name"
        return 1
    }
    
    echo ""
    read -p "Enter backup filename to restore: " backup_file
    
    if [ ! -f "$BACKUP_DIR/$backup_file" ]; then
        print_error "Backup file not found!"
        return 1
    fi
    
    print_warning "This will overwrite the current volume data. Continue? (y/N) "
    read -n 1 -r
    echo
    
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        # Stop containers using this volume
        print_info "Stopping containers using this volume..."
        docker ps --filter volume="$volume_name" --format "{{.Names}}" | xargs -r docker stop
        
        # Remove and recreate volume
        docker volume rm "$volume_name" 2>/dev/null || true
        docker volume create "$volume_name"
        
        # Restore data
        docker run --rm \
            -v "$volume_name:/data" \
            -v "$(pwd)/$BACKUP_DIR:/backup" \
            alpine \
            tar xzf "/backup/$backup_file" -C /data
        
        print_status "Restored $volume_name from $backup_file"
    else
        print_info "Restore cancelled"
    fi
}

# Export volume to tar file
export_volume() {
    local volume_name=$1
    local export_file="${volume_name}_export_${TIMESTAMP}.tar"
    
    if ! docker volume ls | grep -q "$volume_name"; then
        print_error "Volume $volume_name does not exist!"
        return 1
    fi
    
    print_info "Exporting $volume_name to $export_file..."
    
    docker run --rm \
        -v "$volume_name:/data" \
        -v "$(pwd):/export" \
        alpine \
        tar cf "/export/$export_file" -C /data .
    
    print_status "Exported $volume_name to $export_file"
    print_info "File size: $(du -h $export_file | cut -f1)"
}

# Import volume from tar file
import_volume() {
    local volume_name=$1
    
    print_info "Available tar files in current directory:"
    ls -la *.tar 2>/dev/null || {
        print_error "No tar files found"
        return 1
    }
    
    echo ""
    read -p "Enter tar filename to import: " tar_file
    
    if [ ! -f "$tar_file" ]; then
        print_error "File not found!"
        return 1
    }
    
    # Create volume if it doesn't exist
    docker volume create "$volume_name" 2>/dev/null || true
    
    print_warning "This will overwrite the current volume data. Continue? (y/N) "
    read -n 1 -r
    echo
    
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        docker run --rm \
            -v "$volume_name:/data" \
            -v "$(pwd):/import" \
            alpine \
            tar xf "/import/$tar_file" -C /data
        
        print_status "Imported data to $volume_name from $tar_file"
    else
        print_info "Import cancelled"
    fi
}

# Clean unused volumes
clean_volumes() {
    print_warning "This will remove all unused volumes. Continue? (y/N) "
    read -n 1 -r
    echo
    
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        docker volume prune -f
        print_status "Cleaned up unused volumes"
    else
        print_info "Clean cancelled"
    fi
}

# Reset a volume
reset_volume() {
    local volume_name=$1
    
    print_warning "This will delete all data in $volume_name. Continue? (y/N) "
    read -n 1 -r
    echo
    
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        # Stop containers using this volume
        print_info "Stopping containers using this volume..."
        docker ps --filter volume="$volume_name" --format "{{.Names}}" | xargs -r docker stop
        
        # Remove and recreate volume
        docker volume rm "$volume_name" 2>/dev/null || true
        docker volume create "$volume_name"
        
        print_status "Reset $volume_name to empty state"
    else
        print_info "Reset cancelled"
    fi
}

# Copy data between volumes
copy_volumes() {
    local src_volume=$1
    local dest_volume=$2
    
    if [ -z "$src_volume" ] || [ -z "$dest_volume" ]; then
        print_error "Usage: ./volume-manager.sh copy <source_volume> <dest_volume>"
        return 1
    fi
    
    if ! docker volume ls | grep -q "$src_volume"; then
        print_error "Source volume $src_volume does not exist!"
        return 1
    fi
    
    # Create destination volume if it doesn't exist
    docker volume create "$dest_volume" 2>/dev/null || true
    
    print_info "Copying data from $src_volume to $dest_volume..."
    
    docker run --rm \
        -v "$src_volume:/source:ro" \
        -v "$dest_volume:/dest" \
        alpine \
        sh -c "cp -av /source/. /dest/"
    
    print_status "Copied data from $src_volume to $dest_volume"
}

# Inspect volume
inspect_volume() {
    local volume_name=$1
    
    if [ -z "$volume_name" ]; then
        print_error "Please specify a volume name"
        return 1
    fi
    
    if ! docker volume ls | grep -q "$volume_name"; then
        print_error "Volume $volume_name does not exist!"
        return 1
    fi
    
    print_info "Volume Information: $volume_name"
    echo ""
    
    # Volume metadata
    docker volume inspect "$volume_name" | python3 -m json.tool
    
    echo ""
    print_info "Volume Contents:"
    
    # List contents
    docker run --rm \
        -v "$volume_name:/data:ro" \
        alpine \
        sh -c "cd /data && find . -type f | head -20"
    
    echo ""
    print_info "Disk Usage:"
    docker run --rm \
        -v "$volume_name:/data:ro" \
        alpine \
        du -sh /data
}

# Main script logic
main() {
    check_docker
    
    case "$1" in
        list)
            list_volumes
            ;;
        backup)
            backup_volume "${2:-all}"
            ;;
        restore)
            if [ -z "$2" ]; then
                print_error "Please specify a volume name"
                exit 1
            fi
            restore_volume "$2"
            ;;
        export)
            if [ -z "$2" ]; then
                print_error "Please specify a volume name"
                exit 1
            fi
            export_volume "$2"
            ;;
        import)
            if [ -z "$2" ]; then
                print_error "Please specify a volume name"
                exit 1
            fi
            import_volume "$2"
            ;;
        clean)
            clean_volumes
            ;;
        reset)
            if [ -z "$2" ]; then
                print_error "Please specify a volume name"
                exit 1
            fi
            reset_volume "$2"
            ;;
        copy)
            copy_volumes "$2" "$3"
            ;;
        inspect)
            inspect_volume "$2"
            ;;
        help|--help|-h)
            show_help
            ;;
        *)
            print_error "Unknown command: $1"
            echo ""
            show_help
            exit 1
            ;;
    esac
}

# Run main function
main "$@"