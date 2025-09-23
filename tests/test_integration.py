import pytest
import time
import json
import pandas as pd
import numpy as np
from unittest.mock import patch, MagicMock
from src.feature_monitor.alerting import AlertManager, AlertSeverity
from src.feature_monitor.drift import psi, ks_test
from src.feature_monitor.metrics import compute_metrics


class TestIntegrationPipeline:
    """Integration test for producer -> consumer -> metrics-store -> alert pipeline."""
    
    def setup_method(self):
        """Set up test environment."""
        self.alert_manager = AlertManager()
        self.alerts_created = []
        
        # Mock the alert sending to capture alerts
        self.original_send_alert = self.alert_manager.send_alert
        self.alert_manager.send_alert = self._capture_alert
    
    def _capture_alert(self, condition):
        """Capture alerts for testing."""
        self.alerts_created.append(condition)
        # Don't actually send alerts in tests
    
    def test_drift_detection_pipeline(self):
        """Test full pipeline: generate data with drift -> detect -> create alert."""
        # Generate reference data (baseline)
        np.random.seed(42)
        reference_data = np.random.normal(50, 10, 1000)
        
        # Generate current data with drift (different distribution)
        current_data = np.random.normal(60, 12, 1000)  # Different mean and std
        
        # Compute PSI
        psi_value = psi(reference_data, current_data)
        assert psi_value > 0.2  # Should detect significant drift
        
        # Compute KS test
        ks_stat, ks_pvalue = ks_test(reference_data, current_data)
        assert ks_pvalue < 0.01  # Should reject null hypothesis
        
        # Simulate alert creation for PSI
        self.alert_manager.check_psi_alert(
            feature_name="test_feature",
            psi_value=psi_value,
            sample_values=current_data[:5].tolist()
        )
        
        # Simulate alert creation for KS
        self.alert_manager.check_ks_alert(
            feature_name="test_feature",
            pvalue=ks_pvalue,
            sample_values=current_data[:5].tolist()
        )
        
        # Verify alerts were created
        assert len(self.alerts_created) == 2
        
        # Check PSI alert
        psi_alert = self.alerts_created[0]
        assert psi_alert.feature_name == "test_feature"
        assert psi_alert.metric == "PSI"
        assert psi_alert.value == psi_value
        assert psi_alert.severity == AlertSeverity.WARNING
        
        # Check KS alert
        ks_alert = self.alerts_created[1]
        assert ks_alert.feature_name == "test_feature"
        assert ks_alert.metric == "KS_pvalue"
        assert ks_alert.value == ks_pvalue
        assert ks_alert.severity == AlertSeverity.WARNING
    
    def test_staleness_detection_pipeline(self):
        """Test staleness detection pipeline."""
        from datetime import datetime, timedelta
        
        # Simulate stale feature (last seen 2 days ago)
        stale_timestamp = datetime.now() - timedelta(days=2)
        
        self.alert_manager.check_staleness_alert(
            feature_name="stale_feature",
            last_seen=stale_timestamp
        )
        
        # Verify alert was created
        assert len(self.alerts_created) == 1
        
        alert = self.alerts_created[0]
        assert alert.feature_name == "stale_feature"
        assert alert.metric == "staleness_seconds"
        assert alert.severity == AlertSeverity.WARNING
        assert alert.value > 86400  # More than 1 day in seconds
    
    def test_schema_violation_pipeline(self):
        """Test schema violation detection pipeline."""
        # Simulate high violation rate (5%)
        violation_rate = 0.05
        total_rows = 1000
        
        self.alert_manager.check_schema_violations_alert(
            feature_name="problematic_feature",
            violation_rate=violation_rate,
            total_rows=total_rows,
            sample_values=[1, 2, 3, 4, 5]
        )
        
        # Verify alert was created
        assert len(self.alerts_created) == 1
        
        alert = self.alerts_created[0]
        assert alert.feature_name == "problematic_feature"
        assert alert.metric == "schema_violation_rate"
        assert alert.value == violation_rate
        assert alert.threshold == 0.01
        assert alert.severity == AlertSeverity.WARNING
    
    def test_metrics_computation_pipeline(self):
        """Test metrics computation pipeline."""
        # Create test data
        df = pd.DataFrame({
            'feature_value': np.random.normal(50, 10, 100),
            'category': np.random.choice(['A', 'B', 'C'], 100)
        })
        
        # Compute metrics
        metrics = compute_metrics(df, 'feature_value')
        
        # Verify metrics structure
        expected_keys = ['count', 'nulls', 'mean', 'std', 'min', 'p50', 'p95', 'max']
        for key in expected_keys:
            assert key in metrics
        
        # Verify reasonable values
        assert metrics['count'] == 100
        assert metrics['nulls'] == 0
        assert 40 < metrics['mean'] < 60  # Should be around 50
        assert metrics['std'] > 0
        assert metrics['min'] < metrics['max']
    
    def test_critical_alert_thresholds(self):
        """Test critical alert thresholds."""
        # Test critical PSI alert
        self.alert_manager.check_psi_alert(
            feature_name="critical_feature",
            psi_value=0.5,  # Above 0.4 threshold
            sample_values=[1, 2, 3, 4, 5]
        )
        
        # Test critical staleness alert
        from datetime import datetime, timedelta
        very_stale_timestamp = datetime.now() - timedelta(days=10)  # 10 days ago
        
        self.alert_manager.check_staleness_alert(
            feature_name="very_stale_feature",
            last_seen=very_stale_timestamp
        )
        
        # Verify critical alerts were created
        assert len(self.alerts_created) == 2
        
        # Check PSI critical alert
        psi_alert = self.alerts_created[0]
        assert psi_alert.severity == AlertSeverity.CRITICAL
        assert psi_alert.threshold == 0.4
        
        # Check staleness critical alert
        staleness_alert = self.alerts_created[1]
        assert staleness_alert.severity == AlertSeverity.CRITICAL
        assert staleness_alert.metric == "staleness_seconds"
    
    def teardown_method(self):
        """Clean up after test."""
        # Restore original method
        self.alert_manager.send_alert = self.original_send_alert
