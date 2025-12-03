#!/usr/bin/env python3
"""Test API with requests library"""

import requests
import json
import time

# Give server time to start
time.sleep(2)

try:
    # Test GET
    print("Testing GET /...")
    r = requests.get("http://127.0.0.1:8000/")
    print(f"✓ GET: {r.status_code}")
    
    # Test POST
    print("\nTesting POST /process...")
    with open("sample_form.json") as f:
        form_data = json.load(f)
    
    r = requests.post("http://127.0.0.1:8000/process", json=form_data)
    print(f"✓ POST: {r.status_code}")
    
    result = r.json()
    print(f"\nStatus: {result['status']}")
    print(f"Categories: {', '.join(result['metadata']['categories'])}")
    print(f"Total fields: {result['metadata']['total_fields']}")
    
    print("\n✓✓✓ API WORKING! ✓✓✓")
    print("\nSample checkbox group from Patient Information:")
    pi = result['hierarchical_data']['Patient Information']
    for field_name, field_value in pi.items():
        if not field_name.endswith('_raw') and isinstance(field_value, dict):
            if any(isinstance(v, bool) for v in field_value.values()):
                print(f"\n{field_name}:")
                for option, checked in field_value.items():
                    status = "✓" if checked else "✗"
                    print(f"  {status} {option}: {checked}")
                break
    
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()
