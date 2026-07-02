import logging
from typing import Tuple, Optional
from google import genai
from google.genai import types
from app.schemas.article_metadata import ArticleMetadata
from app.schemas.api_response import TokenUsage
from app.core.config.settings import get_settings

logger = logging.getLogger(__name__)
client = genai.Client(api_key=get_settings().gemini_api_key)

def extract_metadata_from_pdf_bytes(file_content: bytes) -> Tuple[ArticleMetadata, Optional[TokenUsage]]:
    logger.info("Sending raw PDF bytes directly to Gemini (Multimodal).")
    
    pdf_part = types.Part.from_bytes(
        data=file_content,
        mime_type="application/pdf"
    )
    
    prompt = """
    You are an expert academic data extractor. Analyze the attached PDF document.
    IMPORTANT: Scientific papers often have publisher cover pages (e.g., IEEE, Springer, arXiv) or complex layouts. Always scan beyond the first page to classify the document correctly.

    INSTRUCTIONS:
    1. Determine if the document is a scientific article, paper, or academic study. 
       - Look for sections like: Abstract, Introduction, Methodology, Results, References.
       - Set 'is_scientific_paper' to true if ANY of these academic markers are present. 
       - ONLY set it to false if it is blatantly a non-academic document (e.g., a receipt, manual, commercial brochure, or personal letter).
    2. If 'is_scientific_paper' is false, set all other fields to null and stop.
    3. If it is a scientific paper (true), extract standard metadata (title, authors, abstract, hypotheses, methodology, results, conclusion).
    4. Determine if the core subject of the paper is Applied Artificial Intelligence, specifically Supervised Machine Learning. Set 'is_ai_article'.
    5. If 'is_ai_article' is true, rigorously extract 'ai_pipeline' and 'results_by_metric'.
    6. Provide a self-reflection analysis under 'self_reflection'. Assign a confidence score (0-100) regarding your extraction accuracy and list notes or warnings if information was missing, implicit, or hard to parse.
    """

    last_error = None

    for model_name in get_settings().fallback_models:
        try:
            logger.info(f"Attempting extraction with model: {model_name}")

            response = client.models.generate_content(
                model=model_name,
                contents=[pdf_part, prompt],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=ArticleMetadata,
                    temperature=0.1
                ),
            )
            
            logger.info("Metadata extraction completed by Gemini.")
            metadata = ArticleMetadata.model_validate_json(response.text)
            
            usage = None
            if response.usage_metadata:
                usage = TokenUsage(
                    prompt_tokens=response.usage_metadata.prompt_token_count,
                    completion_tokens=response.usage_metadata.candidates_token_count,
                    total_tokens=response.usage_metadata.total_token_count
                )
                logger.info(f"Tokens used: {usage.total_tokens}")
                
            return metadata, usage
        except Exception as e:
            logger.error(f"Gemini API multimodal call error: {str(e)}")
            raise RuntimeError(f"AI API error: {str(e)}")