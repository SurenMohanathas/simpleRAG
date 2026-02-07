# Simple RAG - Document-based Q&A Application

A full-stack Retrieval Augmented Generation (RAG) application that allows users to upload documents and interact with them through natural language queries using Claude LLM.

## Features

- 📄 Document upload (PDF, DOCX, TXT, MD)
- 🔍 Semantic search across documents
- 💬 Chat-based Q&A interface
- 📚 Document management
- 🤖 Powered by Claude Sonnet 4.5

## Architecture

- **Backend**: FastAPI (Python)
- **Frontend**: Next.js 14 (React + TypeScript)
- **Vector Database**: ChromaDB
- **Embeddings**: Voyage AI
- **LLM**: Anthropic Claude Sonnet 4.5
- **Database**: SQLite (or PostgreSQL)

## Project Structure

```
simpleRAG/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application
│   │   ├── config.py            # Configuration settings
│   │   ├── models/              # Pydantic models
│   │   ├── routers/             # API endpoints
│   │   ├── services/            # Business logic
│   │   ├── utils/               # Helper functions
│   │   └── database/            # Database models
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── app/                 # Next.js app directory
│   │   ├── components/          # React components
│   │   ├── lib/                 # API client & utilities
│   │   └── types/               # TypeScript types
│   ├── package.json
│   └── .env.local.example
│
├── uploads/                     # Document storage
├── chroma_db/                   # Vector database
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.10+
- Node.js 18+
- Anthropic API key
- Voyage AI API key (or OpenAI API key)

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create `.env` file from example:
```bash
cp .env.example .env
```

5. Add your API keys to `.env`:
```bash
ANTHROPIC_API_KEY=your_api_key_here
VOYAGE_API_KEY=your_voyage_key_here
```

6. Run the backend:
```bash
python -m uvicorn app.main:app --reload
```

Backend will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Create `.env.local` file:
```bash
cp .env.local.example .env.local
```

4. Run the frontend:
```bash
npm run dev
```

Frontend will be available at `http://localhost:3000`

## API Documentation

Once the backend is running, visit:
- API Docs: http://localhost:8000/docs
- Alternative API Docs: http://localhost:8000/redoc

## Development Roadmap

### Phase 1: Core Backend ✅
- [x] Project structure
- [x] Document upload & processing
- [x] Text extraction (PDF, DOCX, TXT, MD)
- [x] Document chunking
- [x] Vector database integration
- [x] Embedding generation

### Phase 2: Claude Integration ✅
- [x] Claude API integration
- [x] RAG prompt engineering
- [x] Query endpoint
- [x] Source citation

### Phase 3: Chat Functionality ✅
- [x] Session management
- [x] Chat history storage
- [x] Multi-turn conversations
- [x] Context window management

### Phase 4: Frontend ✅
- [x] File upload component
- [x] Document library view
- [x] Chat interface
- [x] Response display with citations

### Phase 5: Polish & Deploy
- [ ] Error handling
- [ ] Performance optimization
- [ ] Security hardening
- [ ] Deployment setup

## Environment Variables

### Backend

| Variable | Description | Required |
|----------|-------------|----------|
| `ANTHROPIC_API_KEY` | Anthropic API key | Yes |
| `VOYAGE_API_KEY` | Voyage AI API key | Yes* |
| `OPENAI_API_KEY` | OpenAI API key (alternative) | Yes* |
| `DATABASE_URL` | Database connection string | No |
| `CHROMA_PERSIST_DIR` | ChromaDB storage path | No |
| `UPLOAD_DIR` | Document storage path | No |
| `MAX_FILE_SIZE` | Max upload size in bytes | No |

*Either VOYAGE_API_KEY or OPENAI_API_KEY is required

### Frontend

| Variable | Description | Required |
|----------|-------------|----------|
| `NEXT_PUBLIC_API_URL` | Backend API URL | Yes |

## Testing

### Backend Tests
```bash
cd backend
pytest
```

### Frontend Tests
```bash
cd frontend
npm test
```

## Deployment

See the [Design Document](DESIGN.md) for detailed deployment strategies.

## License

MIT

## Contributing

Contributions are welcome! Please read the contributing guidelines first.

## Support

For issues and questions, please open a GitHub issue.
