import React, { useState } from 'react';
import { Upload, FileText, Loader, CheckCircle, XCircle } from 'lucide-react';

interface DocumentUploadProps {
  onDataExtracted: (data: any) => void;
}

const DocumentUpload: React.FC<DocumentUploadProps> = ({ onDataExtracted }) => {
  const [uploading, setUploading] = useState(false);
  const [success, setSuccess] = useState(false);
  const [error, setError] = useState('');
  const [progress, setProgress] = useState('');

  const handleFileUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    // Validate file type
    const validTypes = ['application/pdf', 'image/jpeg', 'image/png', 'image/jpg'];
    if (!validTypes.includes(file.type)) {
      setError('Invalid file type. Please upload PDF or image file.');
      return;
    }

    // Validate file size (max 10MB)
    if (file.size > 10 * 1024 * 1024) {
      setError('File too large. Maximum size is 10MB.');
      return;
    }

    setUploading(true);
    setError('');
    setSuccess(false);

    try {
      setProgress('Reading document...');

      // Read file as base64
      const reader = new FileReader();
      reader.onload = async (e) => {
        const base64Data = e.target?.result as string;

        setProgress('Extracting patient data with AI...');

        // Call backend API
        const response = await fetch('http://localhost:5000/api/document/upload', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            file_data: base64Data,
            file_type: file.type,
          }),
        });

        if (!response.ok) {
          throw new Error(`Upload failed: ${response.statusText}`);
        }

        const result = await response.json();

        setProgress('Data extracted successfully!');
        setSuccess(true);
        setUploading(false);

        // Pass extracted data to parent component
        onDataExtracted(result.patient_data);

        setTimeout(() => setSuccess(false), 3000);
      };

      reader.onerror = () => {
        throw new Error('Failed to read file');
      };

      reader.readAsDataURL(file);

    } catch (err: any) {
      console.error('Upload error:', err);
      setError(err.message || 'Failed to process document');
      setUploading(false);
      setProgress('');
    }
  };

  return (
    <div className="bg-gradient-to-br from-blue-50 to-indigo-50 border-2 border-dashed border-blue-300 rounded-xl p-6">
      <div className="text-center">
        {!uploading && !success && (
          <>
            <Upload className="w-12 h-12 text-blue-600 mx-auto mb-3" />
            <h3 className="text-lg font-bold text-gray-900 mb-2">
              Upload Medical Document
            </h3>
            <p className="text-sm text-gray-600 mb-4">
              PDF or image (EHR, prescription, lab report)
            </p>
            
            <label className="inline-block cursor-pointer">
              <div className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-3 rounded-lg font-semibold transition-colors">
                Choose File
              </div>
              <input
                type="file"
                accept=".pdf,image/*"
                onChange={handleFileUpload}
                className="hidden"
              />
            </label>

            <p className="text-xs text-gray-500 mt-3">
              AI will automatically extract patient data
            </p>
          </>
        )}

        {uploading && (
          <div className="py-4">
            <Loader className="w-12 h-12 text-blue-600 mx-auto mb-3 animate-spin" />
            <p className="text-gray-700 font-medium">{progress}</p>
            <div className="mt-4 bg-blue-200 rounded-full h-2 overflow-hidden">
              <div className="bg-blue-600 h-2 rounded-full animate-pulse w-3/4"></div>
            </div>
          </div>
        )}

        {success && (
          <div className="py-4">
            <CheckCircle className="w-12 h-12 text-green-600 mx-auto mb-3" />
            <p className="text-green-700 font-bold">Document Processed!</p>
            <p className="text-sm text-gray-600 mt-2">Form auto-filled with extracted data</p>
          </div>
        )}

        {error && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-4 mt-4">
            <XCircle className="w-6 h-6 text-red-600 inline-block mr-2" />
            <span className="text-red-700 text-sm">{error}</span>
          </div>
        )}
      </div>
    </div>
  );
};

export default DocumentUpload;