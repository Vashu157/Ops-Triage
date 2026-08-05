import React, { useState } from 'react';
import { BookOpen, Search, FileText, ChevronRight } from 'lucide-react';

export default function KnowledgeBaseView() {
  const [search, setSearch] = useState('');
  const [activeCategory, setActiveCategory] = useState('all');
  const [selectedDoc, setSelectedDoc] = useState(null);

  const kbDocs = [
    { id: "billing_policy", title: "Acme Corp — Billing Policy", category: "billing", file: "billing_policy.md", summary: "Monthly & annual billing cycles, charge authorization rules, proration logic, payment retries, and grace period rules." },
    { id: "refund_policy", title: "Acme Corp — Refund Policy", category: "billing", file: "refund_policy.md", summary: "30-day refund window, automatic full refunds for duplicate charges & post-cancellation charges, chargeback policy." },
    { id: "plan_tiers", title: "Acme Corp — Subscription Plan Tiers", category: "billing", file: "plan_tiers.md", summary: "Starter ($29/mo), Pro ($99/mo), Business ($249/mo), and Enterprise plan comparisons, seat limits, and SLAs." },
    { id: "invoice_faq", title: "Acme Corp — Invoice and Billing FAQ", category: "billing", file: "invoice_faq.md", summary: "Downloading invoices, updating billing contacts, adding PO numbers, accepted payment methods (Card, ACH, Wire)." },
    { id: "billing_disputes", title: "Acme Corp — Payment Methods & Billing Disputes", category: "billing", file: "billing_disputes.md", summary: "Filing formal billing disputes, 60-day statute of limitations, 5-day analyst review SLA." },
    
    { id: "tech_escalation_runbook", title: "Acme Corp — Technical Escalation Runbook", category: "technical", file: "tech_escalation_runbook.md", summary: "P1 to P4 severity level definitions, response time targets, engineering on-call escalation steps." },
    { id: "api_overview", title: "Acme Corp — API Overview & Authentication", category: "technical", file: "api_overview.md", summary: "v2 API endpoints, Bearer token auth, key rotation guidelines, rate limits, status codes, and SDKs." },
    { id: "webhook_setup", title: "Acme Corp — Webhook Setup & Troubleshooting", category: "technical", file: "webhook_setup.md", summary: "Configuring webhook endpoints, X-Acme-Signature verification, 5-retry exponential backoff policy." },
    { id: "rate_limits", title: "Acme Corp — Rate Limits Guide", category: "technical", file: "rate_limits.md", summary: "Sliding window rate limits per plan (100 req/min Starter up to 2000 req/min Business), 429 backoff strategies." },
    { id: "sso_setup", title: "Acme Corp — SSO Setup Guide (Okta, Google, Azure AD)", category: "technical", file: "sso_setup.md", summary: "Configuring SAML 2.0 single sign-on for Business & Enterprise plans, ACS URLs, SAML troubleshooting." },
    { id: "cors_troubleshooting", title: "Acme Corp — CORS Troubleshooting Guide", category: "technical", file: "cors_troubleshooting.md", summary: "Allowlisting domains in dashboard, preflight OPTIONS requests, Chrome vs Firefox behavior, local development." },
    { id: "outage_procedure", title: "Acme Corp — Outage Response Procedure", category: "technical", file: "outage_procedure.md", summary: "Declaring P1/P2 outages, Datadog alerts, updating status.acmecorp.com within 10 minutes, PIR reports." },
    { id: "sandbox_environment", title: "Acme Corp — Sandbox Environment Guide", category: "technical", file: "sandbox_environment.md", summary: "Testing API in sandbox (sandbox.acmecorp.com), test card numbers for Stripe test mode, data resetting." },
    { id: "mobile_app_faq", title: "Acme Corp — Mobile App FAQ", category: "technical", file: "mobile_app_faq.md", summary: "iOS/Android requirements, iOS 17.5 Swift concurrency crash workaround, push notification settings." },
    
    { id: "pto_policy", title: "Acme Corp — PTO and Leave Policy", category: "ops", file: "pto_policy.md", summary: "PTO accrual matrix by tenure, new employee first 90 days rules, holiday schedule, carryover limits." },
    { id: "access_provisioning", title: "Acme Corp — Access Provisioning Policy", category: "ops", file: "access_provisioning.md", summary: "Requesting internal system access, approval workflows for production DB & cloud console, 90-day access reviews." },
    { id: "vendor_onboarding", title: "Acme Corp — Vendor Onboarding Procedure", category: "ops", file: "vendor_onboarding.md", summary: "NDA, MSA, DPA requirements, InfoSec security review (SOC 2, SIG Lite), procurement approval tiers." },
    { id: "offboarding_procedure", title: "Acme Corp — Employee Offboarding Procedure", category: "ops", file: "offboarding_procedure.md", summary: "Voluntary vs involuntary termination IT access revocation checklist, laptop return, 90-day data retention." },
    { id: "data_migration", title: "Acme Corp — Data Migration Guide", category: "ops", file: "data_migration.md", summary: "Migrating accounts across AWS regions (US, EU, APAC), read-only windows, bulk CSV/JSON import API." },
    { id: "security_compliance", title: "Acme Corp — Security and Compliance Overview", category: "ops", file: "security_compliance.md", summary: "SOC 2 Type II, ISO 27001, GDPR, HIPAA compliance, AES-256 encryption at rest, 72h breach notice." },
    { id: "change_management", title: "Acme Corp — Change Management Policy", category: "ops", file: "change_management.md", summary: "Standard, Normal, Emergency, and Major change definitions, Change Advisory Board (CAB) review process." },
    
    { id: "support_sla", title: "Acme Corp — Support SLA & Escalation Matrix", category: "general", file: "support_sla.md", summary: "Response time targets by plan tier, 99.5% and 99.9% uptime SLA breach credit calculations." },
    { id: "company_overview", title: "Acme Corp — Company Overview & Contact Directory", category: "general", file: "company_overview.md", summary: "Acme Corp headquarters, department email directory, emergency hotline numbers, office locations." },
    { id: "general_faq", title: "Acme Corp — General FAQ", category: "general", file: "general_faq.md", summary: "Account creation, password reset, multi-org access, team invitations, data privacy overview." },
    { id: "escalation_matrix", title: "Acme Corp — Escalation Matrix", category: "general", file: "escalation_matrix.md", summary: "Single source of truth contact directory by issue category and severity level." },
  ];

  const filteredDocs = kbDocs.filter(d => {
    const matchesCategory = activeCategory === 'all' || d.category === activeCategory;
    const matchesSearch = d.title.toLowerCase().includes(search.toLowerCase()) || d.summary.toLowerCase().includes(search.toLowerCase());
    return matchesCategory && matchesSearch;
  });

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
      
      {/* Header & Controls */}
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '12px' }}>
        <div>
          <h2 style={{ fontSize: '1.1rem', fontWeight: 700, color: 'var(--text-primary)' }}>
            Knowledge Base Index ({kbDocs.length} Articles)
          </h2>
          <p style={{ fontSize: '0.8125rem', color: 'var(--text-muted)', marginTop: '2px' }}>
            Indexed in ChromaDB vector collection for instant RAG agent retrieval.
          </p>
        </div>

        <div style={{ position: 'relative', width: '300px' }}>
          <Search size={14} style={{ position: 'absolute', left: '10px', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
          <input
            type="text"
            placeholder="Search runbooks & policy docs..."
            value={search}
            onChange={e => setSearch(e.target.value)}
            className="saas-input"
            style={{ paddingLeft: '30px' }}
          />
        </div>
      </div>

      {/* Category Tabs */}
      <div className="saas-tabs">
        {['all', 'billing', 'technical', 'ops', 'general'].map(cat => (
          <button
            key={cat}
            onClick={() => setActiveCategory(cat)}
            className={`saas-tab ${activeCategory === cat ? 'active' : ''}`}
            style={{ textTransform: 'capitalize' }}
          >
            {cat} Documents
          </button>
        ))}
      </div>

      {/* Grid of Knowledge Article Cards */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(320px, 1fr))', gap: '16px' }}>
        {filteredDocs.map(doc => (
          <div
            key={doc.id}
            className="saas-card"
            style={{ padding: '16px', display: 'flex', flexDirection: 'column', justifyContent: 'space-between', gap: '12px' }}
          >
            <div>
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px' }}>
                <span className={`saas-badge saas-badge-${doc.category}`}>{doc.category}</span>
                <span style={{ fontSize: '0.725rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '4px' }}>
                  <FileText size={12} /> {doc.file}
                </span>
              </div>

              <h3 style={{ fontSize: '0.9375rem', fontWeight: 600, color: 'var(--text-primary)', lineHeight: '1.3' }}>
                {doc.title}
              </h3>

              <p style={{ fontSize: '0.8125rem', color: 'var(--text-secondary)', marginTop: '6px', lineHeight: '1.4' }}>
                {doc.summary}
              </p>
            </div>

            <div style={{ borderTop: '1px solid var(--border-subtle)', paddingTop: '10px', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
              <span style={{ fontSize: '0.725rem', color: 'var(--success-text)', fontWeight: 500 }}>
                ✓ ChromaDB Vector Indexed
              </span>
              <span 
                onClick={() => setSelectedDoc(doc)}
                style={{ fontSize: '0.75rem', color: 'var(--primary)', fontWeight: 500, display: 'flex', alignItems: 'center', gap: '2px', cursor: 'pointer' }}
              >
                View Doc <ChevronRight size={14} />
              </span>
            </div>

          </div>
        ))}
      </div>

      {/* View Doc Modal */}
      {selectedDoc && (
        <div style={{ position: 'fixed', top: 0, left: 0, right: 0, bottom: 0, backgroundColor: 'rgba(0,0,0,0.5)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 100 }} onClick={() => setSelectedDoc(null)}>
          <div className="saas-card" style={{ width: '500px', maxWidth: '90%', padding: '24px', position: 'relative' }} onClick={e => e.stopPropagation()}>
            <button onClick={() => setSelectedDoc(null)} style={{ position: 'absolute', top: '16px', right: '16px', background: 'none', border: 'none', fontSize: '1.2rem', cursor: 'pointer', color: 'var(--text-muted)' }}>×</button>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '16px' }}>
              <FileText size={18} color="var(--primary)" />
              <h3 style={{ fontSize: '1.1rem', fontWeight: 600, color: 'var(--text-primary)' }}>{selectedDoc.title}</h3>
            </div>
            <div style={{ marginBottom: '16px' }}>
              <span className={`saas-badge saas-badge-${selectedDoc.category}`}>{selectedDoc.category}</span>
              <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginLeft: '12px' }}>File: {selectedDoc.file}</span>
            </div>
            <div style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', lineHeight: '1.5', backgroundColor: 'var(--bg-subtle)', padding: '16px', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-subtle)' }}>
              {selectedDoc.summary}
            </div>
            <div style={{ marginTop: '20px', display: 'flex', justifyContent: 'flex-end' }}>
              <button onClick={() => setSelectedDoc(null)} className="saas-button saas-button-secondary">Close</button>
            </div>
          </div>
        </div>
      )}

    </div>
  );
}
