import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useParams } from 'react-router-dom';
import { reportsApi } from '../lib/api';
import {
  Loader,
  Building,
  Calendar,
  MessageSquare,
  AlertCircle,
  CheckCircle,
  TrendingUp,
  TrendingDown,
  Brain,
  FileText,
  Target,
  DollarSign,
  Activity,
  Briefcase
} from 'lucide-react';
import './ReportDetail.css';

// ============================================================================
// Type Definitions
// ============================================================================

interface Evidence {
  speaker: string | null;
  timestamp: string | null;
  question_id: string | null;
}

interface Takeaway {
  point: string;
  evidence: Evidence;
}

interface UnresolvedQuestion {
  question: string;
  asked_by: string;
  status: 'deferred' | 'partially answered' | 'avoided';
  evidence: Evidence;
}

interface Commitment {
  commitment: string;
  owner: string;
  timing: 'immediate' | 'next quarter' | 'unspecified';
  evidence: Evidence;
}

interface FollowUpItem {
  item: string;
  expected_update: 'next earnings' | 'investor update' | 'unclear';
  evidence: Evidence;
}

interface PressurePoint {
  topic: string;
  description: string;
  evidence: Evidence;
}

interface EarningsCallInsights {
  call_flow_summary: string;
  overall_tone: 'confident' | 'cautious' | 'defensive' | 'mixed';
  management_emotion: {
    confidence: 'low' | 'medium' | 'high' | null;
    conviction: 'low' | 'medium' | 'high' | null;
    caution: 'low' | 'medium' | 'high' | null;
    defensiveness: 'low' | 'medium' | 'high' | null;
  };
  analyst_emotion: {
    pressure: 'low' | 'medium' | 'high' | null;
    skepticism: 'low' | 'medium' | 'high' | null;
    persistence: 'low' | 'medium' | 'high' | null;
  };
  key_takeaways: Takeaway[];
  unresolved_questions: UnresolvedQuestion[];
  commitments_made: Commitment[];
  follow_up_items: FollowUpItem[];
  pressure_points: PressurePoint[];
  avoided_topics: string[];
}

interface Speaker {
  id: string;
  speaker_name: string;
  speaker_role: 'executive' | 'analyst' | 'operator' | 'unknown' | null;
  title: string | null;
  organization: string | null;
  statement_count: number;
  word_count: number;
}

interface Statement {
  id: string;
  statement_type: 'prepared_remarks' | 'question' | 'answer' | 'follow_up' | 'operator' | null;
  sequence_number: number;
  text_content: string;
  page_number: number | null;
  topics_mentioned: string[] | null;
  sentiment: 'positive' | 'neutral' | 'negative' | 'mixed' | null;
  speaker: {
    id: string;
    name: string;
    role: string | null;
    title: string | null;
    organization: string | null;
  };
}

interface QAPair {
  id: string;
  analyst_name: string | null;
  analyst_firm: string | null;
  topic: string | null;
  question_summary: string;
  answer_summary: string;
  is_follow_up: boolean;
}

interface Topic {
  id: string;
  topic_name: string;
  topic_category: 'deal' | 'segment' | 'guidance' | 'strategy' | 'risk' | 'capital' | null;
  mention_count: number;
  summary_text: string | null;
}

interface Guidance {
  id: string;
  guidance_type: 'ebitda' | 'revenue' | 'margin' | 'capex' | 'leverage' | 'dividend' | 'other' | null;
  metric_name: string;
  period_label: string | null;
  value_low: number | null;
  value_high: number | null;
  value_text: string | null;
  is_reaffirmed: boolean;
  is_new: boolean;
  page_number: number | null;
}

interface Deal {
  id: string;
  deal_name: string;
  deal_type: 'acquisition' | 'jv' | 'disposal' | 'partnership' | null;
  counterparty: string | null;
  deal_value: number | null;
  deal_value_text: string | null;
  ownership_stake: number | null;
  sector: string | null;
  status: 'announced' | 'completed' | 'pending' | 'expected' | null;
  expected_close: string | null;
  key_terms_summary: string | null;
  page_number: number | null;
}

interface Metric {
  id: string;
  metric_name: string;
  metric_value: number | null;
  metric_text: string | null;
  context: string | null;
  page_number: number | null;
}

// ============================================================================
// Main Component
// ============================================================================

export default function TranscriptDetail() {
  const { reportId } = useParams<{ reportId: string }>();
  const queryClient = useQueryClient();
  const [activeTab, setActiveTab] = useState<'transcript' | 'insights'>('transcript');

  // Fetch report metadata
  const { data: report, isLoading: reportLoading } = useQuery({
    queryKey: ['report', reportId],
    queryFn: () => reportsApi.getReport(reportId!),
    enabled: !!reportId,
  });

  // Fetch transcript metadata
  const { data: transcript, isLoading: transcriptLoading } = useQuery({
    queryKey: ['earnings-transcript', reportId],
    queryFn: async () => {
      const response = await fetch(`http://localhost:8001/reports/${reportId}/earnings-transcript`);
      if (!response.ok) return null;
      return response.json();
    },
    enabled: !!reportId,
  });

  // Fetch all transcript data
  const { data: speakers } = useQuery({
    queryKey: ['transcript-speakers', reportId],
    queryFn: async () => {
      const response = await fetch(`http://localhost:8001/reports/${reportId}/transcript-speakers`);
      if (!response.ok) return { speakers: [] };
      return response.json();
    },
    enabled: !!reportId && activeTab === 'transcript',
  });

  const { data: statements } = useQuery({
    queryKey: ['transcript-statements', reportId],
    queryFn: async () => {
      const response = await fetch(`http://localhost:8001/reports/${reportId}/transcript-statements`);
      if (!response.ok) return { statements: [] };
      return response.json();
    },
    enabled: !!reportId && activeTab === 'transcript',
  });

  const { data: qaPairs } = useQuery({
    queryKey: ['transcript-qa-pairs', reportId],
    queryFn: async () => {
      const response = await fetch(`http://localhost:8001/reports/${reportId}/transcript-qa-pairs`);
      if (!response.ok) return { qa_pairs: [] };
      return response.json();
    },
    enabled: !!reportId && activeTab === 'transcript',
  });

  const { data: topics } = useQuery({
    queryKey: ['transcript-topics', reportId],
    queryFn: async () => {
      const response = await fetch(`http://localhost:8001/reports/${reportId}/transcript-topics`);
      if (!response.ok) return { topics: [] };
      return response.json();
    },
    enabled: !!reportId && activeTab === 'transcript',
  });

  const { data: guidance } = useQuery({
    queryKey: ['transcript-guidance', reportId],
    queryFn: async () => {
      const response = await fetch(`http://localhost:8001/reports/${reportId}/transcript-guidance`);
      if (!response.ok) return { guidance: [] };
      return response.json();
    },
    enabled: !!reportId && activeTab === 'transcript',
  });

  const { data: deals } = useQuery({
    queryKey: ['transcript-deals', reportId],
    queryFn: async () => {
      const response = await fetch(`http://localhost:8001/reports/${reportId}/transcript-deals`);
      if (!response.ok) return { deals: [] };
      return response.json();
    },
    enabled: !!reportId && activeTab === 'transcript',
  });

  const { data: metrics } = useQuery({
    queryKey: ['transcript-metrics', reportId],
    queryFn: async () => {
      const response = await fetch(`http://localhost:8001/reports/${reportId}/transcript-metrics`);
      if (!response.ok) return { metrics: [] };
      return response.json();
    },
    enabled: !!reportId && activeTab === 'transcript',
  });

  // Fetch insights
  const { data: insights, isLoading: insightsLoading } = useQuery<EarningsCallInsights | null>({
    queryKey: ['earnings-insights', transcript?.id],
    queryFn: async () => {
      const response = await fetch(`http://localhost:8001/earnings-transcripts/${transcript.id}/insights`);
      if (!response.ok) return null;
      return response.json();
    },
    enabled: !!transcript?.id && activeTab === 'insights',
    retry: false,
  });

  const generateInsightsMutation = useMutation({
    mutationFn: async (force: boolean = false) => {
      const response = await fetch(
        `http://localhost:8001/earnings-transcripts/${transcript.id}/generate-insights?force=${force}`,
        { method: 'POST' }
      );
      if (!response.ok) throw new Error('Failed to generate insights');
      return response.json();
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['earnings-insights', transcript?.id] });
    },
  });

  // Helper functions
  const getEmotionColor = (level: string | null) => {
    switch (level) {
      case 'high': return '#ef4444';
      case 'medium': return '#f59e0b';
      case 'low': return '#10b981';
      default: return '#6b7280';
    }
  };

  const getToneColor = (tone: string) => {
    switch (tone) {
      case 'confident': return '#10b981';
      case 'cautious': return '#f59e0b';
      case 'defensive': return '#ef4444';
      case 'mixed': return '#6b7280';
      default: return '#6b7280';
    }
  };

  const getSentimentColor = (sentiment: string | null) => {
    switch (sentiment) {
      case 'positive': return '#10b981';
      case 'negative': return '#ef4444';
      case 'mixed': return '#f59e0b';
      default: return '#6b7280';
    }
  };

  if (reportLoading || transcriptLoading) {
    return (
      <div className="loading-state">
        <Loader size={48} className="spinner-icon" />
        <p>Loading transcript...</p>
      </div>
    );
  }

  if (!report || !transcript) {
    return (
      <div className="error-state">
        <p>Transcript not found</p>
      </div>
    );
  }

  // Get executives and analysts
  const executives = speakers?.speakers?.filter((s: Speaker) => s.speaker_role === 'executive') || [];
  const analysts = speakers?.speakers?.filter((s: Speaker) => s.speaker_role === 'analyst') || [];

  return (
    <div className="report-detail">
      {/* Header */}
      <div className="report-header">
        <div className="report-header-content">
          <h1>{transcript.call_title || report.title || 'Earnings Call Transcript'}</h1>
          <div className="report-meta">
            {report.company?.name && (
              <div className="meta-item">
                <Building size={16} />
                <span>{report.company.name}</span>
              </div>
            )}
            {transcript.call_date && (
              <div className="meta-item">
                <Calendar size={16} />
                <span>{new Date(transcript.call_date).toLocaleDateString()}</span>
              </div>
            )}
            {transcript.fiscal_period && (
              <div className="meta-item">
                <Target size={16} />
                <span>{transcript.fiscal_period}</span>
              </div>
            )}
            {transcript.call_type && (
              <div className="meta-item">
                <MessageSquare size={16} />
                <span>{transcript.call_type}</span>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Tab Navigation */}
      <div className="tabs-navigation">
        <button
          className={`tab-button ${activeTab === 'transcript' ? 'active' : ''}`}
          onClick={() => setActiveTab('transcript')}
        >
          <FileText size={18} />
          Transcript Report
        </button>
        <button
          className={`tab-button ${activeTab === 'insights' ? 'active' : ''}`}
          onClick={() => setActiveTab('insights')}
        >
          <Brain size={18} />
          Insights & Analysis
        </button>
      </div>

      {/* Transcript Tab */}
      {activeTab === 'transcript' && (
        <div className="transcript-report">
          {/* 1. Call Overview */}
          <section className="detail-section">
            <h2>1. Call Overview</h2>
            <div className="overview-grid">
              <div className="overview-card">
                <div className="overview-label">Call Type</div>
                <div className="overview-value">{transcript.call_type || 'N/A'}</div>
              </div>
              <div className="overview-card">
                <div className="overview-label">Date</div>
                <div className="overview-value">
                  {transcript.call_date ? new Date(transcript.call_date).toLocaleDateString() : 'N/A'}
                </div>
              </div>
              <div className="overview-card">
                <div className="overview-label">Period</div>
                <div className="overview-value">{transcript.fiscal_period || 'N/A'}</div>
              </div>
              <div className="overview-card">
                <div className="overview-label">Duration</div>
                <div className="overview-value">
                  {transcript.duration_minutes ? `${transcript.duration_minutes} min` : 'N/A'}
                </div>
              </div>
              <div className="overview-card">
                <div className="overview-label">Executives</div>
                <div className="overview-value">{executives.length}</div>
              </div>
              <div className="overview-card">
                <div className="overview-label">Analysts</div>
                <div className="overview-value">{analysts.length}</div>
              </div>
            </div>

            {executives.length > 0 && (
              <div style={{ marginTop: '1.5rem' }}>
                <h3 style={{ fontSize: '1rem', marginBottom: '0.75rem' }}>Management Participants</h3>
                <div className="participants-list">
                  {executives.map((exec: Speaker) => (
                    <div key={exec.id} className="participant-item">
                      <span className="participant-name">{exec.speaker_name}</span>
                      {exec.title && <span className="participant-title">{exec.title}</span>}
                      <span className="participant-stats">
                        {exec.statement_count} statements, {exec.word_count.toLocaleString()} words
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {analysts.length > 0 && (
              <div style={{ marginTop: '1.5rem' }}>
                <h3 style={{ fontSize: '1rem', marginBottom: '0.75rem' }}>Analyst Participants</h3>
                <div className="participants-list">
                  {analysts.map((analyst: Speaker) => (
                    <div key={analyst.id} className="participant-item">
                      <span className="participant-name">{analyst.speaker_name}</span>
                      {analyst.organization && <span className="participant-title">{analyst.organization}</span>}
                      <span className="participant-stats">{analyst.statement_count} questions</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </section>

          {/* 2. Conversation Flow */}
          {statements && statements.statements && statements.statements.length > 0 && (
            <section className="detail-section">
              <h2>2. How the Conversation Unfolded</h2>
              <p className="section-description">
                The call progressed through {statements.statements.length} statements from {speakers?.speakers?.length || 0} participants.
              </p>
              <div className="conversation-stats">
                <div className="stat-item">
                  <span className="stat-label">Prepared Remarks</span>
                  <span className="stat-value">
                    {statements.statements.filter((s: Statement) => s.statement_type === 'prepared_remarks').length}
                  </span>
                </div>
                <div className="stat-item">
                  <span className="stat-label">Questions</span>
                  <span className="stat-value">
                    {statements.statements.filter((s: Statement) => s.statement_type === 'question').length}
                  </span>
                </div>
                <div className="stat-item">
                  <span className="stat-label">Answers</span>
                  <span className="stat-value">
                    {statements.statements.filter((s: Statement) => s.statement_type === 'answer').length}
                  </span>
                </div>
              </div>
            </section>
          )}

          {/* 3. Overall Tone & Sentiment */}
          {statements && statements.statements && statements.statements.length > 0 && (
            <section className="detail-section">
              <h2>3. Overall Tone & Emotional Signals</h2>
              <div className="sentiment-distribution">
                {['positive', 'neutral', 'negative', 'mixed'].map(sentiment => {
                  const count = statements.statements.filter((s: Statement) => s.sentiment === sentiment).length;
                  if (count === 0) return null;
                  return (
                    <div key={sentiment} className="sentiment-bar">
                      <span className="sentiment-label" style={{ color: getSentimentColor(sentiment) }}>
                        {sentiment}: {count} statements
                      </span>
                      <div className="progress-bar">
                        <div
                          className="progress-fill"
                          style={{
                            width: `${(count / statements.statements.length) * 100}%`,
                            backgroundColor: getSentimentColor(sentiment)
                          }}
                        />
                      </div>
                    </div>
                  );
                })}
              </div>
            </section>
          )}

          {/* 4. Key Points Discussed (Topics) */}
          {topics && topics.topics && topics.topics.length > 0 && (
            <section className="detail-section">
              <h2>4. Key Points Discussed</h2>
              <div className="topics-grid">
                {topics.topics.map((topic: Topic) => (
                  <div key={topic.id} className="topic-card">
                    <div className="topic-header">
                      <h3>{topic.topic_name}</h3>
                      <span className="topic-badge">{topic.topic_category || 'general'}</span>
                    </div>
                    <div className="topic-mentions">
                      <Activity size={14} />
                      <span>Mentioned {topic.mention_count} times</span>
                    </div>
                    {topic.summary_text && (
                      <p className="topic-summary">{topic.summary_text}</p>
                    )}
                  </div>
                ))}
              </div>
            </section>
          )}

          {/* 5. Key Takeaways (Q&A Pairs) */}
          {qaPairs && qaPairs.qa_pairs && qaPairs.qa_pairs.length > 0 && (
            <section className="detail-section">
              <h2>5. Key Takeaways from Q&A</h2>
              <div className="qa-pairs-list">
                {qaPairs.qa_pairs.map((qa: QAPair, idx: number) => (
                  <div key={qa.id} className="qa-pair-card">
                    <div className="qa-header">
                      <span className="qa-number">Q{idx + 1}</span>
                      <div className="qa-analyst">
                        <span className="analyst-name">{qa.analyst_name || 'Analyst'}</span>
                        {qa.analyst_firm && <span className="analyst-firm">{qa.analyst_firm}</span>}
                        {qa.is_follow_up && <span className="follow-up-badge">Follow-up</span>}
                      </div>
                    </div>
                    {qa.topic && <div className="qa-topic">Topic: {qa.topic}</div>}
                    <div className="qa-content">
                      <div className="qa-question">
                        <strong>Q:</strong> {qa.question_summary}
                      </div>
                      <div className="qa-answer">
                        <strong>A:</strong> {qa.answer_summary}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </section>
          )}

          {/* 6. Guidance & Commitments */}
          {guidance && guidance.guidance && guidance.guidance.length > 0 && (
            <section className="detail-section">
              <h2>6. Guidance & Commitments</h2>
              <div className="guidance-list">
                {guidance.guidance.map((g: Guidance) => (
                  <div key={g.id} className="guidance-card">
                    <div className="guidance-header">
                      <Target size={18} />
                      <h3>{g.metric_name}</h3>
                      <div className="guidance-badges">
                        {g.is_new && <span className="badge-new">NEW</span>}
                        {g.is_reaffirmed && <span className="badge-reaffirmed">REAFFIRMED</span>}
                      </div>
                    </div>
                    <div className="guidance-details">
                      {g.period_label && (
                        <div className="guidance-detail">
                          <span className="detail-label">Period:</span>
                          <span className="detail-value">{g.period_label}</span>
                        </div>
                      )}
                      {g.value_text && (
                        <div className="guidance-detail">
                          <span className="detail-label">Target:</span>
                          <span className="detail-value">{g.value_text}</span>
                        </div>
                      )}
                      {g.guidance_type && (
                        <div className="guidance-detail">
                          <span className="detail-label">Type:</span>
                          <span className="detail-value">{g.guidance_type}</span>
                        </div>
                      )}
                      {g.page_number && (
                        <span className="page-reference">Page {g.page_number}</span>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </section>
          )}

          {/* 7. Deals & Transactions */}
          {deals && deals.deals && deals.deals.length > 0 && (
            <section className="detail-section">
              <h2>7. Deals & Transactions</h2>
              <div className="deals-list">
                {deals.deals.map((deal: Deal) => (
                  <div key={deal.id} className="deal-card">
                    <div className="deal-header">
                      <Briefcase size={18} />
                      <h3>{deal.deal_name}</h3>
                      {deal.status && (
                        <span className={`status-badge status-${deal.status}`}>{deal.status}</span>
                      )}
                    </div>
                    <div className="deal-details">
                      {deal.deal_type && (
                        <div className="deal-detail">
                          <span className="detail-label">Type:</span>
                          <span className="detail-value">{deal.deal_type}</span>
                        </div>
                      )}
                      {deal.counterparty && (
                        <div className="deal-detail">
                          <span className="detail-label">Counterparty:</span>
                          <span className="detail-value">{deal.counterparty}</span>
                        </div>
                      )}
                      {deal.deal_value_text && (
                        <div className="deal-detail">
                          <span className="detail-label">Value:</span>
                          <span className="detail-value">{deal.deal_value_text}</span>
                        </div>
                      )}
                      {deal.ownership_stake !== null && (
                        <div className="deal-detail">
                          <span className="detail-label">Stake:</span>
                          <span className="detail-value">{deal.ownership_stake}%</span>
                        </div>
                      )}
                      {deal.expected_close && (
                        <div className="deal-detail">
                          <span className="detail-label">Expected Close:</span>
                          <span className="detail-value">
                            {new Date(deal.expected_close).toLocaleDateString()}
                          </span>
                        </div>
                      )}
                      {deal.key_terms_summary && (
                        <p className="deal-summary">{deal.key_terms_summary}</p>
                      )}
                      {deal.page_number && (
                        <span className="page-reference">Page {deal.page_number}</span>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </section>
          )}

          {/* 8. Key Metrics */}
          {metrics && metrics.metrics && metrics.metrics.length > 0 && (
            <section className="detail-section">
              <h2>8. Key Metrics Mentioned</h2>
              <div className="metrics-grid">
                {metrics.metrics.map((metric: Metric) => (
                  <div key={metric.id} className="metric-card">
                    <div className="metric-header">
                      <DollarSign size={16} />
                      <h3>{metric.metric_name}</h3>
                    </div>
                    <div className="metric-value-display">
                      {metric.metric_text || (metric.metric_value !== null ? metric.metric_value.toLocaleString() : 'N/A')}
                    </div>
                    {metric.context && (
                      <p className="metric-context">{metric.context}</p>
                    )}
                    {metric.page_number && (
                      <span className="page-reference">Page {metric.page_number}</span>
                    )}
                  </div>
                ))}
              </div>
            </section>
          )}

          {/* 9. Full Transcript */}
          {statements && statements.statements && statements.statements.length > 0 && (
            <section className="detail-section">
              <h2>9. Full Transcript</h2>
              <div className="transcript-statements">
                {statements.statements.map((statement: Statement) => (
                  <div key={statement.id} className="statement-block">
                    <div className="statement-header">
                      <div className="speaker-info">
                        <span className="speaker-name">{statement.speaker.name}</span>
                        {statement.speaker.title && (
                          <span className="speaker-title">{statement.speaker.title}</span>
                        )}
                        {statement.speaker.organization && (
                          <span className="speaker-org">{statement.speaker.organization}</span>
                        )}
                      </div>
                      <div className="statement-meta">
                        {statement.statement_type && (
                          <span className={`statement-type type-${statement.statement_type}`}>
                            {statement.statement_type}
                          </span>
                        )}
                        {statement.sentiment && (
                          <span
                            className="sentiment-badge"
                            style={{ color: getSentimentColor(statement.sentiment) }}
                          >
                            {statement.sentiment}
                          </span>
                        )}
                        {statement.page_number && (
                          <span className="page-reference">p.{statement.page_number}</span>
                        )}
                      </div>
                    </div>
                    <div className="statement-content">{statement.text_content}</div>
                    {statement.topics_mentioned && statement.topics_mentioned.length > 0 && (
                      <div className="statement-topics">
                        {statement.topics_mentioned.map((topic, idx) => (
                          <span key={idx} className="topic-tag">{topic}</span>
                        ))}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </section>
          )}

          {/* 10. Summary Assessment */}
          <section className="detail-section">
            <h2>10. Final Assessment</h2>
            <div className="assessment-summary">
              <p>
                This earnings call covered {topics?.topics?.length || 0} major topics across{' '}
                {statements?.statements?.length || 0} statements. Management provided{' '}
                {guidance?.guidance?.length || 0} guidance items and discussed{' '}
                {deals?.deals?.length || 0} deals or transactions.
              </p>
              <p>
                The Q&A session included {qaPairs?.qa_pairs?.length || 0} questions from{' '}
                {analysts.length} analysts representing various investment firms.
              </p>
              {metrics && metrics.metrics && metrics.metrics.length > 0 && (
                <p>
                  {metrics.metrics.length} specific metrics were cited throughout the conversation,
                  providing quantitative context for the company's performance and outlook.
                </p>
              )}
            </div>
          </section>
        </div>
      )}

      {/* Insights Tab */}
      {activeTab === 'insights' && (
        <div className="insights-report">
          {!insights && !insightsLoading && (
            <section className="detail-section insights-generate-section">
              <h2>Generate Interpretive Insights</h2>
              <p className="section-description">
                Analyze the conversation dynamics, emotional signals, and strategic implications of this earnings call.
              </p>
              <button
                onClick={() => generateInsightsMutation.mutate(false)}
                disabled={generateInsightsMutation.isPending}
                className="btn-primary"
              >
                {generateInsightsMutation.isPending ? (
                  <>
                    <Loader size={16} className="spinner-icon" />
                    Generating Insights...
                  </>
                ) : (
                  <>
                    <Brain size={16} />
                    Generate Insights
                  </>
                )}
              </button>
              {generateInsightsMutation.isError && (
                <p className="error-message">Failed to generate insights. Please try again.</p>
              )}
            </section>
          )}

          {insightsLoading && (
            <section className="detail-section">
              <div className="loading-state">
                <Loader size={32} className="spinner-icon" />
                <p>Loading insights...</p>
              </div>
            </section>
          )}

          {insights && (
            <>
              {/* Call Flow Summary */}
              <section className="detail-section">
                <div className="insights-header">
                  <h2>Call Flow Summary</h2>
                  <button
                    onClick={() => generateInsightsMutation.mutate(true)}
                    disabled={generateInsightsMutation.isPending}
                    className="btn-secondary"
                  >
                    {generateInsightsMutation.isPending ? 'Regenerating...' : 'Regenerate'}
                  </button>
                </div>
                <p className="overview-text">{insights.call_flow_summary}</p>
                <div className="tone-indicator" style={{ marginTop: '1rem' }}>
                  <strong>Overall Tone:</strong>
                  <span
                    className="tone-badge"
                    style={{
                      backgroundColor: getToneColor(insights.overall_tone) + '20',
                      color: getToneColor(insights.overall_tone),
                      padding: '0.25rem 0.75rem',
                      borderRadius: '9999px',
                      marginLeft: '0.5rem',
                      fontWeight: 600
                    }}
                  >
                    {insights.overall_tone}
                  </span>
                </div>
              </section>

              {/* Emotional Signals */}
              <section className="detail-section">
                <h2>Emotional Signals</h2>
                <div className="emotion-grid">
                  <div className="emotion-card">
                    <h3>Management Emotions</h3>
                    <div className="emotion-metrics">
                      {Object.entries(insights.management_emotion).map(([key, value]) => {
                        if (!value) return null;
                        return (
                          <div key={key} className="emotion-row">
                            <span className="emotion-label">{key}:</span>
                            <span
                              className="emotion-value"
                              style={{ color: getEmotionColor(value as string) }}
                            >
                              {value}
                            </span>
                          </div>
                        );
                      })}
                    </div>
                  </div>
                  <div className="emotion-card">
                    <h3>Analyst Emotions</h3>
                    <div className="emotion-metrics">
                      {Object.entries(insights.analyst_emotion).map(([key, value]) => {
                        if (!value) return null;
                        return (
                          <div key={key} className="emotion-row">
                            <span className="emotion-label">{key}:</span>
                            <span
                              className="emotion-value"
                              style={{ color: getEmotionColor(value as string) }}
                            >
                              {value}
                            </span>
                          </div>
                        );
                      })}
                    </div>
                  </div>
                </div>
              </section>

              {/* Key Takeaways */}
              {insights.key_takeaways.length > 0 && (
                <section className="detail-section">
                  <h2>Key Takeaways</h2>
                  <div className="takeaways-list">
                    {insights.key_takeaways.map((takeaway: Takeaway, idx: number) => (
                      <div key={idx} className="takeaway-item">
                        <div className="takeaway-icon">
                          <TrendingUp size={20} />
                        </div>
                        <div className="takeaway-content">
                          <p className="takeaway-text">{takeaway.point}</p>
                          <span className="evidence-marker">
                            {takeaway.evidence.speaker && `${takeaway.evidence.speaker}`}
                            {takeaway.evidence.timestamp && ` at ${takeaway.evidence.timestamp}`}
                          </span>
                        </div>
                      </div>
                    ))}
                  </div>
                </section>
              )}

              {/* Pressure Points */}
              {insights.pressure_points.length > 0 && (
                <section className="detail-section">
                  <h2>Pressure Points</h2>
                  <div className="pressure-points-list">
                    {insights.pressure_points.map((point: PressurePoint, idx: number) => (
                      <div key={idx} className="pressure-point-card">
                        <div className="pressure-point-header">
                          <AlertCircle size={20} color="#ef4444" />
                          <h3>{point.topic}</h3>
                        </div>
                        <p className="pressure-point-description">{point.description}</p>
                        <span className="evidence-marker">
                          {point.evidence.speaker && `${point.evidence.speaker}`}
                          {point.evidence.timestamp && ` at ${point.evidence.timestamp}`}
                        </span>
                      </div>
                    ))}
                  </div>
                </section>
              )}

              {/* Unresolved Questions */}
              {insights.unresolved_questions.length > 0 && (
                <section className="detail-section">
                  <h2>Unresolved Questions</h2>
                  <div className="unresolved-questions-list">
                    {insights.unresolved_questions.map((q: UnresolvedQuestion, idx: number) => (
                      <div key={idx} className="unresolved-question-item">
                        <div className="question-header">
                          <span className={`status-badge status-${q.status.replace(' ', '-')}`}>
                            {q.status}
                          </span>
                          <span className="question-asker">{q.asked_by}</span>
                        </div>
                        <p className="question-text">{q.question}</p>
                        <span className="evidence-marker">
                          {q.evidence.timestamp && `Asked at ${q.evidence.timestamp}`}
                        </span>
                      </div>
                    ))}
                  </div>
                </section>
              )}

              {/* Commitments Made */}
              {insights.commitments_made.length > 0 && (
                <section className="detail-section">
                  <h2>Commitments Made</h2>
                  <div className="commitments-list">
                    {insights.commitments_made.map((commitment: Commitment, idx: number) => (
                      <div key={idx} className="commitment-item">
                        <div className="commitment-icon">
                          <CheckCircle size={20} color="#10b981" />
                        </div>
                        <div className="commitment-content">
                          <p className="commitment-text">{commitment.commitment}</p>
                          <div className="commitment-meta">
                            <span className="commitment-owner">{commitment.owner}</span>
                            <span className="commitment-timing">{commitment.timing}</span>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                </section>
              )}

              {/* Follow-up Items */}
              {insights.follow_up_items.length > 0 && (
                <section className="detail-section">
                  <h2>Follow-up Items</h2>
                  <div className="follow-up-list">
                    {insights.follow_up_items.map((item: FollowUpItem, idx: number) => (
                      <div key={idx} className="follow-up-item">
                        <div className="follow-up-icon">
                          <FileText size={20} />
                        </div>
                        <div className="follow-up-content">
                          <p className="follow-up-text">{item.item}</p>
                          <span className="expected-update">Expected: {item.expected_update}</span>
                        </div>
                      </div>
                    ))}
                  </div>
                </section>
              )}

              {/* Avoided Topics */}
              {insights.avoided_topics.length > 0 && (
                <section className="detail-section">
                  <h2>Avoided Topics</h2>
                  <div className="avoided-topics-list">
                    {insights.avoided_topics.map((topic: string, idx: number) => (
                      <div key={idx} className="avoided-topic-item">
                        <TrendingDown size={16} color="#6b7280" />
                        <span>{topic}</span>
                      </div>
                    ))}
                  </div>
                </section>
              )}
            </>
          )}
        </div>
      )}
    </div>
  );
}
