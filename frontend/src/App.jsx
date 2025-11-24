import React, { useState } from 'react';
import FileUpload from './components/FileUpload';
import ResultDisplay from './components/ResultDisplay';
import { LayoutDashboard } from 'lucide-react';

function App() {
  const [extractionResult, setExtractionResult] = useState(null);

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Navbar */}
      <nav className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between h-16">
            <div className="flex items-center">
              <LayoutDashboard className="w-6 h-6 text-blue-600 mr-2" />
              <span className="text-xl font-bold text-gray-900">Construction AI</span>
            </div>
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="text-center mb-12">
          <h1 className="text-3xl font-extrabold text-gray-900 sm:text-4xl">
            Document Ingestion Engine
          </h1>
          <p className="mt-4 text-lg text-gray-500">
            Upload invoices, receipts, or change orders to extract structured data instantly.
          </p>
        </div>

        <FileUpload onUploadSuccess={setExtractionResult} />

        <div className="mt-12">
          <ResultDisplay result={extractionResult} />
        </div>
      </main>
    </div>
  );
}

export default App;
