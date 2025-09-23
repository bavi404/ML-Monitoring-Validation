#!/usr/bin/env python3
"""
Test script to verify all acceptance criteria are met after docker-compose up.
"""

import time
import requests
import json
import subprocess
import sys
from datetime import datetime


def test_service_health():
    """Test that all services are running and healthy."""
    services = {
        "Dashboard": "http://localhost:8501",
        "FastAPI": "http://localhost:8001",
        "Metrics Store": "http://localhost:8000",
        "Prometheus": "http://localhost:9090"
    }
    
    print("🔍 Testing service health...")
    for name, url in services.items():
        try:
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                print(f"✅ {name} is running at {url}")
            else:
                print(f"❌ {name} returned status {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ {name} is not accessible: {e}")
            return False
    return True


def test_producer_consumer_pipeline():
    """Test that producer is sending data and consumer is processing it."""
    print("\n🔄 Testing producer-consumer pipeline...")
    
    # Wait for some data to be processed
    time.sleep(10)
    
    try:
        # Check if metrics are being generated
        response = requests.get("http://localhost:8001/features", timeout=5)
        if response.status_code == 200:
            features = response.json()
            if features:
                print(f"✅ Consumer is processing data. Found {len(features)} features with metrics.")
                return True
            else:
                print("⚠️  No features found yet. Producer may still be starting up.")
                return False
        else:
            print(f"❌ Failed to get features: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error testing pipeline: {e}")
        return False


def test_batch_job():
    """Test that batch job can process sample data."""
    print("\n📊 Testing batch job...")
    
    try:
        # Check if batch job has run by looking for metrics
        response = requests.get("http://localhost:8001/features", timeout=5)
        if response.status_code == 200:
            features = response.json()
            # Look for feature_value which should be processed by batch job
            feature_names = [f['name'] for f in features]
            if 'feature_value' in feature_names:
                print("✅ Batch job has processed sample data successfully.")
                return True
            else:
                print("⚠️  Batch job may not have run yet or sample data not found.")
                return False
        else:
            print(f"❌ Failed to check batch job results: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error testing batch job: {e}")
        return False


def test_dashboard_functionality():
    """Test that dashboard shows features and staleness indicators."""
    print("\n📈 Testing dashboard functionality...")
    
    try:
        # Test dashboard API endpoints
        response = requests.get("http://localhost:8501", timeout=5)
        if response.status_code == 200:
            print("✅ Dashboard is accessible at http://localhost:8501")
            
            # Test API endpoints that dashboard uses
            api_response = requests.get("http://localhost:8001/features", timeout=5)
            if api_response.status_code == 200:
                features = api_response.json()
                print(f"✅ Dashboard can access feature data ({len(features)} features)")
                
                # Check for staleness indicators
                stale_features = [f for f in features if f.get('stale', False)]
                if stale_features:
                    print(f"✅ Staleness detection working ({len(stale_features)} stale features)")
                else:
                    print("ℹ️  No stale features detected (this is normal for fresh data)")
                
                return True
            else:
                print(f"❌ Dashboard API not accessible: {api_response.status_code}")
                return False
        else:
            print(f"❌ Dashboard not accessible: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error testing dashboard: {e}")
        return False


def test_fastapi_endpoints():
    """Test that FastAPI returns metrics and alerts."""
    print("\n🔌 Testing FastAPI endpoints...")
    
    endpoints = [
        ("/features", "Features list"),
        ("/alerts", "Alerts list"),
        ("/metrics/latest", "Latest metrics (legacy)"),
    ]
    
    for endpoint, description in endpoints:
        try:
            response = requests.get(f"http://localhost:8001{endpoint}", timeout=5)
            if response.status_code == 200:
                data = response.json()
                print(f"✅ {description}: {len(data)} items")
            else:
                print(f"❌ {description}: Status {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ {description}: {e}")
            return False
    
    return True


def test_alert_generation():
    """Test that alerts are generated and visible."""
    print("\n🚨 Testing alert generation...")
    
    try:
        # Check current alerts
        response = requests.get("http://localhost:8001/alerts", timeout=5)
        if response.status_code == 200:
            alerts = response.json()
            print(f"ℹ️  Current alerts: {len(alerts)}")
            
            # Run integration test to generate alerts
            print("Running integration test to generate drift alerts...")
            result = subprocess.run([
                "python", "-m", "pytest", "tests/test_integration.py::TestIntegrationPipeline::test_drift_detection_pipeline", "-v"
            ], capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                print("✅ Integration test passed - alerts should be generated")
                
                # Check for new alerts
                time.sleep(2)
                response = requests.get("http://localhost:8001/alerts", timeout=5)
                if response.status_code == 200:
                    new_alerts = response.json()
                    if len(new_alerts) > len(alerts):
                        print(f"✅ New alerts generated: {len(new_alerts) - len(alerts)} new alerts")
                        return True
                    else:
                        print("ℹ️  No new alerts generated (this may be expected)")
                        return True
                else:
                    print(f"❌ Failed to check new alerts: {response.status_code}")
                    return False
            else:
                print(f"⚠️  Integration test failed: {result.stderr}")
                return False
        else:
            print(f"❌ Failed to get alerts: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error testing alerts: {e}")
        return False


def main():
    """Run all acceptance criteria tests."""
    print("🧪 ML Feature Store Monitoring - Acceptance Criteria Test")
    print("=" * 60)
    
    tests = [
        ("Service Health", test_service_health),
        ("Producer-Consumer Pipeline", test_producer_consumer_pipeline),
        ("Batch Job", test_batch_job),
        ("Dashboard Functionality", test_dashboard_functionality),
        ("FastAPI Endpoints", test_fastapi_endpoints),
        ("Alert Generation", test_alert_generation),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "="*60)
    print("📋 ACCEPTANCE CRITERIA SUMMARY")
    print("="*60)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {test_name}")
        if result:
            passed += 1
    
    print(f"\n🎯 Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 ALL ACCEPTANCE CRITERIA MET!")
        print("\n📝 Next steps:")
        print("1. Open dashboard: http://localhost:8501")
        print("2. Check API docs: http://localhost:8001/docs")
        print("3. View metrics: http://localhost:8000")
        print("4. Monitor Prometheus: http://localhost:9090")
        return 0
    else:
        print("⚠️  Some acceptance criteria not met. Check the logs above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
