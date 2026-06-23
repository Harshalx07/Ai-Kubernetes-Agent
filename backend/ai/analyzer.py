from typing import Dict, Any
import json
from loguru import logger
from .prompt import PromptBuilder
from .client import LLMClient
from services.events import RealtimeEmitter

class AIAnalyzer:
    """
    Consumes Kubernetes investigation payload, queries the LLM, and produces a structured diagnosis.
    Acts as the Root Cause Analyzer, Fix Recommendation Engine, and Confidence Engine.
    """
    
    @classmethod
    def analyze(cls, evidence: Dict[str, Any], investigation_id: str) -> Dict[str, Any]:
        """
        Sends the evidence to the LLM and parses the response.
        """
        RealtimeEmitter.emit(investigation_id, "AI Reasoning")
        system_prompt = PromptBuilder.SYSTEM_PROMPT
        user_prompt = PromptBuilder.build_user_prompt(evidence)
        
        client = LLMClient()
        response_text = client.generate_response(system_prompt, user_prompt)
        
        if not response_text:
            return cls._fallback_response("Failed to get response from AI reasoning engine.")
            
        try:
            # Clean up the response in case the LLM wrapped it in markdown code blocks
            clean_text = response_text.strip()
            if clean_text.startswith("```json"):
                clean_text = clean_text[7:]
            if clean_text.startswith("```"):
                clean_text = clean_text[3:]
            if clean_text.endswith("```"):
                clean_text = clean_text[:-3]
                
            diagnosis = json.loads(clean_text)
            
            # Validate required fields
            required_keys = ["root_cause", "explanation", "fix", "kubectl_command", "confidence"]
            for key in required_keys:
                if key not in diagnosis:
                    diagnosis[key] = f"Missing field: {key}"
                    
            RealtimeEmitter.emit(investigation_id, "Root Cause Found", "completed", diagnosis)
            return diagnosis
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {response_text}")
            logger.error(f"JSON Error: {str(e)}")
            return cls._fallback_response("AI responded, but output was not valid JSON.")
            
    @classmethod
    def _fallback_response(cls, reason: str) -> Dict[str, Any]:
        """
        Returns a structured fallback if the LLM fails.
        """
        return {
            "root_cause": "AI Analysis Failed",
            "explanation": reason,
            "fix": "Manually inspect the Kubernetes evidence payload.",
            "kubectl_command": "",
            "prevention": "Ensure OPENROUTER_API_KEY is correct and the API is reachable.",
            "confidence": 0
        }
