# Ejemplos de Uso del Sistema

## 📋 Tabla de Contenidos
1. [Flujo Completo del Pipeline](#flujo-completo-del-pipeline)
2. [Optimización de Costos en Acción](#optimización-de-costos-en-acción)
3. [Acciones Automatizadas](#acciones-automatizadas)
4. [Casos de Uso Reales](#casos-de-uso-reales)

---

## Flujo Completo del Pipeline

### Diagrama de Flujo

```
┌─────────────────────────────────────────────────────────────────────┐
│                    FRAUD DETECTION PIPELINE                          │
└─────────────────────────────────────────────────────────────────────┘

Input: Transaction Data
    │
    ▼
┌─────────────────────────┐
│  1. PREPROCESSING       │  ← Validación y normalización
│  - Validation           │
│  - Normalization        │
│  - Initial risk calc    │
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│  2. FRAUD ANALYSIS      │  ← Con optimización de costos
│  - Model selection      │    ┌──────────────────┐
│  - Cache check          │────│ Cache Hit? → Use │
│  - Context optimization │    │ cached result    │
│  - Pattern detection    │    └──────────────────┘
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│  3. VISION ANALYSIS     │  ← Opcional
│  (if enabled)           │
│  - Document verification│
│  - OCR extraction       │
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│  4. RAG ENRICHMENT      │  ← Contexto histórico
│  - Similar patterns     │
│  - Regulations          │
│  - Best practices       │
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│  5. VERIFICATION        │  ← Control de calidad
│  - Quality check        │
│  - Consistency          │
│  - Confidence score     │
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│  6. FINAL DECISION      │  ← Decisión basada en todos
│  - Risk aggregation     │    los análisis
│  - Action determination │
│  - Review flagging      │
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│  7. NOTIFICATIONS       │  ← Acciones automatizadas
│  - Email (high risk)    │
│  - Webhook (all)        │
│  - Slack (alerts)       │
│  - External logging     │
└───────────┬─────────────┘
            │
            ▼
       Final Result
```

### Ejemplo de Request/Response

**Request:**
```bash
curl -X POST "http://localhost:8000/pipeline/process-transaction" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_data": {
      "id": "TXN-2025-001",
      "amount": 15000,
      "merchant": "Electronics Store",
      "location": "International - Nigeria",
      "timestamp": "2025-10-08T10:30:00Z",
      "user_behavior": "first_time_international"
    },
    "include_vision_analysis": false
  }'
```

**Response (Estructura Completa):**
```json
{
  "pipeline_id": "pipeline_1728384600.123",
  "status": "success",
  "processing_time_seconds": 2.45,
  
  "stages": {
    "preprocessing": {
      "transaction_id": "TXN-2025-001",
      "amount": 15000,
      "merchant": "Electronics Store",
      "location": "International - Nigeria",
      "initial_risk_indicators": [
        "high_amount",
        "international_transaction"
      ]
    },
    
    "fraud_analysis": {
      "risk_level": "ALTO",
      "risk_score": 75,
      "analysis": "Alto riesgo detectado debido a...",
      "patterns": [
        "high_amount",
        "international",
        "unusual_behavior"
      ],
      "recommendations": [
        "Verificar identidad del usuario",
        "Contactar al banco emisor",
        "Revisar historial de transacciones"
      ],
      "timestamp": "2025-10-08T10:30:02Z"
    },
    
    "vision_analysis": null,
    
    "rag_enrichment": {
      "relevant_cases": [
        {
          "content": "Patrón similar detectado en 2024...",
          "score": 0.89
        }
      ],
      "regulations": [
        {
          "content": "Regulación AML requiere...",
          "score": 0.85
        }
      ]
    },
    
    "verification": {
      "verified": true,
      "confidence": 0.85,
      "precision_score": 8.5,
      "completeness_score": 9.0,
      "decision": "APPROVED",
      "notes": "Análisis completo y consistente"
    },
    
    "final_decision": {
      "final_risk_level": "ALTO",
      "action": "REQUEST_VERIFICATION",
      "requires_human_review": true,
      "confidence": 0.85,
      "recommendations": [
        "Verificar identidad del usuario",
        "Contactar al banco emisor"
      ],
      "decision_factors": {
        "fraud_analysis_risk": "ALTO",
        "verification_decision": "APPROVED",
        "vision_validated": false
      }
    }
  },
  
  "metrics": {
    "cost_optimization": {
      "cache_hit_rate": 0.25,
      "cache_hits": 5,
      "cache_misses": 15,
      "api_calls_saved": 5,
      "tokens_saved": 1250,
      "lightweight_model_uses": 8,
      "full_model_uses": 12,
      "estimated_cost_savings_usd": 0.0125
    },
    "pipeline_efficiency": {
      "total_duration": 2.45,
      "stage_breakdown": {
        "preprocessing": {"duration": 0.15, "percentage": 6.1},
        "fraud_analysis": {"duration": 1.2, "percentage": 49.0},
        "rag_enrichment": {"duration": 0.5, "percentage": 20.4},
        "verification": {"duration": 0.4, "percentage": 16.3},
        "notification": {"duration": 0.2, "percentage": 8.2}
      },
      "bottleneck_stage": "fraud_analysis",
      "status": "success"
    }
  },
  
  "timestamp": "2025-10-08T10:30:02.450Z",
  "analyzed_by": "admin"
}
```

---

## Optimización de Costos en Acción

### Estrategia 1: Selección Dinámica de Modelos

**Escenario A: Transacción Simple (Modelo Liviano)**
```python
Transaction:
  - Amount: $500
  - Location: Domestic
  - Behavior: Normal
  - Risk Indicators: None

Decision: Use lightweight model
Cost: $0.0001 per 1k tokens
Savings: ~90% vs full model
```

**Escenario B: Transacción Compleja (Modelo Completo)**
```python
Transaction:
  - Amount: $15,000
  - Location: International
  - Behavior: Unusual
  - Risk Indicators: 3+

Decision: Use full model
Cost: $0.001 per 1k tokens
Justification: Requires comprehensive analysis
```

### Estrategia 2: Sistema de Caché

**Ejemplo de Cache Hit:**
```bash
# Primera llamada
POST /pipeline/process-transaction
→ Transaction ID: TXN-001
→ Cache MISS
→ Processing Time: 2.5s
→ Cost: $0.015

# Segunda llamada (mismo TXN en < 1 hora)
POST /pipeline/process-transaction
→ Transaction ID: TXN-001
→ Cache HIT
→ Processing Time: 0.1s
→ Cost: $0.000
→ Savings: $0.015 (100%)
```

**Métricas de Caché:**
```bash
GET /monitoring/costs

Response:
{
  "cache_hit_rate": 0.35,      # 35% de hits
  "api_calls_saved": 42,        # 42 llamadas evitadas
  "estimated_cost_savings_usd": 0.63  # $0.63 ahorrados
}
```

### Estrategia 3: Optimización de Contexto

**Antes de Optimización:**
```json
{
  "id": "TXN-001",
  "amount": 1500,
  "merchant": "Super Long Merchant Name That Contains A Lot Of Unnecessary Information And Details About The Store Location And Business Type",
  "location": "1234 Main Street, Apartment 567, Building C, City Name, State, ZIP Code, Country, Additional Details",
  "metadata": {
    "device_fingerprint": "very_long_hash_string_here...",
    "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)...",
    "session_data": {...}, // Datos no esenciales
    "tracking_info": {...} // Más datos no esenciales
  }
}

Tokens: ~450
```

**Después de Optimización:**
```json
{
  "id": "TXN-001",
  "amount": 1500,
  "merchant": "Super Long Merchant Name That Contains A L...", // Truncado
  "location": "1234 Main Street, Apartment 567, Buildin...", // Truncado
  "initial_risk_indicators": ["high_amount"]
}

Tokens: ~150
Savings: 66% (300 tokens)
```

---

## Acciones Automatizadas

### 1. Email Notification (Alto Riesgo)

**Trigger:** Risk Level = ALTO o CRÍTICO

**Email Enviado:**
```
Subject: [FRAUD ALERT] Transaction TXN-2025-001 - ALTO Risk

┌─────────────────────────────────────┐
│     🚨 Fraud Detection Alert        │
│        Risk Level: ALTO             │
└─────────────────────────────────────┘

Transaction Details:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Transaction ID: TXN-2025-001
  Risk Level: ALTO
  Confidence: 85.0%
  Timestamp: 2025-10-08T10:30:00Z

Action Required:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  REQUEST_VERIFICATION

Recommendations:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  • Verificar identidad del usuario
  • Contactar al banco emisor
  • Revisar historial de transacciones

Decision Factors:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{
  "fraud_analysis_risk": "ALTO",
  "verification_decision": "APPROVED",
  "vision_validated": false
}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
This is an automated notification
Generated at 2025-10-08 10:30:02 UTC
```

### 2. Webhook Notification (Todos los Análisis)

**Trigger:** Cualquier pipeline completado

**Payload Enviado:**
```json
POST https://your-system.com/api/fraud-events
Content-Type: application/json

{
  "event_type": "fraud_analysis_completed",
  "pipeline_id": "pipeline_1728384600.123",
  "timestamp": "2025-10-08T10:30:02.450Z",
  "data": {
    "transaction_id": "TXN-2025-001",
    "decision": {
      "final_risk_level": "ALTO",
      "action": "REQUEST_VERIFICATION",
      "requires_human_review": true,
      "confidence": 0.85
    },
    "requires_review": true
  }
}
```

**Uso del Webhook:**
- Actualizar CRM con estado de transacción
- Disparar workflow de verificación manual
- Actualizar dashboard en tiempo real
- Integrar con sistema de ticketing

### 3. Slack Notification (Alertas Críticas)

**Trigger:** Risk Level = CRÍTICO

**Mensaje en Slack:**
```
#fraud-alerts

🚨 CRITICAL: High-risk transaction detected

Transaction: TXN-2025-001
Risk Level: CRÍTICO
Amount: $25,000
Action: BLOCK_TRANSACTION

Immediate review required!
```

### 4. External Logging (Todos los Eventos)

**Archivo:** `logs/external_events.log`

**Formato:**
```json
{"timestamp": "2025-10-08T10:30:02.450Z", "pipeline_id": "pipeline_1728384600.123", "event": "fraud_detection_completed", "severity": "high", "details": {...}, "service": "fraud-detection-agent"}
```

**Integración con SIEM/Analytics:**
```bash
# Elasticsearch
curl -X POST "http://elasticsearch:9200/fraud-events/_doc" \
  -H 'Content-Type: application/json' \
  -d @logs/external_events.log

# Splunk
./splunk add monitor logs/external_events.log \
  -sourcetype json_auto
```

---

## Casos de Uso Reales

### Caso 1: Compra Internacional Sospechosa

**Contexto:**
- Usuario habitual de transacciones domésticas
- Primera compra internacional
- Monto: $15,000
- Destino: País de alto riesgo

**Pipeline Flow:**
1. **Preprocessing:** Detecta "primera vez internacional" + "monto alto"
2. **Fraud Analysis:** Riesgo ALTO (75/100)
3. **RAG:** Encuentra 5 casos similares de fraude confirmado
4. **Verification:** Aprobado con confianza 85%
5. **Decision:** REQUEST_VERIFICATION
6. **Notifications:**
   - ✉️ Email al equipo de fraude
   - 🔗 Webhook a sistema de tickets
   - 📝 Log para auditoría

**Resultado:**
- Transacción bloqueada temporalmente
- Ticket creado automáticamente
- Usuario contactado para verificación
- **Fraude confirmado** → $15,000 ahorrados

### Caso 2: Múltiples Transacciones Pequeñas

**Contexto:**
- 10 transacciones de $900 en 2 horas
- Todas a diferentes merchants
- Total: $9,000

**Optimización Aplicada:**
- **Primeras 5 transacciones:** Modelo liviano (riesgo bajo)
- **Transacción 6:** Detecta patrón, cambia a modelo completo
- **Cache:** Utiliza análisis previos para contexto
- **Ahorro:** 70% en costos vs analizar todas con modelo completo

**Pipeline Flow:**
1. Análisis individual optimizado
2. Detección de patrón agregado
3. Re-análisis con contexto completo
4. Decision: FLAG_FOR_REVIEW (patrón de "smurfing")

### Caso 3: Transacción Legítima de Alto Valor

**Contexto:**
- Cliente corporativo conocido
- Compra recurrente mensual
- Monto: $50,000

**Optimización:**
- **Cache Hit:** Transacción similar el mes pasado
- **Processing Time:** 0.1s (vs 2.5s normal)
- **Cost:** $0.000 (vs $0.025)

**Pipeline Flow:**
1. **Preprocessing:** Identifica cliente conocido
2. **Fraud Analysis:** Cache hit → resultado instantáneo
3. **Verification:** Saltada (riesgo bajo + cache hit)
4. **Decision:** APPROVE automático
5. **Notifications:** Solo webhook (no email)

---

## Monitoreo y Análisis

### Dashboard de Métricas

**Endpoint:** `GET /monitoring/pipeline`

```json
{
  "global_metrics": {
    "total_pipelines_processed": 1543,
    "successful_pipelines": 1521,
    "failed_pipelines": 22,
    "success_rate_percent": 98.57,
    "average_processing_time_seconds": 1.8,
    "average_stage_times": {
      "preprocessing": 0.12,
      "fraud_analysis": 0.95,
      "rag_enrichment": 0.35,
      "verification": 0.25,
      "notification": 0.13
    },
    "slowest_stage": {
      "stage": "fraud_analysis",
      "average_time": 0.95
    }
  }
}
```

### Análisis de Costos

**Endpoint:** `GET /monitoring/costs`

```json
{
  "cost_optimization": {
    "cache_hit_rate": 0.42,
    "cache_hits": 648,
    "cache_misses": 895,
    "api_calls_saved": 648,
    "tokens_saved": 125000,
    "lightweight_model_uses": 892,
    "full_model_uses": 651,
    "estimated_cost_savings_usd": 12.75
  }
}
```

**Análisis:**
- Cache saving 42% de API calls
- 58% de transacciones usan modelo liviano
- **Total ahorrado:** $12.75 en procesamiento
- **Proyección mensual:** ~$380 de ahorro

---

## Mejores Prácticas

### 1. Configuración Óptima de Cache
```bash
# Para entornos de alto volumen
CACHE_TTL_SECONDS=7200  # 2 horas

# Para entornos de alta precisión
CACHE_TTL_SECONDS=1800  # 30 minutos
```

### 2. Configuración de Notificaciones
```bash
# Producción - todas activas
NOTIFICATIONS_ENABLED=true
SMTP_CONFIGURED=true
WEBHOOK_URL=https://production-system.com/webhooks
SLACK_WEBHOOK_URL=https://hooks.slack.com/...

# Desarrollo - solo logs
NOTIFICATIONS_ENABLED=false
```

### 3. Monitoreo Continuo
- Revisar métricas cada hora
- Alertas si success_rate < 95%
- Investigar si average_time > 3s
- Optimizar si cache_hit_rate < 30%

---

## Conclusión

Este sistema implementa un **pipeline completo, modular y optimizado** que:

✅ Procesa transacciones end-to-end de forma traceable
✅ Reduce costos hasta 70% mediante optimizaciones inteligentes
✅ Ejecuta acciones automatizadas basadas en el riesgo
✅ Proporciona métricas detalladas para monitoreo
✅ Se integra fácilmente con sistemas externos
