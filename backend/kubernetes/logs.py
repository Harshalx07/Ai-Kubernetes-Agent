from typing import Dict, Any, List, Optional
from loguru import logger
from .executor import KubectlExecutor

class LogsCollector:
    """
    Collects and filters logs for problematic pods.
    """
    
    FAILURE_KEYWORDS = [
        "exception",
        "error",
        "fail",
        "connection refused",
        "timeout",
        "missing",
        "not found",
        "unauthorized",
        "fatal",
        "panic"
    ]
    
    @classmethod
    def collect(cls, problematic_pods: List[Dict[str, Any]], tail_lines: int = 50, context: Optional[str] = None) -> Dict[str, Any]:
        """
        Collects the last N lines of logs for each problematic pod.
        """
        logger.info(f"Collecting logs for {len(problematic_pods)} problematic pods...")
        
        logs_data = {}
        for pod in problematic_pods:
            name = pod["name"]
            namespace = pod["namespace"]
            
            logger.debug(f"Fetching logs for pod: {name} in namespace: {namespace}")
            # Get logs for all containers in the pod
            response = KubectlExecutor.run(f"logs {name} --all-containers --tail={tail_lines}", namespace=namespace, context=context)
            
            pod_key = f"{namespace}/{name}"
            if not response["success"]:
                logs_data[pod_key] = {
                    "raw_logs": None,
                    "errors_found": [response["error"]]
                }
                continue
                
            raw_logs = response["output"]
            if not isinstance(raw_logs, str):
                raw_logs = str(raw_logs)
                
            # Filter for relevant errors
            errors_found = []
            for line in raw_logs.splitlines():
                lower_line = line.lower()
                if any(keyword in lower_line for keyword in cls.FAILURE_KEYWORDS):
                    errors_found.append(line.strip())
                    
            # Keep it concise
            logs_data[pod_key] = {
                "errors_found": errors_found[:10] # Max 10 error lines
            }
            
        return logs_data
