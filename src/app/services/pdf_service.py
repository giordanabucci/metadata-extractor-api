import io
import logging
from typing import List
from pypdf import PdfReader
from app.core.config.settings import get_settings

logger = logging.getLogger(__name__)

def chunk_text(text: str, chunk_size: int, overlap: int) -> List[str]:
    if not text:
        return []
    
    chunks = []
    start = 0
    text_length = len(text)
    
    while start < text_length:
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap
        
    return chunks

def extract_and_chunk_pdf(file_content: bytes) -> List[str]:
    logger.info("Start PDF extraction.")
    pdf_file = io.BytesIO(file_content)
    reader = PdfReader(pdf_file)
    
    full_text = ""
    for page in reader.pages:
        extracted = page.extract_text()
        if extracted:
            full_text += extracted
    
    if not full_text.strip():
        logger.error("Empty text extracted from PDF.")
        raise ValueError("Could not extract text from the PDF.")
        
    chunks = chunk_text(full_text, get_settings().chunk_size, get_settings().chunk_overlap)
    logger.info(f"Extraction success. Total characters: {len(full_text)}. Chunks: {len(chunks)}.")
    
    return chunks