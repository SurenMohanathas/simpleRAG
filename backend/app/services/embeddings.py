"""
Embeddings service for generating vector embeddings
"""
from typing import List
import structlog
from app.config import settings

logger = structlog.get_logger()


class EmbeddingService:
    """Service for generating text embeddings"""

    def __init__(self):
        """Initialize embedding service based on configuration"""
        self.provider = self._detect_provider()
        self.client = self._initialize_client()

    def _detect_provider(self) -> str:
        """Detect which embedding provider to use"""
        if settings.voyage_api_key:
            return "voyage"
        elif settings.openai_api_key:
            return "openai"
        else:
            raise ValueError(
                "No embedding provider configured. "
                "Set either VOYAGE_API_KEY or OPENAI_API_KEY"
            )

    def _initialize_client(self):
        """Initialize the embedding client"""
        if self.provider == "voyage":
            import voyageai
            logger.info("embedding_provider", provider="voyage")
            return voyageai.Client(api_key=settings.voyage_api_key)
        elif self.provider == "openai":
            from openai import OpenAI
            logger.info("embedding_provider", provider="openai")
            return OpenAI(api_key=settings.openai_api_key)

    def embed_text(self, text: str) -> List[float]:
        """
        Generate embedding for a single text

        Args:
            text: Text to embed

        Returns:
            Embedding vector
        """
        if not text or not text.strip():
            raise ValueError("Text cannot be empty")

        try:
            if self.provider == "voyage":
                result = self.client.embed(
                    texts=[text],
                    model="voyage-2"  # or voyage-large-2-instruct for better quality
                )
                return result.embeddings[0]

            elif self.provider == "openai":
                response = self.client.embeddings.create(
                    input=text,
                    model="text-embedding-3-small"  # or text-embedding-3-large
                )
                return response.data[0].embedding

        except Exception as e:
            logger.error(
                "embedding_generation_failed",
                provider=self.provider,
                error=str(e)
            )
            raise

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for multiple texts

        Args:
            texts: List of texts to embed

        Returns:
            List of embedding vectors
        """
        if not texts:
            return []

        # Filter out empty texts
        valid_texts = [t for t in texts if t and t.strip()]
        if not valid_texts:
            raise ValueError("No valid texts to embed")

        logger.info(
            "generating_embeddings",
            provider=self.provider,
            num_texts=len(valid_texts)
        )

        try:
            if self.provider == "voyage":
                result = self.client.embed(
                    texts=valid_texts,
                    model="voyage-2"
                )
                embeddings = result.embeddings

            elif self.provider == "openai":
                response = self.client.embeddings.create(
                    input=valid_texts,
                    model="text-embedding-3-small"
                )
                embeddings = [item.embedding for item in response.data]

            logger.info(
                "embeddings_generated",
                num_embeddings=len(embeddings),
                dimension=len(embeddings[0]) if embeddings else 0
            )

            return embeddings

        except Exception as e:
            logger.error(
                "batch_embedding_failed",
                provider=self.provider,
                num_texts=len(valid_texts),
                error=str(e)
            )
            raise

    def embed_documents(self, documents: List[dict]) -> List[dict]:
        """
        Generate embeddings for document chunks

        Args:
            documents: List of document chunk dicts with 'text' field

        Returns:
            Same documents with 'embedding' field added
        """
        texts = [doc['text'] for doc in documents]
        embeddings = self.embed_batch(texts)

        # Add embeddings to documents
        for doc, embedding in zip(documents, embeddings):
            doc['embedding'] = embedding

        return documents


# Global embedding service instance
_embedding_service = None


def get_embedding_service() -> EmbeddingService:
    """Get or create the global embedding service instance"""
    global _embedding_service
    if _embedding_service is None:
        _embedding_service = EmbeddingService()
    return _embedding_service
