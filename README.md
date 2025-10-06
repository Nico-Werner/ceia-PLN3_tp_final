# Sistema de Agente para Alerta de Fraudes - Fintech

Un sistema avanzado de detección de fraudes financieros que utiliza inteligencia artificial con múltiples agentes autónomos, recuperación de contexto (RAG) y análisis de imágenes para identificar patrones fraudulentos en transacciones.

## 🚀 Características Principales

### 🤖 Agentes Inteligentes
- **Agente Analista de Fraudes**: Especializado en analizar transacciones y detectar patrones sospechosos
- **Agente Verificador**: Valida la calidad y precisión de los análisis con autoevaluación
- **Comunicación Dinámica**: Los agentes interactúan mediante prompts estructurados y cadenas de razonamiento

### 🔍 Sistema RAG (Retrieval-Augmented Generation)
- **Base de Vectores Pinecone**: Almacenamiento semántico de patrones de fraude y regulaciones
- **Recuperación Semántica**: Búsqueda inteligente de contexto relevante
- **Trazabilidad de Fuentes**: Seguimiento completo de las fuentes de información

### 🖼️ Análisis de Imágenes
- **Modelo CNN/VIT**: Integración con modelos pre-entrenados de Hugging Face
- **Detección de Documentos**: Análisis de documentos para detectar fraudes
- **Patrones Visuales**: Identificación de patrones de transacciones mediante representación visual

### 🔒 Seguridad y Validación
- **Autenticación JWT**: Sistema de autenticación basado en tokens
- **Control de Acceso**: Roles diferenciados (admin, analyst, verifier)
- **Validación de Inputs**: Sanitización y validación de todos los datos de entrada
- **Auditoría Continua**: Registro de todas las acciones para trazabilidad

### 🌐 API RESTful
- **FastAPI**: API moderna y escalable con documentación automática
- **Endpoints Completos**: Análisis, verificación, gestión de documentos y monitoreo
- **Documentación Interactiva**: Swagger UI integrado

## 📋 Requisitos

- Python 3.8+
- Groq API Key (para el modelo LLM principal)
- OpenAI API Key (para embeddings)
- Pinecone API Key
- Hugging Face API Token (opcional)

## 🛠️ Instalación

1. **Clonar el repositorio**:
```bash
git clone <repository-url>
cd ceia-PLN3_tp_final
```

2. **Instalar dependencias**:
```bash
pip install -r requirements.txt
```

3. **Configurar variables de entorno**:
```bash
cp env_example.txt .env
```

Editar el archivo `.env` con tus credenciales:
```env
GROQ_API_KEY=tu_groq_api_key
MODEL_NAME=llama-3.1-8b-instant
MODEL_PROVIDER=groq
OPENAI_API_KEY=tu_openai_api_key
EMBEDDING_MODEL=text-embedding-ada-002
PINECONE_API_KEY=tu_pinecone_api_key
PINECONE_ENVIRONMENT=tu_pinecone_environment
PINECONE_INDEX_NAME=fraud_detection_index
SECRET_KEY=tu_secret_key_seguro
HUGGINGFACE_API_TOKEN=tu_huggingface_token
```

4. **Ejecutar la aplicación**:
```bash
python -m app.main
```

La aplicación estará disponible en `http://localhost:8000`

## 📚 Uso de la API

### Autenticación

```bash
# Login
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=analyst&password=analyst123"
```

### Análisis de Transacciones

```bash
# Analizar transacción
curl -X POST "http://localhost:8000/analyze/transaction" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_data": {
      "id": "TXN_001",
      "amount": 25000.00,
      "merchant": "Casino Online",
      "location": "International",
      "time": "03:15",
      "user_id": "USER_123",
      "user_behavior": "Primera transacción con este comercio"
    },
    "include_vision_analysis": false
  }'
```

### Verificación de Análisis

```bash
# Verificar análisis
curl -X POST "http://localhost:8000/verify/analysis" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "analysis_data": {
      "transaction_id": "TXN_001",
      "analysis": "Transacción de alto monto en horario inusual",
      "risk_level": "ALTO",
      "recommendations": ["Verificar identidad"]
    }
  }'
```

### Búsqueda de Documentos

```bash
# Buscar patrones de fraude
curl -X GET "http://localhost:8000/documents/search?query=transacciones%20de%20alto%20monto&document_type=fraud_pattern&top_k=5" \
  -H "Authorization: Bearer <token>"
```

## 🧪 Testing

Ejecutar el script de pruebas:

```bash
python scripts/test_api.py
```

Este script probará todos los endpoints principales de la API.

## 📊 Estructura del Proyecto

```
ceia-PLN3_tp_final/
├── app/
│   ├── agents/                 # Agentes de IA
│   │   ├── fraud_analyst_agent.py
│   │   └── verification_agent.py
│   ├── models/                 # Modelos de visión
│   │   └── vision_model.py
│   ├── security/               # Seguridad y autenticación
│   │   ├── auth.py
│   │   └── validation.py
│   ├── services/               # Servicios principales
│   │   ├── pinecone_service.py
│   │   └── rag_service.py
│   ├── utils/                  # Utilidades
│   │   └── initialization.py
│   ├── config.py               # Configuración
│   └── main.py                 # Aplicación principal
├── data/                       # Datos de ejemplo
│   ├── sample_transactions.json
│   └── sample_documents.json
├── scripts/                    # Scripts de utilidad
│   └── test_api.py
├── requirements.txt            # Dependencias
├── env_example.txt            # Variables de entorno
└── README.md                  # Documentación
```

## 🔧 Configuración Avanzada

### Roles de Usuario

- **admin**: Acceso completo al sistema
- **analyst**: Puede analizar transacciones
- **verifier**: Puede verificar análisis

### Configuración de Pinecone

El sistema crea automáticamente el índice de Pinecone si no existe. La configuración incluye:
- Dimensión: 1536 (OpenAI ada-002)
- Métrica: Coseno
- Especificación: Serverless en AWS

### Configuración de Groq

El sistema utiliza Groq como proveedor principal de LLM:
- Modelo principal: `llama-3.1-8b-instant`
- Proveedor: `groq`
- Fallback: OpenAI GPT-3.5-turbo (si Groq no está disponible)

### Modelos de Visión

El sistema utiliza modelos pre-entrenados de Hugging Face:
- Modelo principal: `google/vit-base-patch16-224`
- Modelo de respaldo: `microsoft/resnet-50`

## 📈 Monitoreo y Métricas

### Endpoints de Monitoreo

- `GET /health`: Estado general del sistema
- `GET /agents/status`: Estado de los agentes
- `GET /system/info`: Información del sistema
- `GET /system/test-llm`: Prueba de conexión con Groq LLM
- `GET /agents/conversation-history`: Historial de conversaciones

### Métricas de Calidad

El agente verificador mantiene métricas de calidad:
- Precisión promedio
- Completitud promedio
- Consistencia promedio
- Puntuación general de calidad

## 🚨 Casos de Uso

### 1. Detección de Fraude en Tiempo Real
```python
# Transacción sospechosa
transaction = {
    "id": "TXN_001",
    "amount": 25000.00,
    "merchant": "Casino Online Internacional",
    "location": "International",
    "time": "03:15",
    "user_id": "USER_456",
    "user_behavior": "Primera transacción con este comercio"
}

# El sistema detectará:
# - Alto monto en horario inusual
# - Comercio de alto riesgo
# - Comportamiento inusual del usuario
```

### 2. Verificación de Análisis
```python
# El agente verificador evaluará:
# - Precisión del análisis (1-10)
# - Completitud de la información (1-10)
# - Consistencia con patrones conocidos (1-10)
# - Decisión final: APROBAR/RECHAZAR/REQUIERE_MÁS_INFORMACIÓN
```

### 3. Análisis de Documentos
```python
# El sistema puede analizar:
# - Documentos de identidad
# - Comprobantes de transacciones
# - Patrones visuales de fraude
```

## 🔒 Consideraciones de Seguridad

- **Validación de Inputs**: Todos los datos son validados y sanitizados
- **Autenticación JWT**: Tokens seguros con expiración
- **Auditoría**: Registro de todas las acciones
- **Rate Limiting**: Protección contra abuso (implementación básica)
- **Sanitización**: Prevención de ataques XSS e inyección

## 🚀 Despliegue

### Desarrollo Local
```bash
python -m app.main
```

### Producción
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## 📝 Licencia

Este proyecto es un POC (Proof of Concept) para fines educativos.

## 🤝 Contribuciones

Este es un proyecto académico. Para mejoras o correcciones, por favor contactar al equipo de desarrollo.

## 📞 Soporte

Para soporte técnico o preguntas sobre el sistema, contactar al equipo de desarrollo.

---

**Nota**: Este es un sistema POC (Proof of Concept) diseñado para demostrar capacidades de detección de fraude usando IA. No debe ser usado en producción sin las debidas validaciones de seguridad y cumplimiento regulatorio.