"""
Script de prueba para la API de Análisis de Texto
"""
import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8000"

def test_health():
    """Test del endpoint de health"""
    print("🔍 Probando el endpoint de health...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}\n")

def test_analyze_text(text):
    """Test del endpoint de análisis"""
    print(f"🔍 Analizando texto: '{text[:50]}...'")
    payload = {"text": text}
    response = requests.post(f"{BASE_URL}/analyze", json=payload)
    
    if response.status_code == 201:
        result = response.json()
        print(f"✅ Análisis completado!")
        print(f"ID: {result['id']}")
        print(f"Análisis:")
        for key, value in result['analysis'].items():
            print(f"  - {key}: {value}")
        print()
        return result['id']
    else:
        print(f"❌ Error: {response.status_code}")
        print(f"Response: {response.text}\n")
        return None

def test_get_analyses():
    """Test del endpoint de listado"""
    print("🔍 Obteniendo lista de análisis...")
    response = requests.get(f"{BASE_URL}/analyses?limit=5")
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Total de análisis: {result['total']}")
        print(f"Mostrando primeros {len(result['analyses'])} análisis\n")
    else:
        print(f"❌ Error: {response.status_code}\n")

def test_get_analysis_by_id(analysis_id):
    """Test del endpoint de obtención por ID"""
    print(f"🔍 Obteniendo análisis con ID {analysis_id}...")
    response = requests.get(f"{BASE_URL}/analyses/{analysis_id}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Análisis encontrado!")
        print(f"Texto: {result['text'][:50]}...")
        print(f"Tóxico: {result['analysis']['overall_toxic']}\n")
    else:
        print(f"❌ Error: {response.status_code}\n")

def test_statistics():
    """Test del endpoint de estadísticas"""
    print("🔍 Obteniendo estadísticas...")
    response = requests.get(f"{BASE_URL}/statistics")
    
    if response.status_code == 200:
        stats = response.json()
        print(f"✅ Estadísticas:")
        print(f"  Total de análisis: {stats['total_analyses']}")
        print(f"  Análisis tóxicos: {stats['toxic_analyses']}")
        print(f"  Porcentaje tóxico: {stats['toxic_percentage']}%")
        print(f"  Promedios: {json.dumps(stats['averages'], indent=4)}\n")
    else:
        print(f"❌ Error: {response.status_code}\n")

def main():
    """Ejecutar todos los tests"""
    print("="*60)
    print("🧪 PRUEBAS DE LA API DE ANÁLISIS DE TEXTO")
    print("="*60 + "\n")
    
    # Test 1: Health check
    test_health()
    
    # Test 2: Analizar textos de ejemplo
    test_texts = [
        "Este es un texto completamente normal y positivo.",
        "I hate this product, it's absolutely terrible!",
        "You are stupid and I will hurt you!",
        "Me encanta este día soleado!",
        "This is the worst thing I have ever seen, total garbage!"
    ]
    
    analysis_ids = []
    for text in test_texts:
        aid = test_analyze_text(text)
        if aid:
            analysis_ids.append(aid)
    
    # Test 3: Obtener lista de análisis
    test_get_analyses()
    
    # Test 4: Obtener análisis específico
    if analysis_ids:
        test_get_analysis_by_id(analysis_ids[0])
    
    # Test 5: Estadísticas
    test_statistics()
    
    print("="*60)
    print("✅ PRUEBAS COMPLETADAS")
    print("="*60)

if __name__ == "__main__":
    try:
        main()
    except requests.exceptions.ConnectionError:
        print("❌ Error: No se pudo conectar a la API.")
        print("Asegúrate de que el servidor esté corriendo en http://localhost:8000")
    except Exception as e:
        print(f"❌ Error inesperado: {e}")
