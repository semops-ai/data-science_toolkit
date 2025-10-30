"""
Model prediction utilities with batch processing and tracking.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List, Union
from datetime import datetime
import json
from uuid import uuid4

from ..core.logging import get_logger
from ..data.database_manager import ExtendedDatabaseManager
from .registry import ModelRegistry

logger = get_logger(__name__)


class ModelPredictor:
    """Model prediction utility with database tracking."""
    
    def __init__(self, db_manager: Optional[ExtendedDatabaseManager] = None):
        """Initialize model predictor.
        
        Args:
            db_manager: Database manager instance
        """
        self.db_manager = db_manager or ExtendedDatabaseManager()
        self.model_registry = ModelRegistry(db_manager)
    
    def predict(
        self,
        model_id: str,
        input_data: Union[pd.DataFrame, np.ndarray, Dict[str, Any]],
        return_confidence: bool = False,
        save_predictions: bool = True,
        batch_id: Optional[str] = None
    ) -> Union[np.ndarray, Dict[str, Any]]:
        """Make predictions using a registered model.
        
        Args:
            model_id: ID of the registered model
            input_data: Input data for prediction
            return_confidence: Whether to return confidence scores
            save_predictions: Whether to save predictions to database
            batch_id: Optional batch ID for tracking
            
        Returns:
            Predictions array or dict with predictions and confidence
        """
        # Load model
        model, model_metadata = self.model_registry.load_model(model_id)
        
        # Prepare input data
        if isinstance(input_data, dict):
            input_df = pd.DataFrame([input_data])
            single_prediction = True
        elif isinstance(input_data, pd.DataFrame):
            input_df = input_data
            single_prediction = False
        else:
            input_df = pd.DataFrame(input_data)
            single_prediction = False
        
        logger.info(f"Making predictions for {len(input_df)} samples using model {model_metadata['name']}")
        
        # Make predictions
        predictions = model.predict(input_df)
        
        # Get confidence scores if available and requested
        confidence_scores = None
        if return_confidence and hasattr(model, 'predict_proba'):
            try:
                proba = model.predict_proba(input_df)
                confidence_scores = np.max(proba, axis=1)
            except Exception as e:
                logger.warning(f"Could not get confidence scores: {e}")
                confidence_scores = np.full(len(predictions), np.nan)
        
        # Save predictions to database if requested
        if save_predictions:
            self._save_predictions(
                model_id, input_df, predictions, confidence_scores, batch_id
            )
        
        # Return results
        if return_confidence:
            result = {
                'predictions': predictions[0] if single_prediction else predictions,
                'confidence_scores': confidence_scores[0] if single_prediction and confidence_scores is not None else confidence_scores,
                'model_info': model_metadata
            }
            return result
        else:
            return predictions[0] if single_prediction else predictions
    
    def batch_predict(
        self,
        model_id: str,
        input_data: pd.DataFrame,
        batch_size: int = 1000,
        return_confidence: bool = False,
        save_predictions: bool = True
    ) -> Dict[str, Any]:
        """Make batch predictions with progress tracking.
        
        Args:
            model_id: ID of the registered model
            input_data: Input DataFrame
            batch_size: Size of each batch
            return_confidence: Whether to return confidence scores
            save_predictions: Whether to save predictions to database
            
        Returns:
            Dict containing predictions and metadata
        """
        batch_id = str(uuid4())
        logger.info(f"Starting batch prediction for {len(input_data)} samples")
        
        all_predictions = []
        all_confidences = [] if return_confidence else None
        
        # Process in batches
        for i in range(0, len(input_data), batch_size):
            batch_data = input_data.iloc[i:i + batch_size]
            
            logger.info(f"Processing batch {i // batch_size + 1}, samples {i} to {min(i + batch_size, len(input_data))}")
            
            batch_result = self.predict(
                model_id=model_id,
                input_data=batch_data,
                return_confidence=return_confidence,
                save_predictions=save_predictions,
                batch_id=batch_id
            )
            
            if return_confidence:
                all_predictions.extend(batch_result['predictions'])
                if batch_result['confidence_scores'] is not None:
                    all_confidences.extend(batch_result['confidence_scores'])
            else:
                all_predictions.extend(batch_result)
        
        result = {
            'predictions': np.array(all_predictions),
            'batch_id': batch_id,
            'total_samples': len(input_data),
            'batch_size': batch_size
        }
        
        if return_confidence and all_confidences:
            result['confidence_scores'] = np.array(all_confidences)
        
        logger.info(f"Batch prediction completed. Batch ID: {batch_id}")
        
        return result
    
    def predict_from_file(
        self,
        model_id: str,
        input_file_path: str,
        output_file_path: Optional[str] = None,
        return_confidence: bool = False,
        batch_size: int = 1000
    ) -> str:
        """Make predictions from a file and optionally save results.
        
        Args:
            model_id: ID of the registered model
            input_file_path: Path to input CSV file
            output_file_path: Path to save predictions CSV
            return_confidence: Whether to include confidence scores
            batch_size: Batch size for processing
            
        Returns:
            Path to output file or batch_id if no output file specified
        """
        # Load input data
        input_data = pd.read_csv(input_file_path)
        logger.info(f"Loaded {len(input_data)} samples from {input_file_path}")
        
        # Make predictions
        results = self.batch_predict(
            model_id=model_id,
            input_data=input_data,
            batch_size=batch_size,
            return_confidence=return_confidence,
            save_predictions=True
        )
        
        # Prepare output DataFrame
        output_data = input_data.copy()
        output_data['prediction'] = results['predictions']
        
        if 'confidence_scores' in results:
            output_data['confidence_score'] = results['confidence_scores']
        
        output_data['prediction_timestamp'] = datetime.now()
        output_data['model_id'] = model_id
        output_data['batch_id'] = results['batch_id']
        
        # Save to file if path provided
        if output_file_path:
            output_data.to_csv(output_file_path, index=False)
            logger.info(f"Saved predictions to {output_file_path}")
            return output_file_path
        else:
            return results['batch_id']
    
    def get_prediction_history(
        self, 
        model_id: Optional[str] = None,
        batch_id: Optional[str] = None,
        limit: int = 1000
    ) -> pd.DataFrame:
        """Get prediction history from database.
        
        Args:
            model_id: Optional model ID filter
            batch_id: Optional batch ID filter
            limit: Maximum number of records to return
            
        Returns:
            pd.DataFrame: Prediction history
        """
        query = """
        SELECT id, model_id, input_data, prediction, confidence_score, 
               prediction_date, batch_id
        FROM models.predictions
        WHERE 1=1
        """
        params = {}
        
        if model_id:
            query += " AND model_id = %(model_id)s"
            params['model_id'] = model_id
        
        if batch_id:
            query += " AND batch_id = %(batch_id)s"
            params['batch_id'] = batch_id
        
        query += " ORDER BY prediction_date DESC LIMIT %(limit)s"
        params['limit'] = limit
        
        return self.db_manager.execute_query(query, params)
    
    def get_model_usage_stats(self, model_id: str) -> Dict[str, Any]:
        """Get usage statistics for a model.
        
        Args:
            model_id: Model ID
            
        Returns:
            Dict containing usage statistics
        """
        stats = {}
        
        # Total predictions
        total_query = """
        SELECT COUNT(*) as total_predictions
        FROM models.predictions
        WHERE model_id = %(model_id)s
        """
        total_result = self.db_manager.execute_query(total_query, {'model_id': model_id})
        stats['total_predictions'] = int(total_result.iloc[0]['total_predictions'])
        
        # Predictions by date
        daily_query = """
        SELECT DATE(prediction_date) as prediction_date, COUNT(*) as daily_count
        FROM models.predictions
        WHERE model_id = %(model_id)s
        AND prediction_date >= NOW() - INTERVAL '30 days'
        GROUP BY DATE(prediction_date)
        ORDER BY prediction_date DESC
        """
        daily_result = self.db_manager.execute_query(daily_query, {'model_id': model_id})
        stats['daily_usage'] = daily_result.to_dict('records')
        
        # Average confidence score
        confidence_query = """
        SELECT AVG(confidence_score) as avg_confidence
        FROM models.predictions
        WHERE model_id = %(model_id)s
        AND confidence_score IS NOT NULL
        """
        confidence_result = self.db_manager.execute_query(confidence_query, {'model_id': model_id})
        if not confidence_result.empty and confidence_result.iloc[0]['avg_confidence'] is not None:
            stats['avg_confidence'] = float(confidence_result.iloc[0]['avg_confidence'])
        else:
            stats['avg_confidence'] = None
        
        # Recent batches
        batch_query = """
        SELECT batch_id, COUNT(*) as batch_size, MIN(prediction_date) as batch_start
        FROM models.predictions
        WHERE model_id = %(model_id)s
        AND batch_id IS NOT NULL
        GROUP BY batch_id
        ORDER BY batch_start DESC
        LIMIT 10
        """
        batch_result = self.db_manager.execute_query(batch_query, {'model_id': model_id})
        stats['recent_batches'] = batch_result.to_dict('records')
        
        return stats
    
    def _save_predictions(
        self,
        model_id: str,
        input_data: pd.DataFrame,
        predictions: np.ndarray,
        confidence_scores: Optional[np.ndarray],
        batch_id: Optional[str]
    ) -> None:
        """Save predictions to database."""
        try:
            for i, (_, row) in enumerate(input_data.iterrows()):
                prediction_id = str(uuid4())
                
                # Prepare input data (limit size)
                input_dict = row.to_dict()
                input_json = json.dumps(input_dict)
                if len(input_json) > 10000:  # Limit input data size
                    input_json = json.dumps({'note': 'Input data too large to store'})
                
                # Prepare prediction
                pred_value = predictions[i]
                if isinstance(pred_value, np.ndarray):
                    pred_json = json.dumps(pred_value.tolist())
                else:
                    pred_json = json.dumps(float(pred_value) if np.isscalar(pred_value) else pred_value)
                
                # Get confidence score
                confidence = confidence_scores[i] if confidence_scores is not None else None
                if confidence is not None and np.isnan(confidence):
                    confidence = None
                
                insert_query = """
                INSERT INTO models.predictions
                (id, model_id, input_data, prediction, confidence_score, batch_id)
                VALUES (%(id)s, %(model_id)s, %(input_data)s, %(prediction)s, %(confidence_score)s, %(batch_id)s)
                """
                
                params = {
                    'id': prediction_id,
                    'model_id': model_id,
                    'input_data': input_json,
                    'prediction': pred_json,
                    'confidence_score': confidence,
                    'batch_id': batch_id
                }
                
                self.db_manager.execute_statement(insert_query, params)
        
        except Exception as e:
            logger.warning(f"Could not save predictions to database: {e}")