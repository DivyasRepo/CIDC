"""
Advanced Form Normalizer API - FastAPI Version
Intelligently processes medical form JSON with field detection and categorization
"""

from fastapi import FastAPI, File, UploadFile, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
import json
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(__file__))

from field_processor import FormProcessor
from data_generator import DataGenerator

# Initialize FastAPI app - disable docs to avoid Pydantic issues
app = FastAPI(
    title="Form Normalizer API",
    description="Normalize medical form JSON with intelligent field detection and categorization",
    version="1.0.0",
    docs_url=None,  # Disable Swagger UI to avoid Pydantic issues
    redoc_url=None
)

# Add CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize processors
form_processor = FormProcessor()
data_generator = DataGenerator()


@app.get("/")
async def root():
    """Root endpoint - API information"""
    return {
        "service": "Form Normalizer API",
        "version": "1.0.0",
        "description": "Normalize medical form JSON with intelligent field detection",
        "endpoints": {
            "GET /": "This endpoint",
            "GET /health": "Health check",
            "POST /process": "Upload form JSON (file) and get normalized + filled data",
            "POST /process-raw": "Send form JSON (body) and get normalized + filled data",
        },
        "docs": {
            "swagger": "/docs",
            "redoc": "/redoc"
        }
    }


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "form-normalizer-api",
        "version": "1.0.0"
    }


@app.post("/process")
async def process_form(filled_form: UploadFile = File(...), template: UploadFile = File(None)):
    """
    Process form JSON files (multipart upload)
    
    Parameters:
    - filled_form: Partially filled form JSON file (required) - extracted from PDF
    - template: Original empty template JSON file (optional)
    
    Returns:
    - status: "success" or "error"
    - hierarchical_data: Normalized form with 7 categories
    - dummy_filled_data: Same structure filled with realistic medical data
    - metadata: Processing statistics
    """
    try:
        # Read filled form
        filled_content = await filled_form.read()
        filled_data = json.loads(filled_content.decode('utf-8'))
        
        # Validate input
        if not isinstance(filled_data, dict) or "pages" not in filled_data:
            raise HTTPException(
                status_code=400,
                detail="Invalid format. Expected JSON with 'pages' array containing form fields"
            )
        
        # Process the form
        hierarchical = form_processor.process(filled_data)
        
        # Fill with dummy data
        dummy_filled = {}
        for category, fields in hierarchical.items():
            dummy_filled[category] = {}
            for field_name, field_data in fields.items():
                if isinstance(field_data, list):
                    # Checkbox group
                    dummy_filled[category][field_name] = data_generator.generate_checkbox_group(field_name)
                else:
                    # Text field
                    dummy_filled[category][field_name] = data_generator.fill_field(field_name, category)
        
        return {
            "status": "success",
            "message": "Form processed successfully",
            "metadata": {
                "total_fields": sum(len(v) for v in hierarchical.values()),
                "total_categories": len(hierarchical),
                "categories": list(hierarchical.keys())
            },
            "hierarchical_data": hierarchical,
            "dummy_filled_data": dummy_filled
        }
    
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=400, detail=f"Invalid JSON format: {str(e)}")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")


@app.post("/process-raw")
async def process_raw(request: Request):
    """
    Process form data directly (JSON body, not files)
    
    Request body should contain:
    {
        "filled_form": { "pages": [...] },
        "template": { "pages": [...] }  # optional
    }
    
    Returns:
    - status: "success" or "error"
    - hierarchical_data: Normalized form with 7 categories
    - dummy_filled_data: Same structure filled with realistic medical data
    - metadata: Processing statistics
    """
    try:
        body = await request.json()
        filled_form = body.get("filled_form", {})
        template = body.get("template")
        
        # Validate input
        if not isinstance(filled_form, dict) or "pages" not in filled_form:
            raise HTTPException(
                status_code=400,
                detail="Invalid format. Expected JSON with 'pages' array"
            )
        
        # Process the form
        hierarchical = form_processor.process(filled_form)
        
        # Fill with dummy data
        dummy_filled = {}
        for category, fields in hierarchical.items():
            dummy_filled[category] = {}
            for field_name, field_data in fields.items():
                if isinstance(field_data, list):
                    dummy_filled[category][field_name] = data_generator.generate_checkbox_group(field_name)
                else:
                    dummy_filled[category][field_name] = data_generator.fill_field(field_name, category)
        
        return {
            "status": "success",
            "message": "Form processed successfully",
            "metadata": {
                "total_fields": sum(len(v) for v in hierarchical.values()),
                "total_categories": len(hierarchical),
                "categories": list(hierarchical.keys())
            },
            "hierarchical_data": hierarchical,
            "dummy_filled_data": dummy_filled
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    print("\n" + "="*80)
    print("[*] Form Normalizer API v1.0.0 Starting...")
    print("="*80)
    print("[+] Framework: FastAPI")
    print("[+] Server: http://0.0.0.0:8000")
    print("[+] Interactive Docs: http://localhost:8000/docs")
    print("[+] Alternative Docs: http://localhost:8000/redoc")
    print("\n[*] Endpoints:")
    print("    GET  /health")
    print("    POST /process (file upload)")
    print("    POST /process-raw (JSON body)")
    print("\n" + "="*80 + "\n")
    
    uvicorn.run(app, host="0.0.0.0", port=8000)
