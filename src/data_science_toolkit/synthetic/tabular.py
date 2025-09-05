"""
Tabular synthetic data generation using SDV.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List, Union
from pathlib import Path

# SDV imports
from sdv.single_table import (
    CTGANSynthesizer, 
    TVAESynthesizer, 
    GaussianCopulaSynthesizer,
    CopulaGANSynthesizer
)
from sdv.metadata import SingleTableMetadata
from sdv.evaluation.single_table import evaluate_quality

from ..core.logging import get_logger

logger = get_logger(__name__)


class TabularSynthesizer:
    """Specialized tabular synthetic data generator using SDV."""
    
    def __init__(self, model_type: str = "ctgan", random_seed: int = 42):
        """Initialize tabular synthesizer.
        
        Args:
            model_type: Type of SDV model ('ctgan', 'tvae', 'gaussian_copula', 'copula_gan')
            random_seed: Random seed for reproducibility
        """
        self.model_type = model_type
        self.random_seed = random_seed
        self.synthesizer = None
        self.metadata = None
        self.original_data = None
        
        logger.info(f"Initialized TabularSynthesizer with model: {model_type}")
    
    def fit(
        self, 
        data: pd.DataFrame, 
        metadata_config: Optional[Dict[str, Any]] = None,
        **model_kwargs
    ) -> None:
        """Fit the synthesizer on training data.
        
        Args:
            data: Training data
            metadata_config: Optional metadata configuration
            **model_kwargs: Additional arguments for the model
        """
        logger.info(f"Fitting {self.model_type} on {len(data)} rows, {len(data.columns)} columns")
        
        self.original_data = data.copy()
        
        # Create metadata
        if metadata_config:
            self.metadata = SingleTableMetadata.load_from_dict(metadata_config)
        else:
            self.metadata = SingleTableMetadata()
            self.metadata.detect_from_dataframe(data)
        
        # Initialize synthesizer
        synthesizer_classes = {
            "ctgan": CTGANSynthesizer,
            "tvae": TVAESynthesizer,
            "gaussian_copula": GaussianCopulaSynthesizer,
            "copula_gan": CopulaGANSynthesizer,
        }
        
        if self.model_type not in synthesizer_classes:
            raise ValueError(f"Unknown model type: {self.model_type}")
        
        SynthesizerClass = synthesizer_classes[self.model_type]
        
        # Set default parameters based on model type
        default_kwargs = self._get_default_model_kwargs()
        default_kwargs.update(model_kwargs)
        
        self.synthesizer = SynthesizerClass(
            metadata=self.metadata,
            **default_kwargs
        )
        
        # Fit the model
        self.synthesizer.fit(data)
        
        logger.info(f"Successfully fitted {self.model_type} synthesizer")
    
    def sample(self, num_rows: int, **sample_kwargs) -> pd.DataFrame:
        """Generate synthetic samples.
        
        Args:
            num_rows: Number of rows to generate
            **sample_kwargs: Additional sampling arguments
            
        Returns:
            pd.DataFrame: Synthetic data
        """
        if self.synthesizer is None:
            raise ValueError("Synthesizer not fitted. Call fit() first.")
        
        logger.info(f"Generating {num_rows} synthetic samples")
        
        synthetic_data = self.synthesizer.sample(
            num_rows=num_rows,
            **sample_kwargs
        )
        
        return synthetic_data
    
    def sample_with_conditions(
        self, 
        conditions: Dict[str, Any], 
        num_rows: int,
        max_tries: int = 100
    ) -> pd.DataFrame:
        """Generate synthetic samples with specified conditions.
        
        Args:
            conditions: Conditions to apply (column -> value mapping)
            num_rows: Number of rows to generate
            max_tries: Maximum attempts to meet conditions
            
        Returns:
            pd.DataFrame: Synthetic data meeting conditions
        """
        if self.synthesizer is None:
            raise ValueError("Synthesizer not fitted. Call fit() first.")
        
        logger.info(f"Generating {num_rows} conditional synthetic samples")
        
        # For SDV v1.0+, use conditional sampling if supported
        try:
            if hasattr(self.synthesizer, 'sample_conditions'):
                synthetic_data = self.synthesizer.sample_conditions(
                    conditions=[conditions] * num_rows
                )
            else:
                # Fallback: generate more data and filter
                synthetic_data = self._sample_with_rejection(conditions, num_rows, max_tries)
        except Exception as e:
            logger.warning(f"Conditional sampling failed: {e}, using rejection sampling")
            synthetic_data = self._sample_with_rejection(conditions, num_rows, max_tries)
        
        return synthetic_data
    
    def evaluate_quality(self, synthetic_data: pd.DataFrame) -> Dict[str, Any]:
        """Evaluate the quality of synthetic data against original data.
        
        Args:
            synthetic_data: Generated synthetic data
            
        Returns:
            Dict containing quality metrics
        """
        if self.original_data is None:
            raise ValueError("Original data not available for comparison")
        
        logger.info("Evaluating synthetic data quality")
        
        try:
            # Use SDV's built-in evaluation
            quality_report = evaluate_quality(
                real_data=self.original_data,
                synthetic_data=synthetic_data,
                metadata=self.metadata
            )
            
            return {
                "overall_score": quality_report.get_score(),
                "column_shapes": quality_report.get_details(property_name='Column Shapes'),
                "column_pair_trends": quality_report.get_details(property_name='Column Pair Trends'),
                "report": quality_report
            }
            
        except Exception as e:
            logger.warning(f"SDV evaluation failed: {e}, using basic evaluation")
            return self._basic_quality_evaluation(synthetic_data)
    
    def save_synthesizer(self, file_path: Union[str, Path]) -> None:
        """Save the fitted synthesizer to disk.
        
        Args:
            file_path: Path to save the synthesizer
        """
        if self.synthesizer is None:
            raise ValueError("Synthesizer not fitted. Call fit() first.")
        
        file_path = Path(file_path)
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        self.synthesizer.save(str(file_path))
        logger.info(f"Saved synthesizer to {file_path}")
    
    def load_synthesizer(self, file_path: Union[str, Path]) -> None:
        """Load a fitted synthesizer from disk.
        
        Args:
            file_path: Path to the saved synthesizer
        """
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"Synthesizer file not found: {file_path}")
        
        # Determine synthesizer class
        synthesizer_classes = {
            "ctgan": CTGANSynthesizer,
            "tvae": TVAESynthesizer,
            "gaussian_copula": GaussianCopulaSynthesizer,
            "copula_gan": CopulaGANSynthesizer,
        }
        
        SynthesizerClass = synthesizer_classes[self.model_type]
        self.synthesizer = SynthesizerClass.load(str(file_path))
        
        logger.info(f"Loaded synthesizer from {file_path}")
    
    def get_metadata_info(self) -> Dict[str, Any]:
        """Get information about the detected metadata.
        
        Returns:
            Dict containing metadata information
        """
        if self.metadata is None:
            return {}
        
        return {
            "columns": list(self.metadata.columns.keys()),
            "primary_key": getattr(self.metadata, 'primary_key', None),
            "column_types": {
                col: info.get('sdtype', 'unknown') 
                for col, info in self.metadata.columns.items()
            },
        }
    
    def _get_default_model_kwargs(self) -> Dict[str, Any]:
        """Get default parameters for each model type."""
        defaults = {
            "ctgan": {
                "epochs": 300,
                "batch_size": 500,
                "discriminator_steps": 1,
                "generator_steps": 1,
                "enforce_min_max_values": True,
                "enforce_rounding": True,
            },
            "tvae": {
                "epochs": 300,
                "batch_size": 500,
                "compress_dims": (128, 128),
                "decompress_dims": (128, 128),
                "enforce_min_max_values": True,
                "enforce_rounding": True,
            },
            "gaussian_copula": {
                "enforce_min_max_values": True,
                "enforce_rounding": True,
            },
            "copula_gan": {
                "epochs": 300,
                "batch_size": 500,
                "enforce_min_max_values": True,
                "enforce_rounding": True,
            },
        }
        
        return defaults.get(self.model_type, {})
    
    def _sample_with_rejection(
        self, 
        conditions: Dict[str, Any], 
        num_rows: int, 
        max_tries: int
    ) -> pd.DataFrame:
        """Sample with rejection method for conditional generation."""
        attempts = 0
        collected_samples = []
        
        while len(collected_samples) < num_rows and attempts < max_tries:
            # Generate a batch of samples
            batch_size = min(num_rows * 2, 1000)  # Generate extra to account for rejections
            batch_samples = self.synthesizer.sample(num_rows=batch_size)
            
            # Filter based on conditions
            mask = pd.Series([True] * len(batch_samples))
            
            for column, value in conditions.items():
                if column in batch_samples.columns:
                    if isinstance(value, (list, tuple)):
                        mask &= batch_samples[column].isin(value)
                    else:
                        mask &= (batch_samples[column] == value)
            
            valid_samples = batch_samples[mask]
            collected_samples.append(valid_samples)
            
            attempts += 1
        
        if collected_samples:
            result = pd.concat(collected_samples, ignore_index=True)
            return result.head(num_rows)  # Return only requested number
        else:
            logger.warning("Could not generate samples meeting conditions")
            return pd.DataFrame()  # Return empty DataFrame
    
    def _basic_quality_evaluation(self, synthetic_data: pd.DataFrame) -> Dict[str, Any]:
        """Basic quality evaluation when SDV evaluation fails."""
        evaluation = {
            "overall_score": 0.0,
            "column_shapes": {},
            "column_pair_trends": {},
            "basic_stats": {}
        }
        
        try:
            # Compare basic statistics
            for column in self.original_data.columns:
                if column in synthetic_data.columns:
                    if self.original_data[column].dtype in ['int64', 'float64']:
                        # Numeric column comparison
                        orig_mean = self.original_data[column].mean()
                        synth_mean = synthetic_data[column].mean()
                        orig_std = self.original_data[column].std()
                        synth_std = synthetic_data[column].std()
                        
                        mean_diff = abs(orig_mean - synth_mean) / abs(orig_mean) if orig_mean != 0 else 0
                        std_diff = abs(orig_std - synth_std) / abs(orig_std) if orig_std != 0 else 0
                        
                        evaluation["basic_stats"][column] = {
                            "mean_similarity": max(0, 1 - mean_diff),
                            "std_similarity": max(0, 1 - std_diff),
                        }
                    else:
                        # Categorical column comparison
                        orig_dist = self.original_data[column].value_counts(normalize=True)
                        synth_dist = synthetic_data[column].value_counts(normalize=True)
                        
                        # Simple overlap measure
                        common_values = set(orig_dist.index) & set(synth_dist.index)
                        overlap_score = len(common_values) / len(set(orig_dist.index) | set(synth_dist.index))
                        
                        evaluation["basic_stats"][column] = {
                            "value_overlap": overlap_score
                        }
            
            # Calculate overall score as average of individual scores
            scores = []
            for col_stats in evaluation["basic_stats"].values():
                scores.extend(col_stats.values())
            
            evaluation["overall_score"] = np.mean(scores) if scores else 0.0
            
        except Exception as e:
            logger.error(f"Basic evaluation failed: {e}")
        
        return evaluation