#!/usr/bin/env python3
"""
Validation script to test all Data Science Toolkit capabilities.
Run this script to verify the toolkit is working correctly.
"""

import sys
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from data_science_toolkit.core.config import load_config
from data_science_toolkit.core.logging import setup_logging, get_logger
from data_science_toolkit.data.profiler import DataProfiler
from data_science_toolkit.data.loader import DataLoader
from data_science_toolkit.synthetic.generator import SyntheticDataGenerator
from data_science_toolkit.synthetic.scenarios import ScenarioGenerator, GrowthScenario
from data_science_toolkit.synthetic.tabular import TabularSynthesizer

logger = get_logger(__name__)


class ToolkitValidator:
    """Validates all toolkit capabilities."""
    
    def __init__(self):
        """Initialize validator."""
        self.config = load_config()
        setup_logging(self.config.log_level)
        self.test_results = {}
        
        logger.info("Starting Data Science Toolkit validation")
    
    def validate_all(self) -> dict:
        """Run all validation tests.
        
        Returns:
            dict: Test results
        """
        tests = [
            ("Core Configuration", self.test_core_config),
            ("Data Profiling", self.test_data_profiling),
            ("Data Loading", self.test_data_loading),
            ("Template Synthetic Data", self.test_template_generation),
            ("SDV Synthetic Data", self.test_sdv_generation),
            ("Scenario Generation", self.test_scenario_generation),
        ]
        
        for test_name, test_func in tests:
            try:
                logger.info(f"Running test: {test_name}")
                result = test_func()
                self.test_results[test_name] = {"status": "PASS", "details": result}
                logger.info(f"✅ {test_name}: PASSED")
            except Exception as e:
                self.test_results[test_name] = {"status": "FAIL", "error": str(e)}
                logger.error(f"❌ {test_name}: FAILED - {e}")
        
        return self.test_results
    
    def test_core_config(self) -> dict:
        """Test core configuration loading."""
        config = load_config()
        
        # Test basic config attributes
        required_attrs = ['database_url', 'debug', 'log_level']
        for attr in required_attrs:
            if not hasattr(config, attr):
                raise AssertionError(f"Config missing required attribute: {attr}")
        
        return {"config_loaded": True, "attributes_present": len(required_attrs)}
    
    def test_data_profiling(self) -> dict:
        """Test data profiling capabilities."""
        # Create test data
        test_data = pd.DataFrame({
            'numeric_col': np.random.randn(100),
            'categorical_col': np.random.choice(['A', 'B', 'C'], 100),
            'date_col': pd.date_range('2023-01-01', periods=100),
            'missing_col': [np.nan if i % 10 == 0 else i for i in range(100)]
        })
        
        profiler = DataProfiler()
        
        # Test quick summary
        summary = profiler.quick_summary(test_data)
        assert 'basic_info' in summary
        assert 'missing_data' in summary
        
        # Test quality assessment
        quality = profiler.data_quality_assessment(test_data)
        assert 'overall_score' in quality
        assert 0 <= quality['overall_score'] <= 1
        
        # Test profile generation (minimal config for speed)
        config_overrides = {"minimal": True}
        profiler_minimal = DataProfiler(config_overrides)
        profile = profiler_minimal.profile_dataframe(test_data, "Test Profile")
        
        return {
            "test_data_shape": test_data.shape,
            "summary_categories": len(summary),
            "quality_score": quality['overall_score'],
            "profile_generated": profile is not None
        }
    
    def test_data_loading(self) -> dict:
        """Test data loading capabilities."""
        loader = DataLoader()
        
        # Create test CSV
        test_data = pd.DataFrame({
            'col1': range(10),
            'col2': ['A', 'B'] * 5,
            'col3': np.random.randn(10)
        })
        
        test_file = Path("test_data.csv")
        test_data.to_csv(test_file, index=False)
        
        try:
            # Test file loading
            loaded_data = loader.load_file(test_file)
            assert loaded_data.shape == test_data.shape
            
            # Test file info
            file_info = loader.get_file_info(test_file)
            assert file_info['exists'] is True
            
            return {
                "file_loaded": True,
                "shape_matches": loaded_data.shape == test_data.shape,
                "file_info_complete": 'size_bytes' in file_info
            }
        
        finally:
            # Cleanup
            if test_file.exists():
                test_file.unlink()
    
    def test_template_generation(self) -> dict:
        """Test template-based synthetic data generation."""
        generator = SyntheticDataGenerator(random_seed=42)
        
        templates = ["ecommerce", "financial", "healthcare", "marketing", "iot"]
        results = {}
        
        for template in templates:
            data = generator.generate_from_template(template, num_rows=50)  # Small for speed
            results[template] = {
                "shape": data.shape,
                "has_data": len(data) > 0,
                "columns": len(data.columns)
            }
        
        return results
    
    def test_sdv_generation(self) -> dict:
        """Test SDV-based synthetic data generation."""
        # Create simple training data
        training_data = pd.DataFrame({
            'age': np.random.randint(18, 80, 100),
            'income': np.random.exponential(50000, 100),
            'category': np.random.choice(['A', 'B', 'C'], 100)
        })
        
        # Use fast Gaussian Copula for testing
        synthesizer = TabularSynthesizer(model_type="gaussian_copula")
        synthesizer.fit(training_data)
        
        # Generate synthetic data
        synthetic_data = synthesizer.sample(num_rows=50)
        
        # Basic validation
        assert synthetic_data.shape[1] == training_data.shape[1]
        assert len(synthetic_data) == 50
        
        # Test quality evaluation
        quality_metrics = synthesizer.evaluate_quality(synthetic_data)
        
        return {
            "model_fitted": True,
            "synthetic_generated": synthetic_data.shape,
            "quality_score": quality_metrics.get('overall_score', 0),
            "columns_match": synthetic_data.shape[1] == training_data.shape[1]
        }
    
    def test_scenario_generation(self) -> dict:
        """Test scenario-based generation."""
        scenario_gen = ScenarioGenerator(random_seed=42)
        
        # Define a simple growth scenario
        growth_scenario = GrowthScenario(
            scenario_name="Test Scenario",
            growth_rate_monthly=0.1,
            duration_months=2,  # Short for testing
            growth_drivers=["increased_marketing"],
            constraints={},
            start_date=datetime(2024, 1, 1),
            base_metrics={"daily_revenue": 10000, "monthly_new_customers": 500}
        )
        
        # Test different scenario types
        revenue_data = scenario_gen.simulate_revenue_growth(growth_scenario, "daily")
        customer_data = scenario_gen.simulate_customer_acquisition(growth_scenario)
        marketing_data = scenario_gen.simulate_marketing_impact(growth_scenario)
        
        return {
            "revenue_simulation": revenue_data.shape,
            "customer_simulation": {k: v.shape if isinstance(v, pd.DataFrame) else type(v).__name__ 
                                   for k, v in customer_data.items()},
            "marketing_simulation": marketing_data.shape,
            "all_generated": all([
                len(revenue_data) > 0,
                len(customer_data['customers']) > 0,
                len(marketing_data) > 0
            ])
        }
    
    def print_summary(self) -> None:
        """Print validation summary."""
        print("\n" + "="*60)
        print("DATA SCIENCE TOOLKIT VALIDATION SUMMARY")
        print("="*60)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results.values() if result['status'] == 'PASS')
        
        print(f"Total Tests: {total_tests}")
        print(f"Passed: {passed_tests}")
        print(f"Failed: {total_tests - passed_tests}")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        print("\nDetailed Results:")
        print("-" * 40)
        
        for test_name, result in self.test_results.items():
            status_symbol = "✅" if result['status'] == 'PASS' else "❌"
            print(f"{status_symbol} {test_name}: {result['status']}")
            
            if result['status'] == 'FAIL':
                print(f"   Error: {result['error']}")
            elif 'details' in result:
                # Print key details for passed tests
                details = result['details']
                if isinstance(details, dict):
                    for key, value in list(details.items())[:3]:  # Show first 3 details
                        print(f"   {key}: {value}")
        
        print("\n" + "="*60)
        
        if passed_tests == total_tests:
            print("🎉 ALL TESTS PASSED! The Data Science Toolkit is ready to use.")
        else:
            print(f"⚠️  {total_tests - passed_tests} tests failed. Check logs for details.")
        
        print("="*60)


def main():
    """Main validation function."""
    validator = ToolkitValidator()
    results = validator.validate_all()
    validator.print_summary()
    
    # Return appropriate exit code
    failed_tests = sum(1 for result in results.values() if result['status'] == 'FAIL')
    sys.exit(failed_tests)


if __name__ == "__main__":
    main()