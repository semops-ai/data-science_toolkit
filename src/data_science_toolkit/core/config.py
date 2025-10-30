"""
Configuration management for the Data Science Toolkit.
"""

import os
from pathlib import Path
from typing import Any, Dict, Optional
from dataclasses import dataclass
from dotenv import load_dotenv


@dataclass
class Config:
    """Configuration class for the Data Science Toolkit."""
    
    # Database Configuration
    database_url: str = "postgresql://postgres:password@localhost:5432/datasci_db"
    postgres_user: str = "postgres"
    postgres_password: str = "password"
    postgres_db: str = "datasci_db"
    
    # Redis Configuration
    redis_url: str = "redis://localhost:6379"
    
    # MinIO S3 Configuration
    minio_endpoint: str = "http://localhost:9000"
    minio_access_key: str = "minioadmin"
    minio_secret_key: str = "minioadmin123"
    minio_bucket_name: str = "datasci-bucket"
    
    # MLflow Configuration
    mlflow_tracking_uri: str = "http://localhost:5000"
    mlflow_s3_endpoint_url: str = "http://localhost:9000"
    
    # Vector Database Configuration
    chroma_host: str = "localhost"
    chroma_port: int = 8020
    
    # API Keys
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    huggingface_api_key: Optional[str] = None
    
    # Development Settings
    debug: bool = True
    log_level: str = "INFO"
    environment: str = "development"
    
    # Paths
    data_path: str = "/workspace/data"
    models_path: str = "/workspace/models"
    outputs_path: str = "/workspace/outputs"
    
    def __post_init__(self):
        """Validate configuration after initialization."""
        self._ensure_paths_exist()
    
    def _ensure_paths_exist(self) -> None:
        """Ensure all required paths exist."""
        for path_attr in ["data_path", "models_path", "outputs_path"]:
            path = Path(getattr(self, path_attr))
            path.mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def from_env(cls, env_file: Optional[str] = None) -> "Config":
        """Load configuration from environment variables."""
        if env_file:
            load_dotenv(env_file)
        else:
            load_dotenv()
        
        return cls(
            database_url=os.getenv("DATABASE_URL", cls.database_url),
            postgres_user=os.getenv("POSTGRES_USER", cls.postgres_user),
            postgres_password=os.getenv("POSTGRES_PASSWORD", cls.postgres_password),
            postgres_db=os.getenv("POSTGRES_DB", cls.postgres_db),
            redis_url=os.getenv("REDIS_URL", cls.redis_url),
            minio_endpoint=os.getenv("MINIO_ENDPOINT", cls.minio_endpoint),
            minio_access_key=os.getenv("MINIO_ACCESS_KEY", cls.minio_access_key),
            minio_secret_key=os.getenv("MINIO_SECRET_KEY", cls.minio_secret_key),
            minio_bucket_name=os.getenv("MINIO_BUCKET_NAME", cls.minio_bucket_name),
            mlflow_tracking_uri=os.getenv("MLFLOW_TRACKING_URI", cls.mlflow_tracking_uri),
            mlflow_s3_endpoint_url=os.getenv("MLFLOW_S3_ENDPOINT_URL", cls.mlflow_s3_endpoint_url),
            chroma_host=os.getenv("CHROMA_HOST", cls.chroma_host),
            chroma_port=int(os.getenv("CHROMA_PORT", str(cls.chroma_port))),
            openai_api_key=os.getenv("OPENAI_API_KEY"),
            anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
            huggingface_api_key=os.getenv("HUGGINGFACE_API_KEY"),
            debug=os.getenv("DEBUG", "true").lower() == "true",
            log_level=os.getenv("LOG_LEVEL", cls.log_level),
            environment=os.getenv("ENVIRONMENT", cls.environment),
            data_path=os.getenv("DATA_PATH", cls.data_path),
            models_path=os.getenv("MODELS_PATH", cls.models_path),
            outputs_path=os.getenv("OUTPUTS_PATH", cls.outputs_path),
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary."""
        return {
            field.name: getattr(self, field.name)
            for field in self.__dataclass_fields__.values()
        }


def load_config(env_file: Optional[str] = None) -> Config:
    """Load configuration from environment variables.
    
    Args:
        env_file: Optional path to .env file
        
    Returns:
        Config: Configuration instance
    """
    return Config.from_env(env_file)