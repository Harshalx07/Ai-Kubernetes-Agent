from typing import Dict, Any, List, Optional
from .executor import KubectlExecutor

class DeploymentInspector:
    """
    Inspects deployments to detect unavailability and rollout failures.
    """
    
    @classmethod
    def inspect(cls, context: Optional[str] = None) -> Dict[str, Any]:
        """
        Inspects all deployments across namespaces to find replicas mismatch.
        """
        response = KubectlExecutor.run("get deployments -A -o json", context=context)
        
        if not response["success"]:
            return {
                "healthy": False,
                "error": response["error"],
                "unhealthy_deployments": []
            }
            
        data = response["output"]
        if not data or "items" not in data:
            return {
                "healthy": True,
                "unhealthy_deployments": []
            }
            
        unhealthy_deployments = []
        
        for dep in data["items"]:
            name = dep.get("metadata", {}).get("name", "unknown")
            namespace = dep.get("metadata", {}).get("namespace", "unknown")
            
            status = dep.get("status", {})
            spec = dep.get("spec", {})
            
            desired_replicas = spec.get("replicas", 1)
            available_replicas = status.get("availableReplicas", 0)
            unavailable_replicas = status.get("unavailableReplicas", 0)
            
            conditions = status.get("conditions", [])
            
            reasons = []
            
            # Check replica mismatches
            if available_replicas < desired_replicas:
                reasons.append(f"Expected {desired_replicas} replicas, but only {available_replicas} are available.")
                
            if unavailable_replicas > 0:
                reasons.append(f"{unavailable_replicas} replicas are unavailable.")
                
            # Check conditions for Progressing or Available failures
            for cond in conditions:
                if cond.get("type") == "Progressing" and cond.get("status") == "False":
                    reasons.append(f"Rollout failed: {cond.get('reason', 'Unknown reason')}")
                if cond.get("type") == "Available" and cond.get("status") == "False":
                    reasons.append(f"Deployment unavailable: {cond.get('reason', 'Unknown reason')}")
                    
            if reasons:
                unhealthy_deployments.append({
                    "name": name,
                    "namespace": namespace,
                    "reasons": reasons
                })
                
        return {
            "healthy": len(unhealthy_deployments) == 0,
            "unhealthy_deployments": unhealthy_deployments
        }
