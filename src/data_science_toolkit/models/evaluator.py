"""
Model evaluation utilities.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    mean_squared_error, mean_absolute_error, r2_score,
    confusion_matrix, classification_report,
    roc_curve, auc, precision_recall_curve
)
from sklearn.base import ClassifierMixin, RegressorMixin

from ..core.logging import get_logger

logger = get_logger(__name__)


class ModelEvaluator:
    """Comprehensive model evaluation utility."""
    
    def __init__(self):
        """Initialize model evaluator."""
        pass
    
    def evaluate_classifier(
        self,
        y_true: np.ndarray,
        y_pred: np.ndarray,
        y_proba: Optional[np.ndarray] = None,
        class_names: Optional[List[str]] = None,
        plot: bool = True
    ) -> Dict[str, Any]:
        """Comprehensive classifier evaluation.
        
        Args:
            y_true: True labels
            y_pred: Predicted labels
            y_proba: Prediction probabilities (for binary classification)
            class_names: Names of classes
            plot: Whether to generate plots
            
        Returns:
            Dict containing evaluation metrics
        """
        results = {}
        
        # Basic metrics
        results['accuracy'] = accuracy_score(y_true, y_pred)
        results['precision'] = precision_score(y_true, y_pred, average='weighted')
        results['recall'] = recall_score(y_true, y_pred, average='weighted')
        results['f1'] = f1_score(y_true, y_pred, average='weighted')
        
        # Classification report
        report = classification_report(y_true, y_pred, target_names=class_names, output_dict=True)
        results['classification_report'] = report
        
        # Confusion matrix
        cm = confusion_matrix(y_true, y_pred)
        results['confusion_matrix'] = cm
        
        # For binary classification, add ROC and PR curves
        if len(np.unique(y_true)) == 2 and y_proba is not None:
            if y_proba.ndim == 2:
                y_proba = y_proba[:, 1]  # Take positive class probability
            
            # ROC curve
            fpr, tpr, _ = roc_curve(y_true, y_proba)
            roc_auc = auc(fpr, tpr)
            results['roc_auc'] = roc_auc
            results['roc_curve'] = {'fpr': fpr, 'tpr': tpr}
            
            # Precision-Recall curve
            precision, recall, _ = precision_recall_curve(y_true, y_proba)
            pr_auc = auc(recall, precision)
            results['pr_auc'] = pr_auc
            results['pr_curve'] = {'precision': precision, 'recall': recall}
        
        # Generate plots if requested
        if plot:
            self._plot_classification_results(results, class_names)
        
        logger.info(f"Classification evaluation completed. Accuracy: {results['accuracy']:.3f}")
        
        return results
    
    def evaluate_regressor(
        self,
        y_true: np.ndarray,
        y_pred: np.ndarray,
        plot: bool = True
    ) -> Dict[str, Any]:
        """Comprehensive regressor evaluation.
        
        Args:
            y_true: True values
            y_pred: Predicted values
            plot: Whether to generate plots
            
        Returns:
            Dict containing evaluation metrics
        """
        results = {}
        
        # Basic metrics
        results['mse'] = mean_squared_error(y_true, y_pred)
        results['rmse'] = np.sqrt(results['mse'])
        results['mae'] = mean_absolute_error(y_true, y_pred)
        results['r2'] = r2_score(y_true, y_pred)
        
        # Additional metrics
        results['mean_absolute_percentage_error'] = np.mean(np.abs((y_true - y_pred) / y_true)) * 100
        
        # Residuals
        residuals = y_true - y_pred
        results['residuals'] = {
            'mean': np.mean(residuals),
            'std': np.std(residuals),
            'min': np.min(residuals),
            'max': np.max(residuals)
        }
        
        # Generate plots if requested
        if plot:
            self._plot_regression_results(y_true, y_pred, residuals)
        
        logger.info(f"Regression evaluation completed. R2: {results['r2']:.3f}, RMSE: {results['rmse']:.3f}")
        
        return results
    
    def compare_models(
        self,
        evaluation_results: Dict[str, Dict[str, Any]],
        metric: str = 'accuracy'
    ) -> pd.DataFrame:
        """Compare multiple model evaluation results.
        
        Args:
            evaluation_results: Dict of model_name -> evaluation_results
            metric: Primary metric to compare
            
        Returns:
            pd.DataFrame: Comparison results
        """
        comparison_data = []
        
        for model_name, results in evaluation_results.items():
            row = {'model_name': model_name}
            
            # Add primary metric
            if metric in results:
                row[metric] = results[metric]
            
            # Add other common metrics
            for common_metric in ['accuracy', 'precision', 'recall', 'f1', 'r2', 'mse', 'mae']:
                if common_metric in results:
                    row[common_metric] = results[common_metric]
            
            comparison_data.append(row)
        
        comparison_df = pd.DataFrame(comparison_data)
        
        # Sort by primary metric (descending for accuracy, precision, etc. or ascending for error metrics)
        ascending = metric.lower() in ['mse', 'mae', 'rmse']
        comparison_df = comparison_df.sort_values(by=metric, ascending=ascending)
        
        return comparison_df
    
    def _plot_classification_results(self, results: Dict[str, Any], class_names: Optional[List[str]]) -> None:
        """Plot classification evaluation results."""
        n_plots = 2 + (2 if 'roc_curve' in results else 0)
        fig, axes = plt.subplots(1, n_plots, figsize=(5 * n_plots, 5))
        
        if n_plots == 1:
            axes = [axes]
        
        plot_idx = 0
        
        # Confusion matrix
        cm = results['confusion_matrix']
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                   xticklabels=class_names, yticklabels=class_names, ax=axes[plot_idx])
        axes[plot_idx].set_title('Confusion Matrix')
        axes[plot_idx].set_xlabel('Predicted')
        axes[plot_idx].set_ylabel('Actual')
        plot_idx += 1
        
        # Metrics bar plot
        metrics = ['accuracy', 'precision', 'recall', 'f1']
        metric_values = [results.get(m, 0) for m in metrics]
        axes[plot_idx].bar(metrics, metric_values)
        axes[plot_idx].set_title('Classification Metrics')
        axes[plot_idx].set_ylim(0, 1)
        axes[plot_idx].tick_params(axis='x', rotation=45)
        plot_idx += 1
        
        # ROC curve (binary classification only)
        if 'roc_curve' in results:
            roc_data = results['roc_curve']
            axes[plot_idx].plot(roc_data['fpr'], roc_data['tpr'], 
                               label=f"ROC (AUC = {results['roc_auc']:.3f})")
            axes[plot_idx].plot([0, 1], [0, 1], 'k--', label='Random')
            axes[plot_idx].set_xlabel('False Positive Rate')
            axes[plot_idx].set_ylabel('True Positive Rate')
            axes[plot_idx].set_title('ROC Curve')
            axes[plot_idx].legend()
            plot_idx += 1
        
        # Precision-Recall curve (binary classification only)
        if 'pr_curve' in results:
            pr_data = results['pr_curve']
            axes[plot_idx].plot(pr_data['recall'], pr_data['precision'],
                               label=f"PR (AUC = {results['pr_auc']:.3f})")
            axes[plot_idx].set_xlabel('Recall')
            axes[plot_idx].set_ylabel('Precision')
            axes[plot_idx].set_title('Precision-Recall Curve')
            axes[plot_idx].legend()
        
        plt.tight_layout()
        plt.show()
    
    def _plot_regression_results(self, y_true: np.ndarray, y_pred: np.ndarray, residuals: np.ndarray) -> None:
        """Plot regression evaluation results."""
        fig, axes = plt.subplots(1, 3, figsize=(15, 5))
        
        # Actual vs Predicted
        axes[0].scatter(y_true, y_pred, alpha=0.6)
        axes[0].plot([y_true.min(), y_true.max()], [y_true.min(), y_true.max()], 'r--', lw=2)
        axes[0].set_xlabel('Actual Values')
        axes[0].set_ylabel('Predicted Values')
        axes[0].set_title('Actual vs Predicted')
        
        # Residuals plot
        axes[1].scatter(y_pred, residuals, alpha=0.6)
        axes[1].axhline(y=0, color='r', linestyle='--')
        axes[1].set_xlabel('Predicted Values')
        axes[1].set_ylabel('Residuals')
        axes[1].set_title('Residuals Plot')
        
        # Residuals histogram
        axes[2].hist(residuals, bins=30, alpha=0.7)
        axes[2].set_xlabel('Residuals')
        axes[2].set_ylabel('Frequency')
        axes[2].set_title('Residuals Distribution')
        
        plt.tight_layout()
        plt.show()