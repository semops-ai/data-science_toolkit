"""
Data loading utilities for various formats and sources.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Union, Optional, Dict, Any, List
import duckdb
from sqlalchemy import create_engine
import warnings
warnings.filterwarnings('ignore')

from ..core.logging import get_logger
from ..core.config import Config

logger = get_logger(__name__)


class DataLoader:
    """Comprehensive data loader for multiple formats and sources."""
    
    def __init__(self, config: Optional[Config] = None):
        """Initialize data loader.
        
        Args:
            config: Configuration instance
        """
        self.config = config or Config.from_env()
        self._duckdb_conn = None
    
    def load_file(
        self, 
        file_path: Union[str, Path],
        **kwargs
    ) -> pd.DataFrame:
        """Load data from file (auto-detect format).
        
        Args:
            file_path: Path to the data file
            **kwargs: Additional parameters for specific loaders
            
        Returns:
            pd.DataFrame: Loaded data
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        logger.info(f"Loading file: {file_path}")
        
        # Determine loader based on file extension
        suffix = file_path.suffix.lower()
        
        if suffix == '.csv':
            return self.load_csv(file_path, **kwargs)
        elif suffix in ['.xlsx', '.xls']:
            return self.load_excel(file_path, **kwargs)
        elif suffix == '.parquet':
            return self.load_parquet(file_path, **kwargs)
        elif suffix == '.json':
            return self.load_json(file_path, **kwargs)
        elif suffix in ['.txt', '.tsv']:
            return self.load_delimited(file_path, **kwargs)
        else:
            # Try CSV as fallback
            logger.warning(f"Unknown file type {suffix}, trying CSV")
            return self.load_csv(file_path, **kwargs)
    
    def load_csv(
        self, 
        file_path: Union[str, Path],
        encoding: str = 'utf-8',
        delimiter: Optional[str] = None,
        **kwargs
    ) -> pd.DataFrame:
        """Load CSV file with automatic delimiter detection.
        
        Args:
            file_path: Path to CSV file
            encoding: File encoding
            delimiter: Column delimiter (auto-detect if None)
            **kwargs: Additional pandas.read_csv parameters
            
        Returns:
            pd.DataFrame: Loaded data
        """
        file_path = Path(file_path)
        
        # Auto-detect delimiter if not provided
        if delimiter is None:
            delimiter = self._detect_delimiter(file_path)
        
        try:
            df = pd.read_csv(
                file_path,
                encoding=encoding,
                delimiter=delimiter,
                **kwargs
            )
            logger.info(f"Loaded CSV: {len(df)} rows, {len(df.columns)} columns")
            return df
        except UnicodeDecodeError:
            # Try different encodings
            for enc in ['latin-1', 'iso-8859-1', 'cp1252']:
                try:
                    df = pd.read_csv(file_path, encoding=enc, delimiter=delimiter, **kwargs)
                    logger.info(f"Loaded CSV with encoding {enc}: {len(df)} rows, {len(df.columns)} columns")
                    return df
                except:
                    continue
            raise
    
    def load_excel(
        self, 
        file_path: Union[str, Path],
        sheet_name: Union[str, int] = 0,
        **kwargs
    ) -> pd.DataFrame:
        """Load Excel file.
        
        Args:
            file_path: Path to Excel file
            sheet_name: Sheet to load
            **kwargs: Additional pandas.read_excel parameters
            
        Returns:
            pd.DataFrame: Loaded data
        """
        df = pd.read_excel(file_path, sheet_name=sheet_name, **kwargs)
        logger.info(f"Loaded Excel: {len(df)} rows, {len(df.columns)} columns")
        return df
    
    def load_parquet(
        self, 
        file_path: Union[str, Path],
        **kwargs
    ) -> pd.DataFrame:
        """Load Parquet file.
        
        Args:
            file_path: Path to Parquet file
            **kwargs: Additional pandas.read_parquet parameters
            
        Returns:
            pd.DataFrame: Loaded data
        """
        df = pd.read_parquet(file_path, **kwargs)
        logger.info(f"Loaded Parquet: {len(df)} rows, {len(df.columns)} columns")
        return df
    
    def load_json(
        self, 
        file_path: Union[str, Path],
        orient: str = 'records',
        **kwargs
    ) -> pd.DataFrame:
        """Load JSON file.
        
        Args:
            file_path: Path to JSON file
            orient: JSON orientation
            **kwargs: Additional pandas.read_json parameters
            
        Returns:
            pd.DataFrame: Loaded data
        """
        df = pd.read_json(file_path, orient=orient, **kwargs)
        logger.info(f"Loaded JSON: {len(df)} rows, {len(df.columns)} columns")
        return df
    
    def load_delimited(
        self, 
        file_path: Union[str, Path],
        delimiter: str = '\t',
        **kwargs
    ) -> pd.DataFrame:
        """Load delimited text file.
        
        Args:
            file_path: Path to delimited file
            delimiter: Column delimiter
            **kwargs: Additional pandas.read_csv parameters
            
        Returns:
            pd.DataFrame: Loaded data
        """
        df = pd.read_csv(file_path, delimiter=delimiter, **kwargs)
        logger.info(f"Loaded delimited file: {len(df)} rows, {len(df.columns)} columns")
        return df
    
    def load_sql_query(
        self, 
        query: str,
        connection_string: Optional[str] = None,
        **kwargs
    ) -> pd.DataFrame:
        """Load data from SQL query.
        
        Args:
            query: SQL query
            connection_string: Database connection string
            **kwargs: Additional pandas.read_sql parameters
            
        Returns:
            pd.DataFrame: Query results
        """
        conn_str = connection_string or self.config.database_url
        engine = create_engine(conn_str)
        
        df = pd.read_sql(query, engine, **kwargs)
        logger.info(f"Loaded SQL query results: {len(df)} rows, {len(df.columns)} columns")
        return df
    
    def load_duckdb_query(
        self, 
        query: str,
        **kwargs
    ) -> pd.DataFrame:
        """Load data using DuckDB query.
        
        Args:
            query: SQL query
            **kwargs: Additional parameters
            
        Returns:
            pd.DataFrame: Query results
        """
        if self._duckdb_conn is None:
            self._duckdb_conn = duckdb.connect()
        
        df = self._duckdb_conn.execute(query).df()
        logger.info(f"Loaded DuckDB query results: {len(df)} rows, {len(df.columns)} columns")
        return df
    
    def load_multiple_files(
        self, 
        file_patterns: List[str],
        combine_method: str = 'concat'
    ) -> pd.DataFrame:
        """Load and combine multiple files.
        
        Args:
            file_patterns: List of file paths or patterns
            combine_method: How to combine ('concat', 'merge')
            
        Returns:
            pd.DataFrame: Combined data
        """
        dataframes = []
        
        for pattern in file_patterns:
            files = list(Path().glob(pattern))
            for file_path in files:
                df = self.load_file(file_path)
                df['source_file'] = str(file_path)
                dataframes.append(df)
        
        if not dataframes:
            raise ValueError("No files found matching patterns")
        
        if combine_method == 'concat':
            combined_df = pd.concat(dataframes, ignore_index=True)
        elif combine_method == 'merge':
            # Simple merge on index - would need more sophisticated logic for real use
            combined_df = dataframes[0]
            for df in dataframes[1:]:
                combined_df = pd.merge(combined_df, df, left_index=True, right_index=True, how='outer')
        else:
            raise ValueError(f"Unknown combine method: {combine_method}")
        
        logger.info(f"Combined {len(dataframes)} files: {len(combined_df)} rows, {len(combined_df.columns)} columns")
        return combined_df
    
    def get_file_info(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """Get information about a data file.
        
        Args:
            file_path: Path to the file
            
        Returns:
            Dict containing file information
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            return {"exists": False}
        
        info = {
            "exists": True,
            "size_bytes": file_path.stat().st_size,
            "size_mb": round(file_path.stat().st_size / (1024*1024), 2),
            "extension": file_path.suffix.lower(),
            "name": file_path.name,
        }
        
        # Try to get row/column counts without loading full file
        try:
            if info["extension"] == '.csv':
                # Count lines for rough row estimate
                with open(file_path, 'r') as f:
                    line_count = sum(1 for _ in f)
                info["estimated_rows"] = line_count - 1  # Subtract header
                
                # Get column count from first line
                with open(file_path, 'r') as f:
                    first_line = f.readline()
                    delimiter = self._detect_delimiter(file_path)
                    info["estimated_columns"] = len(first_line.split(delimiter))
            
            elif info["extension"] == '.parquet':
                # Parquet metadata
                import pyarrow.parquet as pq
                parquet_file = pq.ParquetFile(file_path)
                info["rows"] = parquet_file.metadata.num_rows
                info["columns"] = parquet_file.metadata.num_columns
        except Exception as e:
            logger.warning(f"Could not get detailed file info: {e}")
        
        return info
    
    def _detect_delimiter(self, file_path: Path) -> str:
        """Detect CSV delimiter by checking first few lines."""
        delimiters = [',', '\t', ';', '|', ':']
        
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            sample_lines = [f.readline().strip() for _ in range(min(5, sum(1 for _ in f)))]
        
        # Count occurrences of each delimiter
        delimiter_counts = {}
        for delimiter in delimiters:
            counts = [line.count(delimiter) for line in sample_lines if line]
            if counts and min(counts) == max(counts) and max(counts) > 0:
                delimiter_counts[delimiter] = max(counts)
        
        if delimiter_counts:
            return max(delimiter_counts.keys(), key=delimiter_counts.get)
        else:
            return ','  # Default to comma