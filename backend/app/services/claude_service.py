"""
Claude service for RAG queries
"""
from typing import List, Dict, Any, Optional
import anthropic
import structlog
from app.config import settings

logger = structlog.get_logger()

# System prompt for RAG
SYSTEM_PROMPT = """You are a helpful assistant that answers questions based on the provided document context.

Rules:
1. Answer questions using ONLY the information from the provided context
2. If the answer is not in the context, say "I don't have enough information in the provided documents to answer that question."
3. Cite the source document and page number (if available) when providing answers
4. Be concise but comprehensive
5. If asked for a summary, provide a well-structured overview
6. Use direct quotes when appropriate to support your answers
7. If multiple documents contain relevant information, synthesize them coherently"""

# User prompt template
USER_PROMPT_TEMPLATE = """Context from documents:

{context}

Question: {question}

Please answer the question based on the context provided above. Include citations to the source documents."""


class ClaudeService:
    """Service for interacting with Claude API for RAG queries"""

    def __init__(self):
        """Initialize Claude client"""
        self.client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        self.model = settings.claude_model

        logger.info("claude_service_initialized", model=self.model)

    def query(
        self,
        question: str,
        context_chunks: List[Dict[str, Any]],
        max_tokens: int = 4096
    ) -> Dict[str, Any]:
        """
        Query Claude with document context

        Args:
            question: User's question
            context_chunks: List of relevant document chunks
            max_tokens: Maximum tokens for response

        Returns:
            Dict with 'answer' and metadata
        """
        if not context_chunks:
            return {
                'answer': "I don't have any relevant documents to answer your question. Please upload some documents first.",
                'chunks_used': 0,
                'tokens_used': 0
            }

        # Format context from chunks
        context = self._format_context(context_chunks)

        # Build user prompt
        user_prompt = USER_PROMPT_TEMPLATE.format(
            context=context,
            question=question
        )

        logger.info(
            "querying_claude",
            question_length=len(question),
            num_chunks=len(context_chunks),
            context_length=len(context)
        )

        try:
            # Call Claude API
            response = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                system=SYSTEM_PROMPT,
                messages=[{
                    "role": "user",
                    "content": user_prompt
                }]
            )

            answer = response.content[0].text

            # Calculate tokens used
            tokens_used = response.usage.input_tokens + response.usage.output_tokens

            logger.info(
                "claude_response_received",
                answer_length=len(answer),
                input_tokens=response.usage.input_tokens,
                output_tokens=response.usage.output_tokens,
                total_tokens=tokens_used
            )

            return {
                'answer': answer,
                'chunks_used': len(context_chunks),
                'tokens_used': tokens_used,
                'input_tokens': response.usage.input_tokens,
                'output_tokens': response.usage.output_tokens
            }

        except Exception as e:
            logger.error("claude_query_failed", error=str(e))
            raise

    def query_with_history(
        self,
        question: str,
        context_chunks: List[Dict[str, Any]],
        chat_history: List[Dict[str, str]],
        max_tokens: int = 4096
    ) -> Dict[str, Any]:
        """
        Query Claude with document context and chat history

        Args:
            question: User's current question
            context_chunks: List of relevant document chunks
            chat_history: Previous conversation messages
            max_tokens: Maximum tokens for response

        Returns:
            Dict with 'answer' and metadata
        """
        if not context_chunks:
            context = "No relevant documents found."
        else:
            context = self._format_context(context_chunks)

        # Build conversation with context
        messages = []

        # Add chat history
        for msg in chat_history:
            messages.append({
                "role": msg["role"],
                "content": msg["content"]
            })

        # Add current question with context
        current_message = USER_PROMPT_TEMPLATE.format(
            context=context,
            question=question
        )
        messages.append({
            "role": "user",
            "content": current_message
        })

        logger.info(
            "querying_claude_with_history",
            num_history_messages=len(chat_history),
            num_chunks=len(context_chunks)
        )

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                system=SYSTEM_PROMPT,
                messages=messages
            )

            answer = response.content[0].text
            tokens_used = response.usage.input_tokens + response.usage.output_tokens

            logger.info(
                "claude_response_with_history_received",
                answer_length=len(answer),
                total_tokens=tokens_used
            )

            return {
                'answer': answer,
                'chunks_used': len(context_chunks),
                'tokens_used': tokens_used,
                'input_tokens': response.usage.input_tokens,
                'output_tokens': response.usage.output_tokens
            }

        except Exception as e:
            logger.error("claude_query_with_history_failed", error=str(e))
            raise

    def _format_context(self, chunks: List[Dict[str, Any]]) -> str:
        """
        Format document chunks into context string

        Args:
            chunks: List of document chunks with metadata

        Returns:
            Formatted context string
        """
        context_parts = []

        for i, chunk in enumerate(chunks, 1):
            # Extract metadata
            metadata = chunk.get('metadata', {})
            filename = metadata.get('filename', 'Unknown')
            page = metadata.get('page_number')

            # Format source info
            if page:
                source_info = f"[Document: {filename}, Page: {page}]"
            else:
                source_info = f"[Document: {filename}]"

            # Add chunk with source
            context_parts.append(f"{source_info}\n{chunk['text']}\n")

        return "\n".join(context_parts)

    def summarize_document(
        self,
        chunks: List[Dict[str, Any]],
        max_tokens: int = 2048
    ) -> str:
        """
        Generate a summary of document chunks

        Args:
            chunks: List of document chunks
            max_tokens: Maximum tokens for response

        Returns:
            Summary text
        """
        if not chunks:
            return "No content to summarize."

        context = self._format_context(chunks)

        prompt = f"""Context from document:

{context}

Please provide a comprehensive summary of the above document. Include:
1. Main topics and themes
2. Key points and findings
3. Important details

Keep the summary well-structured and informative."""

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                system="You are a helpful assistant that creates concise, informative summaries.",
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            return response.content[0].text

        except Exception as e:
            logger.error("document_summarization_failed", error=str(e))
            raise


# Global Claude service instance
_claude_service = None


def get_claude_service() -> ClaudeService:
    """Get or create the global Claude service instance"""
    global _claude_service
    if _claude_service is None:
        _claude_service = ClaudeService()
    return _claude_service
