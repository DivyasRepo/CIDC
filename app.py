"""
Flask Form Normalizer API - Simple and Working
Upload and normalize medical form JSON files
"""

from flask import Flask, request, jsonify, send_file
import json
import io

from field_processor import FormProcessor
from data_generator import DataGenerator

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Initialize processors
form_processor = FormProcessor()
data_generator = DataGenerator()


@app.route('/', methods=['GET'])
def root():
    """Health check and info endpoint"""
    return jsonify({
        "status": "running",
        "service": "Form Normalizer API",
        "version": "1.0.0"
    }), 200


@app.route('/process', methods=['POST'])
def process_forms():
    """Process form files via file upload"""
    try:
        if 'filled_form' not in request.files:
            return jsonify({"error": "Missing 'filled_form' file"}), 400
        
        filled_file = request.files['filled_form']
        if filled_file.filename == '':
            return jsonify({"error": "No file selected"}), 400
        
        # Parse JSON
        try:
            filled_data = json.loads(filled_file.read().decode('utf-8'))
        except json.JSONDecodeError:
            return jsonify({"error": "Invalid JSON format"}), 400
        
        if not isinstance(filled_data, dict) or "pages" not in filled_data:
            return jsonify({"error": "Invalid form: needs 'pages' array"}), 400
        
        # Process
        hierarchical = form_processor.process(filled_data)
        
        # Fill
        dummy_filled = {}
        for category, fields in hierarchical.items():
            dummy_filled[category] = {}
            for field_name, field_data in fields.items():
                if isinstance(field_data, list):
                    dummy_filled[category][field_name] = data_generator.generate_checkbox_group(field_name)
                else:
                    dummy_filled[category][field_name] = data_generator.fill_field(field_name, category)
        
        return jsonify({
            "status": "success",
            "hierarchical_data": hierarchical,
            "dummy_filled_data": dummy_filled,
            "metadata": {
                "total_fields": sum(len(v) for v in hierarchical.values()),
                "total_categories": len(hierarchical),
                "categories": list(hierarchical.keys())
            }
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/process-json', methods=['POST'])
def process_json():
    """Process form data as JSON"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No JSON data"}), 400
        
        filled_form = data.get("filled_form", {})
        if not isinstance(filled_form, dict) or "pages" not in filled_form:
            return jsonify({"error": "Invalid form format"}), 400
        
        # Process
        hierarchical = form_processor.process(filled_form)
        
        # Fill
        dummy_filled = {}
        for category, fields in hierarchical.items():
            dummy_filled[category] = {}
            for field_name, field_data in fields.items():
                if isinstance(field_data, list):
                    dummy_filled[category][field_name] = data_generator.generate_checkbox_group(field_name)
                else:
                    dummy_filled[category][field_name] = data_generator.fill_field(field_name, category)
        
        return jsonify({
            "status": "success",
            "hierarchical_data": hierarchical,
            "dummy_filled_data": dummy_filled,
            "metadata": {
                "total_fields": sum(len(v) for v in hierarchical.values()),
                "total_categories": len(hierarchical),
                "categories": list(hierarchical.keys())
            }
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    print("\n" + "="*70)
    print("[*] Form Normalizer API - Flask")
    print("="*70)
    print("[+] Server: http://localhost:5000")
    print("\n[*] Endpoints:")
    print("    GET  /                 - Health check")
    print("    POST /process          - Upload form file")
    print("    POST /process-json     - Submit form JSON")
    print("\n" + "="*70 + "\n")
    
    app.run(host='0.0.0.0', port=5000, debug=False)
