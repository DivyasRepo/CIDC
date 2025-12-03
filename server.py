#!/usr/bin/env python3
from fastapi import FastAPI, UploadFile, File
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import json
import os
from pathlib import Path
from field_processor import FormProcessor
from data_generator import DataGenerator

app = FastAPI(title="Medical Form Processor")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create uploads directory
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

def process_form_data(filled_data):
    """Process form and generate dummy data"""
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
    
    return result

@app.get("/", response_class=HTMLResponse)
async def serve_ui():
    """Serve the HTML UI"""
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Medical Form Processor</title>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                display: flex;
                align-items: center;
                justify-content: center;
                padding: 20px;
            }
            .container {
                background: white;
                border-radius: 12px;
                box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
                max-width: 600px;
                width: 100%;
                padding: 40px;
            }
            h1 {
                color: #333;
                margin-bottom: 10px;
                text-align: center;
                font-size: 28px;
            }
            .subtitle {
                color: #666;
                text-align: center;
                margin-bottom: 30px;
                font-size: 14px;
            }
            .upload-area {
                border: 2px dashed #667eea;
                border-radius: 8px;
                padding: 40px;
                text-align: center;
                cursor: pointer;
                transition: all 0.3s ease;
                background: #f8f9ff;
                margin-bottom: 20px;
            }
            .upload-area:hover {
                border-color: #764ba2;
                background: #f0f2ff;
            }
            .upload-area.dragover {
                border-color: #764ba2;
                background: #e8ebff;
            }
            .upload-icon {
                font-size: 48px;
                margin-bottom: 15px;
            }
            .upload-text {
                color: #333;
                font-weight: 600;
                margin-bottom: 5px;
            }
            .upload-subtext {
                color: #999;
                font-size: 13px;
            }
            input[type="file"] {
                display: none;
            }
            .button-group {
                display: flex;
                gap: 10px;
                margin-bottom: 20px;
            }
            button {
                flex: 1;
                padding: 12px 24px;
                border: none;
                border-radius: 6px;
                font-size: 14px;
                font-weight: 600;
                cursor: pointer;
                transition: all 0.3s ease;
            }
            .btn-primary {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
            }
            .btn-primary:hover {
                transform: translateY(-2px);
                box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3);
            }
            .btn-primary:disabled {
                opacity: 0.5;
                cursor: not-allowed;
                transform: none;
            }
            .btn-secondary {
                background: #f0f0f0;
                color: #333;
            }
            .btn-secondary:hover:not(:disabled) {
                background: #e0e0e0;
            }
            .status {
                padding: 15px;
                border-radius: 6px;
                margin-bottom: 20px;
                display: none;
            }
            .status.show {
                display: block;
            }
            .status.success {
                background: #d4edda;
                color: #155724;
                border: 1px solid #c3e6cb;
            }
            .status.error {
                background: #f8d7da;
                color: #721c24;
                border: 1px solid #f5c6cb;
            }
            .status.loading {
                background: #d1ecf1;
                color: #0c5460;
                border: 1px solid #bee5eb;
            }
            .file-info {
                background: #f9f9f9;
                padding: 12px;
                border-radius: 6px;
                margin-bottom: 20px;
                display: none;
                font-size: 13px;
                color: #666;
            }
            .file-info.show {
                display: block;
            }
            .download-section {
                display: none;
                padding: 20px;
                background: #f9f9f9;
                border-radius: 6px;
                margin-top: 20px;
            }
            .download-section.show {
                display: block;
            }
            .download-section h3 {
                font-size: 14px;
                color: #333;
                margin-bottom: 12px;
            }
            .download-btn {
                width: 100%;
                padding: 12px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                border: none;
                border-radius: 6px;
                font-weight: 600;
                cursor: pointer;
                transition: all 0.3s ease;
            }
            .download-btn:hover {
                transform: translateY(-2px);
                box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3);
            }
            .loader {
                border: 4px solid #f3f3f3;
                border-top: 4px solid #667eea;
                border-radius: 50%;
                width: 20px;
                height: 20px;
                animation: spin 1s linear infinite;
                margin: 0 auto 10px;
            }
            @keyframes spin {
                0% { transform: rotate(0deg); }
                100% { transform: rotate(360deg); }
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>📋 Medical Form Processor</h1>
            <p class="subtitle">Upload your form JSON to normalize and fill with dummy data</p>
            
            <div class="status" id="status"></div>
            <div class="file-info" id="fileInfo"></div>
            
            <form id="uploadForm">
                <div class="upload-area" id="uploadArea">
                    <div class="upload-icon">📁</div>
                    <div class="upload-text">Drag and drop your JSON file here</div>
                    <div class="upload-subtext">or click to browse</div>
                    <input type="file" id="fileInput" accept=".json" required>
                </div>
                
                <div class="button-group">
                    <button type="button" class="btn-secondary" id="browseBtn">Browse Files</button>
                    <button type="submit" class="btn-primary" id="processBtn">Process Form</button>
                </div>
            </form>
            
            <div class="download-section" id="downloadSection">
                <h3>✓ Processing Complete</h3>
                <button class="download-btn" id="downloadBtn">⬇️ Download Result JSON</button>
            </div>
        </div>

        <script>
            const uploadArea = document.getElementById('uploadArea');
            const fileInput = document.getElementById('fileInput');
            const uploadForm = document.getElementById('uploadForm');
            const browseBtn = document.getElementById('browseBtn');
            const processBtn = document.getElementById('processBtn');
            const status = document.getElementById('status');
            const fileInfo = document.getElementById('fileInfo');
            const downloadSection = document.getElementById('downloadSection');
            const downloadBtn = document.getElementById('downloadBtn');
            let uploadedFile = null;

            browseBtn.addEventListener('click', () => fileInput.click());

            uploadArea.addEventListener('click', () => fileInput.click());
            
            uploadArea.addEventListener('dragover', (e) => {
                e.preventDefault();
                uploadArea.classList.add('dragover');
            });
            
            uploadArea.addEventListener('dragleave', () => {
                uploadArea.classList.remove('dragover');
            });
            
            uploadArea.addEventListener('drop', (e) => {
                e.preventDefault();
                uploadArea.classList.remove('dragover');
                if (e.dataTransfer.files.length) {
                    fileInput.files = e.dataTransfer.files;
                    handleFileSelect();
                }
            });

            fileInput.addEventListener('change', handleFileSelect);

            function handleFileSelect() {
                uploadedFile = fileInput.files[0];
                if (uploadedFile) {
                    fileInfo.classList.add('show');
                    fileInfo.textContent = `✓ File selected: ${uploadedFile.name} (${(uploadedFile.size / 1024).toFixed(2)} KB)`;
                    downloadSection.classList.remove('show');
                }
            }

            uploadForm.addEventListener('submit', async (e) => {
                e.preventDefault();
                
                if (!uploadedFile) {
                    showStatus('Please select a file first', 'error');
                    return;
                }
                
                const formData = new FormData();
                formData.append('file', uploadedFile);
                
                processBtn.disabled = true;
                showStatus('<div class="loader"></div>Processing your form...', 'loading');
                
                try {
                    const response = await fetch('/upload', {
                        method: 'POST',
                        body: formData
                    });
                    
                    if (!response.ok) {
                        const error = await response.json();
                        throw new Error(error.detail || 'Processing failed');
                    }
                    
                    const result = await response.json();
                    showStatus(`✓ Success! Processed ${result.metadata.total_fields} fields in ${result.metadata.total_categories} categories`, 'success');
                    downloadSection.classList.add('show');
                    
                } catch (error) {
                    showStatus('Error: ' + error.message, 'error');
                } finally {
                    processBtn.disabled = false;
                }
            });

            downloadBtn.addEventListener('click', async () => {
                try {
                    const response = await fetch('/download');
                    if (!response.ok) throw new Error('Download failed');
                    
                    const blob = await response.blob();
                    const url = window.URL.createObjectURL(blob);
                    const a = document.createElement('a');
                    a.href = url;
                    a.download = 'processed_form.json';
                    document.body.appendChild(a);
                    a.click();
                    window.URL.revokeObjectURL(url);
                    a.remove();
                } catch (error) {
                    showStatus('Error downloading file: ' + error.message, 'error');
                }
            });

            function showStatus(message, type) {
                status.className = `status show ${type}`;
                status.innerHTML = message;
            }
        </script>
    </body>
    </html>
    """
        
        if not isinstance(filled_data, dict) or "pages" not in filled_data:
            raise HTTPException(status_code=400, detail="Invalid format")
        
        # Process
        hierarchical = processor.process(filled_data)
        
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
        
        return {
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
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    print("Starting server on http://127.0.0.1:8000")
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
