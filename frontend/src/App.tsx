import { BrowserRouter, Routes, Route, Link } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { FileText, Upload, BarChart3, TrendingUp, DollarSign, MessageSquare, Presentation, Sparkles, Bot } from 'lucide-react';
import ReportsList from './pages/ReportsList';
import RatingReportsList from './pages/RatingReportsList';
import DebtPresentationsList from './pages/DebtPresentationsList';
import TranscriptsList from './pages/TranscriptsList';
import InvestorPresentationsList from './pages/InvestorPresentationsList';
import InvestorPresentationDetail from './pages/InvestorPresentationDetail';
import ReportDetail from './pages/ReportDetail';
import UploadReport from './pages/UploadReport';
import PresentationGenerator from './pages/PresentationGenerator';
import Chat from './pages/Chat';
import './App.css';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      retry: 1,
    },
  },
});

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <div className="app">
          <nav className="navbar">
            <div className="nav-container">
              <div className="nav-brand">
                <BarChart3 size={32} />
                <h1>Financial Documents Analyzer</h1>
              </div>
              <div className="nav-links">
                <Link to="/" className="nav-link">
                  <FileText size={20} />
                  Annual Reports
                </Link>
                <Link to="/rating-reports" className="nav-link">
                  <TrendingUp size={20} />
                  Rating Reports
                </Link>
                <Link to="/debt-presentations" className="nav-link">
                  <DollarSign size={20} />
                  Debt Presentations
                </Link>
                <Link to="/transcripts" className="nav-link">
                  <MessageSquare size={20} />
                  Earnings Calls
                </Link>
                <Link to="/investor-presentations" className="nav-link">
                  <Presentation size={20} />
                  Investor Decks
                </Link>
                <Link to="/generate-presentation" className="nav-link">
                  <Sparkles size={20} />
                  Generate Deck
                </Link>
                <Link to="/chat" className="nav-link">
                  <Bot size={20} />
                  Chat
                </Link>
                <Link to="/upload" className="nav-link">
                  <Upload size={20} />
                  Upload
                </Link>
              </div>
            </div>
          </nav>

          <main className="main-content">
            <Routes>
              <Route path="/" element={<ReportsList />} />
              <Route path="/rating-reports" element={<RatingReportsList />} />
              <Route path="/debt-presentations" element={<DebtPresentationsList />} />
              <Route path="/transcripts" element={<TranscriptsList />} />
              <Route path="/investor-presentations" element={<InvestorPresentationsList />} />
              <Route path="/investor-presentations/:reportId" element={<InvestorPresentationDetail />} />
              <Route path="/generate-presentation" element={<PresentationGenerator />} />
              <Route path="/chat" element={<Chat />} />
              <Route path="/reports/:reportId" element={<ReportDetail />} />
              <Route path="/upload" element={<UploadReport />} />
            </Routes>
          </main>
        </div>
      </BrowserRouter>
    </QueryClientProvider>
  );
}

export default App;
