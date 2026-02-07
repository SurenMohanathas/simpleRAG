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
    from app.database.db import init_db
    from app.services.vector_store import get_vector_store
    from app.services.embeddings import get_embedding_service
    import os

    logger.info("application_startup", port=settings.port)

    # Initialize database
    init_db()
    logger.info("database_initialized")

    # Create upload directory
    os.makedirs(settings.upload_dir, exist_ok=True)
    logger.info("upload_directory_created", path=settings.upload_dir)

    # Initialize vector store
    get_vector_store()
    logger.info("vector_store_initialized")

    # Initialize embedding service
    get_embedding_service()
    logger.info("embedding_service_initialized")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("application_shutdown")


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
    from app.services.vector_store import get_vector_store

    try:
        vector_store = get_vector_store()
        stats = vector_store.get_collection_stats()
        vector_status = "operational"
    except Exception as e:
        stats = {}
        vector_status = "error"
        logger.error("health_check_vector_store_error", error=str(e))

    return {
        "status": "healthy",
        "services": {
            "api": "operational",
            "vector_store": vector_status,
            "database": "operational"
        },
        "stats": stats
    }


# Import and include routers
from app.routers import documents
app.include_router(documents.router, prefix="/api/documents", tags=["documents"])
# TODO: Uncomment when chat router is implemented
# from app.routers import chat
# app.include_router(chat.router, prefix="/api/chat", tags=["chat"])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=True
    )
