from fastapi import FastAPI
import structlog
from app.utils.config import settings

# Configure structured logging
structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer()
    ],
    logger_factory=structlog.PrintLoggerFactory(),
)

app = FastAPI(title="Spike AI Backend")

@app.get("/health")
async def health_check():
    """
    Health check endpoint to verify service status.
    """
    return {
        "status": "healthy",
        "service": "spike-ai-backend",
        "config": {
            "llm_enabled": settings.LLM_ENABLED,
            "port": settings.PORT
        }
    }

@app.post("/query")
async def query_endpoint(query_request: dict):
    """
    Main query endpoint routed via Orchestrator.
    """
    from app.agents.orchestrator import orchestrator
    return await orchestrator.route_request(query_request)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.HOST, port=settings.PORT)
