import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { reportsApi } from '../lib/api';
import { TrendingUp, Calendar, Building, Loader, Trash2 } from 'lucide-react';
import type { Report } from '../types/api';
import './ReportsList.css';

export default function RatingReportsList() {
  const queryClient = useQueryClient();

  const { data: reports, isLoading, error } = useQuery({
    queryKey: ['rating-reports'],
    queryFn: () => reportsApi.getReports({ document_type: 'rating_report', limit: 100 }),
  });

  const deleteMutation = useMutation({
    mutationFn: (reportId: string) => reportsApi.deleteReport(reportId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['rating-reports'] });
    },
  });

  const handleDelete = (e: React.MouseEvent, reportId: string, reportTitle: string) => {
    e.preventDefault();
    if (window.confirm(`Are you sure you want to delete "${reportTitle}"? This action cannot be undone.`)) {
      deleteMutation.mutate(reportId);
    }
  };

  return (
    <div className="reports-list">
      <div className="page-header">
        <h2>Rating Agency Reports</h2>
        <p className="page-subtitle">
          View credit ratings and analysis from Moody's, S&P, and Fitch
        </p>
      </div>

      {isLoading && (
        <div className="loading-state">
          <Loader size={48} className="spinner-icon" />
          <p>Loading rating reports...</p>
        </div>
      )}

      {error && (
        <div className="error-state">
          <p>Failed to load rating reports. Please try again.</p>
        </div>
      )}

      {!isLoading && !error && reports && reports.length === 0 && (
        <div className="empty-state">
          <TrendingUp size={64} />
          <h3>No Rating Reports Yet</h3>
          <p>Use the Upload tab to add your first rating agency report.</p>
        </div>
      )}

      {!isLoading && !error && reports && reports.length > 0 && (
        <div className="reports-grid">
          {reports.map((report: Report) => (
            <Link
              key={report.id}
              to={`/reports/${report.id}`}
              className="report-card"
            >
              <div className="report-card-header">
                <div className="report-card-title">
                  <h3>{report.title || (report.company && report.company.name) || 'Untitled Report'}</h3>
                  <span className="document-type-badge">Rating Report</span>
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

                {report.total_pages && (
                  <div className="report-info">
                    <TrendingUp size={16} />
                    <span>{report.total_pages} pages</span>
                  </div>
                )}
              </div>

              <div className="report-card-footer">
                {report.processed_at && (
                  <span className="report-date">
                    Processed: {new Date(report.processed_at).toLocaleDateString()}
                  </span>
                )}
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
