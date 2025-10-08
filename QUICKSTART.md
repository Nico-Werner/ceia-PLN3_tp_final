# 🚀 Guía Rápida de Inicio

## Configuración en 5 Minutos

### 1. Clonar y preparar entorno
```bash
cd ceia-PLN3_tp_final
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configurar variables de entorno
```bash
cp env_example.txt .env
```

Editar `.env` con tus claves:
```bash
GROQ_API_KEY=tu_clave_groq
OPENAI_API_KEY=tu_clave_openai
PINECONE_API_KEY=tu_clave_pinecone
PINECONE_ENVIRONMENT=tu_entorno
SECRET_KEY=genera_una_clave_secreta_aqui
```

### 3. Iniciar servidor
```bash
python start.py
```

### 4. Probar el sistema
```bash
# En otra terminal
python scripts/test_pipeline.py
```

---

## 🎯 Endpoints Principales

### Procesar Transacción (Pipeline Completo)
```bash
curl -X POST "http://localhost:8000/pipeline/process-transaction" \
  -H "Authorization: Bearer YOUR_TOKEN" \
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

### Ver Métricas de Costos
```bash
curl "http://localhost:8000/monitoring/costs" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Ver Métricas del Pipeline
```bash
curl "http://localhost:8000/monitoring/pipeline" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Test de Notificación
```bash
curl -X POST "http://localhost:8000/notifications/test?notification_type=email" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

---

## 🔑 Obtener Token de Autenticación

```bash
curl -X POST "http://localhost:8000/auth/login?username=admin&password=secret"
```

Response:
```json
{
  "access_token": "eyJ...",
  "token_type": "bearer"
}
```

Usar el `access_token` en el header `Authorization: Bearer {token}`

---

## 📊 Características Implementadas

### ✅ Pipeline Modular Completo
- 7 etapas de procesamiento
- Monitoreo en tiempo real
- Trazabilidad completa

### ✅ Optimización de Costos
- Selección dinámica de modelo (ahorro ~90%)
- Sistema de caché (ahorro 100% en hits)
- Optimización de contexto (ahorro 50-70%)
- Métricas en tiempo real

### ✅ Acciones Automatizadas
- 📧 Email (SMTP/Gmail)
- 🔗 Webhooks
- 💬 Slack
- 📝 Logging externo

---

## 🔧 Configuración Opcional de Notificaciones

### Email (Gmail)
```bash
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=tu_email@gmail.com
SMTP_PASSWORD=tu_app_password  # Crear en Google Account
```

### Webhook
```bash
WEBHOOK_URL=https://tu-sistema.com/webhooks
```

### Slack
```bash
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/WEBHOOK
```

---

## 📚 Documentación Completa

- **PIPELINE_README.md** - Guía completa del sistema
- **EXAMPLES.md** - Ejemplos detallados y casos de uso
- **IMPLEMENTATION_SUMMARY.md** - Resumen de implementación
- **API Docs** - http://localhost:8000/docs (Swagger UI)

---

## 🆘 Solución de Problemas

### Error: "Application not initialized"
→ Verificar que las API keys estén configuradas correctamente en `.env`

### Error: "Authentication failed"
→ Usar credenciales por defecto: `admin` / `secret`

### Notificaciones no se envían
→ Verificar `NOTIFICATIONS_ENABLED=true` en `.env`

### Cache no funciona
→ Verificar `ENABLE_CACHE=true` en `.env`

---

## 📈 Próximos Pasos

1. ✅ Revisar logs en `logs/external_events.log`
2. ✅ Explorar endpoints en http://localhost:8000/docs
3. ✅ Configurar notificaciones con tus credenciales
4. ✅ Ejecutar test_pipeline.py para ver el sistema en acción
5. ✅ Revisar métricas de optimización de costos

---

**¡Sistema listo para usar! 🎉**

Para más detalles, consulta PIPELINE_README.md
