import logging
from fastapi import APIRouter, UploadFile, File, HTTPException
from app.schemas.api_response import ExtractionResponse
from app.services.pdf_service import extract_and_chunk_pdf
from app.services.ai_service import extract_metadata_with_gemini

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/extract", response_model=ExtractionResponse)
async def extract_metadata(file: UploadFile = File(...)):
    logger.info(f"Received file: {file.filename}")
    
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="The upload must be a PDF.")
    
    try:
        content = await file.read()
        chunks = extract_and_chunk_pdf(content)
        metadata, usage = extract_metadata_with_gemini(chunks)
        return ExtractionResponse(data=metadata, usage=usage)
    
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    
    except RuntimeError as re:
        raise HTTPException(status_code=500, detail=str(re))
    
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal Server Error")