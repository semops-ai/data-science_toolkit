"""
Custom Synthetic Data Template Examples

This file demonstrates how to create and use custom synthetic data templates
for domain-specific data generation with realistic business logic.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Literal
from datetime import datetime, timedelta
import sys
sys.path.append('../src')

from data_science_toolkit.synthetic import SyntheticDataGenerator

# Example 1: Extending the main generator with a new template
class ExtendedSyntheticGenerator(SyntheticDataGenerator):
    """Extended generator with custom retail template."""
    
    def _generate_retail_data(self, num_records: int, config: dict) -> pd.DataFrame:
        """
        Generate retail transaction data with realistic business patterns.
        
        Args:
            num_records: Number of transaction records to generate
            config: Configuration dictionary with retail-specific parameters
        
        Returns:
            DataFrame with retail transaction data
        """
        # Extract configuration
        num_stores = config.get("num_stores", 10)
        product_categories = config.get("categories", ["electronics", "clothing", "home"])
        seasonal_boost = config.get("seasonal_boost", True)
        location_types = config.get("location_types", ["urban", "suburban", "rural"])
        
        data = []
        for i in range(num_records):
            # Generate base transaction
            store_id = np.random.randint(1, num_stores + 1)
            category = np.random.choice(product_categories)
            location_type = np.random.choice(location_types)
            
            # Base amount using log-normal distribution (realistic for retail)
            base_amount = np.random.lognormal(mean=3.5, sigma=0.8)
            
            # Generate timestamp (last 365 days)
            days_ago = np.random.randint(0, 365)
            timestamp = datetime.now() - timedelta(days=days_ago)
            
            # Apply business logic adjustments
            amount = base_amount
            
            # Weekend sales boost
            if timestamp.weekday() in [5, 6]:  # Saturday, Sunday
                amount *= 1.25
            
            # Category-specific pricing multipliers
            category_multipliers = {
                "electronics": 3.0,
                "clothing": 1.5,
                "home": 2.0,
                "sports": 1.8,
                "beauty": 1.2
            }
            amount *= category_multipliers.get(category, 1.0)
            
            # Location-based pricing
            location_multipliers = {
                "urban": 1.2,      # Higher prices in cities
                "suburban": 1.0,   # Base pricing
                "rural": 0.85      # Lower prices in rural areas
            }
            amount *= location_multipliers.get(location_type, 1.0)
            
            # Seasonal adjustments
            if seasonal_boost:
                month = timestamp.month
                if month in [11, 12]:  # Holiday season
                    amount *= 1.4
                elif month in [6, 7, 8]:  # Summer season
                    amount *= 1.15
            
            # Customer loyalty discount (10% of transactions)
            is_loyalty_member = np.random.random() < 0.1
            if is_loyalty_member:
                amount *= 0.9
                
            record = {
                "transaction_id": f"TXN_{i:08d}",
                "store_id": f"STORE_{store_id:03d}",
                "category": category,
                "location_type": location_type,
                "amount": round(amount, 2),
                "timestamp": timestamp,
                "is_loyalty_member": is_loyalty_member,
                "day_of_week": timestamp.strftime("%A"),
                "month": timestamp.strftime("%B"),
                "hour": np.random.randint(9, 22)  # Store hours 9 AM - 10 PM
            }
            
            data.append(record)
        
        return pd.DataFrame(data)


# Example 2: Standalone template function for logistics data
def generate_logistics_template(num_records: int, config: Dict[str, Any]) -> pd.DataFrame:
    """
    Generate logistics/shipping data with realistic delivery patterns.
    
    Args:
        num_records: Number of shipment records to generate
        config: Configuration dictionary
        
    Returns:
        DataFrame with shipping/logistics data
    """
    # Configuration with defaults
    origins = config.get("origins", ["warehouse_east", "warehouse_west", "warehouse_central"])
    destinations = config.get("destinations", ["NYC", "LA", "Chicago", "Houston", "Phoenix"])
    carriers = config.get("carriers", ["FedEx", "UPS", "DHL", "USPS"])
    service_types = config.get("service_types", ["standard", "express", "overnight"])
    
    data = []
    for i in range(num_records):
        origin = np.random.choice(origins)
        destination = np.random.choice(destinations)
        carrier = np.random.choice(carriers)
        service_type = np.random.choice(service_types)
        
        # Generate realistic package characteristics
        weight = np.random.lognormal(mean=1.0, sigma=0.6)  # Most packages are light
        dimensions = {
            "length": np.random.uniform(6, 24),
            "width": np.random.uniform(4, 18),
            "height": np.random.uniform(2, 12)
        }
        
        # Calculate delivery time based on service type and distance
        base_delivery_days = {
            "overnight": 1,
            "express": np.random.randint(2, 4),
            "standard": np.random.randint(3, 8)
        }[service_type]
        
        # Carrier-specific adjustments
        carrier_factors = {
            "FedEx": 0.9,    # Generally faster
            "UPS": 1.0,      # Baseline
            "DHL": 1.1,      # International focus, sometimes slower domestic
            "USPS": 1.2      # Government service, often slower
        }
        delivery_days = int(base_delivery_days * carrier_factors[carrier])
        
        # Calculate cost based on weight, service type, and carrier
        base_cost = weight * 2.5  # Base rate per pound
        
        service_multipliers = {
            "overnight": 4.0,
            "express": 2.0,
            "standard": 1.0
        }
        
        carrier_cost_factors = {
            "FedEx": 1.2,
            "UPS": 1.1,
            "DHL": 1.3,
            "USPS": 0.8
        }
        
        cost = base_cost * service_multipliers[service_type] * carrier_cost_factors[carrier]
        cost = round(cost + np.random.uniform(3, 8), 2)  # Add handling fee
        
        # Generate shipment status with realistic probabilities
        shipped_date = datetime.now() - timedelta(days=np.random.randint(1, 30))
        expected_delivery = shipped_date + timedelta(days=delivery_days)
        
        # Status based on expected vs actual time
        days_since_ship = (datetime.now() - shipped_date).days
        if days_since_ship > delivery_days + 2:
            status = "delivered"
        elif days_since_ship > delivery_days:
            status = np.random.choice(["delivered", "delayed"], p=[0.7, 0.3])
        else:
            status = np.random.choice(["in_transit", "out_for_delivery"], p=[0.8, 0.2])
        
        record = {
            "tracking_number": f"{carrier[0:3].upper()}{i:010d}",
            "origin": origin,
            "destination": destination,
            "carrier": carrier,
            "service_type": service_type,
            "weight_lbs": round(weight, 2),
            "length_in": round(dimensions["length"], 1),
            "width_in": round(dimensions["width"], 1),
            "height_in": round(dimensions["height"], 1),
            "cost": cost,
            "shipped_date": shipped_date,
            "expected_delivery_days": delivery_days,
            "expected_delivery_date": expected_delivery,
            "status": status,
            "is_residential": np.random.choice([True, False], p=[0.7, 0.3])
        }
        
        data.append(record)
    
    return pd.DataFrame(data)


# Example 3: Time series template with realistic patterns
def generate_sensor_data_template(num_records: int, config: Dict[str, Any]) -> pd.DataFrame:
    """
    Generate IoT sensor time series data with realistic patterns and anomalies.
    
    Args:
        num_records: Number of time series points
        config: Configuration dictionary
        
    Returns:
        DataFrame with time series sensor data
    """
    # Configuration
    start_date = pd.to_datetime(config.get("start_date", "2024-01-01"))
    frequency = config.get("frequency", "1H")  # Hourly readings
    sensor_types = config.get("sensor_types", ["temperature", "humidity", "pressure"])
    num_devices = config.get("num_devices", 10)
    
    # Create timestamp index
    timestamps = pd.date_range(start=start_date, periods=num_records, freq=frequency)
    
    data = []
    for i, timestamp in enumerate(timestamps):
        for device_id in range(1, num_devices + 1):
            for sensor_type in sensor_types:
                
                # Base parameters for each sensor type
                sensor_params = {
                    "temperature": {"base": 20, "amplitude": 10, "noise": 2},
                    "humidity": {"base": 50, "amplitude": 20, "noise": 5},
                    "pressure": {"base": 1013, "amplitude": 20, "noise": 3}
                }
                
                params = sensor_params[sensor_type]
                
                # Generate realistic value with daily and seasonal patterns
                hour = timestamp.hour
                day_of_year = timestamp.timetuple().tm_yday
                
                # Daily pattern (temperature peaks at 2 PM, humidity dips midday)
                daily_factor = np.sin(2 * np.pi * (hour - 6) / 24)
                if sensor_type == "humidity":
                    daily_factor *= -1  # Inverse relationship with temperature
                
                # Seasonal pattern (yearly cycle)
                seasonal_factor = np.sin(2 * np.pi * day_of_year / 365)
                
                # Calculate base value
                value = (params["base"] + 
                        params["amplitude"] * 0.3 * daily_factor +
                        params["amplitude"] * 0.4 * seasonal_factor +
                        np.random.normal(0, params["noise"]))
                
                # Add occasional anomalies (1% chance)
                if np.random.random() < 0.01:
                    anomaly_factor = np.random.choice([-1, 1]) * np.random.uniform(2, 4)
                    value += params["amplitude"] * anomaly_factor
                    is_anomaly = True
                else:
                    is_anomaly = False
                
                # Device-specific calibration drift
                device_drift = device_id * 0.1 * np.sin(2 * np.pi * i / 1000)
                value += device_drift
                
                # Ensure realistic bounds
                if sensor_type == "temperature":
                    value = max(-40, min(60, value))  # Celsius bounds
                elif sensor_type == "humidity":
                    value = max(0, min(100, value))   # Percentage bounds
                elif sensor_type == "pressure":
                    value = max(950, min(1050, value))  # hPa bounds
                
                record = {
                    "timestamp": timestamp,
                    "device_id": f"DEVICE_{device_id:03d}",
                    "sensor_type": sensor_type,
                    "value": round(value, 2),
                    "is_anomaly": is_anomaly,
                    "hour": hour,
                    "day_of_year": day_of_year,
                    "location": f"Building_{np.random.randint(1, 4)}"
                }
                
                data.append(record)
    
    return pd.DataFrame(data)


# Usage examples
if __name__ == "__main__":
    
    # Example 1: Using extended generator with custom retail template
    print("=== Custom Retail Template ===")
    extended_generator = ExtendedSyntheticGenerator()
    
    # Add the custom template to the available methods
    extended_generator._template_methods["retail"] = extended_generator._generate_retail_data
    
    retail_data = extended_generator.generate_from_template(
        template="retail",
        num_records=100,
        config={
            "num_stores": 15,
            "categories": ["electronics", "clothing", "home", "sports", "beauty"],
            "location_types": ["urban", "suburban", "rural"],
            "seasonal_boost": True
        }
    )
    
    print(f"Generated {len(retail_data)} retail transactions")
    print(retail_data.head())
    print(f"Average transaction amount: ${retail_data['amount'].mean():.2f}")
    print()
    
    # Example 2: Using standalone logistics template
    print("=== Custom Logistics Template ===")
    logistics_data = generate_logistics_template(
        num_records=50,
        config={
            "origins": ["warehouse_east", "warehouse_west", "warehouse_south"],
            "destinations": ["NYC", "LA", "Chicago", "Miami", "Seattle"],
            "carriers": ["FedEx", "UPS", "DHL"],
            "service_types": ["standard", "express", "overnight"]
        }
    )
    
    print(f"Generated {len(logistics_data)} shipment records")
    print(logistics_data[['tracking_number', 'carrier', 'cost', 'status']].head())
    print(f"Average shipping cost: ${logistics_data['cost'].mean():.2f}")
    print()
    
    # Example 3: Time series sensor data
    print("=== Custom Sensor Data Template ===")
    sensor_data = generate_sensor_data_template(
        num_records=72,  # 3 days of hourly data
        config={
            "start_date": "2024-01-01",
            "frequency": "1H",
            "sensor_types": ["temperature", "humidity"],
            "num_devices": 3
        }
    )
    
    print(f"Generated {len(sensor_data)} sensor readings")
    print(sensor_data.head(10))
    
    # Show anomalies
    anomalies = sensor_data[sensor_data['is_anomaly']]
    print(f"Detected {len(anomalies)} anomalous readings")
    if len(anomalies) > 0:
        print(anomalies[['timestamp', 'device_id', 'sensor_type', 'value']])