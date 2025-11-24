from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from . import services, schemas, ghl_integration
import os

app = FastAPI(title="Construction AI Ingestion Engine")

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all for MVP dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "Construction AI API is running"}

@app.post("/upload", response_model=schemas.ProcessingResponse)
async def upload_document(file: UploadFile = File(...)):
    try:
        # 1. Save the file
        file_path = await services.save_upload(file)
        
        # 2. Process the document (OCR + Extraction)
        extraction_result = await services.process_document(file_path)
        
        # 3. Construct response
        return schemas.ProcessingResponse(
            status="success",
            data=extraction_result,
            storage_location=file_path # For now, pointing to upload location
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/send-to-ghl")
async def send_to_ghl(extraction_data: dict):
    """
    Sends the extracted data to GoHighLevel.
    Creates a contact and adds a note with invoice details.
    """
    try:
        result = ghl_integration.push_to_ghl(extraction_data)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
