import json
from field_processor import FormProcessor
from data_generator import DataGenerator

print("Loading processors...")
processor = FormProcessor()
generator = DataGenerator()

with open('sample_form.json') as f:
    data = json.load(f)

print("Processing...")
h = processor.process(data)
print(f"Processed: {len(h)} categories")

print("Generating dummy...")
for cat in h.keys():
    for field in h[cat].keys():
        val = h[cat][field]
        if isinstance(val, dict) and any(isinstance(v, bool) for v in val.values()):
            filled = generator.generate_checkbox_group(field)
        elif isinstance(val, list):
            pass
        else:
            filled = generator.fill_field(field, cat)

print("✓ Complete!")
