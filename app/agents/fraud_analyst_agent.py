"""
Fraud Analyst Agent - Specialized in analyzing transactions for fraud patterns.
"""
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
from langchain.agents import Tool, AgentExecutor, create_react_agent
from langchain.prompts import PromptTemplate
from langchain.schema import BaseMessage, HumanMessage, AIMessage
from app.services.rag_service import rag_service
from app.services.pinecone_service import pinecone_service
from app.services.llm_service import llm_service
from app.config import settings

logger = logging.getLogger(__name__)

class FraudAnalystAgent:
    """Agent specialized in fraud analysis and pattern recognition."""
    
    def __init__(self):
        self.llm = None
        self.tools = None
        self.agent_executor = None
        self.conversation_history: List[BaseMessage] = []
        self.analysis_count = 0
        self._initialized = False
    
    def _ensure_initialized(self):
        """Ensure the agent is properly initialized with current configuration."""
        if not self._initialized or self.llm is None:
            self.llm = llm_service.get_llm()
            self.tools = self._create_tools()
            self.agent_executor = self._create_agent()
            self._initialized = True
    
    def _create_tools(self) -> List[Tool]:
        """Create tools available to the fraud analyst agent."""
        
        def search_fraud_patterns(query: str) -> str:
            """Search for known fraud patterns in the knowledge base."""
            try:
                results = pinecone_service.search_similar(
                    query=query,
                    namespace="fraud_pattern",
                    top_k=5
                )
                if results:
                    return "\n".join([f"- {r['content']} (Score: {r['score']:.3f})" for r in results])
                return "No relevant fraud patterns found."
            except Exception as e:
                return f"Error searching fraud patterns: {e}"
        
        def search_regulations(query: str) -> str:
            """Search for relevant financial regulations."""
            try:
                results = pinecone_service.search_similar(
                    query=query,
                    namespace="regulation",
                    top_k=3
                )
                if results:
                    return "\n".join([f"- {r['content']} (Score: {r['score']:.3f})" for r in results])
                return "No relevant regulations found."
            except Exception as e:
                return f"Error searching regulations: {e}"
        
        def calculate_risk_score(transaction_data: str) -> str:
            """Calculate a risk score based on transaction characteristics."""
            try:
                # Parse transaction data as key:value pairs separated by commas
                # Expected format: "amount:1000,merchant:casino,location:international,time:02:00,user_behavior:unusual"
                data = {}
                if transaction_data:
                    pairs = transaction_data.split(',')
                    for pair in pairs:
                        if ':' in pair:
                            key, value = pair.split(':', 1)
                            key = key.strip()
                            value = value.strip()
                            # Try to convert to appropriate types
                            if key in ['amount']:
                                try:
                                    data[key] = float(value)
                                except ValueError:
                                    data[key] = value
                            else:
                                data[key] = value
                        else:
                            # If no colon, skip this pair
                            continue
                
                risk_factors = []
                score = 0
                
                # Amount-based risk
                amount = data.get('amount', 0)
                if isinstance(amount, str):
                    try:
                        amount = float(amount.replace('$', '').replace(',', ''))
                    except ValueError:
                        amount = 0
                if amount > 10000:
                    score += 30
                    risk_factors.append("High amount transaction")
                elif amount > 5000:
                    score += 15
                    risk_factors.append("Medium-high amount transaction")
                
                # Time-based risk
                time_str = data.get('time', '12:00')
                try:
                    hour = int(time_str.split(':')[0])
                    if hour < 6 or hour > 22:
                        score += 20
                        risk_factors.append("Unusual transaction time")
                except (ValueError, IndexError):
                    pass
                
                # Location-based risk
                location = data.get('location', '').lower()
                if 'international' in location or 'foreign' in location:
                    score += 25
                    risk_factors.append("International transaction")
                
                # Merchant-based risk
                merchant = data.get('merchant', '').lower()
                if any(word in merchant for word in ['casino', 'gambling', 'crypto', 'bitcoin']):
                    score += 35
                    risk_factors.append("High-risk merchant category")
                
                # User behavior risk
                behavior = data.get('user_behavior', '').lower()
                if 'unusual' in behavior or 'first_time' in behavior:
                    score += 20
                    risk_factors.append("Unusual user behavior")
                
                # Determine risk level
                if score >= 70:
                    risk_level = "CRÍTICO"
                elif score >= 50:
                    risk_level = "ALTO"
                elif score >= 30:
                    risk_level = "MEDIO"
                else:
                    risk_level = "BAJO"
                
                return f"Risk Score: {score}/100 - Level: {risk_level}\nRisk Factors: {', '.join(risk_factors) if risk_factors else 'None'}"
                
            except Exception as e:
                return f"Error calculating risk score: {e}"
        
        def get_user_history(user_id: str) -> str:
            """Get user transaction history for context."""
            # This would typically query a database
            # For now, return mock data
            return f"User {user_id} history: 15 transactions in last 30 days, avg amount $250, no previous fraud reports"
        
        return [
            Tool(
                name="search_fraud_patterns",
                description="Search for known fraud patterns and suspicious activities",
                func=search_fraud_patterns
            ),
            Tool(
                name="search_regulations",
                description="Search for relevant financial regulations and compliance requirements",
                func=search_regulations
            ),
            Tool(
                name="calculate_risk_score",
                description="Calculate a risk score based on transaction characteristics",
                func=calculate_risk_score
            ),
            Tool(
                name="get_user_history",
                description="Get user transaction history for additional context",
                func=get_user_history
            )
        ]
    
    def _create_agent(self) -> AgentExecutor:
        """Create the ReAct agent executor."""
        
        prompt = PromptTemplate(
            template="""
            Eres un experto analista de fraudes financieros con acceso a herramientas especializadas.
            Tu objetivo es analizar transacciones y detectar patrones de fraude.

            Tienes acceso a las siguientes herramientas:
            {tools}

            Usa el siguiente formato:

            Question: la pregunta de entrada que debes responder
            Thought: siempre debes pensar en qué hacer
            Action: la acción a tomar, debe ser una de [{tool_names}]
            Action Input: la entrada para la acción
            Observation: el resultado de la acción
            ... (este Thought/Action/Action Input/Observation puede repetirse N veces)
            Thought: ahora sé la respuesta final
            Final Answer: la respuesta final a la pregunta original

            Cuando analices una transacción:
            1. Busca patrones de fraude conocidos
            2. Calcula el puntaje de riesgo
            3. Revisa regulaciones relevantes
            4. Considera el historial del usuario
            5. Proporciona un análisis detallado con recomendaciones

            Question: {input}
            Thought: {agent_scratchpad}
            """,
            input_variables=["input", "agent_scratchpad", "tools", "tool_names"]
        )
        
        agent = create_react_agent(
            llm=self.llm,
            tools=self.tools,
            prompt=prompt
        )
        
        return AgentExecutor(
            agent=agent,
            tools=self.tools,
            verbose=True,
            max_iterations=settings.max_iterations,
            handle_parsing_errors=True
        )
    
    def analyze_transaction(self, transaction_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze a transaction for fraud patterns.
        
        Args:
            transaction_data: Dictionary containing transaction information
            
        Returns:
            Dictionary with analysis results
        """
        try:
            # Ensure agent is initialized with current configuration
            self._ensure_initialized()
            
            self.analysis_count += 1
            
            # Clear conversation history for fresh analysis
            self.clear_history()
            
            # Create analysis query
            query = self._create_analysis_query(transaction_data)
            
            # Add to conversation history
            self.conversation_history.append(HumanMessage(content=query))
            
            # Execute agent analysis
            result = self.agent_executor.invoke({"input": query})
            
            # Add agent response to history
            self.conversation_history.append(AIMessage(content=result["output"]))
            
            # Extract structured information from the analysis
            structured_result = self._extract_structured_analysis(result["output"], transaction_data)
            
            logger.info(f"Fraud analysis completed for transaction {transaction_data.get('id', 'unknown')}")
            
            return structured_result
            
        except Exception as e:
            logger.error(f"Error in fraud analysis: {e}")
            return {
                "error": str(e),
                "analysis": "Error occurred during analysis",
                "risk_level": "UNKNOWN",
                "recommendations": ["Review transaction manually"]
            }
    
    def _create_analysis_query(self, transaction_data: Dict[str, Any]) -> str:
        """Create a query for transaction analysis."""
        query_parts = [
            "Analiza la siguiente transacción para detectar posibles fraudes:",
            "",
            f"ID de Transacción: {transaction_data.get('id', 'N/A')}",
            f"Monto: ${transaction_data.get('amount', 'N/A')}",
            f"Comercio: {transaction_data.get('merchant', 'N/A')}",
            f"Ubicación: {transaction_data.get('location', 'N/A')}",
            f"Hora: {transaction_data.get('time', 'N/A')}",
            f"Usuario: {transaction_data.get('user_id', 'N/A')}",
            f"Comportamiento: {transaction_data.get('user_behavior', 'N/A')}",
            "",
            "Proporciona un análisis completo incluyendo:",
            "1. Patrones de fraude detectados",
            "2. Puntaje de riesgo calculado",
            "3. Regulaciones relevantes",
            "4. Recomendaciones de acción"
        ]
        
        return "\n".join(query_parts)
    
    def _extract_structured_analysis(self, analysis_text: str, transaction_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract structured information from the analysis text."""
        
        # Extract risk level
        risk_level = "MEDIO"  # Default
        if "CRÍTICO" in analysis_text.upper():
            risk_level = "CRÍTICO"
        elif "ALTO" in analysis_text.upper():
            risk_level = "ALTO"
        elif "BAJO" in analysis_text.upper():
            risk_level = "BAJO"
        
        # Extract recommendations
        recommendations = []
        if "bloquear" in analysis_text.lower() or "block" in analysis_text.lower():
            recommendations.append("Considerar bloqueo temporal")
        if "verificar" in analysis_text.lower() or "verify" in analysis_text.lower():
            recommendations.append("Verificación adicional requerida")
        if "aprobar" in analysis_text.lower() or "approve" in analysis_text.lower():
            recommendations.append("Aprobación recomendada")
        
        return {
            "transaction_id": transaction_data.get("id", "unknown"),
            "analysis": analysis_text,
            "risk_level": risk_level,
            "recommendations": recommendations,
            "analyst_id": "fraud_analyst_001",
            "timestamp": datetime.now().isoformat(),
            "analysis_count": self.analysis_count
        }
    
    def get_conversation_history(self) -> List[Dict[str, str]]:
        """Get the conversation history."""
        history = []
        for msg in self.conversation_history:
            if isinstance(msg, HumanMessage):
                history.append({"role": "human", "content": msg.content})
            elif isinstance(msg, AIMessage):
                history.append({"role": "assistant", "content": msg.content})
        return history
    
    def clear_history(self):
        """Clear the conversation history."""
        self.conversation_history = []
        logger.info("Conversation history cleared")

# Global instance
fraud_analyst_agent = FraudAnalystAgent()
