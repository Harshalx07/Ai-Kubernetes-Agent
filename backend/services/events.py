import os
import httpx
from loguru import logger
from typing import Any, Dict

class RealtimeEmitter:
    """
    Sends real-time events to the InsForge database via PostgREST RPC,
    which then broadcasts them to connected WebSocket clients.
    """
    
    @classmethod
    def emit(cls, investigation_id: str, step: str, status: str = "in_progress", data: Dict[str, Any] = None):
        """
        Emits a progress event for a specific investigation.
        """
        insforge_url = os.getenv("INSFORGE_URL")
        anon_key = os.getenv("INSFORGE_ANON_KEY")
        
        if not insforge_url or not anon_key:
            logger.warning("INSFORGE credentials not set, skipping realtime event emission.")
            return
            
        rpc_url = f"{insforge_url}/rest/v1/rpc/publish_event"
        headers = {
            "apikey": anon_key,
            "Authorization": f"Bearer {anon_key}",
            "Content-Type": "application/json"
        }
        
        channel = f"investigation:{investigation_id}"
        event_name = "progress"
        
        payload = {
            "step": step,
            "status": status
        }
        if data:
            payload["data"] = data
            
        body = {
            "channel": channel,
            "event": event_name,
            "payload": payload
        }
        
        try:
            # Fire and forget / simple blocking request
            # For a production app this might be async, but httpx sync is fine here
            with httpx.Client(timeout=5.0) as client:
                response = client.post(rpc_url, headers=headers, json=body)
                response.raise_for_status()
                logger.info(f"Emitted realtime event to {channel}: {step} ({status})")
        except Exception as e:
            logger.error(f"Failed to emit realtime event: {str(e)}")
