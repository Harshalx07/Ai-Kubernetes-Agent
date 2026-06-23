from fastapi import APIRouter
from pydantic import BaseModel
from typing import List
import subprocess
from loguru import logger

router = APIRouter()

class ClusterResponse(BaseModel):
    clusters: List[str]
    debug: str = ""

@router.get("", response_model=ClusterResponse)
@router.get("/", response_model=ClusterResponse, include_in_schema=False)
async def get_clusters():
    """
    Returns a list of all Kubernetes contexts available on the local machine.
    """
    try:
        import os
        env = os.environ.copy()
        env["PATH"] = f"/opt/homebrew/bin:/usr/local/bin:{env.get('PATH', '')}"

        result = subprocess.run(
            "kubectl config get-contexts -o name",
            shell=True,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            env=env
        )
        # Split by newline and remove empty strings
        clusters = [c.strip() for c in result.stdout.strip().split("\n") if c.strip()]
        return {"clusters": clusters, "debug": result.stdout}
    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to get clusters: {e.stderr}")
        return {"clusters": [], "debug": e.stderr}
    except Exception as e:
        logger.error(f"Exception getting clusters: {str(e)}")
        return {"clusters": [], "debug": str(e)}
