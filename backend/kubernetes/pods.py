from typing import Dict, Any, List, Optional
from loguru import logger
from .executor import KubectlExecutor

class PodInspector:
    """
    Inspects pods across namespaces to detect unhealthy states.
    """
    
    UNHEALTHY_STATES = [
        "CrashLoopBackOff",
        "ImagePullBackOff",
        "Pending",
        "Error",
        "OOMKilled",
        "ContainerCreating", # Might be stuck
        "ErrImagePull"
    ]
    
    @classmethod
    def inspect(cls, context: Optional[str] = None) -> Dict[str, Any]:
        """
        Inspects all pods in all namespaces to find any that are not in 'Running' or 'Completed' state.
        Returns a summary of problematic pods.
        """
        logger.info("Inspecting Kubernetes Pods...")
        
        response = KubectlExecutor.run("get pods --all-namespaces -o json", context=context)
        
        if not response["success"]:
            return {
                "healthy": False,
                "error": response["error"],
                "problematic_pods": []
            }
            
        data = response["output"]
        if not data or "items" not in data:
            return {
                "healthy": True,
                "problematic_pods": []
            }
            
        problematic_pods = []
        
        for pod in data["items"]:
            name = pod.get("metadata", {}).get("name", "unknown")
            namespace = pod.get("metadata", {}).get("namespace", "unknown")
            status_obj = pod.get("status", {})
            phase = status_obj.get("phase", "")
            
            # Check container statuses for specific failure reasons
            container_statuses = status_obj.get("containerStatuses", [])
            pod_status = phase
            
            for cs in container_statuses:
                state = cs.get("state", {})
                if "waiting" in state:
                    reason = state["waiting"].get("reason", "")
                    if reason in cls.UNHEALTHY_STATES:
                        pod_status = reason
                        break
                elif "terminated" in state:
                    reason = state["terminated"].get("reason", "")
                    if reason in cls.UNHEALTHY_STATES:
                        pod_status = reason
                        break
            
            if pod_status in cls.UNHEALTHY_STATES:
                problematic_pods.append({
                    "name": name,
                    "namespace": namespace,
                    "status": pod_status
                })
                
        return {
            "healthy": len(problematic_pods) == 0,
            "problematic_pods": problematic_pods
        }
