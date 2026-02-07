'use client';

export default function Home() {
  return (
    <main className="flex min-h-screen flex-col items-center p-8">
      <div className="w-full max-w-7xl">
        <h1 className="text-4xl font-bold mb-8">Simple RAG</h1>
        <p className="text-lg text-gray-600 mb-8">
          Document-based Q&A with Claude LLM
        </p>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
          <div className="border rounded-lg p-6">
            <h2 className="text-2xl font-semibold mb-4">Upload Documents</h2>
            <p className="text-gray-600">
              Upload your PDF, DOCX, TXT, or MD files to get started.
            </p>
            {/* TODO: Add FileUpload component */}
          </div>

          <div className="border rounded-lg p-6">
            <h2 className="text-2xl font-semibold mb-4">Ask Questions</h2>
            <p className="text-gray-600">
              Chat with your documents using natural language.
            </p>
            {/* TODO: Add ChatInterface component */}
          </div>
        </div>
      </div>
    </main>
  );
}
