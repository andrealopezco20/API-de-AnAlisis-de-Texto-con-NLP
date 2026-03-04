# 🔍 API de Análisis de Texto con NLP

API REST desarrollada en Python que utiliza modelos de **Natural Language Processing (NLP)** para detectar toxicidad, violencia, odio y otros patrones negativos en texto.

## 🚀 Características

- ✅ **Análisis en tiempo real** de texto usando modelos Transformer
- 📊 **Detección de múltiples categorías**: violencia, odio, toxicidad, amenazas, obscenidad e insultos
- 💾 **Almacenamiento persistente** de análisis en base de datos SQLite
- 📈 **Estadísticas** de análisis realizados
- 🔍 **Consulta de histórico** de análisis
- 📖 **Documentación interactiva** con Swagger UI
- 🎯 **API RESTful** completa con CRUD

## 🛠️ Tecnologías

- **FastAPI** - Framework web moderno y rápido
- **HuggingFace Transformers** - Modelos de NLP pre-entrenados
- **PyTorch** - Backend para modelos de ML
- **SQLAlchemy** - ORM para base de datos
- **Pydantic** - Validación de datos
- **Uvicorn** - Servidor ASGI

## 📋 Requisitos Previos

- Python 3.9 o superior
- pip (gestor de paquetes de Python)

## 🔧 Instalación

### 1. Clonar el repositorio (o usar el directorio actual)

```powershell
cd c:\Users\andre\Documents\proyectos\Aplicscion-K8s
```

### 2. Crear entorno virtual

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Instalar dependencias

```powershell
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

Copia el archivo `.env.example` a `.env`:

```powershell
Copy-Item .env.example .env
```

Edita `.env` si necesitas cambiar la configuración:

```env
DATABASE_URL=sqlite:///./text_analysis.db
MODEL_NAME=unitary/toxic-bert
API_TITLE=API de Análisis de Texto con NLP
API_VERSION=1.0.0
```

## 🚀 Uso

### Iniciar el servidor

```powershell
uvicorn app.main:app --reload
```

O directamente con Python:

```powershell
python -m app.main
```

La API estará disponible en: **http://localhost:8000**

### Documentación interactiva

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 📡 Endpoints

### 1. **POST /analyze** - Analizar texto

Analiza un texto y guarda el resultado en la base de datos.

**Request:**
```json
{
  "text": "Este es un texto de ejemplo para analizar"
}
```

**Response:**
```json
{
  "id": 1,
  "text": "Este es un texto de ejemplo para analizar",
  "analysis": {
    "violence_score": 0.0123,
    "hate_score": 0.0089,
    "toxicity_score": 0.0156,
    "threat_score": 0.0045,
    "obscene_score": 0.0067,
    "insult_score": 0.0098,
    "overall_toxic": false
  },
  "created_at": "2026-03-04T10:30:00"
}
```

### 2. **GET /analyses** - Listar análisis

Obtiene todos los análisis con paginación.

**Query Parameters:**
- `skip`: Número de registros a saltar (default: 0)
- `limit`: Número máximo de registros (default: 10)

**Response:**
```json
{
  "total": 25,
  "analyses": [...]
}
```

### 3. **GET /analyses/{id}** - Obtener análisis específico

Obtiene un análisis por su ID.

### 4. **DELETE /analyses/{id}** - Eliminar análisis

Elimina un análisis por su ID.

### 5. **GET /statistics** - Estadísticas

Obtiene estadísticas generales de los análisis realizados.

**Response:**
```json
{
  "total_analyses": 25,
  "toxic_analyses": 8,
  "non_toxic_analyses": 17,
  "toxic_percentage": 32.0,
  "averages": {
    "toxicity": 0.1234,
    "violence": 0.0567,
    "hate": 0.0432
  }
}
```

### 6. **GET /health** - Health Check

Verifica el estado de la API.

## 🧪 Ejemplos de Uso

### Con cURL

```bash
curl -X POST "http://localhost:8000/analyze" \
  -H "Content-Type: application/json" \
  -d '{"text":"Tu texto aquí"}'
```

### Con Python (requests)

```python
import requests

url = "http://localhost:8000/analyze"
payload = {"text": "Tu texto aquí"}

response = requests.post(url, json=payload)
print(response.json())
```

### Con PowerShell

```powershell
$body = @{
    text = "Tu texto aquí"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8000/analyze" `
  -Method Post `
  -Body $body `
  -ContentType "application/json"
```

## 🎯 Modelo de NLP

El proyecto utiliza el modelo **unitary/toxic-bert** de HuggingFace, que está entrenado para detectar:

- **Toxicidad general** (toxic)
- **Toxicidad severa/Violencia** (severe_toxic)
- **Obscenidad** (obscene)
- **Amenazas** (threat)
- **Insultos** (insult)
- **Odio por identidad** (identity_hate)

Puedes cambiar el modelo editando la variable `MODEL_NAME` en el archivo `.env`.

## 📊 Base de Datos

La API usa SQLite por defecto. La base de datos se crea automáticamente en `text_analysis.db`.

### Esquema de la tabla `text_analyses`:

| Campo | Tipo | Descripción |
|-------|------|-------------|
| id | Integer | Clave primaria |
| text | Text | Texto analizado |
| violence_score | Float | Puntuación de violencia (0-1) |
| hate_score | Float | Puntuación de odio (0-1) |
| toxicity_score | Float | Puntuación de toxicidad (0-1) |
| threat_score | Float | Puntuación de amenazas (0-1) |
| obscene_score | Float | Puntuación de obscenidad (0-1) |
| insult_score | Float | Puntuación de insultos (0-1) |
| overall_toxic | Integer | ¿Es tóxico? (0=no, 1=sí) |
| created_at | DateTime | Fecha de creación |

## 📁 Estructura del Proyecto

```
Aplicscion-K8s/
├── app/
│   ├── __init__.py         # Inicialización del paquete
│   ├── main.py             # Aplicación FastAPI y endpoints
│   ├── models.py           # Modelos de SQLAlchemy
│   ├── schemas.py          # Schemas de Pydantic
│   ├── database.py         # Configuración de base de datos
│   └── nlp_service.py      # Servicio de análisis NLP
├── requirements.txt        # Dependencias
├── .env.example           # Ejemplo de variables de entorno
├── .env                   # Variables de entorno
├── test_api.py            # Script de pruebas
├── QUICKSTART.md          # Guía de inicio rápido
└── README.md              # Documentación
```

## 🔒 Seguridad

- La API está configurada con CORS permisivo por defecto (desarrollo)
- Para producción, configura CORS apropiadamente
- Considera agregar autenticación/autorización para producción
- Limita el tamaño del texto de entrada (máximo 5000 caracteres)

## 🤝 Contribuciones

¡Las contribuciones son bienvenidas! Si quieres mejorar el proyecto:

1. Haz fork del repositorio
2. Crea una rama para tu feature
3. Haz commit de tus cambios
4. Push a la rama
5. Abre un Pull Request

## 📝 Próximas Mejoras

- [ ] Autenticación con JWT
- [ ] Rate limiting
- [ ] Cache de resultados
- [ ] Soporte para múltiples idiomas
- [ ] Análisis de sentimientos adicionales
- [ ] Webhooks para notificaciones
- [ ] Dashboard web para visualización

## 📄 Licencia

Este proyecto es de código abierto y está disponible bajo la licencia MIT.

## 👨‍💻 Autor

Desarrollado con ❤️ para aprender NLP y desarrollo de APIs REST.

---

**¿Preguntas o problemas?** Abre un issue en el repositorio.
