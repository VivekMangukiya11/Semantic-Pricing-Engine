#!/usr/bin/env python3
"""
Simple API Endpoint Test Script
Tests all major API endpoints to ensure they're working correctly
"""

import requests
import json
import time
from typing import Dict, Any

BASE_URL = "http://localhost:8000"

def test_health_endpoints():
    """Test health check endpoints"""
    print("🔍 Testing Health Endpoints...")
    
    # Test live health
    try:
        response = requests.get(f"{BASE_URL}/api/v1/health/live")
        if response.status_code == 200:
            print("✅ Health Live: OK")
        else:
            print(f"❌ Health Live: Failed ({response.status_code})")
            return False
    except Exception as e:
        print(f"❌ Health Live: Error - {e}")
        return False
    
    # Test ready health
    try:
        response = requests.get(f"{BASE_URL}/api/v1/health/ready")
        if response.status_code == 200:
            print("✅ Health Ready: OK")
        else:
            print(f"❌ Health Ready: Failed ({response.status_code})")
            return False
    except Exception as e:
        print(f"❌ Health Ready: Error - {e}")
        return False
    
    # Test comprehensive health
    try:
        response = requests.get(f"{BASE_URL}/api/v1/health/")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Health Check: OK (Status: {data.get('status', 'unknown')})")
        else:
            print(f"❌ Health Check: Failed ({response.status_code})")
            return False
    except Exception as e:
        print(f"❌ Health Check: Error - {e}")
        return False
    
    return True

def test_material_endpoints():
    """Test material search endpoints"""
    print("\n🔍 Testing Material Endpoints...")
    
    # Test material search
    try:
        response = requests.get(f"{BASE_URL}/api/v1/material/price", params={
            "query": "waterproof tile adhesive",
            "limit": 3
        })
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Material Search: OK (found {len(data.get('results', []))} results)")
            
            # Test getting first material details
            if data.get('results'):
                first_material = data['results'][0]
                # Note: The material search doesn't return IDs, so we can't test individual material details
                print(f"✅ Material Search Results: {first_material.get('material_name', 'Unknown')}")
        else:
            print(f"❌ Material Search: Failed ({response.status_code})")
            return False
    except Exception as e:
        print(f"❌ Material Search: Error - {e}")
        return False
    
    # Test material statistics
    try:
        response = requests.get(f"{BASE_URL}/api/v1/material/stats/overview")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Material Statistics: OK (Total: {data.get('total_materials', 0)} materials)")
        else:
            print(f"❌ Material Statistics: Failed ({response.status_code})")
            return False
    except Exception as e:
        print(f"❌ Material Statistics: Error - {e}")
        return False
    
    return True

def test_quote_endpoints():
    """Test quote creation and retrieval"""
    print("\n🔍 Testing Quote Endpoints...")
    
    # Create a test quote
    quote_data = {
        "transcript": "Need waterproof glue and 60x60cm matte white wall tiles for bathroom walls in Paris",
        "region": "Île-de-France"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/v1/generate-proposal/", json=quote_data)
        if response.status_code == 200:
            data = response.json()
            quote_id = data.get('quote_id')
            print(f"✅ Quote Creation: OK (ID: {quote_id})")
            
            # Test getting quote details
            if quote_id:
                detail_response = requests.get(f"{BASE_URL}/api/v1/generate-proposal/{quote_id}")
                if detail_response.status_code == 200:
                    print("✅ Quote Details: OK")
                else:
                    print(f"❌ Quote Details: Failed ({detail_response.status_code})")
        else:
            print(f"❌ Quote Creation: Failed ({response.status_code})")
            return False
    except Exception as e:
        print(f"❌ Quote Creation: Error - {e}")
        return False
    
    return True

def test_feedback_endpoints():
    """Test feedback submission"""
    print("\n🔍 Testing Feedback Endpoints...")
    
    # Submit test feedback (using a dummy quote ID)
    feedback_data = {
        "quote_id": "00000000-0000-0000-0000-000000000000",  # Dummy UUID
        "user_type": "contractor",
        "verdict": "accurate",
        "comment": "Excellent service and accurate pricing"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/v1/feedback/", json=feedback_data)
        if response.status_code == 200:
            print("✅ Feedback Submission: OK")
        else:
            print(f"❌ Feedback Submission: Failed ({response.status_code})")
            return False
    except Exception as e:
        print(f"❌ Feedback Submission: Error - {e}")
        return False
    
    return True

def test_performance():
    """Test API performance"""
    print("\n🔍 Testing Performance...")
    
    start_time = time.time()
    
    # Make multiple requests to test performance
    for i in range(5):
        try:
            response = requests.get(f"{BASE_URL}/api/v1/material/price", params={
                "query": f"tile adhesive test {i}",
                "limit": 3
            })
            if response.status_code != 200:
                print(f"❌ Performance test failed on request {i+1}")
                return False
        except Exception as e:
            print(f"❌ Performance test error on request {i+1}: {e}")
            return False
    
    end_time = time.time()
    avg_time = (end_time - start_time) / 5
    
    print(f"✅ Performance: OK (avg {avg_time:.2f}s per request)")
    return True

def main():
    """Run all tests"""
    print("🚀 Smart Semantic Pricing Engine - API Endpoint Tests")
    print("=" * 60)
    
    tests = [
        ("Health Endpoints", test_health_endpoints),
        ("Material Endpoints", test_material_endpoints),
        ("Quote Endpoints", test_quote_endpoints),
        ("Feedback Endpoints", test_feedback_endpoints),
        ("Performance", test_performance)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
            else:
                print(f"❌ {test_name} test failed")
        except Exception as e:
            print(f"❌ {test_name} test error: {e}")
    
    print("\n" + "=" * 60)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! API is working correctly.")
        return True
    else:
        print("❌ Some tests failed. Please check the API setup.")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
