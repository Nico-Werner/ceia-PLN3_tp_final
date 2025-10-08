"""
Application initialization utilities.
"""
import logging
from typing import Dict, Any, List
from app.services.pinecone_service import pinecone_service
from app.services.rag_service import rag_service
from app.services.llm_service import llm_service
from app.agents.fraud_analyst_agent import fraud_analyst_agent
from app.agents.verification_agent import verification_agent
from app.models.vision_model import vision_model_service
from app.config import settings

logger = logging.getLogger(__name__)

class ApplicationInitializer:
    """Handles application initialization and setup."""
    
    def __init__(self):
        self.initialization_status = {
            "llm_service": False,
            "pinecone": False,
            "rag_service": False,
            "agents": False,
            "vision_model": False,
            "sample_data": False
        }
    
    async def initialize_application(self) -> Dict[str, Any]:
        """
        Initialize the entire application.
        
        Returns:
            Dictionary with initialization status
        """
        logger.info("Starting application initialization...")
        
        try:
            # Initialize LLM service
            await self._initialize_llm_service()
            
            # Initialize Pinecone
            await self._initialize_pinecone()
            
            # Initialize RAG service
            await self._initialize_rag_service()
            
            # Initialize agents
            await self._initialize_agents()
            
            # Initialize vision model
            await self._initialize_vision_model()
            
            # Load sample data
            await self._load_sample_data()
            
            logger.info("Application initialization completed successfully")
            
            return {
                "status": "success",
                "initialization_status": self.initialization_status,
                "message": "All components initialized successfully"
            }
            
        except Exception as e:
            logger.error(f"Application initialization failed: {e}")
            return {
                "status": "error",
                "initialization_status": self.initialization_status,
                "error": str(e),
                "message": "Initialization failed"
            }
    
    async def _initialize_llm_service(self):
        """Initialize LLM service."""
        try:
            logger.info("Initializing LLM service...")
            
            # Check if LLM service is available
            if llm_service.is_available():
                self.initialization_status["llm_service"] = True
                logger.info("LLM service initialized successfully")
            else:
                raise Exception("LLM service not available")
                
        except Exception as e:
            logger.error(f"LLM service initialization failed: {e}")
            raise
    
    async def _initialize_pinecone(self):
        """Initialize Pinecone vector database."""
        try:
            logger.info("Initializing Pinecone...")
            
            # Check and create index
            success = pinecone_service.check_and_create_index()
            
            if success:
                self.initialization_status["pinecone"] = True
                logger.info("Pinecone initialized successfully")
            else:
                raise Exception("Failed to initialize Pinecone index")
                
        except Exception as e:
            logger.error(f"Pinecone initialization failed: {e}")
            raise
    
    async def _initialize_rag_service(self):
        """Initialize RAG service."""
        try:
            logger.info("Initializing RAG service...")
            
            # RAG service is initialized when imported
            # Just verify it's working
            if rag_service.llm is not None:
                self.initialization_status["rag_service"] = True
                logger.info("RAG service initialized successfully")
            else:
                raise Exception("RAG service not properly initialized")
                
        except Exception as e:
            logger.error(f"RAG service initialization failed: {e}")
            raise
    
    async def _initialize_agents(self):
        """Initialize AI agents."""
        try:
            logger.info("Initializing AI agents...")
            
            # Agents are initialized lazily, just verify the classes exist
            if (fraud_analyst_agent is not None and 
                verification_agent is not None):
                self.initialization_status["agents"] = True
                logger.info("AI agents initialized successfully")
            else:
                raise Exception("AI agents not properly initialized")
                
        except Exception as e:
            logger.error(f"AI agents initialization failed: {e}")
            raise
    
    async def _initialize_vision_model(self):
        """Initialize vision model."""
        try:
            logger.info("Initializing vision model...")
            
            # Verify vision model is loaded
            model_info = vision_model_service.get_model_info()
            if model_info["model_loaded"]:
                self.initialization_status["vision_model"] = True
                logger.info("Vision model initialized successfully")
            else:
                logger.warning("Vision model not loaded, continuing without it")
                self.initialization_status["vision_model"] = False
                
        except Exception as e:
            logger.error(f"Vision model initialization failed: {e}")
            # Don't raise exception for vision model as it's optional
            self.initialization_status["vision_model"] = False
    
    async def _load_sample_data(self):
        """Load sample data for demonstration."""
        try:
            logger.info("Loading sample data...")
            
            # Sample fraud patterns
            fraud_patterns = [
                "Transacciones de alto monto realizadas en horarios inusuales (madrugada) son indicadores de fraude",
                "Múltiples transacciones pequeñas seguidas de una transacción grande pueden indicar lavado de dinero",
                "Transacciones internacionales a países de alto riesgo requieren verificación adicional",
                "Comercios relacionados con juegos de azar y criptomonedas tienen mayor riesgo de fraude",
                "Patrones de gasto inconsistentes con el historial del usuario son sospechosos",
                "Transacciones realizadas desde ubicaciones geográficas inusuales requieren atención",
                "Uso de tarjetas virtuales o prepagadas puede indicar intentos de evasión",
                "Transacciones con montos redondos (ej: $1000, $5000) pueden ser indicadores de fraude"
            ]
            
            # Sample regulations
            regulations = [
                "Las transacciones superiores a $10,000 deben ser reportadas a las autoridades financieras",
                "Se requiere verificación de identidad para transacciones internacionales superiores a $3,000",
                "Los comercios de alto riesgo deben implementar medidas adicionales de verificación",
                "Las transacciones con criptomonedas están sujetas a regulaciones específicas de KYC/AML",
                "Se debe mantener un registro detallado de todas las transacciones sospechosas",
                "Los usuarios deben ser notificados inmediatamente de transacciones no autorizadas"
            ]
            
            # Process and store sample data
            fraud_success = rag_service.process_documents(fraud_patterns, "fraud_pattern")
            regulation_success = rag_service.process_documents(regulations, "regulation")
            
            if fraud_success and regulation_success:
                self.initialization_status["sample_data"] = True
                logger.info("Sample data loaded successfully")
            else:
                logger.warning("Failed to load some sample data")
                self.initialization_status["sample_data"] = False
                
        except Exception as e:
            logger.error(f"Sample data loading failed: {e}")
            # Don't raise exception for sample data as it's not critical
            self.initialization_status["sample_data"] = False
    
    def get_initialization_status(self) -> Dict[str, Any]:
        """Get current initialization status."""
        return {
            "initialization_status": self.initialization_status,
            "all_initialized": all(self.initialization_status.values()),
            "critical_components": {
                "pinecone": self.initialization_status["pinecone"],
                "rag_service": self.initialization_status["rag_service"],
                "agents": self.initialization_status["agents"]
            },
            "optional_components": {
                "vision_model": self.initialization_status["vision_model"],
                "sample_data": self.initialization_status["sample_data"]
            }
        }
    
    def check_health(self) -> Dict[str, Any]:
        """Check the health of all components."""
        health_status = {
            "overall_health": "healthy",
            "components": {}
        }
        
        # Check LLM service
        try:
            if llm_service.is_available():
                health_status["components"]["llm_service"] = {"status": "healthy"}
            else:
                health_status["components"]["llm_service"] = {"status": "unhealthy"}
                health_status["overall_health"] = "degraded"
        except Exception as e:
            health_status["components"]["llm_service"] = {
                "status": "unhealthy",
                "error": str(e)
            }
            health_status["overall_health"] = "degraded"
        
        # Check Pinecone
        try:
            stats = pinecone_service.get_index_stats()
            health_status["components"]["pinecone"] = {
                "status": "healthy",
                "vector_count": stats.get("total_vector_count", 0)
            }
        except Exception as e:
            health_status["components"]["pinecone"] = {
                "status": "unhealthy",
                "error": str(e)
            }
            health_status["overall_health"] = "degraded"
        
        # Check RAG service
        try:
            if rag_service.llm is not None:
                health_status["components"]["rag_service"] = {"status": "healthy"}
            else:
                health_status["components"]["rag_service"] = {"status": "unhealthy"}
                health_status["overall_health"] = "degraded"
        except Exception as e:
            health_status["components"]["rag_service"] = {
                "status": "unhealthy",
                "error": str(e)
            }
            health_status["overall_health"] = "degraded"
        
        # Check agents
        try:
            if (fraud_analyst_agent.agent_executor is not None and 
                verification_agent.agent_executor is not None):
                health_status["components"]["agents"] = {"status": "healthy"}
            else:
                health_status["components"]["agents"] = {"status": "unhealthy"}
                health_status["overall_health"] = "degraded"
        except Exception as e:
            health_status["components"]["agents"] = {
                "status": "unhealthy",
                "error": str(e)
            }
            health_status["overall_health"] = "degraded"
        
        # Check vision model
        try:
            model_info = vision_model_service.get_model_info()
            if model_info["model_loaded"]:
                health_status["components"]["vision_model"] = {"status": "healthy"}
            else:
                health_status["components"]["vision_model"] = {"status": "unavailable"}
        except Exception as e:
            health_status["components"]["vision_model"] = {
                "status": "unhealthy",
                "error": str(e)
            }
        
        return health_status

# Global initializer instance
app_initializer = ApplicationInitializer()
