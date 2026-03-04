from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from typing import List
import os
from pathlib import Path
from dotenv import load_dotenv

from app.database import get_db, init_db
from app.models import TextAnalysis
from app.schemas import TextInput, AnalysisResponse, AnalysisResult, AnalysisListResponse
from app.nlp_service import get_analyzer, NLPAnalyzer

# Cargar variables de entorno
load_dotenv()

# Crear aplicación FastAPI
app = FastAPI(
    title=os.getenv("API_TITLE", "API de Análisis de Texto con NLP"),
    version=os.getenv("API_VERSION", "1.0.0"),
    description="""
    ## API de Análisis de Texto con NLP
    
    Esta API permite analizar textos para detectar:
    - 🔥 Violencia
    - 😡 Odio
    - ☠️ Toxicidad
    - ⚠️ Amenazas
    - 🤬 Obscenidad
    - 😤 Insultos
    
    ### Características:
    - Análisis en tiempo real con modelos de transformers
    - Almacenamiento de análisis en base de datos
    - Consulta de análisis históricos
    - API RESTful completa
    
    ### Tecnologías:
    - FastAPI
    - HuggingFace Transformers
    - SQLAlchemy
    - PyTorch
    """,
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Obtener ruta del directorio static
static_dir = Path(__file__).parent / "static"

# Montar archivos estáticos
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

@app.on_event("startup")
async def startup_event():
    """Inicializar base de datos y cargar modelo al iniciar"""
    print("🚀 Iniciando API de Análisis de Texto...")
    init_db()
    print("✅ Base de datos inicializada")
    # Cargar modelo (lazy loading)
    # get_analyzer()  # Descomenta para cargar al inicio

@app.get("/", tags=["Root"], include_in_schema=False)
async def root():
    """Página principal - Interfaz web"""
    index_path = static_dir / "index.html"
    if index_path.exists():
        return FileResponse(index_path)
    return {
        "message": "Bienvenido a la API de Análisis de Texto con NLP",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc",
        "status": "active"
    }

@app.get("/historial", tags=["Root"], include_in_schema=False)
async def historial():
    """Página de historial de análisis"""
    historial_path = static_dir / "historial.html"
    if historial_path.exists():
        return FileResponse(historial_path)
    return {"message": "Historial no disponible"}

@app.get("/health", tags=["Health"])
async def health_check():
    """Check de salud de la API"""
    return {
        "status": "healthy",
        "model": os.getenv("MODEL_NAME", "unitary/toxic-bert"),
        "database": "connected"
    }

@app.post(
    "/analyze",
    response_model=AnalysisResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Análisis"],
    summary="Analizar texto",
    description="Analiza un texto y guarda el resultado en la base de datos"
)
async def analyze_text(
    text_input: TextInput,
    db: Session = Depends(get_db),
    analyzer: NLPAnalyzer = Depends(get_analyzer)
):
    """
    Analizar un texto para detectar violencia, odio y toxicidad.
    
    - **text**: Texto a analizar (máximo 5000 caracteres)
    
    Retorna:
    - Análisis completo con puntuaciones para cada categoría
    - ID del análisis guardado
    - Timestamp de creación
    """
    try:
        # Realizar análisis NLP
        analysis_results = analyzer.analyze_text(text_input.text)
        
        # Crear registro en base de datos
        db_analysis = TextAnalysis(
            text=text_input.text,
            violence_score=analysis_results["violence_score"],
            hate_score=analysis_results["hate_score"],
            toxicity_score=analysis_results["toxicity_score"],
            threat_score=analysis_results["threat_score"],
            obscene_score=analysis_results["obscene_score"],
            insult_score=analysis_results["insult_score"],
            overall_toxic=1 if analysis_results["overall_toxic"] else 0
        )
        
        db.add(db_analysis)
        db.commit()
        db.refresh(db_analysis)
        
        # Preparar respuesta
        analysis_result = AnalysisResult(
            violence_score=db_analysis.violence_score,
            hate_score=db_analysis.hate_score,
            toxicity_score=db_analysis.toxicity_score,
            threat_score=db_analysis.threat_score,
            obscene_score=db_analysis.obscene_score,
            insult_score=db_analysis.insult_score,
            overall_toxic=bool(db_analysis.overall_toxic)
        )
        
        return AnalysisResponse(
            id=db_analysis.id,
            text=db_analysis.text,
            analysis=analysis_result,
            created_at=db_analysis.created_at
        )
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al procesar el análisis: {str(e)}"
        )

@app.get(
    "/analyses",
    response_model=AnalysisListResponse,
    tags=["Análisis"],
    summary="Listar análisis",
    description="Obtiene todos los análisis guardados con paginación"
)
async def get_analyses(
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """
    Obtener lista de análisis guardados.
    
    - **skip**: Número de registros a saltar (paginación)
    - **limit**: Número máximo de registros a devolver
    """
    # Contar total
    total = db.query(TextAnalysis).count()
    
    # Obtener análisis
    analyses = db.query(TextAnalysis)\
        .order_by(TextAnalysis.created_at.desc())\
        .offset(skip)\
        .limit(limit)\
        .all()
    
    # Formatear respuesta
    formatted_analyses = []
    for analysis in analyses:
        analysis_result = AnalysisResult(
            violence_score=analysis.violence_score,
            hate_score=analysis.hate_score,
            toxicity_score=analysis.toxicity_score,
            threat_score=analysis.threat_score,
            obscene_score=analysis.obscene_score,
            insult_score=analysis.insult_score,
            overall_toxic=bool(analysis.overall_toxic)
        )
        
        formatted_analyses.append(AnalysisResponse(
            id=analysis.id,
            text=analysis.text,
            analysis=analysis_result,
            created_at=analysis.created_at
        ))
    
    return AnalysisListResponse(
        total=total,
        analyses=formatted_analyses
    )

@app.get(
    "/analyses/{analysis_id}",
    response_model=AnalysisResponse,
    tags=["Análisis"],
    summary="Obtener análisis por ID",
    description="Obtiene un análisis específico por su ID"
)
async def get_analysis(
    analysis_id: int,
    db: Session = Depends(get_db)
):
    """
    Obtener un análisis específico por ID.
    
    - **analysis_id**: ID del análisis
    """
    analysis = db.query(TextAnalysis).filter(TextAnalysis.id == analysis_id).first()
    
    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Análisis con ID {analysis_id} no encontrado"
        )
    
    analysis_result = AnalysisResult(
        violence_score=analysis.violence_score,
        hate_score=analysis.hate_score,
        toxicity_score=analysis.toxicity_score,
        threat_score=analysis.threat_score,
        obscene_score=analysis.obscene_score,
        insult_score=analysis.insult_score,
        overall_toxic=bool(analysis.overall_toxic)
    )
    
    return AnalysisResponse(
        id=analysis.id,
        text=analysis.text,
        analysis=analysis_result,
        created_at=analysis.created_at
    )

@app.delete(
    "/analyses/{analysis_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Análisis"],
    summary="Eliminar análisis",
    description="Elimina un análisis por su ID"
)
async def delete_analysis(
    analysis_id: int,
    db: Session = Depends(get_db)
):
    """
    Eliminar un análisis por ID.
    
    - **analysis_id**: ID del análisis a eliminar
    """
    analysis = db.query(TextAnalysis).filter(TextAnalysis.id == analysis_id).first()
    
    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Análisis con ID {analysis_id} no encontrado"
        )
    
    db.delete(analysis)
    db.commit()
    
    return None

@app.get(
    "/statistics",
    tags=["Estadísticas"],
    summary="Obtener estadísticas",
    description="Obtiene estadísticas generales de los análisis"
)
async def get_statistics(db: Session = Depends(get_db)):
    """
    Obtener estadísticas de los análisis realizados.
    """
    total_analyses = db.query(TextAnalysis).count()
    toxic_analyses = db.query(TextAnalysis).filter(TextAnalysis.overall_toxic == 1).count()
    
    # Calcular promedios
    if total_analyses > 0:
        analyses = db.query(TextAnalysis).all()
        avg_toxicity = sum(a.toxicity_score for a in analyses) / total_analyses
        avg_violence = sum(a.violence_score for a in analyses) / total_analyses
        avg_hate = sum(a.hate_score for a in analyses) / total_analyses
    else:
        avg_toxicity = avg_violence = avg_hate = 0.0
    
    return {
        "total_analyses": total_analyses,
        "toxic_analyses": toxic_analyses,
        "non_toxic_analyses": total_analyses - toxic_analyses,
        "toxic_percentage": round((toxic_analyses / total_analyses * 100), 2) if total_analyses > 0 else 0,
        "averages": {
            "toxicity": round(avg_toxicity, 4),
            "violence": round(avg_violence, 4),
            "hate": round(avg_hate, 4)
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
