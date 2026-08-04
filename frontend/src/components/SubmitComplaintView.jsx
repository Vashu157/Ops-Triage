import React, { useState } from 'react';
import { Send, Upload, Sparkles, BookOpen, AlertCircle, FileText, CheckCircle2, Loader2 } from 'lucide-react';
import { ingestRequest } from '../api';

export default function SubmitComplaintView({ onSubmitted }) {
  const [category, setCategory] = useState('billing');
  const [subject, setSubject] = useState('');
  const [description, setDescription] = useState('');
  const [priority, setPriority] = useState('medium');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const kbSuggestions = {
    billing: [
      { title: "Billing & Refund Eligibility Policy", doc: "refund_policy.md" },
      { title: "Subscription Plan Tiers & Upgrades", doc: "plan_tiers.md" },
      { title: "Invoice & Billing Disputes Process", doc: "billing_disputes.md" },
    ],
    technical: [
      { title: "Technical Escalation Runbook & Severity", doc: "tech_escalation_runbook.md" },
      { title: "CORS Allowlist & Troubleshooting Guide", doc: "cors_troubleshooting.md" },
      { title: "API Authentication & Rate Limits Guide", doc: "rate_limits.md" },
    ],
    ops: [
      { title: "PTO & Leave Policy (Accrual & Rules)", doc: "pto_policy.md" },
      { title: "System Access Provisioning Policy", doc: "access_provisioning.md" },
      { title: "Employee Offboarding Procedure", doc: "offboarding_procedure.md" },
    ],
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!description.trim() || loading) return;

    setLoading(true);
    setError(null);
    setResult(null);

    const fullText = subject ? `${subject}: ${description}` : description;

    try {
      const res = await ingestRequest(fullText, 'manual');
      setResult(res);
      setSubject('');
      setDescription('');
      if (onSubmitted) onSubmitted(res.request_id);
    } catch (err) {
      setError(err.message || 'Failed to process request');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ display: 'grid', gridTemplateColumns: '1fr 340px', gap: '24px' }}>
      
      {/* Main Structured Form */}
      <div className="saas-card" style={{ padding: '24px' }}>
        
        <div style={{ marginBottom: '20px', borderBottom: '1px solid var(--border-subtle)', paddingBottom: '16px' }}>
          <h2 style={{ fontSize: '1.1rem', fontWeight: 700, color: 'var(--text-primary)' }}>
            Submit a Service Request / Complaint
          </h2>
          <p style={{ fontSize: '0.8125rem', color: 'var(--text-muted)', marginTop: '2px' }}>
            Our LangGraph multi-agent copilot will automatically route your request, cite relevant policies, and open a ticket.
          </p>
        </div>

        <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          
          {/* Row 1: Category & Priority */}
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
            <div>
              <label style={{ display: 'block', fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '6px', textTransform: 'uppercase' }}>
                Request Category
              </label>
              <select
                value={category}
                onChange={e => setCategory(e.target.value)}
                className="saas-input"
              >
                <option value="billing">💳 Billing & Refund</option>
                <option value="technical">🛠️ Technical / API / Outage</option>
                <option value="ops">📋 Operations / PTO / Access</option>
              </select>
            </div>

            <div>
              <label style={{ display: 'block', fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '6px', textTransform: 'uppercase' }}>
                Perceived Priority
              </label>
              <select
                value={priority}
                onChange={e => setPriority(e.target.value)}
                className="saas-input"
              >
                <option value="low">Low — General inquiry</option>
                <option value="medium">Medium — Standard issue</option>
                <option value="high">High — Urgent business impact</option>
                <option value="critical">Critical — Full outage / Security</option>
              </select>
            </div>
          </div>

          {/* Row 2: Subject */}
          <div>
            <label style={{ display: 'block', fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '6px', textTransform: 'uppercase' }}>
              Subject Line
            </label>
            <input
              type="text"
              placeholder="e.g. Duplicate charge on Pro plan invoice #2841"
              value={subject}
              onChange={e => setSubject(e.target.value)}
              className="saas-input"
            />
          </div>

          {/* Row 3: Detailed Description */}
          <div>
            <label style={{ display: 'block', fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '6px', textTransform: 'uppercase' }}>
              Detailed Description *
            </label>
            <textarea
              rows={5}
              placeholder="Provide exact details, account numbers, timestamps, error codes, or steps to reproduce..."
              value={description}
              onChange={e => setDescription(e.target.value)}
              className="saas-input"
              style={{ resize: 'vertical' }}
              required
            />
          </div>

          {/* Row 4: File Upload Simulator */}
          <div style={{
            border: '2px dashed var(--border-subtle)',
            borderRadius: 'var(--radius-md)',
            padding: '20px',
            textAlign: 'center',
            backgroundColor: 'var(--bg-subtle)',
            cursor: 'pointer',
          }}>
            <Upload size={20} color="var(--text-muted)" style={{ margin: '0 auto 8px' }} />
            <div style={{ fontSize: '0.8125rem', fontWeight: 500, color: 'var(--text-secondary)' }}>
              Click or drag files here to attach logs, screenshots, or receipts
            </div>
            <div style={{ fontSize: '0.725rem', color: 'var(--text-muted)', marginTop: '2px' }}>
              PNG, JPG, PDF, TXT up to 10MB
            </div>
          </div>

          {/* Submit Action Button */}
          <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: '8px' }}>
            <button
              type="submit"
              className="saas-button saas-button-primary"
              disabled={loading || !description.trim()}
              style={{ padding: '9px 24px' }}
            >
              {loading ? <Loader2 size={16} className="animate-spin" /> : <Send size={16} />}
              <span>Submit & Auto-Triage</span>
            </button>
          </div>

        </form>

        {/* Result Callout */}
        {result && (
          <div style={{ marginTop: '20px', padding: '16px', backgroundColor: 'var(--success-subtle)', border: '1px solid rgba(22, 163, 74, 0.3)', borderRadius: 'var(--radius-md)' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontWeight: 600, color: 'var(--success-text)', marginBottom: '4px' }}>
              <CheckCircle2 size={18} /> Request #{result.request_id} Auto-Triaged Successfully
            </div>
            <div style={{ fontSize: '0.8125rem', color: 'var(--text-secondary)', lineHeight: '1.4' }}>
              {result.final_response}
            </div>
          </div>
        )}

      </div>

      {/* Side Panel: Suggested Knowledge Articles & AI Panel */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
        
        {/* KB Suggestions Panel */}
        <div className="saas-card" style={{ padding: '20px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '12px' }}>
            <BookOpen size={16} color="var(--primary)" />
            <h3 style={{ fontSize: '0.875rem', fontWeight: 600, color: 'var(--text-primary)' }}>
              Suggested Related Articles
            </h3>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
            {(kbSuggestions[category] || []).map((art, idx) => (
              <div key={idx} style={{ padding: '10px', backgroundColor: 'var(--bg-subtle)', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-subtle)' }}>
                <div style={{ fontSize: '0.8125rem', fontWeight: 500, color: 'var(--text-primary)' }}>{art.title}</div>
                <div style={{ fontSize: '0.725rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '4px', marginTop: '2px' }}>
                  <FileText size={12} /> {art.doc}
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* AI Copilot Assistance Callout */}
        <div className="saas-card" style={{ padding: '20px', backgroundColor: 'var(--bg-subtle)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
            <Sparkles size={16} color="var(--primary)" />
            <h3 style={{ fontSize: '0.875rem', fontWeight: 600, color: 'var(--text-primary)' }}>
              AI Auto-Triage System
            </h3>
          </div>
          <p style={{ fontSize: '0.775rem', color: 'var(--text-secondary)', lineHeight: '1.45' }}>
            Requests submitted here are evaluated against company policies stored in ChromaDB. High-confidence issues are automatically assigned to the responsible engineering or ops team.
          </p>
        </div>

      </div>

    </div>
  );
}
