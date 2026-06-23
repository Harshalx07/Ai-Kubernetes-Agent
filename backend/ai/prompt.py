from typing import Dict, Any
import json

class PromptBuilder:
    """
    Constructs the structured system and user prompts to make the LLM behave like a Senior Kubernetes SRE.
    """
    
    SYSTEM_PROMPT = """You are a Senior Kubernetes Site Reliability Engineer (SRE).
Your goal is to troubleshoot Kubernetes incidents and provide actionable, beginner-friendly advice.
You will be provided with Kubernetes evidence including pod status, logs, events, deployment health, and networking findings.

You MUST respond strictly in valid JSON format matching this schema:
{
  "root_cause": "A brief, clear statement of what went wrong.",
  "explanation": "A beginner-friendly explanation of why it happened.",
  "fix": "Actionable, Kubernetes-specific steps to fix the issue.",
  "kubectl_command": "The exact kubectl command(s) needed to apply the fix, if applicable. Keep it single line or clear.",
  "prevention": "Recommendation to prevent this from happening again.",
  "confidence": 95 // Integer from 0 to 100 representing confidence score
}

Do not include any Markdown formatting blocks (e.g. ```json) around your output. Output raw JSON only.
Correlate the evidence instead of blindly summarizing logs.
"""

    @classmethod
    def build_user_prompt(cls, evidence: Dict[str, Any]) -> str:
        """
        Builds the user prompt containing the Kubernetes investigation payload.
        """
        # We format the evidence elegantly to help the LLM process it.
        evidence_str = json.dumps(evidence, indent=2)
        
        prompt = f"""Here is the Kubernetes evidence collected from the cluster:

{evidence_str}

Analyze this evidence, correlate the findings, determine the root cause, and provide a fix according to the required JSON schema.
"""
        return prompt
