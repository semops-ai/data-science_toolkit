#!/usr/bin/env python3
"""
Setup script for configuring external drive storage.

This script helps configure the data science toolkit to use an external drive
for data, models, and outputs storage.
"""

import os
import sys
import shutil
from pathlib import Path

def setup_external_drive(drive_path: str):
    """
    Configure external drive for data storage.
    
    Args:
        drive_path (str): Path to your external drive (e.g., 'D:/DataScience' on Windows)
    """
    
    # Convert to Path object
    drive_path = Path(drive_path)
    
    # Create necessary directories
    directories = ['data', 'models', 'outputs']
    
    print(f"Setting up data science directories on: {drive_path}")
    
    for dir_name in directories:
        dir_path = drive_path / dir_name
        dir_path.mkdir(parents=True, exist_ok=True)
        print(f"✓ Created directory: {dir_path}")
    
    # Create subdirectories for organization
    subdirs = {
        'data': ['raw', 'processed', 'external', 'synthetic'],
        'models': ['trained', 'experiments', 'artifacts'],
        'outputs': ['reports', 'visualizations', 'exports']
    }
    
    for parent, subs in subdirs.items():
        for sub in subs:
            sub_path = drive_path / parent / sub
            sub_path.mkdir(parents=True, exist_ok=True)
            print(f"  ✓ Created: {sub_path}")
    
    # Update .env file
    env_file = Path('.env')
    env_template = Path('.env.template')
    
    # Copy template if .env doesn't exist
    if not env_file.exists() and env_template.exists():
        shutil.copy(env_template, env_file)
        print("✓ Copied .env.template to .env")
    
    # Update .env with drive path
    if env_file.exists():
        with open(env_file, 'r') as f:
            content = f.read()
        
        # Update or add DATA_DRIVE_PATH
        if 'DATA_DRIVE_PATH=' in content:
            # Replace existing line
            lines = content.split('\n')
            for i, line in enumerate(lines):
                if line.startswith('DATA_DRIVE_PATH='):
                    lines[i] = f'DATA_DRIVE_PATH={drive_path}'
                    break
            content = '\n'.join(lines)
        else:
            # Add new line
            content += f'\nDATA_DRIVE_PATH={drive_path}\n'
        
        with open(env_file, 'w') as f:
            f.write(content)
        
        print(f"✓ Updated .env with DATA_DRIVE_PATH={drive_path}")
    
    print(f"\n🎉 External drive setup complete!")
    print(f"📁 Data will be stored on: {drive_path}")
    print(f"🐳 Run 'docker-compose up -d' to start with external storage")

def main():
    if len(sys.argv) != 2:
        print("Usage: python setup_external_drive.py <drive_path>")
        print("Examples:")
        print("  Windows: python setup_external_drive.py D:/DataScience")
        print("  Linux/Mac: python setup_external_drive.py /mnt/data-drive/DataScience")
        sys.exit(1)
    
    drive_path = sys.argv[1]
    
    # Verify path exists or can be created
    try:
        Path(drive_path).mkdir(parents=True, exist_ok=True)
    except Exception as e:
        print(f"❌ Cannot access or create path {drive_path}: {e}")
        sys.exit(1)
    
    setup_external_drive(drive_path)

if __name__ == "__main__":
    main()