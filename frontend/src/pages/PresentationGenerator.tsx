import { useState } from 'react';
import { useQuery, useMutation } from '@tanstack/react-query';
import { reportsApi } from '../lib/api';
import { Loader2, FileText, Sparkles } from 'lucide-react';
import ReactMarkdown from 'react-markdown';

export default function PresentationGenerator() {
  const [selectedCompanyId, setSelectedCompanyId] = useState<string>('');
  const [generatedPresentation, setGeneratedPresentation] = useState<string>('');

  // Fetch companies
  const { data: companies = [], isLoading: isLoadingCompanies } = useQuery({
    queryKey: ['companies'],
    queryFn: reportsApi.getCompanies,
  });

  // Generate presentation mutation
  const generateMutation = useMutation({
    mutationFn: (companyId: string) => reportsApi.generatePresentation(companyId),
    onSuccess: (data) => {
      setGeneratedPresentation(data.presentation);
    },
  });

  const handleGenerate = () => {
    if (selectedCompanyId) {
      setGeneratedPresentation('');
      generateMutation.mutate(selectedCompanyId);
    }
  };

  return (
    <div className="page-container">
      <div className="page-header">
        <div className="page-header-content">
          <div className="page-title-group">
            <Sparkles size={32} className="page-icon" />
            <div>
              <h1 className="page-title">Investor Presentation Generator</h1>
              <p className="page-description">
                Generate comprehensive investor presentations from structured data
              </p>
            </div>
          </div>
        </div>
      </div>

      <div className="content-section">
        {/* Company Selection */}
        <div className="card">
          <div className="card-header">
            <h3>Select Company</h3>
          </div>
          <div className="card-body">
            {isLoadingCompanies ? (
              <div className="loading-state">
                <Loader2 className="spinner" />
                <p>Loading companies...</p>
              </div>
            ) : companies.length === 0 ? (
              <div className="empty-state">
                <FileText size={48} />
                <p>No companies found. Please upload some reports first.</p>
              </div>
            ) : (
              <div className="form-group">
                <select
                  className="form-select"
                  value={selectedCompanyId}
                  onChange={(e) => setSelectedCompanyId(e.target.value)}
                  disabled={generateMutation.isPending}
                >
                  <option value="">-- Select a company --</option>
                  {companies.map((company) => (
                    <option key={company.id} value={company.id}>
                      {company.name}
                    </option>
                  ))}
                </select>

                <button
                  className="btn btn-primary"
                  onClick={handleGenerate}
                  disabled={!selectedCompanyId || generateMutation.isPending}
                  style={{ marginTop: '1rem' }}
                >
                  {generateMutation.isPending ? (
                    <>
                      <Loader2 className="spinner" size={18} />
                      Generating Presentation...
                    </>
                  ) : (
                    <>
                      <Sparkles size={18} />
                      Generate Presentation
                    </>
                  )}
                </button>

                {generateMutation.isError && (
                  <div className="error-message" style={{ marginTop: '1rem' }}>
                    <p>
                      Error:{' '}
                      {generateMutation.error instanceof Error
                        ? generateMutation.error.message
                        : 'Failed to generate presentation'}
                    </p>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>

        {/* Generated Presentation */}
        {generatedPresentation && (
          <div className="card">
            <div className="card-header">
              <h3>Generated Presentation</h3>
            </div>
            <div className="card-body">
              <div className="presentation-content">
                <ReactMarkdown>{generatedPresentation}</ReactMarkdown>
              </div>
            </div>
          </div>
        )}
      </div>

      <style>{`
        .form-group {
          display: flex;
          flex-direction: column;
        }

        .form-select {
          padding: 0.75rem;
          font-size: 1rem;
          border: 1px solid #e5e7eb;
          border-radius: 0.5rem;
          background-color: white;
          cursor: pointer;
          transition: border-color 0.2s;
        }

        .form-select:hover {
          border-color: #3b82f6;
        }

        .form-select:focus {
          outline: none;
          border-color: #3b82f6;
          box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
        }

        .form-select:disabled {
          background-color: #f9fafb;
          cursor: not-allowed;
        }

        .btn {
          display: inline-flex;
          align-items: center;
          gap: 0.5rem;
          padding: 0.75rem 1.5rem;
          font-size: 1rem;
          font-weight: 500;
          border: none;
          border-radius: 0.5rem;
          cursor: pointer;
          transition: all 0.2s;
        }

        .btn-primary {
          background-color: #3b82f6;
          color: white;
        }

        .btn-primary:hover:not(:disabled) {
          background-color: #2563eb;
        }

        .btn:disabled {
          opacity: 0.5;
          cursor: not-allowed;
        }

        .spinner {
          animation: spin 1s linear infinite;
        }

        @keyframes spin {
          from {
            transform: rotate(0deg);
          }
          to {
            transform: rotate(360deg);
          }
        }

        .error-message {
          padding: 1rem;
          background-color: #fee2e2;
          border: 1px solid #fecaca;
          border-radius: 0.5rem;
          color: #dc2626;
        }

        .presentation-content {
          line-height: 1.8;
          max-width: none;
        }

        .presentation-content h2 {
          font-size: 1.875rem;
          font-weight: 700;
          margin-top: 2rem;
          margin-bottom: 1rem;
          padding-bottom: 0.5rem;
          border-bottom: 2px solid #e5e7eb;
          color: #1f2937;
        }

        .presentation-content h3 {
          font-size: 1.5rem;
          font-weight: 600;
          margin-top: 1.5rem;
          margin-bottom: 0.75rem;
          color: #374151;
        }

        .presentation-content h4 {
          font-size: 1.25rem;
          font-weight: 600;
          margin-top: 1rem;
          margin-bottom: 0.5rem;
          color: #4b5563;
        }

        .presentation-content p {
          margin-bottom: 1rem;
          color: #374151;
        }

        .presentation-content ul,
        .presentation-content ol {
          margin-bottom: 1rem;
          padding-left: 2rem;
        }

        .presentation-content li {
          margin-bottom: 0.5rem;
          color: #374151;
        }

        .presentation-content table {
          width: 100%;
          border-collapse: collapse;
          margin: 1.5rem 0;
          font-size: 0.95rem;
        }

        .presentation-content th {
          background-color: #f9fafb;
          padding: 0.75rem;
          text-align: left;
          font-weight: 600;
          border: 1px solid #e5e7eb;
          color: #1f2937;
        }

        .presentation-content td {
          padding: 0.75rem;
          border: 1px solid #e5e7eb;
          color: #374151;
        }

        .presentation-content tr:nth-child(even) {
          background-color: #f9fafb;
        }

        .presentation-content code {
          background-color: #f3f4f6;
          padding: 0.2rem 0.4rem;
          border-radius: 0.25rem;
          font-family: monospace;
          font-size: 0.9em;
        }

        .presentation-content hr {
          margin: 2rem 0;
          border: none;
          border-top: 1px solid #e5e7eb;
        }

        .presentation-content blockquote {
          border-left: 4px solid #3b82f6;
          padding-left: 1rem;
          margin: 1.5rem 0;
          color: #6b7280;
          font-style: italic;
        }

        .presentation-content strong {
          font-weight: 600;
          color: #1f2937;
        }

        .presentation-content em {
          font-style: italic;
        }
      `}</style>
    </div>
  );
}
