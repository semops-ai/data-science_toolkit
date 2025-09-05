"""
Scenario-based synthetic data generation for business modeling and forecasting.
Based on the growth simulation requirements in synthetic_growth.md.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List, Tuple, Literal, Union
from datetime import datetime, timedelta
from dataclasses import dataclass
from abc import ABC, abstractmethod

from ..core.logging import get_logger
from .generator import SyntheticDataGenerator

logger = get_logger(__name__)


@dataclass
class GrowthScenario:
    """Configuration for a growth scenario simulation."""
    
    scenario_name: str
    growth_rate_monthly: float  # e.g., 0.1 for 10% monthly growth
    duration_months: int
    growth_drivers: List[str]  # e.g., ["increased_marketing", "new_product", "market_expansion"]
    constraints: Dict[str, Any]  # Specific constraints for the scenario
    start_date: datetime
    base_metrics: Dict[str, float]  # Starting values for key metrics


class ScenarioGenerator:
    """Generate synthetic data for different business growth scenarios."""
    
    def __init__(self, base_data: Optional[pd.DataFrame] = None, random_seed: int = 42):
        """Initialize scenario generator.
        
        Args:
            base_data: Historical data to base scenarios on
            random_seed: Random seed for reproducibility
        """
        self.base_data = base_data
        self.random_seed = random_seed
        np.random.seed(random_seed)
        
        self.synthetic_generator = SyntheticDataGenerator(random_seed)
        
        logger.info("Initialized ScenarioGenerator")
    
    def simulate_revenue_growth(
        self,
        scenario: GrowthScenario,
        granularity: Literal["transaction", "daily", "weekly", "monthly"] = "transaction"
    ) -> pd.DataFrame:
        """Simulate revenue growth scenario with granular data.
        
        Args:
            scenario: Growth scenario configuration
            granularity: Level of detail for generated data
            
        Returns:
            pd.DataFrame: Simulated data showing revenue growth
        """
        logger.info(f"Simulating revenue growth scenario: {scenario.scenario_name}")
        
        if granularity == "transaction":
            return self._simulate_transaction_level_growth(scenario)
        elif granularity == "daily":
            return self._simulate_daily_aggregates(scenario)
        elif granularity == "weekly":
            return self._simulate_weekly_aggregates(scenario)
        else:  # monthly
            return self._simulate_monthly_aggregates(scenario)
    
    def simulate_customer_acquisition(
        self,
        scenario: GrowthScenario,
        cohort_analysis: bool = True
    ) -> Dict[str, pd.DataFrame]:
        """Simulate customer acquisition growth scenarios.
        
        Args:
            scenario: Growth scenario configuration
            cohort_analysis: Whether to generate cohort analysis data
            
        Returns:
            Dict containing customer acquisition data and cohort analysis
        """
        logger.info(f"Simulating customer acquisition: {scenario.scenario_name}")
        
        # Generate new customer data
        customers_data = self._generate_new_customers(scenario)
        
        # Generate customer behavior data
        behavior_data = self._generate_customer_behavior(customers_data, scenario)
        
        result = {
            "customers": customers_data,
            "behavior": behavior_data,
        }
        
        if cohort_analysis:
            result["cohort_analysis"] = self._generate_cohort_analysis(customers_data, behavior_data)
        
        return result
    
    def simulate_product_performance(
        self,
        scenario: GrowthScenario,
        product_mix_changes: Optional[Dict[str, float]] = None
    ) -> pd.DataFrame:
        """Simulate product performance under growth scenarios.
        
        Args:
            scenario: Growth scenario configuration
            product_mix_changes: Changes in product mix percentages
            
        Returns:
            pd.DataFrame: Product performance data
        """
        logger.info(f"Simulating product performance: {scenario.scenario_name}")
        
        # Generate product data based on scenario
        products_data = []
        
        # Define product categories and their growth sensitivities
        product_categories = {
            "Electronics": {"base_volume": 1000, "growth_sensitivity": 1.2},
            "Clothing": {"base_volume": 800, "growth_sensitivity": 0.9},
            "Books": {"base_volume": 500, "growth_sensitivity": 0.7},
            "Home & Garden": {"base_volume": 600, "growth_sensitivity": 1.1},
            "Sports": {"base_volume": 400, "growth_sensitivity": 1.3},
        }
        
        # Apply product mix changes if provided
        if product_mix_changes:
            for category in product_mix_changes:
                if category in product_categories:
                    product_categories[category]["base_volume"] *= product_mix_changes[category]
        
        current_date = scenario.start_date
        for month in range(scenario.duration_months):
            month_growth_factor = (1 + scenario.growth_rate_monthly) ** month
            
            for category, config in product_categories.items():
                # Calculate volume with growth and some randomness
                base_volume = config["base_volume"]
                sensitivity = config["growth_sensitivity"]
                
                volume = int(base_volume * month_growth_factor * sensitivity * np.random.uniform(0.8, 1.2))
                
                # Price variations
                base_price = np.random.uniform(20, 200)  # Base price for category
                price_trend = 1 + (scenario.growth_rate_monthly * 0.3)  # Prices may increase slightly
                
                products_data.append({
                    "date": current_date,
                    "product_category": category,
                    "units_sold": volume,
                    "avg_price": round(base_price * (price_trend ** month), 2),
                    "total_revenue": round(volume * base_price * (price_trend ** month), 2),
                    "growth_month": month + 1,
                    "growth_factor": round(month_growth_factor, 3),
                })
            
            current_date += timedelta(days=30)  # Approximate month
        
        df = pd.DataFrame(products_data)
        return df
    
    def simulate_marketing_impact(
        self,
        scenario: GrowthScenario,
        marketing_channels: Optional[List[str]] = None
    ) -> pd.DataFrame:
        """Simulate marketing performance driving growth scenarios.
        
        Args:
            scenario: Growth scenario configuration
            marketing_channels: Specific channels to simulate
            
        Returns:
            pd.DataFrame: Marketing performance data
        """
        logger.info(f"Simulating marketing impact: {scenario.scenario_name}")
        
        channels = marketing_channels or ["Email", "Social Media", "Google Ads", "Display", "TV"]
        marketing_data = []
        
        current_date = scenario.start_date
        
        for month in range(scenario.duration_months):
            month_growth_factor = (1 + scenario.growth_rate_monthly) ** month
            
            for channel in channels:
                # Channel-specific base performance
                channel_config = self._get_channel_config(channel)
                
                # Scale performance based on growth scenario
                if "increased_marketing" in scenario.growth_drivers:
                    marketing_multiplier = 1.5  # 50% increase in marketing effectiveness
                else:
                    marketing_multiplier = 1.0
                
                impressions = int(channel_config["base_impressions"] * month_growth_factor * marketing_multiplier)
                cost = channel_config["base_cost"] * month_growth_factor * marketing_multiplier
                
                # Calculate performance metrics
                ctr = channel_config["base_ctr"] * np.random.uniform(0.8, 1.2)  # Some variation
                clicks = int(impressions * ctr)
                
                conversion_rate = channel_config["base_conversion_rate"] * np.random.uniform(0.9, 1.1)
                conversions = int(clicks * conversion_rate)
                
                # Revenue per conversion varies by channel and growth phase
                revenue_per_conversion = channel_config["revenue_per_conversion"] * (1 + month * 0.02)  # Slight increase over time
                revenue = conversions * revenue_per_conversion
                
                marketing_data.append({
                    "date": current_date,
                    "channel": channel,
                    "impressions": impressions,
                    "clicks": clicks,
                    "conversions": conversions,
                    "cost": round(cost, 2),
                    "revenue": round(revenue, 2),
                    "ctr": round(ctr * 100, 2),
                    "conversion_rate": round(conversion_rate * 100, 2),
                    "roas": round(revenue / cost, 2) if cost > 0 else 0,
                    "growth_month": month + 1,
                })
            
            current_date += timedelta(days=30)
        
        df = pd.DataFrame(marketing_data)
        return df
    
    def create_integrated_scenario(
        self,
        scenario: GrowthScenario,
        include_components: List[Literal["revenue", "customers", "products", "marketing"]] = None
    ) -> Dict[str, pd.DataFrame]:
        """Create an integrated business scenario with multiple components.
        
        Args:
            scenario: Growth scenario configuration
            include_components: Which components to include in the scenario
            
        Returns:
            Dict containing all scenario components
        """
        components = include_components or ["revenue", "customers", "products", "marketing"]
        
        logger.info(f"Creating integrated scenario: {scenario.scenario_name} with {len(components)} components")
        
        results = {}
        
        if "revenue" in components:
            results["revenue"] = self.simulate_revenue_growth(scenario, "daily")
        
        if "customers" in components:
            results["customers"] = self.simulate_customer_acquisition(scenario)
        
        if "products" in components:
            results["products"] = self.simulate_product_performance(scenario)
        
        if "marketing" in components:
            results["marketing"] = self.simulate_marketing_impact(scenario)
        
        return results
    
    def validate_scenario_realism(
        self,
        generated_data: Dict[str, pd.DataFrame],
        scenario: GrowthScenario
    ) -> Dict[str, Any]:
        """Validate that generated scenario data is realistic.
        
        Args:
            generated_data: Generated scenario data
            scenario: Original scenario configuration
            
        Returns:
            Dict containing validation results
        """
        validation_results = {
            "overall_valid": True,
            "issues": [],
            "metrics": {}
        }
        
        # Check revenue growth consistency
        if "revenue" in generated_data:
            revenue_data = generated_data["revenue"]
            if "total_revenue" in revenue_data.columns:
                actual_growth = self._calculate_growth_rate(revenue_data, "total_revenue")
                expected_growth = scenario.growth_rate_monthly
                
                if abs(actual_growth - expected_growth) > expected_growth * 0.3:  # 30% tolerance
                    validation_results["issues"].append(
                        f"Revenue growth rate {actual_growth:.3f} differs significantly from expected {expected_growth:.3f}"
                    )
                    validation_results["overall_valid"] = False
                
                validation_results["metrics"]["revenue_growth_actual"] = actual_growth
                validation_results["metrics"]["revenue_growth_expected"] = expected_growth
        
        # Add more validation checks as needed
        
        return validation_results
    
    def _simulate_transaction_level_growth(self, scenario: GrowthScenario) -> pd.DataFrame:
        """Generate transaction-level data for growth scenario."""
        transactions = []
        current_date = scenario.start_date
        
        # Calculate daily transaction targets
        daily_base_transactions = scenario.base_metrics.get("daily_transactions", 100)
        
        for day in range(scenario.duration_months * 30):  # Approximate days
            # Growth factor for this day
            month_progress = day / 30.0
            daily_growth_factor = (1 + scenario.growth_rate_monthly) ** month_progress
            
            # Target transactions for this day
            target_transactions = int(daily_base_transactions * daily_growth_factor)
            
            # Add some daily variation
            actual_transactions = np.random.poisson(target_transactions)
            
            # Generate individual transactions
            for _ in range(actual_transactions):
                # Transaction amount varies by growth drivers
                base_amount = np.random.uniform(20, 500)
                
                # Adjust amount based on growth drivers
                if "premium_products" in scenario.growth_drivers:
                    base_amount *= 1.3  # Higher value transactions
                elif "volume_increase" in scenario.growth_drivers:
                    base_amount *= 0.9  # More transactions, slightly lower average value
                
                # Add growth trend to transaction values
                amount_growth_factor = 1 + (month_progress * scenario.growth_rate_monthly * 0.2)
                final_amount = base_amount * amount_growth_factor
                
                transactions.append({
                    "transaction_date": current_date,
                    "transaction_id": f"TXN{len(transactions)+1:08d}",
                    "amount": round(final_amount, 2),
                    "customer_segment": np.random.choice(["New", "Returning", "Premium"], p=[0.3, 0.5, 0.2]),
                    "payment_method": np.random.choice(["Credit Card", "PayPal", "Bank Transfer"], p=[0.6, 0.3, 0.1]),
                    "growth_day": day + 1,
                    "growth_factor": round(daily_growth_factor, 3),
                })
            
            current_date += timedelta(days=1)
        
        df = pd.DataFrame(transactions)
        df["transaction_date"] = pd.to_datetime(df["transaction_date"])
        
        return df
    
    def _simulate_daily_aggregates(self, scenario: GrowthScenario) -> pd.DataFrame:
        """Generate daily aggregate data for growth scenario."""
        daily_data = []
        current_date = scenario.start_date
        
        base_revenue = scenario.base_metrics.get("daily_revenue", 10000)
        
        for day in range(scenario.duration_months * 30):
            month_progress = day / 30.0
            growth_factor = (1 + scenario.growth_rate_monthly) ** month_progress
            
            # Daily revenue with growth and variation
            daily_revenue = base_revenue * growth_factor * np.random.uniform(0.8, 1.2)
            
            daily_data.append({
                "date": current_date,
                "total_revenue": round(daily_revenue, 2),
                "transaction_count": int((daily_revenue / 50) * np.random.uniform(0.8, 1.2)),  # Approximate transactions
                "avg_transaction_value": round(daily_revenue / max(1, int(daily_revenue / 50)), 2),
                "growth_day": day + 1,
                "growth_factor": round(growth_factor, 3),
            })
            
            current_date += timedelta(days=1)
        
        return pd.DataFrame(daily_data)
    
    def _simulate_weekly_aggregates(self, scenario: GrowthScenario) -> pd.DataFrame:
        """Generate weekly aggregate data for growth scenario."""
        # Implementation similar to daily but aggregated by week
        # Simplified for brevity
        pass
    
    def _simulate_monthly_aggregates(self, scenario: GrowthScenario) -> pd.DataFrame:
        """Generate monthly aggregate data for growth scenario."""
        # Implementation similar to daily but aggregated by month
        # Simplified for brevity
        pass
    
    def _generate_new_customers(self, scenario: GrowthScenario) -> pd.DataFrame:
        """Generate new customer acquisition data."""
        customers = []
        base_customers_monthly = scenario.base_metrics.get("monthly_new_customers", 1000)
        
        current_date = scenario.start_date
        customer_id_counter = 1
        
        for month in range(scenario.duration_months):
            growth_factor = (1 + scenario.growth_rate_monthly) ** month
            target_customers = int(base_customers_monthly * growth_factor)
            
            # Distribute customers across the month
            for _ in range(target_customers):
                acquisition_date = current_date + timedelta(days=np.random.randint(0, 30))
                
                customers.append({
                    "customer_id": f"CUST{customer_id_counter:06d}",
                    "acquisition_date": acquisition_date,
                    "acquisition_channel": np.random.choice(
                        ["Organic", "Paid Search", "Social Media", "Referral", "Email"],
                        p=[0.3, 0.25, 0.2, 0.15, 0.1]
                    ),
                    "customer_segment": np.random.choice(["Basic", "Premium", "Enterprise"], p=[0.6, 0.3, 0.1]),
                    "estimated_ltv": round(np.random.uniform(100, 2000), 2),
                    "acquisition_month": month + 1,
                })
                
                customer_id_counter += 1
            
            current_date += timedelta(days=30)
        
        return pd.DataFrame(customers)
    
    def _generate_customer_behavior(self, customers_df: pd.DataFrame, scenario: GrowthScenario) -> pd.DataFrame:
        """Generate customer behavior data based on acquisition."""
        behavior_data = []
        
        for _, customer in customers_df.iterrows():
            # Simulate behavior for each customer
            acquisition_date = pd.to_datetime(customer["acquisition_date"])
            
            # Number of interactions based on segment
            segment_interactions = {
                "Basic": np.random.poisson(2),
                "Premium": np.random.poisson(5),
                "Enterprise": np.random.poisson(8),
            }
            
            num_interactions = segment_interactions.get(customer["customer_segment"], 2)
            
            for i in range(max(1, num_interactions)):  # At least 1 interaction
                interaction_date = acquisition_date + timedelta(days=np.random.randint(0, 90))
                
                behavior_data.append({
                    "customer_id": customer["customer_id"],
                    "interaction_date": interaction_date,
                    "interaction_type": np.random.choice(["Purchase", "Browse", "Support", "Return"]),
                    "value": round(np.random.uniform(10, 500), 2) if np.random.random() > 0.3 else 0,
                    "channel": np.random.choice(["Website", "Mobile App", "Store", "Phone"]),
                })
        
        return pd.DataFrame(behavior_data)
    
    def _generate_cohort_analysis(self, customers_df: pd.DataFrame, behavior_df: pd.DataFrame) -> pd.DataFrame:
        """Generate cohort analysis data."""
        # Simplified cohort analysis - would be more complex in practice
        cohort_data = []
        
        customers_df["acquisition_month"] = pd.to_datetime(customers_df["acquisition_date"]).dt.to_period("M")
        
        for cohort_month in customers_df["acquisition_month"].unique():
            cohort_customers = customers_df[customers_df["acquisition_month"] == cohort_month]["customer_id"].tolist()
            
            # Calculate retention and revenue for this cohort
            cohort_behavior = behavior_df[behavior_df["customer_id"].isin(cohort_customers)]
            
            total_customers = len(cohort_customers)
            active_customers = cohort_behavior["customer_id"].nunique()
            total_revenue = cohort_behavior["value"].sum()
            
            cohort_data.append({
                "cohort_month": str(cohort_month),
                "total_customers": total_customers,
                "active_customers": active_customers,
                "retention_rate": round(active_customers / total_customers * 100, 2),
                "total_revenue": round(total_revenue, 2),
                "revenue_per_customer": round(total_revenue / total_customers, 2) if total_customers > 0 else 0,
            })
        
        return pd.DataFrame(cohort_data)
    
    def _get_channel_config(self, channel: str) -> Dict[str, Any]:
        """Get configuration for marketing channels."""
        configs = {
            "Email": {
                "base_impressions": 5000,
                "base_cost": 200,
                "base_ctr": 0.12,
                "base_conversion_rate": 0.05,
                "revenue_per_conversion": 150,
            },
            "Social Media": {
                "base_impressions": 20000,
                "base_cost": 800,
                "base_ctr": 0.04,
                "base_conversion_rate": 0.03,
                "revenue_per_conversion": 120,
            },
            "Google Ads": {
                "base_impressions": 15000,
                "base_cost": 1200,
                "base_ctr": 0.06,
                "base_conversion_rate": 0.08,
                "revenue_per_conversion": 200,
            },
            "Display": {
                "base_impressions": 50000,
                "base_cost": 600,
                "base_ctr": 0.02,
                "base_conversion_rate": 0.02,
                "revenue_per_conversion": 100,
            },
            "TV": {
                "base_impressions": 100000,
                "base_cost": 5000,
                "base_ctr": 0.001,  # TV doesn't have direct clicks
                "base_conversion_rate": 0.01,
                "revenue_per_conversion": 300,
            },
        }
        
        return configs.get(channel, configs["Email"])  # Default to Email config
    
    def _calculate_growth_rate(self, df: pd.DataFrame, metric_column: str) -> float:
        """Calculate actual growth rate from time series data."""
        if len(df) < 2:
            return 0.0
        
        # Sort by date
        df_sorted = df.sort_values(df.columns[0])  # Assume first column is date
        
        # Calculate period-over-period growth
        first_value = df_sorted[metric_column].iloc[0]
        last_value = df_sorted[metric_column].iloc[-1]
        
        if first_value == 0:
            return 0.0
        
        periods = len(df_sorted) - 1
        growth_rate = ((last_value / first_value) ** (1 / periods)) - 1
        
        return growth_rate