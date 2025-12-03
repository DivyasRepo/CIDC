#!/usr/bin/env python3
import json
from field_processor import FormProcessor
from data_generator import DataGenerator

def process_api(input_json_file, output_json_file):
    """Simple CLI API - reads JSON, processes it, writes output"""
    
    with open(input_json_file) as f:
        filled_data = json.load(f)
    
    processor = FormProcessor()
    generator = DataGenerator()
    
    # Process form
    hierarchical = processor.process(filled_data)
    
    # Generate dummy data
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
    
    # Build response
    result = {
        "status": "success",
        "message": "Form processed successfully",
        "metadata": {
            "total_fields": sum(len({k: v for k, v in f.items() if not k.endswith("_raw")}) for f in hierarchical.values()),
            "total_categories": len(hierarchical),
            "categories": list(hierarchical.keys())
        },
        "hierarchical_data": hierarchical,
        "dummy_filled_data": dummy_filled
    }
    
    # Write output
    with open(output_json_file, 'w') as f:
        json.dump(result, f, indent=2)
    
    print(f"✓ Processed successfully!")
    print(f"✓ Categories: {', '.join(result['metadata']['categories'])}")
    print(f"✓ Output saved to: {output_json_file}")

if __name__ == "__main__":
    import sys
    if len(sys.argv) != 3:
        print("Usage: python main_api.py <input_json> <output_json>")
        print("Example: python main_api.py sample_form.json output.json")
        sys.exit(1)
    
    process_api(sys.argv[1], sys.argv[2])
