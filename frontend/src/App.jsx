import React, { useState, useEffect } from 'react';
import { Bot, RefreshCw, Layers, ShieldCheck, TicketIcon, Database } from 'lucide-react';
import { fetchRequests, fetchAgentTrace, fetchTickets, fetchRequestDetail } from './api';
import MetricsBar from './components/MetricsBar';
import RequestList from './components/RequestList';
import AgentTrace from './components/AgentTrace';
import SubmitRequest from './components/SubmitRequest';

export default function App() {
  const [requests, setRequests] = useState([]);
  const [tickets, setTickets] = useState([]);
  const [selectedId, setSelectedId] = useState(null);
  const [selectedDetail, setSelectedDetail] = useState(null);
  const [selectedTrace, setSelectedTrace] = useState(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('triage'); // triage | tickets

  const loadData = async () => {
    try {
      const [reqRes, tickRes] = await Promise.all([
        fetchRequests({ limit: 50 }),
        fetchTickets({ limit: 50 }),
      ]);
      setRequests(reqRes.items || []);
      setTickets(tickRes.items || []);
      
      // Auto-select first request if none selected
      if (!selectedId && reqRes.items?.length > 0) {
        setSelectedId(reqRes.items[0].id);
      }
    } catch (err) {
      console.error('Failed to load data:', err);
    } finally {
      setLoading(false);
    }
  };

  // Poll every 5s for real-time dashboard updates
  useEffect(() => {
    loadData();
    const interval = setInterval(loadData, 5000);
    return () => clearInterval(interval);
  }, []);

  // Fetch trace & detail when selectedId changes
  useEffect(() => {
    if (!selectedId) return;
    async function loadTrace() {
      try {
        const [trace, detail] = await Promise.all([
          fetchAgentTrace(selectedId),
          fetchRequestDetail(selectedId),
        ]);
        setSelectedTrace(trace);
        setSelectedDetail(detail);
      } catch (err) {
        console.error('Failed to fetch trace:', err);
      }
    }
    loadTrace();
  }, [selectedId]);

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column' }}>
      
      {/* Top Navbar */}
      <header style={{
        background: 'var(--bg-secondary)',
        borderBottom: '1px solid var(--border-color)',
        padding: '14px 28px',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        position: 'sticky',
        top: 0,
        zIndex: 50,
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          <div style={{
            padding: '10px',
            borderRadius: 'var(--radius-md)',
            background: 'var(--gradient-brand)',
            color: '#fff',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            boxShadow: '0 0 15px rgba(59, 130, 246, 0.4)',
          }}>
            <Bot size={22} />
          </div>
          <div>
            <h1 style={{ fontSize: '1.25rem', fontWeight: 700, letterSpacing: '-0.02em', background: 'var(--gradient-brand)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>
              Ops Triage Copilot
            </h1>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
              LangGraph Orchestrated • Custom MCP Ticketing • Local ChromaDB RAG
            </div>
          </div>
        </div>

        {/* Tab Navigation & Status */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
          <div style={{ display: 'flex', background: 'var(--bg-primary)', padding: '3px', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-color)' }}>
            <button
              onClick={() => setActiveTab('triage')}
              style={{
                padding: '6px 14px',
                borderRadius: 'var(--radius-sm)',
                border: 'none',
                background: activeTab === 'triage' ? 'var(--bg-element)' : 'transparent',
                color: activeTab === 'triage' ? 'var(--text-primary)' : 'var(--text-secondary)',
                fontSize: '0.825rem',
                fontWeight: 600,
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '6px',
              }}
            >
              <Layers size={14} /> Agent Triage
            </button>

            <button
              onClick={() => setActiveTab('tickets')}
              style={{
                padding: '6px 14px',
                borderRadius: 'var(--radius-sm)',
                border: 'none',
                background: activeTab === 'tickets' ? 'var(--bg-element)' : 'transparent',
                color: activeTab === 'tickets' ? 'var(--text-primary)' : 'var(--text-secondary)',
                fontSize: '0.825rem',
                fontWeight: 600,
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '6px',
              }}
            >
              <TicketIcon size={14} /> MCP Tickets ({tickets.length})
            </button>
          </div>

          <button
            onClick={loadData}
            title="Refresh Data"
            style={{
              padding: '8px',
              background: 'var(--bg-card)',
              border: '1px solid var(--border-color)',
              borderRadius: 'var(--radius-md)',
              color: 'var(--text-secondary)',
              cursor: 'pointer',
            }}
          >
            <RefreshCw size={16} />
          </button>
        </div>
      </header>

      {/* Main Content Area */}
      <main style={{ flex: 1, padding: '24px 28px', maxWidth: '1600px', margin: '0 auto', width: '100%' }}>
        
        {/* Top KPIs */}
        <MetricsBar requests={requests} tickets={tickets} />

        {/* Submit Request Form */}
        <SubmitRequest onRequestSubmitted={(id) => { loadData(); setSelectedId(id); }} />

        {/* Tab 1: Agent Triage View */}
        {activeTab === 'triage' && (
          <div style={{ display: 'grid', gridTemplateColumns: '380px 1fr', gap: '24px', height: 'calc(100vh - 360px)', minHeight: '600px' }}>
            {/* Left: Request Inbox */}
            <RequestList
              requests={requests}
              selectedId={selectedId}
              onSelect={id => setSelectedId(id)}
            />

            {/* Right: Agent Trace View */}
            <div style={{ overflowY: 'auto' }}>
              <AgentTrace
                traceData={selectedTrace}
                requestDetail={selectedDetail}
              />
            </div>
          </div>
        )}

        {/* Tab 2: MCP Tickets Table View */}
        {activeTab === 'tickets' && (
          <div className="glass-panel" style={{ borderRadius: 'var(--radius-lg)', padding: '24px' }}>
            <h3 style={{ fontSize: '1.1rem', fontWeight: 700, marginBottom: '16px', color: 'var(--text-primary)' }}>
              MCP Ticketing System (SQLite Backed)
            </h3>
            
            <div style={{ overflowX: 'auto' }}>
              <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.875rem' }}>
                <thead>
                  <tr style={{ borderBottom: '1px solid var(--border-color)', textAlign: 'left', color: 'var(--text-muted)' }}>
                    <th style={{ padding: '10px' }}>ID</th>
                    <th style={{ padding: '10px' }}>Title</th>
                    <th style={{ padding: '10px' }}>Category</th>
                    <th style={{ padding: '10px' }}>Priority</th>
                    <th style={{ padding: '10px' }}>Status</th>
                    <th style={{ padding: '10px' }}>Assignee</th>
                    <th style={{ padding: '10px' }}>Tags</th>
                  </tr>
                </thead>
                <tbody>
                  {tickets.map(t => (
                    <tr key={t.id} style={{ borderBottom: '1px solid var(--border-color)' }}>
                      <td style={{ padding: '12px 10px', fontWeight: 600 }}>#{t.id}</td>
                      <td style={{ padding: '12px 10px', fontWeight: 500 }}>{t.title}</td>
                      <td style={{ padding: '12px 10px' }}>
                        <span className={`badge badge-${t.category}`}>{t.category}</span>
                      </td>
                      <td style={{ padding: '12px 10px' }}>
                        <span style={{
                          fontWeight: 600,
                          color: t.priority === 'critical' ? '#f43f5e' : t.priority === 'high' ? '#f59e0b' : '#94a3b8'
                        }}>
                          {t.priority}
                        </span>
                      </td>
                      <td style={{ padding: '12px 10px' }}>
                        <span className={`badge badge-${t.status}`}>{t.status}</span>
                      </td>
                      <td style={{ padding: '12px 10px', color: 'var(--text-secondary)' }}>{t.assignee || 'unassigned'}</td>
                      <td style={{ padding: '12px 10px', fontSize: '0.75rem', color: 'var(--text-muted)' }}>{t.tags}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

      </main>

    </div>
  );
}
