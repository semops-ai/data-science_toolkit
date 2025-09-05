"""
Experiment tracking and management.
"""

import json
from typing import Dict, Any, Optional, List
from datetime import datetime
from uuid import uuid4
import pandas as pd

from ..core.logging import get_logger
from ..data.database_manager import ExtendedDatabaseManager

logger = get_logger(__name__)


class ExperimentTracker:
    """Track ML experiments and runs."""
    
    def __init__(self, db_manager: Optional[ExtendedDatabaseManager] = None):
        """Initialize experiment tracker.
        
        Args:
            db_manager: Database manager instance
        """
        self.db_manager = db_manager or ExtendedDatabaseManager()
        self.current_experiment_id: Optional[str] = None
        self.current_run_id: Optional[str] = None
    
    def create_experiment(
        self,
        name: str,
        description: Optional[str] = None,
        experiment_type: str = 'model_comparison',
        tags: Optional[Dict[str, str]] = None,
        configuration: Optional[Dict[str, Any]] = None
    ) -> str:
        """Create a new experiment.
        
        Args:
            name: Experiment name
            description: Experiment description
            experiment_type: Type of experiment
            tags: Experiment tags
            configuration: Experiment configuration
            
        Returns:
            str: Experiment ID
        """
        experiment_id = str(uuid4())
        
        try:
            insert_query = """
            INSERT INTO experiments.experiments
            (id, name, description, experiment_type, tags, configuration)
            VALUES (%(id)s, %(name)s, %(description)s, %(experiment_type)s, %(tags)s, %(configuration)s)
            """
            
            params = {
                'id': experiment_id,
                'name': name,
                'description': description,
                'experiment_type': experiment_type,
                'tags': json.dumps(tags) if tags else None,
                'configuration': json.dumps(configuration) if configuration else None,
            }
            
            self.db_manager.execute_statement(insert_query, params)
            
            self.current_experiment_id = experiment_id
            logger.info(f"Created experiment '{name}' with ID: {experiment_id}")
            
        except Exception as e:
            logger.error(f"Failed to create experiment: {e}")
            raise
        
        return experiment_id
    
    def start_run(
        self,
        experiment_id: Optional[str] = None,
        run_name: Optional[str] = None,
        parameters: Optional[Dict[str, Any]] = None
    ) -> str:
        """Start a new experiment run.
        
        Args:
            experiment_id: ID of the experiment (uses current if None)
            run_name: Name for this run
            parameters: Run parameters
            
        Returns:
            str: Run ID
        """
        if experiment_id is None:
            experiment_id = self.current_experiment_id
        
        if experiment_id is None:
            raise ValueError("No experiment ID provided and no current experiment set")
        
        run_id = str(uuid4())
        
        try:
            insert_query = """
            INSERT INTO experiments.experiment_runs
            (id, experiment_id, run_name, parameters, status)
            VALUES (%(id)s, %(experiment_id)s, %(run_name)s, %(parameters)s, %(status)s)
            """
            
            params = {
                'id': run_id,
                'experiment_id': experiment_id,
                'run_name': run_name,
                'parameters': json.dumps(parameters) if parameters else None,
                'status': 'running'
            }
            
            self.db_manager.execute_statement(insert_query, params)
            
            self.current_run_id = run_id
            logger.info(f"Started run '{run_name}' with ID: {run_id}")
            
        except Exception as e:
            logger.error(f"Failed to start run: {e}")
            raise
        
        return run_id
    
    def log_metrics(
        self,
        metrics: Dict[str, float],
        run_id: Optional[str] = None
    ) -> None:
        """Log metrics for a run.
        
        Args:
            metrics: Dictionary of metric names and values
            run_id: ID of the run (uses current if None)
        """
        if run_id is None:
            run_id = self.current_run_id
        
        if run_id is None:
            raise ValueError("No run ID provided and no current run set")
        
        try:
            # Get existing metrics
            query = "SELECT metrics FROM experiments.experiment_runs WHERE id = %(run_id)s"
            result = self.db_manager.execute_query(query, {'run_id': run_id})
            
            if result.empty:
                raise ValueError(f"Run {run_id} not found")
            
            existing_metrics = result.iloc[0]['metrics']
            if existing_metrics:
                all_metrics = json.loads(existing_metrics)
            else:
                all_metrics = {}
            
            # Update metrics
            all_metrics.update(metrics)
            
            # Save updated metrics
            update_query = """
            UPDATE experiments.experiment_runs
            SET metrics = %(metrics)s
            WHERE id = %(run_id)s
            """
            
            params = {
                'run_id': run_id,
                'metrics': json.dumps(all_metrics)
            }
            
            self.db_manager.execute_statement(update_query, params)
            
            logger.info(f"Logged metrics for run {run_id}: {metrics}")
            
        except Exception as e:
            logger.error(f"Failed to log metrics: {e}")
            raise
    
    def log_artifacts(
        self,
        artifacts: Dict[str, str],
        run_id: Optional[str] = None
    ) -> None:
        """Log artifact paths for a run.
        
        Args:
            artifacts: Dictionary of artifact names and file paths
            run_id: ID of the run (uses current if None)
        """
        if run_id is None:
            run_id = self.current_run_id
        
        if run_id is None:
            raise ValueError("No run ID provided and no current run set")
        
        try:
            # Get existing artifacts
            query = "SELECT artifacts FROM experiments.experiment_runs WHERE id = %(run_id)s"
            result = self.db_manager.execute_query(query, {'run_id': run_id})
            
            if result.empty:
                raise ValueError(f"Run {run_id} not found")
            
            existing_artifacts = result.iloc[0]['artifacts']
            if existing_artifacts:
                all_artifacts = json.loads(existing_artifacts)
            else:
                all_artifacts = {}
            
            # Update artifacts
            all_artifacts.update(artifacts)
            
            # Save updated artifacts
            update_query = """
            UPDATE experiments.experiment_runs
            SET artifacts = %(artifacts)s
            WHERE id = %(run_id)s
            """
            
            params = {
                'run_id': run_id,
                'artifacts': json.dumps(all_artifacts)
            }
            
            self.db_manager.execute_statement(update_query, params)
            
            logger.info(f"Logged artifacts for run {run_id}: {list(artifacts.keys())}")
            
        except Exception as e:
            logger.error(f"Failed to log artifacts: {e}")
            raise
    
    def end_run(
        self,
        run_id: Optional[str] = None,
        status: str = 'completed'
    ) -> None:
        """End a run.
        
        Args:
            run_id: ID of the run (uses current if None)
            status: Final status of the run
        """
        if run_id is None:
            run_id = self.current_run_id
        
        if run_id is None:
            raise ValueError("No run ID provided and no current run set")
        
        try:
            update_query = """
            UPDATE experiments.experiment_runs
            SET status = %(status)s, end_time = NOW()
            WHERE id = %(run_id)s
            """
            
            params = {
                'run_id': run_id,
                'status': status
            }
            
            self.db_manager.execute_statement(update_query, params)
            
            logger.info(f"Ended run {run_id} with status: {status}")
            
            # Clear current run if it matches
            if run_id == self.current_run_id:
                self.current_run_id = None
            
        except Exception as e:
            logger.error(f"Failed to end run: {e}")
            raise
    
    def get_experiments(self, limit: int = 50) -> pd.DataFrame:
        """Get list of experiments.
        
        Args:
            limit: Maximum number of experiments to return
            
        Returns:
            pd.DataFrame: List of experiments
        """
        query = """
        SELECT e.id, e.name, e.description, e.experiment_type, e.status, e.created_at,
               COUNT(r.id) as runs_count
        FROM experiments.experiments e
        LEFT JOIN experiments.experiment_runs r ON e.id = r.experiment_id
        GROUP BY e.id, e.name, e.description, e.experiment_type, e.status, e.created_at
        ORDER BY e.created_at DESC
        LIMIT %(limit)s
        """
        
        return self.db_manager.execute_query(query, {'limit': limit})
    
    def get_experiment_runs(self, experiment_id: str) -> pd.DataFrame:
        """Get runs for an experiment.
        
        Args:
            experiment_id: ID of the experiment
            
        Returns:
            pd.DataFrame: List of runs
        """
        query = """
        SELECT id, run_name, parameters, metrics, artifacts, status, 
               start_time, end_time
        FROM experiments.experiment_runs
        WHERE experiment_id = %(experiment_id)s
        ORDER BY start_time DESC
        """
        
        return self.db_manager.execute_query(query, {'experiment_id': experiment_id})
    
    def compare_runs(
        self, 
        run_ids: List[str], 
        metrics: Optional[List[str]] = None
    ) -> pd.DataFrame:
        """Compare multiple runs.
        
        Args:
            run_ids: List of run IDs to compare
            metrics: Specific metrics to compare (all if None)
            
        Returns:
            pd.DataFrame: Comparison results
        """
        if not run_ids:
            return pd.DataFrame()
        
        placeholders = ', '.join([f"%(run_id_{i})s" for i in range(len(run_ids))])
        query = f"""
        SELECT id, run_name, parameters, metrics, status
        FROM experiments.experiment_runs
        WHERE id IN ({placeholders})
        ORDER BY start_time
        """
        
        params = {f'run_id_{i}': run_id for i, run_id in enumerate(run_ids)}
        result = self.db_manager.execute_query(query, params)
        
        if result.empty:
            return pd.DataFrame()
        
        # Expand metrics into columns
        comparison_data = []
        for _, row in result.iterrows():
            row_data = {
                'run_id': row['id'],
                'run_name': row['run_name'],
                'status': row['status']
            }
            
            # Add parameters
            if row['parameters']:
                params_dict = json.loads(row['parameters'])
                for param_name, param_value in params_dict.items():
                    row_data[f'param_{param_name}'] = param_value
            
            # Add metrics
            if row['metrics']:
                metrics_dict = json.loads(row['metrics'])
                for metric_name, metric_value in metrics_dict.items():
                    if metrics is None or metric_name in metrics:
                        row_data[f'metric_{metric_name}'] = metric_value
            
            comparison_data.append(row_data)
        
        return pd.DataFrame(comparison_data)
    
    def get_best_run(
        self, 
        experiment_id: str, 
        metric: str, 
        maximize: bool = True
    ) -> Optional[Dict[str, Any]]:
        """Get the best run from an experiment based on a metric.
        
        Args:
            experiment_id: ID of the experiment
            metric: Metric to optimize
            maximize: Whether to maximize the metric (or minimize)
            
        Returns:
            Dict containing run information or None if no runs found
        """
        runs = self.get_experiment_runs(experiment_id)
        
        if runs.empty:
            return None
        
        best_run = None
        best_metric_value = float('-inf') if maximize else float('inf')
        
        for _, run in runs.iterrows():
            if run['metrics']:
                metrics_dict = json.loads(run['metrics'])
                if metric in metrics_dict:
                    metric_value = metrics_dict[metric]
                    
                    if maximize and metric_value > best_metric_value:
                        best_metric_value = metric_value
                        best_run = run.to_dict()
                    elif not maximize and metric_value < best_metric_value:
                        best_metric_value = metric_value
                        best_run = run.to_dict()
        
        return best_run
    
    def archive_experiment(self, experiment_id: str) -> None:
        """Archive an experiment.
        
        Args:
            experiment_id: ID of the experiment to archive
        """
        try:
            update_query = """
            UPDATE experiments.experiments
            SET status = 'archived'
            WHERE id = %(experiment_id)s
            """
            
            self.db_manager.execute_statement(update_query, {'experiment_id': experiment_id})
            logger.info(f"Archived experiment {experiment_id}")
            
        except Exception as e:
            logger.error(f"Failed to archive experiment: {e}")
            raise