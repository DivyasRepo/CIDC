#!/usr/bin/env python3
"""Test the API logic locally"""

import json
from field_processor import FormProcessor
from data_generator import DataGenerator

with open('sample_form.json') as f:
    form_data = json.load(f)

processor = FormProcessor()
generator = DataGenerator()

try:
    # Step 1: Process form
    hierarchical = processor.process(form_data)
    print("✓ Step 1: Form processing complete")
    
    # Step 2: Generate dummy data
    dummy_filled = {}
    for category, fields in hierarchical.items():
        dummy_filled[category] = {}
        for field_name, field_data in fields.items():
            # Skip raw checkbox data fields
            if field_name.endswith("_raw"):
                continue
            
            # Check if it's a checkbox group (dict with boolean values)
            if isinstance(field_data, dict) and any(isinstance(v, bool) for v in field_data.values()):
                dummy_filled[category][field_name] = generator.generate_checkbox_group(field_name)
            elif isinstance(field_data, list):
                continue
            else:
                dummy_filled[category][field_name] = generator.fill_field(field_name, category)
    
    print("✓ Step 2: Dummy data generation complete")
    
    # Step 3: Create response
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
    
    print("✓ Step 3: Response creation complete")
    print(f"\nResponse has {len(response)} top-level keys")
    print(f"Categories: {response['metadata']['categories']}")
    print(f"Sample Gender field from Patient Information:")
    if 'Patient Information' in hierarchical:
        for k, v in hierarchical['Patient Information'].items():
            if 'gender' in k.lower():
                print(f"  {k}: {v}")
                break
    
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()
