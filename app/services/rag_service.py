import logging
from typing import List, Dict, Any, Optional
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from app.services.pinecone_service import pinecone_service
from app.services.llm_service import llm_service
from app.config import settings

logger = logging.getLogger(__name__)

class RAGService:
    """Service for Retrieval-Augmented Generation operations."""
    
    def __init__(self):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
            length_function=len,
        )
        self.llm = llm_service.get_llm()
        self._setup_prompts()
    
    def _setup_prompts(self):
        """Setup prompt templates for different tasks."""
        
        # Fraud analysis prompt
        self.fraud_analysis_prompt = PromptTemplate(
            template="""
            Eres un experto analista de fraudes financieros. Analiza la siguiente información 
            y determina si hay indicios de actividad fraudulenta.

            Contexto relevante:
            {context}

            Transacción/Actividad a analizar:
            {question}

            Por favor, proporciona:
            1. Análisis detallado de los patrones sospechosos
            2. Nivel de riesgo (BAJO, MEDIO, ALTO, CRÍTICO)
            3. Razones específicas para tu evaluación
            4. Recomendaciones de acción

            Respuesta:
            """,
            input_variables=["context", "question"]
        )
        
        # Verification prompt
        self.verification_prompt = PromptTemplate(
            template="""
            Eres un verificador de análisis de fraudes. Revisa el siguiente análisis 
            y determina su precisión y completitud.

            Análisis original:
            {original_analysis}

            Información adicional:
            {additional_context}

            Por favor, evalúa:
            1. Precisión del análisis (1-10)
            2. Completitud de la información (1-10)
            3. Consistencia con patrones conocidos (1-10)
            4. Recomendaciones de mejora
            5. Decisión final: APROBAR, RECHAZAR, REQUIERE_MÁS_INFORMACIÓN

            Respuesta:
            """,
            input_variables=["original_analysis", "additional_context"]
        )
    

    #  TODO: We should design a special functionality to add more documents later, based on roles and access control
    # Only few users should access this since it is sensitive data. But for POC we leave it open

    def process_documents(self, documents: List[str], document_type: str = "fraud_pattern") -> bool:
        """
        Process and store documents in the vector database.
        
        Args:
            documents: List of document texts
            document_type: Type of document (fraud_pattern, regulation, etc.)
            
        Returns:
            bool: True if documents were processed successfully
        """
        try:
            # Create Document objects
            docs = []
            for i, doc_text in enumerate(documents):
                doc = Document(
                    page_content=doc_text,
                    metadata={
                        "source": f"document_{i}",
                        "type": document_type
                    }
                )
                docs.append(doc)
            
            # Split documents into chunks
            split_docs = self.text_splitter.split_documents(docs)
            logger.info(f"Split {len(docs)} documents into {len(split_docs)} chunks")
            
            # Store in vector database
            success = pinecone_service.add_documents(split_docs, namespace=document_type)
            
            if success:
                logger.info(f"Successfully processed {len(split_docs)} document chunks")
            
            return success
            
        except Exception as e:
            logger.error(f"Failed to process documents: {e}")
            return False
    
    def retrieve_relevant_context(self, query: str, document_types: List[str] = None) -> List[Dict[str, Any]]:
        """
        Retrieve relevant context for a query.
        
        Args:
            query: Query string
            document_types: List of document types to search in
            
        Returns:
            List of relevant documents with scores
        """
        try:
            if document_types is None:
                document_types = ["fraud_pattern", "regulation", "document"]
            
            all_results = []
            
            for doc_type in document_types:
                results = pinecone_service.search_similar(
                    query=query,
                    namespace=doc_type,
                    top_k=settings.top_k_results
                )
                all_results.extend(results)
            
            # Sort by score and return top results
            all_results.sort(key=lambda x: x["score"], reverse=True)
            return all_results[:settings.top_k_results]
            
        except Exception as e:
            logger.error(f"Failed to retrieve relevant context: {e}")
            return []
    
    def analyze_fraud_risk(self, transaction_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze fraud risk for a transaction.
        
        Args:
            transaction_data: Dictionary containing transaction information
            
        Returns:
            Dictionary with analysis results
        """
        try:
            # Create query from transaction data
            query = self._create_transaction_query(transaction_data)
            
            # Retrieve relevant context
            context_docs = self.retrieve_relevant_context(query)
            
            # Format context for prompt
            context = "\n".join([doc["content"] for doc in context_docs])
            
            # Create question from transaction data
            question = self._format_transaction_question(transaction_data)
            
            # Generate analysis
            chain = RetrievalQA.from_chain_type(
                llm=self.llm,
                chain_type="stuff",
                retriever=None,  # We're using our custom retrieval
                chain_type_kwargs={"prompt": self.fraud_analysis_prompt}
            )
            
            # Use the prompt directly since we have custom retrieval
            formatted_prompt = self.fraud_analysis_prompt.format(
                context=context,
                question=question
            )
            
            analysis = self.llm(formatted_prompt)
            
            return {
                "analysis": analysis,
                "context_sources": [doc["source"] for doc in context_docs],
                "confidence_scores": [doc["score"] for doc in context_docs],
                "transaction_id": transaction_data.get("id", "unknown")
            }
            
        except Exception as e:
            logger.error(f"Failed to analyze fraud risk: {e}")
            return {
                "error": str(e),
                "analysis": "Error occurred during analysis",
                "context_sources": [],
                "confidence_scores": []
            }
    
    def verify_analysis(self, original_analysis: str, additional_context: str = "") -> Dict[str, Any]:
        """
        Verify the quality of a fraud analysis.
        
        Args:
            original_analysis: The original analysis to verify
            additional_context: Additional context for verification
            
        Returns:
            Dictionary with verification results
        """
        try:
            # Retrieve additional context if needed
            if not additional_context:
                context_docs = self.retrieve_relevant_context(original_analysis)
                additional_context = "\n".join([doc["content"] for doc in context_docs])
            
            # Format prompt
            formatted_prompt = self.verification_prompt.format(
                original_analysis=original_analysis,
                additional_context=additional_context
            )
            
            # Generate verification
            verification = self.llm(formatted_prompt)
            
            return {
                "verification": verification,
                "additional_context_sources": [doc["source"] for doc in context_docs] if not additional_context else [],
                "timestamp": self._get_timestamp()
            }
            
        except Exception as e:
            logger.error(f"Failed to verify analysis: {e}")
            return {
                "error": str(e),
                "verification": "Error occurred during verification"
            }
    
    def _create_transaction_query(self, transaction_data: Dict[str, Any]) -> str:
        """Create a search query from transaction data."""
        query_parts = []
        
        if "amount" in transaction_data:
            query_parts.append(f"transacción de {transaction_data['amount']}")
        
        if "merchant" in transaction_data:
            query_parts.append(f"comercio {transaction_data['merchant']}")
        
        if "location" in transaction_data:
            query_parts.append(f"ubicación {transaction_data['location']}")
        
        if "time" in transaction_data:
            query_parts.append(f"hora {transaction_data['time']}")
        
        if "user_behavior" in transaction_data:
            query_parts.append(f"comportamiento {transaction_data['user_behavior']}")
        
        return " ".join(query_parts)
    
    def _format_transaction_question(self, transaction_data: Dict[str, Any]) -> str:
        """Format transaction data as a question for analysis."""
        question_parts = ["Detalles de la transacción:"]
        
        for key, value in transaction_data.items():
            question_parts.append(f"- {key}: {value}")
        
        return "\n".join(question_parts)
    
    def _get_timestamp(self) -> str:
        """Get current timestamp."""
        from datetime import datetime
        return datetime.now().isoformat()

# Global instance
rag_service = RAGService()
