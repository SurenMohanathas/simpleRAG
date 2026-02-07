"""
Text chunking utilities for document processing
"""
from typing import List, Dict, Any
from langchain.text_splitter import RecursiveCharacterTextSplitter
import structlog

logger = structlog.get_logger()


class DocumentChunker:
    """Handles document chunking with configurable parameters"""

    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        """
        Initialize chunker

        Args:
            chunk_size: Maximum size of each chunk in characters
            chunk_overlap: Number of characters to overlap between chunks
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""],
            keep_separator=True
        )

    def chunk_text(
        self,
        text: str,
        document_id: str,
        metadata: Dict[str, Any] = None
    ) -> List[Dict[str, Any]]:
        """
        Chunk text into smaller pieces

        Args:
            text: Text to chunk
            document_id: ID of the parent document
            metadata: Optional metadata to attach to chunks

        Returns:
            List of chunks with metadata
        """
        if not text or not text.strip():
            logger.warning("empty_text_for_chunking", document_id=document_id)
            return []

        metadata = metadata or {}

        # Split text into chunks
        chunks = self.text_splitter.split_text(text)

        logger.info(
            "text_chunked",
            document_id=document_id,
            num_chunks=len(chunks),
            avg_chunk_size=sum(len(c) for c in chunks) / len(chunks) if chunks else 0
        )

        # Create chunk objects with metadata
        chunk_objects = []
        for i, chunk_text in enumerate(chunks):
            chunk_obj = {
                'chunk_id': f"{document_id}_chunk_{i}",
                'document_id': document_id,
                'text': chunk_text,
                'chunk_index': i,
                'metadata': {
                    **metadata,
                    'chunk_index': i,
                    'total_chunks': len(chunks)
                }
            }
            chunk_objects.append(chunk_obj)

        return chunk_objects

    def chunk_with_pages(
        self,
        pages: List[Dict[str, Any]],
        document_id: str,
        base_metadata: Dict[str, Any] = None
    ) -> List[Dict[str, Any]]:
        """
        Chunk text while preserving page information

        Args:
            pages: List of page objects with 'page_number' and 'text'
            document_id: ID of the parent document
            base_metadata: Base metadata to attach to all chunks

        Returns:
            List of chunks with page metadata
        """
        base_metadata = base_metadata or {}
        all_chunks = []

        for page_info in pages:
            page_number = page_info['page_number']
            page_text = page_info['text']

            if not page_text.strip():
                continue

            # Create metadata for this page
            page_metadata = {
                **base_metadata,
                'page_number': page_number
            }

            # Chunk the page text
            page_chunks = self.chunk_text(
                text=page_text,
                document_id=document_id,
                metadata=page_metadata
            )

            all_chunks.extend(page_chunks)

        # Update chunk IDs to be globally unique
        for i, chunk in enumerate(all_chunks):
            chunk['chunk_id'] = f"{document_id}_chunk_{i}"
            chunk['chunk_index'] = i
            chunk['metadata']['total_chunks'] = len(all_chunks)

        logger.info(
            "pages_chunked",
            document_id=document_id,
            num_pages=len(pages),
            total_chunks=len(all_chunks)
        )

        return all_chunks


def create_chunker(chunk_size: int = 1000, chunk_overlap: int = 200) -> DocumentChunker:
    """Factory function to create a DocumentChunker"""
    return DocumentChunker(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
