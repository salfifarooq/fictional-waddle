import { useState } from 'react';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useNavigate } from 'react-router-dom';
import { reportsApi } from '../lib/api';
import { Upload, FileText, CheckCircle, XCircle, Loader } from 'lucide-react';
import './UploadReport.css';

export default function UploadReport() {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [dragActive, setDragActive] = useState(false);
  const [documentType, setDocumentType] = useState<string>('annual_report');
  const queryClient = useQueryClient();
  const navigate = useNavigate();

  const uploadMutation = useMutation({
    mutationFn: ({ file, docType }: { file: File; docType: string }) =>
      reportsApi.uploadReport(file, docType),
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: ['reports'] });
      setTimeout(() => {
        navigate(`/reports/${data.report_id}`);
      }, 2000);
    },
  });

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const file = e.dataTransfer.files[0];
      if (file.type === 'application/pdf') {
        setSelectedFile(file);
      } else {
        alert('Please upload a PDF file');
      }
    }
  };

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      if (file.type === 'application/pdf') {
        setSelectedFile(file);
      } else {
        alert('Please upload a PDF file');
      }
    }
  };

  const handleUpload = () => {
    if (selectedFile) {
      uploadMutation.mutate({ file: selectedFile, docType: documentType });
    }
  };

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
  };

  return (
    <div className="upload-page">
      <div className="page-header">
        <h2>Upload Report</h2>
        <p className="page-subtitle">
          Upload a PDF report to extract and analyze financial data
        </p>
      </div>

      <div className="upload-container">
        {/* Document Type Selector */}
        <div className="document-type-selector">
          <label htmlFor="document-type">Document Type:</label>
          <select
            id="document-type"
            value={documentType}
            onChange={(e) => setDocumentType(e.target.value)}
            className="document-type-select"
          >
            <option value="annual_report">Annual Report</option>
            <option value="rating_report">Rating Agency Report</option>
            <option value="debt_presentation">Debt/Sukuk Presentation</option>
            <option value="earnings_transcript">Earnings Call Transcript</option>
            <option value="financial_statement">Financial Statement</option>
            <option value="investor_presentation">Investor Presentation</option>
          </select>
        </div>

        <div
          className={`upload-dropzone ${dragActive ? 'drag-active' : ''} ${
            selectedFile ? 'has-file' : ''
          }`}
          onDragEnter={handleDrag}
          onDragLeave={handleDrag}
          onDragOver={handleDrag}
          onDrop={handleDrop}
          onClick={() => document.getElementById('file-input')?.click()}
        >
          <input
            id="file-input"
            type="file"
            accept=".pdf,application/pdf"
            onChange={handleFileSelect}
            style={{ display: 'none' }}
          />

          {!selectedFile ? (
            <div className="upload-placeholder">
              <Upload size={48} />
              <h3>Drop your PDF here</h3>
              <p>or click to browse files</p>
              <span className="upload-hint">Maximum file size: 100MB</span>
            </div>
          ) : (
            <div className="file-selected">
              <FileText size={48} />
              <div className="file-info">
                <h3>{selectedFile.name}</h3>
                <p>{formatFileSize(selectedFile.size)}</p>
              </div>
              <button
                className="btn-remove"
                onClick={(e) => {
                  e.stopPropagation();
                  setSelectedFile(null);
                  uploadMutation.reset();
                }}
              >
                Remove
              </button>
            </div>
          )}
        </div>

        {selectedFile && !uploadMutation.isPending && !uploadMutation.isSuccess && (
          <button
            className="btn btn-primary upload-btn"
            onClick={handleUpload}
            disabled={uploadMutation.isPending}
          >
            <Upload size={20} />
            Upload and Process
          </button>
        )}

        {uploadMutation.isPending && (
          <div className="upload-status processing">
            <Loader size={24} className="spinner-icon" />
            <div>
              <h4>Processing Report...</h4>
              <p>This may take a few minutes. Please wait...</p>
            </div>
          </div>
        )}

        {uploadMutation.isSuccess && (
          <div className="upload-status success">
            <CheckCircle size={24} />
            <div>
              <h4>Upload Successful!</h4>
              <p>
                Report processed successfully. {uploadMutation.data.kpis_count} KPIs,{' '}
                {uploadMutation.data.charts_count} charts, and{' '}
                {uploadMutation.data.tables_count} tables extracted.
              </p>
              <p className="redirect-message">Redirecting to report...</p>
            </div>
          </div>
        )}

        {uploadMutation.isError && (
          <div className="upload-status error">
            <XCircle size={24} />
            <div>
              <h4>Upload Failed</h4>
              <p>{(uploadMutation.error as Error).message}</p>
              <button
                className="btn btn-secondary"
                onClick={() => uploadMutation.reset()}
              >
                Try Again
              </button>
            </div>
          </div>
        )}
      </div>

      <div className="upload-info">
        <h3>What happens next?</h3>
        <div className="info-steps">
          <div className="info-step">
            <div className="step-number">1</div>
            <div className="step-content">
              <h4>Upload</h4>
              <p>Your PDF file is securely uploaded to our servers</p>
            </div>
          </div>
          <div className="info-step">
            <div className="step-number">2</div>
            <div className="step-content">
              <h4>AI Analysis</h4>
              <p>Our AI extracts KPIs, charts, tables, and key insights</p>
            </div>
          </div>
          <div className="info-step">
            <div className="step-number">3</div>
            <div className="step-content">
              <h4>View Results</h4>
              <p>Access and analyze your structured financial data</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
