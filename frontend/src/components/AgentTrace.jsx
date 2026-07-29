import React from 'react';
import { Compass, BookOpen, Wrench, ShieldAlert, CheckCircle2, ChevronRight, FileText, Cpu, AlertTriangle } from 'lucide-react';

export default function AgentTrace({ traceData, requestDetail }) {
  if (!traceData) {
    return (
      <div className="glass-panel" style={{ borderRadius: 'var(--radius-lg)', padding: '40px', textAlign: 'center', color: 'var(--text-muted)' }}>
        Select a request from the inbox to inspect its LangGraph Agent Trace.
      </div>
    );
  }

  const { decisions = [], audit_log = [] } = traceData;
  const isEscalated = requestDetail?.status === 'escalated';

  const getNodeIcon = (agentName) => {
    switch (agentName) {
      case 'router': return <Compass size={18} color="#60a5fa" />;
      case 'rag': return <BookOpen size={18} color="#c084fc" />;
      case 'action': return <Wrench size={18} color="#34d399" />;
      case 'escalation': return <ShieldAlert size={18} color="#f43f5e" />;
      case 'supervisor': return <CheckCircle2 size={18} color="#06b6d4" />;
      default: return <Cpu size={18} color="#94a3b8" />;
    }
  };

  const getNodeColor = (agentName) => {
    switch (agentName) {
      case 'router': return '#3b82f6';
      case 'rag': return '#8b5cf6';
      case 'action': return '#10b981';
      case 'escalation': return '#f43f5e';
      case 'supervisor': return '#06b6d4';
      default: return '#64748b';
    }
  };

  return (
    <div className="glass-panel" style={{ borderRadius: 'var(--radius-lg)', padding: '24px', display: 'flex', flexDirection: 'column', gap: '20px' }}>
      
      {/* Header */}
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', borderBottom: '1px solid var(--border-color)', paddingBottom: '16px' }}>
        <div>
          <div style={{ fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.05em', color: 'var(--text-muted)', fontWeight: 600 }}>
            LangGraph Multi-Agent Execution Trace
          </div>
          <h2 style={{ fontSize: '1.25rem', fontWeight: 700, color: 'var(--text-primary)', marginTop: '2px' }}>
            Request #{requestDetail?.id || traceData.request_id}
          </h2>
        </div>

        <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
          <span className={`badge badge-${requestDetail?.status || 'processed'}`}>
            {requestDetail?.status}
          </span>
          {requestDetail?.ticket_id && (
            <span style={{ fontSize: '0.75rem', background: 'rgba(59, 130, 246, 0.15)', color: '#60a5fa', padding: '4px 10px', borderRadius: 'var(--radius-full)', fontWeight: 600 }}>
              Ticket #{requestDetail.ticket_id}
            </span>
          )}
        </div>
      </div>

      {/* Raw Input Card */}
      <div style={{ background: 'var(--bg-secondary)', border: '1px solid var(--border-color)', borderRadius: 'var(--radius-md)', padding: '14px 16px' }}>
        <div style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-muted)', marginBottom: '4px', textTransform: 'uppercase' }}>Inbound Raw Text ({requestDetail?.source || 'api'})</div>
        <div style={{ fontSize: '0.9rem', color: 'var(--text-primary)', fontStyle: 'italic' }}>"{requestDetail?.raw_input}"</div>
      </div>

      {/* Node Trace Timeline */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '16px', position: 'relative' }}>
        
        {/* Vertical Connector Line */}
        <div style={{ position: 'absolute', left: '21px', top: '24px', bottom: '24px', width: '2px', background: 'var(--border-color)', zIndex: 0 }} />

        {decisions.length === 0 ? (
          <div style={{ padding: '20px', color: 'var(--text-muted)', fontSize: '0.875rem' }}>No agent decisions recorded yet.</div>
        ) : (
          decisions.map((node, index) => {
            const color = getNodeColor(node.agent_name);
            const docs = node.retrieved_docs ? JSON.parse(node.retrieved_docs) : [];
            const tools = node.tool_calls ? JSON.parse(node.tool_calls) : [];

            return (
              <div key={node.id || index} className="animate-fade-in" style={{ display: 'flex', gap: '16px', position: 'relative', zIndex: 1 }}>
                
                {/* Node Icon Circle */}
                <div style={{
                  width: '44px',
                  height: '44px',
                  borderRadius: 'var(--radius-full)',
                  background: 'var(--bg-card)',
                  border: `2px solid ${color}`,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  flexShrink: 0,
                  boxShadow: `0 0 12px ${color}30`,
                }}>
                  {getNodeIcon(node.agent_name)}
                </div>

                {/* Node Body Card */}
                <div style={{
                  flex: 1,
                  background: 'var(--bg-secondary)',
                  border: '1px solid var(--border-color)',
                  borderRadius: 'var(--radius-md)',
                  padding: '16px',
                }}>
                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                      <span style={{ fontSize: '0.9rem', fontWeight: 700, color, textTransform: 'capitalize' }}>
                        {node.agent_name} Agent
                      </span>
                      {node.confidence !== null && node.confidence !== undefined && (
                        <span style={{
                          fontSize: '0.75rem',
                          background: node.confidence >= 0.65 ? 'rgba(16, 185, 129, 0.15)' : 'rgba(244, 63, 94, 0.15)',
                          color: node.confidence >= 0.65 ? '#34d399' : '#fb7185',
                          padding: '2px 8px',
                          borderRadius: 'var(--radius-full)',
                          fontWeight: 600,
                        }}>
                          {(node.confidence * 100).toFixed(0)}% confidence
                        </span>
                      )}
                    </div>

                    <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                      {node.duration_ms ? `${node.duration_ms}ms` : ''}
                    </span>
                  </div>

                  {/* Decision Text */}
                  <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', lineHeight: '1.4', marginBottom: (docs.length > 0 || tools.length > 0) ? '10px' : '0' }}>
                    {node.decision}
                  </div>

                  {/* Retrieved Doc Chips (RAG Node) */}
                  {docs.length > 0 && (
                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px', marginTop: '8px' }}>
                      {docs.map((doc, i) => (
                        <span key={i} style={{
                          display: 'inline-flex',
                          alignItems: 'center',
                          gap: '4px',
                          fontSize: '0.725rem',
                          background: 'rgba(139, 92, 246, 0.15)',
                          color: '#c084fc',
                          padding: '3px 8px',
                          borderRadius: 'var(--radius-sm)',
                          border: '1px solid rgba(139, 92, 246, 0.3)',
                        }}>
                          <FileText size={12} /> {doc}
                        </span>
                      ))}
                    </div>
                  )}

                  {/* Tool Call Badges (Action Node) */}
                  {tools.length > 0 && (
                    <div style={{ marginTop: '8px', background: 'var(--bg-primary)', padding: '8px 12px', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-color)' }}>
                      <div style={{ fontSize: '0.75rem', color: 'var(--accent-emerald)', fontWeight: 600, marginBottom: '2px' }}>
                        🛠️ MCP Tool Call: <code>{tools[0].tool || 'create_ticket'}</code>
                      </div>
                      <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                        {tools[0].result || 'Ticket created successfully'}
                      </div>
                    </div>
                  )}

                </div>

              </div>
            );
          })
        )}

      </div>

    </div>
  );
}
