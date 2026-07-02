from pydantic import BaseModel, Field
from typing import List, Optional

class SelfReflection(BaseModel):
    confidence_score: int = Field(description="Confidence score from 0 to 100 for the overall extraction accuracy.")
    extraction_notes: List[str] = Field(description="Detailed notes about missing sections, potential ambiguities, or document quality issues.")

class AIPipeline(BaseModel):
    dataset_name: str = Field(description="Name of the dataset used.")
    dataset_description: str = Field(description="Brief description of the dataset characteristics.")
    data_preprocessing: List[str] = Field(description="Data preprocessing and feature engineering steps applied.")
    ai_models: List[str] = Field(description="AI/ML models used (e.g., Random Forest, SVM, Neural Networks).")
    evaluation: str = Field(description="Evaluation strategy used (e.g., Hold-out, K-Fold, Group K-Fold).")
    metrics: List[str] = Field(description="Metrics used for evaluation (e.g., F1-Score, RMSE).")

class MetricResult(BaseModel):
    metric_name: str = Field(description="Name of the evaluated metric.")
    value: str = Field(description="Value or result achieved for this specific metric.")

class ArticleMetadata(BaseModel):
    is_scientific_paper: bool = Field(description="True if the document is a scientific article, paper, or academic study. False if it is an invoice, manual, or unrelated document.")
    is_ai_article: bool = Field(description="True ONLY if the article applies Supervised Machine Learning.")
    title: str = Field(description="The main title of the scientific article.")
    authors: List[str] = Field(description="List of the article authors.")
    abstract: str = Field(description="The complete abstract of the article.")
    hypotheses: List[str] = Field(description="List of the main hypotheses.")
    methodology: str = Field(description="Detailed description of the methodology.")
    results: str = Field(description="The main results and outcomes of the study.")
    conclusion: str = Field(description="The final conclusion of the study.")
    
    ai_pipeline: Optional[AIPipeline] = Field(default=None, description="Detailed ML pipeline. Fill ONLY if is_ai_article is True.")
    results_by_metric: Optional[List[MetricResult]] = Field(default=None, description="Specific results mapped by metric. Fill ONLY if is_ai_article is True.")
    self_reflection: Optional[SelfReflection] = Field(default=None, description="Model self-evaluation. Fill ONLY if is_scientific_paper is True.")