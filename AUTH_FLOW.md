# 🔐 Flujo de Autenticación - Guía Visual

## Resumen Ejecutivo

**SÍ, necesitas autenticarte primero y luego usar el token en todos los requests.**

---

## 📊 Diagrama de Flujo

```
┌─────────────────────────────────────────────────────────────┐
│                   FLUJO DE USO DE LA API                     │
└─────────────────────────────────────────────────────────────┘

PASO 1: AUTENTICACIÓN
──────────────────────
POST /auth/login
    ↓
┌──────────────────────┐
│ username: admin      │
│ password: secret     │
└──────────────────────┘
    ↓
┌──────────────────────────────────────────┐
│ Response:                                 │
│ {                                        │
│   "access_token": "eyJhbGc...",         │
│   "token_type": "bearer"                │
│ }                                        │
└──────────────────────────────────────────┘
    ↓
📋 GUARDAR TOKEN
──────────────────────
token = "eyJhbGc..."


PASO 2: USAR TOKEN EN REQUESTS
────────────────────────────────
┌─────────────────────────────────────────┐
│ Header de TODOS los requests:           │
│                                         │
│ Authorization: Bearer eyJhbGc...       │
└─────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────┐
│ Ahora puedes acceder a:                 │
│                                         │
│ ✅ POST /pipeline/process-transaction   │
│ ✅ GET  /monitoring/costs               │
│ ✅ GET  /monitoring/pipeline            │
│ ✅ GET  /system/info                    │
│ ✅ POST /notifications/test             │
│ ✅ ... todos los demás endpoints        │
└─────────────────────────────────────────┘
```

---

## 🔄 Flujo Detallado

### 1️⃣ Login (Sin Token)

```http
POST /auth/login?username=admin&password=secret
```

**Sin headers especiales necesarios**

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### 2️⃣ Cualquier Otro Endpoint (Con Token)

```http
POST /pipeline/process-transaction
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json

{
  "transaction_data": {...}
}
```

**✅ IMPORTANTE:** El header `Authorization` es OBLIGATORIO

---

## 💻 Ejemplos Prácticos

### Usando cURL (Terminal)

```bash
# 1. Login y guardar token
TOKEN=$(curl -s -X POST "http://localhost:8000/auth/login?username=admin&password=secret" | jq -r '.access_token')

# 2. Verificar que tenemos el token
echo $TOKEN

# 3. Usar el token
curl -X POST "http://localhost:8000/pipeline/process-transaction" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_data": {
      "id": "TXN-001",
      "amount": 15000,
      "merchant": "Test Store",
      "location": "International",
      "timestamp": "2025-10-08T10:30:00Z",
      "user_behavior": "normal"
    },
    "include_vision_analysis": false
  }'
```

### Usando Postman

#### Setup Inicial (Solo una vez):

1. **Crear Environment:**
   - Nombre: `Fraud Detection Local`
   - Variable: `auth_token`
   - Valor: (dejar vacío por ahora)

2. **Request de Login:**
   ```
   POST http://localhost:8000/auth/login?username=admin&password=secret
   ```
   
   **En tab "Tests"** agregar script para auto-guardar token:
   ```javascript
   var jsonData = pm.response.json();
   pm.environment.set("auth_token", jsonData.access_token);
   ```

3. **Configurar Collection:**
   - Click derecho en Collection → Edit
   - Tab "Authorization"
   - Type: Bearer Token
   - Token: `{{auth_token}}`

#### Uso Normal:

1. Ejecutar request de Login
   → Token se guarda automáticamente

2. Todos los demás requests heredan el token
   → No necesitas configurarlo en cada request

### Usando JavaScript/Fetch

```javascript
// 1. Login
const loginResponse = await fetch('http://localhost:8000/auth/login?username=admin&password=secret', {
  method: 'POST'
});

const { access_token } = await loginResponse.json();

// 2. Guardar token
const token = access_token;

// 3. Usar en otros requests
const pipelineResponse = await fetch('http://localhost:8000/pipeline/process-transaction', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${token}`,
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    transaction_data: {
      id: "TXN-001",
      amount: 15000,
      merchant: "Test Store",
      location: "International",
      timestamp: "2025-10-08T10:30:00Z",
      user_behavior: "normal"
    },
    include_vision_analysis: false
  })
});

const result = await pipelineResponse.json();
console.log(result);
```

### Usando Python Requests

```python
import requests

# 1. Login
login_response = requests.post(
    "http://localhost:8000/auth/login",
    params={"username": "admin", "password": "secret"}
)

token = login_response.json()["access_token"]

# 2. Usar token en headers
headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json"
}

# 3. Request con autenticación
pipeline_response = requests.post(
    "http://localhost:8000/pipeline/process-transaction",
    headers=headers,
    json={
        "transaction_data": {
            "id": "TXN-001",
            "amount": 15000,
            "merchant": "Test Store",
            "location": "International",
            "timestamp": "2025-10-08T10:30:00Z",
            "user_behavior": "normal"
        },
        "include_vision_analysis": False
    }
)

result = pipeline_response.json()
print(result)
```

---

## ⏰ Expiración del Token

### El token expira después de 30 minutos

**Síntomas de token expirado:**
```json
{
  "detail": "Could not validate credentials"
}
```

**Solución:**
```bash
# Simplemente hacer login de nuevo
curl -X POST "http://localhost:8000/auth/login?username=admin&password=secret"
```

---

## 🔑 Credenciales por Defecto

### Usuarios Disponibles:

| Username | Password    | Rol       | Descripción                    |
|----------|-------------|-----------|--------------------------------|
| admin    | secret      | admin     | Acceso completo al sistema     |
| analyst  | analyst123  | analyst   | Solo análisis de transacciones |
| verifier | verify123   | verifier  | Solo verificación de análisis  |

**Recomendación:** Usar `admin` / `secret` para probar todas las funcionalidades.

---

## 🚫 Endpoints que NO Requieren Token

Solo estos endpoints son públicos:

- ✅ `GET /` - Información de la API
- ✅ `GET /health` - Health check
- ✅ `POST /auth/login` - Login
- ✅ `GET /docs` - Documentación Swagger
- ✅ `GET /openapi.json` - Esquema OpenAPI

**Todos los demás requieren autenticación.**

---

## 🛠️ Troubleshooting

### Error: "Could not validate credentials"
**Causa:** Token inválido o expirado
**Solución:** Hacer login nuevamente

### Error: "Unauthorized" o Status 401
**Causa:** Falta el header Authorization
**Solución:** Agregar `Authorization: Bearer {token}`

### Error: "Application not initialized"
**Causa:** Sistema no configurado correctamente
**Solución:** 
1. Verificar `.env` tiene todas las API keys
2. Revisar logs del servidor
3. Llamar a `/health` para ver estado

### Token muy largo / No funciona
**Causa:** Token copiado incorrectamente
**Solución:** Asegurarse de copiar el token completo (empieza con "eyJ...")

---

## 📝 Checklist de Autenticación

Antes de usar la API:

- [ ] Servidor corriendo en `http://localhost:8000`
- [ ] Archivo `.env` configurado con API keys
- [ ] Hacer POST a `/auth/login`
- [ ] Guardar el `access_token`
- [ ] Incluir header `Authorization: Bearer {token}` en TODOS los requests
- [ ] Si token expira, hacer login de nuevo

---

## 🎯 Flujo Recomendado para Pruebas

### Opción A: Script Automatizado (Más Fácil)
```bash
python scripts/test_pipeline.py
```
✅ Maneja autenticación automáticamente
✅ Prueba todos los endpoints
✅ Muestra resultados formateados

### Opción B: Swagger UI (Visual)
1. Ir a `http://localhost:8000/docs`
2. Login en `/auth/login` endpoint
3. Copiar token
4. Click "Authorize" 🔓
5. Pegar token
6. Probar endpoints

### Opción C: Postman (Completo)
1. Importar collection de [POSTMAN_GUIDE.md](POSTMAN_GUIDE.md)
2. Ejecutar request de Login
3. Token se guarda automáticamente
4. Usar cualquier endpoint

---

## ✨ Resumen

1. **Login primero** → `POST /auth/login`
2. **Guardar token** → `access_token` del response
3. **Usar en header** → `Authorization: Bearer {token}`
4. **Renovar si expira** → Hacer login de nuevo cada 30 min

**¡Así de simple!** 🎉
