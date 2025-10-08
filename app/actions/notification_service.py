"""
Notification Service - Automated notifications and external integrations.

Features:
- Email notifications (SMTP/Gmail API)
- Webhook integrations
- External logging (file-based, can be extended to cloud services)
- Slack notifications
- Custom integrations
"""
import logging
import json
import smtplib
import aiofiles
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, Any, Optional
from datetime import datetime
import httpx
import os
from pathlib import Path

from app.config import settings

logger = logging.getLogger(__name__)


class NotificationService:
    """
    Service for sending automated notifications and integrating with external systems.
    """
    
    def __init__(self):
        self.smtp_configured = self._check_smtp_config()
        self.webhook_url = os.getenv("WEBHOOK_URL", None)
        self.slack_webhook_url = os.getenv("SLACK_WEBHOOK_URL", None)
        self.external_log_path = Path("logs/external_events.log")
        self.external_log_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Email configuration
        self.smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.smtp_user = os.getenv("SMTP_USER", "")
        self.smtp_password = os.getenv("SMTP_PASSWORD", "")
        self.email_from = os.getenv("EMAIL_FROM", self.smtp_user)
        
        # Notification settings
        self.notification_enabled = os.getenv("NOTIFICATIONS_ENABLED", "true").lower() == "true"
    
    def _check_smtp_config(self) -> bool:
        """Check if SMTP is properly configured."""
        required_vars = ["SMTP_USER", "SMTP_PASSWORD"]
        configured = all(os.getenv(var) for var in required_vars)
        
        if configured:
            logger.info("SMTP notifications configured")
        else:
            logger.warning("SMTP not configured - email notifications will be simulated")
        
        return configured
    
    async def send_email_alert(
        self,
        recipient: str,
        transaction_id: str,
        risk_level: str,
        action: str,
        details: Dict[str, Any]
    ) -> bool:
        """
        Send email alert for high-risk transactions.
        
        Args:
            recipient: Email recipient (user ID, will be converted to email)
            transaction_id: Transaction identifier
            risk_level: Risk level (CRÍTICO, ALTO, etc.)
            action: Action taken (BLOCK, FLAG, etc.)
            details: Additional details
            
        Returns:
            True if email was sent successfully
        """
        if not self.notification_enabled:
            logger.info("Notifications disabled - skipping email")
            return False
        
        try:
            # Convert user ID to email (in production, lookup from user database)
            recipient_email = self._get_user_email(recipient)
            
            # Create email content
            subject = f"[FRAUD ALERT] Transaction {transaction_id} - {risk_level} Risk"
            
            body = self._create_email_body(
                transaction_id=transaction_id,
                risk_level=risk_level,
                action=action,
                details=details
            )
            
            # Send email
            if self.smtp_configured:
                success = await self._send_smtp_email(
                    recipient_email,
                    subject,
                    body
                )
            else:
                # Simulate email sending
                logger.info(f"[SIMULATED EMAIL] To: {recipient_email}")
                logger.info(f"[SIMULATED EMAIL] Subject: {subject}")
                logger.info(f"[SIMULATED EMAIL] Body:\n{body[:200]}...")
                success = True
            
            if success:
                logger.info(f"Email alert sent to {recipient_email} for transaction {transaction_id}")
            
            return success
            
        except Exception as e:
            logger.error(f"Failed to send email alert: {e}", exc_info=True)
            return False
    
    async def _send_smtp_email(
        self,
        recipient: str,
        subject: str,
        body: str
    ) -> bool:
        """Send email via SMTP."""
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = self.email_from
            msg['To'] = recipient
            
            # Add HTML body
            html_part = MIMEText(body, 'html')
            msg.attach(html_part)
            
            # Send email
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)
            
            return True
            
        except Exception as e:
            logger.error(f"SMTP email failed: {e}")
            return False
    
    def _get_user_email(self, user_id: str) -> str:
        """
        Convert user ID to email address.
        In production, this would lookup from user database.
        """
        # For demo purposes, use environment variable or construct email
        demo_email = os.getenv("DEMO_EMAIL", f"{user_id}@example.com")
        return demo_email
    
    def _create_email_body(
        self,
        transaction_id: str,
        risk_level: str,
        action: str,
        details: Dict[str, Any]
    ) -> str:
        """Create formatted email body."""
        
        # Color based on risk level
        risk_colors = {
            "CRÍTICO": "#dc3545",
            "ALTO": "#fd7e14",
            "MEDIO": "#ffc107",
            "BAJO": "#28a745"
        }
        color = risk_colors.get(risk_level, "#6c757d")
        
        recommendations = details.get("recommendations", [])
        confidence = details.get("confidence", 0.5)
        
        html = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; }}
                .header {{ background-color: {color}; color: white; padding: 20px; text-align: center; }}
                .content {{ padding: 20px; }}
                .info-box {{ background-color: #f8f9fa; border-left: 4px solid {color}; padding: 15px; margin: 10px 0; }}
                .footer {{ background-color: #f8f9fa; padding: 10px; text-align: center; font-size: 12px; }}
                .action {{ background-color: {color}; color: white; padding: 10px; border-radius: 5px; font-weight: bold; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>🚨 Fraud Detection Alert</h1>
                <p>Risk Level: {risk_level}</p>
            </div>
            
            <div class="content">
                <h2>Transaction Details</h2>
                <div class="info-box">
                    <p><strong>Transaction ID:</strong> {transaction_id}</p>
                    <p><strong>Risk Level:</strong> {risk_level}</p>
                    <p><strong>Confidence:</strong> {confidence * 100:.1f}%</p>
                    <p><strong>Timestamp:</strong> {datetime.utcnow().isoformat()}</p>
                </div>
                
                <h2>Action Required</h2>
                <div class="action">
                    {action}
                </div>
                
                <h2>Recommendations</h2>
                <ul>
                    {"".join([f"<li>{rec}</li>" for rec in recommendations])}
                </ul>
                
                <h2>Decision Factors</h2>
                <div class="info-box">
                    <pre>{json.dumps(details.get('decision_factors', {}), indent=2)}</pre>
                </div>
            </div>
            
            <div class="footer">
                <p>This is an automated notification from the Fraud Detection System</p>
                <p>Generated at {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC</p>
            </div>
        </body>
        </html>
        """
        
        return html
    
    async def send_webhook(
        self,
        event_type: str,
        pipeline_id: str,
        data: Dict[str, Any]
    ) -> bool:
        """
        Send webhook notification to external system.
        
        Args:
            event_type: Type of event (fraud_analysis_completed, etc.)
            pipeline_id: Pipeline identifier
            data: Event data
            
        Returns:
            True if webhook was sent successfully
        """
        if not self.notification_enabled:
            logger.info("Notifications disabled - skipping webhook")
            return False
        
        try:
            payload = {
                "event_type": event_type,
                "pipeline_id": pipeline_id,
                "timestamp": datetime.utcnow().isoformat(),
                "data": data
            }
            
            if self.webhook_url:
                async with httpx.AsyncClient() as client:
                    response = await client.post(
                        self.webhook_url,
                        json=payload,
                        timeout=10.0
                    )
                    
                    if response.status_code in [200, 201, 202]:
                        logger.info(f"Webhook sent successfully to {self.webhook_url}")
                        return True
                    else:
                        logger.warning(f"Webhook failed with status {response.status_code}")
                        return False
            else:
                # Log webhook payload for debugging
                logger.info(f"[SIMULATED WEBHOOK] {event_type}")
                logger.info(f"[SIMULATED WEBHOOK] Payload: {json.dumps(payload, indent=2)[:300]}...")
                return True
                
        except Exception as e:
            logger.error(f"Failed to send webhook: {e}", exc_info=True)
            return False
    
    async def send_slack_notification(
        self,
        message: str,
        channel: str = "#fraud-alerts",
        severity: str = "normal"
    ) -> bool:
        """
        Send notification to Slack.
        
        Args:
            message: Message to send
            channel: Slack channel
            severity: Severity level (normal, high, critical)
            
        Returns:
            True if notification was sent successfully
        """
        if not self.notification_enabled:
            logger.info("Notifications disabled - skipping Slack")
            return False
        
        try:
            # Emoji based on severity
            emoji_map = {
                "normal": "ℹ️",
                "high": "⚠️",
                "critical": "🚨"
            }
            emoji = emoji_map.get(severity, "📢")
            
            payload = {
                "channel": channel,
                "text": f"{emoji} {message}",
                "username": "Fraud Detection System"
            }
            
            if self.slack_webhook_url:
                async with httpx.AsyncClient() as client:
                    response = await client.post(
                        self.slack_webhook_url,
                        json=payload,
                        timeout=10.0
                    )
                    
                    if response.status_code == 200:
                        logger.info(f"Slack notification sent to {channel}")
                        return True
                    else:
                        logger.warning(f"Slack notification failed with status {response.status_code}")
                        return False
            else:
                logger.info(f"[SIMULATED SLACK] {channel}: {message}")
                return True
                
        except Exception as e:
            logger.error(f"Failed to send Slack notification: {e}", exc_info=True)
            return False
    
    async def log_to_external_system(
        self,
        pipeline_id: str,
        event: str,
        severity: str,
        details: Dict[str, Any]
    ) -> bool:
        """
        Log event to external system.
        
        This can be extended to integrate with:
        - Cloud logging services (CloudWatch, Stackdriver, etc.)
        - SIEM systems
        - Data warehouses
        - Analytics platforms
        
        Args:
            pipeline_id: Pipeline identifier
            event: Event name
            severity: Event severity
            details: Event details
            
        Returns:
            True if logged successfully
        """
        try:
            log_entry = {
                "timestamp": datetime.utcnow().isoformat(),
                "pipeline_id": pipeline_id,
                "event": event,
                "severity": severity,
                "details": details,
                "service": "fraud-detection-agent"
            }
            
            # Write to local log file (can be replaced with cloud service)
            async with aiofiles.open(self.external_log_path, 'a') as f:
                await f.write(json.dumps(log_entry) + "\n")
            
            logger.info(f"Event logged to external system: {event} (severity: {severity})")
            
            # Optionally send to cloud logging service
            # await self._send_to_cloud_logging(log_entry)
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to log to external system: {e}", exc_info=True)
            return False
    
    async def send_batch_notifications(
        self,
        events: list
    ) -> Dict[str, int]:
        """
        Send multiple notifications in batch.
        
        Args:
            events: List of notification events
            
        Returns:
            Dictionary with success/failure counts
        """
        results = {
            "total": len(events),
            "successful": 0,
            "failed": 0
        }
        
        for event in events:
            try:
                event_type = event.get("type")
                
                if event_type == "email":
                    success = await self.send_email_alert(**event.get("params", {}))
                elif event_type == "webhook":
                    success = await self.send_webhook(**event.get("params", {}))
                elif event_type == "slack":
                    success = await self.send_slack_notification(**event.get("params", {}))
                else:
                    logger.warning(f"Unknown event type: {event_type}")
                    success = False
                
                if success:
                    results["successful"] += 1
                else:
                    results["failed"] += 1
                    
            except Exception as e:
                logger.error(f"Batch notification failed for event: {e}")
                results["failed"] += 1
        
        logger.info(f"Batch notifications completed: {results}")
        return results
    
    def get_notification_stats(self) -> Dict[str, Any]:
        """Get notification statistics."""
        # In production, this would query from a database
        # For now, return basic info
        return {
            "smtp_configured": self.smtp_configured,
            "webhook_configured": self.webhook_url is not None,
            "slack_configured": self.slack_webhook_url is not None,
            "notifications_enabled": self.notification_enabled,
            "external_log_path": str(self.external_log_path)
        }


# Global notification service instance
notification_service = NotificationService()
