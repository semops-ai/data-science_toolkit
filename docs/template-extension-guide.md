# Template Extension Guide

This guide explains how to extend the synthetic data generation system with custom templates and modify existing ones.

## Template Architecture

The synthetic data generator uses a template-based architecture with these key components:

### 1. Template Registry
Templates are registered in the generator's `_template_methods` dictionary:

```python
class SyntheticDataGenerator:
    def __init__(self):
        self._template_methods = {
            "ecommerce": self._generate_ecommerce_data,
            "financial": self._generate_financial_data,
            "healthcare": self._generate_healthcare_data,
            "marketing": self._generate_marketing_data,
            "iot": self._generate_iot_data
        }
```

### 2. Template Method Signature
Each template method follows this pattern:

```python
def _generate_template_data(self, num_records: int, config: dict) -> pd.DataFrame:
    """
    Generate domain-specific synthetic data.
    
    Args:
        num_records: Number of records to generate
        config: Template-specific configuration dictionary
        
    Returns:
        pd.DataFrame: Generated synthetic data
    """
    # Implementation here
    pass
```

### 3. Configuration System
Templates use a flexible configuration system that allows customization without code changes.

## Extension Patterns

### Pattern 1: Inheritance Extension

Create a subclass to add new templates:

```python
from data_science_toolkit.synthetic import SyntheticDataGenerator

class CustomSyntheticGenerator(SyntheticDataGenerator):
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Register new templates
        self._template_methods["manufacturing"] = self._generate_manufacturing_data
        self._template_methods["education"] = self._generate_education_data
    
    def _generate_manufacturing_data(self, num_records: int, config: dict) -> pd.DataFrame:
        """Generate manufacturing/production data."""
        # Your implementation
        pass
    
    def _generate_education_data(self, num_records: int, config: dict) -> pd.DataFrame:
        """Generate educational institution data."""
        # Your implementation
        pass
```

### Pattern 2: Runtime Registration

Add templates at runtime without subclassing:

```python
def custom_template_function(num_records: int, config: dict) -> pd.DataFrame:
    # Your template logic
    pass

# Register at runtime
generator = SyntheticDataGenerator()
generator._template_methods["custom_domain"] = custom_template_function
```

### Pattern 3: Plugin Architecture

Create a plugin system for modular template loading:

```python
class TemplatePlugin:
    """Base class for template plugins."""
    
    @staticmethod
    def get_template_name() -> str:
        """Return the template name."""
        raise NotImplementedError
    
    @staticmethod
    def generate_data(num_records: int, config: dict) -> pd.DataFrame:
        """Generate data for this template."""
        raise NotImplementedError

class RetailPlugin(TemplatePlugin):
    @staticmethod
    def get_template_name() -> str:
        return "retail"
    
    @staticmethod
    def generate_data(num_records: int, config: dict) -> pd.DataFrame:
        # Implementation
        pass

# Plugin loader
def load_plugin(generator: SyntheticDataGenerator, plugin_class: TemplatePlugin):
    template_name = plugin_class.get_template_name()
    generator._template_methods[template_name] = plugin_class.generate_data
```

## Template Development Best Practices

### 1. Data Realism

Generate realistic data distributions:

```python
def _generate_realistic_ages(size: int) -> np.ndarray:
    """Generate realistic age distribution (not uniform)."""
    # Use gamma distribution for realistic age spread
    ages = np.random.gamma(2, 20, size=size)
    # Clip to reasonable bounds
    return np.clip(ages, 18, 95).astype(int)

def _generate_realistic_income(education_level: str, age: int) -> float:
    """Generate income based on education and age."""
    base_income = {
        "high_school": 35000,
        "bachelor": 55000,
        "master": 75000,
        "phd": 95000
    }
    
    base = base_income.get(education_level, 35000)
    
    # Income typically increases with age (up to retirement)
    age_factor = min((age - 22) * 1000, 30000)
    
    # Add some randomness
    noise = np.random.normal(0, 5000)
    
    return max(20000, base + age_factor + noise)
```

### 2. Relationship Modeling

Create realistic relationships between entities:

```python
def _generate_customer_orders(customers_df: pd.DataFrame, num_orders: int) -> pd.DataFrame:
    """Generate orders with realistic customer behavior patterns."""
    
    orders = []
    
    # Some customers order more frequently (power law distribution)
    customer_order_counts = np.random.pareto(0.5, len(customers_df)) + 1
    customer_order_counts = (customer_order_counts * num_orders / customer_order_counts.sum()).astype(int)
    
    for idx, customer in customers_df.iterrows():
        customer_orders = customer_order_counts[idx]
        
        for _ in range(customer_orders):
            order = {
                "customer_id": customer["customer_id"],
                "customer_segment": customer["segment"],
                # Order value correlates with customer segment
                "order_value": generate_order_value(customer["segment"]),
                # Returning customers order more expensive items
                "is_repeat_customer": np.random.random() < 0.7,
                "order_date": generate_realistic_order_date()
            }
            orders.append(order)
    
    return pd.DataFrame(orders)
```

### 3. Temporal Patterns

Include realistic time-based patterns:

```python
def _add_seasonal_patterns(data: pd.DataFrame, date_column: str, value_column: str) -> pd.DataFrame:
    """Add seasonal patterns to time series data."""
    
    data = data.copy()
    
    # Extract time features
    data['month'] = data[date_column].dt.month
    data['day_of_week'] = data[date_column].dt.dayofweek
    data['hour'] = data[date_column].dt.hour
    
    # Apply seasonal multipliers
    seasonal_multipliers = {
        1: 0.8,   # January (post-holiday low)
        2: 0.85,  # February
        3: 0.9,   # March
        4: 0.95,  # April
        5: 1.0,   # May (baseline)
        6: 1.05,  # June
        7: 1.1,   # July (summer high)
        8: 1.1,   # August
        9: 1.0,   # September
        10: 1.0,  # October
        11: 1.3,  # November (Black Friday)
        12: 1.4   # December (Holiday season)
    }
    
    # Weekend effects
    weekend_multiplier = np.where(data['day_of_week'].isin([5, 6]), 1.2, 1.0)
    
    # Daily patterns (business hours)
    hourly_pattern = np.sin(2 * np.pi * (data['hour'] - 6) / 24) * 0.3 + 1
    
    # Apply all patterns
    data[value_column] *= data['month'].map(seasonal_multipliers)
    data[value_column] *= weekend_multiplier
    data[value_column] *= hourly_pattern
    
    return data
```

### 4. Anomaly Injection

Include realistic anomalies and outliers:

```python
def _inject_anomalies(data: pd.DataFrame, anomaly_rate: float = 0.02) -> pd.DataFrame:
    """Inject realistic anomalies into the dataset."""
    
    data = data.copy()
    num_anomalies = int(len(data) * anomaly_rate)
    anomaly_indices = np.random.choice(data.index, num_anomalies, replace=False)
    
    data['is_anomaly'] = False
    data.loc[anomaly_indices, 'is_anomaly'] = True
    
    # Different types of anomalies
    for idx in anomaly_indices:
        anomaly_type = np.random.choice(['extreme_high', 'extreme_low', 'missing'])
        
        if anomaly_type == 'extreme_high':
            # Multiply by large factor
            numeric_cols = data.select_dtypes(include=[np.number]).columns
            for col in numeric_cols:
                if col != 'is_anomaly':
                    data.loc[idx, col] *= np.random.uniform(5, 20)
        
        elif anomaly_type == 'extreme_low':
            # Very small values
            numeric_cols = data.select_dtypes(include=[np.number]).columns
            for col in numeric_cols:
                if col != 'is_anomaly':
                    data.loc[idx, col] *= np.random.uniform(0.01, 0.1)
        
        elif anomaly_type == 'missing':
            # Introduce missing values
            cols_to_null = np.random.choice(data.columns, 
                                          size=np.random.randint(1, 4), 
                                          replace=False)
            for col in cols_to_null:
                if col not in ['is_anomaly', 'id']:
                    data.loc[idx, col] = np.nan
    
    return data
```

## Configuration Schema Design

Design flexible, well-documented configuration schemas:

```python
from typing import TypedDict, Optional, List
from datetime import datetime

class EcommerceConfig(TypedDict, total=False):
    """Configuration schema for e-commerce template."""
    
    # Required fields (when total=False, these become optional)
    num_customers: int
    num_products: int
    date_range: tuple[str, str]
    
    # Optional fields with defaults
    categories: Optional[List[str]]  # Default: ["electronics", "clothing", "home"]
    seasonal_boost: Optional[bool]  # Default: True
    return_rate: Optional[float]    # Default: 0.05
    loyalty_program: Optional[bool] # Default: True
    currency: Optional[str]         # Default: "USD"
    
def _validate_ecommerce_config(config: dict) -> EcommerceConfig:
    """Validate and set defaults for e-commerce configuration."""
    
    validated_config = {
        # Set defaults
        "categories": config.get("categories", ["electronics", "clothing", "home"]),
        "seasonal_boost": config.get("seasonal_boost", True),
        "return_rate": config.get("return_rate", 0.05),
        "loyalty_program": config.get("loyalty_program", True),
        "currency": config.get("currency", "USD"),
        
        # Required fields
        "num_customers": config["num_customers"],
        "num_products": config["num_products"],
        "date_range": config["date_range"]
    }
    
    # Validation
    if validated_config["return_rate"] < 0 or validated_config["return_rate"] > 1:
        raise ValueError("return_rate must be between 0 and 1")
    
    return validated_config
```

## Testing Templates

Create comprehensive tests for your templates:

```python
import pytest
import pandas as pd
from datetime import datetime

def test_custom_retail_template():
    """Test custom retail template generates valid data."""
    
    generator = CustomSyntheticGenerator()
    
    config = {
        "num_stores": 5,
        "categories": ["electronics", "clothing"],
        "seasonal_boost": True
    }
    
    result = generator.generate_from_template(
        template="retail",
        num_records=100,
        config=config
    )
    
    # Validate structure
    assert isinstance(result, pd.DataFrame)
    assert len(result) == 100
    
    # Validate required columns
    required_columns = ["transaction_id", "store_id", "category", "amount", "timestamp"]
    for col in required_columns:
        assert col in result.columns
    
    # Validate data types
    assert result["amount"].dtype in [float, int]
    assert pd.api.types.is_datetime64_any_dtype(result["timestamp"])
    
    # Validate business logic
    assert result["amount"].min() > 0  # All amounts positive
    assert result["category"].isin(config["categories"]).all()  # Valid categories
    
    # Test seasonal boost
    if config["seasonal_boost"]:
        # Should have higher amounts in November/December
        nov_dec_data = result[result["timestamp"].dt.month.isin([11, 12])]
        other_months = result[~result["timestamp"].dt.month.isin([11, 12])]
        
        if len(nov_dec_data) > 0 and len(other_months) > 0:
            assert nov_dec_data["amount"].mean() > other_months["amount"].mean()

def test_template_error_handling():
    """Test template handles invalid configurations gracefully."""
    
    generator = CustomSyntheticGenerator()
    
    # Test invalid config
    with pytest.raises(ValueError):
        generator.generate_from_template(
            template="retail",
            num_records=100,
            config={"return_rate": 1.5}  # Invalid: > 1
        )
    
    # Test missing required config
    with pytest.raises(KeyError):
        generator.generate_from_template(
            template="retail",
            num_records=100,
            config={}  # Missing required fields
        )
```

## Performance Optimization

Optimize templates for large datasets:

```python
def _generate_large_dataset_efficiently(num_records: int, config: dict) -> pd.DataFrame:
    """Generate large datasets efficiently using vectorized operations."""
    
    # Use vectorized numpy operations instead of loops
    customer_ids = np.arange(1, num_records + 1)
    amounts = np.random.lognormal(mean=3, sigma=1, size=num_records)
    
    # Vectorized categorical sampling
    categories = np.random.choice(
        config.get("categories", ["A", "B", "C"]), 
        size=num_records,
        p=config.get("category_weights", [0.4, 0.4, 0.2])
    )
    
    # Use pandas categorical for memory efficiency
    categories = pd.Categorical(categories)
    
    # Build DataFrame directly from arrays (faster than row-by-row)
    data = pd.DataFrame({
        "customer_id": customer_ids,
        "amount": amounts,
        "category": categories
    })
    
    # Vectorized transformations
    weekend_mask = pd.to_datetime("2024-01-01") + pd.to_timedelta(
        np.random.randint(0, 365, num_records), unit='D'
    )
    data["is_weekend"] = weekend_mask.dt.weekday >= 5
    
    # Apply weekend boost vectorized
    data.loc[data["is_weekend"], "amount"] *= 1.25
    
    return data
```

This guide provides the foundation for extending the synthetic data generation system with custom templates while maintaining code quality, performance, and usability.