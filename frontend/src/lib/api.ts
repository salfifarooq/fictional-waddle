import axios from 'axios';
import type { Report, KPI, Chart, ReportTable, Narrative, Risk, Strategy, Section, RatingReport, RatingDriver, RatingMetric, RatingScorecardFactor, RatingPeer, RatingLiquidity, RatingESGScores, RatingHistoryItem, DebtPresentation, DebtInstrument, DebtCapitalStructure, DebtMaturityBucket, DebtLiquidityPosition, DebtInvestorHighlight, ChatSession, ChatMessage, ChatQueryResponse, EmbeddingStats } from '../types/api';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8001';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const reportsApi = {
  // Get all reports
  getReports: async (params?: {
    company_name?: string;
    fiscal_year?: number;
    document_type?: string;
    limit?: number;
    offset?: number;
  }): Promise<Report[]> => {
    const { data } = await api.get('/reports', { params });
    // API returns { reports: [...] }, extract the array and map report_id to id
    return (data.reports || []).map((report: any) => ({
      ...report,
      id: report.report_id,
    }));
  },

  // Get single report
  getReport: async (reportId: string): Promise<Report> => {
    const { data } = await api.get(`/reports/${reportId}`);
    // API returns full extraction data with document field containing report metadata
    return {
      ...data.document,
      id: data.document.report_id,
    };
  },

  // Get report KPIs
  getReportKPIs: async (reportId: string): Promise<KPI[]> => {
    const { data } = await api.get(`/reports/${reportId}/kpis`);
    // API returns { report_id, resource, data: [...] }
    return data.data || [];
  },

  // Get report charts
  getReportCharts: async (reportId: string): Promise<Chart[]> => {
    const { data } = await api.get(`/reports/${reportId}/charts`);
    // API returns { report_id, resource, data: [...] }
    return data.data || [];
  },

  // Get report tables
  getReportTables: async (reportId: string): Promise<ReportTable[]> => {
    const { data } = await api.get(`/reports/${reportId}/tables`);
    // API returns { report_id, resource, data: [...] }
    return data.data || [];
  },

  // Get report narratives
  getReportNarratives: async (reportId: string): Promise<Narrative[]> => {
    const { data } = await api.get(`/reports/${reportId}/narratives`);
    // API returns { report_id, resource, data: [...] }
    return data.data || [];
  },

  // Get report risks
  getReportRisks: async (reportId: string): Promise<Risk[]> => {
    const { data } = await api.get(`/reports/${reportId}/risks`);
    // API returns { report_id, resource, data: [...] }
    return data.data || [];
  },

  // Get report strategies
  getReportStrategies: async (reportId: string): Promise<Strategy[]> => {
    const { data } = await api.get(`/reports/${reportId}/strategies`);
    // API returns { report_id, resource, data: [...] }
    return data.data || [];
  },

  // Get report sections
  getReportSections: async (reportId: string): Promise<Section[]> => {
    const { data } = await api.get(`/reports/${reportId}/sections`);
    // API returns { report_id, resource, data: [...] }
    return data.data || [];
  },

  // Upload report
  uploadReport: async (file: File, documentType: string = 'annual_report') => {
    const formData = new FormData();
    formData.append('file', file);
    const { data } = await api.post(`/reports?document_type=${documentType}`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      timeout: 600000, // 10 minutes timeout for AI processing
    });
    return data;
  },

  // Delete report
  deleteReport: async (reportId: string): Promise<{ message: string; report_id: string }> => {
    const { data } = await api.delete(`/reports/${reportId}`);
    return data;
  },

  // Search KPIs
  searchKPIs: async (params: {
    kpi_name: string;
    min_value?: number;
    max_value?: number;
    limit?: number;
  }): Promise<KPI[]> => {
    const { data } = await api.get('/kpis/search', { params });
    return data;
  },

  // Rating Report APIs
  getRatingReport: async (reportId: string): Promise<RatingReport | null> => {
    try {
      const { data } = await api.get(`/reports/${reportId}`);
      // Check if this is a rating report by looking for rating_report in the response
      return data.rating_report || null;
    } catch {
      return null;
    }
  },

  getRatingDrivers: async (reportId: string): Promise<RatingDriver[]> => {
    try {
      const { data } = await api.get(`/reports/${reportId}`);
      return data.rating_drivers || [];
    } catch {
      return [];
    }
  },

  getRatingMetrics: async (reportId: string): Promise<RatingMetric[]> => {
    try {
      const { data } = await api.get(`/reports/${reportId}`);
      return data.rating_metrics || [];
    } catch {
      return [];
    }
  },

  getRatingScorecardFactors: async (reportId: string): Promise<RatingScorecardFactor[]> => {
    try {
      const { data } = await api.get(`/reports/${reportId}`);
      return data.rating_scorecard_factors || [];
    } catch {
      return [];
    }
  },

  getRatingPeers: async (reportId: string): Promise<RatingPeer[]> => {
    try {
      const { data } = await api.get(`/reports/${reportId}`);
      return data.rating_peers || [];
    } catch {
      return [];
    }
  },

  getRatingLiquidity: async (reportId: string): Promise<RatingLiquidity | null> => {
    try {
      const { data } = await api.get(`/reports/${reportId}`);
      return data.rating_liquidity || null;
    } catch {
      return null;
    }
  },

  getRatingESGScores: async (reportId: string): Promise<RatingESGScores | null> => {
    try {
      const { data } = await api.get(`/reports/${reportId}`);
      return data.rating_esg_scores || null;
    } catch {
      return null;
    }
  },

  getRatingHistory: async (reportId: string): Promise<RatingHistoryItem[]> => {
    try {
      const { data } = await api.get(`/reports/${reportId}`);
      return data.rating_history || [];
    } catch {
      return [];
    }
  },

  // Debt Presentation APIs
  getDebtPresentation: async (reportId: string): Promise<DebtPresentation | null> => {
    try {
      const { data } = await api.get(`/reports/${reportId}`);
      return data.debt_presentation || null;
    } catch {
      return null;
    }
  },

  getDebtInstruments: async (reportId: string): Promise<DebtInstrument[]> => {
    try {
      const { data } = await api.get(`/reports/${reportId}`);
      return data.debt_instruments || [];
    } catch {
      return [];
    }
  },

  getDebtCapitalStructure: async (reportId: string): Promise<DebtCapitalStructure[]> => {
    try {
      const { data } = await api.get(`/reports/${reportId}`);
      return data.debt_capital_structure || [];
    } catch {
      return [];
    }
  },

  getDebtMaturityBuckets: async (reportId: string): Promise<DebtMaturityBucket[]> => {
    try {
      const { data } = await api.get(`/reports/${reportId}`);
      return data.debt_maturity_buckets || [];
    } catch {
      return [];
    }
  },

  getDebtLiquidityPositions: async (reportId: string): Promise<DebtLiquidityPosition[]> => {
    try {
      const { data } = await api.get(`/reports/${reportId}`);
      return data.debt_liquidity_positions || [];
    } catch {
      return [];
    }
  },

  getDebtInvestorHighlights: async (reportId: string): Promise<DebtInvestorHighlight[]> => {
    try {
      const { data } = await api.get(`/reports/${reportId}`);
      return data.debt_investor_highlights || [];
    } catch {
      return [];
    }
  },

  // Presentation Generation
  generatePresentation: async (companyId: string): Promise<{ company_id: string; presentation: string; format: string }> => {
    const { data } = await api.post(`/companies/${companyId}/generate-presentation`);
    return data;
  },

  // Get list of companies
  getCompanies: async (): Promise<{ id: string; name: string }[]> => {
    const { data } = await api.get('/reports');
    // Extract unique companies from reports
    const companies = new Map<string, { id: string; name: string }>();
    (data.reports || []).forEach((report: any) => {
      if (report.company && report.company.id && report.company.name) {
        companies.set(report.company.id, {
          id: report.company.id,
          name: report.company.name,
        });
      }
    });
    return Array.from(companies.values());
  },
};

// Chat API
export const chatApi = {
  // Create a new chat session
  createSession: async (companyId: string, title?: string): Promise<ChatSession> => {
    const params = new URLSearchParams({ company_id: companyId });
    if (title) params.append('title', title);
    const { data } = await api.post(`/chat/sessions?${params.toString()}`);
    return data;
  },

  // Get a chat session with messages
  getSession: async (sessionId: string): Promise<ChatSession & { messages: ChatMessage[] }> => {
    const { data } = await api.get(`/chat/sessions/${sessionId}`);
    return data;
  },

  // Delete a chat session
  deleteSession: async (sessionId: string): Promise<void> => {
    await api.delete(`/chat/sessions/${sessionId}`);
  },

  // Get all sessions for a company
  getCompanySessions: async (companyId: string): Promise<ChatSession[]> => {
    const { data } = await api.get(`/companies/${companyId}/chat/sessions`);
    return data.sessions || [];
  },

  // Send a message and get response
  sendMessage: async (sessionId: string, question: string): Promise<ChatQueryResponse> => {
    const { data } = await api.post(
      `/chat/sessions/${sessionId}/query`,
      null,
      { params: { question } }
    );
    return data;
  },

  // Quick query without session
  quickQuery: async (companyId: string, question: string): Promise<ChatQueryResponse> => {
    const { data } = await api.post(
      `/companies/${companyId}/chat/quick`,
      null,
      { params: { question } }
    );
    return data;
  },
};

// Embedding API
export const embeddingApi = {
  // Embed a single report
  embedReport: async (reportId: string, force: boolean = false): Promise<{
    report_id: string;
    status: string;
    chunks_created?: number;
    message: string;
  }> => {
    const { data } = await api.post(`/reports/${reportId}/embed`, null, {
      params: { force },
    });
    return data;
  },

  // Embed all reports for a company
  embedAllCompanyReports: async (companyId: string): Promise<{
    company_id: string;
    embedded_count: number;
    errors: Array<{ report_id: string; error: string }> | null;
    message: string;
  }> => {
    const { data } = await api.post(`/companies/${companyId}/embed-all`);
    return data;
  },

  // Get embedding stats for a company
  getCompanyStats: async (companyId: string): Promise<EmbeddingStats> => {
    const { data } = await api.get(`/companies/${companyId}/embeddings/stats`);
    return data;
  },
};

export default api;
