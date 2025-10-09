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
                # Parse transaction data - try key:value format first, then fallback to positional
                data = {}
                if ':' in transaction_data:
                    # Key:value format
                    pairs = transaction_data.split(',')
                    for pair in pairs:
                        if ':' in pair:
                            key, value = pair.split(':', 1)
                            key = key.strip().lower()
                            value = value.strip()
                            # Try to convert to appropriate types
                            if key in ['amount', 'monto']:
                                try:
                                    data['amount'] = float(value.replace('$', '').replace(',', ''))
                                except ValueError:
                                    data['amount'] = value
                            elif key in ['time', 'hora']:
                                data['time'] = value
                            elif key in ['location', 'ubicacion']:
                                data['location'] = value
                            elif key in ['merchant', 'comercio']:
                                data['merchant'] = value
                            elif key in ['user_behavior', 'comportamiento']:
                                data['user_behavior'] = value
                            else:
                                data[key] = value
                else:
                    # Positional format: id, amount, merchant, location, time, user_id, user_behavior
                    parts = [p.strip() for p in transaction_data.split(',')]
                    if len(parts) >= 6:
                        try:
                            data['amount'] = float(parts[1].replace('$', '').replace(',', ''))
                        except (ValueError, IndexError):
                            data['amount'] = 0
                        data['merchant'] = parts[2] if len(parts) > 2 else ''
                        data['location'] = parts[3] if len(parts) > 3 else ''
                        data['time'] = parts[4] if len(parts) > 4 else '12:00'
                        data['user_behavior'] = parts[6] if len(parts) > 6 else ''
                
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
                    risk_factors.append("Transacción de alto monto")
                elif amount > 5000:
                    score += 15
                    risk_factors.append("Transacción de monto medio-alto")
                
                # Time-based risk
                time_str = data.get('time', '12:00')
                try:
                    hour = int(time_str.split(':')[0])
                    if hour < 6 or hour > 22:
                        score += 20
                        risk_factors.append("Transacción en horario inusual")
                except (ValueError, IndexError):
                    pass
                
                # Location-based risk
                location = data.get('location', '').lower()
                if 'international' in location or 'internacional' in location or 'foreign' in location or 'extranjero' in location:
                    score += 25
                    risk_factors.append("Transacción internacional")
                
                # Merchant-based risk
                merchant = data.get('merchant', '').lower()
                if any(word in merchant for word in ['casino', 'gambling', 'crypto', 'bitcoin', 'criptomoneda']):
                    score += 35
                    risk_factors.append("Comercio de alto riesgo")
                
                # User behavior risk
                behavior = data.get('user_behavior', '').lower()
                if 'unusual' in behavior or 'inusual' in behavior or 'first_time' in behavior or 'primera_vez' in behavior:
                    score += 20
                    risk_factors.append("Comportamiento inusual del usuario")
                
                # Determine risk level
                if score >= 70:
                    risk_level = "CRÍTICO"
                elif score >= 50:
                    risk_level = "ALTO"
                elif score >= 30:
                    risk_level = "MEDIO"
                else:
                    risk_level = "BAJO"
                
                return f"Puntaje de riesgo: {score}/100 - Nivel: {risk_level}\nFactores de riesgo: {', '.join(risk_factors) if risk_factors else 'Ninguno'}"
                
            except Exception as e:
                return f"Error calculando puntaje de riesgo: {e}"
        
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

            DEBES usar la herramienta calculate_risk_score para calcular el puntaje de riesgo basado en las características de la transacción.
            El análisis debe incluir el resultado exacto de esta herramienta.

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
            2. OBLIGATORIAMENTE usa calculate_risk_score para calcular el puntaje de riesgo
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
            self._ensure_initialized()
            
            self.analysis_count += 1
            
            # Clear conversation history for fresh analysis
            # We needed to use this since we were having issues with context being used wrongly and trying to return previous results when using new ones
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
        # Format data for calculate_risk_score tool
        risk_data = f"monto:{transaction_data.get('amount', 0)},comercio:{transaction_data.get('merchant', '')},ubicacion:{transaction_data.get('location', '')},hora:{transaction_data.get('time', '')},comportamiento:{transaction_data.get('user_behavior', '')}"
        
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
            f"Datos para cálculo de riesgo: {risk_data}",
            "",
            "Proporciona un análisis completo incluyendo:",
            "1. Patrones de fraude detectados",
            "2. Puntaje de riesgo calculado (usa la herramienta calculate_risk_score)",
            "3. Regulaciones relevantes",
            "4. Recomendaciones de acción"
        ]
        
        return "\n".join(query_parts)
    
    def _extract_structured_analysis(self, analysis_text: str, transaction_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract structured information from the analysis text."""
        
        # Extract risk level by parsing the risk score section
        risk_level = "MEDIO"
        import re
        
        # Look for pattern like "Puntaje de riesgo: X/100 - Nivel: LEVEL" or "Risk Score: X/100 - Nivel: LEVEL"
        risk_score_match = re.search(r'(?:Puntaje de riesgo|Risk Score):\s*(\d+)/100\s*-\s*(?:Nivel|Level):\s*(\w+)', analysis_text, re.IGNORECASE)
        if risk_score_match:
            score = int(risk_score_match.group(1))
            level_text = risk_score_match.group(2).upper()
            if level_text in ["BAJO", "LOW"]:
                risk_level = "BAJO"
            elif level_text in ["MEDIO", "MEDIUM"]:
                risk_level = "MEDIO"
            elif level_text in ["ALTO", "HIGH"]:
                risk_level = "ALTO"
            elif level_text in ["CRÍTICO", "CRITICAL"]:
                risk_level = "CRÍTICO"
        else:
            # Fallback to old method if pattern not found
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
        
        # Create decision summary based on risk level
        if risk_level == "CRÍTICO":
            decision = "RECHAZAR: Riesgo crítico detectado. Se recomienda rechazar la transacción inmediatamente."
        elif risk_level == "ALTO":
            decision = "REVISAR: Alto riesgo identificado. Requiere revisión manual y verificación adicional antes de cualquier acción."
        elif risk_level == "MEDIO":
            decision = "MONITOREAR: Riesgo medio. Aprobar la transacción pero con monitoreo adicional de futuras actividades."
        else:  # BAJO
            decision = "APROBAR: Riesgo bajo. La transacción puede proceder normalmente sin restricciones adicionales."
        
        # Create summary analysis including decision and key findings
        summary_analysis = f"{decision}\n\nAnálisis detallado:\n{analysis_text}"
        
        return {
            "transaction_id": transaction_data.get("id", "unknown"),
            "analysis": summary_analysis,
            "risk_level": risk_level,
            "recommendations": recommendations,
            "analyst_id": "fraud_analyst_001",
            "timestamp": datetime.now().isoformat(),
            "analysis_count": self.analysis_count
        }
    
    # We use this to check for previous conversations if needed and reduce consumption of tokens from models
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
