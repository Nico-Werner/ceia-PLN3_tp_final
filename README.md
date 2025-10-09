# Sistema de Agente para Alerta de Fraudes - Fintech

Un sistema avanzado de detección de fraudes## 📖 Uso de la API

### La documentación que se ve en los distintos Readme's y los tests que se encuentran en la carperta [tests](/tests/) fueron desarrollados utilizando AI para velocidad de desarrollo en partes core del POC

### Además se le pidió crear ejemplos para curl, Postman, Bruno o similares para que cualquiera pueda testear de forma rapida y al punto, es por eso que se encuentran varios archivos `.md`








### 🔐 Autenticación Requerida

**Todos los endpoints (excepto `/health`) requieren autenticación JWT.**

#### Flujo de Autenticación:
1. **Login** → Obtener token
2. **Usar token** en header `Authorization: Bearer {token}` 
3. **Acceder** a todos los endpoints

### Guía Completa con Postman

📚 **Ver guía detallada:** [POSTMAN_GUIDE.md](POSTMAN_GUIDE.md)

La guía incluye:
- ✅ Configuración paso a paso de Postman
- ✅ Colección pre-configurada para importar
- ✅ Ejemplos de todos los endpoints
- ✅ Configuración de variables de entorno
- ✅ Troubleshooting común

### Quick Start con cURL

#### 1. Login y obtener tokennancieros que utiliza inteligencia artificial con múltiples agentes autónomos, recuperación de contexto (RAG) y análisis de imágenes para identificar patrones fraudulentos en transacciones.

## 🚀 Características Principales

### 🔄 Pipeline Modular Completo
- **Procesamiento End-to-End**: 7 etapas desde input hasta notificaciones automatizadas
- **Componentes Desacoplables**: Cada etapa es independiente y reemplazable
- **Monitoreo en Tiempo Real**: Tracking de tiempo y métricas por etapa
- **Trazabilidad Completa**: Cada pipeline tiene ID único y log detallado

### 💰 Optimización de Costos y Latencia
- **Selección Dinámica de Modelos**: Modelo liviano vs completo según riesgo (~90% ahorro)
- **Sistema de Caché Inteligente**: Reduce llamadas redundantes (100% ahorro en hits)
- **Optimización de Contexto**: Reducción de tokens 50-70%
- **Métricas de Ahorro**: Tracking en tiempo real de costos optimizados

### 🔔 Acciones Automatizadas
- **Email Notifications**: Alertas automáticas vía SMTP/Gmail para alto riesgo
- **Webhooks**: Integración con sistemas externos en tiempo real
- **Slack Notifications**: Alertas en canales configurables
- **External Logging**: Logs estructurados para SIEM/Analytics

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
- **Endpoints Completos**: Pipeline, análisis, verificación, monitoreo y notificaciones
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
# Editar .env con tus API keys
```

Editar `.env` con tus credenciales:
```bash
GROQ_API_KEY=tu_clave_groq
OPENAI_API_KEY=tu_clave_openai
PINECONE_API_KEY=tu_clave_pinecone
PINECONE_ENVIRONMENT=tu_entorno
SECRET_KEY=tu_clave_secreta
```

4. **Iniciar el servidor**:
```bash
python start.py
# O directamente: uvicorn app.main:app --reload
```

El servidor estará disponible en: `http://localhost:8000`

---

## 🚦 Inicio Rápido

### Opción 1: Script Automatizado (Más Fácil)

```bash
python scripts/test_pipeline.py
```

Este script:
- ✅ Se autentica automáticamente
- ✅ Prueba el pipeline completo
- ✅ Muestra métricas de costos y rendimiento
- ✅ Test de notificaciones

### Opción 2: Swagger UI (Interfaz Gráfica)

1. Abre: `http://localhost:8000/docs`
2. Click en **"Authorize"** 🔓
3. Login en `/auth/login` para obtener token
4. Pega el token y explora todos los endpoints

### Opción 3: Postman/cURL (Control Total)

📚 **Guía completa:** [POSTMAN_GUIDE.md](POSTMAN_GUIDE.md)

**Flujo básico:**
```bash
# 1. Login
curl -X POST "http://localhost:8000/auth/login?username=admin&password=secret"

# 2. Guardar el token recibido

# 3. Usar el token en requests
curl -X POST "http://localhost:8000/pipeline/process-transaction" \
  -H "Authorization: Bearer TU_TOKEN_AQUI" \
  -H "Content-Type: application/json" \
  -d '{"transaction_data": {...}}'
```

---

Editar el archivo `.env` con tus credenciales:
```env
GROQ_API_KEY=tu_groq_api_key
MODEL_NAME=gpt-oss-20b
MODEL_PROVIDER=groq
OPENAI_API_KEY=tu_openai_api_key
EMBEDDING_MODEL=text-embedding-ada-002
PINECONE_API_KEY=tu_pinecone_api_key
PINECONE_ENVIRONMENT=tu_pinecone_environment
PINECONE_INDEX_NAME=fraud-detection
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

#### 1. Login y obtener token

```bash
# Login (credenciales por defecto: admin/secret)
curl -X POST "http://localhost:8000/auth/login?username=admin&password=secret"

# Response:
# {
#   "access_token": "eyJhbGc...",
#   "token_type": "bearer"
# }

# Guardar token en variable
TOKEN="tu_token_aqui"
```

#### 2. Procesar Transacción - Pipeline Completo ⭐

```bash
curl -X POST "http://localhost:8000/pipeline/process-transaction" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_data": {
      "id": "TXN-001",
      "amount": 15000,
      "merchant": "Electronics Store",
      "location": "International - Nigeria",
      "timestamp": "2025-10-08T10:30:00Z",
      "user_behavior": "first_time_international"
    },
    "include_vision_analysis": false
  }'
```

#### 3. Ver Métricas de Optimización de Costos

```bash
curl -X GET "http://localhost:8000/monitoring/costs" \
  -H "Authorization: Bearer $TOKEN"
```

#### 4. Ver Métricas del Pipeline

```bash
curl -X GET "http://localhost:8000/monitoring/pipeline" \
  -H "Authorization: Bearer $TOKEN"
```

### Documentación Interactiva (Swagger UI)

Accede a la documentación interactiva en:
```
http://localhost:8000/docs
```

1. Click en **"Authorize"** 🔓
2. Pegar tu token
3. Probar todos los endpoints directamente

---

## 🧪 Testing

### Script Automatizado

```bash
python scripts/test_pipeline.py
```

Este script prueba:
- ✅ Autenticación
- ✅ Pipeline completo con 4 casos de riesgo
- ✅ Métricas de costos y rendimiento
- ✅ Sistema de notificaciones

### Ejemplos Adicionales de cURL

#### Análisis de Transacción (Método Legacy)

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
│   ├── pipeline/               # Pipeline modular (NUEVO)
│   │   ├── processor.py       # Orquestador del pipeline
│   │   ├── cost_optimizer.py  # Optimización de costos
│   │   └── monitoring.py      # Monitoreo y métricas
│   ├── actions/               # Acciones automatizadas (NUEVO)
│   │   └── notification_service.py  # Notificaciones
│   ├── agents/                # Agentes de IA
│   │   ├── fraud_analyst_agent.py
│   │   └── verification_agent.py
│   ├── models/                # Modelos de visión
│   │   └── vision_model.py
│   ├── security/              # Seguridad y autenticación
│   │   ├── auth.py
│   │   └── validation.py
│   ├── services/              # Servicios principales
│   │   ├── llm_service.py
│   │   ├── pinecone_service.py
│   │   └── rag_service.py
│   ├── utils/                 # Utilidades
│   │   └── initialization.py
│   ├── config.py              # Configuración
│   └── main.py                # Aplicación principal
├── data/                      # Datos de ejemplo
│   ├── sample_transactions.json
│   └── sample_documents.json
├── logs/                      # Logs del sistema (NUEVO)
│   ├── README.md
│   └── external_events.log    # Logs estructurados
├── scripts/                   # Scripts de utilidad
│   ├── test_api.py
│   └── test_pipeline.py       # Test completo del pipeline (NUEVO)
├── requirements.txt           # Dependencias
├── env_example.txt           # Variables de entorno
├── README.md                 # Documentación principal
├── PIPELINE_README.md        # Guía del pipeline (NUEVO)
├── EXAMPLES.md               # Ejemplos detallados (NUEVO)
├── POSTMAN_GUIDE.md          # Guía de Postman (NUEVO)
├── QUICKSTART.md             # Inicio rápido (NUEVO)
└── IMPLEMENTATION_SUMMARY.md # Resumen de implementación (NUEVO)
```

## 📚 Documentación Completa

### 🚀 Guías de Inicio
- **[QUICKSTART.md](QUICKSTART.md)** - Inicio rápido en 5 minutos
- **[AUTH_FLOW.md](AUTH_FLOW.md)** - Flujo de autenticación explicado visualmente ⭐

### 🔧 Guías de Uso
- **[POSTMAN_GUIDE.md](POSTMAN_GUIDE.md)** - Uso con Postman, cURL y otros clientes HTTP
- **[EXAMPLES.md](EXAMPLES.md)** - Ejemplos detallados y casos de uso reales

### 📖 Documentación Técnica
- **[PIPELINE_README.md](PIPELINE_README.md)** - Documentación completa del pipeline modular
- **[IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)** - Resumen de características implementadas
- **[README.md](README.md)** - Documentación principal (este archivo)

### 💡 Sugerencia
Si es tu primera vez, comienza con **[AUTH_FLOW.md](AUTH_FLOW.md)** para entender cómo autenticarte y usar la API.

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