import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { reportsApi } from '../lib/api';
import { Building, Calendar, FileText, TrendingUp, Trash2 } from 'lucide-react';
import type { Report } from '../types/api';
import './ReportsList.css';

export default function ReportsList() {
  const queryClient = useQueryClient();

  const { data: reports, isLoading, error } = useQuery({
    queryKey: ['reports'],
    queryFn: () => reportsApi.getReports({ limit: 100 }), // Show all document types
  });

  const deleteMutation = useMutation({
    mutationFn: (reportId: string) => reportsApi.deleteReport(reportId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['reports'] });
    },
  });

  const handleDelete = (e: React.MouseEvent, reportId: string, reportTitle: string) => {
    e.preventDefault(); // Prevent navigation to report detail
    if (window.confirm(`Are you sure you want to delete "${reportTitle}"? This action cannot be undone.`)) {
      deleteMutation.mutate(reportId);
    }
  };

  if (isLoading) {
    return (
      <div className="loading">
        <div className="spinner"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="error">
        Error loading reports: {(error as Error).message}
      </div>
    );
  }

  return (
    <div className="reports-list">
      <div className="page-header">
        <h2>All Reports</h2>
        <p className="page-subtitle">
          {reports?.length || 0} report{reports?.length !== 1 ? 's' : ''} available
        </p>
      </div>

      {!reports || reports.length === 0 ? (
        <div className="empty-state">
          <FileText size={48} />
          <h3>No reports yet</h3>
          <p>Upload your first annual report to get started</p>
          <Link to="/upload" className="btn btn-primary">
            Upload Report
          </Link>
        </div>
      ) : (
        <div className="reports-grid">
          {reports.map((report: Report) => (
            <Link
              key={report.id}
              to={`/reports/${report.id}`}
              className="report-card"
            >
              <div className="report-card-header">
                <div className="report-card-title">
                  <h3>{report.title || 'Untitled Report'}</h3>
                  {report.document_type && report.document_type !== 'annual_report' && (
                    <span className="document-type-badge">
                      {report.document_type.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}
                    </span>
                  )}
                </div>
                <div className="report-card-actions">
                  <span className={`status-badge status-${report.processing_status}`}>
                    {report.processing_status}
                  </span>
                  <button
                    className="btn-icon btn-delete"
                    onClick={(e) => handleDelete(e, report.id, report.title || 'Untitled Report')}
                    title="Delete report"
                    disabled={deleteMutation.isPending}
                  >
                    <Trash2 size={18} />
                  </button>
                </div>
              </div>

              <div className="report-card-body">
                {report.company && (
                  <div className="report-info">
                    <Building size={16} />
                    <span>{report.company.name}</span>
                  </div>
                )}

                {report.fiscal_year && (
                  <div className="report-info">
                    <Calendar size={16} />
                    <span>FY {report.fiscal_year}</span>
                  </div>
                )}

                {report.currency_primary && (
                  <div className="report-info">
                    <TrendingUp size={16} />
                    <span>{report.currency_primary}</span>
                  </div>
                )}

                {report.total_pages && (
                  <div className="report-info">
                    <FileText size={16} />
                    <span>{report.total_pages} pages</span>
                  </div>
                )}
              </div>

              <div className="report-card-footer">
                <span className="report-date">
                  Processed: {new Date(report.processed_at || report.created_at).toLocaleDateString()}
                </span>
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
