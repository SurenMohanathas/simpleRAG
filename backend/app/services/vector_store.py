"""
Vector store service using ChromaDB
"""
from typing import List, Dict, Any, Optional
import chromadb
from chromadb.config import Settings
import structlog
from app.config import settings

logger = structlog.get_logger()


class VectorStore:
    """Vector store for storing and searching document embeddings"""

    def __init__(self):
        """Initialize ChromaDB client and collection"""
        self.client = chromadb.Client(
            Settings(
                persist_directory=settings.chroma_persist_dir,
                anonymized_telemetry=False
            )
        )

        # Create or get the collection
        self.collection = self.client.get_or_create_collection(
            name="documents",
            metadata={"hnsw:space": "cosine"}  # Use cosine similarity
        )

        logger.info(
            "vector_store_initialized",
            persist_dir=settings.chroma_persist_dir,
            collection_name="documents"
        )

    def add_documents(self, documents: List[Dict[str, Any]]) -> None:
        """
        Add documents with embeddings to the vector store

        Args:
            documents: List of document chunks with embeddings
                Each document should have: chunk_id, text, embedding, metadata
        """
        if not documents:
            logger.warning("no_documents_to_add")
            return

        ids = [doc['chunk_id'] for doc in documents]
        embeddings = [doc['embedding'] for doc in documents]
        texts = [doc['text'] for doc in documents]
        metadatas = [doc.get('metadata', {}) for doc in documents]

        # Ensure metadata is JSON serializable
        metadatas = [self._sanitize_metadata(m) for m in metadatas]

        try:
            self.collection.add(
                ids=ids,
                embeddings=embeddings,
                documents=texts,
                metadatas=metadatas
            )

            logger.info(
                "documents_added_to_vector_store",
                num_documents=len(documents)
            )

        except Exception as e:
            logger.error(
                "failed_to_add_documents",
                num_documents=len(documents),
                error=str(e)
            )
            raise

    def search(
        self,
        query_embedding: List[float],
        top_k: int = 5,
        filter_dict: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for similar documents

        Args:
            query_embedding: Query vector
            top_k: Number of results to return
            filter_dict: Optional metadata filter

        Returns:
            List of search results with documents and scores
        """
        try:
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                where=filter_dict,
                include=["documents", "metadatas", "distances"]
            )

            # Format results
            search_results = []
            for i in range(len(results['ids'][0])):
                result = {
                    'chunk_id': results['ids'][0][i],
                    'text': results['documents'][0][i],
                    'metadata': results['metadatas'][0][i],
                    'score': 1 - results['distances'][0][i],  # Convert distance to similarity
                }
                search_results.append(result)

            logger.info(
                "search_completed",
                num_results=len(search_results),
                top_k=top_k
            )

            return search_results

        except Exception as e:
            logger.error("search_failed", error=str(e))
            raise

    def delete_document(self, document_id: str) -> None:
        """
        Delete all chunks for a document

        Args:
            document_id: ID of the document to delete
        """
        try:
            # Get all chunks for this document
            results = self.collection.get(
                where={"document_id": document_id}
            )

            if results['ids']:
                self.collection.delete(ids=results['ids'])
                logger.info(
                    "document_deleted_from_vector_store",
                    document_id=document_id,
                    num_chunks=len(results['ids'])
                )
            else:
                logger.warning(
                    "document_not_found_in_vector_store",
                    document_id=document_id
                )

        except Exception as e:
            logger.error(
                "delete_document_failed",
                document_id=document_id,
                error=str(e)
            )
            raise

    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about the vector store"""
        count = self.collection.count()
        return {
            "total_chunks": count,
            "collection_name": self.collection.name
        }

    def _sanitize_metadata(self, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """
        Sanitize metadata to ensure it's JSON serializable for ChromaDB

        Args:
            metadata: Original metadata dict

        Returns:
            Sanitized metadata dict
        """
        sanitized = {}
        for key, value in metadata.items():
            # ChromaDB supports: str, int, float, bool
            if isinstance(value, (str, int, float, bool)):
                sanitized[key] = value
            elif value is None:
                continue  # Skip None values
            else:
                # Convert other types to string
                sanitized[key] = str(value)
        return sanitized


# Global vector store instance
_vector_store = None


def get_vector_store() -> VectorStore:
    """Get or create the global vector store instance"""
    global _vector_store
    if _vector_store is None:
        _vector_store = VectorStore()
    return _vector_store
