# Synthetic Data Templates Guide

The Data Science Toolkit uses a template-based approach for generating domain-specific synthetic data with realistic business logic and relationships.

## Available Template Domains

The system currently supports these predefined domains:

### Core Domains
- **`ecommerce`** - E-commerce transactions, customers, products, orders
- **`financial`** - Banking transactions, accounts, payments, fraud patterns  
- **`healthcare`** - Patient records, treatments, diagnoses, medical events
- **`marketing`** - Campaigns, leads, conversions, customer journeys
- **`iot`** - IoT sensor data, device telemetry, time series

## How to Use Templates

### Basic Usage
```python
from data_science_toolkit.synthetic import SyntheticDataGenerator

generator = SyntheticDataGenerator()

# Generate e-commerce data
ecommerce_data = generator.generate_from_template(
    template="ecommerce",
    num_records=1000,
    config={
        "num_products": 50,
        "num_customers": 200,
        "date_range": ("2023-01-01", "2024-01-01")
    }
)
```

### Template Configuration Options

Each template accepts different configuration parameters:

#### E-commerce Template
```python
config = {
    "num_products": 50,          # Number of unique products
    "num_customers": 200,        # Number of unique customers  
    "date_range": ("2023-01-01", "2024-01-01"),  # Transaction date range
    "seasonal_boost": True,      # Apply seasonal sales patterns
    "return_rate": 0.05         # Product return probability
}
```

#### Financial Template
```python
config = {
    "num_accounts": 500,         # Number of bank accounts
    "transaction_types": ["debit", "credit", "transfer"],
    "fraud_rate": 0.02,          # Fraudulent transaction rate
    "balance_range": (100, 50000) # Account balance range
}
```

## Creating Custom Templates

### Method 1: Extend Existing Generator

```python
from data_science_toolkit.synthetic import SyntheticDataGenerator
import pandas as pd
import numpy as np

class CustomSyntheticGenerator(SyntheticDataGenerator):
    
    def _generate_retail_data(self, num_records: int, config: dict) -> pd.DataFrame:
        """Custom retail template with specific business logic."""
        
        # Extract config parameters
        num_stores = config.get("num_stores", 10)
        product_categories = config.get("categories", ["electronics", "clothing", "home"])
        
        # Generate base data
        data = []
        for i in range(num_records):
            record = {
                "transaction_id": f"TXN_{i:06d}",
                "store_id": np.random.randint(1, num_stores + 1),
                "category": np.random.choice(product_categories),
                "amount": np.random.lognormal(3, 1),  # Realistic price distribution
                "timestamp": pd.Timestamp.now() - pd.Timedelta(days=np.random.randint(0, 365))
            }
            
            # Add business logic - weekend sales boost
            if record["timestamp"].weekday() in [5, 6]:  # Saturday, Sunday
                record["amount"] *= 1.2
                
            # Category-specific pricing
            if record["category"] == "electronics":
                record["amount"] *= 2.5
            
            data.append(record)
        
        return pd.DataFrame(data)

# Usage
custom_generator = CustomSyntheticGenerator()

# Add the new template to the generator
custom_generator._template_methods["retail"] = custom_generator._generate_retail_data

# Now you can use it
retail_data = custom_generator.generate_from_template(
    template="retail",
    num_records=1000,
    config={
        "num_stores": 25,
        "categories": ["electronics", "clothing", "home", "sports"]
    }
)
```

### Method 2: Create Standalone Template Function

```python
import pandas as pd
import numpy as np
from typing import Dict, Any

def generate_logistics_data(num_records: int, config: Dict[str, Any]) -> pd.DataFrame:
    """Custom logistics/shipping template."""
    
    # Configuration
    origins = config.get("origins", ["warehouse_a", "warehouse_b", "warehouse_c"])
    destinations = config.get("destinations", ["city_1", "city_2", "city_3", "city_4"])
    carriers = config.get("carriers", ["fedex", "ups", "dhl"])
    
    data = []
    for i in range(num_records):
        origin = np.random.choice(origins)
        destination = np.random.choice(destinations)
        carrier = np.random.choice(carriers)
        
        # Calculate realistic delivery time based on distance simulation
        base_delivery_days = np.random.randint(1, 8)
        
        # Carrier-specific adjustments
        if carrier == "fedex":
            base_delivery_days *= 0.9  # Faster service
        elif carrier == "dhl":
            base_delivery_days *= 1.1  # International focus, might be slower
            
        record = {
            "shipment_id": f"SHIP_{i:06d}",
            "origin": origin,
            "destination": destination,
            "carrier": carrier,
            "weight": np.random.lognormal(1, 0.5),  # Package weight
            "delivery_days": int(base_delivery_days),
            "cost": base_delivery_days * np.random.uniform(8, 15),  # Cost per day
            "shipped_date": pd.Timestamp.now() - pd.Timedelta(days=np.random.randint(0, 30)),
            "status": np.random.choice(["delivered", "in_transit", "delayed"], p=[0.8, 0.15, 0.05])
        }
        
        data.append(record)
    
    return pd.DataFrame(data)

# Usage
logistics_data = generate_logistics_data(
    num_records=500,
    config={
        "origins": ["warehouse_east", "warehouse_west", "warehouse_central"],
        "destinations": ["nyc", "la", "chicago", "houston", "phoenix"],
        "carriers": ["fedex", "ups", "dhl", "usps"]
    }
)
```

## Template Design Patterns

### 1. Hierarchical Data Relationships
```python
def _generate_with_relationships(self, num_records: int, config: dict) -> pd.DataFrame:
    """Template showing parent-child relationships."""
    
    # Generate parent records first
    num_companies = config.get("num_companies", 50)
    companies = [f"Company_{i}" for i in range(num_companies)]
    
    # Generate child records with foreign key relationships
    data = []
    for i in range(num_records):
        company = np.random.choice(companies)
        
        record = {
            "employee_id": f"EMP_{i:05d}",
            "company": company,
            "department": np.random.choice(["engineering", "sales", "marketing", "hr"]),
            "salary": np.random.normal(75000, 15000),  # Normal distribution around 75k
            "hire_date": pd.Timestamp.now() - pd.Timedelta(days=np.random.randint(30, 1825))
        }
        
        data.append(record)
    
    return pd.DataFrame(data)
```

### 2. Time Series Patterns
```python
def _generate_time_series_template(self, num_records: int, config: dict) -> pd.DataFrame:
    """Template for time series data with trends and seasonality."""
    
    start_date = pd.to_datetime(config.get("start_date", "2023-01-01"))
    freq = config.get("frequency", "D")  # Daily frequency
    
    # Create time index
    dates = pd.date_range(start=start_date, periods=num_records, freq=freq)
    
    data = []
    base_value = config.get("base_value", 100)
    trend = config.get("trend", 0.001)  # Daily growth rate
    
    for i, date in enumerate(dates):
        # Add trend
        value = base_value * (1 + trend) ** i
        
        # Add seasonality (weekly pattern)
        seasonal_factor = 1 + 0.2 * np.sin(2 * np.pi * i / 7)
        value *= seasonal_factor
        
        # Add noise
        value += np.random.normal(0, value * 0.1)
        
        record = {
            "timestamp": date,
            "value": max(0, value),  # Ensure non-negative
            "category": np.random.choice(["A", "B", "C"])
        }
        
        data.append(record)
    
    return pd.DataFrame(data)
```

### 3. Realistic Distributions and Constraints
```python
def _generate_realistic_distributions(self, num_records: int, config: dict) -> pd.DataFrame:
    """Template demonstrating realistic statistical distributions."""
    
    data = []
    for i in range(num_records):
        # Age follows realistic distribution (not uniform)
        age = max(18, int(np.random.gamma(2, 20)))  # Skewed toward younger ages
        
        # Income correlates with age and education
        education_level = np.random.choice(["high_school", "bachelor", "master", "phd"], 
                                         p=[0.3, 0.4, 0.25, 0.05])
        
        base_income = {
            "high_school": 35000,
            "bachelor": 55000,
            "master": 75000,
            "phd": 95000
        }[education_level]
        
        # Income increases with age, with some randomness
        income = base_income + (age - 22) * 1000 + np.random.normal(0, 10000)
        income = max(20000, income)  # Minimum wage floor
        
        record = {
            "person_id": f"P_{i:05d}",
            "age": age,
            "education": education_level,
            "annual_income": int(income),
            "city_size": np.random.choice(["small", "medium", "large"], p=[0.3, 0.4, 0.3])
        }
        
        data.append(record)
    
    return pd.DataFrame(data)
```

## Best Practices

### 1. Use Realistic Probability Distributions
- Avoid uniform distributions for real-world data
- Use log-normal for prices, gamma for wait times, normal for measurements
- Consider correlations between variables

### 2. Implement Business Logic
- Add constraints that reflect real-world rules
- Include seasonal patterns, weekend effects, etc.
- Model relationships between entities

### 3. Configuration-Driven Design
- Make templates flexible through configuration parameters
- Allow users to customize without modifying code
- Provide sensible defaults

### 4. Data Quality Considerations
- Include realistic missing data patterns
- Add outliers at appropriate rates  
- Ensure referential integrity for related entities

## Integration with Existing System

To add your custom template to the main generator:

```python
from data_science_toolkit.synthetic import SyntheticDataGenerator

# Create instance
generator = SyntheticDataGenerator()

# Add custom template method
generator._template_methods["your_domain"] = your_custom_method

# Update type hints (optional, for IDE support)
from typing import Literal
CustomTemplate = Literal["ecommerce", "financial", "healthcare", "marketing", "iot", "your_domain"]
```

This allows your custom domain to be used with the same interface as the built-in templates.