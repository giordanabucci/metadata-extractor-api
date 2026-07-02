from pydantic import BaseModel, Field
from typing import Optional
from app.schemas.article_metadata import ArticleMetadata

class TokenUsage(BaseModel):
    prompt_tokens: int = Field(description="Number of tokens in the prompt.")
    completion_tokens: int = Field(description="Number of tokens in the response.")
    total_tokens: int = Field(description="Total number of tokens used.")

class ExtractionResponse(BaseModel):
    data: ArticleMetadata = Field(description="Extracted metadata from the scientific article.")
    usage: Optional[TokenUsage] = Field(default=None, description="API token consumption metrics.")