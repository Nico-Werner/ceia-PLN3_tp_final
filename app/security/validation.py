"""
Input validation and security measures.
"""
import logging
import re
from typing import Dict, Any, List, Optional, Union
from datetime import datetime
from pydantic import BaseModel, validator, Field
from fastapi import HTTPException, status
import html
import json

logger = logging.getLogger(__name__)

class TransactionData(BaseModel):
    """Validated transaction data model."""
    id: str = Field(..., min_length=1, max_length=100)
    amount: float = Field(..., gt=0, le=1000000)  # Max $1M
    merchant: str = Field(..., min_length=1, max_length=200)
    location: str = Field(..., min_length=1, max_length=200)
    time: str = Field(..., pattern=r'^([0-1]?[0-9]|2[0-3]):[0-5][0-9]$')  # HH:MM format
    user_id: str = Field(..., min_length=1, max_length=100)
    user_behavior: str = Field(..., min_length=1, max_length=500)
    
    @validator('id')
    def validate_id(cls, v):
        """Validate transaction ID format."""
        if not re.match(r'^[A-Za-z0-9_-]+$', v):
            raise ValueError('Transaction ID must contain only alphanumeric characters, hyphens, and underscores')
        return v
    
    @validator('merchant')
    def validate_merchant(cls, v):
        """Validate merchant name."""
        # Remove potentially dangerous characters
        v = html.escape(v)
        if len(v.strip()) == 0:
            raise ValueError('Merchant name cannot be empty')
        return v.strip()
    
    @validator('location')
    def validate_location(cls, v):
        """Validate location."""
        v = html.escape(v)
        if len(v.strip()) == 0:
            raise ValueError('Location cannot be empty')
        return v.strip()
    
    @validator('user_behavior')
    def validate_user_behavior(cls, v):
        """Validate user behavior description."""
        v = html.escape(v)
        if len(v.strip()) == 0:
            raise ValueError('User behavior cannot be empty')
        return v.strip()

class AnalysisRequest(BaseModel):
    """Validated analysis request model."""
    transaction_data: TransactionData
    include_vision_analysis: bool = False
    image_path: Optional[str] = None
    
    @validator('image_path')
    def validate_image_path(cls, v, values):
        """Validate image path if provided."""
        if values.get('include_vision_analysis') and not v:
            raise ValueError('Image path is required when vision analysis is enabled')
        
        if v:
            # Check file extension
            allowed_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff']
            if not any(v.lower().endswith(ext) for ext in allowed_extensions):
                raise ValueError('Image must be in JPG, PNG, BMP, or TIFF format')
            
            # Check for path traversal attacks
            if '..' in v or v.startswith('/'):
                raise ValueError('Invalid image path')
        
        return v

class VerificationRequest(BaseModel):
    """Validated verification request model."""
    analysis_data: Dict[str, Any]
    additional_context: Optional[str] = None
    
    @validator('analysis_data')
    def validate_analysis_data(cls, v):
        """Validate analysis data structure."""
        required_fields = ['transaction_id', 'analysis', 'risk_level']
        for field in required_fields:
            if field not in v:
                raise ValueError(f'Missing required field: {field}')
        
        # Validate risk level
        valid_risk_levels = ['BAJO', 'MEDIO', 'ALTO', 'CRÍTICO']
        if v['risk_level'] not in valid_risk_levels:
            raise ValueError(f'Invalid risk level. Must be one of: {valid_risk_levels}')
        
        return v
    
    @validator('additional_context')
    def validate_additional_context(cls, v):
        """Validate additional context."""
        if v:
            v = html.escape(v)
            if len(v.strip()) == 0:
                raise ValueError('Additional context cannot be empty')
        return v

class DocumentUploadRequest(BaseModel):
    """Validated document upload request model."""
    document_type: str = Field(..., pattern=r'^(fraud_pattern|regulation|document)$')
    documents: List[str] = Field(..., min_items=1, max_items=100)
    
    @validator('documents')
    def validate_documents(cls, v):
        """Validate document content."""
        if not v:
            raise ValueError('At least one document is required')
        
        for i, doc in enumerate(v):
            if len(doc.strip()) == 0:
                raise ValueError(f'Document {i+1} cannot be empty')
            
            if len(doc) > 10000:  # Max 10KB per document
                raise ValueError(f'Document {i+1} is too long (max 10KB)')
            
            # Check for potentially malicious content
            if any(pattern in doc.lower() for pattern in ['<script', 'javascript:', 'onload=']):
                raise ValueError(f'Document {i+1} contains potentially malicious content')
        
        return v

class SecurityValidator:
    """Security validation utilities."""
    
    @staticmethod
    def sanitize_input(text: str) -> str:
        """Sanitize user input to prevent XSS attacks."""
        if not isinstance(text, str):
            return str(text)
        
        # HTML escape
        text = html.escape(text)
        
        # Remove null bytes
        text = text.replace('\x00', '')
        
        # Remove control characters except newlines and tabs
        text = ''.join(char for char in text if ord(char) >= 32 or char in '\n\t')
        
        return text.strip()
    
    @staticmethod
    def validate_json_input(data: Union[str, Dict, List]) -> Union[Dict, List]:
        """Validate and parse JSON input safely."""
        if isinstance(data, str):
            try:
                parsed = json.loads(data)
            except json.JSONDecodeError as e:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid JSON format: {str(e)}"
                )
        else:
            parsed = data
        
        # Check for circular references
        try:
            json.dumps(parsed)
        except (TypeError, ValueError) as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid data structure: {str(e)}"
            )
        
        return parsed
    
    @staticmethod
    def validate_file_path(file_path: str) -> str:
        """Validate file path to prevent directory traversal attacks."""
        if not file_path:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File path cannot be empty"
            )
        
        # Normalize path
        normalized_path = file_path.replace('\\', '/')
        
        # Check for directory traversal
        if '..' in normalized_path or normalized_path.startswith('/'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid file path"
            )
        
        # Check for suspicious patterns
        suspicious_patterns = [
            '/etc/', '/proc/', '/sys/', '/dev/',
            'C:\\', 'D:\\', 'E:\\',
            'cmd.exe', 'powershell', 'bash'
        ]
        
        for pattern in suspicious_patterns:
            if pattern.lower() in normalized_path.lower():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Suspicious file path detected"
                )
        
        return normalized_path
    
    @staticmethod
    def validate_amount(amount: Union[str, int, float]) -> float:
        """Validate transaction amount."""
        try:
            amount_float = float(amount)
        except (ValueError, TypeError):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid amount format"
            )
        
        if amount_float < 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Amount cannot be negative"
            )
        
        if amount_float > 1000000:  # Max $1M
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Amount exceeds maximum limit"
            )
        
        return amount_float
    
    @staticmethod
    def validate_time_format(time_str: str) -> str:
        """Validate time format (HH:MM)."""
        if not re.match(r'^([0-1]?[0-9]|2[0-3]):[0-5][0-9]$', time_str):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid time format. Use HH:MM"
            )
        
        return time_str
    
    @staticmethod
    def check_rate_limit(user_id: str, action: str, limit: int = 100) -> bool:
        """Check if user has exceeded rate limit for an action."""
        # This is a simplified rate limiting implementation
        # In production, use Redis or similar for distributed rate limiting
        
        # Mock implementation - in real scenario, check against stored counters
        # with time windows (e.g., requests per minute/hour)
        
        # For now, always return True (no rate limiting)
        # In production, implement proper rate limiting logic
        return True
    
    @staticmethod
    def audit_log(action: str, user_id: str, details: Dict[str, Any] = None):
        """Log security-relevant actions for auditing."""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "action": action,
            "user_id": user_id,
            "details": details or {}
        }
        
        logger.info(f"SECURITY_AUDIT: {json.dumps(log_entry)}")
        
        # In production, send to centralized logging system
        # and potentially trigger alerts for suspicious activities

# Global validator instance
security_validator = SecurityValidator()
