from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class TextInput(BaseModel):
    """Schema para input de texto"""
    text: str = Field(..., min_length=1, max_length=5000, description="Texto a analizar")

class AnalysisResult(BaseModel):
    """Schema para resultado de análisis"""
    violence_score: float = Field(..., ge=0, le=1, description="Puntuación de violencia (0-1)")
    hate_score: float = Field(..., ge=0, le=1, description="Puntuación de odio (0-1)")
    toxicity_score: float = Field(..., ge=0, le=1, description="Puntuación de toxicidad (0-1)")
    threat_score: float = Field(..., ge=0, le=1, description="Puntuación de amenazas (0-1)")
    obscene_score: float = Field(..., ge=0, le=1, description="Puntuación de obscenidad (0-1)")
    insult_score: float = Field(..., ge=0, le=1, description="Puntuación de insultos (0-1)")
    overall_toxic: bool = Field(..., description="¿Es tóxico en general?")
    
    class Config:
        json_schema_extra = {
            "example": {
                "violence_score": 0.12,
                "hate_score": 0.05,
                "toxicity_score": 0.08,
                "threat_score": 0.03,
                "obscene_score": 0.06,
                "insult_score": 0.09,
                "overall_toxic": False
            }
        }

class AnalysisResponse(BaseModel):
    """Schema para respuesta completa de análisis"""
    id: int
    text: str
    analysis: AnalysisResult
    created_at: datetime
    
    class Config:
        from_attributes = True

class AnalysisListResponse(BaseModel):
    """Schema para listado de análisis"""
    total: int
    analyses: list[AnalysisResponse]
