import React, { useState } from 'react';
import { Send, Bot, User, BookOpen, Ticket, ShieldCheck, Paperclip, CheckCircle2, ChevronDown, ChevronUp } from 'lucide-react';
import { ingestRequest } from '../api';

export default function ChatAssistantView({ onTicketCreated }) {
  const [messages, setMessages] = useState([
    {
      id: 1,
      sender: 'assistant',
      text: 'Hello! I am the Acme Corp Service Desk Assistant. How can I help you today with billing, technical issues, or system access?',
      sources: [],
      confidence: 1.0,
      ticketId: null,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    }
  ]);

  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [expandedSources, setExpandedSources] = useState({});

  const handleSend = async (e) => {
    e.preventDefault();
    if (!input.trim() || loading) return;

    const userMsg = {
      id: Date.now(),
      sender: 'user',
      text: input,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    };

    setMessages(prev => [...prev, userMsg]);
    setInput('');
    setLoading(true);

    try {
      const res = await ingestRequest(input, 'slack');
      
      const assistantMsg = {
        id: Date.now() + 1,
        sender: 'assistant',
        text: res.final_response,
        category: res.category,
        confidence: res.confidence,
        ticketId: res.ticket_id,
        escalated: res.escalated,
        sources: res.audit_trail?.find(a => a.agent === 'rag')?.sources || [],
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      };

      setMessages(prev => [...prev, assistantMsg]);
    } catch (err) {
      setMessages(prev => [...prev, {
        id: Date.now() + 1,
        sender: 'assistant',
        text: 'Sorry, I encountered an error connecting to the triage service. Please try again.',
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      }]);
    } finally {
      setLoading(false);
    }
  };

  const toggleSources = (msgId) => {
    setExpandedSources(prev => ({ ...prev, [msgId]: !prev[msgId] }));
  };

  return (
    <div style={{ display: 'grid', gridTemplateColumns: '1fr 300px', gap: '20px', height: 'calc(100vh - 120px)' }}>
      
      {/* Left Main Chat Window */}
      <div className="saas-card" style={{ display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
        
        {/* Chat Header */}
        <div style={{ padding: '14px 20px', borderBottom: '1px solid var(--border-subtle)', backgroundColor: 'var(--bg-subtle)', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <div style={{ width: '28px', height: '28px', borderRadius: 'var(--radius-sm)', backgroundColor: 'var(--primary)', color: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <Bot size={16} />
            </div>
            <div>
              <div style={{ fontWeight: 600, fontSize: '0.875rem', color: 'var(--text-primary)' }}>Support Desk Virtual Agent</div>
              <div style={{ fontSize: '0.725rem', color: 'var(--text-muted)' }}>Powered by LangGraph & MCP Tools</div>
            </div>
          </div>
          <span className="saas-badge saas-badge-technical">Online</span>
        </div>

        {/* Messages Stream */}
        <div style={{ flex: 1, padding: '20px', overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '16px' }}>
          {messages.map(msg => (
            <div
              key={msg.id}
              style={{
                display: 'flex',
                flexDirection: 'column',
                alignItems: msg.sender === 'user' ? 'flex-end' : 'flex-start',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '6px', marginBottom: '4px' }}>
                <span style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-muted)' }}>
                  {msg.sender === 'user' ? 'You' : 'Service Assistant'}
                </span>
                <span style={{ fontSize: '0.7rem', color: 'var(--text-disabled)' }}>{msg.timestamp}</span>
              </div>

              {/* Message Bubble */}
              <div style={{
                maxWidth: '75%',
                padding: '12px 16px',
                borderRadius: 'var(--radius-md)',
                backgroundColor: msg.sender === 'user' ? 'var(--primary)' : 'var(--bg-subtle)',
                color: msg.sender === 'user' ? '#FFFFFF' : 'var(--text-primary)',
                border: msg.sender === 'user' ? 'none' : '1px solid var(--border-subtle)',
                fontSize: '0.875rem',
                lineHeight: '1.45',
              }}>
                {/* Smart message renderer: split header from answer block */}
                {(() => {
                  const text = msg.text || '';
                  const answerMarker = '\n\n💡 Answer:\n';
                  const policyMarker = '\n\n💡 Policy Note:';
                  const markerIndex = text.includes(answerMarker)
                    ? text.indexOf(answerMarker)
                    : text.includes(policyMarker)
                    ? text.indexOf(policyMarker)
                    : -1;

                  if (markerIndex === -1) {
                    // No answer block — render as plain text preserving newlines
                    return <span style={{ whiteSpace: 'pre-wrap' }}>{text}</span>;
                  }

                  const header = text.slice(0, markerIndex);
                  const answerRaw = text.slice(markerIndex + 2); // skip leading \n\n
                  return (
                    <>
                      <span style={{ whiteSpace: 'pre-wrap' }}>{header}</span>
                      <div style={{
                        marginTop: '10px',
                        padding: '10px 12px',
                        backgroundColor: 'var(--bg-surface)',
                        border: '1px solid var(--border-subtle)',
                        borderLeft: '3px solid var(--primary)',
                        borderRadius: 'var(--radius-sm)',
                        fontSize: '0.825rem',
                        color: 'var(--text-primary)',
                        whiteSpace: 'pre-wrap',
                        lineHeight: '1.55',
                      }}>
                        {answerRaw}
                      </div>
                    </>
                  );
                })()}

                {/* Metadata & Citation Bar for Assistant Messages */}
                {msg.sender === 'assistant' && (msg.confidence !== undefined || msg.sources?.length > 0) && (
                  <div style={{ marginTop: '10px', paddingTop: '10px', borderTop: '1px solid var(--border-subtle)', display: 'flex', flexDirection: 'column', gap: '8px' }}>
                    
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '6px' }}>
                      
                      {msg.confidence !== undefined && (
                        <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)', fontWeight: 500 }}>
                          Confidence: <strong style={{ color: msg.confidence >= 0.65 ? 'var(--success-text)' : 'var(--error-text)' }}>{(msg.confidence * 100).toFixed(0)}%</strong>
                        </span>
                      )}

                      {msg.sources?.length > 0 && (
                        <button
                          onClick={() => toggleSources(msg.id)}
                          style={{ background: 'none', border: 'none', color: 'var(--primary)', fontSize: '0.725rem', fontWeight: 500, cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '3px' }}
                        >
                          <BookOpen size={12} /> {msg.sources.length} Sources {expandedSources[msg.id] ? <ChevronUp size={12} /> : <ChevronDown size={12} />}
                        </button>
                      )}
                    </div>

                    {/* Expandable RAG Sources */}
                    {expandedSources[msg.id] && msg.sources?.length > 0 && (
                      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '4px', marginTop: '4px' }}>
                        {msg.sources.map((src, i) => (
                          <span key={i} className="saas-badge" style={{ backgroundColor: 'var(--bg-surface)', border: '1px solid var(--border-subtle)', color: 'var(--text-secondary)' }}>
                            📄 {src}
                          </span>
                        ))}
                      </div>
                    )}

                    {/* Created Ticket Confirmation Badge */}
                    {msg.ticketId && (
                      <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '0.75rem', color: 'var(--success-text)', backgroundColor: 'var(--success-subtle)', padding: '4px 8px', borderRadius: 'var(--radius-sm)' }}>
                        <CheckCircle2 size={14} /> Created Ticket #{msg.ticketId} via MCP Server
                      </div>
                    )}

                  </div>
                )}
              </div>

            </div>
          ))}

          {loading && (
            <div style={{ fontSize: '0.8125rem', color: 'var(--text-muted)', fontStyle: 'italic' }}>
              Assistant is analyzing knowledge base and routing...
            </div>
          )}
        </div>

        {/* Input Bar */}
        <form onSubmit={handleSend} style={{ padding: '14px 20px', borderTop: '1px solid var(--border-subtle)', backgroundColor: 'var(--bg-surface)', display: 'flex', gap: '10px' }}>
          <button type="button" style={{ background: 'none', border: 'none', color: 'var(--text-muted)', cursor: 'pointer' }} title="Attach file">
            <Paperclip size={18} />
          </button>

          <input
            type="text"
            placeholder="Type your support request or question..."
            value={input}
            onChange={e => setInput(e.target.value)}
            className="saas-input"
            style={{ flex: 1 }}
          />

          <button type="submit" className="saas-button saas-button-primary" disabled={loading || !input.trim()}>
            <Send size={14} />
          </button>
        </form>

      </div>

      {/* Right Column: Context & Follow-ups */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
        
        <div className="saas-card" style={{ padding: '16px' }}>
          <h4 style={{ fontSize: '0.8125rem', fontWeight: 600, color: 'var(--text-primary)', marginBottom: '10px' }}>
            Suggested Inquiries
          </h4>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
            {[
              "I was charged twice on my credit card.",
              "Getting 503 error on API webhooks.",
              "How to request PTO in first 90 days?",
              "What is your refund policy?",
            ].map((q, idx) => (
              <button
                key={idx}
                onClick={() => setInput(q)}
                style={{
                  textAlign: 'left',
                  fontSize: '0.75rem',
                  padding: '8px 10px',
                  borderRadius: 'var(--radius-sm)',
                  backgroundColor: 'var(--bg-subtle)',
                  border: '1px solid var(--border-subtle)',
                  color: 'var(--text-secondary)',
                  cursor: 'pointer',
                }}
                onMouseEnter={e => e.currentTarget.style.backgroundColor = 'var(--bg-hover)'}
                onMouseLeave={e => e.currentTarget.style.backgroundColor = 'var(--bg-subtle)'}
              >
                {q}
              </button>
            ))}
          </div>
        </div>

      </div>

    </div>
  );
}
