from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from api.investigate import router as investigate_router
from api.clusters import router as clusters_router

app = FastAPI(
    title="AI Kubernetes Agent API",
    description="Backend for the AI Kubernetes Troubleshooting Agent",
    version="0.1.0",
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For dev purposes
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(investigate_router, prefix="/investigate", tags=["investigate"])
app.include_router(clusters_router, prefix="/clusters", tags=["clusters"])

@app.on_event("startup")
async def startup_event():
    logger.info("Starting up AI Kubernetes Agent Backend")

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "ai-kubernetes-agent"
    }
