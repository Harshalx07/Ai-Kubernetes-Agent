import os
import httpx
from loguru import logger
from typing import Optional, Dict, Any
import time

class LLMClient:
    """
    HTTPX-based client for OpenRouter.
    """
    
    OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
    
    def __init__(self):
        self.api_key = os.getenv("OPENROUTER_API_KEY")
        self.model = os.getenv("OPENROUTER_MODEL", "meta-llama/llama-3-8b-instruct:free")
        
    def generate_response(self, system_prompt: str, user_prompt: str, retries: int = 2) -> Optional[str]:
        """
        Sends the prompts to OpenRouter and returns the text response.
        Implements timeout handling and simple retries.
        """
        if not self.api_key:
            logger.error("OPENROUTER_API_KEY is not set.")
            return None
            
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/ai-kubernetes-agent", # Required by OpenRouter
            "X-Title": "AI Kubernetes Agent"
        }
        
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "response_format": {"type": "json_object"}
        }
        
        attempt = 0
        while attempt <= retries:
            try:
                logger.info(f"Sending request to OpenRouter (Model: {self.model}, Attempt: {attempt + 1})")
                
                # We use a relatively long timeout as LLMs can be slow
                with httpx.Client(timeout=60.0) as client:
                    response = client.post(
                        self.OPENROUTER_API_URL,
                        headers=headers,
                        json=payload
                    )
                    
                    response.raise_for_status()
                    data = response.json()
                    
                    if "choices" in data and len(data["choices"]) > 0:
                        return data["choices"][0]["message"]["content"]
                    else:
                        logger.error(f"Unexpected response format from OpenRouter: {data}")
                        return None
                        
            except httpx.HTTPStatusError as e:
                logger.error(f"OpenRouter API HTTP error: {e.response.status_code} - {e.response.text}")
            except httpx.RequestError as e:
                logger.error(f"OpenRouter API network error: {str(e)}")
            except Exception as e:
                logger.error(f"Unexpected error calling OpenRouter: {str(e)}")
                
            attempt += 1
            if attempt <= retries:
                logger.warning(f"Retrying OpenRouter API in {2 ** attempt} seconds...")
                time.sleep(2 ** attempt)
                
        logger.error("All retries to OpenRouter failed.")
        return None
