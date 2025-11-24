from pydantic import BaseModel
from typing import Optional, Dict

class ConfidenceScores(BaseModel):
    vendor: Optional[float] = 0.0
    date: Optional[float] = 0.0
    amount: Optional[float] = 0.0
    cost_code: Optional[float] = 0.0

class LineItem(BaseModel):
    description: Optional[str] = None
    quantity: Optional[float] = None
    unit_price: Optional[float] = None
    total: Optional[float] = None

class ExtractionResult(BaseModel):
    document_type: str
    vendor: Optional[str] = None
    date: Optional[str] = None
    amount: Optional[float] = None
    description: Optional[str] = None
    line_items: list[LineItem] = []
    cost_code_guess: Optional[str] = None
    source_file: str
    confidence_scores: ConfidenceScores
    raw_ocr: Optional[str] = None

class ProcessingResponse(BaseModel):
    status: str
    data: ExtractionResult
    storage_location: str
