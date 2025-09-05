"""
Model training utilities with experiment tracking.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List, Union, Tuple, Callable
from datetime import datetime
import json
from uuid import uuid4
from pathlib import Path

from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV, RandomizedSearchCV
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from sklearn.base import BaseEstimator, ClassifierMixin, RegressorMixin

try:
    import optuna
    HAS_OPTUNA = True
except ImportError:
    HAS_OPTUNA = False

try:
    import mlflow
    HAS_MLFLOW = True
except ImportError:
    HAS_MLFLOW = False

from ..core.logging import get_logger
from ..data.database_manager import ExtendedDatabaseManager
from .registry import ModelRegistry

logger = get_logger(__name__)


class ModelTrainer:
    """Model training utility with automated experiment tracking."""
    
    def __init__(self, db_manager: Optional[ExtendedDatabaseManager] = None):
        """Initialize model trainer.
        
        Args:
            db_manager: Database manager instance
        """
        self.db_manager = db_manager or ExtendedDatabaseManager()
        self.model_registry = ModelRegistry(db_manager)
        
    def train_model(
        self,
        model: BaseEstimator,
        X: Union[pd.DataFrame, np.ndarray],
        y: Union[pd.Series, np.ndarray],
        model_name: str,
        model_version: str = "1.0",
        test_size: float = 0.2,
        validation_split: bool = True,
        cross_validation: bool = True,
        cv_folds: int = 5,
        training_dataset_id: Optional[str] = None,
        hyperparameters: Optional[Dict[str, Any]] = None,
        auto_register: bool = True
    ) -> Dict[str, Any]:
        """Train a model with comprehensive evaluation.
        
        Args:
            model: Scikit-learn compatible model
            X: Training features
            y: Training targets
            model_name: Name for the model
            model_version: Version string
            test_size: Test set proportion
            validation_split: Whether to create validation set
            cross_validation: Whether to perform cross-validation
            cv_folds: Number of CV folds
            training_dataset_id: ID of training dataset
            hyperparameters: Model hyperparameters
            auto_register: Whether to automatically register the model
            
        Returns:
            Dict containing training results
        """
        logger.info(f"Training model: {model_name} v{model_version}")
        
        # Create training run record
        run_id = self._create_training_run(model_name, training_dataset_id, hyperparameters)
        
        start_time = datetime.now()
        
        try:
            # Split data
            if validation_split:
                X_train, X_test, y_train, y_test = train_test_split(
                    X, y, test_size=test_size, random_state=42
                )
                X_train, X_val, y_train, y_val = train_test_split(
                    X_train, y_train, test_size=0.2, random_state=42
                )
            else:
                X_train, X_test, y_train, y_test = train_test_split(
                    X, y, test_size=test_size, random_state=42
                )
                X_val, y_val = None, None
            
            # Train model
            model.fit(X_train, y_train)
            
            # Evaluate model
            metrics = self._evaluate_model(model, X_train, y_train, X_val, y_val, X_test, y_test)
            
            # Cross-validation
            if cross_validation:
                cv_scores = self._perform_cross_validation(model, X, y, cv_folds)
                metrics['cross_validation'] = cv_scores
            
            # Calculate training time
            training_time = (datetime.now() - start_time).total_seconds() / 60  # minutes
            
            # Prepare results
            results = {
                'model': model,
                'metrics': metrics,
                'training_time_minutes': training_time,
                'data_splits': {
                    'train_size': len(X_train),
                    'test_size': len(X_test),
                    'val_size': len(X_val) if X_val is not None else 0
                }
            }
            
            # Register model if requested
            if auto_register:
                model_id = self._register_trained_model(
                    model, model_name, model_version, training_dataset_id, 
                    metrics, hyperparameters
                )
                results['model_id'] = model_id
            
            # Update training run
            self._complete_training_run(run_id, metrics, training_time, 'completed')
            
            logger.info(f"Training completed for {model_name}. Performance: {metrics}")
            
            return results
            
        except Exception as e:
            self._complete_training_run(run_id, {}, 0, 'failed')
            logger.error(f"Training failed for {model_name}: {e}")
            raise
    
    def hyperparameter_tuning(
        self,
        model_class: type,
        param_grid: Dict[str, List[Any]],
        X: Union[pd.DataFrame, np.ndarray],
        y: Union[pd.Series, np.ndarray],
        model_name: str,
        method: str = 'grid',
        cv_folds: int = 5,
        scoring: str = 'accuracy',
        n_iter: int = 100,  # for random search
        training_dataset_id: Optional[str] = None,
        auto_register_best: bool = True
    ) -> Dict[str, Any]:
        """Perform hyperparameter tuning.
        
        Args:
            model_class: Model class to instantiate
            param_grid: Parameter grid for tuning
            X: Training features
            y: Training targets
            model_name: Name for the model
            method: Tuning method ('grid', 'random', 'optuna')
            cv_folds: Number of CV folds
            scoring: Scoring metric
            n_iter: Number of iterations for random search
            training_dataset_id: ID of training dataset
            auto_register_best: Whether to register the best model
            
        Returns:
            Dict containing tuning results
        """
        logger.info(f"Starting hyperparameter tuning for {model_name} using {method}")
        
        if method == 'grid':
            search = GridSearchCV(
                model_class(), param_grid, cv=cv_folds, 
                scoring=scoring, n_jobs=-1, verbose=1
            )
        elif method == 'random':
            search = RandomizedSearchCV(
                model_class(), param_grid, cv=cv_folds, 
                scoring=scoring, n_iter=n_iter, n_jobs=-1, verbose=1, random_state=42
            )
        elif method == 'optuna' and HAS_OPTUNA:
            return self._optuna_tuning(
                model_class, param_grid, X, y, model_name, 
                cv_folds, scoring, training_dataset_id, auto_register_best
            )
        else:
            raise ValueError(f"Unknown tuning method: {method}")
        
        # Perform search
        search.fit(X, y)
        
        # Get best model and parameters
        best_model = search.best_estimator_
        best_params = search.best_params_
        best_score = search.best_score_
        
        logger.info(f"Best parameters: {best_params}")
        logger.info(f"Best CV score: {best_score}")
        
        # Evaluate best model
        results = self.train_model(
            best_model, X, y, f"{model_name}_tuned", "1.0",
            training_dataset_id=training_dataset_id,
            hyperparameters=best_params,
            auto_register=auto_register_best
        )
        
        results['tuning_results'] = {
            'best_params': best_params,
            'best_score': best_score,
            'cv_results': search.cv_results_
        }
        
        return results
    
    def compare_models(
        self,
        models: Dict[str, BaseEstimator],
        X: Union[pd.DataFrame, np.ndarray],
        y: Union[pd.Series, np.ndarray],
        cv_folds: int = 5,
        scoring: str = 'accuracy',
        training_dataset_id: Optional[str] = None
    ) -> pd.DataFrame:
        """Compare multiple models using cross-validation.
        
        Args:
            models: Dictionary of model_name -> model_instance
            X: Training features  
            y: Training targets
            cv_folds: Number of CV folds
            scoring: Scoring metric
            training_dataset_id: ID of training dataset
            
        Returns:
            pd.DataFrame: Comparison results
        """
        logger.info(f"Comparing {len(models)} models")
        
        results = []
        
        for model_name, model in models.items():
            logger.info(f"Evaluating model: {model_name}")
            
            try:
                # Cross-validation scores
                cv_scores = cross_val_score(model, X, y, cv=cv_folds, scoring=scoring)
                
                results.append({
                    'model_name': model_name,
                    'mean_cv_score': cv_scores.mean(),
                    'std_cv_score': cv_scores.std(),
                    'min_cv_score': cv_scores.min(),
                    'max_cv_score': cv_scores.max(),
                    'model_type': type(model).__name__
                })
                
            except Exception as e:
                logger.error(f"Failed to evaluate {model_name}: {e}")
                results.append({
                    'model_name': model_name,
                    'mean_cv_score': np.nan,
                    'std_cv_score': np.nan,
                    'min_cv_score': np.nan,
                    'max_cv_score': np.nan,
                    'model_type': type(model).__name__
                })
        
        comparison_df = pd.DataFrame(results)
        comparison_df = comparison_df.sort_values('mean_cv_score', ascending=False)
        
        logger.info("Model comparison completed")
        logger.info(f"Best model: {comparison_df.iloc[0]['model_name']}")
        
        return comparison_df
    
    def _evaluate_model(
        self,
        model: BaseEstimator,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_val: Optional[np.ndarray],
        y_val: Optional[np.ndarray],
        X_test: np.ndarray,
        y_test: np.ndarray
    ) -> Dict[str, float]:
        """Evaluate model performance on different splits."""
        metrics = {}
        
        # Determine if classification or regression
        is_classifier = isinstance(model, ClassifierMixin)
        is_regressor = isinstance(model, RegressorMixin)
        
        # Training set metrics
        y_train_pred = model.predict(X_train)
        if is_classifier:
            metrics['train_accuracy'] = accuracy_score(y_train, y_train_pred)
            if len(np.unique(y_train)) == 2:  # Binary classification
                metrics['train_precision'] = precision_score(y_train, y_train_pred)
                metrics['train_recall'] = recall_score(y_train, y_train_pred)
                metrics['train_f1'] = f1_score(y_train, y_train_pred)
        elif is_regressor:
            metrics['train_mse'] = mean_squared_error(y_train, y_train_pred)
            metrics['train_mae'] = mean_absolute_error(y_train, y_train_pred)
            metrics['train_r2'] = r2_score(y_train, y_train_pred)
        
        # Validation set metrics
        if X_val is not None and y_val is not None:
            y_val_pred = model.predict(X_val)
            if is_classifier:
                metrics['val_accuracy'] = accuracy_score(y_val, y_val_pred)
                if len(np.unique(y_val)) == 2:
                    metrics['val_precision'] = precision_score(y_val, y_val_pred)
                    metrics['val_recall'] = recall_score(y_val, y_val_pred)
                    metrics['val_f1'] = f1_score(y_val, y_val_pred)
            elif is_regressor:
                metrics['val_mse'] = mean_squared_error(y_val, y_val_pred)
                metrics['val_mae'] = mean_absolute_error(y_val, y_val_pred)
                metrics['val_r2'] = r2_score(y_val, y_val_pred)
        
        # Test set metrics
        y_test_pred = model.predict(X_test)
        if is_classifier:
            metrics['test_accuracy'] = accuracy_score(y_test, y_test_pred)
            if len(np.unique(y_test)) == 2:
                metrics['test_precision'] = precision_score(y_test, y_test_pred)
                metrics['test_recall'] = recall_score(y_test, y_test_pred)
                metrics['test_f1'] = f1_score(y_test, y_test_pred)
        elif is_regressor:
            metrics['test_mse'] = mean_squared_error(y_test, y_test_pred)
            metrics['test_mae'] = mean_absolute_error(y_test, y_test_pred)
            metrics['test_r2'] = r2_score(y_test, y_test_pred)
        
        return metrics
    
    def _perform_cross_validation(
        self, 
        model: BaseEstimator, 
        X: np.ndarray, 
        y: np.ndarray, 
        cv_folds: int
    ) -> Dict[str, float]:
        """Perform cross-validation."""
        # Determine scoring metrics based on model type
        is_classifier = isinstance(model, ClassifierMixin)
        
        if is_classifier:
            scoring_metrics = ['accuracy', 'precision_macro', 'recall_macro', 'f1_macro']
        else:
            scoring_metrics = ['neg_mean_squared_error', 'neg_mean_absolute_error', 'r2']
        
        cv_results = {}
        
        for metric in scoring_metrics:
            try:
                scores = cross_val_score(model, X, y, cv=cv_folds, scoring=metric)
                cv_results[f'cv_{metric}_mean'] = scores.mean()
                cv_results[f'cv_{metric}_std'] = scores.std()
            except Exception as e:
                logger.warning(f"Could not calculate {metric}: {e}")
        
        return cv_results
    
    def _optuna_tuning(
        self,
        model_class: type,
        param_distributions: Dict[str, List[Any]],
        X: np.ndarray,
        y: np.ndarray,
        model_name: str,
        cv_folds: int,
        scoring: str,
        training_dataset_id: Optional[str],
        auto_register_best: bool
    ) -> Dict[str, Any]:
        """Hyperparameter tuning using Optuna."""
        
        def objective(trial):
            # Sample hyperparameters
            params = {}
            for param_name, param_values in param_distributions.items():
                if isinstance(param_values[0], int):
                    params[param_name] = trial.suggest_int(param_name, min(param_values), max(param_values))
                elif isinstance(param_values[0], float):
                    params[param_name] = trial.suggest_float(param_name, min(param_values), max(param_values))
                else:
                    params[param_name] = trial.suggest_categorical(param_name, param_values)
            
            # Create and evaluate model
            model = model_class(**params)
            scores = cross_val_score(model, X, y, cv=cv_folds, scoring=scoring)
            return scores.mean()
        
        # Run optimization
        study = optuna.create_study(direction='maximize' if 'accuracy' in scoring else 'minimize')
        study.optimize(objective, n_trials=100)
        
        # Get best parameters
        best_params = study.best_params
        best_score = study.best_value
        
        logger.info(f"Optuna best parameters: {best_params}")
        logger.info(f"Optuna best score: {best_score}")
        
        # Train final model
        best_model = model_class(**best_params)
        results = self.train_model(
            best_model, X, y, f"{model_name}_optuna", "1.0",
            training_dataset_id=training_dataset_id,
            hyperparameters=best_params,
            auto_register=auto_register_best
        )
        
        results['optuna_study'] = study
        results['tuning_results'] = {
            'best_params': best_params,
            'best_score': best_score,
            'n_trials': len(study.trials)
        }
        
        return results
    
    def _register_trained_model(
        self,
        model: BaseEstimator,
        name: str,
        version: str,
        training_dataset_id: Optional[str],
        metrics: Dict[str, float],
        hyperparameters: Optional[Dict[str, Any]]
    ) -> str:
        """Register trained model in registry."""
        # Determine model purpose
        if isinstance(model, ClassifierMixin):
            purpose = 'classification'
        elif isinstance(model, RegressorMixin):
            purpose = 'regression'
        else:
            purpose = 'other'
        
        return self.model_registry.register_model(
            model=model,
            name=name,
            version=version,
            model_type='sklearn',
            purpose=purpose,
            training_dataset_id=training_dataset_id,
            performance_metrics=metrics,
            hyperparameters=hyperparameters
        )
    
    def _create_training_run(
        self, 
        model_name: str, 
        training_dataset_id: Optional[str], 
        hyperparameters: Optional[Dict[str, Any]]
    ) -> str:
        """Create training run record in database."""
        run_id = str(uuid4())
        
        try:
            insert_query = """
            INSERT INTO models.training_runs
            (id, training_dataset_id, run_config, status)
            VALUES (%(id)s, %(training_dataset_id)s, %(run_config)s, %(status)s)
            """
            
            run_config = {
                'model_name': model_name,
                'hyperparameters': hyperparameters or {}
            }
            
            params = {
                'id': run_id,
                'training_dataset_id': training_dataset_id,
                'run_config': json.dumps(run_config),
                'status': 'running'
            }
            
            self.db_manager.execute_statement(insert_query, params)
            
        except Exception as e:
            logger.warning(f"Could not create training run record: {e}")
        
        return run_id
    
    def _complete_training_run(
        self, 
        run_id: str, 
        metrics: Dict[str, float], 
        training_time: float, 
        status: str
    ) -> None:
        """Complete training run record."""
        try:
            update_query = """
            UPDATE models.training_runs
            SET metrics = %(metrics)s, training_time_minutes = %(training_time)s, 
                status = %(status)s, completed_at = NOW()
            WHERE id = %(run_id)s
            """
            
            params = {
                'run_id': run_id,
                'metrics': json.dumps(metrics),
                'training_time': training_time,
                'status': status
            }
            
            self.db_manager.execute_statement(update_query, params)
            
        except Exception as e:
            logger.warning(f"Could not update training run record: {e}")