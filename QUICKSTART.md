# 🚀 Inicio Rápido

## Instalación Local

### Paso 1: Crear entorno virtual
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### Paso 2: Instalar dependencias
```powershell
pip install -r requirements.txt
```

**Nota**: La primera vez que ejecutes la API, descargará el modelo de NLP (~500MB). Esto puede tardar unos minutos.

### Paso 3: Iniciar el servidor
```powershell
uvicorn app.main:app --reload
```

¡Listo! La API está en: http://localhost:8000

📖 Documentación interactiva: http://localhost:8000/docs

---

## 🧪 Probar la API

### Método 1: Usar el script de prueba
```powershell
# Asegúrate de que la API esté corriendo
python test_api.py
```

### Método 2: PowerShell
```powershell
$body = @{
    text = "Este es un texto de prueba"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8000/analyze" `
  -Method Post `
  -Body $body `
  -ContentType "application/json"
```

### Método 3: Navegador
Abre http://localhost:8000/docs y prueba directamente desde Swagger UI

---

## ⚡ Comandos Útiles

### Ver estructura del proyecto
```powershell
tree /F
```

### Actualizar dependencias
```powershell
pip install --upgrade -r requirements.txt
```

### Ver logs en vivo
```powershell
# Con uvicorn en modo desarrollo, verás los logs automáticamente
```

### Limpiar archivos temporales
```powershell
Remove-Item -Recurse -Force __pycache__, *.pyc, .pytest_cache, *.egg-info
```

---

## 🐛 Solución de Problemas

### Error: "ModuleNotFoundError"
```powershell
# Asegúrate de que el entorno virtual esté activado
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Error: "torch not found"
```powershell
# Instala PyTorch manualmente
pip install torch
```

### Error: "Port 8000 already in use"
```powershell
# Usa otro puerto
uvicorn app.main:app --reload --port 8001
```

### La API tarda mucho en iniciar
La primera vez que se ejecuta, descarga el modelo de NLP (~500MB). Es normal.

---

## 📚 Siguiente Paso

Lee el [README.md](README.md) completo para más información sobre:
- Endpoints disponibles
- Ejemplos de uso
- Configuración avanzada
