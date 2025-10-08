# 🚀 Guía de Uso con Postman (o cualquier cliente HTTP)

## Flujo de Autenticación y Uso

### 📋 Resumen del Flujo

```
1. POST /auth/login          → Obtener token de acceso
2. Usar token en header      → Authorization: Bearer {token}
3. Llamar a otros endpoints  → Con el token en cada request
```

---

## 🔐 Paso 1: Autenticación

### Endpoint de Login

```
POST http://localhost:8000/auth/login
```

**Parámetros de Query:**
- `username`: admin
- `password`: secret

### En Postman:

1. **Método:** POST
2. **URL:** `http://localhost:8000/auth/login?username=admin&password=secret`
3. **Headers:** (ninguno necesario)
4. **Body:** (vacío)

### Con cURL:

```bash
curl -X POST "http://localhost:8000/auth/login?username=admin&password=secret"
```

### Response Esperado:

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhZG1pbiIsImV4cCI6MTcyODM4NjQwMH0.signature_here",
  "token_type": "bearer"
}
```

**⚠️ IMPORTANTE:** Copia el valor de `access_token`, lo necesitarás para todos los demás endpoints.

---

## 🔑 Paso 2: Configurar Autorización en Postman

### Opción A: Por Request Individual

1. En la pestaña **Authorization**
2. Type: **Bearer Token**
3. Token: Pega el `access_token` que obtuviste

### Opción B: Variable de Entorno (Recomendado)

1. Click en el ícono del ojo (👁️) en la esquina superior derecha
2. Click "Add" para crear un nuevo entorno
3. Nombre: `Fraud Detection - Local`
4. Agregar variable:
   - **Variable:** `auth_token`
   - **Initial Value:** (pegar el token)
   - **Current Value:** (pegar el token)
5. Guardar

Luego en cada request:
- Authorization Type: **Bearer Token**
- Token: `{{auth_token}}`

### Opción C: Collection-Level Auth (Más Eficiente)

1. Crear una Collection llamada "Fraud Detection API"
2. Click derecho en la Collection → Edit
3. Tab **Authorization**
4. Type: **Bearer Token**
5. Token: `{{auth_token}}`
6. Todos los requests en la collection heredarán esta configuración

---

## 📝 Paso 3: Usar los Endpoints

### A. Health Check (No requiere autenticación)

```
GET http://localhost:8000/health
```

**Headers:** (ninguno)

**Response:**
```json
{
  "status": "healthy",
  "components": {
    "llm_service": "available",
    "pinecone": "connected",
    "rag_service": "ready"
  }
}
```

---

### B. Procesar Transacción - Pipeline Completo ⭐

```
POST http://localhost:8000/pipeline/process-transaction
```

**Headers:**
```
Authorization: Bearer {{auth_token}}
Content-Type: application/json
```

**Body (JSON):**
```json
{
  "transaction_data": {
    "id": "TXN-2025-001",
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

**cURL:**
```bash
curl -X POST "http://localhost:8000/pipeline/process-transaction" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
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

---

### C. Ver Métricas de Costos

```
GET http://localhost:8000/monitoring/costs
```

**Headers:**
```
Authorization: Bearer {{auth_token}}
```

**Response:**
```json
{
  "cost_optimization": {
    "cache_hit_rate": 0.42,
    "api_calls_saved": 15,
    "tokens_saved": 12500,
    "lightweight_model_uses": 20,
    "full_model_uses": 23,
    "estimated_cost_savings_usd": 0.125
  },
  "timestamp": "2025-10-08T10:30:00Z"
}
```

---

### D. Ver Métricas del Pipeline

```
GET http://localhost:8000/monitoring/pipeline
```

**Headers:**
```
Authorization: Bearer {{auth_token}}
```

---

### E. Test de Notificaciones

```
POST http://localhost:8000/notifications/test?notification_type=email
```

**Headers:**
```
Authorization: Bearer {{auth_token}}
```

**Tipos disponibles:**
- `email`
- `webhook`
- `slack`

---

## 📦 Colección de Postman Pre-configurada

### Importar esta Collection en Postman:

1. Copia el JSON completo de abajo
2. En Postman: **Import** → **Raw text** → Pega el JSON
3. Click **Import**

```json
{
  "info": {
    "name": "Fraud Detection API - Complete Pipeline",
    "description": "Sistema de detección de fraudes con pipeline modular, optimización de costos y notificaciones automatizadas",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
  },
  "auth": {
    "type": "bearer",
    "bearer": [
      {
        "key": "token",
        "value": "{{auth_token}}",
        "type": "string"
      }
    ]
  },
  "item": [
    {
      "name": "1. Authentication",
      "item": [
        {
          "name": "Login",
          "event": [
            {
              "listen": "test",
              "script": {
                "exec": [
                  "var jsonData = pm.response.json();",
                  "pm.environment.set(\"auth_token\", jsonData.access_token);"
                ],
                "type": "text/javascript"
              }
            }
          ],
          "request": {
            "auth": {
              "type": "noauth"
            },
            "method": "POST",
            "header": [],
            "url": {
              "raw": "http://localhost:8000/auth/login?username=admin&password=secret",
              "protocol": "http",
              "host": ["localhost"],
              "port": "8000",
              "path": ["auth", "login"],
              "query": [
                {
                  "key": "username",
                  "value": "admin"
                },
                {
                  "key": "password",
                  "value": "secret"
                }
              ]
            }
          }
        },
        {
          "name": "Get Current User",
          "request": {
            "method": "GET",
            "header": [],
            "url": "http://localhost:8000/auth/me"
          }
        }
      ]
    },
    {
      "name": "2. Pipeline Processing",
      "item": [
        {
          "name": "Process Transaction - Low Risk",
          "request": {
            "method": "POST",
            "header": [
              {
                "key": "Content-Type",
                "value": "application/json"
              }
            ],
            "body": {
              "mode": "raw",
              "raw": "{\n  \"transaction_data\": {\n    \"id\": \"TXN-LOW-001\",\n    \"amount\": 500,\n    \"merchant\": \"Local Grocery Store\",\n    \"location\": \"Domestic - New York\",\n    \"timestamp\": \"2025-10-08T10:30:00Z\",\n    \"user_behavior\": \"normal\"\n  },\n  \"include_vision_analysis\": false\n}"
            },
            "url": "http://localhost:8000/pipeline/process-transaction"
          }
        },
        {
          "name": "Process Transaction - High Risk",
          "request": {
            "method": "POST",
            "header": [
              {
                "key": "Content-Type",
                "value": "application/json"
              }
            ],
            "body": {
              "mode": "raw",
              "raw": "{\n  \"transaction_data\": {\n    \"id\": \"TXN-HIGH-001\",\n    \"amount\": 15000,\n    \"merchant\": \"Unknown Merchant\",\n    \"location\": \"International - Nigeria\",\n    \"timestamp\": \"2025-10-08T10:30:00Z\",\n    \"user_behavior\": \"first_time_international\",\n    \"metadata\": {\n      \"device\": \"mobile\",\n      \"suspicious_ip\": true\n    }\n  },\n  \"include_vision_analysis\": false\n}"
            },
            "url": "http://localhost:8000/pipeline/process-transaction"
          }
        },
        {
          "name": "Get Pipeline Status",
          "request": {
            "method": "GET",
            "header": [],
            "url": "http://localhost:8000/pipeline/status/{{pipeline_id}}"
          }
        },
        {
          "name": "Get Pipeline Metrics",
          "request": {
            "method": "GET",
            "header": [],
            "url": "http://localhost:8000/pipeline/metrics"
          }
        }
      ]
    },
    {
      "name": "3. Monitoring & Costs",
      "item": [
        {
          "name": "Get Cost Metrics",
          "request": {
            "method": "GET",
            "header": [],
            "url": "http://localhost:8000/monitoring/costs"
          }
        },
        {
          "name": "Get Pipeline Monitoring",
          "request": {
            "method": "GET",
            "header": [],
            "url": "http://localhost:8000/monitoring/pipeline"
          }
        },
        {
          "name": "Get Active Pipelines",
          "request": {
            "method": "GET",
            "header": [],
            "url": "http://localhost:8000/monitoring/active-pipelines"
          }
        },
        {
          "name": "Reset Metrics",
          "request": {
            "method": "POST",
            "header": [],
            "url": "http://localhost:8000/monitoring/reset"
          }
        }
      ]
    },
    {
      "name": "4. Notifications",
      "item": [
        {
          "name": "Get Notification Stats",
          "request": {
            "method": "GET",
            "header": [],
            "url": "http://localhost:8000/notifications/stats"
          }
        },
        {
          "name": "Test Email Notification",
          "request": {
            "method": "POST",
            "header": [],
            "url": {
              "raw": "http://localhost:8000/notifications/test?notification_type=email",
              "protocol": "http",
              "host": ["localhost"],
              "port": "8000",
              "path": ["notifications", "test"],
              "query": [
                {
                  "key": "notification_type",
                  "value": "email"
                }
              ]
            }
          }
        },
        {
          "name": "Test Webhook Notification",
          "request": {
            "method": "POST",
            "header": [],
            "url": {
              "raw": "http://localhost:8000/notifications/test?notification_type=webhook",
              "protocol": "http",
              "host": ["localhost"],
              "port": "8000",
              "path": ["notifications", "test"],
              "query": [
                {
                  "key": "notification_type",
                  "value": "webhook"
                }
              ]
            }
          }
        }
      ]
    },
    {
      "name": "5. System Info",
      "item": [
        {
          "name": "Health Check",
          "request": {
            "auth": {
              "type": "noauth"
            },
            "method": "GET",
            "header": [],
            "url": "http://localhost:8000/health"
          }
        },
        {
          "name": "System Info",
          "request": {
            "method": "GET",
            "header": [],
            "url": "http://localhost:8000/system/info"
          }
        },
        {
          "name": "Test LLM Connection",
          "request": {
            "method": "GET",
            "header": [],
            "url": "http://localhost:8000/system/test-llm"
          }
        }
      ]
    }
  ],
  "variable": [
    {
      "key": "base_url",
      "value": "http://localhost:8000",
      "type": "string"
    }
  ]
}
```

---

## 🎯 Flujo de Trabajo Recomendado

### Secuencia Típica de Uso:

1. **Autenticación**
   ```
   POST /auth/login
   → Guardar token en variable de entorno
   ```

2. **Verificar Health**
   ```
   GET /health
   → Confirmar que el sistema está listo
   ```

3. **Procesar Transacción**
   ```
   POST /pipeline/process-transaction
   → Analizar una transacción
   ```

4. **Revisar Métricas**
   ```
   GET /monitoring/costs
   GET /monitoring/pipeline
   → Ver optimización de costos y rendimiento
   ```

5. **Test de Notificaciones** (opcional)
   ```
   POST /notifications/test?notification_type=email
   → Verificar configuración de notificaciones
   ```

---

## 🔄 Renovación de Token

### El token expira después de 30 minutos (configurable)

**Cuando el token expire, recibirás:**
```json
{
  "detail": "Could not validate credentials"
}
```

**Solución:** Simplemente vuelve a hacer login:
```
POST /auth/login?username=admin&password=secret
```

---

## 📱 Alternativas a Postman

### 1. **cURL** (Terminal)
```bash
# Login
TOKEN=$(curl -s -X POST "http://localhost:8000/auth/login?username=admin&password=secret" | jq -r '.access_token')

# Usar token
curl -X POST "http://localhost:8000/pipeline/process-transaction" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"transaction_data": {...}}'
```

### 2. **HTTPie** (Más amigable que cURL)
```bash
# Login
http POST localhost:8000/auth/login username==admin password==secret

# Usar token
http POST localhost:8000/pipeline/process-transaction \
  Authorization:"Bearer TOKEN_HERE" \
  transaction_data:='{"id":"TXN-001",...}'
```

### 3. **Insomnia** (Similar a Postman)
- Importar como cURL o OpenAPI
- Usar Bearer Token authentication

### 4. **ThunderClient** (VS Code Extension)
- Extension de VS Code
- Más ligero que Postman
- Misma configuración de Bearer Token

### 5. **Swagger UI** (Built-in)
```
http://localhost:8000/docs
```
- Click en "Authorize" 🔓
- Pegar el token
- Usar la interfaz interactiva

---

## 🐛 Troubleshooting

### Error: "Could not validate credentials"
**Causa:** Token expirado o inválido
**Solución:** Hacer login nuevamente

### Error: "Application not initialized"
**Causa:** Sistema no está listo
**Solución:** 
1. Verificar `.env` está configurado
2. Verificar logs del servidor
3. Llamar a `/health` para ver el estado

### Error: "Unauthorized"
**Causa:** Token no incluido en request
**Solución:** Agregar header `Authorization: Bearer {token}`

### Error de CORS
**Causa:** Llamada desde navegador con origen diferente
**Solución:** El servidor ya tiene CORS configurado para `*`

---

## 📊 Variables de Entorno Sugeridas para Postman

```json
{
  "fraud-detection-local": {
    "base_url": "http://localhost:8000",
    "auth_token": "",
    "username": "admin",
    "password": "secret",
    "test_transaction_id": "TXN-TEST-001"
  },
  "fraud-detection-production": {
    "base_url": "https://api.production.com",
    "auth_token": "",
    "username": "admin",
    "password": "production_password"
  }
}
```

---

## 🚀 Script de Tests Automatizado

Alternativamente, puedes usar el script Python incluido:

```bash
python scripts/test_pipeline.py
```

Este script:
- ✅ Se autentica automáticamente
- ✅ Prueba múltiples escenarios
- ✅ Muestra métricas en consola
- ✅ No requiere Postman

---

## 📝 Resumen

**SÍ, el flujo correcto es:**

1. ✅ Autenticarte con `/auth/login`
2. ✅ Obtener el `access_token`
3. ✅ Incluir el token en el header `Authorization: Bearer {token}` en TODOS los demás requests
4. ✅ Usar cualquier cliente HTTP (Postman, cURL, Insomnia, etc.)

**El token es JWT y expira en 30 minutos**, así que deberás renovarlo cuando sea necesario.

¡Ahora puedes usar la API completa! 🎉
