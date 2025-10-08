# Logs Directory

This directory contains application logs and external event logs.

## Files:

- `external_events.log`: Structured JSON logs for external system integration
- Application logs are written to stdout/stderr

## Log Format (external_events.log):

```json
{
  "timestamp": "2025-10-08T10:30:00.000Z",
  "pipeline_id": "pipeline_123456",
  "event": "fraud_detection_completed",
  "severity": "high",
  "details": {...},
  "service": "fraud-detection-agent"
}
```

## Integration:

These logs can be ingested by:
- Log aggregation services (Elasticsearch, Splunk)
- Cloud logging (CloudWatch, Stackdriver)
- SIEM systems
- Analytics platforms
