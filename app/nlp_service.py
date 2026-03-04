from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch
import torch.nn.functional as F
import os
import re
from typing import Dict

class NLPAnalyzer:
    """Servicio de análisis NLP para detección de toxicidad"""
    
    def __init__(self, model_name: str = "unitary/toxic-bert"):
        """
        Inicializar el analizador con un modelo pre-entrenado
        
        Args:
            model_name: Nombre del modelo de HuggingFace
        """
        print(f"Cargando modelo {model_name}...")
        self.model_name = model_name
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
        # Cargar tokenizer y modelo
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForSequenceClassification.from_pretrained(model_name)
        self.model.to(self.device)
        self.model.eval()
        
        # Etiquetas del modelo toxic-bert en orden
        self.labels = ["toxic", "severe_toxic", "obscene", "threat", "insult", "identity_hate"]
        
        # Mapeo de etiquetas a categorías
        self.label_mapping = {
            "toxic": "toxicity_score",
            "severe_toxic": "violence_score",
            "obscene": "obscene_score",
            "threat": "threat_score",
            "insult": "insult_score",
            "identity_hate": "hate_score"
        }
        
        # Palabras tóxicas en español para detección adicional
        self.spanish_toxic_patterns = {
            "insult": [
                r'\bestúpid[oa]s?\b', r'\bidiota\b', r'\bimbécil\b', r'\btont[oa]s?\b',
                r'\binútil(es)?\b', r'\bbasura\b', r'\bmierda\b', r'\bpendej[oa]s?\b'
            ],
            "hate": [
                r'\bodio\b', r'\bodiar\b', r'\bdetesto\b', r'\bdespreció\b',
                r'\brepugnante\b', r'\basquerós[oa]\b'
            ],
            "threat": [
                r'\bvoy a\b.*\bmat[ae]r', r'\bdestrui[rz]', r'\bdesaparec[ei]',
                r'\bharto de ti\b', r'\bmuere\b'
            ],
            "toxic": [
                r'\blo peor\b', r'\bno sirves\b', r'\barruinas\b', r'\bdestruyes\b',
                r'\bpeste\b', r'\basco\b'
            ]
        }
        
        print(f"Modelo cargado exitosamente ({'GPU' if torch.cuda.is_available() else 'CPU'})")
    
    def _detect_spanish_toxicity(self, text: str) -> Dict[str, float]:
        """Detectar toxicidad en español usando patrones"""
        text_lower = text.lower()
        scores = {
            "insult_boost": 0.0,
            "hate_boost": 0.0,
            "threat_boost": 0.0,
            "toxic_boost": 0.0
        }
        
        for category, patterns in self.spanish_toxic_patterns.items():
            matches = 0
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    matches += 1
            
            # Calcular boost basado en matches
            if matches > 0:
                boost = min(0.3 + (matches * 0.15), 0.8)
                scores[f"{category}_boost"] = boost
        
        return scores
    
    def analyze_text(self, text: str, threshold: float = 0.3) -> Dict[str, float]:
        """
        Analizar texto para detectar toxicidad
        
        Args:
            text: Texto a analizar
            threshold: Umbral para considerar algo como tóxico (reducido a 0.3 para mayor sensibilidad)
            
        Returns:
            Diccionario con puntuaciones de cada categoría
        """
        # Validar entrada
        if not text or len(text.strip()) == 0:
            raise ValueError("El texto no puede estar vacío")
        
        # Tokenizar el texto
        inputs = self.tokenizer(
            text,
            return_tensors="pt",
            truncation=True,
            max_length=512,
            padding=True
        ).to(self.device)
        
        # Realizar predicción con el modelo
        with torch.no_grad():
            outputs = self.model(**inputs)
            # Aplicar sigmoid para obtener probabilidades (multi-label classification)
            predictions = torch.sigmoid(outputs.logits).cpu().numpy()[0]
        
        # Detectar toxicidad en español
        spanish_boosts = self._detect_spanish_toxicity(text)
        
        # Procesar resultados
        scores = {
            "violence_score": 0.0,
            "hate_score": 0.0,
            "toxicity_score": 0.0,
            "threat_score": 0.0,
            "obscene_score": 0.0,
            "insult_score": 0.0
        }
        
        # Mapear resultados del modelo a categorías
        for idx, label in enumerate(self.labels):
            if label in self.label_mapping:
                category = self.label_mapping[label]
                base_score = float(predictions[idx])
                
                # Aplicar boosts de detección en español
                if category == "insult_score":
                    base_score = max(base_score, spanish_boosts.get("insult_boost", 0))
                elif category == "hate_score":
                    base_score = max(base_score, spanish_boosts.get("hate_boost", 0))
                elif category == "threat_score":
                    base_score = max(base_score, spanish_boosts.get("threat_boost", 0))
                elif category == "toxicity_score":
                    base_score = max(base_score, spanish_boosts.get("toxic_boost", 0))
                
                scores[category] = round(base_score, 4)
        
        # Determinar si es tóxico en general (usar el promedio de las 3 categorías más altas)
        sorted_scores = sorted(scores.values(), reverse=True)
        avg_top3 = sum(sorted_scores[:3]) / 3
        max_score = max(scores.values())
        
        # Es tóxico si el máximo supera el umbral O el promedio de top 3 supera 0.25
        scores["overall_toxic"] = max_score > threshold or avg_top3 > 0.25
        
        return scores

# Instancia global del analizador (singleton)
_analyzer = None

def get_analyzer() -> NLPAnalyzer:
    """
    Obtener instancia del analizador (singleton)
    
    Returns:
        NLPAnalyzer: Instancia del analizador
    """
    global _analyzer
    if _analyzer is None:
        model_name = os.getenv("MODEL_NAME", "unitary/toxic-bert")
        _analyzer = NLPAnalyzer(model_name)
    return _analyzer
