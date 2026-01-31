import { useQuery } from '@tanstack/react-query';
import { useParams, Link } from 'react-router-dom';
import { reportsApi } from '../lib/api';
import { ArrowLeft, TrendingUp, Calendar, Building, Shield, Scale, Droplets, Leaf, Loader } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, Cell } from 'recharts';
import './ReportDetail.css';

export default function DebtPresentationDetail() {
  const { reportId } = useParams<{ reportId: string }>();

  const { data: report, isLoading: loadingReport } = useQuery({
    queryKey: ['report', reportId],
    queryFn: () => reportsApi.getReport(reportId!),
    enabled: !!reportId,
  });

  const { data: debtPresentation, isLoading: loadingDebtPresentation } = useQuery({
    queryKey: ['debt-presentation', reportId],
    queryFn: () => reportsApi.getDebtPresentation(reportId!),
    enabled: !!reportId,
  });

  const { data: instruments } = useQuery({
    queryKey: ['debt-instruments', reportId],
    queryFn: () => reportsApi.getDebtInstruments(reportId!),
    enabled: !!reportId,
  });

  const { data: capitalStructure} = useQuery({
    queryKey: ['debt-capital-structure', reportId],
    queryFn: () => reportsApi.getDebtCapitalStructure(reportId!),
    enabled: !!reportId,
  });

  const { data: maturityBuckets } = useQuery({
    queryKey: ['debt-maturity-buckets', reportId],
    queryFn: () => reportsApi.getDebtMaturityBuckets(reportId!),
    enabled: !!reportId,
  });

  const { data: liquidityPositions } = useQuery({
    queryKey: ['debt-liquidity-positions', reportId],
    queryFn: () => reportsApi.getDebtLiquidityPositions(reportId!),
    enabled: !!reportId,
  });

  const { data: highlights } = useQuery({
    queryKey: ['debt-investor-highlights', reportId],
    queryFn: () => reportsApi.getDebtInvestorHighlights(reportId!),
    enabled: !!reportId,
  });

  if (loadingReport || loadingDebtPresentation) {
    return (
      <div className="loading-container">
        <Loader size={48} className="spinner-icon" />
        <p>Loading debt presentation...</p>
      </div>
    );
  }

  if (!report || !debtPresentation) {
    return (
      <div className="error-container">
        <p>Debt presentation not found</p>
        <Link to="/debt-presentations" className="back-link">
          <ArrowLeft size={20} />
          Back to Debt Presentations
        </Link>
      </div>
    );
  }

  const latestCapitalStructure = capitalStructure && capitalStructure.length > 0 ? capitalStructure[0] : null;
  const latestLiquidity = liquidityPositions && liquidityPositions.length > 0 ? liquidityPositions[0] : null;

  const formatCurrency = (value: number | null | undefined, unit: string = 'mn') => {
    if (value === null || value === undefined) return 'N/A';
    return `${value.toLocaleString()} ${unit}`;
  };

  const formatPercent = (value: number | null | undefined) => {
    if (value === null || value === undefined) return 'N/A';
    return `${value.toFixed(2)}%`;
  };

  const getRatingColor = (rating: string) => {
    const r = rating.toUpperCase();
    if (r.startsWith('AA') || r.startsWith('A')) return '#10b981'; // green
    if (r.startsWith('BB') || r.startsWith('B')) return '#f59e0b'; // amber
    return '#ef4444'; // red
  };

  const getInstrumentColor = (type: string | null) => {
    if (!type) return '#6b7280';
    const t = type.toLowerCase();
    if (t.includes('sukuk')) return '#3b82f6'; // blue
    if (t.includes('bond')) return '#8b5cf6'; // purple
    if (t.includes('bank') || t.includes('debt')) return '#10b981'; // green
    if (t.includes('hybrid')) return '#f59e0b'; // amber
    return '#6b7280'; // gray
  };

  const getCategoryIcon = (category: string | null) => {
    if (!category) return { icon: <Shield size={22} />, gradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', color: '#667eea' };
    const c = category.toLowerCase();
    if (c.includes('credit') || c.includes('strength'))
      return { icon: <Shield size={22} />, gradient: 'linear-gradient(135deg, #10b981 0%, #059669 100%)', color: '#10b981' };
    if (c.includes('leverage') || c.includes('policy'))
      return { icon: <Scale size={22} />, gradient: 'linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)', color: '#3b82f6' };
    if (c.includes('liquidity'))
      return { icon: <Droplets size={22} />, gradient: 'linear-gradient(135deg, #06b6d4 0%, #0891b2 100%)', color: '#06b6d4' };
    if (c.includes('sustainability') || c.includes('green'))
      return { icon: <Leaf size={22} />, gradient: 'linear-gradient(135deg, #22c55e 0%, #16a34a 100%)', color: '#22c55e' };
    if (c.includes('funding') || c.includes('strategy'))
      return { icon: <TrendingUp size={22} />, gradient: 'linear-gradient(135deg, #8b5cf6 0%, #7c3aed 100%)', color: '#8b5cf6' };
    return { icon: <TrendingUp size={22} />, gradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', color: '#667eea' };
  };

  return (
    <div className="report-detail">
      <Link to="/debt-presentations" className="back-link">
        <ArrowLeft size={20} />
        Back to Debt Presentations
      </Link>

      {/* Header */}
      <div className="report-header">
        <h1>{debtPresentation.issuer_name || report.title}</h1>
        {debtPresentation.group_name && (
          <p className="report-subtitle">{debtPresentation.group_name}</p>
        )}
        <div className="report-meta">
          {debtPresentation.presentation_date && (
            <span>
              <Calendar size={16} />
              {new Date(debtPresentation.presentation_date).toLocaleDateString()}
            </span>
          )}
          {debtPresentation.jurisdiction && (
            <span>
              <Building size={16} />
              {debtPresentation.jurisdiction}
            </span>
          )}
          {debtPresentation.format && (
            <span className="format-badge">{debtPresentation.format}</span>
          )}
        </div>
      </div>

      {/* Ratings */}
      {debtPresentation.issuer_ratings && debtPresentation.issuer_ratings.length > 0 && (
        <div className="section">
          <h2>Issuer Ratings</h2>
          <div className="ratings-grid">
            {debtPresentation.issuer_ratings.map((rating, idx) => (
              <div key={idx} className="rating-badge" style={{ borderColor: getRatingColor(rating) }}>
                <span className="rating-value" style={{ color: getRatingColor(rating) }}>
                  {rating}
                </span>
                {debtPresentation.rating_agencies && debtPresentation.rating_agencies[idx] && (
                  <span className="rating-agency">{debtPresentation.rating_agencies[idx]}</span>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Key Metrics Row */}
      {latestCapitalStructure && (
        <div className="section">
          <h2>Key Metrics</h2>
          <div className="metrics-grid">
            {latestCapitalStructure.total_debt !== null && (
              <div className="metric-card">
                <div className="metric-label">Total Debt</div>
                <div className="metric-value">{formatCurrency(latestCapitalStructure.total_debt, debtPresentation.currency_primary || 'mn')}</div>
              </div>
            )}
            {latestCapitalStructure.net_debt_to_ebitda !== null && (
              <div className="metric-card">
                <div className="metric-label">Net Debt / EBITDA</div>
                <div className="metric-value">{latestCapitalStructure.net_debt_to_ebitda.toFixed(2)}x</div>
              </div>
            )}
            {latestCapitalStructure.ltv_pct !== null && (
              <div className="metric-card">
                <div className="metric-label">LTV</div>
                <div className="metric-value">{formatPercent(latestCapitalStructure.ltv_pct)}</div>
              </div>
            )}
            {latestCapitalStructure.avg_maturity_years !== null && (
              <div className="metric-card">
                <div className="metric-label">Avg Maturity</div>
                <div className="metric-value">{latestCapitalStructure.avg_maturity_years.toFixed(1)} years</div>
              </div>
            )}
            {latestCapitalStructure.cost_of_debt_pct !== null && (
              <div className="metric-card">
                <div className="metric-label">Cost of Debt</div>
                <div className="metric-value">{formatPercent(latestCapitalStructure.cost_of_debt_pct)}</div>
              </div>
            )}
            {latestLiquidity && latestLiquidity.total_liquidity !== null && (
              <div className="metric-card">
                <div className="metric-label">Total Liquidity</div>
                <div className="metric-value">{formatCurrency(latestLiquidity.total_liquidity, debtPresentation.currency_primary || 'mn')}</div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Credit Highlights */}
      {highlights && highlights.length > 0 && (
        <div className="section">
          <h2>Key Credit Highlights</h2>
          <div className="highlights-grid">
            {highlights
              .sort((a, b) => (a.ordinal || 0) - (b.ordinal || 0))
              .map((highlight) => {
                const categoryData = getCategoryIcon(highlight.category);
                return (
                  <div key={highlight.id} className="highlight-card">
                    <div className="highlight-icon" style={{ background: categoryData.gradient }}>
                      {categoryData.icon}
                    </div>
                    <div className="highlight-content">
                      <div className="highlight-category" style={{ color: categoryData.color }}>
                        {highlight.category?.replace(/_/g, ' ').toUpperCase()}
                      </div>
                      <div className="highlight-text">{highlight.text_body}</div>
                    </div>
                  </div>
                );
              })}
          </div>
        </div>
      )}

      {/* Debt Instruments Table */}
      {instruments && instruments.length > 0 && (
        <div className="section">
          <h2>Debt Instruments</h2>
          <div className="table-container">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Name</th>
                  <th>Type</th>
                  <th>ISIN</th>
                  <th>Maturity</th>
                  <th>Size</th>
                  <th>Coupon</th>
                  <th>Green</th>
                </tr>
              </thead>
              <tbody>
                {instruments
                  .sort((a, b) => {
                    if (!a.maturity_date) return 1;
                    if (!b.maturity_date) return -1;
                    return new Date(a.maturity_date).getTime() - new Date(b.maturity_date).getTime();
                  })
                  .map((instrument) => (
                    <tr key={instrument.id}>
                      <td>{instrument.name || 'Unnamed'}</td>
                      <td>
                        <span
                          className="instrument-type-badge"
                          style={{ backgroundColor: getInstrumentColor(instrument.instrument_type) }}
                        >
                          {instrument.instrument_type || 'N/A'}
                        </span>
                      </td>
                      <td className="monospace">{instrument.isin || 'N/A'}</td>
                      <td>
                        {instrument.maturity_date
                          ? new Date(instrument.maturity_date).toLocaleDateString()
                          : 'N/A'}
                      </td>
                      <td>{instrument.issue_size_text || formatCurrency(instrument.issue_size)}</td>
                      <td>
                        {instrument.coupon_rate !== null
                          ? `${instrument.coupon_rate}%`
                          : 'N/A'}
                      </td>
                      <td>
                        {instrument.green_or_sustainable && (
                          <Leaf size={16} style={{ color: '#10b981' }} />
                        )}
                      </td>
                    </tr>
                  ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Maturity Profile */}
      {maturityBuckets && maturityBuckets.length > 0 && (
        <div className="section">
          <h2>Debt Maturity Profile</h2>
          <ResponsiveContainer width="100%" height={400}>
            <BarChart
              data={maturityBuckets
                .sort((a, b) => {
                  if (a.year_label && b.year_label) {
                    return a.year_label.localeCompare(b.year_label);
                  }
                  return 0;
                })
                .map((bucket) => ({
                  year: bucket.year_label || 'N/A',
                  amount: bucket.amount || 0,
                  instrumentGroup: bucket.instrument_group,
                  unit: bucket.amount_unit || 'mn',
                }))}
              margin={{ top: 20, right: 30, left: 20, bottom: 60 }}
            >
              <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
              <XAxis
                dataKey="year"
                angle={-45}
                textAnchor="end"
                height={80}
                tick={{ fontSize: 12 }}
              />
              <YAxis
                tick={{ fontSize: 12 }}
                label={{ value: debtPresentation.currency_primary || 'Amount', angle: -90, position: 'insideLeft' }}
              />
              <Tooltip
                formatter={(value: number, _name: string, props: any) => [
                  `${value.toLocaleString()} ${props.payload.unit}`,
                  props.payload.instrumentGroup || 'Debt'
                ]}
                labelFormatter={(label) => `Maturity: ${label}`}
                contentStyle={{ backgroundColor: '#fff', border: '1px solid #e5e7eb', borderRadius: '6px' }}
              />
              <Legend
                wrapperStyle={{ paddingTop: '20px' }}
                formatter={(_value, entry: any) => entry.payload?.instrumentGroup || 'Debt'}
              />
              <Bar dataKey="amount" radius={[4, 4, 0, 0]}>
                {maturityBuckets
                  .sort((a, b) => {
                    if (a.year_label && b.year_label) {
                      return a.year_label.localeCompare(b.year_label);
                    }
                    return 0;
                  })
                  .map((bucket, index) => (
                    <Cell key={`cell-${index}`} fill={getInstrumentColor(bucket.instrument_group)} />
                  ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}

      {/* Liquidity Position */}
      {latestLiquidity && (
        <div className="section">
          <h2>Liquidity Position</h2>
          <div className="liquidity-breakdown">
            {latestLiquidity.cash_unrestricted !== null && (
              <div className="liquidity-item">
                <span className="liquidity-label">Cash & Equivalents</span>
                <span className="liquidity-value">{formatCurrency(latestLiquidity.cash_unrestricted, debtPresentation.currency_primary || 'mn')}</span>
              </div>
            )}
            {latestLiquidity.undrawn_facilities !== null && (
              <div className="liquidity-item">
                <span className="liquidity-label">Undrawn Facilities</span>
                <span className="liquidity-value">{formatCurrency(latestLiquidity.undrawn_facilities, debtPresentation.currency_primary || 'mn')}</span>
              </div>
            )}
            {latestLiquidity.rcf_available !== null && (
              <div className="liquidity-item">
                <span className="liquidity-label">RCF Available</span>
                <span className="liquidity-value">{formatCurrency(latestLiquidity.rcf_available, debtPresentation.currency_primary || 'mn')}</span>
              </div>
            )}
            {latestLiquidity.notes && (
              <div className="liquidity-notes">
                <p>{latestLiquidity.notes}</p>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
