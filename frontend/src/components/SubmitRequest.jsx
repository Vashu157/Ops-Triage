import React, { useState } from 'react';
import { Send, Sparkles, Loader2, Mail, MessageSquare, Code, Terminal } from 'lucide-react';
import { ingestRequest } from '../api';

export default function SubmitRequest({ onRequestSubmitted }) {
  const [input, setInput] = useState('');
  const [source, setSource] = useState('email');
  const [loading, setLoading] = useState(false);
  const [lastResult, setLastResult] = useState(null);
  const [error, setError] = useState(null);

  const samplePrompts = [
    { label: "Billing Duplicate", text: "I was charged twice for the Pro plan ($99) on July 1st. My account ID is ACC-4821.", source: "email" },
    { label: "Technical 503", text: "Our API integration started returning 503 Service Unavailable errors at 14:00 UTC.", source: "api" },
    { label: "Ops PTO", text: "How do I request PTO in my first 90 days? HR gave conflicting info.", source: "slack" },
    { label: "Gibberish / Unknown", text: "asdkjh asdlkjhasd lkjhasd fix it please", source: "api" },
  ];

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!input.trim() || loading) return;

    setLoading(true);
    setError(null);
    setLastResult(null);

    try {
      const res = await ingestRequest(input, source);
      setLastResult(res);
      setInput('');
      if (onRequestSubmitted) onRequestSubmitted(res.request_id);
    } catch (err) {
      setError(err.message || 'Failed to submit request');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="glass-panel" style={{ borderRadius: 'var(--radius-lg)', padding: '24px', marginBottom: '24px' }}>
      
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <Sparkles size={18} color="#60a5fa" />
          <h3 style={{ fontSize: '1.05rem', fontWeight: 700, color: 'var(--text-primary)' }}>
            Submit New Business Request
          </h3>
        </div>
        <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Triggers LangGraph Agent Loop</span>
      </div>

      {/* Quick Prompts */}
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', marginBottom: '16px' }}>
        <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)', alignSelf: 'center' }}>Test Cases:</span>
        {samplePrompts.map((p, idx) => (
          <button
            key={idx}
            type="button"
            onClick={() => { setInput(p.text); setSource(p.source); }}
            style={{
              fontSize: '0.725rem',
              padding: '4px 10px',
              background: 'var(--bg-card)',
              border: '1px solid var(--border-color)',
              borderRadius: 'var(--radius-full)',
              color: 'var(--text-secondary)',
              cursor: 'pointer',
              transition: 'all 0.15s ease',
            }}
            onMouseEnter={e => { e.currentTarget.style.borderColor = 'var(--accent-blue)'; e.currentTarget.style.color = 'var(--text-primary)'; }}
            onMouseLeave={e => { e.currentTarget.style.borderColor = 'var(--border-color)'; e.currentTarget.style.color = 'var(--text-secondary)'; }}
          >
            {p.label}
          </button>
        ))}
      </div>

      <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
        <div style={{ display: 'flex', gap: '12px' }}>
          
          {/* Source Dropdown */}
          <select
            value={source}
            onChange={e => setSource(e.target.value)}
            style={{
              padding: '10px 14px',
              background: 'var(--bg-secondary)',
              border: '1px solid var(--border-color)',
              borderRadius: 'var(--radius-md)',
              color: 'var(--text-primary)',
              fontSize: '0.85rem',
              outline: 'none',
              cursor: 'pointer',
            }}
          >
            <option value="email">📧 Email</option>
            <option value="slack">💬 Slack</option>
            <option value="api">⚡ API</option>
            <option value="manual">📝 Manual</option>
          </select>

          {/* Input Box */}
          <input
            type="text"
            placeholder="Type your support request, technical error, or ops inquiry..."
            value={input}
            onChange={e => setInput(e.target.value)}
            style={{
              flex: 1,
              padding: '10px 14px',
              background: 'var(--bg-secondary)',
              border: '1px solid var(--border-color)',
              borderRadius: 'var(--radius-md)',
              color: 'var(--text-primary)',
              fontSize: '0.875rem',
              outline: 'none',
            }}
          />

          {/* Submit Button */}
          <button
            type="submit"
            disabled={loading || !input.trim()}
            style={{
              padding: '10px 20px',
              background: 'var(--gradient-brand)',
              border: 'none',
              borderRadius: 'var(--radius-md)',
              color: '#ffffff',
              fontWeight: 600,
              fontSize: '0.875rem',
              cursor: loading || !input.trim() ? 'not-allowed' : 'pointer',
              opacity: loading || !input.trim() ? 0.6 : 1,
              display: 'flex',
              alignItems: 'center',
              gap: '8px',
              transition: 'opacity 0.2s',
            }}
          >
            {loading ? <Loader2 size={16} className="animate-spin" /> : <Send size={16} />}
            <span>Ingest & Route</span>
          </button>
        </div>
      </form>

      {/* Result Alert */}
      {lastResult && (
        <div style={{ marginTop: '16px', padding: '12px 16px', background: 'rgba(16, 185, 129, 0.1)', border: '1px solid rgba(16, 185, 129, 0.3)', borderRadius: 'var(--radius-md)', fontSize: '0.85rem' }}>
          <div style={{ fontWeight: 600, color: '#34d399', marginBottom: '2px' }}>
            ✅ Request #{lastResult.request_id} Processed by LangGraph Loop
          </div>
          <div style={{ color: 'var(--text-secondary)' }}>{lastResult.final_response}</div>
        </div>
      )}

      {error && (
        <div style={{ marginTop: '16px', padding: '12px 16px', background: 'rgba(244, 63, 94, 0.1)', border: '1px solid rgba(244, 63, 94, 0.3)', borderRadius: 'var(--radius-md)', color: '#fb7185', fontSize: '0.85rem' }}>
          ⚠️ Error: {error}
        </div>
      )}

    </div>
  );
}
