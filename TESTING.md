# Testing Guide - Simple RAG

This guide provides step-by-step instructions for testing the RAG application.

## Prerequisites

- Backend server running on http://localhost:8000
- Sample documents uploaded (PDF, DOCX, TXT, or MD files)
- API keys configured in `.env`

## Phase 1 Testing: Document Upload

### 1. Upload a Test Document

Create a simple test document or use an existing one:

```bash
# Create a test document
cat > test_document.txt << 'EOF'
Artificial Intelligence and Machine Learning

Artificial Intelligence (AI) is the simulation of human intelligence by machines.
Machine Learning (ML) is a subset of AI that allows systems to learn from data.

Deep Learning is a specialized form of machine learning that uses neural networks
with multiple layers. It has been particularly successful in areas like computer
vision and natural language processing.

Popular frameworks include TensorFlow, PyTorch, and scikit-learn.
EOF

# Upload the document
curl -X POST "http://localhost:8000/api/documents/upload" \
  -F "file=@test_document.txt"
```

Expected response:
```json
{
  "document_id": "abc-123-def",
  "filename": "test_document.txt",
  "file_type": "txt",
  "file_size": 456,
  "status": "ready",
  "upload_date": "2025-01-15T12:00:00"
}
```

### 2. List Documents

```bash
curl http://localhost:8000/api/documents
```

### 3. Check Document Details

```bash
# Replace {document_id} with the ID from upload response
curl http://localhost:8000/api/documents/{document_id}
```

## Phase 2 Testing: RAG Queries

### 1. Simple Query

Ask a question about your uploaded document:

```bash
curl -X POST "http://localhost:8000/api/query" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is Machine Learning?",
    "top_k": 3
  }'
```

Expected response:
```json
{
  "answer": "Based on the provided context, Machine Learning (ML) is a subset of Artificial Intelligence that allows systems to learn from data. [Document: test_document.txt]",
  "sources": [
    {
      "document_id": "abc-123-def",
      "document_name": "test_document.txt",
      "text": "Machine Learning (ML) is a subset of AI that allows systems to learn from data...",
      "score": 0.92,
      "metadata": {...}
    }
  ],
  "chunks_used": 3
}
```

### 2. Query with Document Filter

```bash
curl -X POST "http://localhost:8000/api/query" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What frameworks are mentioned?",
    "document_ids": ["abc-123-def"],
    "top_k": 5
  }'
```

### 3. Test Edge Cases

**Question not in documents:**
```bash
curl -X POST "http://localhost:8000/api/query" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is quantum computing?"
  }'
```

Expected: Claude should say it doesn't have information about this.

**No documents uploaded:**
```bash
# Delete all documents first, then query
curl -X POST "http://localhost:8000/api/query" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "Any question"
  }'
```

Expected: Message about no documents available.

## Phase 3 Testing: Chat

### 1. Start a Chat Session

```bash
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What is Deep Learning?",
    "top_k": 3
  }'
```

Response includes `session_id` - save this for follow-up messages.

### 2. Continue the Conversation

```bash
# Use the session_id from previous response
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "your-session-id-here",
    "message": "What are some popular frameworks for it?"
  }'
```

Claude should understand "it" refers to Deep Learning from the previous message.

### 3. Get Chat History

```bash
curl http://localhost:8000/api/chat/{session_id}/history
```

### 4. Delete Chat Session

```bash
curl -X DELETE "http://localhost:8000/api/chat/{session_id}"
```

## Using the Interactive API Docs

### 1. Open Swagger UI

Navigate to http://localhost:8000/docs

### 2. Upload a Document

1. Find the **POST /api/documents/upload** endpoint
2. Click "Try it out"
3. Click "Choose File" and select your document
4. Click "Execute"
5. See the response with document ID

### 3. Query Documents

1. Find the **POST /api/query** endpoint
2. Click "Try it out"
3. Enter your question in the request body:
```json
{
  "question": "Your question here",
  "top_k": 5
}
```
4. Click "Execute"
5. View the answer and sources

### 4. Test Chat

1. Find the **POST /api/chat** endpoint
2. Send first message (no session_id)
3. Copy the session_id from response
4. Send follow-up message with session_id
5. View conversation history

## Sample Test Documents

### Create Sample Documents

**science.txt:**
```bash
cat > science.txt << 'EOF'
Photosynthesis is the process by which plants convert light energy into chemical energy.
This process takes place in chloroplasts and requires carbon dioxide, water, and sunlight.

The products of photosynthesis are glucose and oxygen. Plants use glucose for energy
and growth, while oxygen is released into the atmosphere.
EOF
```

**technology.txt:**
```bash
cat > technology.txt << 'EOF'
Cloud computing delivers computing services over the internet, including servers,
storage, databases, networking, and software.

The main benefits include cost savings, scalability, performance, and speed.
Major cloud providers include AWS, Microsoft Azure, and Google Cloud Platform.
EOF
```

Upload both documents and test cross-document queries:

```bash
curl -X POST "http://localhost:8000/api/documents/upload" -F "file=@science.txt"
curl -X POST "http://localhost:8000/api/documents/upload" -F "file=@technology.txt"

# Query that should use science.txt
curl -X POST "http://localhost:8000/api/query" \
  -H "Content-Type: application/json" \
  -d '{"question": "What is photosynthesis?"}'

# Query that should use technology.txt
curl -X POST "http://localhost:8000/api/query" \
  -H "Content-Type: application/json" \
  -d '{"question": "What are cloud computing benefits?"}'
```

## Testing Checklist

### Document Upload
- [ ] Upload TXT file
- [ ] Upload PDF file
- [ ] Upload DOCX file
- [ ] Upload MD file
- [ ] Try uploading unsupported format (should fail)
- [ ] Try uploading file > 10MB (should fail)
- [ ] List all documents
- [ ] Get document by ID
- [ ] Delete document

### Query Endpoint
- [ ] Query with uploaded documents
- [ ] Query with no documents (should handle gracefully)
- [ ] Query with document filter
- [ ] Query with different top_k values (1, 3, 5, 10)
- [ ] Query with question not in documents (should say no info)
- [ ] Verify sources are included
- [ ] Verify citations in answer

### Chat Endpoint
- [ ] Start new chat session
- [ ] Continue conversation with session_id
- [ ] Test context retention across messages
- [ ] Get chat history
- [ ] Delete chat session
- [ ] Test multiple concurrent sessions

### Error Handling
- [ ] Invalid document ID
- [ ] Invalid session ID
- [ ] Malformed JSON
- [ ] Missing required fields
- [ ] Empty question
- [ ] API key issues (temporarily remove key)

## Performance Testing

### 1. Upload Multiple Documents

```bash
for i in {1..10}; do
  echo "Document $i content..." > "doc_$i.txt"
  curl -X POST "http://localhost:8000/api/documents/upload" \
    -F "file=@doc_$i.txt"
  sleep 1
done
```

### 2. Concurrent Queries

```bash
# Send multiple queries in parallel
for i in {1..5}; do
  curl -X POST "http://localhost:8000/api/query" \
    -H "Content-Type: application/json" \
    -d '{"question": "Test question '$i'"}' &
done
wait
```

## Monitoring

### Check Logs

The server outputs structured JSON logs. Look for:
- `document_processed` - Document upload success
- `querying_claude` - Query attempts
- `claude_response_received` - Successful responses
- Error logs for failures

### Check Vector Store Stats

```bash
curl http://localhost:8000/health
```

Look at the `stats` section for total chunks stored.

## Troubleshooting

### No Results from Query

1. Check documents are uploaded: `curl http://localhost:8000/api/documents`
2. Check document status is "ready"
3. Try a more specific question
4. Increase top_k value

### Poor Answer Quality

1. Verify the answer is based on uploaded documents
2. Check if relevant chunks are in sources
3. Try rephrasing the question
4. Upload more comprehensive documents

### Claude Errors

1. Verify API key in .env
2. Check rate limits
3. Check input token count (context might be too large)
4. Review server logs for error details

## Next Steps

After verifying all tests pass:
1. Test with real-world documents
2. Evaluate answer quality
3. Adjust chunk size/overlap if needed
4. Tune top_k for your use case
5. Move to frontend development (Phase 4)

Happy testing!
