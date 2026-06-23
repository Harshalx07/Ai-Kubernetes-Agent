from typing import Dict, Any, List, Optional
from .executor import KubectlExecutor

class EventsAnalyzer:
    """
    Analyzes Kubernetes events to identify cluster warnings.
    """
    
    WARNING_REASONS = [
        "FailedScheduling",
        "BackOff",
        "FailedMount",
        "FailedPull",
        "ErrImagePull",
        "Unhealthy"
    ]
    
    @classmethod
    def analyze(cls, context: Optional[str] = None) -> Dict[str, Any]:
        """
        Retrieves warning events and summarizes them.
        """
        response = KubectlExecutor.run("get events -A -o json", context=context)
        
        if not response["success"]:
            return {
                "success": False,
                "error": response["error"],
                "warnings": []
            }
            
        data = response["output"]
        if not data or "items" not in data:
            return {
                "success": True,
                "warnings": []
            }
            
        warnings = []
        
        for event in data["items"]:
            if event.get("type") == "Warning":
                reason = event.get("reason", "")
                if reason in cls.WARNING_REASONS:
                    warnings.append({
                        "namespace": event.get("involvedObject", {}).get("namespace", "unknown"),
                        "kind": event.get("involvedObject", {}).get("kind", "unknown"),
                        "name": event.get("involvedObject", {}).get("name", "unknown"),
                        "reason": reason,
                        "message": event.get("message", ""),
                        "count": event.get("count", 1)
                    })
                    
        return {
            "success": True,
            "warnings": warnings
        }
