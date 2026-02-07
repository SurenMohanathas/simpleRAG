export interface Document {
  id: string;
  filename: string;
  file_type: string;
  file_size: number;
  upload_date: string;
  num_chunks?: number;
  status: 'processing' | 'ready' | 'failed';
  error_message?: string;
}

export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
  sources?: Source[];
}

export interface Source {
  document_id: string;
  document_name: string;
  text: string;
  score?: number;
  metadata?: Record<string, any>;
}

export interface ChatSession {
  session_id: string;
  messages: ChatMessage[];
  created_at: string;
  last_activity: string;
}

export interface QueryRequest {
  question: string;
  document_ids?: string[];
  top_k?: number;
}

export interface ChatRequest {
  session_id?: string;
  message: string;
  document_ids?: string[];
  top_k?: number;
}

export interface QueryResponse {
  answer: string;
  sources: Source[];
  chunks_used: number;
}

export interface ChatResponse {
  session_id: string;
  answer: string;
  sources: Source[];
  chunks_used: number;
  timestamp: string;
}
