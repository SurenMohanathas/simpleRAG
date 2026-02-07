"""
Chat and query API endpoints
"""
import uuid
import json
from datetime import datetime
from typing import Optional, List
from fastapi import APIRouter, HTTPException
import structlog

from app.config import settings
from app.models.chat import (
    QueryRequest,
    QueryResponse,
    ChatRequest,
    ChatResponse,
    ChatMessage,
    ChatHistory
)
from app.services.embeddings import get_embedding_service
from app.services.vector_store import get_vector_store
from app.services.claude_service import get_claude_service
from app.database.db import SessionLocal, ChatSession, ChatMessageDB

logger = structlog.get_logger()

router = APIRouter()


@router.post("/query", response_model=QueryResponse)
async def query_documents(request: QueryRequest):
    """
    Query documents with a single question

    - **question**: The question to ask
    - **document_ids**: Optional list of document IDs to search (searches all if not provided)
    - **top_k**: Number of document chunks to retrieve (default: 5)

    Returns answer with sources
    """
    logger.info(
        "query_request",
        question=request.question[:100],
        top_k=request.top_k,
        document_filter=bool(request.document_ids)
    )

    try:
        # Get services
        embedding_service = get_embedding_service()
        vector_store = get_vector_store()
        claude_service = get_claude_service()

        # Generate query embedding
        query_embedding = embedding_service.embed_text(request.question)

        # Search for relevant chunks
        filter_dict = None
        if request.document_ids:
            # ChromaDB uses $in operator for filtering
            filter_dict = {"document_id": {"$in": request.document_ids}}

        search_results = vector_store.search(
            query_embedding=query_embedding,
            top_k=request.top_k,
            filter_dict=filter_dict
        )

        logger.info(
            "search_completed",
            num_results=len(search_results),
            top_score=search_results[0]['score'] if search_results else 0
        )

        # Query Claude with context
        claude_response = claude_service.query(
            question=request.question,
            context_chunks=search_results
        )

        # Format sources
        sources = []
        for result in search_results:
            sources.append({
                'document_id': result['metadata'].get('document_id', 'unknown'),
                'document_name': result['metadata'].get('filename', 'unknown'),
                'text': result['text'][:200] + '...' if len(result['text']) > 200 else result['text'],
                'score': result['score'],
                'metadata': result['metadata']
            })

        return QueryResponse(
            answer=claude_response['answer'],
            sources=sources,
            chunks_used=claude_response['chunks_used']
        )

    except Exception as e:
        logger.error("query_failed", error=str(e))
        raise HTTPException(status_code=500, detail=f"Query failed: {str(e)}")


@router.post("", response_model=ChatResponse)
async def chat_with_documents(request: ChatRequest):
    """
    Chat with documents (supports multi-turn conversations)

    - **session_id**: Optional session ID (creates new session if not provided)
    - **message**: The user's message
    - **document_ids**: Optional list of document IDs to search
    - **top_k**: Number of document chunks to retrieve (default: 5)

    Returns answer with sources and session ID
    """
    # Create or get session
    session_id = request.session_id or str(uuid.uuid4())

    logger.info(
        "chat_request",
        session_id=session_id,
        message=request.message[:100],
        top_k=request.top_k
    )

    db = SessionLocal()
    try:
        # Get or create session
        db_session = db.query(ChatSession).filter(
            ChatSession.session_id == session_id
        ).first()

        if not db_session:
            db_session = ChatSession(
                session_id=session_id,
                created_at=datetime.now(),
                last_activity=datetime.now()
            )
            db.add(db_session)
            db.commit()
            logger.info("chat_session_created", session_id=session_id)

        # Get chat history
        history_messages = db.query(ChatMessageDB).filter(
            ChatMessageDB.session_id == session_id
        ).order_by(ChatMessageDB.timestamp).all()

        chat_history = [
            {
                'role': msg.role,
                'content': msg.content
            }
            for msg in history_messages
        ]

        # Get services
        embedding_service = get_embedding_service()
        vector_store = get_vector_store()
        claude_service = get_claude_service()

        # Generate query embedding
        query_embedding = embedding_service.embed_text(request.message)

        # Search for relevant chunks
        filter_dict = None
        if request.document_ids:
            filter_dict = {"document_id": {"$in": request.document_ids}}

        search_results = vector_store.search(
            query_embedding=query_embedding,
            top_k=request.top_k,
            filter_dict=filter_dict
        )

        # Query Claude with history
        claude_response = claude_service.query_with_history(
            question=request.message,
            context_chunks=search_results,
            chat_history=chat_history
        )

        # Format sources
        sources = []
        for result in search_results:
            sources.append({
                'document_id': result['metadata'].get('document_id', 'unknown'),
                'document_name': result['metadata'].get('filename', 'unknown'),
                'text': result['text'][:200] + '...' if len(result['text']) > 200 else result['text'],
                'score': result['score'],
                'metadata': result['metadata']
            })

        # Save user message
        user_message = ChatMessageDB(
            id=str(uuid.uuid4()),
            session_id=session_id,
            role='user',
            content=request.message,
            timestamp=datetime.now()
        )
        db.add(user_message)

        # Save assistant response
        assistant_message = ChatMessageDB(
            id=str(uuid.uuid4()),
            session_id=session_id,
            role='assistant',
            content=claude_response['answer'],
            timestamp=datetime.now(),
            sources=json.dumps(sources)
        )
        db.add(assistant_message)

        # Update session activity
        db_session.last_activity = datetime.now()
        db.commit()

        logger.info(
            "chat_response_saved",
            session_id=session_id,
            num_messages=len(chat_history) + 2
        )

        return ChatResponse(
            session_id=session_id,
            answer=claude_response['answer'],
            sources=sources,
            chunks_used=claude_response['chunks_used'],
            timestamp=datetime.now()
        )

    except Exception as e:
        logger.error("chat_failed", session_id=session_id, error=str(e))
        raise HTTPException(status_code=500, detail=f"Chat failed: {str(e)}")
    finally:
        db.close()


@router.get("/{session_id}/history", response_model=ChatHistory)
async def get_chat_history(session_id: str):
    """
    Get chat history for a session

    - **session_id**: Session UUID

    Returns all messages in the session
    """
    db = SessionLocal()
    try:
        # Get session
        db_session = db.query(ChatSession).filter(
            ChatSession.session_id == session_id
        ).first()

        if not db_session:
            raise HTTPException(status_code=404, detail="Session not found")

        # Get messages
        db_messages = db.query(ChatMessageDB).filter(
            ChatMessageDB.session_id == session_id
        ).order_by(ChatMessageDB.timestamp).all()

        messages = []
        for msg in db_messages:
            sources = None
            if msg.sources:
                try:
                    sources = json.loads(msg.sources)
                except:
                    pass

            messages.append(ChatMessage(
                role=msg.role,
                content=msg.content,
                timestamp=msg.timestamp,
                sources=sources
            ))

        return ChatHistory(
            session_id=session_id,
            messages=messages,
            created_at=db_session.created_at,
            last_activity=db_session.last_activity
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error("get_history_failed", session_id=session_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get chat history")
    finally:
        db.close()


@router.delete("/{session_id}")
async def delete_chat_session(session_id: str):
    """
    Delete a chat session and all its messages

    - **session_id**: Session UUID

    Returns success status
    """
    db = SessionLocal()
    try:
        # Get session
        db_session = db.query(ChatSession).filter(
            ChatSession.session_id == session_id
        ).first()

        if not db_session:
            raise HTTPException(status_code=404, detail="Session not found")

        # Delete messages
        db.query(ChatMessageDB).filter(
            ChatMessageDB.session_id == session_id
        ).delete()

        # Delete session
        db.delete(db_session)
        db.commit()

        logger.info("chat_session_deleted", session_id=session_id)

        return {"success": True, "message": "Chat session deleted successfully"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error("delete_session_failed", session_id=session_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to delete session")
    finally:
        db.close()
