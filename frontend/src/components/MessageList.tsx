'use client';

import { useState } from 'react';
import type { ChatMessage, Source } from '@/types';
import { formatDistanceToNow } from 'date-fns';

interface MessageListProps {
  messages: ChatMessage[];
}

export default function MessageList({ messages }: MessageListProps) {
  return (
    <>
      {messages.map((message, index) => (
        <MessageBubble key={index} message={message} />
      ))}
    </>
  );
}

function MessageBubble({ message }: { message: ChatMessage }) {
  const [showSources, setShowSources] = useState(false);
  const isUser = message.role === 'user';

  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}>
      <div className={`flex items-start space-x-3 max-w-3xl ${isUser ? 'flex-row-reverse space-x-reverse' : ''}`}>
        {/* Avatar */}
        <div
          className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 ${
            isUser ? 'bg-blue-600' : 'bg-gray-200'
          }`}
        >
          <span className="text-sm">{isUser ? '👤' : '🤖'}</span>
        </div>

        {/* Message Content */}
        <div className="flex-1">
          <div
            className={`rounded-lg p-4 ${
              isUser
                ? 'bg-blue-600 text-white'
                : 'bg-gray-50 text-gray-900 border border-gray-200'
            }`}
          >
            <div className="prose prose-sm max-w-none">
              <p className="whitespace-pre-wrap break-words">{message.content}</p>
            </div>
          </div>

          {/* Timestamp */}
          <div className={`mt-1 text-xs text-gray-500 ${isUser ? 'text-right' : 'text-left'}`}>
            {formatDistanceToNow(new Date(message.timestamp), { addSuffix: true })}
          </div>

          {/* Sources */}
          {!isUser && message.sources && message.sources.length > 0 && (
            <div className="mt-2">
              <button
                onClick={() => setShowSources(!showSources)}
                className="text-sm text-blue-600 hover:text-blue-700 flex items-center space-x-1"
              >
                <svg
                  className={`w-4 h-4 transition-transform ${showSources ? 'rotate-90' : ''}`}
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M9 5l7 7-7 7"
                  />
                </svg>
                <span>{message.sources.length} source{message.sources.length > 1 ? 's' : ''}</span>
              </button>

              {showSources && (
                <div className="mt-2 space-y-2">
                  {message.sources.map((source, idx) => (
                    <SourceCard key={idx} source={source} index={idx} />
                  ))}
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

function SourceCard({ source, index }: { source: Source; index: number }) {
  const [expanded, setExpanded] = useState(false);

  return (
    <div className="bg-white border border-gray-200 rounded p-3 text-sm">
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <div className="flex items-center space-x-2">
            <span className="font-medium text-gray-700">
              [{index + 1}] {source.document_name}
            </span>
            {source.score && (
              <span className="text-xs text-gray-500">
                ({(source.score * 100).toFixed(0)}% match)
              </span>
            )}
          </div>

          {source.metadata?.page_number && (
            <p className="text-xs text-gray-500 mt-1">
              Page {source.metadata.page_number}
            </p>
          )}

          <div className="mt-2">
            <p className="text-gray-600 text-xs">
              {expanded ? source.text : source.text}
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
