"""
Model registry for managing trained models and their metadata.
"""

import pickle
import joblib
import json
from pathlib import Path
from typing import Dict, Any, Optional, List, Union, Tuple
from datetime import datetime
import pandas as pd
import numpy as np
from uuid import uuid4

# ML framework imports
try:
    import torch
    import torch.nn as nn
    HAS_TORCH = True
except ImportError:
    HAS_TORCH = False

try:
    import tensorflow as tf
    HAS_TF = True
except ImportError:
    HAS_TF = False

from sklearn.base import BaseEstimator
import mlflow
import mlflow.sklearn

# Conditional MLflow framework imports
try:
    import mlflow.pytorch
    HAS_MLFLOW_PYTORCH = True
except ImportError:
    HAS_MLFLOW_PYTORCH = False

try:
    import mlflow.tensorflow
    HAS_MLFLOW_TF = True
except ImportError:
    HAS_MLFLOW_TF = False

from ..core.logging import get_logger
from ..data.database_manager import ExtendedDatabaseManager

logger = get_logger(__name__)


class ModelRegistry:
    """Registry for managing ML models with database tracking and MLflow integration."""
    
    def __init__(self, db_manager: Optional[ExtendedDatabaseManager] = None):
        """Initialize model registry.
        
        Args:
            db_manager: Database manager instance
        """
        self.db_manager = db_manager or ExtendedDatabaseManager()
        self.models_path = Path("models")
        self.models_path.mkdir(exist_ok=True)
        
        # Initialize MLflow
        try:
            mlflow.set_tracking_uri("http://localhost:5000")
            logger.info("Connected to MLflow tracking server")
        except Exception as e:
            logger.warning(f"MLflow connection failed: {e}")
    
    def register_model(
        self,
        model: Any,
        name: str,
        version: str,
        model_type: str,
        purpose: str,
        framework_version: Optional[str] = None,
        training_dataset_id: Optional[str] = None,
        performance_metrics: Optional[Dict[str, float]] = None,
        hyperparameters: Optional[Dict[str, Any]] = None,
        description: Optional[str] = None
    ) -> str:
        """Register a trained model.
        
        Args:
            model: The trained model object
            name: Model name
            version: Model version
            model_type: Type of model (sklearn, pytorch, tensorflow, etc.)
            purpose: Model purpose (classification, regression, etc.)
            framework_version: ML framework version
            training_dataset_id: ID of training dataset
            performance_metrics: Model performance metrics
            hyperparameters: Model hyperparameters
            description: Model description
            
        Returns:
            str: Model ID
        """
        model_id = str(uuid4())
        
        # Save model to disk
        model_path = self._save_model(model, model_id, model_type, name, version)
        
        # Register in database
        try:
            insert_query = """
            INSERT INTO models.model_registry
            (id, name, version, model_type, framework_version, purpose, 
             training_dataset_id, performance_metrics, hyperparameters, model_path)
            VALUES (%(id)s, %(name)s, %(version)s, %(model_type)s, %(framework_version)s, 
                    %(purpose)s, %(training_dataset_id)s, %(performance_metrics)s, 
                    %(hyperparameters)s, %(model_path)s)
            """
            
            params = {
                'id': model_id,
                'name': name,
                'version': version,
                'model_type': model_type,
                'framework_version': framework_version,
                'purpose': purpose,
                'training_dataset_id': training_dataset_id,
                'performance_metrics': json.dumps(performance_metrics) if performance_metrics else None,
                'hyperparameters': json.dumps(hyperparameters) if hyperparameters else None,
                'model_path': str(model_path),
            }
            
            self.db_manager.execute_statement(insert_query, params)
            logger.info(f"Registered model '{name}' v{version} with ID: {model_id}")
            
        except Exception as e:
            logger.error(f"Failed to register model in database: {e}")
            # Clean up saved model file
            if model_path.exists():
                model_path.unlink()
            raise
        
        # Register in MLflow
        try:
            self._register_in_mlflow(model, name, version, model_type, performance_metrics, hyperparameters)
        except Exception as e:
            logger.warning(f"MLflow registration failed: {e}")
        
        return model_id
    
    def load_model(self, model_id: str) -> Tuple[Any, Dict[str, Any]]:
        """Load a registered model.
        
        Args:
            model_id: Model ID
            
        Returns:
            Tuple of (model_object, metadata)
        """
        # Get model metadata from database
        query = """
        SELECT name, version, model_type, model_path, performance_metrics, hyperparameters
        FROM models.model_registry
        WHERE id = %(model_id)s
        """
        
        result = self.db_manager.execute_query(query, {'model_id': model_id})
        
        if result.empty:
            raise ValueError(f"Model {model_id} not found")
        
        model_info = result.iloc[0]
        model_path = Path(model_info['model_path'])
        
        if not model_path.exists():
            raise FileNotFoundError(f"Model file not found: {model_path}")
        
        # Load model based on type
        model = self._load_model_from_path(model_path, model_info['model_type'])
        
        # Prepare metadata
        metadata = {
            'name': model_info['name'],
            'version': model_info['version'],
            'model_type': model_info['model_type'],
            'performance_metrics': json.loads(model_info['performance_metrics']) if model_info['performance_metrics'] else {},
            'hyperparameters': json.loads(model_info['hyperparameters']) if model_info['hyperparameters'] else {},
        }
        
        logger.info(f"Loaded model {model_info['name']} v{model_info['version']}")
        
        return model, metadata
    
    def list_models(self, name_filter: Optional[str] = None, purpose_filter: Optional[str] = None) -> pd.DataFrame:
        """List registered models.
        
        Args:
            name_filter: Filter by model name (partial match)
            purpose_filter: Filter by model purpose
            
        Returns:
            pd.DataFrame: List of models
        """
        query = """
        SELECT id, name, version, model_type, purpose, 
               performance_metrics, created_at
        FROM models.model_registry
        WHERE 1=1
        """
        params = {}
        
        if name_filter:
            query += " AND name ILIKE %(name_filter)s"
            params['name_filter'] = f"%{name_filter}%"
        
        if purpose_filter:
            query += " AND purpose = %(purpose_filter)s"
            params['purpose_filter'] = purpose_filter
        
        query += " ORDER BY created_at DESC"
        
        return self.db_manager.execute_query(query, params)
    
    def get_model_info(self, model_id: str) -> Dict[str, Any]:
        """Get detailed model information.
        
        Args:
            model_id: Model ID
            
        Returns:
            Dict containing model information
        """
        query = """
        SELECT * FROM models.model_registry
        WHERE id = %(model_id)s
        """
        
        result = self.db_manager.execute_query(query, {'model_id': model_id})
        
        if result.empty:
            raise ValueError(f"Model {model_id} not found")
        
        model_info = result.iloc[0].to_dict()
        
        # Parse JSON fields
        if model_info['performance_metrics']:
            model_info['performance_metrics'] = json.loads(model_info['performance_metrics'])
        if model_info['hyperparameters']:
            model_info['hyperparameters'] = json.loads(model_info['hyperparameters'])
        
        return model_info
    
    def update_model_metrics(self, model_id: str, performance_metrics: Dict[str, float]) -> None:
        """Update model performance metrics.
        
        Args:
            model_id: Model ID
            performance_metrics: Updated performance metrics
        """
        update_query = """
        UPDATE models.model_registry
        SET performance_metrics = %(metrics)s
        WHERE id = %(model_id)s
        """
        
        params = {
            'model_id': model_id,
            'metrics': json.dumps(performance_metrics)
        }
        
        self.db_manager.execute_statement(update_query, params)
        logger.info(f"Updated metrics for model {model_id}")
    
    def delete_model(self, model_id: str) -> None:
        """Delete a registered model.
        
        Args:
            model_id: Model ID
        """
        # Get model path first
        model_info = self.get_model_info(model_id)
        model_path = Path(model_info['model_path'])
        
        # Delete from database
        delete_query = "DELETE FROM models.model_registry WHERE id = %(model_id)s"
        self.db_manager.execute_statement(delete_query, {'model_id': model_id})
        
        # Delete model file
        if model_path.exists():
            model_path.unlink()
        
        logger.info(f"Deleted model {model_id}")
    
    def compare_models(self, model_ids: List[str], metric: str = 'accuracy') -> pd.DataFrame:
        """Compare performance of multiple models.
        
        Args:
            model_ids: List of model IDs to compare
            metric: Metric to compare
            
        Returns:
            pd.DataFrame: Comparison results
        """
        if not model_ids:
            return pd.DataFrame()
        
        placeholders = ', '.join([f"%(model_id_{i})s" for i in range(len(model_ids))])
        query = f"""
        SELECT id, name, version, model_type, purpose, performance_metrics
        FROM models.model_registry
        WHERE id IN ({placeholders})
        ORDER BY name, version
        """
        
        params = {f'model_id_{i}': model_id for i, model_id in enumerate(model_ids)}
        result = self.db_manager.execute_query(query, params)
        
        if result.empty:
            return pd.DataFrame()
        
        # Extract specified metric
        comparison_data = []
        for _, row in result.iterrows():
            metrics = json.loads(row['performance_metrics']) if row['performance_metrics'] else {}
            comparison_data.append({
                'model_id': row['id'],
                'name': row['name'],
                'version': row['version'],
                'model_type': row['model_type'],
                'purpose': row['purpose'],
                metric: metrics.get(metric, np.nan)
            })
        
        comparison_df = pd.DataFrame(comparison_data)
        comparison_df = comparison_df.sort_values(by=metric, ascending=False, na_position='last')
        
        return comparison_df
    
    def _save_model(self, model: Any, model_id: str, model_type: str, name: str, version: str) -> Path:
        """Save model to disk."""
        model_filename = f"{name}_{version}_{model_id}"
        
        if model_type == 'sklearn' or isinstance(model, BaseEstimator):
            model_path = self.models_path / f"{model_filename}.joblib"
            joblib.dump(model, model_path)
            
        elif model_type == 'pytorch' and HAS_TORCH:
            model_path = self.models_path / f"{model_filename}.pt"
            torch.save(model.state_dict(), model_path)
            
        elif model_type == 'tensorflow' and HAS_TF:
            model_path = self.models_path / f"{model_filename}"
            model.save(str(model_path))
            
        else:
            # Fallback to pickle
            model_path = self.models_path / f"{model_filename}.pkl"
            with open(model_path, 'wb') as f:
                pickle.dump(model, f)
        
        logger.info(f"Saved model to {model_path}")
        return model_path
    
    def _load_model_from_path(self, model_path: Path, model_type: str) -> Any:
        """Load model from path based on type."""
        if model_type == 'sklearn' and model_path.suffix == '.joblib':
            return joblib.load(model_path)
            
        elif model_type == 'pytorch' and model_path.suffix == '.pt' and HAS_TORCH:
            # Note: This requires the model architecture to be defined
            # In practice, you'd need to store the architecture separately
            logger.warning("PyTorch model loading requires architecture definition")
            return torch.load(model_path)
            
        elif model_type == 'tensorflow' and HAS_TF:
            return tf.keras.models.load_model(str(model_path))
            
        else:
            # Fallback to pickle
            with open(model_path, 'rb') as f:
                return pickle.load(f)
    
    def _register_in_mlflow(
        self, 
        model: Any, 
        name: str, 
        version: str, 
        model_type: str,
        performance_metrics: Optional[Dict[str, float]] = None,
        hyperparameters: Optional[Dict[str, Any]] = None
    ) -> None:
        """Register model in MLflow."""
        with mlflow.start_run(run_name=f"{name}_v{version}"):
            # Log parameters
            if hyperparameters:
                mlflow.log_params(hyperparameters)
            
            # Log metrics
            if performance_metrics:
                mlflow.log_metrics(performance_metrics)
            
            # Log model based on type
            if model_type == 'sklearn' or isinstance(model, BaseEstimator):
                mlflow.sklearn.log_model(model, f"{name}_v{version}")
            elif model_type == 'pytorch' and HAS_TORCH and HAS_MLFLOW_PYTORCH:
                mlflow.pytorch.log_model(model, f"{name}_v{version}")
            elif model_type == 'tensorflow' and HAS_TF and HAS_MLFLOW_TF:
                mlflow.tensorflow.log_model(model, f"{name}_v{version}")
            else:
                # Use generic Python model
                mlflow.python_model.log_model(
                    python_model=model,
                    artifact_path=f"{name}_v{version}"
                )
        
        logger.info(f"Registered model {name} v{version} in MLflow")