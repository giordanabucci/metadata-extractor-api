import logging
from typing import List
from google import genai
from google.genai import types
from app.schemas.article_metadata import ArticleMetadata
from app.schemas.api_response import TokenUsage
from app.core.config.settings import get_settings

logger = logging.getLogger(__name__)
client = genai.Client(api_key=get_settings().gemini_api_key)

def extract_metadata_with_gemini(chunks: List[str]) -> ArticleMetadata:
    logger.info(f"Sending {len(chunks)} chunks to Gemini.")
    
    formatted_text = "\n\n--- NEXT CHUNK ---\n\n".join(chunks)
    
    prompt = f"""
    Analyze the extracted text chunks from a scientific article below.
    
    INSTRUCTIONS:
    1. Determine if the core subject of the article is Applied Artificial Intelligence, specifically Supervised Machine Learning.
    2. If it is, set 'is_ai_article' to true and rigorously extract the data for 'ai_pipeline' and 'results_by_metric'.
    3. Break down the methodology into the specific ML steps requested in the schema.
    4. If the article is NOT about applied AI/Supervised ML, set 'is_ai_article' to false and leave the AI-specific fields null.
    5. Extract the standard metadata (title, authors, abstract, hypotheses, methodology, results, conclusion) regardless of the topic.
    
    Article text chunks:
    {formatted_text}
    """

    try:
        response = client.models.generate_content(
            model=get_settings().model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=ArticleMetadata,
                temperature=0.1
            ),
        )
        
        logger.info("Metadata extracted by Gemini.")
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
        logger.error(f"Gemini API call error: {str(e)}")
        raise RuntimeError(f"AI API error: {str(e)}")