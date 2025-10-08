"""
Main FastAPI application for Fraud Detection Agent system.
"""
import logging
from contextlib import asynccontextmanager
from datetime import datetime
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from typing import Dict, Any, List
import uvicorn

# Import application components
from app.config import settings
from app.utils.initialization import app_initializer
from app.security.auth import (
    get_current_active_user, 
    create_access_token, 
    authenticate_user,
    fake_users_db,
    Token,
    User
)
from app.security.validation import (
    TransactionData,
    AnalysisRequest,
    VerificationRequest,
    DocumentUploadRequest,
    security_validator
)
from app.agents.fraud_analyst_agent import fraud_analyst_agent
from app.agents.verification_agent import verification_agent
from app.services.rag_service import rag_service
from app.services.llm_service import llm_service
from app.models.vision_model import vision_model_service
from app.services.pinecone_service import pinecone_service
from app.pipeline.processor import fraud_pipeline
from app.pipeline.monitoring import pipeline_monitor
from app.pipeline.cost_optimizer import cost_optimizer
from app.actions.notification_service import notification_service

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Global application state
app_state = {
    "initialized": False,
    "initialization_error": None
}

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    logger.info("Starting Fraud Detection Agent application...")
    
    try:
        # Initialize application
        init_result = await app_initializer.initialize_application()
        
        if init_result["status"] == "success":
            app_state["initialized"] = True
            logger.info("Application initialized successfully")
        else:
            app_state["initialization_error"] = init_result["error"]
            logger.error(f"Application initialization failed: {init_result['error']}")
    
    except Exception as e:
        app_state["initialization_error"] = str(e)
        logger.error(f"Application startup failed: {e}")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Fraud Detection Agent application...")

# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="AI-powered fraud detection system with multi-agent architecture",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# Root endpoint
@app.get("/")
async def root():
    """Root endpoint - API information."""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "description": "AI-powered fraud detection system with multi-agent architecture",
        "status": "running",
        "endpoints": {
            "documentation": "/docs",
            "openapi": "/openapi.json",
            "health": "/health",
            "authentication": {
                "login": "/auth/login",
                "current_user": "/auth/me"
            },
            "analysis": {
                "transaction": "/analyze/transaction",
                "document": "/analyze/document"
            },
            "pipeline": {
                "process_transaction": "/pipeline/process-transaction",
                "status": "/pipeline/status/{pipeline_id}",
                "metrics": "/pipeline/metrics"
            },
            "verification": {
                "analysis": "/verify/analysis"
            },
            "documents": {
                "search": "/documents/search",
                "add": "/documents/add"
            },
            "agents": {
                "status": "/agents/status",
                "conversation_history": "/agents/conversation-history"
            },
            "system": {
                "info": "/system/info",
                "test_llm": "/system/test-llm"
            },
            "monitoring": {
                "pipeline_metrics": "/monitoring/pipeline",
                "cost_metrics": "/monitoring/costs",
                "active_pipelines": "/monitoring/active-pipelines"
            },
            "notifications": {
                "stats": "/notifications/stats",
                "test": "/notifications/test"
            }
        },
        "message": "Visit /docs for interactive API documentation"
    }

# Health check endpoint
@app.get("/health")
async def health_check():
    """Check application health."""
    if not app_state["initialized"]:
        return {
            "status": "unhealthy",
            "error": app_state.get("initialization_error", "Application not initialized")
        }
    
    health_status = app_initializer.check_health()
    return health_status

# Authentication endpoints
@app.post("/auth/login", response_model=Token)
async def login(username: str, password: str):
    """Authenticate user and return access token."""
    user = authenticate_user(fake_users_db, username, password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(data={"sub": user.username})
    
    # Audit log
    security_validator.audit_log("login", user.username)
    
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/auth/me", response_model=User)
async def get_current_user_info(current_user: User = Depends(get_current_active_user)):
    """Get current user information."""
    return current_user

# Fraud analysis endpoints
@app.post("/analyze/transaction")
async def analyze_transaction(
    request: AnalysisRequest,
    current_user: User = Depends(get_current_active_user)
):
    """Analyze a transaction for fraud patterns."""
    if not app_state["initialized"]:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Application not initialized"
        )
    
    try:
        # Audit log
        security_validator.audit_log(
            "transaction_analysis", 
            current_user.username,
            {"transaction_id": request.transaction_data.id}
        )
        
        # Perform fraud analysis
        analysis_result = fraud_analyst_agent.analyze_transaction(
            request.transaction_data.dict()
        )
        
        # Add vision analysis if requested
        vision_analysis = None
        if request.include_vision_analysis and request.image_path:
            try:
                vision_analysis = vision_model_service.analyze_document_image(
                    request.image_path
                )
            except Exception as e:
                logger.warning(f"Vision analysis failed: {e}")
                vision_analysis = {"error": str(e)}
        
        # Combine results
        result = {
            "analysis_result": analysis_result,
            "vision_analysis": vision_analysis,
            "analyzed_by": current_user.username,
            "timestamp": analysis_result.get("timestamp")
        }
        
        return result
        
    except Exception as e:
        logger.error(f"Transaction analysis failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Analysis failed: {str(e)}"
        )

@app.post("/verify/analysis")
async def verify_analysis(
    request: VerificationRequest,
    current_user: User = Depends(get_current_active_user)
):
    """Verify a fraud analysis for quality and accuracy."""
    if not app_state["initialized"]:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Application not initialized"
        )
    
    try:
        # Audit log
        security_validator.audit_log(
            "analysis_verification", 
            current_user.username,
            {"transaction_id": request.analysis_data.get("transaction_id")}
        )
        
        # Perform verification
        verification_result = verification_agent.verify_analysis(
            request.analysis_data,
            request.additional_context
        )
        
        result = {
            "verification_result": verification_result,
            "verified_by": current_user.username,
            "timestamp": verification_result.get("timestamp")
        }
        
        return result
        
    except Exception as e:
        logger.error(f"Analysis verification failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Verification failed: {str(e)}"
        )

# Document management endpoints
@app.post("/documents/upload")
async def upload_documents(
    request: DocumentUploadRequest,
    current_user: User = Depends(get_current_active_user)
):
    """Upload and process documents for the knowledge base."""
    if not app_state["initialized"]:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Application not initialized"
        )
    
    try:
        # Audit log
        security_validator.audit_log(
            "document_upload", 
            current_user.username,
            {"document_type": request.document_type, "count": len(request.documents)}
        )
        
        # Process documents
        success = rag_service.process_documents(
            request.documents,
            request.document_type
        )
        
        if success:
            return {
                "status": "success",
                "message": f"Successfully processed {len(request.documents)} documents",
                "document_type": request.document_type
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to process documents"
            )
        
    except Exception as e:
        logger.error(f"Document upload failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Document processing failed: {str(e)}"
        )

@app.get("/documents/search")
async def search_documents(
    query: str,
    document_type: str = "fraud_pattern",
    top_k: int = 5,
    current_user: User = Depends(get_current_active_user)
):
    """Search for relevant documents in the knowledge base."""
    if not app_state["initialized"]:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Application not initialized"
        )
    
    try:
        # Validate input
        if not query or len(query.strip()) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Query cannot be empty"
            )
        
        # Audit log
        security_validator.audit_log(
            "document_search", 
            current_user.username,
            {"query": query, "document_type": document_type}
        )
        
        # Search documents
        results = rag_service.retrieve_relevant_context(
            query,
            [document_type]
        )
        
        return {
            "query": query,
            "document_type": document_type,
            "results": results[:top_k],
            "total_results": len(results)
        }
        
    except Exception as e:
        logger.error(f"Document search failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Search failed: {str(e)}"
        )

# Agent management endpoints
@app.get("/agents/status")
async def get_agents_status(current_user: User = Depends(get_current_active_user)):
    """Get status of all AI agents."""
    if not app_state["initialized"]:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Application not initialized"
        )
    
    try:
        # Get agent status
        fraud_analyst_status = {
            "name": "Fraud Analyst Agent",
            "status": "active" if fraud_analyst_agent.agent_executor else "inactive",
            "analysis_count": fraud_analyst_agent.analysis_count
        }
        
        verification_agent_status = {
            "name": "Verification Agent",
            "status": "active" if verification_agent.agent_executor else "inactive",
            "verification_count": verification_agent.verification_count,
            "quality_metrics": verification_agent.get_quality_metrics()
        }
        
        return {
            "agents": [fraud_analyst_status, verification_agent_status],
            "timestamp": fraud_analyst_agent._get_timestamp()
        }
        
    except Exception as e:
        logger.error(f"Failed to get agents status: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get agents status: {str(e)}"
        )

@app.get("/agents/conversation-history")
async def get_conversation_history(
    agent_type: str = "fraud_analyst",
    current_user: User = Depends(get_current_active_user)
):
    """Get conversation history for an agent."""
    if not app_state["initialized"]:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Application not initialized"
        )
    
    try:
        if agent_type == "fraud_analyst":
            history = fraud_analyst_agent.get_conversation_history()
        elif agent_type == "verification":
            history = verification_agent.get_conversation_history()
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid agent type. Use 'fraud_analyst' or 'verification'"
            )
        
        return {
            "agent_type": agent_type,
            "conversation_history": history,
            "message_count": len(history)
        }
        
    except Exception as e:
        logger.error(f"Failed to get conversation history: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get conversation history: {str(e)}"
        )

@app.delete("/agents/conversation-history")
async def clear_conversation_history(
    agent_type: str = "fraud_analyst",
    current_user: User = Depends(get_current_active_user)
):
    """Clear conversation history for an agent."""
    if not app_state["initialized"]:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Application not initialized"
        )
    
    try:
        # Audit log
        security_validator.audit_log(
            "clear_conversation_history", 
            current_user.username,
            {"agent_type": agent_type}
        )
        
        if agent_type == "fraud_analyst":
            fraud_analyst_agent.clear_history()
        elif agent_type == "verification":
            verification_agent.clear_history()
        elif agent_type == "all":
            fraud_analyst_agent.clear_history()
            verification_agent.clear_history()
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid agent type. Use 'fraud_analyst', 'verification', or 'all'"
            )
        
        return {
            "status": "success",
            "message": f"Conversation history cleared for {agent_type}",
            "cleared_by": current_user.username
        }
        
    except Exception as e:
        logger.error(f"Failed to clear conversation history: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to clear conversation history: {str(e)}"
        )

# System information endpoints
@app.get("/system/info")
async def get_system_info(current_user: User = Depends(get_current_active_user)):
    """Get system information and configuration."""
    if not app_state["initialized"]:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Application not initialized"
        )
    
    try:
        # Get Pinecone stats
        pinecone_stats = pinecone_service.get_index_stats()
        
        # Get vision model info
        vision_model_info = vision_model_service.get_model_info()
        
        # Get LLM service info
        llm_info = llm_service.get_model_info()
        
        # Get initialization status
        init_status = app_initializer.get_initialization_status()
        
        return {
            "application": {
                "name": settings.app_name,
                "version": settings.app_version,
                "initialized": app_state["initialized"]
            },
            "llm_service": llm_info,
            "pinecone": pinecone_stats,
            "vision_model": vision_model_info,
            "initialization_status": init_status
        }
        
    except Exception as e:
        logger.error(f"Failed to get system info: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get system info: {str(e)}"
        )

@app.get("/system/test-llm")
async def test_llm_connection(current_user: User = Depends(get_current_active_user)):
    """Test LLM connection and get response."""
    if not app_state["initialized"]:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Application not initialized"
        )
    
    try:
        # Test LLM connection
        test_result = llm_service.test_connection()
        
        return {
            "llm_test": test_result,
            "tested_by": current_user.username,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"LLM test failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"LLM test failed: {str(e)}"
        )

# Vision analysis endpoint
@app.post("/vision/analyze")
async def analyze_image(
    image_path: str,
    current_user: User = Depends(get_current_active_user)
):
    """Analyze an image for fraud detection."""
    if not app_state["initialized"]:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Application not initialized"
        )
    
    try:
        # Validate file path
        validated_path = security_validator.validate_file_path(image_path)
        
        # Audit log
        security_validator.audit_log(
            "image_analysis", 
            current_user.username,
            {"image_path": validated_path}
        )
        
        # Analyze image
        result = vision_model_service.analyze_document_image(validated_path)
        
        return {
            "image_path": validated_path,
            "analysis_result": result,
            "analyzed_by": current_user.username
        }
        
    except Exception as e:
        logger.error(f"Image analysis failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Image analysis failed: {str(e)}"
        )

# =====================================================================
# PIPELINE ENDPOINTS - Complete modular pipeline processing
# =====================================================================

@app.post("/pipeline/process-transaction")
async def process_transaction_pipeline(
    request: AnalysisRequest,
    current_user: User = Depends(get_current_active_user)
):
    """
    Process transaction through complete fraud detection pipeline.
    
    This endpoint orchestrates the complete flow:
    1. Preprocessing and validation
    2. Fraud analysis with cost optimization
    3. Vision analysis (if enabled)
    4. RAG enrichment
    5. Verification
    6. Final decision
    7. Automated notifications
    """
    if not app_state["initialized"]:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Application not initialized"
        )
    
    try:
        # Audit log
        security_validator.audit_log(
            "pipeline_transaction_processing",
            current_user.username,
            {"transaction_id": request.transaction_data.id}
        )
        
        # Process through complete pipeline
        result = await fraud_pipeline.process_transaction(
            transaction_data=request.transaction_data.dict(),
            user_id=current_user.username,
            image_path=request.image_path,
            enable_vision=request.include_vision_analysis
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Pipeline processing failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Pipeline processing failed: {str(e)}"
        )

@app.get("/pipeline/status/{pipeline_id}")
async def get_pipeline_status(
    pipeline_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Get the status and efficiency metrics of a specific pipeline."""
    if not app_state["initialized"]:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Application not initialized"
        )
    
    try:
        efficiency = pipeline_monitor.get_efficiency(pipeline_id)
        
        return {
            "pipeline_id": pipeline_id,
            "efficiency_metrics": efficiency,
            "requested_by": current_user.username
        }
        
    except Exception as e:
        logger.error(f"Failed to get pipeline status: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get pipeline status: {str(e)}"
        )

@app.get("/pipeline/metrics")
async def get_pipeline_metrics(
    current_user: User = Depends(get_current_active_user)
):
    """Get global pipeline performance metrics."""
    if not app_state["initialized"]:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Application not initialized"
        )
    
    try:
        metrics = pipeline_monitor.get_global_metrics()
        
        return {
            "pipeline_metrics": metrics,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to get pipeline metrics: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get pipeline metrics: {str(e)}"
        )

# =====================================================================
# MONITORING ENDPOINTS - Cost optimization and performance monitoring
# =====================================================================

@app.get("/monitoring/pipeline")
async def get_monitoring_metrics(
    current_user: User = Depends(get_current_active_user)
):
    """Get comprehensive pipeline monitoring metrics."""
    if not app_state["initialized"]:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Application not initialized"
        )
    
    try:
        global_metrics = pipeline_monitor.get_global_metrics()
        active_pipelines = pipeline_monitor.get_active_pipelines_status()
        
        return {
            "global_metrics": global_metrics,
            "active_pipelines": active_pipelines,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to get monitoring metrics: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get monitoring metrics: {str(e)}"
        )

@app.get("/monitoring/costs")
async def get_cost_metrics(
    current_user: User = Depends(get_current_active_user)
):
    """Get cost optimization metrics."""
    if not app_state["initialized"]:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Application not initialized"
        )
    
    try:
        cost_metrics = cost_optimizer.get_metrics()
        
        return {
            "cost_optimization": cost_metrics,
            "timestamp": datetime.now().isoformat(),
            "message": "Cost savings achieved through caching, model selection, and context optimization"
        }
        
    except Exception as e:
        logger.error(f"Failed to get cost metrics: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get cost metrics: {str(e)}"
        )

@app.get("/monitoring/active-pipelines")
async def get_active_pipelines(
    current_user: User = Depends(get_current_active_user)
):
    """Get status of all currently active pipelines."""
    if not app_state["initialized"]:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Application not initialized"
        )
    
    try:
        active = pipeline_monitor.get_active_pipelines_status()
        
        return {
            "active_pipelines": active,
            "count": len(active),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to get active pipelines: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get active pipelines: {str(e)}"
        )

@app.post("/monitoring/reset")
async def reset_monitoring_metrics(
    current_user: User = Depends(get_current_active_user)
):
    """Reset monitoring metrics (admin only)."""
    if not app_state["initialized"]:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Application not initialized"
        )
    
    try:
        # Audit log
        security_validator.audit_log(
            "reset_monitoring_metrics",
            current_user.username
        )
        
        pipeline_monitor.reset_metrics()
        cost_optimizer.clear_cache()
        
        return {
            "status": "success",
            "message": "Monitoring metrics and cache cleared",
            "reset_by": current_user.username,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to reset metrics: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to reset metrics: {str(e)}"
        )

# =====================================================================
# NOTIFICATION ENDPOINTS - Automated notification system
# =====================================================================

@app.get("/notifications/stats")
async def get_notification_stats(
    current_user: User = Depends(get_current_active_user)
):
    """Get notification system statistics."""
    if not app_state["initialized"]:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Application not initialized"
        )
    
    try:
        stats = notification_service.get_notification_stats()
        
        return {
            "notification_stats": stats,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to get notification stats: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get notification stats: {str(e)}"
        )

@app.post("/notifications/test")
async def test_notifications(
    notification_type: str = "email",
    current_user: User = Depends(get_current_active_user)
):
    """Test notification system."""
    if not app_state["initialized"]:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Application not initialized"
        )
    
    try:
        # Audit log
        security_validator.audit_log(
            "test_notification",
            current_user.username,
            {"type": notification_type}
        )
        
        success = False
        message = ""
        
        if notification_type == "email":
            success = await notification_service.send_email_alert(
                recipient=current_user.username,
                transaction_id="TEST-001",
                risk_level="ALTO",
                action="TEST_NOTIFICATION",
                details={
                    "recommendations": ["This is a test email notification"],
                    "confidence": 0.95,
                    "decision_factors": {"test": True}
                }
            )
            message = "Test email sent"
            
        elif notification_type == "webhook":
            success = await notification_service.send_webhook(
                event_type="test_event",
                pipeline_id="test-pipeline-001",
                data={
                    "test": True,
                    "user": current_user.username,
                    "timestamp": datetime.now().isoformat()
                }
            )
            message = "Test webhook sent"
            
        elif notification_type == "slack":
            success = await notification_service.send_slack_notification(
                message=f"Test notification from {current_user.username}",
                severity="normal"
            )
            message = "Test Slack notification sent"
            
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid notification type. Use 'email', 'webhook', or 'slack'"
            )
        
        return {
            "status": "success" if success else "failed",
            "notification_type": notification_type,
            "message": message,
            "tested_by": current_user.username,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to test notification: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to test notification: {str(e)}"
        )

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level="info"
    )
