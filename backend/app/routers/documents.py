"""
Document management API endpoints
"""
import os
import uuid
from typing import List
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
import structlog

from app.config import settings
from app.models.document import (
    DocumentUploadResponse,
    DocumentMetadata,
    DocumentList,
    DocumentStatus
)
from app.services.document_processor import get_document_processor

logger = structlog.get_logger()

router = APIRouter()

# Allowed file extensions
ALLOWED_EXTENSIONS = {'.pdf', '.docx', '.txt', '.md'}


def validate_file(file: UploadFile) -> tuple[str, str]:
    """
    Validate uploaded file

    Returns:
        (file_type, error_message)
    """
    # Check file extension
    filename = file.filename.lower()
    file_ext = os.path.splitext(filename)[1]

    if file_ext not in ALLOWED_EXTENSIONS:
        return None, f"File type not supported. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"

    # Check file size (will be checked during upload)
    if file.size and file.size > settings.max_file_size:
        max_mb = settings.max_file_size / (1024 * 1024)
        return None, f"File too large. Maximum size: {max_mb}MB"

    return file_ext[1:], None  # Return extension without dot


async def save_upload_file(file: UploadFile, document_id: str) -> str:
    """
    Save uploaded file to disk

    Returns:
        Path to saved file
    """
    # Ensure upload directory exists
    os.makedirs(settings.upload_dir, exist_ok=True)

    # Create unique filename
    file_path = os.path.join(
        settings.upload_dir,
        f"{document_id}_{file.filename}"
    )

    # Save file
    content = await file.read()

    # Check size after reading
    if len(content) > settings.max_file_size:
        raise ValueError("File too large")

    with open(file_path, "wb") as f:
        f.write(content)

    return file_path


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...)
):
    """
    Upload a document for processing

    - **file**: Document file (PDF, DOCX, TXT, or MD)

    Returns document metadata with processing status
    """
    logger.info("document_upload_started", filename=file.filename)

    # Validate file
    file_type, error = validate_file(file)
    if error:
        logger.warning("file_validation_failed", filename=file.filename, error=error)
        raise HTTPException(status_code=400, detail=error)

    document_id = str(uuid.uuid4())

    try:
        # Save file
        file_path = await save_upload_file(file, document_id)
        file_size = os.path.getsize(file_path)

        logger.info(
            "file_saved",
            document_id=document_id,
            filename=file.filename,
            file_size=file_size
        )

        # Process document in background
        processor = get_document_processor()

        # For now, process synchronously (can be made async later)
        result = await processor.process_document(
            file_path=file_path,
            filename=file.filename,
            file_type=file_type,
            file_size=file_size
        )

        from datetime import datetime

        return DocumentUploadResponse(
            document_id=result['document_id'],
            filename=result['filename'],
            file_type=result['file_type'],
            file_size=result['file_size'],
            status=DocumentStatus.READY,
            upload_date=datetime.now()
        )

    except Exception as e:
        logger.error(
            "document_upload_failed",
            filename=file.filename,
            error=str(e)
        )
        raise HTTPException(status_code=500, detail=f"Failed to process document: {str(e)}")


@router.get("", response_model=DocumentList)
async def list_documents():
    """
    Get list of all uploaded documents

    Returns list of document metadata
    """
    try:
        processor = get_document_processor()
        result = processor.list_documents()

        documents = [
            DocumentMetadata(**doc)
            for doc in result['documents']
        ]

        return DocumentList(
            documents=documents,
            total=result['total']
        )

    except Exception as e:
        logger.error("list_documents_failed", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to list documents")


@router.get("/{document_id}", response_model=DocumentMetadata)
async def get_document(document_id: str):
    """
    Get document metadata by ID

    - **document_id**: Document UUID

    Returns document metadata
    """
    try:
        processor = get_document_processor()
        doc = processor.get_document(document_id)

        return DocumentMetadata(**doc)

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error("get_document_failed", document_id=document_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get document")


@router.delete("/{document_id}")
async def delete_document(document_id: str):
    """
    Delete a document and all its chunks

    - **document_id**: Document UUID

    Returns success status
    """
    try:
        processor = get_document_processor()
        processor.delete_document(document_id)

        return {"success": True, "message": "Document deleted successfully"}

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error("delete_document_failed", document_id=document_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to delete document")
