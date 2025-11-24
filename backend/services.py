import os
import shutil
from fastapi import UploadFile
from datetime import datetime
from .schemas import ExtractionResult, ConfidenceScores

STORAGE_DIR = "storage"
UPLOAD_DIR = os.path.join(STORAGE_DIR, "uploads")
PROCESSED_DIR = os.path.join(STORAGE_DIR, "processed")

# Ensure directories exist
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(PROCESSED_DIR, exist_ok=True)

async def save_upload(file: UploadFile) -> str:
    """Saves the uploaded file to the storage/uploads directory."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{timestamp}_{file.filename}"
    file_path = os.path.join(UPLOAD_DIR, filename)
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    return file_path

import base64
import json
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

import fitz  # PyMuPDF
import io

def encode_image(file_path):
    """
    Encodes an image to base64. 
    If it's a PDF, converts the first page to an image first using PyMuPDF.
    """
    if file_path.lower().endswith('.pdf'):
        try:
            doc = fitz.open(file_path)
            if doc.page_count < 1:
                raise ValueError("PDF is empty")
            
            # Get first page
            page = doc.load_page(0)
            
            # Render to image (pixmap)
            pix = page.get_pixmap()
            
            # Convert to bytes
            img_byte_arr = io.BytesIO(pix.tobytes("jpg"))
            return base64.b64encode(img_byte_arr.getvalue()).decode('utf-8')
        except Exception as e:
            print(f"PDF Conversion Error: {e}")
            raise e
            
    with open(file_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

async def process_document(file_path: str) -> ExtractionResult:
    """
    Processes the document using OpenAI GPT-4o.
    """
    try:
        # 1. Encode Image
        base64_image = encode_image(file_path)
        
        # 2. Call OpenAI
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert construction document parser. Extract the following fields: vendor, date, total amount, brief description, and a list of line items (description, quantity, unit_price, total). Return ONLY valid JSON matching the specified structure. For confidence_scores, estimate your confidence from 0.0 to 1.0."
                },
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "Extract data from this document."},
                        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}}
                    ],
                }
            ],
            response_format={"type": "json_object"},
            temperature=0
        )
        
        # 3. Parse Response
        content = response.choices[0].message.content
        data = json.loads(content)
        
        # Ensure the data matches our schema (basic validation)
        # We might need to map fields if the LLM output varies, but with JSON mode it's usually stable.
        
        return ExtractionResult(
            document_type=data.get("document_type", "invoice"),
            vendor=data.get("vendor"),
            date=data.get("date"),
            amount=data.get("amount") or data.get("total_amount"),
            description=data.get("description") or data.get("brief_description"),
            line_items=data.get("line_items", []),
            cost_code_guess=data.get("cost_code_guess"),
            source_file=file_path,
            confidence_scores=ConfidenceScores(**data.get("confidence_scores", {})),
            raw_ocr=content # Storing the full JSON response as "raw" for now
        )

    except Exception as e:
        print(f"Error processing document: {e}")
        # Return a fallback/error result or re-raise
        raise e
