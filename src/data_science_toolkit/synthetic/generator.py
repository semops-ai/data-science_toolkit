"""
Main synthetic data generator orchestrator using SDV and other frameworks.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, Union, List, Literal
from pathlib import Path
import joblib
from datetime import datetime

# SDV imports
from sdv.single_table import CTGANSynthesizer, TVAESynthesizer, GaussianCopulaSynthesizer
from sdv.multi_table import HMASynthesizer
from sdv.metadata import SingleTableMetadata, MultiTableMetadata

# Additional generators
from faker import Faker

from ..core.logging import get_logger
from ..data.profiler import DataProfiler

logger = get_logger(__name__)


class SyntheticDataGenerator:
    """Main orchestrator for synthetic data generation using various approaches."""
    
    def __init__(self, random_seed: Optional[int] = None):
        """Initialize synthetic data generator.
        
        Args:
            random_seed: Random seed for reproducibility
        """
        self.random_seed = random_seed or 42
        np.random.seed(self.random_seed)
        
        self.faker = Faker()
        self.faker.seed_instance(self.random_seed)
        
        self.profiler = DataProfiler()
        self.models: Dict[str, Any] = {}
        
        logger.info(f"Initialized SyntheticDataGenerator with seed {self.random_seed}")
    
    def generate_from_template(
        self,
        template_type: Literal["ecommerce", "financial", "healthcare", "marketing", "iot"],
        num_rows: int = 1000,
        **kwargs
    ) -> pd.DataFrame:
        """Generate synthetic data from predefined templates.
        
        Args:
            template_type: Type of template to use
            num_rows: Number of rows to generate
            **kwargs: Additional parameters for specific templates
            
        Returns:
            pd.DataFrame: Generated synthetic data
        """
        logger.info(f"Generating {num_rows} rows using {template_type} template")
        
        generators = {
            "ecommerce": self._generate_ecommerce_data,
            "financial": self._generate_financial_data,
            "healthcare": self._generate_healthcare_data,
            "marketing": self._generate_marketing_data,
            "iot": self._generate_iot_data,
        }
        
        if template_type not in generators:
            raise ValueError(f"Unknown template type: {template_type}")
        
        return generators[template_type](num_rows, **kwargs)
    
    def fit_and_generate(
        self,
        data: pd.DataFrame,
        model_type: Literal["ctgan", "tvae", "gaussian_copula"] = "ctgan",
        num_rows: Optional[int] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> pd.DataFrame:
        """Fit a model on real data and generate synthetic data.
        
        Args:
            data: Real data to learn from
            model_type: Type of SDV model to use
            num_rows: Number of synthetic rows to generate (default: same as input)
            metadata: Optional metadata for better modeling
            
        Returns:
            pd.DataFrame: Generated synthetic data
        """
        num_rows = num_rows or len(data)
        
        logger.info(f"Fitting {model_type} model on {len(data)} rows, {len(data.columns)} columns")
        
        # Create metadata
        if metadata is None:
            metadata_obj = SingleTableMetadata()
            metadata_obj.detect_from_dataframe(data)
        else:
            metadata_obj = SingleTableMetadata.load_from_dict(metadata)
        
        # Initialize model
        model_classes = {
            "ctgan": CTGANSynthesizer,
            "tvae": TVAESynthesizer, 
            "gaussian_copula": GaussianCopulaSynthesizer,
        }
        
        model = model_classes[model_type](
            metadata_obj,
            enforce_min_max_values=True,
            enforce_rounding=True
        )
        
        # Fit model
        model.fit(data)
        
        # Store model
        model_key = f"{model_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.models[model_key] = model
        
        # Generate synthetic data
        logger.info(f"Generating {num_rows} synthetic rows")
        synthetic_data = model.sample(num_rows=num_rows)
        
        return synthetic_data
    
    def generate_with_constraints(
        self,
        base_data: pd.DataFrame,
        constraints: Dict[str, Any],
        model_type: Literal["ctgan", "tvae", "gaussian_copula"] = "ctgan",
        num_rows: Optional[int] = None
    ) -> pd.DataFrame:
        """Generate synthetic data with specific constraints.
        
        Args:
            base_data: Real data to learn from
            constraints: Constraints to apply during generation
            model_type: Type of SDV model to use
            num_rows: Number of synthetic rows to generate
            
        Returns:
            pd.DataFrame: Generated synthetic data meeting constraints
        """
        # This is a simplified implementation - SDV has more advanced constraint handling
        logger.info(f"Generating constrained synthetic data with {len(constraints)} constraints")
        
        # Generate base synthetic data
        synthetic_data = self.fit_and_generate(base_data, model_type, num_rows)
        
        # Apply simple constraints (this would be more sophisticated in practice)
        for column, constraint in constraints.items():
            if column in synthetic_data.columns:
                if constraint["type"] == "range":
                    min_val, max_val = constraint["min"], constraint["max"]
                    synthetic_data[column] = np.clip(synthetic_data[column], min_val, max_val)
                elif constraint["type"] == "categorical":
                    # Replace values not in allowed categories
                    allowed_values = constraint["values"]
                    mask = ~synthetic_data[column].isin(allowed_values)
                    synthetic_data.loc[mask, column] = np.random.choice(allowed_values, mask.sum())
        
        return synthetic_data
    
    def save_model(self, model_key: str, file_path: Union[str, Path]) -> None:
        """Save a trained model to disk.
        
        Args:
            model_key: Key of the model to save
            file_path: Path to save the model
        """
        if model_key not in self.models:
            raise ValueError(f"Model {model_key} not found")
        
        model_path = Path(file_path)
        model_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Save using joblib for SDV models
        joblib.dump(self.models[model_key], model_path)
        logger.info(f"Saved model {model_key} to {model_path}")
    
    def load_model(self, file_path: Union[str, Path], model_key: Optional[str] = None) -> str:
        """Load a trained model from disk.
        
        Args:
            file_path: Path to the saved model
            model_key: Optional key to store the model under
            
        Returns:
            str: Key of the loaded model
        """
        model_path = Path(file_path)
        if not model_path.exists():
            raise FileNotFoundError(f"Model file not found: {model_path}")
        
        model = joblib.load(model_path)
        
        if model_key is None:
            model_key = f"loaded_{model_path.stem}_{datetime.now().strftime('%H%M%S')}"
        
        self.models[model_key] = model
        logger.info(f"Loaded model as {model_key}")
        
        return model_key
    
    def generate_from_model(self, model_key: str, num_rows: int) -> pd.DataFrame:
        """Generate synthetic data from a saved model.
        
        Args:
            model_key: Key of the model to use
            num_rows: Number of rows to generate
            
        Returns:
            pd.DataFrame: Generated synthetic data
        """
        if model_key not in self.models:
            raise ValueError(f"Model {model_key} not found")
        
        model = self.models[model_key]
        return model.sample(num_rows=num_rows)
    
    def _generate_ecommerce_data(self, num_rows: int, **kwargs) -> pd.DataFrame:
        """Generate ecommerce-style synthetic data."""
        data = []
        
        # Product categories and names
        categories = ["Electronics", "Clothing", "Books", "Home & Garden", "Sports", "Beauty"]
        product_names = {
            "Electronics": ["Laptop", "Phone", "Tablet", "Headphones", "Camera"],
            "Clothing": ["T-Shirt", "Jeans", "Dress", "Shoes", "Jacket"],
            "Books": ["Novel", "Textbook", "Biography", "Cookbook", "Manual"],
            "Home & Garden": ["Chair", "Table", "Lamp", "Plant", "Tool"],
            "Sports": ["Ball", "Racket", "Weights", "Mat", "Bottle"],
            "Beauty": ["Lipstick", "Shampoo", "Cream", "Perfume", "Brush"]
        }
        
        for _ in range(num_rows):
            category = np.random.choice(categories)
            product_name = np.random.choice(product_names[category])
            
            # Price based on category
            price_ranges = {
                "Electronics": (50, 2000),
                "Clothing": (20, 200),
                "Books": (10, 100),
                "Home & Garden": (25, 500),
                "Sports": (15, 300),
                "Beauty": (5, 150)
            }
            
            min_price, max_price = price_ranges[category]
            price = np.random.uniform(min_price, max_price)
            
            row = {
                "customer_id": self.faker.uuid4(),
                "order_date": self.faker.date_between(start_date="-2y", end_date="today"),
                "product_category": category,
                "product_name": product_name,
                "quantity": np.random.randint(1, 6),
                "unit_price": round(price, 2),
                "customer_age": np.random.randint(18, 80),
                "customer_city": self.faker.city(),
                "customer_country": self.faker.country(),
                "payment_method": np.random.choice(["Credit Card", "PayPal", "Bank Transfer", "Cash"]),
                "shipping_cost": round(np.random.uniform(0, 25), 2),
                "discount_applied": np.random.choice([0, 5, 10, 15, 20], p=[0.4, 0.2, 0.2, 0.15, 0.05]),
            }
            
            # Calculate total
            subtotal = row["quantity"] * row["unit_price"]
            discount_amount = subtotal * (row["discount_applied"] / 100)
            row["total_amount"] = round(subtotal - discount_amount + row["shipping_cost"], 2)
            
            data.append(row)
        
        df = pd.DataFrame(data)
        df["order_date"] = pd.to_datetime(df["order_date"])
        
        logger.info(f"Generated {len(df)} ecommerce records")
        return df
    
    def _generate_financial_data(self, num_rows: int, **kwargs) -> pd.DataFrame:
        """Generate financial transaction synthetic data."""
        data = []
        
        transaction_types = ["Purchase", "Transfer", "Deposit", "Withdrawal", "Payment"]
        merchant_categories = ["Grocery", "Gas", "Restaurant", "Retail", "Online", "Utilities"]
        
        for _ in range(num_rows):
            transaction_type = np.random.choice(transaction_types)
            
            # Amount based on transaction type
            amount_ranges = {
                "Purchase": (5, 500),
                "Transfer": (100, 5000),
                "Deposit": (200, 10000),
                "Withdrawal": (20, 1000),
                "Payment": (50, 2000)
            }
            
            min_amount, max_amount = amount_ranges[transaction_type]
            amount = np.random.uniform(min_amount, max_amount)
            
            row = {
                "account_id": f"ACC{np.random.randint(100000, 999999)}",
                "transaction_id": self.faker.uuid4(),
                "transaction_date": self.faker.date_between(start_date="-1y", end_date="today"),
                "transaction_type": transaction_type,
                "amount": round(amount, 2),
                "merchant_category": np.random.choice(merchant_categories) if transaction_type == "Purchase" else None,
                "merchant_name": self.faker.company() if transaction_type == "Purchase" else None,
                "account_balance_before": round(np.random.uniform(100, 50000), 2),
                "location": self.faker.city(),
                "is_flagged": np.random.choice([True, False], p=[0.05, 0.95]),  # 5% flagged
                "risk_score": np.random.uniform(0, 100),
            }
            
            # Calculate balance after
            if transaction_type in ["Deposit"]:
                row["account_balance_after"] = row["account_balance_before"] + row["amount"]
            else:
                row["account_balance_after"] = row["account_balance_before"] - row["amount"]
            
            data.append(row)
        
        df = pd.DataFrame(data)
        df["transaction_date"] = pd.to_datetime(df["transaction_date"])
        
        logger.info(f"Generated {len(df)} financial records")
        return df
    
    def _generate_healthcare_data(self, num_rows: int, **kwargs) -> pd.DataFrame:
        """Generate healthcare synthetic data."""
        # This is anonymized/synthetic - no real patient data
        data = []
        
        conditions = ["Diabetes", "Hypertension", "Asthma", "Arthritis", "Depression", "Anxiety"]
        departments = ["Cardiology", "Neurology", "Orthopedics", "Internal Medicine", "Psychiatry"]
        
        for _ in range(num_rows):
            row = {
                "patient_id": f"P{np.random.randint(100000, 999999)}",
                "visit_date": self.faker.date_between(start_date="-3y", end_date="today"),
                "age": np.random.randint(0, 100),
                "gender": np.random.choice(["M", "F", "Other"]),
                "department": np.random.choice(departments),
                "primary_condition": np.random.choice(conditions),
                "visit_duration_minutes": np.random.randint(15, 180),
                "systolic_bp": np.random.randint(90, 200),
                "diastolic_bp": np.random.randint(60, 120),
                "heart_rate": np.random.randint(60, 120),
                "temperature_f": round(np.random.uniform(96.0, 104.0), 1),
                "prescribed_medications": np.random.randint(0, 5),
                "follow_up_required": np.random.choice([True, False], p=[0.3, 0.7]),
                "insurance_type": np.random.choice(["Private", "Medicare", "Medicaid", "Uninsured"]),
                "visit_cost": round(np.random.uniform(100, 2000), 2),
            }
            
            data.append(row)
        
        df = pd.DataFrame(data)
        df["visit_date"] = pd.to_datetime(df["visit_date"])
        
        logger.info(f"Generated {len(df)} healthcare records")
        return df
    
    def _generate_marketing_data(self, num_rows: int, **kwargs) -> pd.DataFrame:
        """Generate marketing campaign synthetic data."""
        data = []
        
        channels = ["Email", "Social Media", "Google Ads", "Display", "Direct Mail", "TV", "Radio"]
        campaigns = ["Spring Sale", "Black Friday", "New Product Launch", "Brand Awareness", "Retargeting"]
        
        for _ in range(num_rows):
            channel = np.random.choice(channels)
            campaign = np.random.choice(campaigns)
            
            # Metrics based on channel
            if channel == "Email":
                impressions = np.random.randint(1000, 50000)
                ctr = np.random.uniform(0.02, 0.15)  # 2-15%
            elif channel == "Social Media":
                impressions = np.random.randint(5000, 200000)
                ctr = np.random.uniform(0.01, 0.08)  # 1-8%
            else:
                impressions = np.random.randint(10000, 500000)
                ctr = np.random.uniform(0.005, 0.05)  # 0.5-5%
            
            clicks = int(impressions * ctr)
            conversions = int(clicks * np.random.uniform(0.01, 0.1))  # 1-10% conversion rate
            
            row = {
                "campaign_id": f"C{np.random.randint(1000, 9999)}",
                "date": self.faker.date_between(start_date="-1y", end_date="today"),
                "campaign_name": campaign,
                "channel": channel,
                "impressions": impressions,
                "clicks": clicks,
                "conversions": conversions,
                "cost": round(np.random.uniform(100, 10000), 2),
                "revenue": round(conversions * np.random.uniform(50, 500), 2),
                "target_audience": np.random.choice(["18-25", "26-35", "36-45", "46-55", "55+"]),
                "geographic_region": np.random.choice(["North", "South", "East", "West", "National"]),
            }
            
            # Calculate derived metrics
            row["ctr"] = round((row["clicks"] / row["impressions"]) * 100, 2) if row["impressions"] > 0 else 0
            row["conversion_rate"] = round((row["conversions"] / row["clicks"]) * 100, 2) if row["clicks"] > 0 else 0
            row["cpc"] = round(row["cost"] / row["clicks"], 2) if row["clicks"] > 0 else 0
            row["roas"] = round(row["revenue"] / row["cost"], 2) if row["cost"] > 0 else 0
            
            data.append(row)
        
        df = pd.DataFrame(data)
        df["date"] = pd.to_datetime(df["date"])
        
        logger.info(f"Generated {len(df)} marketing records")
        return df
    
    def _generate_iot_data(self, num_rows: int, **kwargs) -> pd.DataFrame:
        """Generate IoT sensor synthetic data."""
        data = []
        
        device_types = ["Temperature", "Humidity", "Pressure", "Motion", "Light", "Sound"]
        locations = ["Living Room", "Bedroom", "Kitchen", "Bathroom", "Garage", "Garden"]
        
        for _ in range(num_rows):
            device_type = np.random.choice(device_types)
            
            # Generate realistic sensor values
            if device_type == "Temperature":
                value = np.random.uniform(60, 85)  # Fahrenheit
                unit = "°F"
            elif device_type == "Humidity":
                value = np.random.uniform(30, 70)  # Percentage
                unit = "%"
            elif device_type == "Pressure":
                value = np.random.uniform(29.0, 31.0)  # inHg
                unit = "inHg"
            elif device_type == "Motion":
                value = np.random.choice([0, 1])  # Binary
                unit = "binary"
            elif device_type == "Light":
                value = np.random.uniform(0, 1000)  # Lux
                unit = "lux"
            else:  # Sound
                value = np.random.uniform(30, 80)  # Decibels
                unit = "dB"
            
            row = {
                "device_id": f"IOT{np.random.randint(1000, 9999)}",
                "timestamp": self.faker.date_time_between(start_date="-30d", end_date="now"),
                "device_type": device_type,
                "location": np.random.choice(locations),
                "value": round(value, 2),
                "unit": unit,
                "battery_level": np.random.randint(0, 100),
                "signal_strength": np.random.randint(-100, -30),  # dBm
                "is_anomaly": np.random.choice([True, False], p=[0.02, 0.98]),  # 2% anomalies
                "firmware_version": f"{np.random.randint(1, 3)}.{np.random.randint(0, 10)}.{np.random.randint(0, 10)}",
            }
            
            data.append(row)
        
        df = pd.DataFrame(data)
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        
        logger.info(f"Generated {len(df)} IoT records")
        return df