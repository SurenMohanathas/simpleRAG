from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from enum import Enum


class DocumentStatus(str, Enum):
    """Document processing status"""
    PROCESSING = "processing"
    READY = "ready"
    FAILED = "failed"


class DocumentUploadResponse(BaseModel):
    """Response for document upload"""
    document_id: str
    filename: str
    file_type: str
    file_size: int
    status: DocumentStatus
    upload_date: datetime


class DocumentMetadata(BaseModel):
    """Document metadata"""
    id: str
    filename: str
    file_type: str
    file_size: int
    upload_date: datetime
    num_chunks: Optional[int] = None
    status: DocumentStatus
    error_message: Optional[str] = None


class DocumentList(BaseModel):
    """List of documents"""
    documents: list[DocumentMetadata]
    total: int


class DocumentChunk(BaseModel):
    """Chunk of document text"""
    chunk_id: str
    document_id: str
    text: str
    metadata: dict
    embedding: Optional[list[float]] = None


class SearchResult(BaseModel):
    """Search result with document chunk"""
    chunk_id: str
    document_id: str
    document_name: str
    text: str
    score: float
    metadata: dict = Field(default_factory=dict)
