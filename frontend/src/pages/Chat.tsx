import { useState, useRef, useEffect } from 'react';
import { useQuery, useMutation } from '@tanstack/react-query';
import { Send, Bot, User, Loader2, Database, MessageSquare, Trash2, Plus } from 'lucide-react';
import { reportsApi, chatApi, embeddingApi } from '../lib/api';
import type { ChatMessage } from '../types/api';

export default function Chat() {
  const [selectedCompanyId, setSelectedCompanyId] = useState<string>('');
  const [currentSessionId, setCurrentSessionId] = useState<string>('');
  const [inputMessage, setInputMessage] = useState('');
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Fetch companies
  const { data: companies = [], isLoading: loadingCompanies } = useQuery({
    queryKey: ['companies'],
    queryFn: reportsApi.getCompanies,
  });

  // Fetch embedding stats for selected company
  const { data: embeddingStats, refetch: refetchStats } = useQuery({
    queryKey: ['embeddingStats', selectedCompanyId],
    queryFn: () => embeddingApi.getCompanyStats(selectedCompanyId),
    enabled: !!selectedCompanyId,
  });

  // Fetch chat sessions for selected company
  const { data: sessions = [], refetch: refetchSessions } = useQuery({
    queryKey: ['chatSessions', selectedCompanyId],
    queryFn: () => chatApi.getCompanySessions(selectedCompanyId),
    enabled: !!selectedCompanyId,
  });

  // Fetch current session messages
  useQuery({
    queryKey: ['chatSession', currentSessionId],
    queryFn: async () => {
      const session = await chatApi.getSession(currentSessionId);
      setMessages(session.messages || []);
      return session;
    },
    enabled: !!currentSessionId,
  });

  // Create session mutation
  const createSessionMutation = useMutation({
    mutationFn: () => chatApi.createSession(selectedCompanyId),
    onSuccess: (session) => {
      setCurrentSessionId(session.session_id);
      setMessages([]);
      refetchSessions();
    },
  });

  // Send message mutation
  const sendMessageMutation = useMutation({
    mutationFn: (question: string) => chatApi.sendMessage(currentSessionId, question),
    onMutate: (question) => {
      // Optimistically add user message
      const userMessage: ChatMessage = {
        id: `temp-${Date.now()}`,
        role: 'user',
        content: question,
        created_at: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, userMessage]);
    },
    onSuccess: (response) => {
      // Add assistant response
      const assistantMessage: ChatMessage = {
        id: `response-${Date.now()}`,
        role: 'assistant',
        content: response.response,
        sources: response.sources,
        created_at: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, assistantMessage]);
    },
    onError: () => {
      // Remove optimistic message on error
      setMessages((prev) => prev.slice(0, -1));
    },
  });

  // Embed all reports mutation
  const embedAllMutation = useMutation({
    mutationFn: () => embeddingApi.embedAllCompanyReports(selectedCompanyId),
    onSuccess: () => {
      refetchStats();
    },
  });

  // Delete session mutation
  const deleteSessionMutation = useMutation({
    mutationFn: chatApi.deleteSession,
    onSuccess: () => {
      if (currentSessionId) {
        setCurrentSessionId('');
        setMessages([]);
      }
      refetchSessions();
    },
  });

  // Scroll to bottom when messages change
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSendMessage = (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputMessage.trim() || !currentSessionId || sendMessageMutation.isPending) return;
    sendMessageMutation.mutate(inputMessage.trim());
    setInputMessage('');
  };

  const handleCompanyChange = (companyId: string) => {
    setSelectedCompanyId(companyId);
    setCurrentSessionId('');
    setMessages([]);
  };

  const handleSessionSelect = (sessionId: string) => {
    setCurrentSessionId(sessionId);
  };

  const formatTime = (dateString: string) => {
    return new Date(dateString).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  return (
    <div className="chat-page">
      <div className="chat-sidebar">
        <div className="sidebar-section">
          <h3>Select Company</h3>
          <select
            value={selectedCompanyId}
            onChange={(e) => handleCompanyChange(e.target.value)}
            className="company-select"
            disabled={loadingCompanies}
          >
            <option value="">Choose a company...</option>
            {companies.map((company) => (
              <option key={company.id} value={company.id}>
                {company.name}
              </option>
            ))}
          </select>
        </div>

        {selectedCompanyId && (
          <>
            <div className="sidebar-section">
              <h3>Embeddings</h3>
              {embeddingStats ? (
                <div className="stats-box">
                  <div className="stat-row">
                    <span>Total Chunks:</span>
                    <strong>{embeddingStats.chunks.total_chunks}</strong>
                  </div>
                  <div className="stat-row">
                    <span>Reports Embedded:</span>
                    <strong>{embeddingStats.reports.completed || 0}</strong>
                  </div>
                  <div className="stat-row">
                    <span>Pending:</span>
                    <strong>{embeddingStats.reports.pending || 0}</strong>
                  </div>
                </div>
              ) : (
                <p className="no-data">No embeddings yet</p>
              )}
              <button
                className="btn btn-secondary btn-small"
                onClick={() => embedAllMutation.mutate()}
                disabled={embedAllMutation.isPending}
              >
                {embedAllMutation.isPending ? (
                  <Loader2 size={16} className="spin" />
                ) : (
                  <Database size={16} />
                )}
                {embedAllMutation.isPending ? 'Embedding...' : 'Embed All Reports'}
              </button>
            </div>

            <div className="sidebar-section">
              <div className="section-header">
                <h3>Chat Sessions</h3>
                <button
                  className="btn-icon"
                  onClick={() => createSessionMutation.mutate()}
                  disabled={createSessionMutation.isPending}
                  title="New Chat"
                >
                  <Plus size={18} />
                </button>
              </div>
              <div className="sessions-list">
                {sessions.length === 0 ? (
                  <p className="no-data">No sessions yet. Start a new chat!</p>
                ) : (
                  sessions.map((session) => (
                    <div
                      key={session.session_id}
                      className={`session-item ${currentSessionId === session.session_id ? 'active' : ''}`}
                      onClick={() => handleSessionSelect(session.session_id)}
                    >
                      <MessageSquare size={16} />
                      <div className="session-info">
                        <span className="session-title">
                          {session.title || `Chat ${new Date(session.created_at).toLocaleDateString()}`}
                        </span>
                        <span className="session-date">
                          {new Date(session.updated_at).toLocaleDateString()}
                        </span>
                      </div>
                      <button
                        className="btn-icon-small"
                        onClick={(e) => {
                          e.stopPropagation();
                          deleteSessionMutation.mutate(session.session_id);
                        }}
                        title="Delete"
                      >
                        <Trash2 size={14} />
                      </button>
                    </div>
                  ))
                )}
              </div>
            </div>
          </>
        )}
      </div>

      <div className="chat-main">
        {!selectedCompanyId ? (
          <div className="chat-placeholder">
            <Bot size={64} />
            <h2>Financial Document Assistant</h2>
            <p>Select a company to start chatting about their financial documents.</p>
          </div>
        ) : !currentSessionId ? (
          <div className="chat-placeholder">
            <MessageSquare size={64} />
            <h2>Start a Conversation</h2>
            <p>Create a new chat session or select an existing one to continue.</p>
            <button
              className="btn btn-primary"
              onClick={() => createSessionMutation.mutate()}
              disabled={createSessionMutation.isPending}
            >
              {createSessionMutation.isPending ? (
                <Loader2 size={20} className="spin" />
              ) : (
                <Plus size={20} />
              )}
              New Chat
            </button>
          </div>
        ) : (
          <>
            <div className="messages-container">
              {messages.length === 0 ? (
                <div className="empty-chat">
                  <Bot size={48} />
                  <h3>Ask me anything about the company</h3>
                  <p>I can help you with financial data, strategies, risks, and more.</p>
                  <div className="suggested-questions">
                    <button onClick={() => setInputMessage("What was the revenue last year?")}>
                      What was the revenue last year?
                    </button>
                    <button onClick={() => setInputMessage("What are the main risks?")}>
                      What are the main risks?
                    </button>
                    <button onClick={() => setInputMessage("Describe the company's strategy")}>
                      Describe the company's strategy
                    </button>
                  </div>
                </div>
              ) : (
                messages.map((message) => (
                  <div key={message.id} className={`message ${message.role}`}>
                    <div className="message-avatar">
                      {message.role === 'user' ? <User size={20} /> : <Bot size={20} />}
                    </div>
                    <div className="message-content">
                      <div className="message-text">{message.content}</div>
                      {message.sources && message.sources.length > 0 && (
                        <div className="message-sources">
                          <span className="sources-label">Sources:</span>
                          {message.sources.map((source, idx) => (
                            <span key={idx} className="source-badge">
                              {source.document_type} ({source.fiscal_year})
                            </span>
                          ))}
                        </div>
                      )}
                      <div className="message-time">{formatTime(message.created_at)}</div>
                    </div>
                  </div>
                ))
              )}
              {sendMessageMutation.isPending && (
                <div className="message assistant">
                  <div className="message-avatar">
                    <Bot size={20} />
                  </div>
                  <div className="message-content">
                    <div className="typing-indicator">
                      <span></span>
                      <span></span>
                      <span></span>
                    </div>
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>

            <form className="chat-input-form" onSubmit={handleSendMessage}>
              <input
                type="text"
                value={inputMessage}
                onChange={(e) => setInputMessage(e.target.value)}
                placeholder="Ask about financials, risks, strategies..."
                disabled={sendMessageMutation.isPending}
                className="chat-input"
              />
              <button
                type="submit"
                className="btn btn-primary send-btn"
                disabled={!inputMessage.trim() || sendMessageMutation.isPending}
              >
                {sendMessageMutation.isPending ? (
                  <Loader2 size={20} className="spin" />
                ) : (
                  <Send size={20} />
                )}
              </button>
            </form>
          </>
        )}
      </div>
    </div>
  );
}
