"""
Pipeline Monitoring - Track and monitor pipeline execution.

Features:
- Stage-level timing
- Pipeline success/failure tracking
- Performance metrics
- Bottleneck detection
"""
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
from collections import defaultdict
import time

logger = logging.getLogger(__name__)


class PipelineMonitor:
    """
    Monitor and track pipeline execution for observability.
    """
    
    def __init__(self):
        self.active_pipelines = {}
        self.completed_pipelines = []
        self.stage_timings = defaultdict(list)
        self.metrics = {
            "total_pipelines": 0,
            "successful_pipelines": 0,
            "failed_pipelines": 0,
            "average_processing_time": 0
        }
    
    def start_pipeline(self, pipeline_id: str, transaction_data: Dict[str, Any]):
        """Start monitoring a new pipeline."""
        self.active_pipelines[pipeline_id] = {
            "start_time": time.time(),
            "transaction_id": transaction_data.get("id"),
            "current_stage": "initialization",
            "stages": {},
            "status": "running"
        }
        self.metrics["total_pipelines"] += 1
        logger.info(f"Started monitoring pipeline {pipeline_id}")
    
    def update_stage(self, pipeline_id: str, stage_name: str):
        """Update the current stage of a pipeline."""
        if pipeline_id in self.active_pipelines:
            self.active_pipelines[pipeline_id]["current_stage"] = stage_name
            self.active_pipelines[pipeline_id]["stages"][stage_name] = {
                "start_time": time.time(),
                "status": "running"
            }
    
    def record_stage_time(self, pipeline_id: str, stage_name: str, duration: float):
        """Record the time taken for a pipeline stage."""
        if pipeline_id in self.active_pipelines:
            if stage_name in self.active_pipelines[pipeline_id]["stages"]:
                self.active_pipelines[pipeline_id]["stages"][stage_name].update({
                    "duration": duration,
                    "status": "completed"
                })
                
                # Track globally for analytics
                self.stage_timings[stage_name].append(duration)
                
                logger.debug(f"Pipeline {pipeline_id} - {stage_name}: {duration:.3f}s")
    
    def complete_pipeline(self, pipeline_id: str, status: str, result: Any):
        """Mark a pipeline as completed."""
        if pipeline_id in self.active_pipelines:
            pipeline = self.active_pipelines[pipeline_id]
            total_time = time.time() - pipeline["start_time"]
            
            pipeline.update({
                "status": status,
                "end_time": time.time(),
                "total_duration": total_time,
                "result_summary": self._summarize_result(result)
            })
            
            # Move to completed
            self.completed_pipelines.append(pipeline)
            del self.active_pipelines[pipeline_id]
            
            # Update metrics
            if status == "success":
                self.metrics["successful_pipelines"] += 1
            else:
                self.metrics["failed_pipelines"] += 1
            
            # Update average processing time
            self._update_average_processing_time()
            
            logger.info(
                f"Pipeline {pipeline_id} completed with status {status} "
                f"in {total_time:.2f}s"
            )
    
    def get_efficiency(self, pipeline_id: str) -> Dict[str, Any]:
        """Get efficiency metrics for a pipeline."""
        pipeline = None
        
        # Check active pipelines
        if pipeline_id in self.active_pipelines:
            pipeline = self.active_pipelines[pipeline_id]
        else:
            # Check completed pipelines
            for p in self.completed_pipelines:
                if p.get("transaction_id") == pipeline_id or pipeline_id in str(p):
                    pipeline = p
                    break
        
        if not pipeline:
            return {"error": "Pipeline not found"}
        
        stages = pipeline.get("stages", {})
        total_time = pipeline.get("total_duration", 0)
        
        # Calculate stage percentages
        stage_breakdown = {}
        for stage_name, stage_data in stages.items():
            duration = stage_data.get("duration", 0)
            percentage = (duration / total_time * 100) if total_time > 0 else 0
            stage_breakdown[stage_name] = {
                "duration": round(duration, 3),
                "percentage": round(percentage, 2)
            }
        
        # Identify bottleneck
        bottleneck = max(
            stages.items(), 
            key=lambda x: x[1].get("duration", 0)
        ) if stages else (None, None)
        
        return {
            "total_duration": round(total_time, 3),
            "stage_breakdown": stage_breakdown,
            "bottleneck_stage": bottleneck[0] if bottleneck[0] else "unknown",
            "status": pipeline.get("status", "unknown")
        }
    
    def get_global_metrics(self) -> Dict[str, Any]:
        """Get global monitoring metrics."""
        
        # Calculate average stage times
        avg_stage_times = {}
        for stage_name, timings in self.stage_timings.items():
            if timings:
                avg_stage_times[stage_name] = round(sum(timings) / len(timings), 3)
        
        # Success rate
        total = self.metrics["total_pipelines"]
        success_rate = (
            self.metrics["successful_pipelines"] / total * 100 
            if total > 0 else 0
        )
        
        return {
            "total_pipelines_processed": self.metrics["total_pipelines"],
            "successful_pipelines": self.metrics["successful_pipelines"],
            "failed_pipelines": self.metrics["failed_pipelines"],
            "success_rate_percent": round(success_rate, 2),
            "average_processing_time_seconds": self.metrics["average_processing_time"],
            "active_pipelines": len(self.active_pipelines),
            "average_stage_times": avg_stage_times,
            "slowest_stage": self._get_slowest_stage()
        }
    
    def _update_average_processing_time(self):
        """Update the average processing time metric."""
        if self.completed_pipelines:
            total_time = sum(
                p.get("total_duration", 0) 
                for p in self.completed_pipelines
            )
            self.metrics["average_processing_time"] = round(
                total_time / len(self.completed_pipelines), 3
            )
    
    def _get_slowest_stage(self) -> Dict[str, Any]:
        """Identify the slowest stage across all pipelines."""
        if not self.stage_timings:
            return {"stage": "unknown", "average_time": 0}
        
        slowest = max(
            self.stage_timings.items(),
            key=lambda x: sum(x[1]) / len(x[1]) if x[1] else 0
        )
        
        avg_time = sum(slowest[1]) / len(slowest[1]) if slowest[1] else 0
        
        return {
            "stage": slowest[0],
            "average_time": round(avg_time, 3)
        }
    
    def _summarize_result(self, result: Any) -> Dict[str, Any]:
        """Create a summary of the pipeline result."""
        if isinstance(result, dict):
            return {
                "status": result.get("status", "unknown"),
                "has_error": "error" in result
            }
        return {"type": type(result).__name__}
    
    def get_active_pipelines_status(self) -> List[Dict[str, Any]]:
        """Get status of all active pipelines."""
        return [
            {
                "pipeline_id": pid,
                "current_stage": p.get("current_stage"),
                "elapsed_time": round(time.time() - p.get("start_time", 0), 2),
                "transaction_id": p.get("transaction_id")
            }
            for pid, p in self.active_pipelines.items()
        ]
    
    def reset_metrics(self):
        """Reset all metrics (useful for testing)."""
        self.active_pipelines.clear()
        self.completed_pipelines.clear()
        self.stage_timings.clear()
        self.metrics = {
            "total_pipelines": 0,
            "successful_pipelines": 0,
            "failed_pipelines": 0,
            "average_processing_time": 0
        }
        logger.info("Pipeline monitor metrics reset")


# Global pipeline monitor instance
pipeline_monitor = PipelineMonitor()
