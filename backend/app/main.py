from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

from .models import HealthResponse
from .routes import crafts_router, ai_router

# Create FastAPI app
app = FastAPI(
    title="Back to Traditional API",
    description="Backend API for traditional craft knowledge preservation platform",
    version="1.0.0"
)

# Configure CORS
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:5174,http://localhost:4173").split(",")
CORS_ORIGINS = [origin.strip() for origin in CORS_ORIGINS if origin.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

# Include routers
app.include_router(crafts_router)
app.include_router(ai_router)


@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        timestamp=datetime.now().isoformat(),
        version="1.0.0"
    )


@app.get("/api/health/rag")
def rag_health_check():
    """Check RAG service health and configuration"""
    from .services import get_ai_service
    
    ai_service = get_ai_service()
    rag_health = ai_service.health_check()
    
    return {
        "timestamp": datetime.now().isoformat(),
        "rag_status": rag_health
    }


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Back to Traditional API",
        "version": "1.0.0",
        "docs": "/docs"
    }


if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("PORT", 8000))
    host = os.getenv("HOST", "0.0.0.0")
    
    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        reload=True
    )
