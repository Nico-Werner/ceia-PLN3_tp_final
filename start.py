#!/usr/bin/env python3
"""
Script de inicio para el Sistema de Agente para Alerta de Fraudes.
"""
import os
import sys
import subprocess
import time
from pathlib import Path

def check_requirements():
    """Verificar que se cumplan los requisitos básicos."""
    print("🔍 Verificando requisitos...")
    
    # Verificar Python version
    if sys.version_info < (3, 8):
        print("❌ Se requiere Python 3.8 o superior")
        return False
    
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detectado")
    
    # Verificar archivo .env
    env_file = Path(".env")
    if not env_file.exists():
        print("❌ Archivo .env no encontrado")
        print("📝 Copia env_example.txt a .env y configura tus credenciales")
        return False
    
    print("✅ Archivo .env encontrado")
    
    # Verificar dependencias críticas
    try:
        import fastapi
        import langchain
        import pinecone
        print("✅ Dependencias principales instaladas")
    except ImportError as e:
        print(f"❌ Dependencia faltante: {e}")
        print("📦 Ejecuta: pip install -r requirements.txt")
        return False
    
    return True

def check_env_variables():
    """Verificar variables de entorno críticas."""
    print("🔧 Verificando variables de entorno...")
    
    required_vars = [
        "GROQ_API_KEY",
        "OPENAI_API_KEY",
        "PINECONE_API_KEY", 
        "PINECONE_ENVIRONMENT",
        "SECRET_KEY"
    ]
    
    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ Variables de entorno faltantes: {', '.join(missing_vars)}")
        print("📝 Configura estas variables en tu archivo .env")
        return False
    
    print("✅ Variables de entorno configuradas")
    return True

def start_application():
    """Iniciar la aplicación."""
    print("🚀 Iniciando Sistema de Agente para Alerta de Fraudes...")
    print("=" * 60)
    
    try:
        # Cambiar al directorio del proyecto
        project_dir = Path(__file__).parent
        os.chdir(project_dir)
        
        # Iniciar la aplicación
        print("🌐 Iniciando servidor FastAPI...")
        print("📖 Documentación disponible en: http://localhost:8000/docs")
        print("🔍 API disponible en: http://localhost:8000")
        print("=" * 60)
        
        # Ejecutar uvicorn
        subprocess.run([
            sys.executable, "-m", "uvicorn", 
            "app.main:app", 
            "--host", "0.0.0.0", 
            "--port", "8000", 
            "--reload"
        ])
        
    except KeyboardInterrupt:
        print("\n🛑 Aplicación detenida por el usuario")
    except Exception as e:
        print(f"❌ Error al iniciar la aplicación: {e}")
        return False
    
    return True

def run_tests():
    """Ejecutar pruebas de la API."""
    print("🧪 Ejecutando pruebas de la API...")
    
    try:
        # Esperar un momento para que la aplicación se inicie
        print("⏳ Esperando que la aplicación se inicie...")
        time.sleep(10)
        
        # Ejecutar script de pruebas
        subprocess.run([sys.executable, "scripts/test_api.py"])
        
    except Exception as e:
        print(f"❌ Error al ejecutar pruebas: {e}")

def main():
    """Función principal."""
    print("🤖 Sistema de Agente para Alerta de Fraudes - Fintech")
    print("=" * 60)
    
    # Verificar requisitos
    if not check_requirements():
        print("\n❌ No se pueden cumplir los requisitos. Revisa la configuración.")
        return 1
    
    # Verificar variables de entorno
    if not check_env_variables():
        print("\n❌ Variables de entorno no configuradas correctamente.")
        return 1
    
    print("\n✅ Todos los requisitos cumplidos")
    print("=" * 60)
    
    # Preguntar al usuario qué hacer
    print("\n¿Qué deseas hacer?")
    print("1. Iniciar la aplicación")
    print("2. Ejecutar pruebas")
    print("3. Iniciar aplicación y ejecutar pruebas")
    print("4. Salir")
    
    try:
        choice = input("\nSelecciona una opción (1-4): ").strip()
        
        if choice == "1":
            start_application()
        elif choice == "2":
            run_tests()
        elif choice == "3":
            # Iniciar en background y ejecutar pruebas
            print("🚀 Iniciando aplicación en segundo plano...")
            # Aquí podrías implementar lógica para iniciar en background
            start_application()
        elif choice == "4":
            print("👋 ¡Hasta luego!")
            return 0
        else:
            print("❌ Opción inválida")
            return 1
            
    except KeyboardInterrupt:
        print("\n👋 ¡Hasta luego!")
        return 0
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
