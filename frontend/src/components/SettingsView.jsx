import React from 'react';
import { Settings, Server, Database, Key, Shield } from 'lucide-react';

export default function SettingsView() {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px', maxWidth: '800px' }}>
      
      <div>
        <h2 style={{ fontSize: '1.1rem', fontWeight: 700, color: 'var(--text-primary)' }}>
          Ops Triage Copilot Settings
        </h2>
        <p style={{ fontSize: '0.8125rem', color: 'var(--text-muted)', marginTop: '2px' }}>
          Environment configuration, LLM parameters, and database persistence paths.
        </p>
      </div>

      {/* Setting Group 1: Backend Connection */}
      <div className="saas-card" style={{ padding: '20px', display: 'flex', flexDirection: 'column', gap: '14px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', borderBottom: '1px solid var(--border-subtle)', paddingBottom: '10px' }}>
          <Server size={16} color="var(--primary)" />
          <h3 style={{ fontSize: '0.875rem', fontWeight: 600, color: 'var(--text-primary)' }}>FastAPI Service Connection</h3>
        </div>

        <div>
          <label style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-secondary)', display: 'block', marginBottom: '4px' }}>
            API BASE URL
          </label>
          <input type="text" value="http://localhost:8000/api" readOnly className="saas-input" />
        </div>
      </div>

      {/* Setting Group 2: Model & Thresholds */}
      <div className="saas-card" style={{ padding: '20px', display: 'flex', flexDirection: 'column', gap: '14px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', borderBottom: '1px solid var(--border-subtle)', paddingBottom: '10px' }}>
          <Shield size={16} color="var(--primary)" />
          <h3 style={{ fontSize: '0.875rem', fontWeight: 600, color: 'var(--text-primary)' }}>Orchestration & Escalation Policy</h3>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
          <div>
            <label style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-secondary)', display: 'block', marginBottom: '4px' }}>
              ESCALATION CONFIDENCE THRESHOLD
            </label>
            <input type="text" value="0.65 (65%)" readOnly className="saas-input" />
            <div style={{ fontSize: '0.725rem', color: 'var(--text-muted)', marginTop: '2px' }}>Requests below this score route to human escalation</div>
          </div>

          <div>
            <label style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-secondary)', display: 'block', marginBottom: '4px' }}>
              RAG TOP-K RETRIEVAL CHUNKS
            </label>
            <input type="text" value="5 Chunks" readOnly className="saas-input" />
          </div>
        </div>
      </div>

      {/* Setting Group 3: ChromaDB Storage */}
      <div className="saas-card" style={{ padding: '20px', display: 'flex', flexDirection: 'column', gap: '14px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', borderBottom: '1px solid var(--border-subtle)', paddingBottom: '10px' }}>
          <Database size={16} color="var(--primary)" />
          <h3 style={{ fontSize: '0.875rem', fontWeight: 600, color: 'var(--text-primary)' }}>ChromaDB Vector Store</h3>
        </div>

        <div>
          <label style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-secondary)', display: 'block', marginBottom: '4px' }}>
            PERSISTENCE DIRECTORY
          </label>
          <input type="text" value="./chroma_db (Ops Triage Collection: 197 chunks)" readOnly className="saas-input" />
        </div>
      </div>

    </div>
  );
}
