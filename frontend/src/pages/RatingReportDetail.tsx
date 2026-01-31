import { useQuery } from '@tanstack/react-query';
import { useParams, Link } from 'react-router-dom';
import { reportsApi } from '../lib/api';
import { ArrowLeft, Building, Calendar, TrendingUp, Users, Droplets, Leaf, Clock } from 'lucide-react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import './RatingReportDetail.css';

export default function RatingReportDetail() {
  const { reportId } = useParams<{ reportId: string }>();

  const { data: report, isLoading: loadingReport } = useQuery({
    queryKey: ['report', reportId],
    queryFn: () => reportsApi.getReport(reportId!),
    enabled: !!reportId,
  });

  const { data: ratingReport } = useQuery({
    queryKey: ['rating-report', reportId],
    queryFn: () => reportsApi.getRatingReport(reportId!),
    enabled: !!reportId,
  });

  const { data: drivers } = useQuery({
    queryKey: ['rating-drivers', reportId],
    queryFn: () => reportsApi.getRatingDrivers(reportId!),
    enabled: !!reportId,
  });

  const { data: metrics } = useQuery({
    queryKey: ['rating-metrics', reportId],
    queryFn: () => reportsApi.getRatingMetrics(reportId!),
    enabled: !!reportId,
  });

  const { data: scorecardFactors } = useQuery({
    queryKey: ['rating-scorecard', reportId],
    queryFn: () => reportsApi.getRatingScorecardFactors(reportId!),
    enabled: !!reportId,
  });

  const { data: peers } = useQuery({
    queryKey: ['rating-peers', reportId],
    queryFn: () => reportsApi.getRatingPeers(reportId!),
    enabled: !!reportId,
  });

  const { data: liquidity } = useQuery({
    queryKey: ['rating-liquidity', reportId],
    queryFn: () => reportsApi.getRatingLiquidity(reportId!),
    enabled: !!reportId,
  });

  const { data: esgScores } = useQuery({
    queryKey: ['rating-esg', reportId],
    queryFn: () => reportsApi.getRatingESGScores(reportId!),
    enabled: !!reportId,
  });

  const { data: history } = useQuery({
    queryKey: ['rating-history', reportId],
    queryFn: () => reportsApi.getRatingHistory(reportId!),
    enabled: !!reportId,
  });

  if (loadingReport) {
    return (
      <div className="loading">
        <div className="spinner"></div>
      </div>
    );
  }

  if (!report || !ratingReport) {
    return <div className="error">Rating report not found</div>;
  }

  // Group drivers by type
  const strengths = drivers?.filter(d => d.driver_type === 'strength') || [];
  const challenges = drivers?.filter(d => d.driver_type === 'challenge') || [];
  const upgradeTriggers = drivers?.filter(d => d.driver_type === 'upgrade_trigger') || [];
  const downgradeTriggers = drivers?.filter(d => d.driver_type === 'downgrade_trigger') || [];

  // Get outlook class for color coding
  const getOutlookClass = (outlook: string | null) => {
    if (!outlook) return '';
    const lower = outlook.toLowerCase();
    if (lower === 'positive') return 'outlook-positive';
    if (lower === 'negative') return 'outlook-negative';
    return 'outlook-stable';
  };

  return (
    <div className="rating-report-detail">
      <div className="report-header">
        <Link to="/rating-reports" className="back-link">
          <ArrowLeft size={20} />
          Back to Rating Reports
        </Link>

        <div className="report-title-section">
          <div className="agency-badge">{ratingReport.agency}</div>
          <h1>{ratingReport.rated_entity_name || 'Untitled Rating Report'}</h1>

          <div className="rating-overview">
            <div className="rating-box">
              <div className="rating-label">Rating</div>
              <div className="rating-value">{ratingReport.primary_rating}</div>
              {ratingReport.primary_rating_type && (
                <div className="rating-type">{ratingReport.primary_rating_type}</div>
              )}
            </div>

            {ratingReport.outlook && (
              <div className={`outlook-box ${getOutlookClass(ratingReport.outlook)}`}>
                <div className="outlook-label">Outlook</div>
                <div className="outlook-value">{ratingReport.outlook}</div>
              </div>
            )}
          </div>

          <div className="report-meta">
            {ratingReport.sector && (
              <div className="meta-item">
                <Building size={18} />
                <span>{ratingReport.sector}</span>
              </div>
            )}
            {ratingReport.domicile && (
              <div className="meta-item">
                <span>{ratingReport.domicile}</span>
              </div>
            )}
            {ratingReport.publication_date && (
              <div className="meta-item">
                <Calendar size={18} />
                <span>{new Date(ratingReport.publication_date).toLocaleDateString()}</span>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Summary */}
      {ratingReport.summary_text && (
        <section className="section summary-section">
          <h2>Executive Summary</h2>
          <p className="summary-text">{ratingReport.summary_text}</p>
        </section>
      )}

      {/* Credit Drivers */}
      {drivers && drivers.length > 0 && (
        <section className="section">
          <div className="section-header">
            <TrendingUp size={24} />
            <h2>Credit Drivers</h2>
          </div>

          {strengths.length > 0 && (
            <div className="drivers-group">
              <h3 className="drivers-title strength-title">Credit Strengths</h3>
              <div className="drivers-list">
                {strengths.map((driver) => (
                  <div key={driver.id} className="driver-card strength-card">
                    {driver.title && <h4>{driver.title}</h4>}
                    <p>{driver.text_content}</p>
                    {driver.page_number && (
                      <div className="driver-meta">Page {driver.page_number}</div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}

          {challenges.length > 0 && (
            <div className="drivers-group">
              <h3 className="drivers-title challenge-title">Credit Challenges</h3>
              <div className="drivers-list">
                {challenges.map((driver) => (
                  <div key={driver.id} className="driver-card challenge-card">
                    {driver.title && <h4>{driver.title}</h4>}
                    <p>{driver.text_content}</p>
                    {driver.page_number && (
                      <div className="driver-meta">Page {driver.page_number}</div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}

          {upgradeTriggers.length > 0 && (
            <div className="drivers-group">
              <h3 className="drivers-title">Upgrade Triggers</h3>
              <div className="drivers-list">
                {upgradeTriggers.map((driver) => (
                  <div key={driver.id} className="driver-card trigger-card">
                    <p>{driver.text_content}</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {downgradeTriggers.length > 0 && (
            <div className="drivers-group">
              <h3 className="drivers-title">Downgrade Triggers</h3>
              <div className="drivers-list">
                {downgradeTriggers.map((driver) => (
                  <div key={driver.id} className="driver-card trigger-card">
                    <p>{driver.text_content}</p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </section>
      )}

      {/* Financial Metrics */}
      {metrics && metrics.length > 0 && (
        <section className="section">
          <div className="section-header">
            <TrendingUp size={24} />
            <h2>Key Financial Metrics</h2>
          </div>
          <div className="metrics-grid">
            {metrics.map((metric) => {
              if (metric.values.length === 0) return null;

              const chartData = metric.values
                .sort((a, b) => (a.fiscal_year || 0) - (b.fiscal_year || 0))
                .map(v => ({
                  period: v.period_label,
                  value: v.value,
                  type: v.period_type,
                }));

              return (
                <div key={metric.id} className="metric-card">
                  <h3>{metric.display_name || metric.metric_name}</h3>
                  {metric.category && (
                    <div className="metric-category">{metric.category}</div>
                  )}
                  <ResponsiveContainer width="100%" height={250}>
                    <LineChart data={chartData}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="period" />
                      <YAxis />
                      <Tooltip formatter={(value: any) => {
                        if (typeof value === 'number') {
                          return `${value.toFixed(2)}${metric.unit ? ' ' + metric.unit : ''}`;
                        }
                        return value;
                      }} />
                      <Legend />
                      <Line
                        type="monotone"
                        dataKey="value"
                        stroke="#4299e1"
                        strokeWidth={2}
                        name={metric.display_name || metric.metric_name}
                      />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              );
            })}
          </div>
        </section>
      )}

      {/* Scorecard Factors */}
      {scorecardFactors && scorecardFactors.length > 0 && (
        <section className="section">
          <div className="section-header">
            <h2>Rating Scorecard</h2>
          </div>
          <div className="table-wrapper">
            <table className="scorecard-table">
              <thead>
                <tr>
                  <th>Factor Group</th>
                  <th>Factor</th>
                  <th>Weight</th>
                  <th>Current Measure</th>
                  <th>Current Score</th>
                  <th>Forward Measure</th>
                  <th>Forward Score</th>
                </tr>
              </thead>
              <tbody>
                {scorecardFactors.map((factor) => (
                  <tr key={factor.id}>
                    <td>{factor.factor_group}</td>
                    <td>
                      {factor.factor_name}
                      {factor.subfactor_name && (
                        <div className="subfactor">{factor.subfactor_name}</div>
                      )}
                    </td>
                    <td>{factor.weight ? `${factor.weight}%` : '-'}</td>
                    <td>{factor.current_measure || '-'}</td>
                    <td><span className="score-badge">{factor.current_score || '-'}</span></td>
                    <td>{factor.forward_measure || '-'}</td>
                    <td><span className="score-badge">{factor.forward_score || '-'}</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}

      {/* Peer Comparison */}
      {peers && peers.length > 0 && (
        <section className="section">
          <div className="section-header">
            <Users size={24} />
            <h2>Peer Comparison</h2>
          </div>
          <div className="table-wrapper">
            <table className="peers-table">
              <thead>
                <tr>
                  <th>Company</th>
                  <th>Rating</th>
                  <th>Outlook</th>
                  {peers[0]?.metrics.map((m, idx) => (
                    <th key={idx}>{m.metric_name}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {peers.map((peer) => (
                  <tr key={peer.id} className={peer.is_subject_company ? 'subject-company' : ''}>
                    <td>
                      {peer.peer_name}
                      {peer.is_subject_company && <span className="badge">Subject</span>}
                    </td>
                    <td><span className="rating-badge">{peer.peer_rating || '-'}</span></td>
                    <td>{peer.peer_outlook || '-'}</td>
                    {peer.metrics.map((metric, idx) => (
                      <td key={idx}>
                        {metric.value !== null
                          ? `${metric.value.toLocaleString()}${metric.unit ? ' ' + metric.unit : ''}`
                          : metric.raw_text || '-'}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}

      {/* Liquidity Assessment */}
      {liquidity && (
        <section className="section">
          <div className="section-header">
            <Droplets size={24} />
            <h2>Liquidity Assessment</h2>
          </div>
          <div className="liquidity-content">
            {liquidity.assessment && (
              <div className="liquidity-rating">
                <span className="label">Assessment:</span>
                <span className="value">{liquidity.assessment}</span>
              </div>
            )}
            {liquidity.qualitative_summary && (
              <p className="liquidity-summary">{liquidity.qualitative_summary}</p>
            )}
            <div className="liquidity-grid">
              <div className="liquidity-column">
                <h4>Sources</h4>
                <div className="liquidity-items">
                  {liquidity.cash_and_equivalents !== null && (
                    <div className="liquidity-item">
                      <span>Cash & Equivalents</span>
                      <span>{liquidity.cash_and_equivalents.toLocaleString()}</span>
                    </div>
                  )}
                  {liquidity.undrawn_facilities !== null && (
                    <div className="liquidity-item">
                      <span>Undrawn Facilities</span>
                      <span>{liquidity.undrawn_facilities.toLocaleString()}</span>
                    </div>
                  )}
                  {liquidity.expected_cfo !== null && (
                    <div className="liquidity-item">
                      <span>Expected CFO</span>
                      <span>{liquidity.expected_cfo.toLocaleString()}</span>
                    </div>
                  )}
                  {liquidity.total_sources !== null && (
                    <div className="liquidity-item total">
                      <span>Total Sources</span>
                      <span>{liquidity.total_sources.toLocaleString()}</span>
                    </div>
                  )}
                </div>
              </div>
              <div className="liquidity-column">
                <h4>Uses</h4>
                <div className="liquidity-items">
                  {liquidity.debt_maturities_1y !== null && (
                    <div className="liquidity-item">
                      <span>Debt Maturities (1Y)</span>
                      <span>{liquidity.debt_maturities_1y.toLocaleString()}</span>
                    </div>
                  )}
                  {liquidity.capex_requirements !== null && (
                    <div className="liquidity-item">
                      <span>Capex Requirements</span>
                      <span>{liquidity.capex_requirements.toLocaleString()}</span>
                    </div>
                  )}
                  {liquidity.dividend_requirements !== null && (
                    <div className="liquidity-item">
                      <span>Dividend Requirements</span>
                      <span>{liquidity.dividend_requirements.toLocaleString()}</span>
                    </div>
                  )}
                  {liquidity.total_uses !== null && (
                    <div className="liquidity-item total">
                      <span>Total Uses</span>
                      <span>{liquidity.total_uses.toLocaleString()}</span>
                    </div>
                  )}
                </div>
              </div>
            </div>
            {liquidity.sources_to_uses_ratio !== null && (
              <div className="liquidity-ratio">
                <span className="label">Sources / Uses Ratio:</span>
                <span className="value">{liquidity.sources_to_uses_ratio.toFixed(2)}x</span>
              </div>
            )}
          </div>
        </section>
      )}

      {/* ESG Scores */}
      {esgScores && (
        <section className="section">
          <div className="section-header">
            <Leaf size={24} />
            <h2>ESG Credit Impact</h2>
          </div>
          <div className="esg-content">
            {esgScores.cis_score && (
              <div className="esg-cis">
                <div className="cis-score">{esgScores.cis_score}</div>
                {esgScores.cis_description && (
                  <p className="cis-description">{esgScores.cis_description}</p>
                )}
              </div>
            )}
            <div className="esg-scores-grid">
              {esgScores.environmental_score && (
                <div className="esg-score-card">
                  <div className="score-label">Environmental</div>
                  <div className="score-value">{esgScores.environmental_score}</div>
                  {esgScores.environmental_risks && (
                    <p className="score-risks">{esgScores.environmental_risks}</p>
                  )}
                </div>
              )}
              {esgScores.social_score && (
                <div className="esg-score-card">
                  <div className="score-label">Social</div>
                  <div className="score-value">{esgScores.social_score}</div>
                  {esgScores.social_risks && (
                    <p className="score-risks">{esgScores.social_risks}</p>
                  )}
                </div>
              )}
              {esgScores.governance_score && (
                <div className="esg-score-card">
                  <div className="score-label">Governance</div>
                  <div className="score-value">{esgScores.governance_score}</div>
                  {esgScores.governance_risks && (
                    <p className="score-risks">{esgScores.governance_risks}</p>
                  )}
                </div>
              )}
            </div>
          </div>
        </section>
      )}

      {/* Rating History */}
      {history && history.length > 0 && (
        <section className="section">
          <div className="section-header">
            <Clock size={24} />
            <h2>Rating History</h2>
          </div>
          <div className="history-timeline">
            {history.map((item, idx) => (
              <div key={idx} className="history-item">
                <div className="history-date">
                  {new Date(item.rating_date).toLocaleDateString()}
                </div>
                <div className="history-content">
                  <div className="history-rating">{item.rating}</div>
                  {item.outlook && (
                    <div className="history-outlook">{item.outlook}</div>
                  )}
                  {item.action_type && (
                    <div className="history-action">{item.action_type}</div>
                  )}
                </div>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Analyst Information */}
      {(ratingReport.analyst_name || ratingReport.methodology_name) && (
        <section className="section analyst-section">
          <h3>Additional Information</h3>
          <div className="analyst-info">
            {ratingReport.analyst_name && (
              <div className="info-item">
                <span className="label">Analyst:</span>
                <span>{ratingReport.analyst_name}</span>
                {ratingReport.analyst_location && ` (${ratingReport.analyst_location})`}
              </div>
            )}
            {ratingReport.methodology_name && (
              <div className="info-item">
                <span className="label">Methodology:</span>
                <span>{ratingReport.methodology_name}</span>
              </div>
            )}
          </div>
        </section>
      )}
    </div>
  );
}
