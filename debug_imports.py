#!/usr/bin/env python3
"""
Debug script to test imports step by step
"""

import sys
sys.path.insert(0, '/workspace/src')
print('Python path:', sys.path[:3])
print('Testing step-by-step imports...')

try:
    print('Step 1: Importing main package...')
    import data_science_toolkit
    print('✓ data_science_toolkit imported')
except Exception as e:
    print('✗ Failed at main package:', e)
    import traceback
    traceback.print_exc()

print('\n' + '='*50)
print('Testing individual module imports...')

modules_to_test = [
    'data_science_toolkit.core',
    'data_science_toolkit.core.config',
    'data_science_toolkit.models',
    'data_science_toolkit.models.registry'
]

for module in modules_to_test:
    try:
        print(f'Testing {module}...')
        __import__(module)
        print(f'✓ {module} imported successfully')
    except Exception as e:
        print(f'✗ {module} failed: {e}')
        import traceback
        traceback.print_exc()
        break

print('\n' + '='*50)
print('Checking TensorFlow availability...')

try:
    import tensorflow as tf
    print(f'✓ TensorFlow available: {tf.__version__}')
except ImportError:
    print('✗ TensorFlow not available (expected if in core-only environment)')

print('\n' + '='*50)
print('Checking MLflow imports...')

try:
    import mlflow
    print(f'✓ MLflow available: {mlflow.__version__}')
    
    try:
        import mlflow.tensorflow
        print('✓ mlflow.tensorflow available')
    except ImportError as e:
        print(f'✗ mlflow.tensorflow not available: {e}')
        
except ImportError:
    print('✗ MLflow not available')