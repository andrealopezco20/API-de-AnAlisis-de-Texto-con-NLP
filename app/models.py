from sqlalchemy import Column, Integer, String, Float, DateTime, Text
from datetime import datetime
from app.database import Base

class TextAnalysis(Base):
    """Modelo para almacenar análisis de texto"""
    __tablename__ = "text_analyses"

    id = Column(Integer, primary_key=True, index=True)
    text = Column(Text, nullable=False)
    violence_score = Column(Float, nullable=False)
    hate_score = Column(Float, nullable=False)
    toxicity_score = Column(Float, nullable=False)
    threat_score = Column(Float, nullable=False)
    obscene_score = Column(Float, nullable=False)
    insult_score = Column(Float, nullable=False)
    overall_toxic = Column(Integer, nullable=False)  # 0 = no tóxico, 1 = tóxico
    created_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<TextAnalysis(id={self.id}, toxicity={self.toxicity_score})>"
