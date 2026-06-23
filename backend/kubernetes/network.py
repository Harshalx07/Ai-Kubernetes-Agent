from typing import Dict, Any, List, Optional
from .executor import KubectlExecutor

class NetworkInspector:
    """
    Inspects services and endpoints for networking issues.
    """
    
    @classmethod
    def inspect(cls, context: Optional[str] = None) -> Dict[str, Any]:
        """
        Checks all services and endpoints to find missing backing pods or selector mismatches.
        """
        svc_response = KubectlExecutor.run("get svc -A -o json", context=context)
        ep_response = KubectlExecutor.run("get endpoints -A -o json", context=context)
        
        if not svc_response["success"] or not ep_response["success"]:
            return {
                "success": False,
                "error": svc_response.get("error") or ep_response.get("error"),
                "problematic_services": []
            }
            
        services_data = svc_response.get("output", {})
        endpoints_data = ep_response.get("output", {})
        
        if not services_data or "items" not in services_data:
            return {
                "success": True,
                "problematic_services": []
            }
            
        # Build a map of endpoints by namespace/name
        endpoints_map = {}
        if endpoints_data and "items" in endpoints_data:
            for ep in endpoints_data["items"]:
                ns = ep.get("metadata", {}).get("namespace", "")
                name = ep.get("metadata", {}).get("name", "")
                if ns and name:
                    endpoints_map[f"{ns}/{name}"] = ep
                    
        problematic_services = []
        
        for svc in services_data["items"]:
            ns = svc.get("metadata", {}).get("namespace", "unknown")
            name = svc.get("metadata", {}).get("name", "unknown")
            
            # Skip kubernetes internal service
            if ns == "default" and name == "kubernetes":
                continue
                
            spec = svc.get("spec", {})
            svc_type = spec.get("type", "")
            
            # Skip ExternalName services as they don't have endpoints
            if svc_type == "ExternalName":
                continue
                
            selector = spec.get("selector")
            
            # Only check services that have a selector defined
            if selector:
                ep = endpoints_map.get(f"{ns}/{name}")
                has_endpoints = False
                
                if ep and "subsets" in ep:
                    for subset in ep["subsets"]:
                        if "addresses" in subset and len(subset["addresses"]) > 0:
                            has_endpoints = True
                            break
                            
                if not has_endpoints:
                    problematic_services.append({
                        "name": name,
                        "namespace": ns,
                        "type": svc_type,
                        "issue": "Service has no active endpoints (pods matching selector may be crashing or not exist)"
                    })
                    
        return {
            "success": True,
            "problematic_services": problematic_services
        }
