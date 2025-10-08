"""
Pipeline Processor - Orchestrates the complete fraud detection pipeline.
"""
import logging
import time
from typing import Dict, Any, List, Optional
from datetime import datetime
from enum import Enum

from app.agents.fraud_analyst_agent import fraud_analyst_agent
from app.agents.verification_agent import verification_agent
from app.services.rag_service import rag_service
from app.models.vision_model import vision_model_service
from app.pipeline.cost_optimizer import cost_optimizer
from app.pipeline.monitoring import pipeline_monitor
from app.actions.notification_service import notification_service

logger = logging.getLogger(__name__)


class PipelineStage(Enum):
    """Pipeline processing stages."""
    INITIALIZATION = "initialization"
    PREPROCESSING = "preprocessing"
    FRAUD_ANALYSIS = "fraud_analysis"
    VISION_ANALYSIS = "vision_analysis"
    RAG_ENRICHMENT = "rag_enrichment"
    VERIFICATION = "verification"
    FINAL_DECISION = "final_decision"
    NOTIFICATION = "notification"
    COMPLETED = "completed"


class FraudDetectionPipeline:
    """
    Complete fraud detection pipeline orchestrator.
    
    Manages the flow of data through all components:
    1. Preprocessing and validation
    2. Initial fraud analysis
    3. Vision analysis (if applicable)
    4. RAG enrichment for context
    5. Verification and quality check
    6. Final decision
    7. Automated notifications
    """
    
    def __init__(self):
        self.current_stage = None
        self.pipeline_results = {}
        
    async def process_transaction(
        self,
        transaction_data: Dict[str, Any],
        user_id: str,
        image_path: Optional[str] = None,
        enable_vision: bool = False
    ) -> Dict[str, Any]:
        """
        Process a transaction through the complete pipeline.
        
        Args:
            transaction_data: Transaction information
            user_id: User requesting the analysis
            image_path: Optional path to document image
            enable_vision: Whether to enable vision analysis
            
        Returns:
            Complete analysis results with all pipeline stages
        """
        pipeline_id = f"pipeline_{datetime.utcnow().timestamp()}"
        start_time = time.time()
        
        logger.info(f"Starting pipeline {pipeline_id} for user {user_id}")
        
        # Initialize monitoring
        pipeline_monitor.start_pipeline(pipeline_id, transaction_data)
        
        try:
            # Stage 1: Initialization and preprocessing
            self._update_stage(PipelineStage.INITIALIZATION, pipeline_id)
            preprocessing_result = await self._preprocess_transaction(
                transaction_data, 
                pipeline_id
            )
            
            # Stage 2: Fraud Analysis with cost optimization
            self._update_stage(PipelineStage.FRAUD_ANALYSIS, pipeline_id)
            fraud_analysis = await self._analyze_fraud(
                preprocessing_result,
                pipeline_id
            )
            
            # Stage 3: Vision Analysis (if enabled)
            vision_analysis = None
            if enable_vision and image_path:
                self._update_stage(PipelineStage.VISION_ANALYSIS, pipeline_id)
                vision_analysis = await self._analyze_vision(
                    image_path,
                    pipeline_id
                )
            
            # Stage 4: RAG Enrichment
            self._update_stage(PipelineStage.RAG_ENRICHMENT, pipeline_id)
            rag_context = await self._enrich_with_rag(
                fraud_analysis,
                pipeline_id
            )
            
            # Stage 5: Verification
            self._update_stage(PipelineStage.VERIFICATION, pipeline_id)
            verification_result = await self._verify_analysis(
                fraud_analysis,
                rag_context,
                pipeline_id
            )
            
            # Stage 6: Final Decision
            self._update_stage(PipelineStage.FINAL_DECISION, pipeline_id)
            final_decision = self._make_final_decision(
                fraud_analysis,
                vision_analysis,
                verification_result
            )
            
            # Stage 7: Automated Notifications
            self._update_stage(PipelineStage.NOTIFICATION, pipeline_id)
            await self._send_notifications(
                final_decision,
                user_id,
                transaction_data,
                pipeline_id
            )
            
            # Complete pipeline
            self._update_stage(PipelineStage.COMPLETED, pipeline_id)
            
            # Calculate metrics
            processing_time = time.time() - start_time
            cost_metrics = cost_optimizer.get_metrics()
            
            # Build final result
            result = {
                "pipeline_id": pipeline_id,
                "status": "success",
                "processing_time_seconds": round(processing_time, 2),
                "stages": {
                    "preprocessing": preprocessing_result,
                    "fraud_analysis": fraud_analysis,
                    "vision_analysis": vision_analysis,
                    "rag_enrichment": rag_context,
                    "verification": verification_result,
                    "final_decision": final_decision
                },
                "metrics": {
                    "cost_optimization": cost_metrics,
                    "pipeline_efficiency": pipeline_monitor.get_efficiency(pipeline_id)
                },
                "timestamp": datetime.utcnow().isoformat(),
                "analyzed_by": user_id
            }
            
            # Record success
            pipeline_monitor.complete_pipeline(pipeline_id, "success", result)
            
            logger.info(f"Pipeline {pipeline_id} completed successfully in {processing_time:.2f}s")
            
            return result
            
        except Exception as e:
            logger.error(f"Pipeline {pipeline_id} failed: {e}", exc_info=True)
            pipeline_monitor.complete_pipeline(pipeline_id, "error", str(e))
            
            return {
                "pipeline_id": pipeline_id,
                "status": "error",
                "error": str(e),
                "current_stage": self.current_stage.value if self.current_stage else "unknown",
                "timestamp": datetime.utcnow().isoformat()
            }
    
    def _update_stage(self, stage: PipelineStage, pipeline_id: str):
        """Update current processing stage."""
        self.current_stage = stage
        pipeline_monitor.update_stage(pipeline_id, stage.value)
        logger.info(f"Pipeline {pipeline_id} - Stage: {stage.value}")
    
    async def _preprocess_transaction(
        self, 
        transaction_data: Dict[str, Any],
        pipeline_id: str
    ) -> Dict[str, Any]:
        """Preprocess and validate transaction data."""
        stage_start = time.time()
        
        try:
            # Extract and normalize data
            processed = {
                "transaction_id": transaction_data.get("id", "unknown"),
                "amount": float(transaction_data.get("amount", 0)),
                "merchant": transaction_data.get("merchant", "unknown"),
                "location": transaction_data.get("location", "unknown"),
                "timestamp": transaction_data.get("timestamp", datetime.utcnow().isoformat()),
                "user_behavior": transaction_data.get("user_behavior", "normal"),
                "metadata": transaction_data.get("metadata", {})
            }
            
            # Calculate initial risk indicators
            processed["initial_risk_indicators"] = self._calculate_initial_risk(processed)
            
            processing_time = time.time() - stage_start
            pipeline_monitor.record_stage_time(pipeline_id, "preprocessing", processing_time)
            
            return processed
            
        except Exception as e:
            logger.error(f"Preprocessing failed: {e}")
            raise
    
    def _calculate_initial_risk(self, data: Dict[str, Any]) -> List[str]:
        """Calculate initial risk indicators."""
        indicators = []
        
        if data["amount"] > 10000:
            indicators.append("high_amount")
        
        if "international" in data["location"].lower():
            indicators.append("international_transaction")
            
        return indicators
    
    async def _analyze_fraud(
        self, 
        transaction_data: Dict[str, Any],
        pipeline_id: str
    ) -> Dict[str, Any]:
        """Perform fraud analysis with cost optimization."""
        stage_start = time.time()
        
        try:
            # Check if we should use lightweight model
            use_lightweight = cost_optimizer.should_use_lightweight_model(
                transaction_data
            )
            
            # Perform analysis with caching
            cache_key = f"fraud_analysis_{transaction_data['transaction_id']}"
            cached_result = cost_optimizer.get_cached_result(cache_key)
            
            if cached_result:
                logger.info(f"Using cached fraud analysis for {pipeline_id}")
                result = cached_result
            else:
                # Optimize context length
                optimized_data = cost_optimizer.optimize_context(transaction_data)
                
                # Perform analysis
                result = fraud_analyst_agent.analyze_transaction(optimized_data)
                
                # Cache result
                cost_optimizer.cache_result(cache_key, result, ttl=3600)
            
            processing_time = time.time() - stage_start
            pipeline_monitor.record_stage_time(pipeline_id, "fraud_analysis", processing_time)
            
            return result
            
        except Exception as e:
            logger.error(f"Fraud analysis failed: {e}")
            raise
    
    async def _analyze_vision(
        self,
        image_path: str,
        pipeline_id: str
    ) -> Dict[str, Any]:
        """Perform vision analysis on document."""
        stage_start = time.time()
        
        try:
            result = vision_model_service.analyze_document_image(image_path)
            
            processing_time = time.time() - stage_start
            pipeline_monitor.record_stage_time(pipeline_id, "vision_analysis", processing_time)
            
            return result
            
        except Exception as e:
            logger.error(f"Vision analysis failed: {e}")
            return {"error": str(e), "status": "failed"}
    
    async def _enrich_with_rag(
        self,
        fraud_analysis: Dict[str, Any],
        pipeline_id: str
    ) -> Dict[str, Any]:
        """Enrich analysis with RAG context."""
        stage_start = time.time()
        
        try:
            # Extract key patterns from analysis
            risk_level = fraud_analysis.get("risk_level", "UNKNOWN")
            patterns = fraud_analysis.get("patterns", [])
            
            # Query RAG for similar cases
            query = f"Fraud patterns for {risk_level} risk: {', '.join(patterns)}"
            
            # Optimize: limit RAG results based on risk level
            top_k = 3 if risk_level in ["BAJO", "MEDIO"] else 5
            
            rag_results = rag_service.query_with_sources(
                query=query,
                top_k=top_k
            )
            
            processing_time = time.time() - stage_start
            pipeline_monitor.record_stage_time(pipeline_id, "rag_enrichment", processing_time)
            
            return rag_results
            
        except Exception as e:
            logger.error(f"RAG enrichment failed: {e}")
            return {"error": str(e), "results": []}
    
    async def _verify_analysis(
        self,
        fraud_analysis: Dict[str, Any],
        rag_context: Dict[str, Any],
        pipeline_id: str
    ) -> Dict[str, Any]:
        """Verify the fraud analysis."""
        stage_start = time.time()
        
        try:
            # Only verify high-risk cases to save costs
            risk_level = fraud_analysis.get("risk_level", "UNKNOWN")
            
            if risk_level in ["BAJO"]:
                # Skip verification for low risk
                result = {
                    "verified": True,
                    "confidence": 0.95,
                    "decision": "APPROVED",
                    "reason": "Low risk - automatic approval"
                }
            else:
                # Full verification for medium/high risk
                result = verification_agent.verify_analysis(
                    fraud_analysis,
                    rag_context
                )
            
            processing_time = time.time() - stage_start
            pipeline_monitor.record_stage_time(pipeline_id, "verification", processing_time)
            
            return result
            
        except Exception as e:
            logger.error(f"Verification failed: {e}")
            raise
    
    def _make_final_decision(
        self,
        fraud_analysis: Dict[str, Any],
        vision_analysis: Optional[Dict[str, Any]],
        verification_result: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Make final decision based on all analyses."""
        
        risk_level = fraud_analysis.get("risk_level", "UNKNOWN")
        verification_decision = verification_result.get("decision", "UNKNOWN")
        
        # Determine final action
        if risk_level == "CRÍTICO":
            action = "BLOCK_TRANSACTION"
            requires_review = True
        elif risk_level == "ALTO":
            action = "REQUEST_VERIFICATION"
            requires_review = True
        elif risk_level == "MEDIO":
            action = "FLAG_FOR_REVIEW"
            requires_review = False
        else:
            action = "APPROVE"
            requires_review = False
        
        return {
            "final_risk_level": risk_level,
            "action": action,
            "requires_human_review": requires_review,
            "confidence": verification_result.get("confidence", 0.5),
            "recommendations": fraud_analysis.get("recommendations", []),
            "decision_factors": {
                "fraud_analysis_risk": risk_level,
                "verification_decision": verification_decision,
                "vision_validated": vision_analysis is not None and vision_analysis.get("status") != "failed"
            }
        }
    
    async def _send_notifications(
        self,
        final_decision: Dict[str, Any],
        user_id: str,
        transaction_data: Dict[str, Any],
        pipeline_id: str
    ) -> None:
        """Send automated notifications based on decision."""
        stage_start = time.time()
        
        try:
            action = final_decision.get("action")
            requires_review = final_decision.get("requires_human_review", False)
            
            # Send email notification for critical cases
            if action in ["BLOCK_TRANSACTION", "REQUEST_VERIFICATION"]:
                await notification_service.send_email_alert(
                    recipient=user_id,
                    transaction_id=transaction_data.get("id"),
                    risk_level=final_decision.get("final_risk_level"),
                    action=action,
                    details=final_decision
                )
            
            # Send webhook notification
            await notification_service.send_webhook(
                event_type="fraud_analysis_completed",
                pipeline_id=pipeline_id,
                data={
                    "transaction_id": transaction_data.get("id"),
                    "decision": final_decision,
                    "requires_review": requires_review,
                    "timestamp": datetime.utcnow().isoformat()
                }
            )
            
            # Log to external system
            await notification_service.log_to_external_system(
                pipeline_id=pipeline_id,
                event="fraud_detection_completed",
                severity="high" if requires_review else "normal",
                details=final_decision
            )
            
            processing_time = time.time() - stage_start
            pipeline_monitor.record_stage_time(pipeline_id, "notification", processing_time)
            
            logger.info(f"Notifications sent for pipeline {pipeline_id}")
            
        except Exception as e:
            logger.error(f"Failed to send notifications: {e}", exc_info=True)
            # Don't fail the pipeline if notifications fail


# Global pipeline instance
fraud_pipeline = FraudDetectionPipeline()
