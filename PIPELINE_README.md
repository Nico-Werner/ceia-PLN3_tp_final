# Fraud Detection Agent - Sistema Completo de Detección de Fraudes

## 🎯 Características Principales

### 1. Pipeline de Procesamiento Modular y Completo

El sistema implementa un **pipeline end-to-end** que procesa transacciones a través de múltiples etapas:

```
Input → Preprocessing → Fraud Analysis → Vision Analysis → RAG Enrichment → 
Verification → Final Decision → Automated Notifications → Output
```

#### Etapas del Pipeline:

1. **Initialization & Preprocessing**: Validación y normalización de datos
2. **Fraud Analysis**: Análisis de patrones de fraude con optimización de costos
3. **Vision Analysis** (opcional): Análisis de documentos con modelos de visión
4. **RAG Enrichment**: Enriquecimiento con contexto histórico y patrones conocidos
5. **Verification**: Verificación de calidad del análisis
6. **Final Decision**: Decisión final basada en todos los análisis
7. **Automated Notifications**: Notificaciones automáticas por email, webhook y Slack

### 2. Optimización de Costos y Latencia

El sistema incluye múltiples estrategias de optimización:

#### 🔹 Selección Dinámica de Modelos
- **Modelo liviano** para transacciones de bajo riesgo (< $1000, domésticas, comportamiento normal)
- **Modelo completo** para casos complejos y alto riesgo
- Ahorro estimado: ~90% en costos de inferencia para casos simples

#### 🔹 Sistema de Caché Inteligente
- Cache de resultados de análisis previos
- TTL configurable (por defecto 1 hora)
- Reducción de llamadas redundantes a APIs

#### 🔹 Optimización de Contexto
- Reducción automática de longitud de contexto
- Eliminación de campos no esenciales
- Truncamiento inteligente de datos largos
- Ahorro de tokens: hasta 50-70% en casos típicos

#### 🔹 Control de Temperatura y Límites de Tokens
- Temperatura baja (0.1) para respuestas consistentes
- Límites configurables para prevenir costos excesivos

### 3. Acciones Automatizadas

El sistema ejecuta acciones automatizadas basadas en el nivel de riesgo:

#### 📧 Email Notifications
- **Configuración**: SMTP/Gmail API
- **Trigger**: Transacciones de riesgo ALTO o CRÍTICO
- **Contenido**: Análisis detallado, nivel de riesgo, recomendaciones
- **Formato**: HTML con colores según severidad

**Ejemplo de configuración:**
```bash
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your_email@gmail.com
SMTP_PASSWORD=your_app_specific_password
```

#### 🔗 Webhooks
- **Trigger**: Todos los análisis completados
- **Payload**: Datos completos del pipeline, decisión final
- **Uso**: Integración con sistemas externos (CRM, ERP, etc.)

**Ejemplo de configuración:**
```bash
WEBHOOK_URL=https://your-system.com/api/fraud-events
```

#### 💬 Slack Notifications
- **Trigger**: Alertas de alto riesgo
- **Canal**: Configurable (#fraud-alerts)
- **Severidad**: Normal, High, Critical

**Ejemplo de configuración:**
```bash
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/WEBHOOK/URL
```

#### 📝 External Logging
- **Destino**: Archivo local (extensible a cloud)
- **Formato**: JSON estructurado
- **Ubicación**: `logs/external_events.log`
- **Uso**: Auditoría, analytics, SIEM integration

## 🚀 Instalación y Configuración

### 1. Clonar el repositorio
```bash
git clone <repository-url>
cd ceia-PLN3_tp_final
```

### 2. Crear entorno virtual
```bash
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

Copiar el archivo de ejemplo:
```bash
cp env_example.txt .env
```

Editar `.env` con tus credenciales:
```bash
# APIs requeridas
GROQ_API_KEY=tu_clave_aqui
OPENAI_API_KEY=tu_clave_aqui
PINECONE_API_KEY=tu_clave_aqui
PINECONE_ENVIRONMENT=tu_entorno

# Notificaciones (opcional)
SMTP_USER=tu_email@gmail.com
SMTP_PASSWORD=tu_password_de_app
WEBHOOK_URL=https://tu-webhook.com
SLACK_WEBHOOK_URL=https://hooks.slack.com/...
```

### 5. Iniciar la aplicación
```bash
python start.py
```

O con uvicorn directamente:
```bash
uvicorn app.main:app --reload
```

## 📊 Uso del Sistema

### Endpoint Principal: Pipeline Completo

```bash
POST /pipeline/process-transaction
```

**Request Body:**
```json
{
  "transaction_data": {
    "id": "TXN-12345",
    "amount": 15000,
    "merchant": "Electronics Store",
    "location": "International - Nigeria",
    "timestamp": "2025-10-08T10:30:00Z",
    "user_behavior": "first_time_international",
    "metadata": {
      "device": "mobile",
      "ip_address": "192.168.1.1"
    }
  },
  "include_vision_analysis": false,
  "image_path": null
}
```

**Response:**
```json
{
  "pipeline_id": "pipeline_1728384600.123",
  "status": "success",
  "processing_time_seconds": 2.45,
  "stages": {
    "preprocessing": {...},
    "fraud_analysis": {
      "risk_level": "ALTO",
      "risk_score": 75,
      "patterns": ["high_amount", "international", "unusual_behavior"]
    },
    "verification": {...},
    "final_decision": {
      "final_risk_level": "ALTO",
      "action": "REQUEST_VERIFICATION",
      "requires_human_review": true,
      "confidence": 0.85
    }
  },
  "metrics": {
    "cost_optimization": {
      "cache_hit_rate": 0.25,
      "tokens_saved": 1250,
      "estimated_cost_savings_usd": 0.0125
    },
    "pipeline_efficiency": {...}
  }
}
```

### Monitoreo de Costos

```bash
GET /monitoring/costs
```

**Response:**
```json
{
  "cost_optimization": {
    "cache_hit_rate": 0.35,
    "cache_hits": 15,
    "cache_misses": 28,
    "api_calls_saved": 15,
    "tokens_saved": 12500,
    "lightweight_model_uses": 20,
    "full_model_uses": 23,
    "estimated_cost_savings_usd": 0.125
  }
}
```

### Métricas del Pipeline

```bash
GET /monitoring/pipeline
```

**Response:**
```json
{
  "global_metrics": {
    "total_pipelines_processed": 43,
    "successful_pipelines": 41,
    "failed_pipelines": 2,
    "success_rate_percent": 95.35,
    "average_processing_time_seconds": 2.3,
    "average_stage_times": {
      "preprocessing": 0.15,
      "fraud_analysis": 1.2,
      "verification": 0.8,
      "notification": 0.2
    },
    "slowest_stage": {
      "stage": "fraud_analysis",
      "average_time": 1.2
    }
  },
  "active_pipelines": [...]
}
```

### Test de Notificaciones

```bash
POST /notifications/test?notification_type=email
```

Tipos disponibles: `email`, `webhook`, `slack`

## 🔍 Arquitectura del Sistema

```
app/
├── pipeline/                      # Pipeline modular
│   ├── processor.py              # Orquestador principal
│   ├── cost_optimizer.py         # Optimización de costos
│   └── monitoring.py             # Monitoreo y métricas
├── actions/                       # Acciones automatizadas
│   └── notification_service.py   # Notificaciones
├── agents/                        # Agentes especializados
│   ├── fraud_analyst_agent.py
│   └── verification_agent.py
├── services/                      # Servicios core
│   ├── llm_service.py
│   ├── rag_service.py
│   └── pinecone_service.py
├── models/                        # Modelos de visión
│   └── vision_model.py
└── security/                      # Seguridad y validación
    ├── auth.py
    └── validation.py
```

## 📈 Beneficios Implementados

### ✅ Pipeline Modular
- ✓ Flujo de datos claro y traceable
- ✓ Componentes desacoplables y reemplazables
- ✓ Monitoreo por etapa
- ✓ Métricas de eficiencia detalladas
- ✓ Identificación de cuellos de botella

### ✅ Optimización de Costos
- ✓ Selección dinámica de modelos (ahorro ~90% en casos simples)
- ✓ Sistema de caché (reduce llamadas repetidas)
- ✓ Optimización de contexto (ahorro 50-70% tokens)
- ✓ Métricas de ahorro en tiempo real
- ✓ Hit rate de caché monitoreado

### ✅ Acciones Automatizadas
- ✓ Email automático para alto riesgo
- ✓ Webhooks para integración externa
- ✓ Notificaciones Slack
- ✓ Logging estructurado para auditoría
- ✓ Batch notifications support

## 🔧 Configuración Avanzada

### Ajustar Umbrales de Optimización

En `app/pipeline/cost_optimizer.py`:
```python
# Modificar criterios para modelo liviano
use_lightweight = (
    amount < 1000 and  # Ajustar umbral de monto
    "international" not in location and
    len(initial_risk) == 0
)
```

### Configurar Triggers de Notificación

En `app/pipeline/processor.py`:
```python
# Modificar acciones según riesgo
if action in ["BLOCK_TRANSACTION", "REQUEST_VERIFICATION"]:
    await notification_service.send_email_alert(...)
```

### Extender con Servicios Cloud

En `app/actions/notification_service.py`:
```python
async def _send_to_cloud_logging(self, log_entry):
    # Integrar con CloudWatch, Stackdriver, etc.
    pass
```

## 📊 Dashboards y Analytics

Los datos están estructurados para fácil integración con:
- **Grafana**: Para métricas en tiempo real
- **Elasticsearch/Kibana**: Para análisis de logs
- **Datadog/New Relic**: Para APM
- **Custom Analytics**: Vía webhooks

## 🔐 Seguridad

- JWT Authentication en todos los endpoints
- Validación de entrada robusta
- Audit logging completo
- Rate limiting (configurable)
- Secrets management vía variables de entorno

## 🧪 Testing

```bash
# Test básico del API
python scripts/test_api.py

# Test de notificaciones
curl -X POST "http://localhost:8000/notifications/test?notification_type=email" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## 📝 Logs y Monitoreo

- **Application logs**: Console output
- **External events**: `logs/external_events.log`
- **Pipeline metrics**: Endpoint `/monitoring/pipeline`
- **Cost metrics**: Endpoint `/monitoring/costs`

## 🤝 Contribución

1. Fork el repositorio
2. Crear feature branch
3. Commit cambios
4. Push al branch
5. Crear Pull Request

## 📄 Licencia

MIT License

## 👥 Autores

- Sistema de Detección de Fraudes - CEIA PLN3

## 🆘 Soporte

Para problemas o preguntas:
1. Revisar documentación en `/docs`
2. Verificar logs en console
3. Consultar métricas en `/monitoring/*`
4. Abrir issue en GitHub
