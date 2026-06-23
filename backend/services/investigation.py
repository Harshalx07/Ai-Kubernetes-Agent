from typing import Dict, Any, Optional
from kubernetes.pods import PodInspector
from kubernetes.logs import LogsCollector
from kubernetes.events import EventsAnalyzer
from kubernetes.deployments import DeploymentInspector
from kubernetes.network import NetworkInspector
from services.events import RealtimeEmitter

class InvestigationService:
    """
    Orchestrates the Kubernetes troubleshooting evidence collection.
    """
    
    @classmethod
    def investigate(cls, investigation_id: str, cluster_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Runs the full suite of investigations.
        """
        RealtimeEmitter.emit(investigation_id, "Checking Pods")
        pods_result = PodInspector.inspect(context=cluster_name)
        
        # Short-circuit if cluster is unreachable (kubectl failed)
        if not pods_result.get("success", True) and "healthy" not in pods_result:
            # wait, PodInspector sets healthy=False and returns error if success=False
            pass
            
        if "healthy" in pods_result and pods_result["healthy"] == False and "error" in pods_result:
            return {
                "short_circuit": True,
                "diagnosis": {
                    "root_cause": "Cluster Unreachable or Kubectl Error",
                    "suggested_fix": f"Unable to connect to Kubernetes cluster '{cluster_name or 'default'}'.\n\nPlease verify:\n- kubeconfig path\n- cluster access\n- kubectl permissions\n\nError details: {pods_result['error']}",
                    "confidence": 100
                }
            }
        
        RealtimeEmitter.emit(investigation_id, "Reading Logs")
        # Only collect logs for pods that are actually problematic
        problematic_pods = pods_result.get("problematic_pods", [])
        logs_result = LogsCollector.collect(problematic_pods, context=cluster_name) if problematic_pods else {}
        
        RealtimeEmitter.emit(investigation_id, "Analyzing Events")
        events_result = EventsAnalyzer.analyze(context=cluster_name)
        
        RealtimeEmitter.emit(investigation_id, "Inspecting Deployments")
        deployments_result = DeploymentInspector.inspect(context=cluster_name)
        
        RealtimeEmitter.emit(investigation_id, "Checking Networking")
        network_result = NetworkInspector.inspect(context=cluster_name)
        
        # Check if cluster is completely healthy
        prob_deployments = deployments_result.get("problematic_deployments", [])
        prob_services = network_result.get("problematic_services", [])
        warnings = events_result.get("warnings", [])
        
        if not problematic_pods and not prob_deployments and not prob_services:
            # Everything looks fine
            return {
                "short_circuit": True,
                "diagnosis": {
                    "root_cause": "No critical Kubernetes issues detected.",
                    "suggested_fix": "Cluster appears healthy. No immediate action required.",
                    "confidence": 100
                }
            }
        
        return {
            "pods": pods_result,
            "logs": logs_result,
            "events": events_result,
            "deployments": deployments_result,
            "network": network_result
        }
