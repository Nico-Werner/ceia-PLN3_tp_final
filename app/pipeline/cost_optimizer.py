"""
Cost Optimizer - Reduces computational and API costs.

Features:
- Dynamic model selection (lightweight vs full models)
- Result caching
- Context length optimization
- Batching support
- Token limit control
"""
import logging
import hashlib
import json
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from collections import defaultdict

logger = logging.getLogger(__name__)


class CostOptimizer:
    """
    Optimizes costs through various strategies:
    - Caching frequent queries
    - Using lightweight models for simple cases
    - Reducing context length
    - Batching requests
    """
    
    def __init__(self):
        self.cache = {}
        self.cache_ttl = {}
        self.metrics = {
            "cache_hits": 0,
            "cache_misses": 0,
            "lightweight_model_uses": 0,
            "full_model_uses": 0,
            "tokens_saved": 0,
            "api_calls_saved": 0
        }
        self.model_costs = {
            "lightweight": 0.0001,  # Cost per 1k tokens
            "full": 0.001
        }
    
    def should_use_lightweight_model(self, transaction_data: Dict[str, Any]) -> bool:
        """
        Determine if a lightweight model is sufficient.
        
        Criteria:
        - Low amount transactions
        - Domestic transactions
        - Normal user behavior
        - No complex patterns
        """
        try:
            amount = float(transaction_data.get("amount", 0))
            location = transaction_data.get("location", "").lower()
            behavior = transaction_data.get("user_behavior", "").lower()
            initial_risk = transaction_data.get("initial_risk_indicators", [])
            
            # Use lightweight if:
            # 1. Low amount (< 1000)
            # 2. Domestic transaction
            # 3. Normal behavior
            # 4. No initial risk indicators
            
            use_lightweight = (
                amount < 1000 and
                "international" not in location and
                "foreign" not in location and
                "normal" in behavior and
                len(initial_risk) == 0
            )
            
            if use_lightweight:
                self.metrics["lightweight_model_uses"] += 1
                logger.info("Using lightweight model for cost optimization")
            else:
                self.metrics["full_model_uses"] += 1
                logger.info("Using full model for comprehensive analysis")
            
            return use_lightweight
            
        except Exception as e:
            logger.error(f"Error determining model selection: {e}")
            # Default to full model for safety
            self.metrics["full_model_uses"] += 1
            return False
    
    def optimize_context(self, data: Dict[str, Any], max_length: int = 2000) -> Dict[str, Any]:
        """
        Optimize context length to reduce token usage.
        
        Removes or truncates non-essential fields while keeping
        critical information for analysis.
        """
        try:
            original_text = json.dumps(data)
            original_tokens = len(original_text.split())
            
            # Keep only essential fields
            optimized = {
                "id": data.get("id", "unknown"),
                "amount": data.get("amount"),
                "merchant": data.get("merchant", "")[:100],  # Truncate long merchant names
                "location": data.get("location", "")[:50],
                "timestamp": data.get("timestamp"),
                "user_behavior": data.get("user_behavior", "")[:200],
                "initial_risk_indicators": data.get("initial_risk_indicators", [])[:5]
            }
            
            # Add metadata only if it contains risk signals
            metadata = data.get("metadata", {})
            if metadata:
                risk_metadata = {
                    k: v for k, v in metadata.items() 
                    if any(word in str(v).lower() for word in ["risk", "suspicious", "alert", "flag"])
                }
                if risk_metadata:
                    optimized["metadata"] = risk_metadata
            
            optimized_text = json.dumps(optimized)
            optimized_tokens = len(optimized_text.split())
            
            tokens_saved = original_tokens - optimized_tokens
            self.metrics["tokens_saved"] += tokens_saved
            
            logger.info(f"Context optimized: {original_tokens} -> {optimized_tokens} tokens (saved {tokens_saved})")
            
            return optimized
            
        except Exception as e:
            logger.error(f"Error optimizing context: {e}")
            return data
    
    def get_cached_result(self, cache_key: str) -> Optional[Dict[str, Any]]:
        """
        Get cached result if available and not expired.
        """
        try:
            if cache_key in self.cache:
                # Check TTL
                if cache_key in self.cache_ttl:
                    if datetime.utcnow() > self.cache_ttl[cache_key]:
                        # Expired
                        del self.cache[cache_key]
                        del self.cache_ttl[cache_key]
                        self.metrics["cache_misses"] += 1
                        return None
                
                self.metrics["cache_hits"] += 1
                self.metrics["api_calls_saved"] += 1
                logger.info(f"Cache hit for {cache_key}")
                return self.cache[cache_key]
            
            self.metrics["cache_misses"] += 1
            return None
            
        except Exception as e:
            logger.error(f"Error retrieving from cache: {e}")
            return None
    
    def cache_result(self, cache_key: str, result: Dict[str, Any], ttl: int = 3600):
        """
        Cache a result with optional TTL (in seconds).
        """
        try:
            self.cache[cache_key] = result
            self.cache_ttl[cache_key] = datetime.utcnow() + timedelta(seconds=ttl)
            logger.info(f"Cached result for {cache_key} with TTL {ttl}s")
            
        except Exception as e:
            logger.error(f"Error caching result: {e}")
    
    def generate_cache_key(self, *args, **kwargs) -> str:
        """
        Generate a unique cache key from arguments.
        """
        try:
            data = {"args": args, "kwargs": kwargs}
            data_str = json.dumps(data, sort_keys=True)
            return hashlib.md5(data_str.encode()).hexdigest()
            
        except Exception as e:
            logger.error(f"Error generating cache key: {e}")
            return str(hash((args, tuple(kwargs.items()))))
    
    def clear_cache(self):
        """Clear all cached results."""
        self.cache.clear()
        self.cache_ttl.clear()
        logger.info("Cache cleared")
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get cost optimization metrics."""
        cache_hit_rate = 0
        if self.metrics["cache_hits"] + self.metrics["cache_misses"] > 0:
            cache_hit_rate = self.metrics["cache_hits"] / (
                self.metrics["cache_hits"] + self.metrics["cache_misses"]
            )
        
        # Estimate cost savings
        tokens_saved_cost = (self.metrics["tokens_saved"] / 1000) * self.model_costs["full"]
        api_calls_saved_cost = self.metrics["api_calls_saved"] * 0.01  # Assume $0.01 per call
        
        total_lightweight = self.metrics["lightweight_model_uses"]
        total_full = self.metrics["full_model_uses"]
        
        # Cost saved by using lightweight model
        if total_lightweight > 0:
            lightweight_savings = total_lightweight * (
                self.model_costs["full"] - self.model_costs["lightweight"]
            ) * 10  # Assume 10k tokens per analysis
        else:
            lightweight_savings = 0
        
        total_savings = tokens_saved_cost + api_calls_saved_cost + lightweight_savings
        
        return {
            "cache_hit_rate": round(cache_hit_rate, 3),
            "cache_hits": self.metrics["cache_hits"],
            "cache_misses": self.metrics["cache_misses"],
            "api_calls_saved": self.metrics["api_calls_saved"],
            "tokens_saved": self.metrics["tokens_saved"],
            "lightweight_model_uses": self.metrics["lightweight_model_uses"],
            "full_model_uses": self.metrics["full_model_uses"],
            "estimated_cost_savings_usd": round(total_savings, 4)
        }
    
    def batch_requests(self, requests: list, batch_size: int = 10) -> list:
        """
        Batch multiple requests for efficient processing.
        
        Args:
            requests: List of requests to batch
            batch_size: Maximum batch size
            
        Returns:
            List of batches
        """
        batches = []
        for i in range(0, len(requests), batch_size):
            batches.append(requests[i:i + batch_size])
        
        logger.info(f"Created {len(batches)} batches from {len(requests)} requests")
        return batches


# Global cost optimizer instance
cost_optimizer = CostOptimizer()
