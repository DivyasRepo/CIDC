#!/usr/bin/env python3
"""
Test script for Advanced Form Normalizer API
Run this after starting the server to verify functionality
"""

import requests
import json
import sys
from pathlib import Path


def test_health():
    """Test health endpoint"""
    print("\n[*] Testing health endpoint...")
    try:
        response = requests.get('http://localhost:8000/health')
        if response.status_code == 200:
            data = response.json()
            print(f"[✓] Health check passed")
            print(f"    Status: {data.get('status')}")
            print(f"    Service: {data.get('service')}")
            print(f"    Version: {data.get('version')}")
            return True
        else:
            print(f"[✗] Unexpected status code: {response.status_code}")
            return False
    except Exception as e:
        print(f"[✗] Error: {e}")
        return False


def test_process_sample():
    """Test process endpoint with sample data"""
    print("\n[*] Testing process endpoint...")
    
    sample_data = {
        "pages": [{
            "fields": [
                {
                    "field_label": "Name",
                    "field_value": "",
                    "coordinates": {"x0": 42.84, "y0": 48.6, "x1": 427.8, "y1": 65.28},
                    "field_flags": 0
                },
                {
                    "field_label": "DOB (MM/DD/YYYY):",
                    "field_value": "",
                    "coordinates": {"x0": 527.4, "y0": 48.6, "x1": 602.52, "y1": 65.28},
                    "field_flags": 0
                },
                {
                    "field_label": "Address:",
                    "field_value": "",
                    "coordinates": {"x0": 55.68, "y0": 98.88, "x1": 427.8, "y1": 115.56},
                    "field_flags": 0
                },
                {
                    "field_label": "Other",
                    "field_value": "Off",
                    "coordinates": {"x0": 55.56, "y0": 70.8, "x1": 63.84, "y1": 78.24},
                    "field_flags": 49152
                },
                {
                    "field_label": "Other",
                    "field_value": "Off",
                    "coordinates": {"x0": 91.08, "y0": 70.8, "x1": 99.36, "y1": 78.24},
                    "field_flags": 49152
                },
                {
                    "field_label": "Insurance Provider:",
                    "field_value": "",
                    "coordinates": {"x0": 126.96, "y0": 180.24, "x1": 427.8, "y1": 196.92},
                    "field_flags": 0
                },
                {
                    "field_label": "Primary Reason for Visit:",
                    "field_value": "",
                    "coordinates": {"x0": 126.96, "y0": 283.68, "x1": 602.16, "y1": 311.28},
                    "field_flags": 0
                },
                {
                    "field_label": "Diabetes",
                    "field_value": "",
                    "coordinates": {"x0": 367.32, "y0": 366.72, "x1": 375.6, "y1": 374.16},
                    "field_flags": 0
                },
                {
                    "field_label": "Hypertension",
                    "field_value": "",
                    "coordinates": {"x0": 440.04, "y0": 366.72, "x1": 448.32, "y1": 374.16},
                    "field_flags": 0
                },
                {
                    "field_label": "Medications:",
                    "field_value": "",
                    "coordinates": {"x0": 55.68, "y0": 420.48, "x1": 427.8, "y1": 465.6},
                    "field_flags": 0
                },
                {
                    "field_label": "Occupation:",
                    "field_value": "",
                    "coordinates": {"x0": 140.04, "y0": 549.12, "x1": 427.8, "y1": 565.8},
                    "field_flags": 0
                }
            ]
        }]
    }
    
    try:
        response = requests.post(
            'http://localhost:8000/api/v1/process',
            json=sample_data
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"[✓] Process request successful")
            print(f"    Status: {data.get('status')}")
            print(f"    Message: {data.get('message')}")
            
            metadata = data.get('metadata', {})
            print(f"    Total Fields: {metadata.get('total_fields')}")
            print(f"    Total Categories: {metadata.get('total_categories')}")
            
            # Show categories
            categories = metadata.get('categories', [])
            print(f"    Categories Found:")
            for cat in categories:
                print(f"      - {cat}")
            
            # Show sample filled data
            print(f"\n[*] Sample Filled Data:")
            dummy = data.get('dummy_filled_data', {})
            for category, fields in list(dummy.items())[:2]:
                print(f"    {category}:")
                for field, value in list(fields.items())[:2]:
                    print(f"      - {field}: {value}")
            
            return True
        else:
            print(f"[✗] Unexpected status code: {response.status_code}")
            print(f"    Response: {response.text}")
            return False
    
    except requests.exceptions.ConnectionError:
        print(f"[✗] Connection error - is the server running?")
        print(f"    Make sure to run: python main_api.py")
        return False
    except Exception as e:
        print(f"[✗] Error: {e}")
        return False


def test_file_process():
    """Test process endpoint with sample_form.json"""
    print("\n[*] Testing with sample_form.json...")
    
    sample_file = Path(__file__).parent / "sample_form.json"
    
    if not sample_file.exists():
        print(f"[✗] sample_form.json not found at {sample_file}")
        return False
    
    try:
        with open(sample_file) as f:
            form_data = json.load(f)
        
        response = requests.post(
            'http://localhost:8000/api/v1/process',
            json=form_data
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"[✓] File processing successful")
            metadata = data.get('metadata', {})
            print(f"    Total Fields: {metadata.get('total_fields')}")
            print(f"    Total Categories: {metadata.get('total_categories')}")
            return True
        else:
            print(f"[✗] Processing failed: {response.status_code}")
            return False
    
    except Exception as e:
        print(f"[✗] Error: {e}")
        return False


def main():
    """Run all tests"""
    print("="*60)
    print("Advanced Form Normalizer API - Test Suite")
    print("="*60)
    
    results = []
    
    # Test 1: Health check
    results.append(("Health Check", test_health()))
    
    # Test 2: Process sample data
    results.append(("Process Sample Data", test_process_sample()))
    
    # Test 3: Process file
    results.append(("Process sample_form.json", test_file_process()))
    
    # Summary
    print("\n" + "="*60)
    print("Test Summary")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "[✓]" if result else "[✗]"
        print(f"{status} {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n[✓] All tests passed!")
        print("\nServer is running correctly. You can now:")
        print("  1. Visit http://localhost:8000/ for interactive docs")
        print("  2. Access http://localhost:8000/docs for Swagger UI")
        print("  3. Use POST /api/v1/process with your form JSON")
        return 0
    else:
        print("\n[✗] Some tests failed")
        print("\nTroubleshooting:")
        print("  1. Make sure the server is running: python main_api.py")
        print("  2. Check that port 8000 is available")
        print("  3. Verify Python 3.13+ is installed")
        print("  4. Install requirements: pip install -r requirements.txt")
        return 1


if __name__ == "__main__":
    sys.exit(main())
