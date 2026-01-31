import { useQuery } from '@tanstack/react-query';
import { useParams, Link } from 'react-router-dom';
import { reportsApi } from '../lib/api';
import { ArrowLeft, Building, Calendar, DollarSign, FileText, TrendingUp, AlertTriangle, Target } from 'lucide-react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import RatingReportDetail from './RatingReportDetail';
import DebtPresentationDetail from './DebtPresentationDetail';
import InvestorPresentationDetail from './InvestorPresentationDetail';
import TranscriptDetail from './TranscriptDetail';
import './ReportDetail.css';

export default function ReportDetail() {
  const { reportId } = useParams<{ reportId: string }>();

  const { data: report, isLoading: loadingReport } = useQuery({
    queryKey: ['report', reportId],
    queryFn: () => reportsApi.getReport(reportId!),
    enabled: !!reportId,
  });

  const { data: ratingReport, isLoading: loadingRatingReport } = useQuery({
    queryKey: ['rating-report', reportId],
    queryFn: () => reportsApi.getRatingReport(reportId!),
    enabled: !!reportId,
  });

  const { data: debtPresentation, isLoading: loadingDebtPresentation } = useQuery({
    queryKey: ['debt-presentation', reportId],
    queryFn: () => reportsApi.getDebtPresentation(reportId!),
    enabled: !!reportId,
  });

  const { data: investorPresentation, isLoading: loadingInvestorPresentation } = useQuery({
    queryKey: ['investor-presentation-check', reportId],
    queryFn: async () => {
      const response = await fetch(`http://localhost:8001/reports/${reportId}/investor-presentation`);
      if (!response.ok) return null;
      return response.json();
    },
    enabled: !!reportId,
  });

  const { data: earningsTranscript, isLoading: loadingEarningsTranscript } = useQuery({
    queryKey: ['earnings-transcript-check', reportId],
    queryFn: async () => {
      const response = await fetch(`http://localhost:8001/reports/${reportId}/earnings-transcript`);
      if (!response.ok) return null;
      return response.json();
    },
    enabled: !!reportId,
  });

  const { data: kpis } = useQuery({
    queryKey: ['report-kpis', reportId],
    queryFn: () => reportsApi.getReportKPIs(reportId!),
    enabled: !!reportId,
  });

  const { data: charts } = useQuery({
    queryKey: ['report-charts', reportId],
    queryFn: () => reportsApi.getReportCharts(reportId!),
    enabled: !!reportId,
  });

  const { data: tables } = useQuery({
    queryKey: ['report-tables', reportId],
    queryFn: () => reportsApi.getReportTables(reportId!),
    enabled: !!reportId,
  });

  const { data: narratives } = useQuery({
    queryKey: ['report-narratives', reportId],
    queryFn: () => reportsApi.getReportNarratives(reportId!),
    enabled: !!reportId,
  });

  const { data: risks } = useQuery({
    queryKey: ['report-risks', reportId],
    queryFn: () => reportsApi.getReportRisks(reportId!),
    enabled: !!reportId,
  });

  const { data: strategies} = useQuery({
    queryKey: ['report-strategies', reportId],
    queryFn: () => reportsApi.getReportStrategies(reportId!),
    enabled: !!reportId,
  });

  // Check loading state
  if (loadingReport || loadingRatingReport || loadingDebtPresentation || loadingInvestorPresentation || loadingEarningsTranscript) {
    return (
      <div className="loading">
        <div className="spinner"></div>
      </div>
    );
  }

  // If this is a rating report, show RatingReportDetail instead
  if (ratingReport) {
    return <RatingReportDetail />;
  }

  // If this is a debt presentation, show DebtPresentationDetail instead
  if (debtPresentation) {
    return <DebtPresentationDetail />;
  }

  // If this is an investor presentation, show InvestorPresentationDetail instead
  if (investorPresentation) {
    return <InvestorPresentationDetail />;
  }

  // If this is an earnings transcript, show TranscriptDetail instead
  if (earningsTranscript) {
    return <TranscriptDetail />;
  }

  if (!report) {
    return <div className="error">Report not found</div>;
  }

  return (
    <div className="report-detail">
      <div className="report-header">
        <Link to="/" className="back-link">
          <ArrowLeft size={20} />
          Back to Reports
        </Link>

        <div className="report-title-section">
          <h1>{report.title || 'Untitled Report'}</h1>
          <div className="report-meta">
            {report.company && (
              <div className="meta-item">
                <Building size={18} />
                <span>{report.company.name}</span>
              </div>
            )}
            {report.fiscal_year && (
              <div className="meta-item">
                <Calendar size={18} />
                <span>FY {report.fiscal_year}</span>
              </div>
            )}
            {report.currency_primary && (
              <div className="meta-item">
                <DollarSign size={18} />
                <span>{report.currency_primary}</span>
              </div>
            )}
            {report.total_pages && (
              <div className="meta-item">
                <FileText size={18} />
                <span>{report.total_pages} pages</span>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* KPIs Section */}
      {kpis && kpis.length > 0 && (
        <section className="section">
          <div className="section-header">
            <TrendingUp size={24} />
            <h2>Key Performance Indicators</h2>
          </div>
          <div className="kpis-grid">
            {kpis.slice(0, 8).map((kpi) => (
              <div key={kpi.id} className="kpi-card">
                <div className="kpi-label">{kpi.name}</div>
                <div className="kpi-value">
                  {kpi.value_numeric !== null
                    ? kpi.value_numeric.toLocaleString()
                    : kpi.value_text}
                  {kpi.unit && <span className="kpi-unit"> {kpi.unit}</span>}
                </div>
                {kpi.fiscal_year && (
                  <div className="kpi-period">FY {kpi.fiscal_year}</div>
                )}
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Charts Section */}
      {charts && charts.length > 0 && (
        <section className="section">
          <div className="section-header">
            <TrendingUp size={24} />
            <h2>Charts & Visualizations</h2>
          </div>
          <div className="charts-grid">
            {charts.filter(chart => chart.series && chart.series.length > 0).map((chart) => {
              const chartData = chart.series.map((point: any) => ({
                ...point.dimension,
                value: point.value,
              }));

              return (
                <div key={chart.id} className="chart-card">
                  <h3>{chart.title}</h3>
                  <ResponsiveContainer width="100%" height={300}>
                    <LineChart data={chartData}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey={Object.keys(chartData[0] || {})[0]} />
                      <YAxis />
                      <Tooltip />
                      <Legend />
                      <Line type="monotone" dataKey="value" stroke="#4299e1" strokeWidth={2} />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              );
            })}
          </div>
        </section>
      )}

      {/* Narratives Section */}
      {narratives && narratives.length > 0 && (
        <section className="section">
          <div className="section-header">
            <FileText size={24} />
            <h2>Narratives</h2>
          </div>
          <div className="narratives-grid">
            {narratives.map((narrative) => (
              <div key={narrative.id} className="narrative-card">
                <h3>{narrative.title}</h3>
                <p>{narrative.summary}</p>
                {narrative.themes && narrative.themes.length > 0 && (
                  <div className="themes">
                    {narrative.themes.map((theme, idx) => (
                      <span key={idx} className="theme-tag">{theme}</span>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Risks Section */}
      {risks && risks.length > 0 && (
        <section className="section">
          <div className="section-header">
            <AlertTriangle size={24} />
            <h2>Risks</h2>
          </div>
          <div className="risks-grid">
            {risks.map((risk) => (
              <div key={risk.id} className="risk-card">
                <div className="risk-header">
                  <h3>{risk.name}</h3>
                  {risk.risk_category && (
                    <span className="risk-category">{risk.risk_category}</span>
                  )}
                </div>
                {risk.description && <p>{risk.description}</p>}
                {risk.mitigation && (
                  <div className="risk-mitigation">
                    <strong>Mitigation:</strong> {risk.mitigation}
                  </div>
                )}
                <div className="risk-meta">
                  {risk.likelihood && <span>Likelihood: {risk.likelihood}</span>}
                  {risk.impact && <span>Impact: {risk.impact}</span>}
                </div>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Strategies Section */}
      {strategies && strategies.length > 0 && (
        <section className="section">
          <div className="section-header">
            <Target size={24} />
            <h2>Strategic Initiatives</h2>
          </div>
          <div className="strategies-grid">
            {strategies.map((strategy) => (
              <div key={strategy.id} className="strategy-card">
                <h3>{strategy.name}</h3>
                {strategy.description && <p>{strategy.description}</p>}
                {strategy.pillars && strategy.pillars.length > 0 && (
                  <div className="pillars">
                    <strong>Pillars:</strong>
                    <ul>
                      {strategy.pillars.map((pillar, idx) => (
                        <li key={idx}>{pillar}</li>
                      ))}
                    </ul>
                  </div>
                )}
                {strategy.time_horizon && (
                  <div className="time-horizon">Time Horizon: {strategy.time_horizon}</div>
                )}
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Tables Section */}
      {tables && tables.length > 0 && (
        <section className="section">
          <div className="section-header">
            <FileText size={24} />
            <h2>Financial Tables</h2>
          </div>
          <div className="tables-container">
            {tables.filter(table => table.headers && table.rows).map((table) => (
              <div key={table.id} className="table-card">
                <h3>{table.title}</h3>
                <div className="table-wrapper">
                  <table className="data-table">
                    <thead>
                      {table.headers.map((headerRow: any, idx: number) => (
                        <tr key={idx}>
                          {headerRow.map((header: any, headerIdx: number) => (
                            <th key={headerIdx}>{header}</th>
                          ))}
                        </tr>
                      ))}
                    </thead>
                    <tbody>
                      {table.rows.map((row: any, rowIdx: number) => (
                        <tr key={rowIdx}>
                          <td className="row-label">{row.label}</td>
                          {row.values.map((value: any, valueIdx: number) => (
                            <td key={valueIdx}>
                              {typeof value === 'number' ? value.toLocaleString() : value}
                            </td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
                {table.units && (
                  <div className="table-units">Units: {table.units}</div>
                )}
              </div>
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
