# Setup Guide

This guide will help you set up and run the Simple RAG application.

## Phase 1 Complete ✅

The following features are now implemented:
- ✅ Document upload endpoint with validation
- ✅ Text extraction (PDF, DOCX, TXT, MD)
- ✅ Document chunking with configurable size and overlap
- ✅ Embedding generation (Voyage AI or OpenAI)
- ✅ Vector database integration (ChromaDB)
- ✅ Document management (list, get, delete)

## Prerequisites

- Python 3.10 or higher
- pip (Python package manager)
- API Keys:
  - Anthropic API key (get from https://console.anthropic.com/)
  - Voyage AI API key (get from https://www.voyageai.com/) OR
  - OpenAI API key (get from https://platform.openai.com/)

## Backend Setup

### 1. Create Virtual Environment

```bash
cd backend
python -m venv venv

# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
# Copy example env file
cp .env.example .env

# Edit .env and add your API keys
nano .env  # or use your preferred editor
```

Required environment variables:
```bash
ANTHROPIC_API_KEY=sk-ant-...
VOYAGE_API_KEY=pa-...  # OR use OPENAI_API_KEY
```

### 4. Run the Backend

```bash
# From the backend directory with venv activated
python -m uvicorn app.main:app --reload
```

The API will be available at:
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Alternative Docs: http://localhost:8000/redoc

## Testing the API

### 1. Health Check

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "services": {
    "api": "operational",
    "vector_store": "operational",
    "database": "operational"
  },
  "stats": {
    "total_chunks": 0,
    "collection_name": "documents"
  }
}
```

### 2. Upload a Document

```bash
curl -X POST "http://localhost:8000/api/documents/upload" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/path/to/your/document.pdf"
```

Expected response:
```json
{
  "document_id": "uuid-here",
  "filename": "document.pdf",
  "file_type": "pdf",
  "file_size": 12345,
  "status": "ready",
  "upload_date": "2025-01-15T12:00:00"
}
```

### 3. List Documents

```bash
curl http://localhost:8000/api/documents
```

### 4. Get Document Details

```bash
curl http://localhost:8000/api/documents/{document_id}
```

### 5. Delete Document

```bash
curl -X DELETE http://localhost:8000/api/documents/{document_id}
```

## Using the Interactive API Docs

1. Open http://localhost:8000/docs in your browser
2. You'll see all available endpoints
3. Click "Try it out" on any endpoint
4. Fill in parameters and click "Execute"
5. See the response below

## Project Structure

```
backend/
├── app/
│   ├── main.py              ✅ FastAPI app with routes
│   ├── config.py            ✅ Configuration management
│   ├── models/
│   │   ├── document.py      ✅ Document models
│   │   └── chat.py          ✅ Chat models (for Phase 2)
│   ├── routers/
│   │   └── documents.py     ✅ Document API endpoints
│   ├── services/
│   │   ├── embeddings.py    ✅ Embedding generation
│   │   ├── vector_store.py  ✅ ChromaDB integration
│   │   └── document_processor.py ✅ Document processing pipeline
│   ├── utils/
│   │   ├── text_extraction.py ✅ Text extraction utilities
│   │   └── chunking.py      ✅ Document chunking
│   └── database/
│       └── db.py            ✅ SQLAlchemy models
├── requirements.txt         ✅ Python dependencies
└── .env                     ⚙️  Your configuration
```

## Troubleshooting

### Import Errors

If you see import errors, make sure:
1. Virtual environment is activated
2. All dependencies are installed: `pip install -r requirements.txt`
3. You're running from the correct directory

### Database Errors

The SQLite database is created automatically. If you see database errors:
```bash
rm rag.db  # Delete the database
python -m uvicorn app.main:app --reload  # Restart - it will recreate
```

### ChromaDB Errors

If ChromaDB has issues:
```bash
rm -rf ../chroma_db  # Delete the vector database
# Restart the server - it will recreate
```

### File Upload Errors

Check:
1. File size is under 10MB (configurable in .env)
2. File type is supported (PDF, DOCX, TXT, MD)
3. Upload directory exists and is writable

### API Key Errors

Make sure your .env file has valid API keys:
```bash
# Check your .env file
cat .env | grep API_KEY

# Test API key (for Anthropic)
curl https://api.anthropic.com/v1/messages \
  -H "x-api-key: $ANTHROPIC_API_KEY" \
  -H "anthropic-version: 2023-06-01" \
  -H "content-type: application/json" \
  -d '{"model":"claude-sonnet-4-5-20250929","max_tokens":10,"messages":[{"role":"user","content":"Hi"}]}'
```

## What's Next?

Phase 1 (Core Backend) is complete! Next steps:

### Phase 2: Claude Integration
- Query endpoint with RAG
- Source citation
- Response generation

### Phase 3: Chat Functionality
- Session management
- Chat history
- Multi-turn conversations

### Phase 4: Frontend
- File upload UI
- Document library
- Chat interface

## Getting Help

- Check the logs in the terminal for error messages
- Visit API docs at http://localhost:8000/docs
- Review the design document for architecture details
- Check the README for overview

## API Documentation

All endpoints are documented at http://localhost:8000/docs with:
- Request/response schemas
- Try it out functionality
- Example values
- Error codes

Enjoy building with Simple RAG!
