"""
Extended database management with schema operations and data tracking.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional, Union, Tuple
from uuid import uuid4
from datetime import datetime, date
import json

from ..core.database import DatabaseManager as CoreDatabaseManager
from ..core.logging import get_logger

logger = get_logger(__name__)


class ExtendedDatabaseManager(CoreDatabaseManager):
    """Extended database manager with schema operations and data tracking."""
    
    def __init__(self, *args, **kwargs):
        """Initialize extended database manager."""
        super().__init__(*args, **kwargs)
        self._ensure_schemas_exist()
    
    def _ensure_schemas_exist(self) -> None:
        """Ensure all required schemas and tables exist."""
        try:
            # Check if schemas exist
            schema_check_query = """
            SELECT schema_name 
            FROM information_schema.schemata 
            WHERE schema_name IN ('analytics', 'synthetic', 'models', 'experiments')
            """
            existing_schemas = self.execute_query(schema_check_query)['schema_name'].tolist()
            
            required_schemas = ['analytics', 'synthetic', 'models', 'experiments']
            missing_schemas = set(required_schemas) - set(existing_schemas)
            
            if missing_schemas:
                logger.warning(f"Missing schemas: {missing_schemas}. Please run SQL initialization scripts.")
        except Exception as e:
            logger.warning(f"Could not verify schemas: {e}")
    
    # Analytics Schema Operations
    def register_dataset(
        self, 
        name: str, 
        description: str,
        source_type: str,
        source_path: Optional[str] = None,
        schema_info: Optional[Dict[str, Any]] = None,
        profile_info: Optional[Dict[str, Any]] = None
    ) -> str:
        """Register a dataset in the analytics schema.
        
        Args:
            name: Dataset name
            description: Dataset description
            source_type: Type of source (file, api, database, etc.)
            source_path: Path to the source
            schema_info: Schema information (columns, types, etc.)
            profile_info: Profile information summary
            
        Returns:
            str: Dataset ID
        """
        dataset_id = str(uuid4())
        
        insert_query = """
        INSERT INTO analytics.datasets 
        (id, name, description, source_type, source_path, schema_info, profile_info)
        VALUES (%(id)s, %(name)s, %(description)s, %(source_type)s, %(source_path)s, %(schema_info)s, %(profile_info)s)
        """
        
        params = {
            'id': dataset_id,
            'name': name,
            'description': description,
            'source_type': source_type,
            'source_path': source_path,
            'schema_info': json.dumps(schema_info) if schema_info else None,
            'profile_info': json.dumps(profile_info) if profile_info else None,
        }
        
        self.execute_statement(insert_query, params)
        logger.info(f"Registered dataset '{name}' with ID: {dataset_id}")
        
        return dataset_id
    
    def save_quality_report(
        self,
        dataset_id: str,
        quality_metrics: Dict[str, Any],
        report_date: Optional[date] = None
    ) -> str:
        """Save data quality report.
        
        Args:
            dataset_id: ID of the dataset
            quality_metrics: Quality metrics from profiler
            report_date: Date of the report
            
        Returns:
            str: Report ID
        """
        report_id = str(uuid4())
        report_date = report_date or date.today()
        
        insert_query = """
        INSERT INTO analytics.data_quality_reports
        (id, dataset_id, report_date, quality_score, completeness_score, 
         consistency_score, validity_score, uniqueness_score, issues, recommendations)
        VALUES (%(id)s, %(dataset_id)s, %(report_date)s, %(quality_score)s, 
                %(completeness_score)s, %(consistency_score)s, %(validity_score)s, 
                %(uniqueness_score)s, %(issues)s, %(recommendations)s)
        """
        
        params = {
            'id': report_id,
            'dataset_id': dataset_id,
            'report_date': report_date,
            'quality_score': quality_metrics.get('overall_score'),
            'completeness_score': quality_metrics.get('completeness', {}).get('score'),
            'consistency_score': quality_metrics.get('consistency', {}).get('score'),
            'validity_score': quality_metrics.get('validity', {}).get('score'),
            'uniqueness_score': quality_metrics.get('uniqueness', {}).get('score'),
            'issues': json.dumps(quality_metrics.get('issues', [])),
            'recommendations': json.dumps(quality_metrics.get('recommendations', [])),
        }
        
        self.execute_statement(insert_query, params)
        logger.info(f"Saved quality report for dataset {dataset_id}")
        
        return report_id
    
    def save_profile_report(
        self,
        dataset_id: str,
        report_type: str,
        report_path: Optional[str] = None,
        summary_stats: Optional[Dict[str, Any]] = None,
        column_info: Optional[Dict[str, Any]] = None,
        correlations: Optional[Dict[str, Any]] = None
    ) -> str:
        """Save profile report metadata.
        
        Args:
            dataset_id: ID of the dataset
            report_type: Type of report (comprehensive, minimal, custom)
            report_path: Path to the saved HTML report
            summary_stats: Summary statistics
            column_info: Column information
            correlations: Correlation information
            
        Returns:
            str: Profile report ID
        """
        report_id = str(uuid4())
        
        insert_query = """
        INSERT INTO analytics.profile_reports
        (id, dataset_id, report_type, report_path, summary_stats, column_info, correlations)
        VALUES (%(id)s, %(dataset_id)s, %(report_type)s, %(report_path)s, 
                %(summary_stats)s, %(column_info)s, %(correlations)s)
        """
        
        params = {
            'id': report_id,
            'dataset_id': dataset_id,
            'report_type': report_type,
            'report_path': report_path,
            'summary_stats': json.dumps(summary_stats) if summary_stats else None,
            'column_info': json.dumps(column_info) if column_info else None,
            'correlations': json.dumps(correlations) if correlations else None,
        }
        
        self.execute_statement(insert_query, params)
        logger.info(f"Saved profile report for dataset {dataset_id}")
        
        return report_id
    
    # Synthetic Data Operations
    def create_generation_project(
        self,
        name: str,
        description: str,
        project_type: str,
        configuration: Dict[str, Any],
        base_dataset_id: Optional[str] = None
    ) -> str:
        """Create a synthetic data generation project.
        
        Args:
            name: Project name
            description: Project description
            project_type: Type (template, learned, scenario)
            configuration: Generation configuration
            base_dataset_id: Optional base dataset ID
            
        Returns:
            str: Project ID
        """
        project_id = str(uuid4())
        
        insert_query = """
        INSERT INTO synthetic.generation_projects
        (id, name, description, project_type, base_dataset_id, configuration)
        VALUES (%(id)s, %(name)s, %(description)s, %(project_type)s, %(base_dataset_id)s, %(configuration)s)
        """
        
        params = {
            'id': project_id,
            'name': name,
            'description': description,
            'project_type': project_type,
            'base_dataset_id': base_dataset_id,
            'configuration': json.dumps(configuration),
        }
        
        self.execute_statement(insert_query, params)
        logger.info(f"Created generation project '{name}' with ID: {project_id}")
        
        return project_id
    
    def register_generated_dataset(
        self,
        project_id: str,
        name: str,
        num_rows: int,
        generation_method: str,
        storage_path: str,
        quality_score: Optional[float] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """Register a generated synthetic dataset.
        
        Args:
            project_id: Parent project ID
            name: Dataset name
            num_rows: Number of generated rows
            generation_method: Method used for generation
            storage_path: Path where dataset is stored
            quality_score: Quality score if available
            metadata: Additional metadata
            
        Returns:
            str: Generated dataset ID
        """
        dataset_id = str(uuid4())
        
        insert_query = """
        INSERT INTO synthetic.generated_datasets
        (id, project_id, name, num_rows, generation_method, quality_score, storage_path, metadata)
        VALUES (%(id)s, %(project_id)s, %(name)s, %(num_rows)s, %(generation_method)s, 
                %(quality_score)s, %(storage_path)s, %(metadata)s)
        """
        
        params = {
            'id': dataset_id,
            'project_id': project_id,
            'name': name,
            'num_rows': num_rows,
            'generation_method': generation_method,
            'quality_score': quality_score,
            'storage_path': storage_path,
            'metadata': json.dumps(metadata) if metadata else None,
        }
        
        self.execute_statement(insert_query, params)
        logger.info(f"Registered generated dataset '{name}' with {num_rows} rows")
        
        return dataset_id
    
    def save_scenario(
        self,
        name: str,
        description: str,
        scenario_type: str,
        parameters: Dict[str, Any],
        base_metrics: Optional[Dict[str, Any]] = None
    ) -> str:
        """Save a business scenario configuration.
        
        Args:
            name: Scenario name
            description: Scenario description  
            scenario_type: Type of scenario
            parameters: Scenario parameters
            base_metrics: Base metrics
            
        Returns:
            str: Scenario ID
        """
        scenario_id = str(uuid4())
        
        insert_query = """
        INSERT INTO synthetic.scenarios
        (id, name, description, scenario_type, parameters, base_metrics)
        VALUES (%(id)s, %(name)s, %(description)s, %(scenario_type)s, %(parameters)s, %(base_metrics)s)
        """
        
        params = {
            'id': scenario_id,
            'name': name,
            'description': description,
            'scenario_type': scenario_type,
            'parameters': json.dumps(parameters),
            'base_metrics': json.dumps(base_metrics) if base_metrics else None,
        }
        
        self.execute_statement(insert_query, params)
        logger.info(f"Saved scenario '{name}' with ID: {scenario_id}")
        
        return scenario_id
    
    def save_scenario_run(
        self,
        scenario_id: str,
        run_date: date,
        components: Dict[str, Any],
        results_summary: Dict[str, Any],
        output_paths: Dict[str, str],
        validation_results: Optional[Dict[str, Any]] = None
    ) -> str:
        """Save results of a scenario run.
        
        Args:
            scenario_id: Parent scenario ID
            run_date: Date of the run
            components: Components that were generated
            results_summary: Summary of results
            output_paths: Paths to output files
            validation_results: Validation results if available
            
        Returns:
            str: Scenario run ID
        """
        run_id = str(uuid4())
        
        insert_query = """
        INSERT INTO synthetic.scenario_runs
        (id, scenario_id, run_date, components, results_summary, validation_results, output_paths)
        VALUES (%(id)s, %(scenario_id)s, %(run_date)s, %(components)s, 
                %(results_summary)s, %(validation_results)s, %(output_paths)s)
        """
        
        params = {
            'id': run_id,
            'scenario_id': scenario_id,
            'run_date': run_date,
            'components': json.dumps(components),
            'results_summary': json.dumps(results_summary),
            'validation_results': json.dumps(validation_results) if validation_results else None,
            'output_paths': json.dumps(output_paths),
        }
        
        self.execute_statement(insert_query, params)
        logger.info(f"Saved scenario run for scenario {scenario_id}")
        
        return run_id
    
    # Query Methods
    def get_datasets(self, limit: int = 50) -> pd.DataFrame:
        """Get list of registered datasets."""
        query = """
        SELECT id, name, description, source_type, source_path, created_at
        FROM analytics.datasets
        ORDER BY created_at DESC
        LIMIT %(limit)s
        """
        return self.execute_query(query, {'limit': limit})
    
    def get_dataset_quality_history(self, dataset_id: str) -> pd.DataFrame:
        """Get quality report history for a dataset."""
        query = """
        SELECT report_date, quality_score, completeness_score, consistency_score,
               validity_score, uniqueness_score, created_at
        FROM analytics.data_quality_reports
        WHERE dataset_id = %(dataset_id)s
        ORDER BY report_date DESC
        """
        return self.execute_query(query, {'dataset_id': dataset_id})
    
    def get_generation_projects(self, limit: int = 50) -> pd.DataFrame:
        """Get list of synthetic data generation projects."""
        query = """
        SELECT p.id, p.name, p.description, p.project_type, p.created_at,
               COUNT(g.id) as generated_datasets_count
        FROM synthetic.generation_projects p
        LEFT JOIN synthetic.generated_datasets g ON p.id = g.project_id
        GROUP BY p.id, p.name, p.description, p.project_type, p.created_at
        ORDER BY p.created_at DESC
        LIMIT %(limit)s
        """
        return self.execute_query(query, {'limit': limit})
    
    def get_scenarios(self, limit: int = 50) -> pd.DataFrame:
        """Get list of scenarios."""
        query = """
        SELECT s.id, s.name, s.description, s.scenario_type, s.created_at,
               COUNT(r.id) as runs_count
        FROM synthetic.scenarios s
        LEFT JOIN synthetic.scenario_runs r ON s.id = r.scenario_id
        GROUP BY s.id, s.name, s.description, s.scenario_type, s.created_at
        ORDER BY s.created_at DESC
        LIMIT %(limit)s
        """
        return self.execute_query(query, {'limit': limit})
    
    def get_dashboard_stats(self) -> Dict[str, Any]:
        """Get dashboard statistics."""
        stats = {}
        
        try:
            # Dataset counts
            dataset_count = self.execute_query("SELECT COUNT(*) as count FROM analytics.datasets")
            stats['total_datasets'] = int(dataset_count.iloc[0]['count'])
            
            # Quality reports
            quality_count = self.execute_query("SELECT COUNT(*) as count FROM analytics.data_quality_reports")
            stats['quality_reports'] = int(quality_count.iloc[0]['count'])
            
            # Average quality score
            avg_quality = self.execute_query("""
                SELECT AVG(quality_score) as avg_score 
                FROM analytics.data_quality_reports 
                WHERE quality_score IS NOT NULL
            """)
            if not avg_quality.empty and avg_quality.iloc[0]['avg_score'] is not None:
                stats['avg_quality_score'] = float(avg_quality.iloc[0]['avg_score'])
            else:
                stats['avg_quality_score'] = 0.0
            
            # Generation projects
            project_count = self.execute_query("SELECT COUNT(*) as count FROM synthetic.generation_projects")
            stats['generation_projects'] = int(project_count.iloc[0]['count'])
            
            # Generated datasets
            generated_count = self.execute_query("SELECT COUNT(*) as count FROM synthetic.generated_datasets")
            stats['generated_datasets'] = int(generated_count.iloc[0]['count'])
            
            # Scenarios
            scenario_count = self.execute_query("SELECT COUNT(*) as count FROM synthetic.scenarios")
            stats['scenarios'] = int(scenario_count.iloc[0]['count'])
            
        except Exception as e:
            logger.error(f"Error getting dashboard stats: {e}")
            # Return defaults
            stats = {
                'total_datasets': 0,
                'quality_reports': 0,
                'avg_quality_score': 0.0,
                'generation_projects': 0,
                'generated_datasets': 0,
                'scenarios': 0,
            }
        
        return stats