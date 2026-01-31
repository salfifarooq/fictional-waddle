export interface Report {
  id: string;
  company_id: string | null;
  title: string | null;
  report_type: string;
  document_type: string;
  fiscal_year: number | null;
  currency_primary: string | null;
  total_pages: number | null;
  source_file_path: string;
  processing_status: string;
  processing_error: string | null;
  created_at: string;
  processed_at: string | null;
  company?: Company;
}

export interface Company {
  id: string;
  name: string;
  created_at: string;
}

export interface KPI {
  id: string;
  report_id: string;
  name: string;
  original_label: string | null;
  value_numeric: number | null;
  value_text: string | null;
  unit: string | null;
  currency: string | null;
  fiscal_year: number | null;
  period: string;
  section_id: string | null;
  source_block_id: string | null;
  created_at: string;
}

export interface Chart {
  id: string;
  report_id: string;
  title: string | null;
  chart_type: string | null;
  section_id: string | null;
  page_number: number | null;
  series: Array<{
    dimension: Record<string, any>;
    value: number;
  }>;
  created_at?: string;
}

export interface ReportTable {
  id: string;
  report_id: string;
  title: string | null;
  section_id: string | null;
  page_number: number | null;
  headers: string[][];
  rows: Array<{
    label: string;
    values: any[];
  }>;
  units: string | null;
  created_at?: string;
}

export interface Narrative {
  id: string;
  report_id: string;
  title: string | null;
  section_id: string | null;
  page_start: number | null;
  page_end: number | null;
  summary: string | null;
  themes: string[] | null;
  created_at: string;
}

export interface Risk {
  id: string;
  report_id: string;
  name: string;
  description: string | null;
  mitigation: string | null;
  risk_category: string | null;
  likelihood: string | null;
  impact: string | null;
  section_id: string | null;
  page_numbers: number[] | null;
  created_at: string;
}

export interface Strategy {
  id: string;
  report_id: string;
  name: string;
  pillars: string[] | null;
  description: string | null;
  time_horizon: string | null;
  section_id: string | null;
  created_at: string;
}

export interface Section {
  id: string;
  report_id: string;
  title: string | null;
  level: number;
  section_type: string | null;
  page_start: number | null;
  page_end: number | null;
  parent_section_id: string | null;
  created_at: string;
}

// ============================================================================
// Rating Report Types
// ============================================================================

export interface RatingDriver {
  id: string;
  driver_type: 'strength' | 'challenge' | 'outlook' | 'upgrade_trigger' | 'downgrade_trigger' | 'key_consideration';
  ordinal: number | null;
  title: string | null;
  text_content: string;
  page_number: number | null;
}

export interface RatingMetricValue {
  period_label: string;
  period_type: 'historical' | 'forecast' | 'ltm' | null;
  fiscal_year: number | null;
  value: number | null;
  raw_text: string | null;
}

export interface RatingMetric {
  id: string;
  metric_name: string;
  display_name: string | null;
  category: 'leverage' | 'coverage' | 'profitability' | 'liquidity' | 'other' | null;
  unit: string | null;
  values: RatingMetricValue[];
}

export interface RatingScorecardFactor {
  id: string;
  factor_group: string | null;
  factor_name: string | null;
  subfactor_name: string | null;
  weight: number | null;
  current_measure: string | null;
  current_score: string | null;
  forward_measure: string | null;
  forward_score: string | null;
}

export interface RatingPeerMetric {
  metric_name: string;
  period_label: string | null;
  value: number | null;
  raw_text: string | null;
  unit: string | null;
}

export interface RatingPeer {
  id: string;
  peer_name: string;
  peer_rating: string | null;
  peer_outlook: string | null;
  is_subject_company: boolean;
  metrics: RatingPeerMetric[];
}

export interface RatingLiquidity {
  assessment: string | null;
  qualitative_summary: string | null;
  cash_and_equivalents: number | null;
  undrawn_facilities: number | null;
  expected_cfo: number | null;
  total_sources: number | null;
  debt_maturities_1y: number | null;
  capex_requirements: number | null;
  dividend_requirements: number | null;
  total_uses: number | null;
  sources_to_uses_ratio: number | null;
  horizon_months: number | null;
}

export interface RatingESGScores {
  cis_score: string | null;
  cis_description: string | null;
  environmental_score: string | null;
  social_score: string | null;
  governance_score: string | null;
  environmental_risks: string | null;
  social_risks: string | null;
  governance_risks: string | null;
}

export interface RatingHistoryItem {
  rating_date: string;
  rating: string;
  outlook: string | null;
  action_type: string | null;
}

export interface RatingReport {
  agency: string | null;
  report_type: string | null;
  publication_date: string | null;
  rated_entity_name: string | null;
  rated_entity_type: string | null;
  domicile: string | null;
  sector: string | null;
  primary_rating: string | null;
  primary_rating_type: string | null;
  outlook: string | null;
  watchlist_status: string | null;
  rating_date: string | null;
  previous_rating: string | null;
  previous_outlook: string | null;
  summary_text: string | null;
  analyst_name: string | null;
  analyst_phone: string | null;
  analyst_location: string | null;
  esg_cis_score: string | null;
  methodology_name: string | null;
  methodology_link: string | null;
}

// ============================================================================
// Debt Presentation Types
// ============================================================================

export interface DebtPresentation {
  issuer_name: string | null;
  group_name: string | null;
  presentation_title: string | null;
  presentation_date: string | null;
  currency_primary: string | null;
  jurisdiction: string | null;
  format: string | null; // "Eurobond", "Sukuk", "Hybrid", "Syndicated Loan"
  rating_agencies: string[];
  issuer_ratings: string[];
  instrument_ratings: string[];
  outlook_summary: string | null;
  key_credit_highlights: string | null;
  funding_strategy_summary: string | null;
}

export interface DebtUseOfProceeds {
  id: string;
  category: string | null;
  description: string | null;
  allocation_pct: number | null;
}

export interface DebtInstrument {
  id: string;
  name: string | null;
  instrument_type: string | null; // "Sukuk", "Senior Unsecured Bond", "Hybrid", "RCF"
  sub_type: string | null;
  isin: string | null;
  issue_date: string | null;
  maturity_date: string | null;
  currency: string | null;
  issue_size: number | null;
  issue_size_text: string | null;
  coupon_type: string | null;
  coupon_rate: number | null;
  benchmark: string | null;
  spread_bps: number | null;
  day_count: string | null;
  ranking: string | null;
  guarantee_type: string | null;
  governing_law: string | null;
  listing: string | null;
  green_or_sustainable: boolean;
  framework_name: string | null;
  use_of_proceeds_summary: string | null;
  covenants_summary: string | null;
  call_structure_text: string | null;
  page_start: number | null;
  page_end: number | null;
  use_of_proceeds: DebtUseOfProceeds[];
}

export interface DebtCapitalStructure {
  id: string;
  snapshot_date: string | null;
  total_debt: number | null;
  cash_and_equivalents: number | null;
  net_debt: number | null;
  total_assets: number | null;
  total_equity: number | null;
  gross_debt_to_assets: number | null;
  net_debt_to_ebitda: number | null;
  ebitda_to_interest: number | null;
  secured_debt_to_assets: number | null;
  ltv_pct: number | null;
  fixed_pct: number | null;
  floating_pct: number | null;
  avg_maturity_years: number | null;
  cost_of_debt_pct: number | null;
}

export interface DebtMaturityBucket {
  id: string;
  year_label: string | null;
  amount: number | null;
  amount_unit: string | null;
  instrument_group: string | null; // "Sukuk", "Bank Debt", "Hybrid", "RCF"
  source_block_id: string | null;
  page_number: number | null;
}

export interface DebtLiquidityPosition {
  id: string;
  snapshot_date: string | null;
  total_liquidity: number | null;
  cash_unrestricted: number | null;
  undrawn_facilities: number | null;
  rcf_available: number | null;
  notes: string | null;
}

export interface DebtInvestorHighlight {
  id: string;
  category: string | null; // "credit_strength", "funding_strategy", "liquidity", "leverage_policy"
  ordinal: number | null;
  text_body: string | null;
  source_block_id: string | null;
  page_number: number | null;
}

// ============================================================================
// Earnings Transcript Types
// ============================================================================

export interface ExecutiveInfo {
  name: string;
  title: string | null;
}

export interface AnalystInfo {
  name: string;
  firm: string | null;
}

export interface EarningsTranscript {
  company_name: string | null;
  event_type: 'earnings_call' | 'investor_briefing' | 'analyst_day' | 'capital_markets_day' | null;
  event_title: string | null;
  event_date: string | null;
  fiscal_period: string | null;
  participants: string[] | null;
  executives: ExecutiveInfo[] | null;
  analysts: AnalystInfo[] | null;
  call_duration_minutes: number | null;
  prepared_remarks_summary: string | null;
  qa_summary: string | null;
}

export interface TranscriptSpeaker {
  id: string;
  transcript_id: string;
  speaker_name: string;
  speaker_role: 'executive' | 'analyst' | 'operator' | 'unknown' | null;
  title: string | null;
  organization: string | null;
  statement_count: number;
  word_count: number;
}

export interface TranscriptStatement {
  id: string;
  transcript_id: string;
  speaker_id: string | null;
  statement_type: 'prepared_remarks' | 'question' | 'answer' | 'follow_up' | 'operator' | null;
  sequence_number: number;
  text_content: string;
  page_number: number | null;
  source_block_id: string | null;
  topics_mentioned: string[] | null;
  sentiment: 'positive' | 'neutral' | 'negative' | 'mixed' | null;
}

export interface TranscriptTopic {
  id: string;
  transcript_id: string;
  topic_name: string;
  topic_category: 'deal' | 'segment' | 'guidance' | 'strategy' | 'risk' | 'capital' | null;
  mention_count: number;
  first_mentioned_by: string | null;
  summary_text: string | null;
}

export interface TranscriptGuidance {
  id: string;
  transcript_id: string;
  guidance_type: 'ebitda' | 'revenue' | 'margin' | 'capex' | 'leverage' | 'dividend' | 'other' | null;
  metric_name: string;
  period_label: string | null;
  value_low: number | null;
  value_high: number | null;
  value_text: string | null;
  is_reaffirmed: boolean;
  is_new: boolean;
  speaker_id: string | null;
  page_number: number | null;
}

export interface TranscriptDeal {
  id: string;
  transcript_id: string;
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

export interface TranscriptMetric {
  id: string;
  transcript_id: string;
  metric_name: string;
  metric_value: number | null;
  metric_text: string | null;
  context: string | null;
  speaker_id: string | null;
  page_number: number | null;
}

export interface TranscriptQAPair {
  id: string;
  transcript_id: string;
  question_statement_id: string | null;
  answer_statement_ids: string[] | null;
  analyst_name: string | null;
  analyst_firm: string | null;
  topic: string | null;
  question_summary: string | null;
  answer_summary: string | null;
  is_follow_up: boolean;
}

// Chat Types
export interface ChatSession {
  session_id: string;
  company_id: string;
  company_name?: string;
  title: string | null;
  created_at: string;
  updated_at: string;
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  sources?: ChatSource[];
  created_at: string;
}

export interface ChatSource {
  report_id: string;
  chunk_type?: string;
  document_type: string;
  fiscal_year: number | null;
  relevance: number;
}

export interface ChatQueryResponse {
  session_id: string;
  question: string;
  response: string;
  sources: ChatSource[];
  query_category: 'structured' | 'narrative' | 'hybrid';
}

export interface EmbeddingStats {
  company_id: string;
  chunks: {
    total_chunks: number;
    total_tokens: number;
    by_type: Record<string, { count: number; tokens: number }>;
  };
  reports: Record<string, number>;
}
