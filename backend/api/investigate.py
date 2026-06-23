from fastapi import APIRouter
from pydantic import BaseModel
from typing import Dict, Any
import logging
from services.investigation import InvestigationService
from ai.analyzer import AIAnalyzer

router = APIRouter()
logger = logging.getLogger(__name__)

class InvestigateResponse(BaseModel):
    diagnosis: Dict[str, Any]

class InvestigateRequest(BaseModel):
    investigation_id: str
    cluster_name: str | None = None

@router.post("", response_model=InvestigateResponse)
@router.post("/", response_model=InvestigateResponse, include_in_schema=False)
async def run_investigation(request: InvestigateRequest):
    """
    Triggers the Kubernetes investigation and AI analysis.
    """
    logger.info(f"Starting Kubernetes Investigation for ID: {request.investigation_id}")
    
    # Step 1: Collect Evidence
    evidence = InvestigationService.investigate(request.investigation_id, request.cluster_name)
    
    if evidence.get("short_circuit"):
        return {
            "diagnosis": evidence["diagnosis"]
        }
    
    # Step 2: AI Reasoning
    diagnosis = AIAnalyzer.analyze(evidence, request.investigation_id)
    
    return {
        "diagnosis": diagnosis
    }
