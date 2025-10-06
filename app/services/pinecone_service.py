"""
Pinecone service for vector database operations.
"""
import logging
from typing import List, Dict, Any, Optional
import pinecone
from pinecone import Pinecone, ServerlessSpec
from langchain.schema import Document
from app.services.llm_service import llm_service
from app.config import settings

logger = logging.getLogger(__name__)

class PineconeService:
    """Service for managing Pinecone vector database operations."""
    
    def __init__(self):
        self.pc = None
        self.index = None
        self.embeddings = None
        self._initialize()
    
    def _initialize(self):
        """Initialize Pinecone connection and embeddings."""
        try:
            # Initialize Pinecone
            self.pc = Pinecone(api_key=settings.pinecone_api_key)
            
            # Initialize embeddings
            self.embeddings = llm_service.get_embeddings()
            
            logger.info("Pinecone service initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Pinecone service: {e}")
            raise
    
    def check_and_create_index(self) -> bool:
        """
        Check if the index exists and create it if it doesn't.
        
        Returns:
            bool: True if index exists or was created successfully
        """
        try:
            # Check if index exists
            existing_indexes = [index.name for index in self.pc.list_indexes()]
            
            if settings.pinecone_index_name in existing_indexes:
                logger.info(f"Index '{settings.pinecone_index_name}' already exists")
                self.index = self.pc.Index(settings.pinecone_index_name)
                return True
            
            # Create index if it doesn't exist
            logger.info(f"Creating index '{settings.pinecone_index_name}'")
            
            self.pc.create_index(
                name=settings.pinecone_index_name,
                dimension=1536,  # OpenAI ada-002 embedding dimension
                metric="cosine",
                spec=ServerlessSpec(
                    cloud="aws",
                    region="us-east-1"
                )
            )
            
            # Wait for index to be ready
            import time
            while not self.pc.describe_index(settings.pinecone_index_name).status['ready']:
                time.sleep(1)
            
            self.index = self.pc.Index(settings.pinecone_index_name)
            logger.info(f"Index '{settings.pinecone_index_name}' created successfully")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to check/create index: {e}")
            return False
    
    def add_documents(self, documents: List[Document], namespace: str = "default") -> bool:
        """
        Add documents to the vector database.
        
        Args:
            documents: List of Document objects to add
            namespace: Namespace for the documents
            
        Returns:
            bool: True if documents were added successfully
        """
        try:
            if not self.index:
                raise ValueError("Index not initialized")
            
            # Generate embeddings for documents
            texts = [doc.page_content for doc in documents]
            embeddings = self.embeddings.embed_documents(texts)
            
            # Prepare vectors for upsert
            vectors = []
            for i, (doc, embedding) in enumerate(zip(documents, embeddings)):
                vector = {
                    "id": f"{namespace}_{i}",
                    "values": embedding,
                    "metadata": {
                        "content": doc.page_content,
                        "source": doc.metadata.get("source", "unknown"),
                        "type": doc.metadata.get("type", "document")
                    }
                }
                vectors.append(vector)
            
            # Upsert vectors
            self.index.upsert(vectors=vectors, namespace=namespace)
            logger.info(f"Added {len(documents)} documents to namespace '{namespace}'")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to add documents: {e}")
            return False
    
    def search_similar(self, query: str, top_k: int = None, namespace: str = "default") -> List[Dict[str, Any]]:
        """
        Search for similar documents.
        
        Args:
            query: Query string
            top_k: Number of results to return
            namespace: Namespace to search in
            
        Returns:
            List of similar documents with scores
        """
        try:
            if not self.index:
                raise ValueError("Index not initialized")
            
            if top_k is None:
                top_k = settings.top_k_results
            
            # Generate query embedding
            query_embedding = self.embeddings.embed_query(query)
            
            # Search
            results = self.index.query(
                vector=query_embedding,
                top_k=top_k,
                namespace=namespace,
                include_metadata=True
            )
            
            # Format results
            formatted_results = []
            for match in results.matches:
                formatted_results.append({
                    "id": match.id,
                    "score": match.score,
                    "content": match.metadata.get("content", ""),
                    "source": match.metadata.get("source", "unknown"),
                    "type": match.metadata.get("type", "document")
                })
            
            return formatted_results
            
        except Exception as e:
            logger.error(f"Failed to search similar documents: {e}")
            return []
    
    def delete_namespace(self, namespace: str) -> bool:
        """
        Delete all vectors in a namespace.
        
        Args:
            namespace: Namespace to delete
            
        Returns:
            bool: True if namespace was deleted successfully
        """
        try:
            if not self.index:
                raise ValueError("Index not initialized")
            
            self.index.delete(delete_all=True, namespace=namespace)
            logger.info(f"Deleted namespace '{namespace}'")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to delete namespace: {e}")
            return False
    
    def get_index_stats(self) -> Dict[str, Any]:
        """
        Get index statistics.
        
        Returns:
            Dictionary with index statistics
        """
        try:
            if not self.index:
                raise ValueError("Index not initialized")
            
            stats = self.index.describe_index_stats()
            return {
                "total_vector_count": stats.total_vector_count,
                "dimension": stats.dimension,
                "index_fullness": stats.index_fullness,
                "namespaces": stats.namespaces
            }
            
        except Exception as e:
            logger.error(f"Failed to get index stats: {e}")
            return {}

# Global instance
pinecone_service = PineconeService()
