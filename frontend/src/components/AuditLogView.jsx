import React from 'react';
import { History, ShieldCheck, Cpu, Clock } from 'lucide-react';

export default function AuditLogView({ requests = [] }) {
  return (
    <div className="saas-card" style={{ padding: '20px', display: 'flex', flexDirection: 'column', gap: '16px' }}>
      
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <div>
          <h2 style={{ fontSize: '1.1rem', fontWeight: 700, color: 'var(--text-primary)' }}>
            System Audit & Agent Decision History
          </h2>
          <p style={{ fontSize: '0.8125rem', color: 'var(--text-muted)', marginTop: '2px' }}>
            Immutable record of all incoming request ingestions, router classifications, and supervisor actions.
          </p>
        </div>
      </div>

      <div style={{ overflowX: 'auto' }}>
        <table className="saas-table">
          <thead>
            <tr>
              <th>Request ID</th>
              <th>Channel Source</th>
              <th>Incoming Raw Input</th>
              <th>Status</th>
              <th>Category</th>
              <th>Timestamp</th>
            </tr>
          </thead>
          <tbody>
            {requests.length === 0 ? (
              <tr>
                <td colSpan="6" style={{ textAlign: 'center', padding: '30px', color: 'var(--text-muted)' }}>
                  No historical request logs found.
                </td>
              </tr>
            ) : (
              requests.map(req => (
                <tr key={req.id}>
                  <td style={{ fontWeight: 600, color: 'var(--text-primary)' }}>#{req.id}</td>
                  <td style={{ textTransform: 'uppercase', fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-muted)' }}>{req.source}</td>
                  <td style={{ maxWidth: '400px', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                    {req.raw_input}
                  </td>
                  <td>
                    <span className={`saas-badge saas-badge-${req.status}`}>{req.status}</span>
                  </td>
                  <td>
                    <span className={`saas-badge saas-badge-${req.category || 'unknown'}`}>{req.category || 'pending'}</span>
                  </td>
                  <td style={{ fontSize: '0.75rem', color: 'var(--text-disabled)' }}>
                    {new Date(req.created_at).toLocaleString()}
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

    </div>
  );
}
