import { useQuery } from '@tanstack/react-query';
import { useParams } from 'react-router-dom';
import { reportsApi } from '../lib/api';
import { Loader, Building, Calendar, DollarSign,  Briefcase, Target } from 'lucide-react';
import './InvestorPresentationDetail.css';

export default function InvestorPresentationDetail() {
  const { reportId } = useParams<{ reportId: string }>();

  const { data: report, isLoading: reportLoading } = useQuery({
    queryKey: ['report', reportId],
    queryFn: () => reportsApi.getReport(reportId!),
    enabled: !!reportId,
  });

  const { data: investorPresentation, isLoading: presLoading } = useQuery({
    queryKey: ['investor-presentation', reportId],
    queryFn: async () => {
      const response = await fetch(`${import.meta.env.VITE_API_URL}/reports/${reportId}/investor-presentation`);
      if (!response.ok) throw new Error('Failed to fetch investor presentation data');
      return response.json();
    },
    enabled: !!reportId,
  });

  const { data: kpis } = useQuery({
    queryKey: ['investor-kpis', reportId],
    queryFn: async () => {
      const response = await fetch(`${import.meta.env.VITE_API_URL}/reports/${reportId}/investor-kpis`);
      if (!response.ok) return [];
      return response.json();
    },
    enabled: !!reportId,
  });

  const { data: segments } = useQuery({
    queryKey: ['investor-segments', reportId],
    queryFn: async () => {
      const response = await fetch(`${import.meta.env.VITE_API_URL}/reports/${reportId}/investor-segments`);
      if (!response.ok) return [];
      return response.json();
    },
    enabled: !!reportId,
  });

  const { data: guidance } = useQuery({
    queryKey: ['investor-guidance', reportId],
    queryFn: async () => {
      const response = await fetch(`${import.meta.env.VITE_API_URL}/reports/${reportId}/investor-guidance`);
      if (!response.ok) return [];
      return response.json();
    },
    enabled: !!reportId,
  });

  const { data: projects } = useQuery({
    queryKey: ['investor-pipeline-projects', reportId],
    queryFn: async () => {
      const response = await fetch(`${import.meta.env.VITE_API_URL}/reports/${reportId}/investor-pipeline-projects`);
      if (!response.ok) return [];
      return response.json();
    },
    enabled: !!reportId,
  });

  const { data: highlights } = useQuery({
    queryKey: ['investor-highlights', reportId],
    queryFn: async () => {
      const response = await fetch(`${import.meta.env.VITE_API_URL}/reports/${reportId}/investor-highlights`);
      if (!response.ok) return [];
      return response.json();
    },
    enabled: !!reportId,
  });

  const { data: tables } = useQuery({
    queryKey: ['investor-tables', reportId],
    queryFn: async () => {
      const response = await fetch(`${import.meta.env.VITE_API_URL}/reports/${reportId}/investor-tables`);
      if (!response.ok) return [];
      return response.json();
    },
    enabled: !!reportId,
  });

  if (reportLoading || presLoading) {
    return (
      <div className="loading-state">
        <Loader size={48} className="spinner-icon" />
        <p>Loading investor presentation...</p>
      </div>
    );
  }

  if (!report || !investorPresentation) {
    return (
      <div className="error-state">
        <p>Investor presentation not found</p>
      </div>
    );
  }

  const groupedHighlights = highlights?.reduce((acc: any, h: any) => {
    const cat = h.category || 'Other';
    if (!acc[cat]) acc[cat] = [];
    acc[cat].push(h);
    return acc;
  }, {}) || {};

  const financialKPIs = kpis?.filter((k: any) =>
    k.kpi_category?.toLowerCase().includes('financial') ||
    k.kpi_name?.toLowerCase().match(/revenue|profit|ebitda|income/)
  ) || [];

  const operationalKPIs = kpis?.filter((k: any) =>
    !financialKPIs.includes(k)
  ) || [];

  return (
    <div className="report-detail">
      {/* Header */}
      <div className="report-header">
        <div className="report-header-content">
          <h1>{investorPresentation.presentation_title || report.title || 'Investor Presentation'}</h1>
          <div className="report-meta">
            {report.company?.name && (
              <div className="meta-item">
                <Building size={16} />
                <span>{report.company.name}</span>
              </div>
            )}
            {investorPresentation.presentation_date && (
              <div className="meta-item">
                <Calendar size={16} />
                <span>{new Date(investorPresentation.presentation_date).toLocaleDateString()}</span>
              </div>
            )}
            {investorPresentation.fiscal_period && (
              <div className="meta-item">
                <Target size={16} />
                <span>{investorPresentation.fiscal_period}</span>
              </div>
            )}
            {investorPresentation.currency_primary && (
              <div className="meta-item">
                <DollarSign size={16} />
                <span>{investorPresentation.currency_primary}</span>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Executive Highlights */}
      {Object.keys(groupedHighlights).length > 0 && (
        <section className="detail-section">
          <h2>Executive Highlights</h2>
          {Object.entries(groupedHighlights).map(([category, items]: [string, any]) => (
            <div key={category} className="highlights-category">
              <h3 className="category-title">{category}</h3>
              <ul className="highlights-list">
                {items.map((h: any, idx: number) => (
                  <li key={idx}>
                    <strong>{h.title}</strong>
                    {h.description && `: ${h.description}`}
                    {h.metric_value && ` (${h.metric_value}${h.metric_unit ? ' ' + h.metric_unit : ''})`}
                    <span className="evidence"> [p.{h.page_number}]</span>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </section>
      )}

      {/* Company Overview */}
      {investorPresentation.company_overview && (
        <section className="detail-section">
          <h2>Company Overview</h2>
          <p className="overview-text">{investorPresentation.company_overview}</p>
        </section>
      )}

      {/* Financial KPIs */}
      {financialKPIs.length > 0 && (
        <section className="detail-section">
          <h2>Key Financial Metrics</h2>
          <div className="kpi-grid">
            {financialKPIs.slice(0, 8).map((kpi: any, idx: number) => (
              <div key={idx} className="kpi-card">
                <div className="kpi-label">{kpi.kpi_name}</div>
                <div className="kpi-value">
                  {kpi.kpi_value} {kpi.kpi_unit}
                  {kpi.change_percent && (
                    <span className={`kpi-change ${parseFloat(kpi.change_percent) >= 0 ? 'positive' : 'negative'}`}>
                      {parseFloat(kpi.change_percent) >= 0 ? '↑' : '↓'} {Math.abs(parseFloat(kpi.change_percent))}%
                    </span>
                  )}
                </div>
                {kpi.previous_value && (
                  <div className="kpi-previous">Previous: {kpi.previous_value}</div>
                )}
                <div className="kpi-evidence">[p.{kpi.page_number}]</div>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Business Segments */}
      {segments && segments.length > 0 && (
        <section className="detail-section">
          <h2>Business Segments</h2>
          <div className="segments-grid">
            {segments.map((seg: any, idx: number) => (
              <div key={idx} className="segment-card">
                <h3>{seg.segment_name}</h3>
                {seg.segment_description && <p className="segment-desc">{seg.segment_description}</p>}
                <div className="segment-metrics">
                  {seg.revenue && (
                    <div className="metric-row">
                      <span className="metric-label">Revenue:</span>
                      <span className="metric-value">{seg.revenue} {seg.revenue_unit}</span>
                      {seg.revenue_growth_percent && (
                        <span className={`metric-growth ${parseFloat(seg.revenue_growth_percent) >= 0 ? 'positive' : 'negative'}`}>
                          {parseFloat(seg.revenue_growth_percent) >= 0 ? '+' : ''}{seg.revenue_growth_percent}%
                        </span>
                      )}
                    </div>
                  )}
                  {seg.operating_profit && (
                    <div className="metric-row">
                      <span className="metric-label">Operating Profit:</span>
                      <span className="metric-value">{seg.operating_profit} {seg.operating_profit_unit}</span>
                    </div>
                  )}
                  {seg.operating_margin_percent && (
                    <div className="metric-row">
                      <span className="metric-label">Operating Margin:</span>
                      <span className="metric-value">{seg.operating_margin_percent}%</span>
                    </div>
                  )}
                </div>
                <div className="evidence-marker">[p.{seg.page_number}]</div>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Guidance */}
      {guidance && guidance.length > 0 && (
        <section className="detail-section">
          <h2>Forward Guidance</h2>
          <div className="guidance-table-container">
            <table className="guidance-table">
              <thead>
                <tr>
                  <th>Metric</th>
                  <th>Target</th>
                  <th>Period</th>
                  <th>Status</th>
                  <th>Evidence</th>
                </tr>
              </thead>
              <tbody>
                {guidance.map((g: any, idx: number) => (
                  <tr key={idx}>
                    <td>{g.metric_name}</td>
                    <td>
                      {g.guidance_value ||
                       (g.guidance_range_low && g.guidance_range_high
                         ? `${g.guidance_range_low} - ${g.guidance_range_high}`
                         : 'N/A')}
                      {g.unit && ` ${g.unit}`}
                    </td>
                    <td>{g.time_period || 'N/A'}</td>
                    <td>
                      {g.is_new && <span className="badge badge-blue">New</span>}
                      {g.is_reaffirmed && <span className="badge badge-green">Reaffirmed</span>}
                      {g.is_revised && <span className="badge badge-amber">Revised</span>}
                    </td>
                    <td className="evidence-cell">[p.{g.page_number}]</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}

      {/* Pipeline Projects */}
      {projects && projects.length > 0 && (
        <section className="detail-section">
          <h2>Development Pipeline</h2>
          <div className="projects-table-container">
            <table className="projects-table">
              <thead>
                <tr>
                  <th>Project</th>
                  <th>Type</th>
                  <th>Location</th>
                  <th>Investment</th>
                  <th>Status</th>
                  <th>Completion</th>
                  <th>Evidence</th>
                </tr>
              </thead>
              <tbody>
                {projects.slice(0, 15).map((p: any, idx: number) => (
                  <tr key={idx}>
                    <td><strong>{p.project_name}</strong></td>
                    <td>{p.project_type || 'N/A'}</td>
                    <td>{p.location || 'N/A'}</td>
                    <td>
                      {p.total_investment
                        ? `${p.total_investment} ${p.investment_unit || ''}`
                        : 'N/A'}
                    </td>
                    <td>{p.status || 'N/A'}</td>
                    <td>{p.completion_percent ? `${p.completion_percent}%` : 'N/A'}</td>
                    <td className="evidence-cell">[p.{p.page_number}]</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}

      {/* Strategic Priorities */}
      {investorPresentation.strategic_priorities && (
        <section className="detail-section">
          <h2>Strategic Priorities</h2>
          <p className="overview-text">{investorPresentation.strategic_priorities}</p>
        </section>
      )}

      {/* Tables Index */}
      {tables && tables.length > 0 && (
        <section className="detail-section">
          <h2>Key Tables</h2>
          <div className="tables-index">
            {tables.map((t: any, idx: number) => (
              <div key={idx} className="table-index-item">
                <div className="table-index-title">
                  <Briefcase size={16} />
                  <strong>{t.table_title || `Table ${idx + 1}`}</strong>
                </div>
                {t.table_category && <span className="table-category">{t.table_category}</span>}
                <span className="evidence-marker">[p.{t.page_number}]</span>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Operational KPIs */}
      {operationalKPIs.length > 0 && (
        <section className="detail-section">
          <h2>Operational Metrics</h2>
          <div className="kpi-list">
            {operationalKPIs.map((kpi: any, idx: number) => (
              <div key={idx} className="kpi-list-item">
                <span className="kpi-name">{kpi.kpi_name}:</span>
                <span className="kpi-value-inline">
                  {kpi.kpi_value} {kpi.kpi_unit}
                  {kpi.change_percent && (
                    <span className={`change-badge ${parseFloat(kpi.change_percent) >= 0 ? 'positive' : 'negative'}`}>
                      {parseFloat(kpi.change_percent) >= 0 ? '+' : ''}{kpi.change_percent}%
                    </span>
                  )}
                </span>
                <span className="evidence-inline">[p.{kpi.page_number}]</span>
              </div>
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
