'use client';

import { useState, useEffect } from 'react';
import FileUpload from '@/components/FileUpload';
import DocumentLibrary from '@/components/DocumentLibrary';
import ChatInterface from '@/components/ChatInterface';
import { documentApi } from '@/lib/api';
import type { Document } from '@/types';

export default function Home() {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<'upload' | 'chat'>('upload');

  useEffect(() => {
    loadDocuments();
  }, []);

  const loadDocuments = async () => {
    try {
      const response = await documentApi.list();
      setDocuments(response.documents);
    } catch (err) {
      console.error('Failed to load documents:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleUploadComplete = (document: Document) => {
    setDocuments((prev) => [document, ...prev]);
    // Switch to chat tab after successful upload
    if (documents.length === 0) {
      setTimeout(() => setActiveTab('chat'), 1000);
    }
  };

  const handleDocumentDeleted = (documentId: string) => {
    setDocuments((prev) => prev.filter((doc) => doc.id !== documentId));
  };

  return (
    <main className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">Simple RAG</h1>
              <p className="mt-1 text-sm text-gray-600">
                Document-based Q&A powered by Claude LLM
              </p>
            </div>
            <div className="flex items-center space-x-4">
              <div className="text-sm text-gray-500">
                {documents.length} document{documents.length !== 1 ? 's' : ''}
              </div>
            </div>
          </div>

          {/* Tabs */}
          <div className="mt-6 border-b border-gray-200">
            <nav className="-mb-px flex space-x-8">
              <button
                onClick={() => setActiveTab('upload')}
                className={`
                  pb-4 px-1 border-b-2 font-medium text-sm transition-colors
                  ${
                    activeTab === 'upload'
                      ? 'border-blue-500 text-blue-600'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  }
                `}
              >
                📁 Documents
              </button>
              <button
                onClick={() => setActiveTab('chat')}
                className={`
                  pb-4 px-1 border-b-2 font-medium text-sm transition-colors
                  ${
                    activeTab === 'chat'
                      ? 'border-blue-500 text-blue-600'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  }
                `}
              >
                💬 Chat
              </button>
            </nav>
          </div>
        </div>
      </div>

      {/* Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {activeTab === 'upload' ? (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            {/* Upload Section */}
            <div className="space-y-6">
              <div>
                <h2 className="text-xl font-semibold mb-4">Upload Documents</h2>
                <FileUpload onUploadComplete={handleUploadComplete} />
              </div>

              <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                <h3 className="font-medium text-blue-900 mb-2">Supported Formats</h3>
                <ul className="text-sm text-blue-800 space-y-1">
                  <li>📄 PDF documents</li>
                  <li>📝 Word documents (.docx)</li>
                  <li>📃 Plain text files (.txt)</li>
                  <li>📋 Markdown files (.md)</li>
                </ul>
                <p className="text-xs text-blue-700 mt-3">
                  Maximum file size: 10MB
                </p>
              </div>
            </div>

            {/* Document Library */}
            <div>
              <h2 className="text-xl font-semibold mb-4">Your Documents</h2>
              {loading ? (
                <div className="flex items-center justify-center py-12">
                  <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-gray-900"></div>
                </div>
              ) : (
                <DocumentLibrary
                  documents={documents}
                  onDocumentDeleted={handleDocumentDeleted}
                  onRefresh={loadDocuments}
                />
              )}
            </div>
          </div>
        ) : (
          <div className="max-w-5xl mx-auto">
            <div style={{ height: 'calc(100vh - 250px)' }}>
              <ChatInterface hasDocuments={documents.length > 0} />
            </div>

            {documents.length === 0 && (
              <div className="mt-6 bg-yellow-50 border border-yellow-200 rounded-lg p-4">
                <div className="flex">
                  <div className="flex-shrink-0">
                    <svg
                      className="h-5 w-5 text-yellow-400"
                      viewBox="0 0 20 20"
                      fill="currentColor"
                    >
                      <path
                        fillRule="evenodd"
                        d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z"
                        clipRule="evenodd"
                      />
                    </svg>
                  </div>
                  <div className="ml-3">
                    <h3 className="text-sm font-medium text-yellow-800">
                      No documents uploaded
                    </h3>
                    <p className="mt-1 text-sm text-yellow-700">
                      Upload documents in the Documents tab to start chatting.
                    </p>
                    <button
                      onClick={() => setActiveTab('upload')}
                      className="mt-2 text-sm font-medium text-yellow-800 hover:text-yellow-900 underline"
                    >
                      Go to Documents →
                    </button>
                  </div>
                </div>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Footer */}
      <div className="bg-white border-t border-gray-200 mt-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <p className="text-center text-sm text-gray-500">
            Powered by{' '}
            <a
              href="https://www.anthropic.com/"
              target="_blank"
              rel="noopener noreferrer"
              className="text-blue-600 hover:text-blue-700"
            >
              Claude Sonnet 4.5
            </a>
          </p>
        </div>
      </div>
    </main>
  );
}
