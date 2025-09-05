"""
Database management for the Data Science Toolkit.
"""

from typing import Any, Dict, List, Optional, Union
from contextlib import contextmanager
import pandas as pd
from sqlalchemy import create_engine, text, Engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool
from .config import Config
from .logging import get_logger

logger = get_logger(__name__)


class DatabaseManager:
    """Database manager for PostgreSQL operations."""
    
    def __init__(self, config: Optional[Config] = None):
        """Initialize database manager.
        
        Args:
            config: Configuration instance
        """
        self.config = config or Config.from_env()
        self._engine: Optional[Engine] = None
        self._session_factory: Optional[sessionmaker] = None
    
    @property
    def engine(self) -> Engine:
        """Get SQLAlchemy engine instance."""
        if self._engine is None:
            self._engine = create_engine(
                self.config.database_url,
                poolclass=QueuePool,
                pool_size=10,
                max_overflow=20,
                pool_pre_ping=True,
                echo=self.config.debug
            )
            logger.info(f"Created database engine for {self.config.postgres_db}")
        return self._engine
    
    @property
    def session_factory(self) -> sessionmaker:
        """Get SQLAlchemy session factory."""
        if self._session_factory is None:
            self._session_factory = sessionmaker(bind=self.engine)
        return self._session_factory
    
    @contextmanager
    def session(self):
        """Context manager for database sessions."""
        session = self.session_factory()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            logger.error(f"Database session error: {e}")
            raise
        finally:
            session.close()
    
    def execute_query(self, query: str, params: Optional[Dict[str, Any]] = None) -> pd.DataFrame:
        """Execute SQL query and return results as DataFrame.
        
        Args:
            query: SQL query string
            params: Optional query parameters
            
        Returns:
            pd.DataFrame: Query results
        """
        try:
            with self.engine.connect() as conn:
                result = pd.read_sql_query(text(query), conn, params=params)
                logger.info(f"Executed query, returned {len(result)} rows")
                return result
        except Exception as e:
            logger.error(f"Query execution failed: {e}")
            raise
    
    def execute_statement(self, statement: str, params: Optional[Dict[str, Any]] = None) -> int:
        """Execute SQL statement (INSERT, UPDATE, DELETE).
        
        Args:
            statement: SQL statement string
            params: Optional statement parameters
            
        Returns:
            int: Number of affected rows
        """
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text(statement), params or {})
                conn.commit()
                affected_rows = result.rowcount
                logger.info(f"Executed statement, affected {affected_rows} rows")
                return affected_rows
        except Exception as e:
            logger.error(f"Statement execution failed: {e}")
            raise
    
    def table_exists(self, table_name: str, schema: Optional[str] = None) -> bool:
        """Check if table exists.
        
        Args:
            table_name: Name of the table
            schema: Optional schema name
            
        Returns:
            bool: True if table exists
        """
        query = """
        SELECT EXISTS (
            SELECT 1 FROM information_schema.tables 
            WHERE table_name = :table_name
            AND table_schema = COALESCE(:schema, 'public')
        )
        """
        result = self.execute_query(query, {"table_name": table_name, "schema": schema})
        return result.iloc[0, 0]
    
    def get_table_info(self, table_name: str, schema: Optional[str] = None) -> pd.DataFrame:
        """Get table column information.
        
        Args:
            table_name: Name of the table
            schema: Optional schema name
            
        Returns:
            pd.DataFrame: Table column information
        """
        query = """
        SELECT 
            column_name,
            data_type,
            is_nullable,
            column_default,
            character_maximum_length,
            numeric_precision,
            numeric_scale
        FROM information_schema.columns
        WHERE table_name = :table_name
        AND table_schema = COALESCE(:schema, 'public')
        ORDER BY ordinal_position
        """
        return self.execute_query(query, {"table_name": table_name, "schema": schema})
    
    def get_tables_list(self, schema: Optional[str] = None) -> List[str]:
        """Get list of tables in schema.
        
        Args:
            schema: Optional schema name (defaults to 'public')
            
        Returns:
            List[str]: List of table names
        """
        query = """
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = COALESCE(:schema, 'public')
        AND table_type = 'BASE TABLE'
        ORDER BY table_name
        """
        result = self.execute_query(query, {"schema": schema})
        return result['table_name'].tolist()
    
    def dataframe_to_sql(
        self, 
        df: pd.DataFrame, 
        table_name: str, 
        if_exists: str = "replace",
        index: bool = False,
        schema: Optional[str] = None
    ) -> None:
        """Write DataFrame to SQL table.
        
        Args:
            df: DataFrame to write
            table_name: Target table name
            if_exists: What to do if table exists ('fail', 'replace', 'append')
            index: Whether to write DataFrame index
            schema: Optional schema name
        """
        try:
            df.to_sql(
                table_name,
                self.engine,
                if_exists=if_exists,
                index=index,
                schema=schema,
                method='multi'
            )
            logger.info(f"Wrote {len(df)} rows to table {table_name}")
        except Exception as e:
            logger.error(f"Failed to write DataFrame to SQL: {e}")
            raise
    
    def bulk_insert(self, table_name: str, data: List[Dict[str, Any]]) -> None:
        """Perform bulk insert operation.
        
        Args:
            table_name: Target table name
            data: List of dictionaries containing row data
        """
        if not data:
            logger.warning("No data provided for bulk insert")
            return
        
        df = pd.DataFrame(data)
        self.dataframe_to_sql(df, table_name, if_exists="append")
    
    def test_connection(self) -> bool:
        """Test database connection.
        
        Returns:
            bool: True if connection successful
        """
        try:
            result = self.execute_query("SELECT 1 as test")
            success = len(result) == 1 and result.iloc[0, 0] == 1
            if success:
                logger.info("Database connection test successful")
            else:
                logger.error("Database connection test failed")
            return success
        except Exception as e:
            logger.error(f"Database connection test failed: {e}")
            return False