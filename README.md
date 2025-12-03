# Advanced Form Normalizer API v2.0

A professional FastAPI server that intelligently processes PDF form JSON data. Automatically categorizes fields, groups checkboxes, eliminates "undefined" labels, and fills with realistic test data.

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the API server
python main_api.py
```

Server runs at: http://localhost:8000

## Features

- **Smart Checkbox Grouping**: Groups spatially-close checkboxes using 80px proximity threshold
- **Pattern-Based Categorization**: 7 medical form categories with 100+ keyword patterns
- **Eliminates "Undefined" Labels**: Intelligently infers field meaning from context
- **Realistic Dummy Data**: Generates contextually appropriate test values
- **Hierarchical Output**: Organizes fields into 7 semantic categories
- **Python 3.13 Compatible**: Uses raw dictionaries instead of Pydantic models

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Interactive documentation |
| GET | `/health` | Health check |
| POST | `/api/v1/process` | Process form JSON |

## Usage Example

```python
import requests
import json

with open('form_data.json') as f:
    form_data = json.load(f)

response = requests.post(
    'http://localhost:8000/api/v1/process',
    json=form_data
)

result = response.json()
print(json.dumps(result, indent=2))
```

## Input Format

```json
{
  "pages": [
    {
      "fields": [
        {
          "field_label": "Name",
          "field_value": "",
          "coordinates": {"x0": 42.84, "y0": 48.6, "x1": 427.8, "y1": 65.28},
          "field_flags": 0
        },
        {
          "field_label": "Gender",
          "field_value": "Off",
          "coordinates": {"x0": 55.56, "y0": 70.8, "x1": 63.84, "y1": 78.24},
          "field_flags": 49152
        }
      ]
    }
  ]
}
```

## Output Format

```json
{
  "status": "success",
  "message": "Form processed successfully...",
  "hierarchical_data": {
    "Patient Information": {
      "Name": {...},
      "Gender": [{...}, {...}]
    },
    "Insurance Information": {...},
    "Reason for Visit": {...},
    "Medical History": {...},
    "Lifestyle": {...},
    "Pharmacy": {...},
    "Signature": {...}
  },
  "dummy_filled_data": {
    "Patient Information": {
      "Name": "John Smith",
      "Gender": {"Male": true, "Female": false}
    }
  }
}
```

## Categories Supported

1. **Patient Information** - Name, DOB, Address, Phone, Email, Gender, Emergency Contact
2. **Insurance Information** - Provider, Policy Number, Group Number, Member ID
3. **Reason for Visit** - Chief Complaint, Duration, Severity
4. **Medical History** - Conditions, Medications, Allergies, Surgeries
5. **Lifestyle** - Tobacco, Alcohol, Drugs, Occupation
6. **Pharmacy** - Name, Phone, Address
7. **Signature** - Signature, Date

## Project Structure

```
Form-Processor-v2/
├── main_api.py          # FastAPI server
├── field_processor.py   # Smart field detection & grouping
├── data_generator.py    # Realistic test data generation
├── requirements.txt     # Dependencies
└── README.md           # This file
```

## Key Modules

**field_processor.py**
- `SmartFieldMatcher`: Pattern-based field recognition (200+ keywords)
- `FormProcessor`: Checkbox detection + spatial grouping
- `Coordinates`: Bounding box utility

**data_generator.py**
- `DataGenerator`: Generates realistic test data for all field types
- Medical-specific: Medications, allergies, procedures
- Context-aware: Adapts to field name and category

## Technologies

- FastAPI (modern async web framework)
- Uvicorn (ASGI server)
- Python 3.13+

No Pydantic models - uses raw Dict[str, Any] for Python 3.13 compatibility.

## Documentation

- **Interactive Docs**: http://localhost:8000/
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
