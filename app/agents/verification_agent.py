"""
Verification Agent - Specialized in verifying and validating fraud analyses.
"""
import logging
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
from langchain.agents import Tool, AgentExecutor, create_react_agent
from langchain.prompts import PromptTemplate
from langchain.schema import BaseMessage, HumanMessage, AIMessage
from app.services.rag_service import rag_service
from app.services.pinecone_service import pinecone_service
from app.services.llm_service import llm_service
from app.config import settings

logger = logging.getLogger(__name__)

class VerificationAgent:
    """Agent specialized in verifying fraud analyses and providing quality assurance."""
    
    def __init__(self):
        self.llm = None
        self.tools = None
        self.agent_executor = None
        self.conversation_history: List[BaseMessage] = []
        self.verification_count = 0
        self.quality_metrics = {
            "accuracy_scores": [],
            "completeness_scores": [],
            "consistency_scores": [],
            "total_verifications": 0
        }
        self._initialized = False
    
    def _ensure_initialized(self):
        """Ensure the agent is properly initialized with current configuration."""
        if not self._initialized or self.llm is None:
            self.llm = llm_service.get_llm()
            self.tools = self._create_tools()
            self.agent_executor = self._create_agent()
            self._initialized = True
    
    def _create_tools(self) -> List[Tool]:
        """Create tools available to the verification agent."""
        
        def cross_reference_analysis(analysis_text: str) -> str:
            """Cross-reference the analysis with known fraud patterns."""
            try:
                # Extract key terms from analysis
                key_terms = self._extract_key_terms(analysis_text)
                
                results = []
                for term in key_terms:
                    search_results = pinecone_service.search_similar(
                        query=term,
                        namespace="fraud_pattern",
                        top_k=3
                    )
                    results.extend(search_results)
                
                if results:
                    # Remove duplicates and sort by score
                    unique_results = {}
                    for r in results:
                        if r['content'] not in unique_results:
                            unique_results[r['content']] = r['score']
                    
                    sorted_results = sorted(unique_results.items(), key=lambda x: x[1], reverse=True)
                    return "\n".join([f"- {content} (Score: {score:.3f})" for content, score in sorted_results[:5]])
                
                return "No cross-references found for the analysis terms."
                
            except Exception as e:
                return f"Error in cross-reference: {e}"
        
        def validate_risk_assessment(risk_data: str) -> str:
            """Validate the risk assessment methodology."""
            try:
                # Parse risk data
                data = eval(risk_data) if isinstance(risk_data, str) else risk_data
                
                validation_points = []
                score = 0
                
                # Check if risk level is properly justified
                risk_level = data.get('risk_level', '').upper()
                analysis = data.get('analysis', '').lower()
                
                if risk_level == "CRÍTICO":
                    if any(word in analysis for word in ['bloquear', 'urgente', 'sospechoso', 'fraude']):
                        score += 25
                        validation_points.append("✓ Critical risk properly justified")
                    else:
                        score -= 10
                        validation_points.append("✗ Critical risk not well justified")
                
                elif risk_level == "ALTO":
                    if any(word in analysis for word in ['alto', 'riesgo', 'verificar', 'monitorear']):
                        score += 20
                        validation_points.append("✓ High risk properly justified")
                    else:
                        score -= 5
                        validation_points.append("✗ High risk justification could be stronger")
                
                # Check for completeness
                required_elements = ['monto', 'comercio', 'ubicación', 'tiempo']
                missing_elements = [elem for elem in required_elements if elem not in analysis]
                
                if not missing_elements:
                    score += 20
                    validation_points.append("✓ All required elements analyzed")
                else:
                    score -= len(missing_elements) * 5
                    validation_points.append(f"✗ Missing elements: {', '.join(missing_elements)}")
                
                # Check for specific recommendations
                if any(word in analysis for word in ['recomend', 'suger', 'acción']):
                    score += 15
                    validation_points.append("✓ Specific recommendations provided")
                else:
                    score -= 10
                    validation_points.append("✗ No specific recommendations found")
                
                # Normalize score to 0-100
                final_score = max(0, min(100, score + 50))
                
                return f"Validation Score: {final_score}/100\nValidation Points:\n" + "\n".join(validation_points)
                
            except Exception as e:
                return f"Error validating risk assessment: {e}"
        
        def check_consistency_patterns(analysis_text: str) -> str:
            """Check for consistency with established fraud patterns."""
            try:
                # Search for similar analyses
                similar_analyses = pinecone_service.search_similar(
                    query=analysis_text,
                    namespace="analysis_history",
                    top_k=5
                )
                
                if not similar_analyses:
                    return "No similar analyses found for consistency check."
                
                consistency_score = 0
                consistency_points = []
                
                # Check risk level consistency
                current_risk = self._extract_risk_level(analysis_text)
                similar_risks = [self._extract_risk_level(analysis['content']) for analysis in similar_analyses]
                
                risk_consistency = sum(1 for risk in similar_risks if risk == current_risk) / len(similar_risks)
                consistency_score += risk_consistency * 40
                consistency_points.append(f"Risk level consistency: {risk_consistency:.2f}")
                
                # Check recommendation consistency
                current_recs = self._extract_recommendations(analysis_text)
                similar_recs = [self._extract_recommendations(analysis['content']) for analysis in similar_analyses]
                
                rec_consistency = 0
                for similar_rec in similar_recs:
                    if any(rec in similar_rec for rec in current_recs):
                        rec_consistency += 1
                
                if similar_recs:
                    rec_consistency = rec_consistency / len(similar_recs)
                    consistency_score += rec_consistency * 30
                    consistency_points.append(f"Recommendation consistency: {rec_consistency:.2f}")
                
                # Check methodology consistency
                methodology_score = 0.8  # Assume good methodology for now
                consistency_score += methodology_score * 30
                consistency_points.append(f"Methodology consistency: {methodology_score:.2f}")
                
                return f"Consistency Score: {consistency_score:.1f}/100\nConsistency Points:\n" + "\n".join(consistency_points)
                
            except Exception as e:
                return f"Error checking consistency: {e}"
        
        def generate_quality_report(verification_data: str) -> str:
            """Generate a comprehensive quality report."""
            try:
                data = eval(verification_data) if isinstance(verification_data, str) else verification_data
                
                report_parts = [
                    "=== QUALITY ASSURANCE REPORT ===",
                    f"Timestamp: {datetime.now().isoformat()}",
                    f"Verification ID: {data.get('verification_id', 'N/A')}",
                    "",
                    "SCORES:",
                    f"- Accuracy: {data.get('accuracy_score', 'N/A')}/10",
                    f"- Completeness: {data.get('completeness_score', 'N/A')}/10",
                    f"- Consistency: {data.get('consistency_score', 'N/A')}/10",
                    "",
                    "OVERALL ASSESSMENT:",
                ]
                
                # Calculate overall score
                accuracy = data.get('accuracy_score', 5)
                completeness = data.get('completeness_score', 5)
                consistency = data.get('consistency_score', 5)
                
                overall_score = (accuracy + completeness + consistency) / 3
                
                if overall_score >= 8:
                    assessment = "EXCELLENT - Analysis meets high quality standards"
                elif overall_score >= 6:
                    assessment = "GOOD - Analysis is acceptable with minor improvements needed"
                elif overall_score >= 4:
                    assessment = "FAIR - Analysis needs significant improvements"
                else:
                    assessment = "POOR - Analysis requires major revision"
                
                report_parts.append(assessment)
                report_parts.append(f"Overall Score: {overall_score:.1f}/10")
                
                # Add recommendations
                report_parts.extend([
                    "",
                    "RECOMMENDATIONS:",
                    data.get('recommendations', 'No specific recommendations available')
                ])
                
                return "\n".join(report_parts)
                
            except Exception as e:
                return f"Error generating quality report: {e}"
        
        return [
            Tool(
                name="cross_reference_analysis",
                description="Cross-reference the analysis with known fraud patterns and cases",
                func=cross_reference_analysis
            ),
            Tool(
                name="validate_risk_assessment",
                description="Validate the risk assessment methodology and justification",
                func=validate_risk_assessment
            ),
            Tool(
                name="check_consistency_patterns",
                description="Check consistency with established fraud analysis patterns",
                func=check_consistency_patterns
            ),
            Tool(
                name="generate_quality_report",
                description="Generate a comprehensive quality assurance report",
                func=generate_quality_report
            )
        ]
    
    def _create_agent(self) -> AgentExecutor:
        """Create the ReAct agent executor for verification."""
        
        prompt = PromptTemplate(
            template="""
            Eres un verificador experto de análisis de fraudes financieros. Tu objetivo es 
            verificar la calidad, precisión y consistencia de los análisis de fraude.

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

            Cuando verifiques un análisis:
            1. Verifica la precisión del análisis
            2. Evalúa la completitud de la información
            3. Revisa la consistencia con patrones conocidos
            4. Valida la metodología de evaluación de riesgo
            5. Genera un reporte de calidad
            6. Proporciona recomendaciones de mejora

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
    
    def verify_analysis(self, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Verify a fraud analysis for quality and accuracy.
        
        Args:
            analysis_data: Dictionary containing the analysis to verify
            
        Returns:
            Dictionary with verification results
        """
        try:
            # Ensure agent is initialized with current configuration
            self._ensure_initialized()
            
            self.verification_count += 1
            
            # Clear conversation history for fresh verification
            self.clear_history()
            
            # Create verification query
            query = self._create_verification_query(analysis_data)
            
            # Add to conversation history
            self.conversation_history.append(HumanMessage(content=query))
            
            # Execute agent verification
            result = self.agent_executor.invoke({"input": query})
            
            # Add agent response to history
            self.conversation_history.append(AIMessage(content=result["output"]))
            
            # Extract structured verification results
            structured_result = self._extract_structured_verification(result["output"], analysis_data)
            
            # Update quality metrics
            self._update_quality_metrics(structured_result)
            
            logger.info(f"Verification completed for analysis {analysis_data.get('transaction_id', 'unknown')}")
            
            return structured_result
            
        except Exception as e:
            logger.error(f"Error in verification: {e}")
            return {
                "error": str(e),
                "verification": "Error occurred during verification",
                "decision": "REQUIERE_MÁS_INFORMACIÓN",
                "accuracy_score": 0,
                "completeness_score": 0,
                "consistency_score": 0
            }
    
    def _create_verification_query(self, analysis_data: Dict[str, Any]) -> str:
        """Create a query for analysis verification."""
        query_parts = [
            "Verifica la calidad del siguiente análisis de fraude:",
            "",
            f"ID de Transacción: {analysis_data.get('transaction_id', 'N/A')}",
            f"Análisis: {analysis_data.get('analysis', 'N/A')}",
            f"Nivel de Riesgo: {analysis_data.get('risk_level', 'N/A')}",
            f"Recomendaciones: {', '.join(analysis_data.get('recommendations', []))}",
            f"Analista: {analysis_data.get('analyst_id', 'N/A')}",
            f"Timestamp: {analysis_data.get('timestamp', 'N/A')}",
            "",
            "Evalúa:",
            "1. Precisión del análisis (1-10)",
            "2. Completitud de la información (1-10)",
            "3. Consistencia con patrones conocidos (1-10)",
            "4. Justificación del nivel de riesgo",
            "5. Calidad de las recomendaciones",
            "6. Decisión final: APROBAR, RECHAZAR, REQUIERE_MÁS_INFORMACIÓN"
        ]
        
        return "\n".join(query_parts)
    
    def _extract_structured_verification(self, verification_text: str, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract structured information from the verification text."""
        
        # Extract scores
        accuracy_score = self._extract_score(verification_text, "accuracy", "precisión")
        completeness_score = self._extract_score(verification_text, "completeness", "completitud")
        consistency_score = self._extract_score(verification_text, "consistency", "consistencia")
        
        # Extract decision
        decision = "REQUIERE_MÁS_INFORMACIÓN"  # Default
        if "aprobar" in verification_text.lower() or "approve" in verification_text.lower():
            decision = "APROBAR"
        elif "rechazar" in verification_text.lower() or "reject" in verification_text.lower():
            decision = "RECHAZAR"
        
        # Extract recommendations
        recommendations = self._extract_verification_recommendations(verification_text)
        
        return {
            "verification_id": f"ver_{self.verification_count}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "transaction_id": analysis_data.get("transaction_id", "unknown"),
            "verification": verification_text,
            "decision": decision,
            "accuracy_score": accuracy_score,
            "completeness_score": completeness_score,
            "consistency_score": consistency_score,
            "recommendations": recommendations,
            "verifier_id": "verification_agent_001",
            "timestamp": datetime.now().isoformat(),
            "verification_count": self.verification_count
        }
    
    def _extract_score(self, text: str, english_term: str, spanish_term: str) -> int:
        """Extract a score from the verification text."""
        import re
        
        # Look for patterns like "Accuracy: 8/10" or "Precisión: 7/10"
        patterns = [
            rf"{english_term}.*?(\d+)/10",
            rf"{spanish_term}.*?(\d+)/10",
            rf"(\d+)/10.*?{english_term}",
            rf"(\d+)/10.*?{spanish_term}"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return int(match.group(1))
        
        return 5  # Default score
    
    def _extract_verification_recommendations(self, text: str) -> List[str]:
        """Extract recommendations from verification text."""
        recommendations = []
        
        if "mejorar" in text.lower() or "improve" in text.lower():
            recommendations.append("Mejorar análisis")
        if "revisar" in text.lower() or "review" in text.lower():
            recommendations.append("Revisar metodología")
        if "ampliar" in text.lower() or "expand" in text.lower():
            recommendations.append("Ampliar información")
        if "validar" in text.lower() or "validate" in text.lower():
            recommendations.append("Validar datos")
        
        return recommendations if recommendations else ["Análisis aceptable"]
    
    def _extract_key_terms(self, text: str) -> List[str]:
        """Extract key terms from analysis text."""
        # Simple keyword extraction
        keywords = []
        text_lower = text.lower()
        
        fraud_terms = ['fraude', 'sospechoso', 'riesgo', 'bloqueo', 'verificar', 'patrón']
        for term in fraud_terms:
            if term in text_lower:
                keywords.append(term)
        
        return keywords[:5]  # Limit to 5 keywords
    
    def _extract_risk_level(self, text: str) -> str:
        """Extract risk level from text."""
        text_upper = text.upper()
        if "CRÍTICO" in text_upper:
            return "CRÍTICO"
        elif "ALTO" in text_upper:
            return "ALTO"
        elif "MEDIO" in text_upper:
            return "MEDIO"
        elif "BAJO" in text_upper:
            return "BAJO"
        return "MEDIO"
    
    def _extract_recommendations(self, text: str) -> List[str]:
        """Extract recommendations from text."""
        recommendations = []
        text_lower = text.lower()
        
        if "bloquear" in text_lower:
            recommendations.append("bloquear")
        if "verificar" in text_lower:
            recommendations.append("verificar")
        if "aprobar" in text_lower:
            recommendations.append("aprobar")
        if "monitorear" in text_lower:
            recommendations.append("monitorear")
        
        return recommendations
    
    def _update_quality_metrics(self, verification_result: Dict[str, Any]):
        """Update internal quality metrics."""
        self.quality_metrics["accuracy_scores"].append(verification_result.get("accuracy_score", 5))
        self.quality_metrics["completeness_scores"].append(verification_result.get("completeness_score", 5))
        self.quality_metrics["consistency_scores"].append(verification_result.get("consistency_score", 5))
        self.quality_metrics["total_verifications"] += 1
        
        # Keep only last 100 scores
        for key in ["accuracy_scores", "completeness_scores", "consistency_scores"]:
            if len(self.quality_metrics[key]) > 100:
                self.quality_metrics[key] = self.quality_metrics[key][-100:]
    
    def get_quality_metrics(self) -> Dict[str, Any]:
        """Get current quality metrics."""
        if not self.quality_metrics["total_verifications"]:
            return {"message": "No verifications performed yet"}
        
        return {
            "total_verifications": self.quality_metrics["total_verifications"],
            "average_accuracy": sum(self.quality_metrics["accuracy_scores"]) / len(self.quality_metrics["accuracy_scores"]),
            "average_completeness": sum(self.quality_metrics["completeness_scores"]) / len(self.quality_metrics["completeness_scores"]),
            "average_consistency": sum(self.quality_metrics["consistency_scores"]) / len(self.quality_metrics["consistency_scores"]),
            "overall_quality": (
                sum(self.quality_metrics["accuracy_scores"]) +
                sum(self.quality_metrics["completeness_scores"]) +
                sum(self.quality_metrics["consistency_scores"])
            ) / (3 * len(self.quality_metrics["accuracy_scores"]))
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
        logger.info("Verification conversation history cleared")

# Global instance
verification_agent = VerificationAgent()
