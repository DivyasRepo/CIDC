#!/usr/bin/env python3
"""Test the endpoint logic directly"""

import json
import asyncio
from fastapi import Request
from fastapi.datastructures import UploadFile
from io import BytesIO
from field_processor import FormProcessor
from data_generator import DataGenerator

# Load sample form
with open('sample_form.json') as f:
    form_data = json.load(f)

processor = FormProcessor()
generator = DataGenerator()

async def test_endpoint():
    try:
        # Simulate the endpoint logic
        filled_data = form_data
        
        # Validate
        if not isinstance(filled_data, dict) or "pages" not in filled_data:
            print("✗ Validation failed")
            return
        
        # Process form
        hierarchical = processor.process(filled_data)
        print("✓ Process form OK")
        
        # Generate dummy
        dummy_filled = {}
        for category, fields in hierarchical.items():
            dummy_filled[category] = {}
            for field_name, field_data in fields.items():
                if field_name.endswith("_raw"):
                    continue
                
                if isinstance(field_data, dict) and any(isinstance(v, bool) for v in field_data.values()):
                    dummy_filled[category][field_name] = generator.generate_checkbox_group(field_name)
                elif isinstance(field_data, list):
                    continue
                else:
                    dummy_filled[category][field_name] = generator.fill_field(field_name, category)
        
        print("✓ Generate dummy OK")
        
        # Build response
        response = {
            "status": "success",
            "message": "Form processed successfully",
            "metadata": {
                "total_fields": sum(len({k: v for k, v in fields.items() if not k.endswith("_raw")}) for fields in hierarchical.values()),
                "total_categories": len(hierarchical),
                "categories": list(hierarchical.keys())
            },
            "hierarchical_data": hierarchical,
            "dummy_filled_data": dummy_filled
        }
        
        print("✓ Build response OK")
        print(f"✓ Response has {len(response)} keys")
        print(f"Categories: {response['metadata']['categories']}")
        
        # Test JSON serialization
        json_str = json.dumps(response, indent=2)
        print(f"✓ JSON serialization OK ({len(json_str)} bytes)")
        
    except Exception as e:
        print(f"✗ Error: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()

asyncio.run(test_endpoint())
