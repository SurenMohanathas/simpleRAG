'use client';

import { useEffect, useState } from 'react';
import { documentApi } from '@/lib/api';
import type { Document } from '@/types';
import { formatDistanceToNow } from 'date-fns';

interface DocumentLibraryProps {
  documents: Document[];
  onDocumentDeleted: (documentId: string) => void;
  onRefresh: () => void;
}

export default function DocumentLibrary({
  documents,
  onDocumentDeleted,
  onRefresh
}: DocumentLibraryProps) {
  const [deleting, setDeleting] = useState<string | null>(null);

  const handleDelete = async (documentId: string, filename: string) => {
    if (!confirm(`Are you sure you want to delete "${filename}"?`)) {
      return;
    }

    setDeleting(documentId);
    try {
      await documentApi.delete(documentId);
      onDocumentDeleted(documentId);
    } catch (err) {
      alert('Failed to delete document');
      console.error(err);
    } finally {
      setDeleting(null);
    }
  };

  const formatFileSize = (bytes: number): string => {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
  };

  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'ready':
        return (
          <span className="px-2 py-1 text-xs font-medium rounded-full bg-green-100 text-green-800">
            Ready
          </span>
        );
      case 'processing':
        return (
          <span className="px-2 py-1 text-xs font-medium rounded-full bg-yellow-100 text-yellow-800">
            Processing
          </span>
        );
      case 'failed':
        return (
          <span className="px-2 py-1 text-xs font-medium rounded-full bg-red-100 text-red-800">
            Failed
          </span>
        );
      default:
        return null;
    }
  };

  const getFileIcon = (fileType: string) => {
    switch (fileType) {
      case 'pdf':
        return '📄';
      case 'docx':
        return '📝';
      case 'txt':
        return '📃';
      case 'md':
        return '📋';
      default:
        return '📁';
    }
  };

  if (documents.length === 0) {
    return (
      <div className="text-center py-12 text-gray-500">
        <svg
          className="mx-auto h-12 w-12 text-gray-400"
          fill="none"
          viewBox="0 0 24 24"
          stroke="currentColor"
          aria-hidden="true"
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth={2}
            d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
          />
        </svg>
        <h3 className="mt-2 text-sm font-medium text-gray-900">No documents</h3>
        <p className="mt-1 text-sm text-gray-500">
          Get started by uploading a document
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-2">
      <div className="flex justify-between items-center mb-4">
        <h3 className="text-lg font-semibold">
          Documents ({documents.length})
        </h3>
        <button
          onClick={onRefresh}
          className="px-3 py-1 text-sm text-gray-600 hover:text-gray-900 hover:bg-gray-100 rounded"
        >
          Refresh
        </button>
      </div>

      <div className="space-y-2">
        {documents.map((doc) => (
          <div
            key={doc.id}
            className="flex items-center justify-between p-4 bg-white border border-gray-200 rounded-lg hover:shadow-md transition-shadow"
          >
            <div className="flex items-center space-x-4 flex-1 min-w-0">
              <div className="text-3xl">{getFileIcon(doc.file_type)}</div>

              <div className="flex-1 min-w-0">
                <div className="flex items-center space-x-2">
                  <p className="text-sm font-medium text-gray-900 truncate">
                    {doc.filename}
                  </p>
                  {getStatusBadge(doc.status)}
                </div>

                <div className="flex items-center space-x-4 mt-1 text-xs text-gray-500">
                  <span>{formatFileSize(doc.file_size)}</span>
                  <span>•</span>
                  <span className="uppercase">{doc.file_type}</span>
                  {doc.num_chunks && (
                    <>
                      <span>•</span>
                      <span>{doc.num_chunks} chunks</span>
                    </>
                  )}
                  <span>•</span>
                  <span>
                    {formatDistanceToNow(new Date(doc.upload_date), { addSuffix: true })}
                  </span>
                </div>

                {doc.error_message && (
                  <p className="mt-1 text-xs text-red-600">{doc.error_message}</p>
                )}
              </div>
            </div>

            <button
              onClick={() => handleDelete(doc.id, doc.filename)}
              disabled={deleting === doc.id}
              className="ml-4 px-3 py-1 text-sm text-red-600 hover:text-red-700 hover:bg-red-50 rounded disabled:opacity-50"
            >
              {deleting === doc.id ? 'Deleting...' : 'Delete'}
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
