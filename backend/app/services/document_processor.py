"""
Document processing service - orchestrates document upload and processing
"""
import os
import uuid
from typing import Dict, Any
from pathlib import Path
import structlog

from app.config import settings
from app.utils.text_extraction import extract_text
from app.utils.chunking import create_chunker
from app.services.embeddings import get_embedding_service
from app.services.vector_store import get_vector_store
from app.database.db import SessionLocal, Document, DocumentStatusEnum
from datetime import datetime

logger = structlog.get_logger()


class DocumentProcessor:
    """Handles end-to-end document processing"""

    def __init__(self):
        self.chunker = create_chunker(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap
        )
        self.embedding_service = get_embedding_service()
        self.vector_store = get_vector_store()

    async def process_document(
        self,
        file_path: str,
        filename: str,
        file_type: str,
        file_size: int
    ) -> Dict[str, Any]:
        """
        Process a document: extract text, chunk, embed, and store

        Args:
            file_path: Path to the uploaded file
            filename: Original filename
            file_type: File extension
            file_size: File size in bytes

        Returns:
            Document metadata
        """
        document_id = str(uuid.uuid4())

        logger.info(
            "processing_document",
            document_id=document_id,
            filename=filename,
            file_type=file_type
        )

        # Create database record
        db = SessionLocal()
        try:
            db_document = Document(
                id=document_id,
                filename=filename,
                file_type=file_type,
                file_size=file_size,
                status=DocumentStatusEnum.PROCESSING
            )
            db.add(db_document)
            db.commit()

            # Step 1: Extract text
            extraction_result = extract_text(file_path, file_type)
            text = extraction_result['text']
            pages = extraction_result.get('pages')

            if not text.strip():
                raise ValueError("No text content found in document")

            # Step 2: Chunk text
            base_metadata = {
                'document_id': document_id,
                'filename': filename,
                'file_type': file_type
            }

            if pages:
                # Chunk with page information
                chunks = self.chunker.chunk_with_pages(
                    pages=pages,
                    document_id=document_id,
                    base_metadata=base_metadata
                )
            else:
                # Chunk without page information
                chunks = self.chunker.chunk_text(
                    text=text,
                    document_id=document_id,
                    metadata=base_metadata
                )

            if not chunks:
                raise ValueError("No chunks created from document")

            # Step 3: Generate embeddings
            chunks_with_embeddings = self.embedding_service.embed_documents(chunks)

            # Step 4: Store in vector database
            self.vector_store.add_documents(chunks_with_embeddings)

            # Update database record
            db_document.status = DocumentStatusEnum.READY
            db_document.num_chunks = len(chunks)
            db.commit()

            logger.info(
                "document_processed_successfully",
                document_id=document_id,
                num_chunks=len(chunks)
            )

            return {
                'document_id': document_id,
                'filename': filename,
                'file_type': file_type,
                'file_size': file_size,
                'num_chunks': len(chunks),
                'status': 'ready'
            }

        except Exception as e:
            # Update database with error
            db_document.status = DocumentStatusEnum.FAILED
            db_document.error_message = str(e)
            db.commit()

            logger.error(
                "document_processing_failed",
                document_id=document_id,
                filename=filename,
                error=str(e)
            )

            # Clean up file
            if os.path.exists(file_path):
                os.remove(file_path)

            raise

        finally:
            db.close()

    def get_document(self, document_id: str) -> Dict[str, Any]:
        """Get document metadata"""
        db = SessionLocal()
        try:
            db_document = db.query(Document).filter(Document.id == document_id).first()
            if not db_document:
                raise ValueError(f"Document not found: {document_id}")

            return {
                'id': db_document.id,
                'filename': db_document.filename,
                'file_type': db_document.file_type,
                'file_size': db_document.file_size,
                'upload_date': db_document.upload_date.isoformat(),
                'num_chunks': db_document.num_chunks,
                'status': db_document.status.value,
                'error_message': db_document.error_message
            }
        finally:
            db.close()

    def list_documents(self) -> Dict[str, Any]:
        """List all documents"""
        db = SessionLocal()
        try:
            documents = db.query(Document).order_by(Document.upload_date.desc()).all()

            doc_list = []
            for doc in documents:
                doc_list.append({
                    'id': doc.id,
                    'filename': doc.filename,
                    'file_type': doc.file_type,
                    'file_size': doc.file_size,
                    'upload_date': doc.upload_date.isoformat(),
                    'num_chunks': doc.num_chunks,
                    'status': doc.status.value,
                    'error_message': doc.error_message
                })

            return {
                'documents': doc_list,
                'total': len(doc_list)
            }
        finally:
            db.close()

    def delete_document(self, document_id: str) -> bool:
        """Delete a document and its chunks"""
        db = SessionLocal()
        try:
            # Get document
            db_document = db.query(Document).filter(Document.id == document_id).first()
            if not db_document:
                raise ValueError(f"Document not found: {document_id}")

            # Delete from vector store
            self.vector_store.delete_document(document_id)

            # Delete file if it exists
            file_path = os.path.join(settings.upload_dir, f"{document_id}_{db_document.filename}")
            if os.path.exists(file_path):
                os.remove(file_path)

            # Delete from database
            db.delete(db_document)
            db.commit()

            logger.info("document_deleted", document_id=document_id)
            return True

        except Exception as e:
            logger.error("document_deletion_failed", document_id=document_id, error=str(e))
            raise
        finally:
            db.close()


# Global document processor instance
_document_processor = None


def get_document_processor() -> DocumentProcessor:
    """Get or create the global document processor instance"""
    global _document_processor
    if _document_processor is None:
        _document_processor = DocumentProcessor()
    return _document_processor
