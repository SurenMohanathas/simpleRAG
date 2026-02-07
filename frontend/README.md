# Simple RAG Frontend

Next.js 14 frontend for the Simple RAG application.

## Features

- 📁 **Document Upload** - Drag & drop interface for uploading documents
- 📚 **Document Library** - View and manage uploaded documents
- 💬 **Chat Interface** - Interactive chat with document context
- 🔍 **Source Citations** - View sources used for each answer
- ⚡ **Real-time Updates** - Instant feedback on uploads and queries

## Tech Stack

- **Framework**: Next.js 14 with App Router
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **HTTP Client**: Axios
- **File Upload**: react-dropzone
- **Date Formatting**: date-fns

## Setup

### 1. Install Dependencies

```bash
npm install
```

### 2. Configure Environment

```bash
cp .env.local.example .env.local
```

Edit `.env.local`:
```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### 3. Run Development Server

```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000)

## Components

### FileUpload

Drag & drop interface for uploading documents.

**Features:**
- Drag & drop support
- File type validation
- File size validation (10MB max)
- Upload progress indication
- Success/error messages

**Supported formats:**
- PDF (.pdf)
- Word documents (.docx)
- Plain text (.txt)
- Markdown (.md)

### DocumentLibrary

Displays list of uploaded documents with metadata.

**Features:**
- Document list with icons
- File size and type display
- Upload date (relative time)
- Document status badges
- Delete functionality
- Refresh capability

### ChatInterface

Interactive chat interface for Q&A.

**Features:**
- Multi-turn conversations
- Session management
- Message history
- Loading indicators
- Enter to send, Shift+Enter for new line
- Clear conversation

### MessageList

Displays chat messages with sources.

**Features:**
- User/assistant message bubbles
- Timestamp display
- Expandable source citations
- Source relevance scores
- Page numbers (for PDFs)

## API Integration

The frontend communicates with the backend API at `http://localhost:8000`.

**Endpoints used:**
- `POST /api/documents/upload` - Upload documents
- `GET /api/documents` - List documents
- `DELETE /api/documents/{id}` - Delete document
- `POST /api/chat` - Send chat message

See `src/lib/api.ts` for API client implementation.

## Project Structure

```
frontend/
├── src/
│   ├── app/
│   │   ├── layout.tsx          # Root layout
│   │   ├── page.tsx            # Main page with tabs
│   │   └── globals.css         # Global styles
│   ├── components/
│   │   ├── FileUpload.tsx      # Document upload
│   │   ├── DocumentLibrary.tsx # Document list
│   │   ├── ChatInterface.tsx   # Chat UI
│   │   └── MessageList.tsx     # Message display
│   ├── lib/
│   │   └── api.ts              # API client
│   └── types/
│       └── index.ts            # TypeScript types
├── public/                      # Static assets
└── package.json
```

## Development

### Build for Production

```bash
npm run build
```

### Start Production Server

```bash
npm start
```

### Lint Code

```bash
npm run lint
```

## Styling

This project uses Tailwind CSS for styling with a custom color palette:

- Primary: Blue (600, 700)
- Success: Green (50, 100, 700, 800)
- Error: Red (50, 100, 600, 700)
- Warning: Yellow (50, 100, 700, 800)

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## Troubleshooting

### API Connection Errors

Make sure:
1. Backend is running on `http://localhost:8000`
2. `.env.local` has correct `NEXT_PUBLIC_API_URL`
3. CORS is enabled in backend

### Build Errors

If you see module errors:
```bash
rm -rf node_modules .next
npm install
npm run dev
```

### Style Issues

If Tailwind classes aren't working:
```bash
npm run build
```

## Features Demo

### Upload Documents

1. Go to **Documents** tab
2. Drag & drop a file or click to select
3. Wait for processing
4. Document appears in library

### Chat with Documents

1. Upload at least one document
2. Go to **Chat** tab
3. Type your question
4. View answer with sources
5. Continue conversation

### View Sources

1. After receiving an answer
2. Click "X sources" below the message
3. Expand to see document excerpts
4. View relevance scores and page numbers

## Next Steps

Future enhancements:
- [ ] Dark mode support
- [ ] Document preview
- [ ] Advanced search filters
- [ ] Export chat history
- [ ] Keyboard shortcuts
- [ ] Mobile responsive improvements

## License

MIT
