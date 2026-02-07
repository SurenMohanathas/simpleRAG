import axios from 'axios';
import type {
  Document,
  ChatRequest,
  ChatResponse,
  QueryRequest,
  QueryResponse,
  ChatSession,
} from '@/types';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Document APIs
export const documentApi = {
  upload: async (file: File): Promise<Document> => {
    const formData = new FormData();
    formData.append('file', file);
    const response = await api.post('/api/documents/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  list: async (): Promise<{ documents: Document[]; total: number }> => {
    const response = await api.get('/api/documents');
    return response.data;
  },

  get: async (documentId: string): Promise<Document> => {
    const response = await api.get(`/api/documents/${documentId}`);
    return response.data;
  },

  delete: async (documentId: string): Promise<{ success: boolean }> => {
    const response = await api.delete(`/api/documents/${documentId}`);
    return response.data;
  },
};

// Query APIs
export const queryApi = {
  query: async (request: QueryRequest): Promise<QueryResponse> => {
    const response = await api.post('/api/query', request);
    return response.data;
  },
};

// Chat APIs
export const chatApi = {
  sendMessage: async (request: ChatRequest): Promise<ChatResponse> => {
    const response = await api.post('/api/chat', request);
    return response.data;
  },

  getHistory: async (sessionId: string): Promise<ChatSession> => {
    const response = await api.get(`/api/chat/${sessionId}/history`);
    return response.data;
  },

  deleteSession: async (sessionId: string): Promise<{ success: boolean }> => {
    const response = await api.delete(`/api/chat/${sessionId}`);
    return response.data;
  },
};

// Health check
export const healthCheck = async (): Promise<{ status: string }> => {
  const response = await api.get('/health');
  return response.data;
};

export default api;
