"""
LLM Service - Unified service for managing different LLM providers.
"""
import logging
from typing import Optional, Any, Dict
from langchain_community.llms import OpenAI
from langchain_groq import ChatGroq
from app.config import settings

logger = logging.getLogger(__name__)

class LLMService:
    """Service for managing LLM instances across different providers."""
    
    def __init__(self):
        self.llm = None
        self.embedding_model = None
        self._initialize_llm()
        self._initialize_embeddings()
    
    def _initialize_llm(self):
        """Initialize the main LLM based on configuration."""
        try:
            if settings.model_provider.lower() == "groq":
                logger.info(f"Initializing Groq LLM with model: {settings.model_name}")
                self.llm = ChatGroq(
                    groq_api_key=settings.groq_api_key,
                    model_name=settings.model_name,
                    temperature=settings.temperature
                )
                logger.info("Groq LLM initialized successfully")
                
            elif settings.model_provider.lower() == "openai":
                logger.info(f"Initializing OpenAI LLM with model: {settings.model_name}")
                self.llm = OpenAI(
                    openai_api_key=settings.openai_api_key,
                    model_name=settings.model_name,
                    temperature=settings.temperature
                )
                logger.info("OpenAI LLM initialized successfully")
                
            else:
                raise ValueError(f"Unsupported model provider: {settings.model_provider}")
                
        except Exception as e:
            logger.error(f"Failed to initialize LLM: {e}")
            # Fallback to OpenAI if Groq fails
            try:
                logger.info("Falling back to OpenAI LLM")
                self.llm = OpenAI(
                    openai_api_key=settings.openai_api_key,
                    model_name="gpt-3.5-turbo",
                    temperature=settings.temperature
                )
                logger.info("OpenAI fallback LLM initialized successfully")
            except Exception as fallback_error:
                logger.error(f"Fallback LLM initialization failed: {fallback_error}")
                self.llm = None
    
    def _initialize_embeddings(self):
        """Initialize embeddings model (always OpenAI for now)."""
        try:
            from langchain_openai import OpenAIEmbeddings
            
            logger.info(f"Initializing OpenAI embeddings with model: {settings.embedding_model}")
            self.embedding_model = OpenAIEmbeddings(
                openai_api_key=settings.openai_api_key,
                model=settings.embedding_model
            )
            logger.info("OpenAI embeddings initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize embeddings: {e}")
            self.embedding_model = None
    
    def get_llm(self):
        """Get the initialized LLM instance."""
        if self.llm is None:
            raise RuntimeError("LLM not initialized")
        return self.llm
    
    def get_embeddings(self):
        """Get the initialized embeddings model."""
        if self.embedding_model is None:
            raise RuntimeError("Embeddings model not initialized")
        return self.embedding_model
    
    def is_available(self) -> bool:
        """Check if LLM service is available."""
        return self.llm is not None and self.embedding_model is not None
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the current model configuration."""
        return {
            "provider": settings.model_provider,
            "model_name": settings.model_name,
            "temperature": settings.temperature,
            "llm_available": self.llm is not None,
            "embeddings_available": self.embedding_model is not None,
            "service_available": self.is_available()
        }
    
    def test_connection(self) -> Dict[str, Any]:
        """Test the connection to the LLM service."""
        try:
            if not self.is_available():
                return {
                    "status": "error",
                    "message": "LLM service not available"
                }
            
            # Simple test query
            test_prompt = "Hello, this is a test. Please respond with 'Test successful'."
            
            if hasattr(self.llm, 'invoke'):
                # For ChatGroq
                response = self.llm.invoke(test_prompt)
                response_text = response.content if hasattr(response, 'content') else str(response)
            else:
                # For OpenAI
                response_text = self.llm(test_prompt)
            
            return {
                "status": "success",
                "message": "LLM connection test successful",
                "response": response_text[:100] + "..." if len(response_text) > 100 else response_text
            }
            
        except Exception as e:
            logger.error(f"LLM connection test failed: {e}")
            return {
                "status": "error",
                "message": f"LLM connection test failed: {str(e)}"
            }

# Global instance
llm_service = LLMService()
