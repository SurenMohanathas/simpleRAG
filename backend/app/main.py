from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
import structlog

# Configure structured logging
structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer()
    ]
)

logger = structlog.get_logger()

# Create FastAPI app
app = FastAPI(
    title="Simple RAG API",
    description="Document-based RAG application with Claude LLM",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    logger.info("application_startup", port=settings.port)
    # TODO: Initialize vector DB connection
    # TODO: Initialize database connection


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("application_shutdown")
    # TODO: Close database connections


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "message": "Simple RAG API is running",
        "version": "1.0.0"
    }


@app.get("/health")
async def health():
    """Detailed health check"""
    return {
        "status": "healthy",
        "services": {
            "api": "operational",
            # TODO: Add vector DB status
            # TODO: Add database status
        }
    }


# Import and include routers
# TODO: Uncomment when routers are implemented
# from app.routers import documents, chat
# app.include_router(documents.router, prefix="/api/documents", tags=["documents"])
# app.include_router(chat.router, prefix="/api/chat", tags=["chat"])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=True
    )
